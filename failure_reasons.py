"""Why a download failed, in words a user can act on.

The downloaders mostly answer "worked" or "didn't" - the *why* is scattered
over the worker's own error, the combinations it tried and the log lines the
attempt printed (ffmpeg's error output among them).  :func:`classify` reads
all of that and settles on one reason, checked from the most to the least
specific, so "the host said 403" wins over "no working stream".

Records store the reason's *code*; its title and hint are translated when
they are shown, so the Failed list follows the interface language.
"""

import re
from dataclasses import dataclass

from i18n import N_


@dataclass(frozen=True)
class Reason:
    code: str
    title: str       # English; shown through tr()
    hint: str        # English; what to do about it
    kind: str        # pill colour: danger, warning or neutral


REASONS: dict[str, Reason] = {r.code: r for r in (
    Reason("cancelled", N_("Cancelled"),
           N_("You cancelled this download. Retry to start it again."), "neutral"),
    Reason("ffmpeg_missing", N_("ffmpeg not found"),
           N_("Put ffmpeg.exe next to Aniloader, or install ffmpeg and add it to your PATH."),
           "danger"),
    Reason("nothing_enabled", N_("Nothing enabled to try"),
           N_("Enable at least one of this website's providers and languages in Settings."),
           "warning"),
    Reason("disk", N_("Could not save the file"),
           N_("Check that the download folder exists, can be written to and has free space."),
           "danger"),
    Reason("crash", N_("Unexpected error"),
           N_("Something went wrong inside Aniloader. Press F12 to save a bug report and send it in."),
           "danger"),
    Reason("http_403", N_("Access denied by the host (403)"),
           N_("The stream link expired or the host refused it. Retrying later usually works."),
           "danger"),
    Reason("http_404", N_("Video not found on the host (404)"),
           N_("The host no longer has this video. Enabling more providers in Settings may help."),
           "danger"),
    Reason("rate_limited", N_("Too many requests (429)"),
           N_("The host is limiting downloads. Raise the download delay in Settings → General, "
              "then retry."), "warning"),
    Reason("network", N_("Network error"),
           N_("The connection failed or timed out. Check your internet connection and retry."),
           "warning"),
    Reason("no_link", N_("No link for your languages and providers"),
           N_("This episode is not offered in the languages and providers you enabled. "
              "Enable more of them in Settings."), "warning"),
    Reason("no_stream", N_("No working stream found"),
           N_("Every link was tried, but none could be downloaded in your quality range. "
              "Retry later, or widen the range or enable more providers."), "danger"),
    Reason("unknown", N_("Download failed"),
           N_("See the technical details, or press F12 to save a bug report."), "danger"),
)}


def reason(code: str) -> Reason:
    """The :class:`Reason` for *code*; unknown codes (from a newer build) read as "unknown"."""
    return REASONS.get(code) or REASONS["unknown"]


# Patterns over the error and log text, most specific first.  The HTTP ones
# need the status's own words around the number, so a "404" inside some URL
# in the log never counts.
_DISK = re.compile(
    r"permission denied|access is denied|no space left|not enough space on the disk"
    r"|disk (?:is )?full|read-only file system|\[winerror (?:5|112)\]|\[errno (?:13|28|30)\]"
    r"|error opening output file|could not open file .* for writing",
    re.IGNORECASE)
_TRACEBACK = re.compile(r"Traceback \(most recent call last\)")
_HTTP_403 = re.compile(
    r"\b403\b[^\n]{0,40}forbidden|forbidden[^\n]{0,20}\b403\b|http error 403"
    r"|status(?: code)?[\s:=]+403\b",
    re.IGNORECASE)
_HTTP_404 = re.compile(
    r"\b404\b[^\n]{0,40}not found|not found[^\n]{0,20}\b404\b|http error 404"
    r"|status(?: code)?[\s:=]+404\b",
    re.IGNORECASE)
_RATE_LIMIT = re.compile(
    r"\b429\b[^\n]{0,40}too many requests|too many requests|http error 429"
    r"|status(?: code)?[\s:=]+429\b|rate.?limit",
    re.IGNORECASE)
_NETWORK = re.compile(
    r"timed out|timeout(?!\s*=)|connection (?:refused|reset|aborted|closed)|connectionerror"
    r"|max retries exceeded|failed to resolve|getaddrinfo failed|name or service not known"
    r"|temporary failure in name resolution|no route to host|network is unreachable"
    r"|remote ?disconnected|sslerror|ssl: |error number -10054|error number -10060"
    r"|i/o error|input/output error",
    re.IGNORECASE)

_MAX_DETAIL = 240


def classify_result(result) -> tuple[str, str]:
    """:func:`classify` for a :class:`~download_jobs.DownloadResult`."""
    return classify(
        cancelled=result.cancelled, error=result.error, folder_error=result.folder_error,
        attempts=result.attempts, log=result.log,
    )


def classify(*, cancelled: bool = False, error: str = "", folder_error: str = "",
             attempts=(), log=()) -> tuple[str, str]:
    """``(reason code, detail)`` for one failed run.

    *detail* is the line the reason was read from - shown under it, so the
    user sees what the host actually said - or ``""``.
    """
    if cancelled:
        return "cancelled", ""
    error = error or ""
    if error.startswith("ffmpeg was not found"):
        return "ffmpeg_missing", ""
    if error.startswith("nothing to try"):
        return "nothing_enabled", ""
    if folder_error:
        return "disk", _short(folder_error)

    # Everything the run said, the worker's error first.
    texts = [error, *(str(a.get("error", "")) for a in attempts if isinstance(a, dict)),
             *(str(line) for line in log)]
    detail = _first_match(_DISK, texts)
    if detail is not None:
        return "disk", detail
    if _TRACEBACK.search(error):
        return "crash", _last_line(error)
    for code, pattern in (("http_403", _HTTP_403), ("http_404", _HTTP_404),
                          ("rate_limited", _RATE_LIMIT), ("network", _NETWORK)):
        detail = _first_match(pattern, texts)
        if detail is not None:
            return code, detail

    results = [a.get("result") for a in attempts if isinstance(a, dict)]
    if results and all(r == "no link" for r in results):
        return "no_link", ""
    if results:
        return "no_stream", ""
    if error:
        return "unknown", _last_line(error)
    return "unknown", ""


def _first_match(pattern: re.Pattern, texts) -> str | None:
    """The first line of *texts* *pattern* matches, shortened; None if none does."""
    for text in texts:
        if not text:
            continue
        match = pattern.search(text)
        if match is None:
            continue
        start = text.rfind("\n", 0, match.start()) + 1
        end = text.find("\n", match.end())
        return _short(text[start:end if end >= 0 else len(text)])
    return None


def _last_line(text: str) -> str:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    return _short(lines[-1]) if lines else ""


# A captured log line's "12:34:56.789 [dl3 Series S01E02] " prefix, and the
# "[https @ 0000020c5f1e2a40] " context ffmpeg puts before its messages.
_LOG_PREFIX = re.compile(r"^\d{2}:\d{2}:\d{2}\.\d{3} \[[^\]]*\]\s*")
_FFMPEG_CONTEXT = re.compile(r"\[[\w:-]+ @ (?:0x)?[0-9a-fA-F]+\]\s*")


def _short(text: str) -> str:
    text = _FFMPEG_CONTEXT.sub("", _LOG_PREFIX.sub("", text.strip()))
    text = " ".join(text.split())
    return text if len(text) <= _MAX_DETAIL else text[:_MAX_DETAIL - 1] + "…"
