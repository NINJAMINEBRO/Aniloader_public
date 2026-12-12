"""A record of everything Aniloader prints, kept for bug reports.

Aniloader explains what it is doing with ``print()``, to the console window the
exe opens.  That text is exactly what is needed to understand a download that
failed on someone else's PC, but it is gone once the window closes, and nobody
thinks to copy it.  This module keeps it:

* Every line printed - from any thread - is time-stamped and kept in memory,
  and written to ``logs/session_<start>_pid<pid>.log`` next to the program.
  The last few sessions' files are kept (one file per session, so two running
  copies of the app never share one), which means a report made after a
  restart - or after a crash - still has the session the download failed in.
* :func:`note` adds detail to that record *without* showing it in the console:
  tracebacks, ffmpeg's error output, every combination a download tried.
* A download that fails leaves a structured record in
  ``logs/failed_downloads.jsonl`` (see :func:`record_failure`).
* Crashes are kept too: uncaught Python errors through the excepthooks, hard
  crashes through :mod:`faulthandler`.  The latter go to a separate
  ``faults_*.log``, because Windows also reports harmless first-chance
  exceptions there and they must not read like crashes in the main log.

F12 turns all of this into one file - see :mod:`bug_report`.

Standard library only (plus :mod:`app_paths` and :mod:`version`): it is
installed before Qt or any site module is imported, and used from download
threads.
"""

import faulthandler
import json
import os
import re
import sys
import threading
import traceback
from collections import deque
from datetime import datetime
from pathlib import Path

import version
from app_paths import base_dir

LOG_DIR_NAME = "logs"
FAILURES_FILE_NAME = "failed_downloads.jsonl"
# Session logs kept in the logs folder, this session's included.
KEEP_SESSIONS = 5
# A session's log starts over past this size, so an app left downloading for
# days cannot fill the disk.  The newest lines are the ones a report needs.
MAX_LOG_BYTES = 10 * 1024 * 1024
# Lines of this session kept in memory for the report.
MEMORY_LINES = 5000
# Lines kept of one download attempt's own output (see begin_capture).
CAPTURE_LINES = 300
# ...and how many of those a failure record keeps on disk.
_PERSISTED_CAPTURE_LINES = 150
# Failed-download records kept on disk.
KEEP_FAILURES = 30
# Uncaught errors kept for the report, and the most text kept of each.
KEEP_ERRORS = 50
_MAX_ERROR_CHARS = 8000
# The longest line kept, and the longest unfinished line (text printed without
# a newline yet) - a runaway print must not grow without bound.
_MAX_LINE_CHARS = 4000
_MAX_PARTIAL_CHARS = 8000

# Written as the last thing a session does when Aniloader is closed normally,
# so a report can tell a crash from a normal exit.
CLOSED_MARKER = "=== Aniloader closed normally ==="

# Colour codes.  SeleniumBase (imported by the site pages) wraps the console
# streams with colorama, which adds a reset code after every write.
_ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b")

STARTED = datetime.now().astimezone()
# To the millisecond: log files are put in start order by name, and two
# sessions can start within one second - an update restarting the app does.
SESSION_ID = f"{STARTED:%Y-%m-%d_%H-%M-%S}-{STARTED.microsecond // 1000:03d}_pid{os.getpid()}"

# Guards everything below.  Re-entrant, so an error hook that fires while a
# line is being written cannot deadlock on it.
_lock = threading.RLock()
# Per thread: the unfinished line, the capture list and the tag of its lines.
_local = threading.local()
_main_ident = threading.main_thread().ident

_lines: deque = deque(maxlen=MEMORY_LINES)
_errors: deque = deque(maxlen=KEEP_ERRORS)
_earlier_failures: list[dict] = []
_session_failures: list[dict] = []

_installed = False
_log_dir: Path | None = None
_log_path: Path | None = None
_log_file = None
_log_bytes = 0
_log_problem = "recording has not been started"
_previous_log: Path | None = None
_faults_path: Path | None = None
_faults_file = None              # kept open: faulthandler writes to it on a crash
_closed_marked = False
_our_excepthook = None


# ----------------------------------------------------------------------
# Starting
# ----------------------------------------------------------------------

def install(app_dir: Path | None = None) -> None:
    """Start recording.  Call it first, before anything else is imported.

    It has to run before SeleniumBase is imported, which the site pages do at
    module level.  With a console attached SeleniumBase replaces
    ``sys.excepthook`` with a colouring hook of its own unless ``NO_COLOR`` is
    set, and that would keep uncaught errors out of the report.

    *app_dir* defaults to the program folder; tests pass a temporary folder.
    Never raises: when the logs folder cannot be written, the session is still
    recorded in memory and the report says why there is no file.
    """
    global _installed, _log_dir, _log_problem
    if _installed:
        return
    _installed = True
    os.environ.setdefault("NO_COLOR", "1")

    _log_dir = Path(app_dir) if app_dir is not None else base_dir()
    _log_dir = _log_dir / LOG_DIR_NAME
    try:
        _open_files()
        _log_problem = ""
    except Exception as exc:  # never let the log stop the app from starting
        _log_problem = f"could not create a log file in {_log_dir}: {exc!r}"
    _load_failures()

    sys.stdout = _Tee(sys.stdout)
    sys.stderr = _Tee(sys.stderr)
    _install_error_hooks()


def _open_files() -> None:
    """Pick the previous session's log, prune old ones and open this session's."""
    global _log_path, _log_file, _previous_log, _faults_path, _faults_file
    _log_dir.mkdir(parents=True, exist_ok=True)

    # Names start with the start time, so name order is start order.
    sessions = sorted(_log_dir.glob("session_*.log"))
    _previous_log = sessions[-1] if sessions else None
    for old in sessions[:max(0, len(sessions) - (KEEP_SESSIONS - 1))]:
        _remove_quietly(old)
    kept = {p.name.removeprefix("session_") for p in _log_dir.glob("session_*.log")}
    for faults in _log_dir.glob("faults_*.log"):
        # A fault log is only worth keeping while it has content and its
        # session's log is still around.  A running copy of the app holds its
        # own open, which simply makes the delete fail.
        if faults.name.removeprefix("faults_") not in kept or _size(faults) == 0:
            _remove_quietly(faults)

    _log_path = _log_dir / f"session_{SESSION_ID}.log"
    _log_file = open(_log_path, "a", encoding="utf-8", errors="replace")
    _write_to_file(_header())

    _faults_path = _log_dir / f"faults_{SESSION_ID}.log"
    try:
        _faults_file = open(_faults_path, "w", encoding="utf-8", errors="replace")
        faulthandler.enable(file=_faults_file, all_threads=True)
    except Exception:
        _faults_file = None


def _header() -> str:
    kind = "exe" if getattr(sys, "frozen", False) else "from source"
    windows = ""
    getwinver = getattr(sys, "getwindowsversion", None)
    if getwinver is not None:
        info = getwinver()
        windows = f" - Windows {info.major}.{info.minor} build {info.build}"
    return (f"Aniloader {version.display()} ({kind}) - session started "
            f"{STARTED:%Y-%m-%d %H:%M:%S %z} - pid {os.getpid()} - "
            f"Python {sys.version.split()[0]}{windows}")


def _install_error_hooks() -> None:
    """Keep uncaught errors for the report, then let the previous hooks print them.

    PySide routes errors raised in slots and in ``QThread.run`` through
    ``sys.excepthook``; ``threading.excepthook`` covers plain Python threads.
    """
    global _our_excepthook
    previous = sys.excepthook

    def excepthook(exc_type, exc, tb):
        try:
            record_error("".join(traceback.format_exception(exc_type, exc, tb)))
        except Exception:
            pass
        previous(exc_type, exc, tb)

    sys.excepthook = excepthook
    _our_excepthook = excepthook

    previous_thread_hook = threading.excepthook

    def thread_excepthook(args):
        if args.exc_type is not SystemExit:
            try:
                name = args.thread.name if args.thread is not None else "?"
                record_error(f"In thread {name}:\n" + "".join(traceback.format_exception(
                    args.exc_type, args.exc_value, args.exc_traceback)))
            except Exception:
                pass
        previous_thread_hook(args)

    threading.excepthook = thread_excepthook


# ----------------------------------------------------------------------
# Recording
# ----------------------------------------------------------------------

class _Tee:
    """Stands in for ``sys.stdout``/``sys.stderr``: the console still gets
    everything unchanged, and every complete line is also recorded.

    The original stream may be None (a build without a console); then the text
    is only recorded.  Anything else a caller asks of the stream - its
    encoding, ``isatty()``, ``fileno()`` - is answered by the original.
    """

    def __init__(self, stream):
        self._stream = stream

    def write(self, text):
        if isinstance(text, str):
            try:
                _take(text)
            except Exception:
                pass  # recording must never break a print
        if self._stream is None:
            return len(text)
        return self._stream.write(text)

    def flush(self):
        # Called by the interpreter on exit too, so it must never raise.
        try:
            if self._stream is not None:
                self._stream.flush()
        except Exception:
            pass

    def isatty(self):
        try:
            return self._stream is not None and self._stream.isatty()
        except Exception:
            return False

    def writable(self):
        return True

    def fileno(self):
        if self._stream is None:
            raise OSError("no console attached")
        return self._stream.fileno()

    @property
    def encoding(self):
        return getattr(self._stream, "encoding", None) or "utf-8"

    def __getattr__(self, name):
        if self._stream is None:
            raise AttributeError(name)
        return getattr(self._stream, name)


def _take(text: str) -> None:
    """Split printed *text* into lines and record the complete ones.

    Text arrives in pieces - ``print("a", "b")`` is four writes - and from
    several threads at once, so the unfinished line is kept per thread until
    its newline arrives.  A line redrawn with carriage returns (a progress
    counter) is recorded as it ended up looking.
    """
    text = _ANSI_RE.sub("", text)
    if not text:
        return
    pending = getattr(_local, "partial", "") + text
    if "\n" not in pending:
        _local.partial = _last_frame_kept(pending)
        return
    *complete, rest = pending.split("\n")
    _local.partial = _last_frame_kept(rest)
    _emit([_last_frame(line) for line in complete])


def _last_frame(line: str) -> str:
    """What the console shows of *line* once carriage returns redrew it."""
    frames = [frame for frame in line.split("\r") if frame]
    return frames[-1][:_MAX_LINE_CHARS] if frames else ""


def _last_frame_kept(partial: str) -> str:
    """An unfinished line, cut down to its last frame and a sane length."""
    if "\r" in partial:
        partial = partial[partial.rstrip("\r").rfind("\r") + 1:]
    return partial[-_MAX_PARTIAL_CHARS:]


def _emit(lines: list[str]) -> None:
    """Time-stamp and tag complete *lines*, then keep them everywhere."""
    lines = [line for line in lines if line.strip()]
    if not lines:
        return
    stamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    tag = getattr(_local, "tag", None) or (
        "main" if threading.get_ident() == _main_ident else "bg")
    capture = getattr(_local, "capture", None)
    with _lock:
        for line in lines:
            entry = f"{stamp} [{tag}] {line}"
            _lines.append(entry)
            if capture is not None:
                capture.append(entry)
            _write_to_file(entry)


def _write_to_file(entry: str) -> None:
    """Append one line to this session's log file (caller holds the lock)."""
    global _log_file, _log_bytes, _log_problem
    log_file = _log_file
    if log_file is None:
        return
    try:
        if _log_bytes > MAX_LOG_BYTES:
            log_file.seek(0)
            log_file.truncate()
            _log_bytes = 0
            log_file.write(f"(this log passed {MAX_LOG_BYTES // 2 ** 20} MB and was started "
                           "over - earlier lines of the session are gone)\n")
        log_file.write(entry + "\n")
        # Flushed every line: closing the app may end in os._exit, which
        # skips every buffer that has not been written yet.
        log_file.flush()
        _log_bytes += len(entry) + 1
    except Exception as exc:
        _log_file = None
        _log_problem = f"writing {_log_path} failed: {exc!r}"
        try:
            log_file.close()
        except Exception:
            pass


def note(text: str) -> None:
    """Add *text* to the record (log file, memory, capture) but not the console.

    For detail that would only clutter the user's console: tracebacks,
    ffmpeg's error output, every combination a download tried.
    """
    try:
        _emit([_last_frame(line) for line in _ANSI_RE.sub("", str(text)).split("\n")])
    except Exception:
        pass


def note_exception(headline: str) -> None:
    """:func:`note` *headline* and the traceback of the exception being handled."""
    note(f"{headline}\n{traceback.format_exc().rstrip()}")


def record_error(text: str) -> None:
    """Keep an unexpected error's traceback for the report's error list."""
    stamp = datetime.now().strftime("%H:%M:%S")
    with _lock:
        _errors.append(f"{stamp}  {text.rstrip()[:_MAX_ERROR_CHARS]}")


def begin_capture(tag: str) -> None:
    """Also collect what this thread records from now on, tagging it *tag*.

    A download worker calls it so the lines its own attempt printed can go
    into the failure record; :func:`end_capture` returns them.
    """
    _local.capture = deque(maxlen=CAPTURE_LINES)
    _local.tag = tag


def end_capture() -> list[str]:
    """Stop :func:`begin_capture` on this thread and return what it collected."""
    capture = getattr(_local, "capture", None)
    _local.capture = None
    _local.tag = None
    if capture is None:
        return []
    with _lock:
        return list(capture)


def mark_closing() -> None:
    """Record that Aniloader is being closed normally (not crashing)."""
    global _closed_marked
    with _lock:
        if _closed_marked:
            return
        _closed_marked = True
    _emit([CLOSED_MARKER])


# ----------------------------------------------------------------------
# Failed downloads
# ----------------------------------------------------------------------

def record_failure(record: dict) -> None:
    """Keep a failed download's record, for this report and later ones.

    Appended as one JSON line to ``failed_downloads.jsonl`` - appending is
    cheap enough for the GUI thread, and a crash mid-write costs one line,
    which the next start skips.
    """
    record = dict(record)
    record.setdefault("session", SESSION_ID)
    with _lock:
        _session_failures.append(record)
        del _session_failures[:-KEEP_FAILURES]
    if _log_dir is None:
        return
    stored = dict(record)
    if isinstance(stored.get("log"), list):
        stored["log"] = stored["log"][-_PERSISTED_CAPTURE_LINES:]
    try:
        line = json.dumps(stored, ensure_ascii=False, default=str)
        with _lock:
            with open(_log_dir / FAILURES_FILE_NAME, "a", encoding="utf-8") as f:
                f.write(line + "\n")
    except Exception as exc:
        note(f"[log] could not save the failed download record: {exc!r}")


def _load_failures() -> None:
    """Read earlier sessions' failure records, and trim the file to the newest."""
    if _log_dir is None:
        return
    path = _log_dir / FAILURES_FILE_NAME
    try:
        raw_lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return
    records = []
    for raw in raw_lines:
        try:
            record = json.loads(raw)
        except ValueError:
            continue  # a line cut short by a crash
        if isinstance(record, dict):
            records.append(record)
    _earlier_failures[:] = records[-KEEP_FAILURES:]
    if len(raw_lines) > len(_earlier_failures):
        try:
            temp = path.with_suffix(".tmp")
            temp.write_text("".join(json.dumps(r, ensure_ascii=False, default=str) + "\n"
                                    for r in _earlier_failures), encoding="utf-8")
            os.replace(temp, path)
        except OSError:
            pass  # trimmed next time


def failures() -> list[dict]:
    """Failed downloads, newest first: this session's and earlier sessions'."""
    with _lock:
        combined = _earlier_failures + _session_failures
    return list(reversed(combined[-KEEP_FAILURES:]))


# ----------------------------------------------------------------------
# For the report
# ----------------------------------------------------------------------

def recent_lines(limit: int = MEMORY_LINES) -> list[str]:
    """This session's newest *limit* recorded lines."""
    with _lock:
        lines = list(_lines)
    return lines[-limit:]


def uncaught_errors() -> list[str]:
    """Unexpected errors of this session, oldest first."""
    with _lock:
        return list(_errors)


def previous_session(max_lines: int = 1500) -> dict | None:
    """The last lines of the session before this one, or None if there is none.

    ``closed_normally`` says whether it ended through the window's close
    button (False after a crash, a kill in Task Manager or a power cut);
    ``faults`` holds what faulthandler wrote for it, if anything.
    """
    if _previous_log is None:
        return None
    lines = _tail(_previous_log, max_lines)
    faults_name = "faults_" + _previous_log.name.removeprefix("session_")
    return {
        "name": _previous_log.name,
        "lines": lines,
        # Anywhere in the tail, not just the last line: downloads cancelled
        # by the close still log a few lines each after the marker.
        "closed_normally": any(CLOSED_MARKER in line for line in lines),
        "faults": _read_small(_previous_log.with_name(faults_name)),
    }


def current_faults() -> str:
    """What faulthandler has written this session ("" normally)."""
    return _read_small(_faults_path) if _faults_path is not None else ""


def status() -> dict:
    """Where the record is kept, and whether everything is working."""
    hook = sys.excepthook
    return {
        "session": SESSION_ID,
        "started": STARTED,
        "log_dir": _log_dir,
        "log_file": _log_path if _log_file is not None else None,
        "problem": _log_problem,
        "previous_log": _previous_log,
        "excepthook_ok": hook is _our_excepthook,
        "excepthook": getattr(hook, "__module__", "?") + "." + getattr(hook, "__qualname__", "?"),
    }


def _tail(path: Path, max_lines: int, max_bytes: int = 1024 * 1024) -> list[str]:
    """The last *max_lines* lines of a text file, reading at most its last *max_bytes*."""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - max_bytes))
            data = f.read()
    except OSError as exc:
        return [f"(could not read {path.name}: {exc})"]
    lines = data.decode("utf-8", "replace").splitlines()
    if size > max_bytes and lines:
        lines = lines[1:]  # the first one is probably cut in half
    return lines[-max_lines:]


def _read_small(path: Path, max_bytes: int = 64 * 1024) -> str:
    try:
        with open(path, "rb") as f:
            return f.read(max_bytes).decode("utf-8", "replace").strip()
    except OSError:
        return ""


def _size(path: Path) -> int:
    try:
        return path.stat().st_size
    except OSError:
        return -1


def _remove_quietly(path: Path) -> None:
    try:
        path.unlink()
    except OSError:
        pass  # in use by a running copy of the app, or already gone
