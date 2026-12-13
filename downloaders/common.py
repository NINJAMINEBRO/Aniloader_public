"""Shared helpers for provider downloaders.

Every hoster needs the same handful of primitives: a way to mux a resolved
stream with ffmpeg (handling a missing ffmpeg and partial-file cleanup), a
mapping from pixel height to the app's quality tiers, an HLS master-playlist
parser, and a small HTTP helper.  Centralising them here means new providers
- and, later, other websites - can reuse the logic instead of copying it.

A provider downloader only has to:
  1. resolve a page/redirect URL to the actual stream URL for a quality tier
  2. hand that URL to ``run_ffmpeg``.
"""

import codecs
from dataclasses import dataclass
import json
from os import path, makedirs, remove
import re
import subprocess
import threading
from time import monotonic, sleep
from urllib.parse import urljoin, urlsplit

import requests

import browser_fetch
import session_log
import site_mirrors
from app_paths import base_dir

# Shared browser-like headers; reused for every plain HTTP request.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)
HEADERS = {"User-Agent": USER_AGENT}


# ------------------------------------------------------------------
# Quality tiers
# ------------------------------------------------------------------
# Map a rendition's pixel height onto one of the app's quality tiers.
# Ordered high → low; the first tier whose minimum height is met wins, so
# slightly non-standard heights (e.g. 1088, 540) still bucket sensibly.
QUALITY_TIERS = [("4K", 1440), ("1080p", 900), ("720p", 600), ("480p", 420), ("360p", 0)]


def height_to_tier(height: int) -> str:
    """Return the quality-tier name for a pixel *height* (e.g. 1080 → '1080p')."""
    for tier, min_h in QUALITY_TIERS:
        if height >= min_h:
            return tier
    return "360p"


# ------------------------------------------------------------------
# HTTP
# ------------------------------------------------------------------

# HTTP statuses worth retrying - transient server/edge errors and rate limits.
# 4xx codes other than 429 are the caller's problem, not a transient glitch, so
# they are returned as-is rather than retried.
_RETRY_STATUSES = {429, 500, 502, 503, 504}

# A per-thread requests.Session so a worker reuses one connection and carries
# cookies across all the requests it makes while resolving an episode (embed
# page → redirect hops → master playlist).  Thread-local rather than one global
# session because downloads run in concurrent QThreads and a Session's cookie
# jar isn't guaranteed safe to mutate from several threads at once; per-thread
# sidesteps that race while still giving keep-alive + cookie persistence within
# each worker's own scraping.
_sessions = threading.local()


def _session() -> requests.Session:
    """Return this thread's reusable Session, creating it on first use."""
    s = getattr(_sessions, "session", None)
    if s is None:
        s = requests.Session()
        _sessions.session = s
    return s


def http_get(url: str, headers: dict | None = None, timeout: int = 15,
             retries: int = 3, backoff: float = 0.5) -> requests.Response:
    """``requests.get`` with shared headers, a default timeout, and retries.

    Uses a per-thread :class:`requests.Session` so connections are kept alive
    and cookies persist across the requests a worker makes for one episode
    (helps when a hoster gates on a session/clearance cookie).

    Transient failures - connection errors, timeouts, and the HTTP statuses in
    ``_RETRY_STATUSES`` - are retried up to *retries* times, sleeping
    ``backoff * 2**attempt`` seconds between tries (0.5s, 1s, 2s by default).

    On success the ``Response`` is returned.  After the final attempt the last
    response is returned as-is when it carried a non-fatal but retryable status
    (so the caller's existing ``.text`` parsing still runs), or the last
    connection/timeout exception is raised - matching the old behaviour where a
    dead endpoint surfaced as an exception.  A pending cancellation stops the
    retry loop early so app shutdown isn't held up by backoff sleeps.
    """
    session = _session()
    last_exc: Exception | None = None
    resp: requests.Response | None = None
    for attempt in range(retries + 1):
        try:
            resp = session.get(url, headers=headers or HEADERS, timeout=timeout)
        except requests.RequestException as exc:
            last_exc = exc
            resp = None
        else:
            if resp.status_code not in _RETRY_STATUSES:
                if _is_sto_captcha(resp):
                    print("[s.to] Cloudflare captcha is blocking the way")
                    resp = cloudflare_workaround(url)
                return resp
        # Transient failure (exception or retryable status): back off and retry,
        # unless this was the last attempt or a cancellation is pending.
        if attempt < retries and not is_cancelled():
            sleep(backoff * (2 ** attempt))
        else:
            break

    if resp is not None:
        return resp
    raise last_exc


# One download at a time passes s.to's captcha (see cloudflare_workaround).
_captcha_lock = threading.Lock()
# How long Chrome is left alone after a failed try, and until when that lasts.
_CAPTCHA_PAUSE = 300.0  # seconds
_captcha_retry_at = 0.0


def _is_sto_captcha(resp: requests.Response) -> bool:
    """True when s.to answered a hoster link with its captcha page.

    That page comes as a normal HTTP 200 instead of the redirect to the hoster,
    and only tells the player on the episode page to show a Cloudflare captcha.
    """
    return (site_mirrors.canonical(urlsplit(resp.url).hostname) == "s.to"
            and "frameBridge" in resp.text)


def cloudflare_workaround(url: str) -> requests.Response:
    """Pass the captcha in front of the s.to link *url*, then ask for it again.

    The captcha is on the episode page, which s_to.get_provider_url puts behind
    the link's "#".  That page is opened in the hidden Chrome of browser_fetch,
    where Cloudflare's check normally passes by itself.

    Passing it counts for the whole PC, so parallel downloads take turns: the
    first one does it, the others find their link working again.  After a failed
    try Chrome is left alone for a while - otherwise every link of every episode
    would start it again for nothing.
    """
    global _captcha_retry_at
    with _captcha_lock:
        resp = _session().get(url, headers=HEADERS, timeout=15)
        if _is_sto_captcha(resp) and monotonic() >= _captcha_retry_at and not is_cancelled():
            browser_fetch.fetch(url.partition("#")[2], "s.to", captcha=True)
            resp = _session().get(url, headers=HEADERS, timeout=15)
            if _is_sto_captcha(resp):
                _captcha_retry_at = monotonic() + _CAPTCHA_PAUSE
                print("[s.to] the captcha could not be passed")
            else:
                print("[s.to] captcha passed")
        return resp


# Size of one ranged request in fetch_ranged().  Chunks this size come down at
# full speed even from hosts that throttle a single long-running connection.
RANGED_CHUNK_SIZE = 10 * 1024 * 1024


def _total_size(resp) -> int | None:
    """The full file size from a 206 response's ``Content-Range``, or None."""
    content_range = resp.headers.get("Content-Range", "")
    total = content_range.rsplit("/", 1)[-1] if "/" in content_range else ""
    return int(total) if total.isdigit() else None


def fetch_ranged(url: str, file_path: str, headers: dict | None = None,
                 chunk_size: int = RANGED_CHUNK_SIZE, timeout: int = 60) -> bool:
    """Download *url* to *file_path* as a run of ranged requests.

    Used for single-file hosts that throttle one connection reading the whole
    file (Blogger's googlevideo URLs) or that serve files large enough that a
    dropped connection should only cost one chunk (flixcloud's MKVs): every
    chunk goes through :func:`http_get`, so it is retried on its own.

    True only when every byte the server announced arrived, so a transfer cut
    short is never passed off as a finished episode.

    Progress (bytes so far of the announced size) goes to this thread's
    progress listener, see :func:`report_progress`.
    """
    total = None
    position = 0
    with open(file_path, "wb") as out:
        while total is None or position < total:
            if is_cancelled():
                return False
            resp = http_get(
                url,
                headers={**(headers or HEADERS),
                         "Range": f"bytes={position}-{position + chunk_size - 1}"},
                timeout=timeout,
            )
            if resp.status_code == 200:
                # The range was ignored and the whole file sent at once.
                out.write(resp.content)
                if resp.content:
                    report_progress(1.0)
                return bool(resp.content)
            if resp.status_code != 206 or not resp.content:
                return False
            total = _total_size(resp) or total
            out.write(resp.content)
            position += len(resp.content)
            if total is None:
                return False  # no size to check against - don't guess
            report_progress(position / total)
    return position == total


# ------------------------------------------------------------------
# Download progress
# ------------------------------------------------------------------
# Like the cancellation registry below, keyed by thread: a download worker
# sets a listener for its own thread, and whatever moves the bytes for it -
# run_ffmpeg, fetch_ranged, a provider's own segment loop - reports how far it
# has got without knowing anything about workers or Qt.

_progress = threading.local()


def set_progress_listener(listener) -> None:
    """Send this thread's download progress to *listener* (None to stop).

    *listener* is called in this thread with a fraction from 0.0 to 1.0, or
    with None when a new transfer starts whose size is not known yet.  It must
    be quick - it is called for every chunk - and must not raise.
    """
    _progress.listener = listener


def report_progress(fraction: float | None) -> None:
    """Report how far this thread's current transfer is: 0.0-1.0, or None for unknown."""
    listener = getattr(_progress, "listener", None)
    if listener is None:
        return
    if fraction is not None:
        fraction = 0.0 if fraction < 0 else 1.0 if fraction > 1 else fraction
    try:
        listener(fraction)
    except Exception:
        # Progress is decoration: it must never cost a download.
        pass


# ------------------------------------------------------------------
# Cooperative cancellation
# ------------------------------------------------------------------
# run_ffmpeg / ffprobe_height execute inside an EpisodeDownloadWorker's thread.
# They register their live subprocess here keyed by the worker's thread id, so
# the GUI thread can terminate an in-flight ffmpeg/ffprobe when the app is
# closing.  A per-thread "cancelled" flag also stops a subprocess that is just
# about to launch.  Worker threads clear their own flag at the start of each run
# so a recycled thread id never inherits a stale cancellation.

_active_procs: "dict[int, subprocess.Popen]" = {}
_cancelled_tids: set[int] = set()
_cancel_lock = threading.Lock()


def cancel(tid: int) -> None:
    """Mark thread *tid* cancelled and terminate any ffmpeg/ffprobe it is running.

    Safe to call from another thread (e.g. the GUI thread on close).
    """
    with _cancel_lock:
        _cancelled_tids.add(tid)
        proc = _active_procs.get(tid)
    if proc is not None:
        try:
            proc.terminate()
        except Exception:
            pass


def is_cancelled(tid: int | None = None) -> bool:
    """True if cancellation was requested for *tid* (default: current thread)."""
    if tid is None:
        tid = threading.get_ident()
    with _cancel_lock:
        return tid in _cancelled_tids


def clear_cancel(tid: int | None = None) -> None:
    """Clear the cancelled flag for *tid* (default: current thread)."""
    if tid is None:
        tid = threading.get_ident()
    with _cancel_lock:
        _cancelled_tids.discard(tid)


def _register_proc(proc) -> None:
    with _cancel_lock:
        _active_procs[threading.get_ident()] = proc


def _unregister_proc() -> None:
    with _cancel_lock:
        _active_procs.pop(threading.get_ident(), None)


# ------------------------------------------------------------------
# ffmpeg
# ------------------------------------------------------------------

# Switch for ffmpeg download diagnostics.  When True, a failed mux prints the
# tail of ffmpeg's stderr and each retry is announced - useful for debugging
# downloads that fall back to a lower quality/provider.  Off by default.  (The
# one-time "ffmpeg not found" message below is always shown regardless of this
# flag, since without ffmpeg nothing can download at all.)
FFMPEG_DEBUG = False

# Printed at most once per process so a missing ffmpeg doesn't spam the console.
_warned_no_ffmpeg = False
_warn_lock = threading.Lock()


def _note_ffmpeg_failure(cmd: list[str], output_path: str, returncode: int,
                         err: bytes | None, attempt: int, attempts: int) -> None:
    """Put a failed mux's reason into the bug-report log (not the console).

    ffmpeg's own error output is the only place that says *why* a stream would
    not download - an expired link, a 403 from the CDN, a broken segment - and
    unless FFMPEG_DEBUG is on it would be thrown away.  Progress lines are left
    out; the command line is noted once, on the first failure.
    """
    lines = [ln.strip() for ln in (err or b"").decode("utf-8", "replace").splitlines()]
    lines = [ln for ln in lines if ln and not ln.startswith(("frame=", "size="))]
    text = (f"[downloaders] ffmpeg attempt {attempt}/{attempts} failed "
            f"(exit code {returncode}) for {output_path}")
    if attempt == 1:
        text += "\n    command: " + subprocess.list2cmdline(cmd)
    session_log.note(text + "".join(f"\n    {ln}" for ln in lines[-15:]))


def tool_path(tool: str) -> str:
    """The ffmpeg/ffprobe executable downloads use (see :func:`_tool_path`)."""
    return _tool_path(tool)


def _tool_path(tool: str) -> str:
    """Resolve an ffmpeg/ffprobe executable.

    Prefers a binary shipped next to the app (base_dir); otherwise returns the
    bare name so the system PATH is searched.  Using the full path means the
    sidecar ffmpeg/ffprobe is found regardless of the process's working
    directory - which is not the exe's folder when launched from a shortcut.
    """
    for name in (f"{tool}.exe", tool):
        candidate = base_dir() / name
        if candidate.is_file():
            return str(candidate)
    return tool


_DURATION_RE = re.compile(rb"Duration:\s*(\d+):(\d{2}):(\d{2}(?:\.\d+)?)")
_OUT_TIME_RE = re.compile(r"-?\d+")


def _run_with_progress(proc: "subprocess.Popen") -> bytes:
    """Wait for an ffmpeg started with ``-progress pipe:1``; return its stderr.

    ffmpeg writes ``key=value`` lines to stdout - ``out_time_us`` says how far
    into the stream the copy is - and the length of the input to stderr
    (``Duration: 00:23:40.04``).  Together they give the percentage reported
    to this thread's progress listener.

    stderr is drained on a helper thread at the same time: left unread, its
    pipe would fill up and ffmpeg would stall writing to it.  All of it is
    kept and returned, so a failure is logged exactly as without progress.
    """
    chunks: list[bytes] = []
    duration: list[float] = []

    def drain_stderr() -> None:
        seen = b""
        while True:
            try:
                data = proc.stderr.read1(65536)
            except (OSError, ValueError):
                break
            if not data:
                break
            chunks.append(data)
            if not duration:
                seen = (seen + data)[-4096:]
                match = _DURATION_RE.search(seen)
                if match:
                    hours, minutes, seconds = match.groups()
                    total = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
                    if total > 0:
                        duration.append(total)

    reader = threading.Thread(target=drain_stderr, name="ffmpeg-stderr", daemon=True)
    reader.start()
    try:
        for raw in proc.stdout:
            key, _, value = raw.decode("ascii", "replace").strip().partition("=")
            if key == "out_time_us" and duration and _OUT_TIME_RE.fullmatch(value):
                report_progress(int(value) / 1_000_000 / duration[0])
            elif key == "progress" and value == "end":
                report_progress(1.0)
    except (OSError, ValueError):
        pass
    proc.wait()
    reader.join(timeout=5)
    return b"".join(chunks)


def _input_args(source: str, referer: str | None) -> list[str]:
    """``-i source`` with the input options in front of it.

    Input options apply only to the ``-i`` that follows them, so each network
    input of a mux gets its own copy.
    """
    args = []
    if referer:
        args += ["-headers", f"Referer: {referer}"]
    # Resilience for HTTP/HLS inputs: without these, ffmpeg aborts the entire
    # mux the first time a single segment request is dropped or reset.  A
    # local input file (e.g. segments a provider already downloaded itself)
    # rejects them, so they are only added for URLs.
    if source.startswith(("http://", "https://")):
        args += ["-reconnect", "1", "-reconnect_streamed", "1",
                 "-reconnect_on_network_error", "1", "-reconnect_delay_max", "5"]
    return args + ["-i", source]


def run_ffmpeg(target_url: str, download_path: str, file_name: str,
               referer: str | None = None, attempts: int = 3,
               retry_delay: float = 2.0,
               extra_inputs: list[str] | None = None,
               output_args: list[str] | None = None,
               progress: bool = True,
               audio_url: str | None = None) -> bool:
    """Mux *target_url* into ``download_path/file_name`` with ffmpeg.

    Returns True on success, False on any failure.  Creates the (possibly
    nested) destination directory, cleans up a partial file on error, and
    reports a missing ffmpeg once.

    The mux is retried up to *attempts* times.  These hosters serve segments
    from a bandwidth-capped, IP-locked CDN, and under several concurrent 1080p
    downloads a segment occasionally arrives truncated/misaligned - ffmpeg then
    aborts with "Invalid data found" or a timestamp discontinuity.  That failure
    is intermittent (re-downloading the same URL usually comes down clean), so
    retrying the same stream recovers the wanted quality instead of immediately
    dropping to a lower tier or another provider.  The wait between attempts
    grows each time (``retry_delay × attempt`` → 2s, 4s, …) so later attempts
    land after some concurrent downloads have finished and bandwidth has freed
    up.

    *referer* adds an HTTP ``Referer`` header to the ffmpeg request, which some
    hosters require.  Vidoza/VOE don't need it, so it defaults to None.

    *extra_inputs* are further ``-i`` inputs (e.g. subtitle files) and
    *output_args* extra output options placed after ``-c copy`` (e.g. the
    ``-map``/``-metadata`` options that go with those inputs).

    *audio_url* is the sound for a *target_url* that is video only: an HLS
    variant whose audio is a separate rendition (``HlsVariant.audio_url``).
    It becomes input 1, so *extra_inputs* then start at input 2, and the
    output takes the video of input 0 and the audio of input 1.  Both keep
    their original timestamps (``-copyts``) and are shifted together, so the
    sound stays in sync: with the default per-input shift to zero, a video
    track that starts a few frames after its audio (VOE's start 83 ms apart)
    would lose that gap and play out of sync.

    When *target_url* is a network stream, how far the copy has got is
    reported to this thread's progress listener (:func:`report_progress`).
    A local input - the remux of a file a provider fetched itself, which
    reported its own progress while fetching - reports nothing, and neither
    does a call with ``progress=False``.
    """
    global _warned_no_ffmpeg

    output_path = path.join(download_path, file_name)
    try:
        makedirs(download_path, exist_ok=True)
    except OSError:
        pass

    is_network = target_url.startswith(("http://", "https://"))
    track = progress and is_network

    cmd = [_tool_path("ffmpeg")]
    if track:
        # Machine-readable progress on stdout instead of the stats line.
        cmd += ["-nostats", "-progress", "pipe:1"]
    if audio_url:
        # Keep both inputs on their shared timeline (see the docstring).
        cmd += ["-copyts"]
    cmd += _input_args(target_url, referer)
    if audio_url:
        cmd += _input_args(audio_url, referer)
    for extra in extra_inputs or []:
        cmd += ["-i", extra]
    cmd += ["-c", "copy"]
    if audio_url:
        # Not "1:a:0?": a rendition without sound must fail the mux, so the
        # worker moves on instead of keeping a silent episode.  make_zero then
        # moves the whole file to start at 0, both tracks by the same amount.
        cmd += ["-map", "0:v:0", "-map", "1:a:0", "-avoid_negative_ts", "make_zero"]
    cmd += [*(output_args or []), "-nostdin", output_path]

    for attempt in range(1, attempts + 1):
        # Bail before launching if this worker thread was already cancelled.
        if is_cancelled():
            return False

        if track:
            # A new attempt starts from the beginning of the stream.
            report_progress(None)
        try:
            proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE if track else subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
        except FileNotFoundError:
            # ffmpeg itself could not be launched - not installed / not on PATH
            # (surfaces as "[WinError 2]" on Windows).  Retrying won't help, so
            # report once and fail clean.
            with _warn_lock:
                if not _warned_no_ffmpeg:
                    print("[downloaders] ffmpeg was not found. Install ffmpeg and make sure "
                          "it is on your PATH - downloads cannot run without it.")
                    _warned_no_ffmpeg = True
            return False

        # Register so cancel() can terminate this mux from the GUI thread, then
        # re-check in case cancellation landed between the guard and registration.
        _register_proc(proc)
        if is_cancelled():
            try:
                proc.terminate()
            except Exception:
                pass
        try:
            if track:
                err = _run_with_progress(proc)
            else:
                _out, err = proc.communicate()
        finally:
            _unregister_proc()

        if proc.returncode == 0:
            return True

        # Failed - remove the partial file before retrying or giving up (and so
        # a cancelled download leaves nothing half-written behind).
        if path.exists(output_path):
            try:
                remove(output_path)
            except OSError:
                pass

        # A cancellation isn't a real failure: don't log it or retry.
        if is_cancelled():
            return False

        _note_ffmpeg_failure(cmd, output_path, proc.returncode, err, attempt, attempts)

        # Surface the tail of ffmpeg's stderr (when enabled) so a failed
        # download is diagnosable instead of silently becoming a fallback.
        if FFMPEG_DEBUG and err:
            tail = err.decode("utf-8", "ignore").strip().splitlines()[-4:]
            label = f"attempt {attempt}/{attempts}" if attempts > 1 else "run"
            print(f"[downloaders] ffmpeg {label} failed for {output_path}:")
            for ln in tail:
                print(f"    {ln}")

        if attempt < attempts:
            if FFMPEG_DEBUG:
                print(f"[downloaders] retrying {file_name} (attempt {attempt + 1}/{attempts})…")
            # Grow the wait each attempt so later tries land after some of the
            # concurrent downloads have finished and freed up bandwidth.
            sleep(retry_delay * attempt)

    return False


def write_sidecar_srt(source: str, download_path: str, file_name: str,
                      map_args: list[str] | None = None) -> bool:
    """Save subtitles as ``<episode>.srt`` next to the video *file_name*.

    Many players - Windows' Media Player among them - ignore subtitle tracks
    embedded in an MP4 but load an .srt with the same name.  It is written as
    UTF-8 with a BOM so Windows players don't garble accented characters.

    *source* is a subtitle file, or a media file together with *map_args*
    naming the subtitle stream to take from it (e.g. ``["-map", "0:s:2"]``).
    """
    srt_name = path.splitext(file_name)[0] + ".srt"
    srt_path = path.join(download_path, srt_name)
    # A leftover .srt would make ffmpeg refuse to write the new one.
    try:
        remove(srt_path)
    except OSError:
        pass

    # No progress: the episode itself is already complete, and a subtitle
    # file arriving must not send its bar back to zero.
    if not run_ffmpeg(source, download_path, srt_name, attempts=1,
                      output_args=[*(map_args or []), "-c:s", "srt"], progress=False):
        print(f"[downloaders] could not save subtitles as {srt_name}")
        return False
    try:
        with open(srt_path, "rb") as f:
            data = f.read()
        if not data.startswith(codecs.BOM_UTF8):
            with open(srt_path, "wb") as f:
                f.write(codecs.BOM_UTF8 + data)
    except OSError:
        return False
    return True


# ------------------------------------------------------------------
# ffprobe - resolution detection for single-stream hosts
# ------------------------------------------------------------------
# HLS hosters (VOE, Vidmoly) advertise every rendition in their master
# playlist, so the worker can ask for an exact tier and get None back when it
# isn't offered.  Single-MP4 hosters (Doodstream, SpeedFiles, a lone-source
# Vidoza) expose no such metadata: without help they accept whatever tier the
# worker happens to be on and "succeed", short-circuiting the quality sweep
# before a genuinely higher-resolution provider is tried.
#
# ffprobe (shipped alongside ffmpeg) closes that gap.  It reads only the MP4
# header over HTTP range requests - not the whole file - and reports the video
# height, which we bucket into a tier.  Results are cached so the worker's
# repeated per-tier calls probe at most once per stream.

_UNSET = object()
UNSET = _UNSET  # public sentinel: "no probe cached for this key yet"

_probe_cache: dict[str, "int | None"] = {}
_probe_cache_lock = threading.Lock()
_warned_no_ffprobe = False


def cached_height(cache_key: str):
    """Return a previously probed height for *cache_key*, or ``UNSET``.

    Lets a caller decide whether it still needs to resolve a stream URL before
    probing - on a cache hit it can skip the resolve entirely.
    """
    with _probe_cache_lock:
        return _probe_cache.get(cache_key, _UNSET)


def store_height(cache_key: str, height: "int | None") -> None:
    """Remember a probed *height* (possibly None) for *cache_key*."""
    with _probe_cache_lock:
        _probe_cache[cache_key] = height


def ffprobe_height(stream_url: str, referer: str | None = None) -> "int | None":
    """Return the video pixel height of *stream_url* via ffprobe, or None.

    Reads only the file header (a few range requests), never the whole video.
    Returns None when ffprobe is missing, the probe times out/fails, or no
    video stream is found; callers treat None as "undetermined" and fall back
    to a best-effort download.  *referer* mirrors what ``run_ffmpeg`` sends so
    the probe and the eventual download are seen identically by the hoster.
    """
    global _warned_no_ffprobe
    if not stream_url:
        return None

    cmd = [_tool_path("ffprobe"), "-v", "error"]
    if referer:
        cmd += ["-headers", f"Referer: {referer}\r\n"]
    cmd += [
        "-select_streams", "v:0",
        "-show_entries", "stream=height",
        "-of", "default=noprint_wrappers=1:nokey=1",
        "-i", stream_url,
    ]

    if is_cancelled():
        return None

    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        # ffprobe absent (e.g. a stripped ffmpeg build).  Degrade gracefully:
        # without a probe these hosters behave as before (accept-as-asked).
        with _warn_lock:
            if not _warned_no_ffprobe:
                print("[downloaders] ffprobe was not found (it ships with ffmpeg). "
                      "Quality pre-checks for single-stream hosts are disabled; "
                      "downloads will still run.")
                _warned_no_ffprobe = True
        return None
    except OSError:
        return None

    _register_proc(proc)
    if is_cancelled():
        try:
            proc.terminate()
        except Exception:
            pass
    try:
        out, _err = proc.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            proc.communicate()
        except Exception:
            pass
        return None
    except (subprocess.SubprocessError, OSError):
        return None
    finally:
        _unregister_proc()

    for line in (out or b"").decode("utf-8", "ignore").splitlines():
        line = line.strip()
        if line.isdigit():
            return int(line)
    return None


def tier_blocks(height: "int | None", requested_quality: str | None) -> bool:
    """True when a probed *height* should be SKIPPED for *requested_quality*.

    A single-stream downloader calls this and returns failure when it's True,
    so the worker moves on to the next provider/tier.  Returns False (i.e.
    "go ahead and download") when no specific tier was requested or the height
    couldn't be determined - preserving best-effort behaviour in those cases.
    """
    if not requested_quality or height is None:
        return False
    return height_to_tier(height) != requested_quality


def ffprobe_streams(source: str, user_agent: str = USER_AGENT) -> list[dict]:
    """Every stream of *source* (a URL or a local file) as ffprobe reports it.

    Each entry carries ``index``, ``codec_type``, ``codec_name``, ``width`` /
    ``height`` for video, ``tags`` (``language``, ``title``) and
    ``disposition`` (``default``).  For a URL only the file header is read,
    over range requests, so this is cheap even for a gigabyte-sized file.

    Returns ``[]`` when ffprobe is missing, times out or fails - callers treat
    that as "streams unknown".
    """
    if not source or is_cancelled():
        return []

    cmd = [_tool_path("ffprobe"), "-v", "error"]
    # An input option for the http protocol only: a local file rejects it.
    if source.startswith(("http://", "https://")) and user_agent:
        cmd += ["-user_agent", user_agent]
    cmd += [
        "-show_entries",
        "stream=index,codec_type,codec_name,width,height"
        ":stream_tags=language,title:stream_disposition=default",
        "-of", "json",
        "-i", source,
    ]

    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except (FileNotFoundError, OSError):
        return []

    _register_proc(proc)
    if is_cancelled():
        try:
            proc.terminate()
        except Exception:
            pass
    try:
        out, _err = proc.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            proc.communicate()
        except Exception:
            pass
        return []
    except (subprocess.SubprocessError, OSError):
        return []
    finally:
        _unregister_proc()

    if proc.returncode != 0:
        return []
    try:
        streams = json.loads((out or b"").decode("utf-8", "ignore")).get("streams")
    except (ValueError, AttributeError):
        return []
    return [s for s in streams if isinstance(s, dict)] if isinstance(streams, list) else []


# ------------------------------------------------------------------
# HLS master playlist parsing (used by HLS providers such as VOE)
# ------------------------------------------------------------------

@dataclass(frozen=True)
class HlsVariant:
    """One quality of an HLS stream, as the URLs ffmpeg has to read for it.

    ``url`` is the variant's media playlist.  ``audio_url`` is set when the
    variant's sound is a separate audio rendition (``#EXT-X-MEDIA:TYPE=AUDIO``
    with a URI) rather than part of ``url``.  ``url`` is then video only, and
    downloading it alone gives an episode without sound: hand both to
    :func:`run_ffmpeg`.  None means the sound is in ``url`` itself, which is
    also how a provider wraps a plain single-file link.
    """
    url: str
    audio_url: str | None = None


def parse_hls_master(text: str, base_url: str) -> dict[str, HlsVariant]:
    """Parse an HLS master playlist into ``{quality_tier: HlsVariant}``.

    Tries the ``m3u8`` library first (more tolerant of attribute ordering and
    formatting quirks) and falls back to a small built-in parser when the
    library isn't installed, errors, or finds nothing.  Both paths produce the
    same result: the highest-bandwidth variant per tier, resolution-less
    variants skipped (they can't be bucketed into a tier), each with the
    separate audio it plays with (see :func:`_audio_rendition_url`).

    Returns an empty dict when *text* is a single-quality media playlist rather
    than a master (no ``#EXT-X-STREAM-INF`` renditions).
    """
    variants = _parse_hls_master_m3u8(text, base_url)
    if not variants:  # library unavailable/errored (None) or found nothing ({})
        variants = _parse_hls_master_regex(text, base_url)
    return variants


def _audio_rendition_url(renditions: list[dict], group: str | None,
                         base_url: str) -> str | None:
    """URL of the separate audio a variant naming the ``AUDIO`` *group* plays with.

    *renditions* are the master's ``#EXT-X-MEDIA`` attribute dicts.  The
    group's DEFAULT=YES rendition is the one a player starts with (else its
    AUTOSELECT=YES one, else its first).  None when the variant names no group,
    the group isn't declared, or that rendition has no URI - its sound is then
    muxed into the variant's own playlist.
    """
    if not group:
        return None
    candidates = [r for r in renditions
                  if str(r.get("TYPE") or "").upper() == "AUDIO"
                  and r.get("GROUP-ID") == group]
    if not candidates:
        return None
    chosen = next(
        (r for r in candidates if str(r.get("DEFAULT") or "").upper() == "YES"),
        next((r for r in candidates if str(r.get("AUTOSELECT") or "").upper() == "YES"),
             candidates[0]),
    )
    uri = chosen.get("URI")
    return urljoin(base_url, uri) if uri else None


def _parse_hls_master_m3u8(text: str, base_url: str) -> dict[str, HlsVariant] | None:
    """Parse with the ``m3u8`` library, or return None to signal "fall back".

    Returns a ``{tier: HlsVariant}`` dict on success (possibly empty for a
    media playlist) and None when the library is missing or raises, so the
    caller knows to try the regex parser instead.
    """
    try:
        import m3u8
    except ImportError:
        return None
    try:
        playlist = m3u8.loads(text)
        renditions = [
            {"TYPE": m.type, "GROUP-ID": m.group_id, "DEFAULT": m.default,
             "AUTOSELECT": m.autoselect, "URI": m.uri}
            for m in playlist.media
        ]
    except Exception:
        return None

    best: dict[str, tuple[int, HlsVariant]] = {}
    for variant in playlist.playlists:
        info = getattr(variant, "stream_info", None)
        resolution = getattr(info, "resolution", None) if info else None
        if not resolution:
            continue  # no height ⇒ can't map to a tier (matches regex parser)
        tier = height_to_tier(int(resolution[1]))
        bw = getattr(info, "bandwidth", 0) or 0
        found = HlsVariant(
            url=urljoin(base_url, variant.uri),
            audio_url=_audio_rendition_url(renditions, getattr(info, "audio", None), base_url),
        )
        if tier not in best or bw > best[tier][0]:
            best[tier] = (bw, found)
    return {tier: found for tier, (_bw, found) in best.items()}


# One attribute of an HLS tag's attribute list: KEY=value or KEY="value".  A
# quoted value may itself hold commas and "=" (VOE's URIs carry both).
_HLS_ATTRIBUTE = re.compile(r'([A-Z0-9-]+)=("[^"]*"|[^,]*)')


def _hls_attributes(line: str) -> dict[str, str]:
    """The attributes of an HLS tag *line*, e.g. ``#EXT-X-MEDIA:...``, unquoted."""
    _tag, _, attributes = line.partition(":")
    return {key: value.strip('"') for key, value in _HLS_ATTRIBUTE.findall(attributes)}


def _parse_hls_master_regex(text: str, base_url: str) -> dict[str, HlsVariant]:
    """Built-in fallback parser (no third-party dependency).

    Scans for ``#EXT-X-STREAM-INF`` rendition entries, reads RESOLUTION/
    BANDWIDTH, and keeps the highest-bandwidth variant per tier, with the
    separate audio of its ``AUDIO`` group from the ``#EXT-X-MEDIA`` entries.
    """
    variants: dict[str, tuple[int, HlsVariant]] = {}
    lines = text.splitlines()
    renditions = [_hls_attributes(line.strip()) for line in lines
                  if line.strip().startswith("#EXT-X-MEDIA:")]
    for i, line in enumerate(lines):
        if not line.startswith("#EXT-X-STREAM-INF"):
            continue
        res_m = re.search(r"RESOLUTION=\d+x(\d+)", line)
        if not res_m:
            continue
        bw_m = re.search(r"BANDWIDTH=(\d+)", line)
        # The variant URI is the next non-comment, non-empty line.
        url_line = None
        for j in range(i + 1, len(lines)):
            cand = lines[j].strip()
            if cand and not cand.startswith("#"):
                url_line = cand
                break
        if not url_line:
            continue
        tier = height_to_tier(int(res_m.group(1)))
        bw = int(bw_m.group(1)) if bw_m else 0
        found = HlsVariant(
            url=urljoin(base_url, url_line),
            audio_url=_audio_rendition_url(
                renditions, _hls_attributes(line).get("AUDIO"), base_url),
        )
        if tier not in variants or bw > variants[tier][0]:
            variants[tier] = (bw, found)
    return {tier: found for tier, (_bw, found) in variants.items()}