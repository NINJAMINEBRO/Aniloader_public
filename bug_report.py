"""The bug report F12 writes: what is needed to reproduce a failed download.

People who report that something "doesn't download" rarely say what they were
downloading, from where, or with which settings - and the console that showed
why has long been closed.  F12 (or Settings -> Support) writes one plain-text
file next to the program that answers all of it:

* the downloads that failed, this session's and earlier ones: every
  language / quality / provider combination tried, how each one ended, and the
  log lines the attempt printed;
* what was on screen: the open page, the series, the selected episodes;
* the download queue right now;
* the settings, in full;
* what the app currently knows about every website's domains (mirrors);
* the system: Windows, ffmpeg, Chrome, the download folder;
* the log of this session and of the one before it.

The report is in English whatever the interface language - the developer
reads it - and nothing in it is anonymised: paths are kept as they are,
because they are often the cause.

No widgets in here: :class:`menu.MyWidget` collects what is on screen and
shows the result.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from datetime import datetime
from pathlib import Path

import i18n
import session_log
import settings_manager
import site_mirrors
import version
from app_paths import base_dir
from downloaders import common

# Failed downloads shown with every detail; older ones get one line each.
_DETAILED_FAILURES = 10
# Log lines included, of this session and of the previous one.
_SESSION_LOG_LINES = 4000
_PREVIOUS_LOG_LINES = 1500
_RULE = "=" * 78


# ----------------------------------------------------------------------
# Public API
# ----------------------------------------------------------------------

def create(*, settings: dict, downloads: dict | None, ui: dict | None,
           folders: list) -> tuple[Path | None, str]:
    """Build the report and save it in the first of *folders* that takes it.

    *downloads* is :meth:`DownloadManager.report_snapshot`, *ui* what
    :class:`menu.MyWidget` saw on screen; either may be None when collecting it
    failed.  Returns ``(path, "")``, or ``(None, why)`` when no folder would
    take the file.  Never raises: a part that cannot be collected says so
    inside the report instead.
    """
    try:
        text = build(settings=settings, downloads=downloads, ui=ui)
    except Exception:
        text = "Aniloader bug report - building it failed:\n" + traceback.format_exc()
    try:
        return save(text, folders), ""
    except Exception as exc:
        return None, str(exc)


def build(*, settings: dict, downloads: dict | None, ui: dict | None) -> str:
    """The whole report as text."""
    out: list[str] = []
    _section(out, None, _header)
    _section(out, "FAILED DOWNLOADS", _failed_downloads, downloads)
    _section(out, "WHAT WAS ON SCREEN", _on_screen, ui)
    _section(out, "DOWNLOAD QUEUE RIGHT NOW", _queue, downloads)
    _section(out, "SETTINGS", _settings, settings)
    _section(out, "WEBSITE DOMAINS", _mirrors)
    _section(out, "SYSTEM", _system, settings)
    _section(out, "UNEXPECTED ERRORS THIS SESSION", _errors)
    _section(out, "LOG OF THIS SESSION", _session_log)
    _section(out, "LOG OF THE PREVIOUS SESSION", _previous_session)
    return "\n".join(out) + "\n"


def save(text: str, folders: list) -> Path:
    """Write *text* to ``Aniloader_bug_report_<time>.txt`` in the first folder that works."""
    name = f"Aniloader_bug_report_{datetime.now():%Y-%m-%d_%H-%M-%S}.txt"
    problems = []
    for folder in folders:
        if not folder:
            continue
        path = Path(folder) / name
        try:
            path.write_text(text, encoding="utf-8")
            return path
        except OSError as exc:
            problems.append(f"{folder}: {exc}")
    raise OSError("; ".join(problems) or "there was no folder to save it in")


# ----------------------------------------------------------------------
# Sections
# ----------------------------------------------------------------------

def _section(out: list[str], title: str | None, collect, *args) -> None:
    """Add one section; if collecting it fails, the report says so and goes on."""
    if title is not None:
        out += ["", "", _RULE, title, _RULE]
    try:
        out += collect(*args)
    except Exception:
        out.append("(could not be collected)")
        out += traceback.format_exc().rstrip().splitlines()


def _header() -> list[str]:
    status = session_log.status()
    now = datetime.now().astimezone()
    kind = "exe" if getattr(sys, "frozen", False) else "running from source"
    logs = str(status["log_dir"])
    if status["problem"]:
        logs += f"  - NOT WRITTEN: {status['problem']}"
    hook = "OK" if status["excepthook_ok"] else f"REPLACED by {status['excepthook']}"
    return [
        "ANILOADER BUG REPORT",
        _RULE,
        "What happened?  (optional - write it here before you send this file)",
        ">",
        "",
        f"Version:     {version.display()} ({kind})",
        f"Program:     {sys.executable}",
        f"Folder:      {base_dir()}",
        f"Created:     {now:%Y-%m-%d %H:%M:%S} (UTC{_utc_offset(now)})",
        f"Session:     started {status['started']:%Y-%m-%d %H:%M:%S}, "
        f"running for {_duration((now - status['started']).total_seconds())}",
        f"Logs folder: {logs}",
        f"Error hook:  {hook}",
    ]


def _failed_downloads(downloads: dict | None) -> list[str]:
    records = session_log.failures()
    if not records:
        return ["None recorded - not in this session, and not in the logs folder."]
    succeeded = {s.get("url") for s in (downloads or {}).get("recent_successes", [])}
    lines = [
        f"{len(records)} failed attempt(s), newest first.",
        '"no link" = the website gave no link for that language and provider: it is not',
        "offered for this episode, or looking it up failed (the log lines below say which).",
    ]
    for index, record in enumerate(records, 1):
        if index <= _DETAILED_FAILURES:
            lines.append("")
            lines += _failure_details(index, record, succeeded)
        else:
            if index == _DETAILED_FAILURES + 1:
                lines += ["", "Older ones:"]
            lines.append("  " + _failure_summary(index, record))
    return lines


def failure_text(record: dict) -> str:
    """One failed download as the bug report writes it - the Failed list's "Copy error".

    English, like the report, whatever the interface language: it is meant
    to be pasted into a message to whoever is helping.
    """
    lines = [f"Aniloader {version.display()} - failed download"]
    lines += _failure_details(1, record, set())
    return "\n".join(lines)


def _failure_details(index: int, record: dict, succeeded: set) -> list[str]:
    this_session = record.get("session") == session_log.SESSION_ID
    outcome = str(record.get("outcome", "?"))
    head = (f"#{index}  {_when(record)}  ({'this session' if this_session else 'an earlier session'})"
            f"  -  run {record.get('run', '?')} of {record.get('runs_allowed', '?')}: "
            f"{outcome.upper()}")
    if outcome == "retry queued" and this_session and record.get("url") in succeeded:
        head += "  (a later retry worked)"
    lines = [
        head,
        f"    Website:    {record.get('site', '?')}  -  domains: {_mirror_text(record.get('mirrors'))}",
        f"    Series:     {record.get('series', '?')}",
        f"    Episode:    {record.get('season', '?')} E{record.get('episode', '?')} - "
        f"{record.get('title', '?')}",
        f"    Page:       {record.get('url', '?')}",
    ]
    output = record.get("output_path") or ""
    if output:
        lines.append(f"    Saving to:  {output}  ({len(output)} characters)")
    tried = record.get("tried") or {}
    if tried:
        lines.append(f"    Enabled:    languages {_join(tried.get('languages'))}"
                     f" | qualities {_join(tried.get('qualities'))}"
                     f" | providers {_join(tried.get('providers'))}")
    settings = record.get("settings") or {}
    if settings:
        lines.append("    Settings:   " + ", ".join(f"{k}={v}" for k, v in settings.items()))
    if "other_downloads_running" in record:
        lines.append(f"    Other downloads running then: {record['other_downloads_running']}")
    if record.get("build") not in (None, version.BUILD):
        lines.append(f"    (recorded by build {record['build']} - this is build {version.BUILD})")
    if record.get("error"):
        lines.append("    Error:")
        lines += _indent(str(record["error"]).rstrip().splitlines(), 8)

    attempts = record.get("attempts") or []
    if attempts and _as_int(record.get("run")) > 1 \
            and all(a.get("result") == "no link" for a in attempts):
        lines.append("    Note: no link for anything on this retry.  aniworld, s.to, bs.to and "
                     "anikototv remember a failed lookup for the rest of the session, so the "
                     "real reason is in the first run's log.")
    lines.append(f"    Combinations tried: {len(attempts) or 'none'}")
    lines += ["      " + _attempt_text(attempt) for attempt in attempts]
    log = record.get("log") or []
    if log:
        lines.append(f"    Log of this attempt ({len(log)} lines):")
        lines += _indent(log, 6)
    return lines


def _attempt_text(attempt: dict) -> str:
    combination = (f"{attempt.get('language', '?')} / {attempt.get('quality') or 'any quality'}"
                   f" / {attempt.get('provider', '?')}")
    text = f"+{attempt.get('at', '?')}s  {combination}: {attempt.get('result', '?')}"
    if attempt.get("seconds") is not None:
        text += f" (took {attempt['seconds']}s)"
    if attempt.get("error"):
        text += f" - {attempt['error']}"
    if attempt.get("hoster_url"):
        text += f"  <{attempt['hoster_url']}>"
    return text


def _failure_summary(index: int, record: dict) -> str:
    return (f"#{index}  {_when(record)}  {record.get('site', '?')}  "
            f"{record.get('series', '?')} - {record.get('season', '?')} E{record.get('episode', '?')}"
            f"  run {record.get('run', '?')}/{record.get('runs_allowed', '?')}: "
            f"{record.get('outcome', '?')}  <{record.get('url', '?')}>")


def _on_screen(ui: dict | None) -> list[str]:
    if ui is None:
        return ["Could not be read - the error is in the log below."]
    lines = [
        f"Page:              {ui.get('page', '?')}",
        f"Last series:       {ui.get('series_name') or '-'}",
        f"Its link:          {ui.get('series_url') or '-'}",
        f"Its website:       {ui.get('site') or '-'}",
    ]
    if ui.get("page_status"):
        lines.append(f"The page says:     {ui['page_status']}")
    if ui.get("selection"):
        lines.append(f"Selected:          {ui['selection']}")
    lines.append(f"Search box:        {ui.get('entry', '')!r}")
    if ui.get("entry_error"):
        lines.append(f"Search box error:  {ui['entry_error']}")
    if ui.get("latest_build"):
        lines.append(f"Update available:  build {ui['latest_build']}")
    sites = ui.get("sites") or []
    if sites:
        lines.append("Search bar titles per website:")
        for site in sites:
            lines.append(
                f"  {site['site']:<14} search bar {'on ' if site['enabled'] else 'off'}"
                f"  cache {'on ' if site['cache'] else 'off'}  {site['titles']:>6} titles"
                + ("  (loading)" if site.get("loading") else ""))
    return lines


def _queue(downloads: dict | None) -> list[str]:
    if downloads is None:
        return ["Could not be read - the error is in the log below."]
    active = downloads.get("active") or []
    lines = [f"Downloading ({len(active)}):"]
    for job in active:
        lines.append(f"  {job['label']}  ·  {job.get('status') or '-'}"
                     f"  (for {_duration(job.get('seconds', 0))})  <{job['url']}>")
    pending = downloads.get("pending") or []
    count = downloads.get("pending_count", len(pending))
    lines.append(f"Pending ({count})" + (f", the first {len(pending)}:" if count > len(pending)
                                         else ":"))
    lines += [f"  {label}" for label in pending]
    retries = downloads.get("retries") or {}
    if retries:
        lines.append("Waiting for a retry:")
        lines += [f"  {url}  (retries used: {used})" for url, used in retries.items()]
    if downloads.get("shutdown_scheduled"):
        lines.append("A shutdown when done is scheduled.")
    failed = downloads.get("failed_list")
    if failed is not None:
        count = downloads.get("failed_count", len(failed))
        if not count:
            lines.append("Failed list: empty")
        else:
            lines.append(f"Failed list ({count})"
                         + (f", the newest {len(failed)}:" if count > len(failed) else ":"))
            lines += [f"  {entry.get('time', '?')}  {entry.get('label', '?')}  -  "
                      f"{entry.get('reason', '?')}  <{entry.get('url', '?')}>" for entry in failed]
    successes = downloads.get("recent_successes") or []
    lines.append(f"Finished this session (the newest {len(successes)}):" if successes
                 else "Finished this session: none")
    for done in reversed(successes):
        run = f"  (on run {done['run']})" if done.get("run", 1) > 1 else ""
        lines.append(f"  {datetime.fromtimestamp(done['time']):%H:%M:%S}  {done['label']}"
                     f"  via {done['combo']}{run}")
    return lines


def _settings(settings: dict) -> list[str]:
    sites = [site for site in site_mirrors.SITE_MIRRORS if settings.get(site)]
    qualities = settings_manager.get_available_qualities(settings)
    lines = [
        f"Search bars on:    {', '.join(sites) or 'none'}",
        f"Providers:         {_priority(settings.get('providers'))}",
        f"Languages:         {_priority(settings.get('languages'))}",
        f"Quality:           {settings.get('max_quality')} down to {settings.get('min_quality')}"
        f" (tries {', '.join(qualities)})",
        f"Downloads:         {settings.get('simultaneous_downloads')} at once, "
        f"{settings.get('download_delay')} s apart, {settings.get('failed_retries')} retries, "
        f"shutdown when done {'on' if settings.get('shutdown_when_done') else 'off'}",
        f"Download folder:   {settings.get('download_path')}",
        f"Interface:         {_interface_language(settings)}, theme {settings.get('theme')}"
        f" ({settings.get('neon_color')})",
        f"settings.json:     {_settings_file_state()}",
        "",
        "Every setting, as the app is using it right now:",
    ]
    lines += _settings_json(settings)
    return lines


def _settings_json(settings: dict) -> list[str]:
    """*settings* as JSON with one line per setting - and per provider and language."""
    def dump(value) -> str:
        return json.dumps(value, ensure_ascii=False, default=str)

    lines = ["{"]
    for index, (key, value) in enumerate(settings.items()):
        comma = "," if index < len(settings) - 1 else ""
        if isinstance(value, list) and value:
            lines.append(f"  {dump(key)}: [")
            lines += [f"    {dump(entry)}{',' if i < len(value) - 1 else ''}"
                      for i, entry in enumerate(value)]
            lines.append(f"  ]{comma}")
        else:
            lines.append(f"  {dump(key)}: {dump(value)}{comma}")
    lines.append("}")
    return lines


def _mirrors() -> list[str]:
    lines = [f"{site:<14} {_mirror_text(site_mirrors.status(site))}"
             for site in site_mirrors.SITE_MIRRORS]
    lines.append("(What the app concluded from its own requests - nothing is probed for this report.)")
    return lines


def _system(settings: dict) -> list[str]:
    proxies = [name for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")
               if os.environ.get(name) or os.environ.get(name.lower())]
    lines = [
        f"Windows:           {_windows()}",
        f"Python:            {sys.version.split()[0]} ({'64' if sys.maxsize > 2 ** 32 else '32'} bit)",
        f"Qt:                {_qt_version()}",
        f"Proxy variables:   {', '.join(proxies) or 'none'}",
        f"Program folder:    {base_dir()}  ({_writable(base_dir())})",
        f"Download folder:   {settings.get('download_path')}  "
        f"({_folder_state(settings.get('download_path') or '')})",
        f"ffmpeg:            {_tool_state('ffmpeg')}",
        f"ffprobe:           {_tool_state('ffprobe')}",
        f"Google Chrome:     {_chrome()}",
        f"SeleniumBase:      {_seleniumbase()}",
        "Title caches:",
    ]
    lines += _caches()
    return lines


def _errors() -> list[str]:
    errors = session_log.uncaught_errors()
    lines = [] if errors else ["None."]
    for error in errors:
        lines += error.splitlines() + [""]
    faults = session_log.current_faults()
    if faults:
        lines += ["Low-level fault dump (faulthandler).  Codes like 0x8001xxxx or 0x8007xxxx are",
                  "usually harmless exceptions inside Windows components - a real crash ends",
                  "the session.", ""]
        lines += faults.splitlines()
    return lines


def _session_log() -> list[str]:
    status = session_log.status()
    lines = session_log.recent_lines(_SESSION_LOG_LINES)
    where = status["log_file"] or f"none - {status['problem']}"
    return [f"File: {where}",
            f"The newest {len(lines)} lines:" if len(lines) >= _SESSION_LOG_LINES
            else f"All {len(lines)} lines:",
            ""] + lines


def _previous_session() -> list[str]:
    previous = session_log.previous_session(_PREVIOUS_LOG_LINES)
    if previous is None:
        return ["None - there is no earlier session log."]
    lines = [
        f"File: {previous['name']}",
        "Closed normally: " + ("yes" if previous["closed_normally"] else
                               "NO - it ended without its window being closed: a crash, Task "
                               "Manager, closing the console window or Windows shutting down "
                               "(the last lines below may say which)"),
        f"The newest {len(previous['lines'])} lines:",
        "",
    ]
    lines += previous["lines"]
    if previous.get("faults"):
        lines += ["", "Low-level fault dump of that session:", ""]
        lines += previous["faults"].splitlines()
    return lines


# ----------------------------------------------------------------------
# System checks
# ----------------------------------------------------------------------

def _windows() -> str:
    getwinver = getattr(sys, "getwindowsversion", None)
    if getwinver is None:
        return f"not Windows ({sys.platform})"
    info = getwinver()
    # Windows 11 still reports itself as 10.0 - only the build tells them apart.
    name = ("11" if info.build >= 22000 else "10") if info.major == 10 else f"{info.major}.{info.minor}"
    return (f"Windows {name} (build {info.build}), "
            f"{os.environ.get('PROCESSOR_ARCHITECTURE', 'unknown architecture')}")


def _qt_version() -> str:
    try:
        import PySide6
        from PySide6 import QtCore
        return f"PySide6 {PySide6.__version__}, Qt {QtCore.qVersion()}"
    except Exception as exc:
        return f"unknown ({exc!r})"


def _writable(folder) -> str:
    try:
        with tempfile.TemporaryFile(dir=folder):
            pass
        return "writable"
    except OSError as exc:
        return f"NOT writable: {exc.strerror or exc}"


def _folder_state(path: str) -> str:
    if not path:
        return "not set"
    folder = Path(path)
    parts = []
    if folder.is_dir():
        parts += ["exists", _writable(folder)]
    else:
        parts.append("does not exist yet")
    probe = folder
    while not probe.exists() and probe.parent != probe:
        probe = probe.parent
    try:
        parts.append(f"{shutil.disk_usage(probe).free / 2 ** 30:.1f} GB free")
    except OSError as exc:
        parts.append(f"free space unknown: {exc.strerror or exc}")
    parts.append(f"{len(path)} characters")
    return ", ".join(parts)


def _tool_state(tool: str) -> str:
    """Which ffmpeg/ffprobe downloads use, and its version."""
    used = common.tool_path(tool)
    on_path = shutil.which(tool)
    if used == tool:  # nothing next to the program: the PATH decides
        if on_path is None:
            return "NOT FOUND - neither next to the program nor on the PATH"
        used = on_path
    text = f"{used}  -  {_first_line([used, '-version'])}"
    if on_path and os.path.normcase(os.path.abspath(on_path)) != os.path.normcase(os.path.abspath(used)):
        text += f"  (another one on the PATH: {on_path})"
    return text


def _chrome() -> str:
    """Chrome's version from the registry - instant, unlike starting it."""
    if sys.platform != "win32":
        return "not checked (not Windows)"
    import winreg
    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(root, r"Software\Google\Chrome\BLBeacon") as key:
                return str(winreg.QueryValueEx(key, "version")[0])
        except OSError:
            continue
    for variable in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        folder = os.environ.get(variable)
        exe = Path(folder) / "Google" / "Chrome" / "Application" / "chrome.exe" if folder else None
        if exe is not None and exe.is_file():
            return f"installed ({exe}), version unknown"
    return "NOT FOUND - whatever needs a browser (CAPTCHAs, Cloudflare checks) will fail"


def _seleniumbase() -> str:
    module = sys.modules.get("seleniumbase")
    if module is None:
        return "not loaded"
    text = str(getattr(module, "__version__", "?"))
    try:
        from seleniumbase.core import browser_launcher
        driver = getattr(browser_launcher, "LOCAL_UC_DRIVER", "")
        if driver and os.path.exists(driver):
            text += f", uc_driver: {_first_line([driver, '--version'])}"
        else:
            text += ", uc_driver: not downloaded yet (SeleniumBase fetches it when needed)"
    except Exception as exc:
        text += f", uc_driver: unknown ({exc!r})"
    return text


def _caches() -> list[str]:
    folder = base_dir() / "cache"
    files = sorted(folder.glob("*.json")) if folder.is_dir() else []
    if not files:
        return ["  none"]
    now = time.time()
    lines = []
    for path in files:
        try:
            info = path.stat()
            lines.append(f"  {path.name:<28} {info.st_size / 2 ** 20:6.2f} MB, "
                         f"written {_duration(now - info.st_mtime)} ago")
        except OSError as exc:
            lines.append(f"  {path.name}: {exc}")
    return lines


def _first_line(command: list[str], timeout: float = 5) -> str:
    """The first line a quick command like ``ffmpeg -version`` prints."""
    try:
        result = subprocess.run(
            command, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return f"could not run it: {exc!r}"
    output = (result.stdout or result.stderr or b"").decode("utf-8", "replace").strip()
    return output.splitlines()[0] if output else f"no output (exit code {result.returncode})"


# ----------------------------------------------------------------------
# Formatting
# ----------------------------------------------------------------------

def _interface_language(settings: dict) -> str:
    """The language setting - and the one on screen, if a restart is still pending."""
    chosen, shown = settings.get("app_language"), i18n.current_language()
    return str(chosen) if chosen == shown else f"{chosen} (on screen: {shown} until a restart)"


def _settings_file_state() -> str:
    path = base_dir() / "settings.json"
    if not path.exists():
        return f"MISSING ({path}) - it could not be written, so settings are not being saved"
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return f"UNREADABLE ({exc}) - the app started with the default settings"
    return f"OK ({path})"


def _priority(entries) -> str:
    if not isinstance(entries, list):
        return repr(entries)
    return ", ".join(f"{entry.get('name')}{'' if entry.get('enabled') else ' (off)'}"
                     for entry in entries if isinstance(entry, dict))


def _mirror_text(mirrors) -> str:
    if not mirrors:
        return "-"
    return ", ".join(f"{host} {state}" for host, state in mirrors)


def _when(record: dict) -> str:
    try:
        return f"{datetime.fromisoformat(record['time']):%Y-%m-%d %H:%M:%S}"
    except (KeyError, TypeError, ValueError):
        return str(record.get("time", "?"))


def _join(values) -> str:
    return ", ".join(str(value) for value in values) if values else "none"


def _indent(lines, spaces: int) -> list[str]:
    return [" " * spaces + str(line) for line in lines]


def _as_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _utc_offset(moment: datetime) -> str:
    offset = moment.strftime("%z")  # "+0100"
    return f"{offset[:3]}:{offset[3:]}" if len(offset) == 5 else offset


def _duration(seconds: float) -> str:
    seconds = int(max(0, seconds))
    if seconds < 60:
        return f"{seconds} s"
    minutes, seconds = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes} min {seconds} s"
    hours, minutes = divmod(minutes, 60)
    if hours < 48:
        return f"{hours} h {minutes} min"
    return f"{hours // 24} days"
