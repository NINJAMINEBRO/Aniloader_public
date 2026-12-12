"""Background worker that downloads a single episode.

Tries every enabled Language → Quality → Provider combination in order,
stopping at the first successful download.

Downloads are organised on disk as::

    <download_path>/<Series Name>/<Season>/<Episode file>.mp4

If the job's site has a *url_converter*, it is called before each provider
attempt to resolve the episode page URL into the provider-specific redirect
URL.  If it returns ``None`` (language/provider unavailable for this episode),
that combination is skipped silently.

The worker reports to the GUI thread through signals only, and ends with one
immutable :class:`~download_jobs.DownloadResult` - nothing reads the worker's
own attributes across threads.
"""

import copy
import os
import re
import shutil
import threading
import time
import traceback
from itertools import count
from PySide6 import QtCore

import session_log
import settings_manager
import downloader_mapper
from downloaders import common
from app_paths import base_dir
from download_jobs import DownloadJob, DownloadResult, episode_code
from i18n import tr

# Numbers this session's download attempts, so the log lines of two attempts at
# the same episode (a retry) can be told apart.
_RUN_IDS = count(1)

# Most combinations kept per attempt for the bug report.  A full sweep over
# every language, quality and provider rarely comes near it.
_MAX_RECORDED_COMBINATIONS = 200


def _safe_filename(name: str) -> str:
    """Remove characters that are illegal in Windows / Linux / macOS filenames."""
    return re.sub(r'[\\/:*?"<>|]', "_", name).strip()


def _season_number(season_label: str) -> int:
    """Extract the numeric season from a label like ``"Season 2"`` (→ 2).

    Only what follows "Season" is read, so a label that qualifies the season
    after its number still lands in the right one: anikototv names the halves of
    a split season "Season 4: Part 1" and "Season 4: Part 2", and both belong to
    season 4.  They keep separate folders - the label is the folder name - so
    the shared ``S04E01`` numbering collides with nothing.

    Non-numeric labels such as ``"Movies"``, ``"OVA"`` or ``"Specials"`` fall
    back to 0, giving e.g. ``"S00E03 …"``.
    """
    match = re.match(r"\s*season\s+(\d+)", season_label, re.IGNORECASE)
    return int(match.group(1)) if match else 0


def episode_dir_and_name(settings: dict, series_name: str, season_label: str,
                         ep_num: "int | float", title: str) -> tuple[str, str]:
    """Return the ``(download_dir, file_name)`` for one episode.

    Single source of truth for where an episode is written, so the worker and
    the "already downloaded" check in the main menu always agree on the path.
    """
    base_path = settings.get("download_path", ".")
    series_dir = _safe_filename(series_name) or "Unknown Series"
    season_dir = _safe_filename(season_label) or "Season"
    download_dir = os.path.join(base_path, series_dir, season_dir)
    season_num = _season_number(season_label)
    file_name = f"S{season_num:02d}E{episode_code(ep_num)} {_safe_filename(title)}.mp4"
    return download_dir, file_name


def episode_output_path(settings: dict, series_name: str, season_label: str,
                        ep_num: int, title: str) -> str:
    """Full path the episode would be written to."""
    download_dir, file_name = episode_dir_and_name(
        settings, series_name, season_label, ep_num, title
    )
    return os.path.join(download_dir, file_name)


def is_already_downloaded(settings: dict, series_name: str, season_label: str,
                          ep_num: int, title: str) -> bool:
    """True if the episode's target file already exists on disk.

    Detection is by output path only (quality-agnostic) - matching the agreed
    behaviour that a file present from any source/website counts as done.
    """
    return os.path.exists(
        episode_output_path(settings, series_name, season_label, ep_num, title)
    )


def _ffmpeg_available() -> bool:
    """Return True if ffmpeg can be launched.

    Checks the system PATH and the app's own folder (base_dir), which is where
    a bundled ``ffmpeg.exe`` is shipped next to the packaged exe.  The app folder
    is used rather than the working directory, which is not the exe's folder when
    the app is launched from a shortcut.
    """
    if shutil.which("ffmpeg"):
        return True
    return any((base_dir() / name).is_file() for name in ("ffmpeg.exe", "ffmpeg"))


# Progress updates are sent at most this often (seconds), and only when the
# whole percentage changed: a fast local copy reports thousands of times.
_PROGRESS_INTERVAL = 0.25


class EpisodeDownloadWorker(QtCore.QThread):
    """Attempts to download one episode by cycling Language → Quality → Provider.

    Signals
    -------
    progress(url, message)
        Fired on each provider attempt or skip.
    progress_value(url, percent)
        How far the current transfer is, 0-100, or -1 while that is unknown
        (finding a stream, or a host that does not say how big it is).
    download_finished(result)
        Fired once, with a :class:`DownloadResult`, when the episode was
        downloaded, every combination failed, or the worker was cancelled.
        On success ``result.combo`` is a human-readable string like
        ``"German Dub / 1080p / VOE"``.
    """

    progress = QtCore.Signal(str, str)        # (url, status_message)
    progress_value = QtCore.Signal(str, int)  # (url, percent or -1)
    download_finished = QtCore.Signal(object)  # DownloadResult

    def __init__(self, job: DownloadJob, settings_state: dict, parent=None):
        """
        Parameters
        ----------
        job:
            The episode, and the website context it is downloaded with: the
            supported providers and languages in priority order, the site's
            language codes, and its optional ``url_converter`` - a callable
            ``(episode_url, lang_code, provider) -> str | None`` turning the
            episode page URL into a provider redirect URL.  Without one the
            episode URL is passed to the downloader directly.
        settings_state:
            Shared settings dict (read-only inside the thread).
        """
        super().__init__(parent)
        context = job.context
        self._url = job.url
        self._series_name = job.series
        self._season_label = job.season
        self._ep_num = job.episode
        self._title = job.title
        self._settings = settings_state
        self._supported_providers = list(context.providers)
        self._supported_languages = list(context.languages)
        self._language_codes = dict(context.language_codes or {})
        self._url_converter = context.url_converter
        # Last percentage sent and when, for throttling progress_value.
        self._last_percent: int | None = None
        self._last_progress_at = 0.0
        # Set to this thread's id once run() starts; used by cancel() to kill
        # an in-flight ffmpeg/ffprobe in the correct thread.
        self._tid: int | None = None

        # What this attempt tried and how each combination ended, for the bug
        # report and the Failed list.  English whatever the interface
        # language; copied into the DownloadResult when the run ends.
        self.log_tag = (f"dl{next(_RUN_IDS)} {job.series[:24]} "
                        f"S{_season_number(job.season):02d}E{job.episode_code}")
        self.attempts: list[dict] = []
        # The enabled languages, qualities and providers that were tried.
        self.tried: dict = {}
        self.output_path = ""
        # Why the attempt failed when no single combination says so (a crash,
        # ffmpeg missing, nothing enabled).
        self.error = ""
        # Set when the episode's folder could not be created.
        self.folder_error = ""
        # Everything this attempt's thread printed or noted (session_log).
        self.captured_log: list[str] = []
        self._started = time.monotonic()
        # (language, provider) pairs already recorded as having no link - the
        # answer is the same for every quality, so it is recorded once.
        self._no_link_seen: set[tuple[str, str]] = set()
        # (provider, error) of link lookups whose traceback is in the log: a
        # lookup that fails the same way for every quality is shown in full once.
        self._lookup_errors_seen: set[tuple[str, str]] = set()

    # ------------------------------------------------------------------
    # Cancellation
    # ------------------------------------------------------------------

    def cancel(self) -> None:
        """Request a clean stop (from the GUI thread: Cancel, or the app closing).

        Sets the interruption flag so the combo loop bails out at its next
        check, and terminates any ffmpeg/ffprobe currently running in this
        worker's thread so the in-flight mux stops immediately.  The partial
        output file is removed by ``common.run_ffmpeg``.
        """
        self.requestInterruption()
        if self._tid is not None:
            common.cancel(self._tid)

    # ------------------------------------------------------------------
    # Thread entry point
    # ------------------------------------------------------------------

    def run(self) -> None:
        self._tid = threading.get_ident()
        # A recycled thread id must not inherit a previous worker's cancel flag.
        common.clear_cancel(self._tid)
        self._started = time.monotonic()
        # Whatever moves the bytes in this thread reports its progress here.
        common.set_progress_listener(self._on_transfer_progress)

        success, combo = False, ""
        session_log.begin_capture(self.log_tag)
        try:
            session_log.note(
                f"[download] start: {self._series_name} - {self._season_label} "
                f"E{episode_code(self._ep_num)} - {self._title} ({self._url})"
            )
            success, combo = self._download()
        except Exception:
            # Whatever went wrong, the episode must not hang under "Downloading"
            # holding a slot: it counts as a failed attempt and the queue moves on.
            self.error = traceback.format_exc()
            session_log.note(self.error)
            session_log.record_error(self.error)
            print(f"[download] ✗ unexpected error while downloading {self._url} "
                  "(details in the log)")
        finally:
            session_log.note(
                f"[download] {'finished' if success else 'failed'} after "
                f"{time.monotonic() - self._started:.1f}s"
            )
            self.captured_log = session_log.end_capture()
            common.set_progress_listener(None)
            # Copies, so the result shares nothing with this thread.
            result = DownloadResult(
                url=self._url,
                success=success,
                combo=combo,
                cancelled=not success and self.isInterruptionRequested(),
                error=self.error,
                folder_error=self.folder_error,
                output_path=self.output_path,
                tried=copy.deepcopy(self.tried),
                attempts=tuple(dict(entry) for entry in self.attempts),
                log=tuple(self.captured_log),
                seconds=time.monotonic() - self._started,
            )
            self.download_finished.emit(result)

    def _on_transfer_progress(self, fraction: float | None) -> None:
        """Pass a transfer's progress on to the GUI, a few times a second at most.

        Called in this worker's thread by downloaders.common.  The start of a
        transfer (None → -1) and its end (100) always go through.
        """
        percent = -1 if fraction is None else int(fraction * 100)
        if percent == self._last_percent:
            return
        now = time.monotonic()
        boundary = percent in (-1, 100) or self._last_percent in (None, -1)
        if not boundary and now - self._last_progress_at < _PROGRESS_INTERVAL:
            return
        self._last_percent = percent
        self._last_progress_at = now
        self.progress_value.emit(self._url, percent)

    def _download(self) -> tuple[bool, str]:
        """Try every enabled combination; ``(True, combo)`` for the first that works."""
        # ffmpeg is required to mux every download.  Check once up front so we
        # fail fast with a clear message instead of re-resolving the stream URL
        # for every language/quality/provider combination only to hit the same
        # missing-ffmpeg wall each time.
        if not _ffmpeg_available():
            self.error = "ffmpeg was not found - neither next to the program nor on the PATH"
            session_log.note(f"[download] {self.error}")
            self.progress.emit(
                self._url,
                tr("ffmpeg not found - install it and add it to your PATH, then retry"),
            )
            return False, ""

        enabled_languages = settings_manager.get_enabled_languages(
            self._settings, self._supported_languages
        )
        enabled_providers = settings_manager.get_enabled_providers(
            self._settings, self._supported_providers
        )
        available_qualities = settings_manager.get_available_qualities(self._settings)
        self.tried = {
            "languages": enabled_languages,
            "qualities": available_qualities,
            "providers": enabled_providers,
        }
        if not (enabled_languages and enabled_providers and available_qualities):
            self.error = ("nothing to try: none of this website's languages or providers "
                          "is enabled in Settings")
            session_log.note(f"[download] {self.error}")

        # Resolve the destination via the shared helper so it always matches
        # the main-menu "already downloaded" check.
        download_path, file_name = episode_dir_and_name(
            self._settings, self._series_name, self._season_label,
            self._ep_num, self._title,
        )
        self.output_path = os.path.join(download_path, file_name)

        # Last-ditch guard: if the file appeared since it was queued (e.g. a
        # parallel download of the same title from another site), skip it.
        if os.path.exists(self.output_path):
            self.progress.emit(self._url, "  ↳ " + tr("already downloaded - skipping"))
            return True, "already downloaded"

        try:
            os.makedirs(download_path, exist_ok=True)
        except OSError as exc:
            # Every combination would only fail writing the file, after
            # finding a stream for nothing - so stop right here.
            self.folder_error = f"could not create the folder {download_path!r}: {exc}"
            session_log.note(f"[download] {self.folder_error}")
            self.progress.emit(self._url, "  ↳ " + tr(
                "could not create folder {folder}: {error}",
                folder=repr(download_path), error=exc,
            ))
            return False, ""

        for language in enabled_languages:
            # Resolve the display name to the site-internal language code.
            lang_code = self._language_codes.get(language, language)

            for quality in available_qualities:
                for provider in enabled_providers:

                    # Stop promptly when a shutdown/cancel has been requested,
                    # before doing any more network work or launching ffmpeg.
                    if self.isInterruptionRequested():
                        session_log.note("[download] cancelled")
                        return False, ""

                    # --- URL conversion -----------------------------------
                    if self._url_converter is not None:
                        started = time.monotonic()
                        try:
                            provider_url = self._url_converter(self._url, lang_code, provider)
                        except Exception as exc:
                            # A crashing lookup costs this combination only.
                            if (provider, repr(exc)) not in self._lookup_errors_seen:
                                self._lookup_errors_seen.add((provider, repr(exc)))
                                session_log.note_exception(
                                    f"[download] looking up the {provider} link raised:")
                            self._attempt(language, None, provider, "link lookup error",
                                          seconds=time.monotonic() - started, error=repr(exc))
                            self.progress.emit(self._url, "  ↳ " + tr(
                                "error with {provider}: {error}", provider=provider, error=exc,
                            ))
                            continue
                        if provider_url is None:
                            # This language/provider combo doesn't exist for
                            # this episode - skip without counting as a failure.
                            self._attempt(language, None, provider, "no link",
                                          seconds=time.monotonic() - started)
                            self.progress.emit(
                                self._url,
                                "  ↳ " + tr("skipped: {language} / {provider} not available",
                                            language=tr(language), provider=provider),
                            )
                            continue
                    else:
                        provider_url = self._url
                    # ------------------------------------------------------

                    combo = f"{language} / {quality} / {provider}"
                    self.progress.emit(self._url, tr(
                        "Trying {combination}",
                        combination=f"{tr(language)} / {quality} / {provider}",
                    ))
                    # A new combination starts from nothing.
                    self._on_transfer_progress(None)

                    started = time.monotonic()
                    error = ""
                    try:
                        success = downloader_mapper.map(
                            provider, provider_url, download_path, file_name, quality
                        )
                    except Exception as exc:
                        session_log.note_exception(f"[download] {provider} raised:")
                        error = repr(exc)
                        self.progress.emit(self._url, "  ↳ " + tr(
                            "error with {provider}: {error}", provider=provider, error=exc,
                        ))
                        success = False

                    self._attempt(
                        language, quality, provider,
                        "downloaded" if success else ("error" if error else "failed"),
                        seconds=time.monotonic() - started, error=error,
                        hoster_url=provider_url,
                    )
                    if success:
                        return True, combo

        # All combinations exhausted without a successful download
        return False, ""

    def _attempt(self, language: str, quality: str | None, provider: str, result: str,
                 *, seconds: float | None = None, error: str = "",
                 hoster_url: str | None = None) -> None:
        """Remember how one combination ended, for the bug report (in English).

        *quality* is None for a link lookup, which does not depend on it - and
        a "no link" answer is recorded once per language and provider instead
        of once per quality.
        """
        if result == "no link":
            if (language, provider) in self._no_link_seen:
                return
            self._no_link_seen.add((language, provider))

        entry = {
            "at": round(time.monotonic() - self._started, 1),
            "language": language,
            "quality": quality,
            "provider": provider,
            "result": result,
        }
        if seconds is not None:
            entry["seconds"] = round(seconds, 1)
        if error:
            entry["error"] = error
        if hoster_url:
            entry["hoster_url"] = hoster_url
        if len(self.attempts) < _MAX_RECORDED_COMBINATIONS:
            self.attempts.append(entry)

        took = f" after {seconds:.1f}s" if seconds is not None else ""
        session_log.note(
            f"[download] {language} / {quality or 'any quality'} / {provider}: {result}{took}"
            + (f" - {error}" if error else "")
            + (f" - {hoster_url}" if hoster_url else "")
        )