"""Download queue, worker pool, the Failed list, and shutdown-when-done.

:class:`DownloadManager` is the controller behind the Downloads area.  It owns
the queue, starts an :class:`EpisodeDownloadWorker` per episode up to the
simultaneous-downloads limit, spaces those starts out by the configured
download delay, sends a failed episode to the back of the queue for another
attempt, and keeps the ones that ran out of attempts on the Failed list
(failed_downloads) - with the reason, and the means to retry them, even after
a restart.  Optionally it shuts the machine down once the queue drains, with a
warning window to cancel that (see shutdown_popup).

It draws nothing: the views in ui/ show its three models - active, pending,
failed - and call its methods for their buttons.
"""

import sys
import subprocess
import time
import traceback
from collections import deque
from datetime import datetime
from typing import NamedTuple
from urllib.parse import urlparse

from PySide6 import QtCore

import failure_reasons
import session_log
import settings_manager
import site_mirrors
import version
from download_jobs import DownloadJob, DownloadResult, SiteContext
from download_worker import EpisodeDownloadWorker, is_already_downloaded
from failed_downloads import FailedDownloadStore, new_id
from i18n import tr
from shutdown_popup import ShutdownPopup
from ui.download_models import (
    ActiveDownloadsModel, ActiveItem, FailedDownloadsModel, PendingQueueModel, QueuedItem,
)

# Seconds between scheduling the shutdown-when-done and the PC switching off -
# the time the warning window gives to cancel it.
_SHUTDOWN_DELAY = 60

# Failed-list entries listed by name in a bug report.
_REPORTED_FAILED = 15


class EnqueueSummary(NamedTuple):
    queued: int
    already_downloaded: int
    already_queued: int


class RetrySummary(NamedTuple):
    queued: int
    already_downloaded: int      # the file exists by now: taken off the list
    already_queued: int          # queued or downloading already: taken off the list
    unavailable: int             # left on the list (see blocked_sites)
    blocked_sites: tuple         # sites with no provider or language enabled


def _episode_number(record: dict):
    """The episode number a record was made with, for rebuilding its job."""
    value = record.get("ep_num")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value
    text = str(record.get("episode", "0"))
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return 0


class DownloadManager(QtCore.QObject):
    """Owns the download queue, the workers and the Failed list.

    Parameters
    ----------
    settings_state : dict
        Shared mutable settings dict (read for ``simultaneous_downloads``,
        ``download_delay``, ``failed_retries``, ``shutdown_when_done`` and the
        enabled providers/languages).  Held by reference so live changes are
        seen.
    contexts : dict
        ``{site: SiteContext}`` for every website that can download - how a
        failed download found again after a restart gets retried.
    store : FailedDownloadStore, optional
        Where the Failed list lives; by default ``failed_downloads.json`` next
        to the settings.

    Signals
    -------
    counts_changed(active, pending, failed)
        After anything that changes one of the three numbers.
    download_failed(record)
        A download ran out of attempts and went onto the Failed list.
    """

    counts_changed = QtCore.Signal(int, int, int)
    download_failed = QtCore.Signal(dict)

    def __init__(self, settings_state: dict, contexts: dict[str, SiteContext] | None = None,
                 store: FailedDownloadStore | None = None, parent=None):
        super().__init__(parent)
        self._settings = settings_state
        self._contexts: dict[str, SiteContext] = dict(contexts or {})
        self._store = store if store is not None else FailedDownloadStore(parent=self)

        self.active_model = ActiveDownloadsModel(self)
        self.pending_model = PendingQueueModel(self)
        self.failed_model = FailedDownloadsModel(self._store, self)

        # Running workers keyed by episode URL.
        self._workers: dict[str, EpisodeDownloadWorker] = {}
        # url -> retries already spent on it.  Entries only live here between
        # the first failure and either a success or the retry limit.
        self._retry_counts: dict[str, int] = {}
        # URLs the user cancelled while they ran - their result is a cancel,
        # not a failure to retry.
        self._user_cancelled: set[str] = set()
        # The latest finished downloads, (time, url, label, combo, run), so a
        # bug report shows what did work - and which failures a retry fixed.
        self._recent_successes: deque = deque(maxlen=50)
        # Ensures the shutdown-when-done action fires at most once - until it
        # is cancelled, which re-arms it for the next batch.
        self._shutdown_initiated: bool = False
        # The warning window of a scheduled shutdown, while there is one.
        self._shutdown_popup: ShutdownPopup | None = None

        # time.monotonic() of the most recent worker start, or None while
        # nothing has started yet.  The download delay is measured from here.
        self._last_start: float | None = None
        # Re-runs the launch loop once the delay has elapsed.  Single-shot and
        # reused, so re-starting it just moves the one pending wake-up rather
        # than stacking timers.
        self._launch_timer = QtCore.QTimer(self)
        self._launch_timer.setSingleShot(True)
        self._launch_timer.timeout.connect(self._try_launch_downloads)

        self._store.changed.connect(self._emit_counts)

    # ------------------------------------------------------------------
    # State
    # ------------------------------------------------------------------

    @property
    def failed_store(self) -> FailedDownloadStore:
        return self._store

    def counts(self) -> tuple[int, int, int]:
        """``(downloading, pending, failed)``."""
        return len(self._workers), len(self.pending_model), len(self._store)

    def pending_work(self) -> tuple[int, int]:
        """``(downloading, queued)`` - what would be lost by quitting now.

        Exposed for the update flow, which restarts the app and so has to warn
        before throwing away downloads that are part-finished.
        """
        return len(self._workers), len(self.pending_model)

    def flush(self) -> None:
        """Save the Failed list now (on close, before the process may exit hard)."""
        self._store.flush()

    def report_snapshot(self) -> dict:
        """The queue as it is right now, for a bug report (F12)."""
        now = time.time()
        failed = self._store.records()
        return {
            "active": [
                {
                    "url": item.job.url,
                    "label": item.job.label,
                    "status": item.status,
                    "seconds": now - (item.started or now),
                }
                for item in self.active_model.items()
            ],
            "pending_count": len(self.pending_model),
            "pending": [self._queue_label(item) for item in self.pending_model.head(30)],
            "retries": dict(self._retry_counts),
            "recent_successes": [
                {"time": when, "url": url, "label": label, "combo": combo, "run": run}
                for when, url, label, combo, run in self._recent_successes
            ],
            "shutdown_scheduled": self._shutdown_popup is not None,
            "failed_count": len(failed),
            "failed_list": [
                {
                    "time": record.get("time", "?"),
                    "label": (f"{record.get('series', '?')} - {record.get('season', '?')} "
                              f"E{record.get('episode', '?')} - {record.get('title', '?')}"),
                    "reason": failure_reasons.reason(record.get("reason", "")).title
                              + (f" ({record['reason_detail']})" if record.get("reason_detail")
                                 else ""),
                    "url": record.get("url", "?"),
                }
                for record in failed[:_REPORTED_FAILED]
            ],
        }

    # ------------------------------------------------------------------
    # Queueing
    # ------------------------------------------------------------------

    def enqueue(self, episodes: list[tuple], context: SiteContext) -> EnqueueSummary:
        """Queue every episode that isn't already downloaded, running, or pending.

        *episodes* is the ``(url, series_name, season_label, ep_num, title)``
        list produced by a site page's ``get_selected_urls()``; *context* is
        the website they are from.  Queueing an episode takes an older
        failure of it off the Failed list - that is being dealt with now.
        """
        existing = set(self._workers) | self.pending_model.urls()
        items: list[QueuedItem] = []
        downloaded = duplicates = 0
        for url, series_name, season_label, ep_num, title in episodes:
            if url in existing:
                duplicates += 1
                continue
            if is_already_downloaded(self._settings, series_name, season_label, ep_num, title):
                downloaded += 1
                continue
            items.append(QueuedItem(DownloadJob(url, series_name, season_label, ep_num,
                                                title, context)))
            existing.add(url)

        self.pending_model.append(items)
        if items:
            self._store.remove_urls(item.job.url for item in items)
        if downloaded:
            print(f"[download] Skipped {downloaded} already-downloaded episode(s)")
        print(f"[download] Queued {len(items)} episode(s)…")
        self._try_launch_downloads()
        return EnqueueSummary(len(items), downloaded, duplicates)

    def remove_queued(self, urls) -> list[tuple[int, QueuedItem]]:
        """Take episodes out of the queue; returns them for :meth:`restore_queued`."""
        removed = self.pending_model.remove_urls(urls)
        for _position, item in removed:
            self._retry_counts.pop(item.job.url, None)
        if removed:
            print(f"[download] Removed {len(removed)} episode(s) from the queue")
            self._emit_counts()
        return removed

    def clear_queue(self) -> list[tuple[int, QueuedItem]]:
        """Empty the queue (running downloads go on); returns it for Undo."""
        removed = self.pending_model.clear()
        for _position, item in removed:
            self._retry_counts.pop(item.job.url, None)
        if removed:
            print(f"[download] Cleared the queue ({len(removed)} episode(s))")
            self._emit_counts()
        return removed

    def restore_queued(self, removed: list[tuple[int, QueuedItem]]) -> int:
        """Undo :meth:`remove_queued` / :meth:`clear_queue`; returns how many came back.

        Episodes queued or started again in the meantime are not doubled.
        """
        busy = set(self._workers) | self.pending_model.urls()
        back = [(position, item) for position, item in removed if item.job.url not in busy]
        for _position, item in back:
            if item.retry:
                self._retry_counts[item.job.url] = item.retry
        self.pending_model.restore(back)
        self._try_launch_downloads()
        return len(back)

    def cancel(self, url: str) -> bool:
        """Stop a running download.  It goes onto the Failed list as cancelled."""
        worker = self._workers.get(url)
        if worker is None or url in self._user_cancelled:
            return False
        self._user_cancelled.add(url)
        print(f"[download] Cancelling {url}")
        worker.cancel()
        self.active_model.update(url, cancelling=True)
        return True

    # ------------------------------------------------------------------
    # The Failed list
    # ------------------------------------------------------------------

    def retry_failed(self, ids) -> RetrySummary:
        """Queue failed downloads again - at the *front*, with fresh retries.

        The user asked for these now, so they go before the rest of the queue.
        A record is only left on the list when its website cannot download
        right now (no provider or language enabled for it, or a site this
        build no longer has); everything else is taken off - including ones
        already downloaded or queued meanwhile.
        """
        records = [r for r in (self._store.get(i) for i in ids) if r is not None]
        existing = set(self._workers) | self.pending_model.urls()
        items: list[QueuedItem] = []
        done: list[str] = []
        downloaded = busy = unavailable = 0
        blocked: set[str] = set()
        for record in records:
            url = record.get("url", "")
            context = self._contexts.get(record.get("site", ""))
            if context is None or not context.downloads_supported:
                unavailable += 1
                continue
            if not (settings_manager.get_enabled_providers(self._settings, list(context.providers))
                    and settings_manager.get_enabled_languages(self._settings,
                                                               list(context.languages))):
                unavailable += 1
                blocked.add(context.site)
                continue
            if url in existing:
                busy += 1
                done.append(record["id"])
                continue
            job = DownloadJob(url, record.get("series", ""), record.get("season", ""),
                              _episode_number(record), record.get("title", ""), context)
            if is_already_downloaded(self._settings, job.series, job.season, job.episode,
                                     job.title):
                downloaded += 1
                done.append(record["id"])
                continue
            self._retry_counts.pop(url, None)
            items.append(QueuedItem(job))
            existing.add(url)
            done.append(record["id"])

        self._store.remove(done)
        self.pending_model.insert_front(items)
        if items:
            print(f"[download] Retrying {len(items)} failed episode(s) first")
        self._try_launch_downloads()
        return RetrySummary(len(items), downloaded, busy, unavailable, tuple(sorted(blocked)))

    def retry_all_failed(self) -> RetrySummary:
        return self.retry_failed([r["id"] for r in self._store.records()])

    def dismiss_failed(self, ids) -> list[dict]:
        """Take records off the Failed list; returns them for :meth:`restore_failed`."""
        return self._store.remove(ids)

    def clear_failed(self) -> list[dict]:
        return self._store.clear()

    def restore_failed(self, records: list[dict]) -> None:
        self._store.restore(records)

    # ------------------------------------------------------------------
    # Worker lifecycle
    # ------------------------------------------------------------------

    def _download_delay(self) -> float:
        """Seconds to leave between two download starts, from the settings.

        Hosts that rate limit react to how fast requests arrive, not to how
        many run at once, so the queue spaces its starts out even when the
        concurrency limit would allow several at the same moment.  A junk value
        in a hand-edited settings file falls back to the default rather than
        stalling the queue forever.
        """
        try:
            return max(0.0, float(self._settings.get("download_delay", 2)))
        except (TypeError, ValueError):
            return 2.0

    def _failed_retry_limit(self) -> int:
        """How often a completely failed episode may be retried, from the settings.

        Clamped to the 0-5 the Settings page offers, so a hand-edited settings
        file cannot make the queue cycle a dead episode indefinitely.
        """
        try:
            return max(0, min(5, int(self._settings.get("failed_retries", 1))))
        except (TypeError, ValueError):
            return 1

    def _try_launch_downloads(self) -> None:
        """Spawn new EpisodeDownloadWorkers up to the simultaneous-downloads limit.

        Starts are additionally spaced by the download delay: when the next one
        would come too soon it is left queued and a timer re-enters this method
        once enough time has passed.
        """
        max_concurrent = self._settings.get("simultaneous_downloads", 3)
        delay = self._download_delay()

        while len(self._workers) < max_concurrent and len(self.pending_model):
            if self._last_start is not None:
                remaining = delay - (time.monotonic() - self._last_start)
                if remaining > 0:
                    # Come back when this slot is allowed to start.
                    self._launch_timer.start(int(remaining * 1000) + 1)
                    break
            if self._start_next():
                self._last_start = time.monotonic()

        self._emit_counts()

    def _start_next(self) -> bool:
        """Pop the head of the queue and start a worker for it.

        Returns True when a worker was actually started; a duplicate entry for
        an already-running episode is dropped and returns False, so it does not
        consume a delay slot.
        """
        item = self.pending_model.pop_front()
        if item is None:
            return False
        job = item.job
        if job.url in self._workers:
            return False  # already running (duplicate queue entry guard)

        print(f"[download] Starting  {job.title!r}  ({job.season} E{job.episode_code})")
        worker = EpisodeDownloadWorker(job, self._settings, parent=self)
        worker.progress.connect(self._on_download_progress)
        worker.progress_value.connect(self._on_progress_value)
        worker.download_finished.connect(self._on_worker_finished)
        # Delete the QThread object once it has truly finished (built-in
        # finished, fired after run() returns) so completed workers don't
        # pile up as children for the life of the session.
        worker.finished.connect(worker.deleteLater)
        self._workers[job.url] = worker
        self.active_model.add(ActiveItem(
            job=job,
            run=self._retry_counts.get(job.url, 0) + 1,
            runs_allowed=self._failed_retry_limit() + 1,
            started=time.time(),
        ))
        worker.start()
        return True

    def _on_worker_finished(self, result: DownloadResult) -> None:
        """Slot called in the main thread when an EpisodeDownloadWorker finishes."""
        url = result.url
        self._workers.pop(url, None)
        active = self.active_model.take(url)
        job = active.job if active is not None else None
        user_cancelled = url in self._user_cancelled
        self._user_cancelled.discard(url)
        # Which run of this episode just ended (1 = the first try) - read
        # before a requeue below starts counting the next one.
        run = self._retry_counts.get(url, 0) + 1

        if result.success:
            print(f"[download] ✓ {url} via {result.combo}")
            self._retry_counts.pop(url, None)
            self._recent_successes.append(
                (time.time(), url, job.label if job else url, result.combo, run))
            # An older failure of this episode is history now.
            self._store.remove_urls([url])
        elif result.cancelled or user_cancelled:
            self._retry_counts.pop(url, None)
            print(f"[download] Cancelled {url}")
            if job is not None:
                try:
                    self._store.add(self._failed_record(job, result, run, "cancelled"))
                except Exception:
                    traceback.print_exc()
        else:
            requeued = job is not None and self._requeue_failed(job)
            if not requeued:
                print(f"[download] ✗ {url} - no working combination found")
                self._retry_counts.pop(url, None)
            # Recording must never stall the queue: whatever goes wrong in it,
            # the launches below still happen.
            if job is not None:
                try:
                    outcome = "retry queued" if requeued else "gave up"
                    session_log.record_failure(self._report_record(job, result, run, outcome))
                    if not requeued:
                        record = self._store.add(self._failed_record(job, result, run, outcome))
                        self.download_failed.emit(record)
                except Exception:
                    traceback.print_exc()
        self._try_launch_downloads()
        self._maybe_shutdown()

    def _report_record(self, job: DownloadJob, result: DownloadResult, run: int,
                       outcome: str) -> dict:
        """What a failed attempt tried and why, as the bug report (F12) reads it.

        The settings that mattered are stored as they were for this attempt:
        users tend to change them before they report a problem.
        """
        site = job.site or site_mirrors.canonical(urlparse(job.url).hostname or "") or ""
        settings = self._settings
        return {
            "time": datetime.now().astimezone().isoformat(timespec="seconds"),
            "build": version.BUILD,
            "outcome": outcome,
            "run": run,
            "runs_allowed": self._failed_retry_limit() + 1,
            "site": site,
            "mirrors": site_mirrors.status(site) if site in site_mirrors.SITE_MIRRORS else [],
            "url": job.url,
            "series": job.series,
            "season": job.season,
            "episode": job.episode_code,
            "title": job.title,
            "output_path": result.output_path,
            "tried": result.tried,
            "settings": {key: settings.get(key) for key in (
                "download_path", "max_quality", "min_quality", "simultaneous_downloads",
                "download_delay", "failed_retries")},
            "other_downloads_running": len(self._workers),
            "attempts": list(result.attempts),
            "error": result.error or result.folder_error,
            "log": list(result.log),
        }

    def _failed_record(self, job: DownloadJob, result: DownloadResult, run: int,
                       outcome: str) -> dict:
        """A record for the Failed list: the report's, plus what the list needs."""
        code, detail = failure_reasons.classify_result(result)
        if outcome == "cancelled":
            code, detail = "cancelled", ""
        record = self._report_record(job, result, run, outcome)
        record.update({
            "id": new_id(),
            "reason": code,
            "reason_detail": detail,
            "ep_num": job.episode,
            "folder_error": result.folder_error,
        })
        return record

    def _requeue_failed(self, job: DownloadJob) -> bool:
        """Put a failed episode back on the queue, if it has retries left.

        The entry goes on the *back* rather than straight back into a worker
        slot: whatever made it fail - a provider having a bad minute, a host
        rate limiting us - is most likely to have passed by the time the rest
        of the queue has been worked through.  Returns True when the episode
        was requeued, so the caller knows not to report it as finally failed.
        """
        limit = self._failed_retry_limit()
        used = self._retry_counts.get(job.url, 0)
        if used >= limit:
            return False
        self._retry_counts[job.url] = used + 1
        self.pending_model.append([QueuedItem(job, retry=used + 1, retry_limit=limit)])
        print(f"[download] ✗ {job.url} - failed, retry {used + 1}/{limit} queued at the back")
        return True

    def _on_download_progress(self, url: str, message: str) -> None:
        print(f"[download] {message} ({url})")
        self.active_model.update(url, status=message.strip())

    def _on_progress_value(self, url: str, percent: int) -> None:
        self.active_model.update(url, percent=percent)

    def _emit_counts(self) -> None:
        self.counts_changed.emit(*self.counts())

    def _queue_label(self, item: QueuedItem) -> str:
        """One-line label for a queued episode, as the bug report lists it.

        An episode that is only in the queue again because it failed carries a
        ``(retry n/m)`` marker.
        """
        label = item.job.label
        if item.retry:
            label += "  " + tr("(retry {count}/{limit})",
                               count=item.retry, limit=item.retry_limit)
        return label

    # ------------------------------------------------------------------
    # Shutdown-when-done
    # ------------------------------------------------------------------

    def _maybe_shutdown(self) -> None:
        """Shut the PC down once everything has finished, if the user enabled it."""
        if self._workers or len(self.pending_model):
            return
        if not self._settings.get("shutdown_when_done", False):
            return
        if self._shutdown_initiated:
            return
        self._shutdown_initiated = True
        if self._shutdown_pc():
            self._show_shutdown_popup()

    @staticmethod
    def _shutdown_pc() -> bool:
        """Schedule the shutdown; True when it is now counting down and can be cancelled.

        The countdown is the operating system's own, so the PC shuts down on
        time whatever happens to the warning window - or to Aniloader.
        """
        print("[download] All downloads finished - initiating system shutdown.")
        try:
            if sys.platform.startswith("win"):
                print(f"[download] Shutting down in {_SHUTDOWN_DELAY}s. Cancel with:  shutdown /a")
                return _run_quietly(["shutdown", "/s", "/t", str(_SHUTDOWN_DELAY)])
            if sys.platform == "darwin":
                # Immediate: there is no countdown left to cancel.
                subprocess.Popen(
                    ["osascript", "-e",
                     'tell application "System Events" to shut down']
                )
                return False
            minutes = max(1, round(_SHUTDOWN_DELAY / 60))
            print(f"[download] Shutting down in {minutes} minute(s). Cancel with:  shutdown -c")
            return _run_quietly(["shutdown", "-h", f"+{minutes}"])
        except Exception as exc:
            print(f"[download] Could not initiate shutdown: {exc}")
            return False

    @staticmethod
    def _cancel_command() -> list[str]:
        """The command that calls off the shutdown _shutdown_pc() scheduled."""
        return ["shutdown", "/a"] if sys.platform.startswith("win") else ["shutdown", "-c"]

    def _show_shutdown_popup(self) -> None:
        """Warn about the scheduled shutdown, with a way to cancel it."""
        self._shutdown_popup = ShutdownPopup(_SHUTDOWN_DELAY)
        self._shutdown_popup.cancel_requested.connect(self._on_shutdown_cancel_requested)
        self._shutdown_popup.show_on_top()

    def _on_shutdown_cancel_requested(self) -> None:
        """Call the shutdown off - the warning's Cancel button."""
        popup = self._shutdown_popup
        try:
            cancelled = _run_quietly(self._cancel_command())
        except Exception as exc:
            print(f"[download] Could not cancel the shutdown: {exc}")
            cancelled = False

        if not cancelled:
            if popup is not None:
                popup.show_cancel_failed(" ".join(self._cancel_command()))
            return

        print("[download] Shutdown cancelled.")
        # Re-armed: the setting is still on, so the next batch that finishes
        # may shut the PC down again - with the same warning to cancel it.
        self._shutdown_initiated = False
        if popup is not None:
            popup.close()
        self._shutdown_popup = None


def _run_quietly(command: list[str]) -> bool:
    """Run *command* to completion without a console window; True on success.

    A failure is printed with the command's own message - the shutdown command
    says why it refused - so the console shows more than a bare error code.
    """
    flags = subprocess.CREATE_NO_WINDOW if sys.platform.startswith("win") else 0
    result = subprocess.run(command, capture_output=True, timeout=15, creationflags=flags)
    if result.returncode != 0:
        output = (result.stderr or result.stdout or b"").decode(errors="replace").strip()
        print(f"[download] {' '.join(command)} failed ({result.returncode}): {output}")
    return result.returncode == 0
