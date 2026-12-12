"""Flixcloud (reanime.cz) downloader.

reanime.cz plays every episode through flixcloud.cc's embed player
(``https://flixcloud.cc/e/<access_id>``).  The player keeps its stream address
deliberately obscured, and this module leaves it alone.  It uses the host's own
public download page for the same video instead (``/d/<access_id>``, the page
behind its "Get Download Link" button), walking the same steps that page does:

    /d/<id>/__data.json             →  file id, resolution, download base + token
    {base}/download/<file>/progress →  server-sent events until the file is ready
    {base}/download/<file>?token=…  →  the episode as one MKV (Range requests work)

The token is tied to the address that asked for it and expires after six hours,
so a resolution is only reused briefly and is dropped when a download fails,
letting a retried episode ask for a fresh one.  A file nobody has fetched before
is built on demand: its progress events report "queued" → "building" →
"uploading" → "ready", which can take a few minutes.

The MKV carries the Japanese audio, the English dub as a second audio track once
the episode is dubbed, and the episode's subtitles as separate soft tracks in
many languages.  ``pages/reanime_cz.py`` names what it wants in the fragment:

    https://flixcloud.cc/d/<id>#audio=eng                    (English Dub)
    https://flixcloud.cc/d/<id>#audio=jpn&subtitles=spa-la   (a sub language)

Subtitle codes are the keys of ``Vidstream.SUBTITLE_LANGUAGES``.  The wanted
audio becomes the first, default track and the other audio track is kept behind
it, so a dubbed episode stays dual-audio.  The wanted subtitles are embedded as
the default mov_text track and also saved as a same-named .srt, just as
``downloaders/Vidstream.py`` does.  The tracks are checked against the file's
header *before* it is downloaded, so a missing language never costs a gigabyte.

Quality: each episode is a single file at one resolution, so :func:`download`
returns ``False`` when it is asked for any other tier, and
``EpisodeDownloadWorker`` steps down to the next one, as with the other
single-file hosts.
"""

import json
import os
import re
import threading
from time import monotonic, sleep
from typing import NamedTuple
from urllib.parse import parse_qs, urlencode, urlsplit

import requests

from downloaders import common
from downloaders.Vidstream import SUBTITLE_LANGUAGES

HOST = "https://flixcloud.cc"

# The embed's data is asked for as the site embedding it would.
_SITE_REFERER = "https://reanime.cz/"

# How long a resolved download token is reused.  It is valid for six hours, but
# the worker only needs it for the time it spends on one episode.
_RESOLVE_TTL = 1800.0

# Waiting for the host to prepare a file.  Every new connection to the progress
# stream starts with the file's current state, so a stream that goes quiet is
# simply reopened; one that keeps failing without saying anything is given up.
_PREPARE_TIMEOUT = 30 * 60.0
_PROGRESS_READ_TIMEOUT = 20
_PROGRESS_FAILURES = 5

# Audio language tags (ISO 639-2 and the 639-1 forms some files carry).
_AUDIO_TAGS = {"eng": ("eng", "en"), "jpn": ("jpn", "ja")}

# A subtitle stream's language tag → the language name the embed's own labels
# start with.  Stream labels are rebuilt as "<name> (<title>)" so that
# Vidstream.SUBTITLE_LANGUAGES' tests read them exactly like the embed's.
_LANGUAGE_NAMES = {
    "eng": "English", "en": "English",
    "ger": "German", "deu": "German", "de": "German",
    "fre": "French", "fra": "French", "fr": "French",
    "spa": "Spanish", "es": "Spanish",
    "por": "Portuguese", "pt": "Portuguese",
    "ind": "Indonesian", "id": "Indonesian",
    "tha": "Thai", "th": "Thai",
    "vie": "Vietnamese", "vi": "Vietnamese",
}

# Tracks that only carry part of the dialogue ("Forced", "Signs & Songs") are
# never what a sub language means.
_PARTIAL_RE = re.compile(r"\b(forced|signs?|songs?)\b")
# Complete tracks that are only a second choice next to the plain one.
_SECONDARY_RE = re.compile(r"\b(cc|sdh|dubtitle|ai|commentary)\b")

# Subtitle codecs ffmpeg can turn into mov_text and .srt.  Picture-based tracks
# (PGS, VobSub) cannot be, so they are not candidates.
_TEXT_SUBTITLES = {"ass", "ssa", "subrip", "srt", "webvtt", "mov_text", "text"}


class _Resolved(NamedTuple):
    file_id: str
    download_url: str
    progress_url: str
    height: "int | None"


# Per-process caches, so the worker's language × quality loop doesn't resolve,
# prepare or probe the same file once per combination.
_resolved: dict[str, tuple[float, _Resolved]] = {}
_streams_cache: dict[str, list[dict]] = {}
_labels_cache: dict[str, list[str]] = {}
_cache_lock = threading.Lock()


# ----------------------------------------------------------------------
# URLs
# ----------------------------------------------------------------------

def access_id_from_link(link: str) -> str | None:
    """The video id in a flixcloud embed or download link, or None.

    ``https://flixcloud.cc/e/rjyccuaq8h5n?v=1`` → ``"rjyccuaq8h5n"``.
    """
    parts = urlsplit(link or "")
    host = (parts.hostname or "").lower()
    if host != "flixcloud.cc" and not host.endswith(".flixcloud.cc"):
        return None
    segments = [s for s in parts.path.split("/") if s]
    if len(segments) >= 2 and segments[0] in ("e", "d") and segments[1].isalnum():
        return segments[1]
    return None


def download_url(access_id: str, audio: str, subtitles: str | None = None) -> str:
    """The URL a page hands to :func:`download` for one language."""
    fragment = {"audio": audio}
    if subtitles:
        fragment["subtitles"] = subtitles
    return f"{HOST}/d/{access_id}#{urlencode(fragment)}"


_TOKEN_RE = re.compile(r"(token=)[^&\s'\"]+")


def _redact(message) -> str:
    """*message* with any download token blanked out.

    A failed request's error names the URL it asked for, and the token in it
    identifies the user's connection - not something for a log that may be
    shared in a bug report.
    """
    return _TOKEN_RE.sub(r"\1…", str(message))


def _split_url(url: str) -> tuple[str | None, str, str | None]:
    """``(access_id, audio, subtitle_code)`` from a :func:`download_url` URL."""
    bare, _, fragment = url.partition("#")
    params = parse_qs(fragment)
    audio = (params.get("audio") or ["jpn"])[0]
    codes = params.get("subtitles")
    return access_id_from_link(bare), audio, codes[0] if codes else None


# ----------------------------------------------------------------------
# SvelteKit page data
# ----------------------------------------------------------------------

def _unflatten(values: list):
    """Rebuild the object a SvelteKit ``__data.json`` node carries.

    SvelteKit serialises it with devalue: one flat list in which the first
    entry is the root and every value inside an object or array is the index of
    another entry.  Negative indices are devalue's markers for undefined, holes
    and special numbers - none of which this module needs - so they become None,
    as do typed entries (``["Date", …]`` and the like).
    """
    built: dict[int, object] = {}

    def build(index):
        if not isinstance(index, int) or not 0 <= index < len(values):
            return None
        if index in built:
            return built[index]
        value = values[index]
        if isinstance(value, dict):
            obj: dict = {}
            built[index] = obj
            for key, child in value.items():
                obj[key] = build(child)
            return obj
        if isinstance(value, list):
            if value and isinstance(value[0], str):
                built[index] = None
                return None
            items: list = []
            built[index] = items
            items.extend(build(child) for child in value)
            return items
        built[index] = value
        return value

    return build(0) if values else None


def _page_data(url: str, key: str, referer: str | None = None) -> dict | None:
    """The node of the SvelteKit page data at *url* that holds *key*, or None."""
    headers = {**common.HEADERS, "Accept": "application/json"}
    if referer:
        headers["Referer"] = referer
    try:
        resp = common.http_get(url, headers=headers, timeout=20)
        if resp.status_code != 200:
            return None
        payload = resp.json()
    except Exception:
        return None

    nodes = payload.get("nodes") if isinstance(payload, dict) else None
    for node in nodes if isinstance(nodes, list) else []:
        if isinstance(node, dict) and node.get("type") == "data":
            data = _unflatten(node.get("data") or [])
            if isinstance(data, dict) and key in data:
                return data
    return None


# ----------------------------------------------------------------------
# Download page → file
# ----------------------------------------------------------------------

def _height(resolution) -> "int | None":
    """``"1080p"`` → 1080; None when the page gives no usable resolution."""
    match = re.search(r"(\d{3,4})p", str(resolution or ""))
    if match:
        return int(match.group(1))
    return 2160 if "4k" in str(resolution or "").lower() else None


def _resolve(access_id: str) -> _Resolved | None:
    """The download and progress URLs for *access_id* (briefly cached)."""
    with _cache_lock:
        cached = _resolved.get(access_id)
        if cached and monotonic() - cached[0] < _RESOLVE_TTL:
            return cached[1]

    data = _page_data(f"{HOST}/d/{access_id}/__data.json", "download",
                      referer=f"{HOST}/d/{access_id}")
    if data is None:
        return None
    video = data.get("video") if isinstance(data.get("video"), dict) else {}
    dl = data.get("download") if isinstance(data.get("download"), dict) else {}
    file_id, base, token = video.get("fileId"), dl.get("base"), dl.get("token")
    if not (isinstance(file_id, str) and file_id
            and isinstance(base, str) and base.startswith("http")
            and isinstance(token, str) and token):
        return None

    query = urlencode({"token": token})
    base = base.rstrip("/")
    resolved = _Resolved(
        file_id=file_id,
        download_url=f"{base}/download/{file_id}?{query}",
        progress_url=f"{base}/download/{file_id}/progress?{query}",
        height=_height(video.get("resolution")),
    )
    with _cache_lock:
        _resolved[access_id] = (monotonic(), resolved)
    return resolved


def _forget(access_id: str) -> None:
    """Drop a cached resolution so the next attempt asks for a fresh token."""
    with _cache_lock:
        _resolved.pop(access_id, None)
        _streams_cache.pop(access_id, None)


def _wait(seconds: float) -> bool:
    """Sleep up to *seconds*, waking early on cancellation.  False if cancelled."""
    deadline = monotonic() + seconds
    while monotonic() < deadline:
        if common.is_cancelled():
            return False
        sleep(min(0.5, max(0.0, deadline - monotonic())))
    return not common.is_cancelled()


def _wait_ready(resolved: _Resolved, label: str) -> bool:
    """Follow the progress stream until the host has the file ready.

    Opening the stream is what the download page does when its button is
    clicked; the host then builds the file if it doesn't have it yet.
    """
    deadline = monotonic() + _PREPARE_TIMEOUT
    failures = 0
    last_state = None
    headers = {**common.HEADERS, "Accept": "text/event-stream"}
    while True:
        if common.is_cancelled():
            return False
        if monotonic() > deadline:
            print(f"[Flixcloud] {label} was not ready after "
                  f"{int(_PREPARE_TIMEOUT // 60)} minutes - giving up")
            return False
        got_event = False
        try:
            with requests.get(resolved.progress_url, headers=headers, stream=True,
                              timeout=(15, _PROGRESS_READ_TIMEOUT)) as resp:
                if resp.status_code != 200:
                    print(f"[Flixcloud] {label}: preparation refused (HTTP {resp.status_code})")
                    return False
                for line in resp.iter_lines(decode_unicode=True):
                    if common.is_cancelled():
                        return False
                    if not line or not line.startswith("data:"):
                        continue
                    try:
                        event = json.loads(line[5:].strip())
                    except ValueError:
                        continue
                    if not isinstance(event, dict):
                        continue
                    got_event = True
                    status = event.get("status")
                    if status == "ready":
                        return True
                    if status == "failed":
                        print(f"[Flixcloud] {label}: the host could not prepare the "
                              f"file ({event.get('error') or 'no reason given'})")
                        return False
                    percent = event.get("percent")
                    state = (status, int(percent) // 10 if isinstance(percent, (int, float)) else None)
                    if state != last_state:
                        last_state = state
                        shown = f" {int(percent)}%" if isinstance(percent, (int, float)) else ""
                        print(f"[Flixcloud] preparing {label}: {status}{shown}")
                    if monotonic() > deadline:
                        break
        except requests.RequestException:
            pass

        failures = 0 if got_event else failures + 1
        if failures >= _PROGRESS_FAILURES:
            print(f"[Flixcloud] {label}: lost the preparation progress stream")
            return False
        if not _wait(2.0):
            return False


def _streams(access_id: str, resolved: _Resolved) -> list[dict]:
    """The file's streams, read from its header (cached per video)."""
    with _cache_lock:
        cached = _streams_cache.get(access_id)
    if cached is not None:
        return cached
    streams = common.ffprobe_streams(resolved.download_url)
    if streams:
        with _cache_lock:
            _streams_cache[access_id] = streams
    return streams


# ----------------------------------------------------------------------
# Track selection
# ----------------------------------------------------------------------

def _tag(stream: dict, name: str) -> str:
    tags = stream.get("tags") if isinstance(stream.get("tags"), dict) else {}
    return str(tags.get(name) or "").strip()


def _audio_order(streams: list[dict], wanted: str) -> list[int] | None:
    """Audio stream positions (as in ``0:a:N``), the *wanted* language first.

    None when the file has no such audio - an "eng" request on an episode that
    isn't dubbed.  Untagged audio is taken as Japanese, since a file that only
    has the original audio rarely bothers to label it.
    """
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    tags = _AUDIO_TAGS.get(wanted, (wanted,))
    first = next((i for i, s in enumerate(audio) if _tag(s, "language").lower() in tags), None)
    if first is None and wanted == "jpn":
        first = next(
            (i for i, s in enumerate(audio)
             if _tag(s, "language").lower() not in _AUDIO_TAGS["eng"]),
            None,
        )
    if first is None:
        return None
    return [first] + [i for i in range(len(audio)) if i != first]


def _is_wanted_label(label: str, code: str) -> bool:
    """True when a lower-cased subtitle *label* is a complete *code* track."""
    language = SUBTITLE_LANGUAGES.get(code)
    return bool(language) and language[2](label) and not _PARTIAL_RE.search(label)


def _subtitle_position(streams: list[dict], code: str) -> int | None:
    """Subtitle stream position (as in ``0:s:N``) of the best *code* track.

    Among the complete tracks in that language the one flagged as default wins,
    then one that isn't closed captions or machine-made, then the first.
    """
    subtitles = [s for s in streams if s.get("codec_type") == "subtitle"]
    candidates = []
    for position, stream in enumerate(subtitles):
        if str(stream.get("codec_name") or "").lower() not in _TEXT_SUBTITLES:
            continue
        name = _LANGUAGE_NAMES.get(_tag(stream, "language").lower())
        if not name:
            continue
        title = _tag(stream, "title")
        label = (f"{name} ({title})" if title else name).lower()
        if not _is_wanted_label(label, code):
            continue
        disposition = stream.get("disposition") if isinstance(stream.get("disposition"), dict) else {}
        candidates.append((not disposition.get("default"), bool(_SECONDARY_RE.search(label)), position))
    return min(candidates)[2] if candidates else None


def _embed_subtitle_labels(access_id: str) -> list[str] | None:
    """The embed's subtitle labels, lower-cased (cached); None if unreadable."""
    with _cache_lock:
        cached = _labels_cache.get(access_id)
    if cached is not None:
        return cached

    data = _page_data(f"{HOST}/e/{access_id}/__data.json?v=1", "subtitles",
                      referer=_SITE_REFERER)
    if data is None:
        return None
    labels = [
        str(track.get("language") or "").strip().lower()
        for track in data.get("subtitles") or []
        if isinstance(track, dict)
    ]
    with _cache_lock:
        _labels_cache[access_id] = labels
    return labels


def subtitle_available(access_id: str, code: str) -> bool:
    """True when the video has a complete subtitle track for *code*.

    Read from the embed's own data (its subtitle list), which costs one small
    request and no preparation of the file.  When that list can't be read the
    answer is yes: :func:`download` checks the file itself before fetching it.
    """
    if code not in SUBTITLE_LANGUAGES:
        return False
    labels = _embed_subtitle_labels(access_id)
    if labels is None:
        return True
    return any(_is_wanted_label(label, code) for label in labels)


def _output_args(audio_order: list[int], subtitle_position: int | None,
                 code: str | None) -> list[str]:
    """ffmpeg output options for the MP4: video, audio in order, subtitles."""
    args = ["-map", "0:v:0"]
    for position in audio_order:
        args += ["-map", f"0:a:{position}"]
    for index in range(len(audio_order)):
        args += [f"-disposition:a:{index}", "default" if index == 0 else "0"]
    if subtitle_position is not None and code in SUBTITLE_LANGUAGES:
        iso, name, _matches = SUBTITLE_LANGUAGES[code]
        args += [
            "-map", f"0:s:{subtitle_position}",
            "-c:s", "mov_text",
            "-metadata:s:s:0", f"language={iso}",
            # MP4 players read the track name from the handler name.  (A
            # "title" tag would be written as a malformed udta box some
            # players reject.)
            "-metadata:s:s:0", f"handler_name={name}",
            "-disposition:s:0", "default",
        ]
    return args


# ----------------------------------------------------------------------
# Public entry point
# ----------------------------------------------------------------------

def download(url, download_path, file_name, quality=None):
    """Download one episode from a :func:`download_url` URL.

    Returns True on success and False on any failure - including when
    *quality* isn't the file's resolution or the file lacks the requested
    audio or subtitles, which lets the worker try the next tier or language.
    """
    access_id = None
    try:
        access_id, audio, code = _split_url(url)
        if not access_id:
            return False
        resolved = _resolve(access_id)
        if resolved is None:
            return False
        if common.tier_blocks(resolved.height, quality):
            return False  # tier unavailable - the worker tries the next one

        if not _wait_ready(resolved, file_name):
            _forget(access_id)
            return False
        streams = _streams(access_id, resolved)
        if not any(s.get("codec_type") == "video" for s in streams):
            print(f"[Flixcloud] could not read the streams of {file_name}")
            _forget(access_id)
            return False

        audio_order = _audio_order(streams, audio)
        if audio_order is None:
            print(f"[Flixcloud] {file_name} has no {audio} audio track")
            return False
        subtitle_position = None
        if code:
            subtitle_position = _subtitle_position(streams, code)
            if subtitle_position is None:
                print(f"[Flixcloud] {file_name} has no {code} subtitles")
                return False

        os.makedirs(download_path, exist_ok=True)
        part_path = os.path.join(download_path, file_name + ".part.mkv")
        try:
            if not common.fetch_ranged(resolved.download_url, part_path):
                _forget(access_id)
                return False

            # Remuxed locally into the MP4 the rest of the app expects.
            embedded = subtitle_position is not None and common.run_ffmpeg(
                part_path, download_path, file_name, attempts=1,
                output_args=_output_args(audio_order, subtitle_position, code),
            )
            if subtitle_position is not None and not embedded:
                if common.is_cancelled():
                    return False
                # Don't lose the episode over a subtitle track ffmpeg rejects.
                print(f"[Flixcloud] embedding subtitles failed for {file_name}; "
                      f"saving without them")
            if not embedded and not common.run_ffmpeg(
                    part_path, download_path, file_name, attempts=1,
                    output_args=_output_args(audio_order, None, None)):
                return False

            if subtitle_position is not None:
                # Also as a same-named .srt: many players ignore subtitle
                # tracks inside an MP4 but load one next to it.
                common.write_sidecar_srt(
                    part_path, download_path, file_name,
                    map_args=["-map", f"0:s:{subtitle_position}"],
                )
            return True
        finally:
            try:
                os.remove(part_path)
            except OSError:
                pass
    except Exception as exc:  # never let a provider crash the worker
        print(f"[Flixcloud] error for {url}: {_redact(exc)}")
        if access_id:
            _forget(access_id)
        return False
