"""The Failed list: downloads that gave up, kept until dealt with.

Saved as ``failed_downloads.json`` next to ``settings.json``, so the list -
and the means to retry what is on it - survives a restart.  Each record is a
plain JSON-safe dict: the same fields the bug report's failure section reads
(see download_manager), plus

    id              unique; what the views select and act on
    reason          a failure_reasons code ("http_404", "network", …)
    reason_detail   the line the reason was read from, or ""
    ep_num          the episode number as the site gave it (for a retry)

The newest failure comes first, and one URL is on the list at most once: a
second failure of the same episode replaces the first.

All methods are for the GUI thread.  Writing is debounced, so a burst of
failures (or clearing the list) costs one write, and :meth:`flush` writes
whatever is pending - called on close, before the process may exit hard.
"""

import json
import os
import uuid
from pathlib import Path

from PySide6 import QtCore

from app_paths import base_dir

FILE_NAME = "failed_downloads.json"
_FORMAT_VERSION = 1

MAX_RECORDS = 100          # the oldest drop off beyond this
MAX_LOG_LINES = 40         # tail of each attempt's log kept
MAX_LINE_LENGTH = 1000     # per log line
MAX_ATTEMPTS = 100         # combinations kept per record
_SAVE_DELAY_MS = 300


def default_path() -> Path:
    return base_dir() / FILE_NAME


def new_id() -> str:
    return uuid.uuid4().hex


def _trimmed(record: dict) -> dict:
    """*record* cut down to what is worth keeping on disk."""
    record = dict(record)
    log = record.get("log")
    if isinstance(log, (list, tuple)):
        record["log"] = [str(line)[:MAX_LINE_LENGTH] for line in log[-MAX_LOG_LINES:]]
    attempts = record.get("attempts")
    if isinstance(attempts, (list, tuple)):
        record["attempts"] = [dict(a) for a in attempts[:MAX_ATTEMPTS] if isinstance(a, dict)]
    record.setdefault("id", new_id())
    return record


class FailedDownloadStore(QtCore.QObject):
    """The failed downloads, newest first, persisted to a JSON file.

    Emits ``changed`` after every change.  Records handed out are the stored
    dicts themselves: treat them as read-only.
    """

    changed = QtCore.Signal()

    def __init__(self, path: Path | None = None, parent=None):
        super().__init__(parent)
        self._path = Path(path) if path is not None else default_path()
        self._records: list[dict] = []
        self._dirty = False
        self._warned_write = False
        self._save_timer = QtCore.QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(_SAVE_DELAY_MS)
        self._save_timer.timeout.connect(self.flush)
        self._load()

    # ------------------------------------------------------------------
    # Reading
    # ------------------------------------------------------------------

    def records(self) -> list[dict]:
        return list(self._records)

    def __len__(self) -> int:
        return len(self._records)

    def get(self, record_id: str) -> dict | None:
        return next((r for r in self._records if r.get("id") == record_id), None)

    def urls(self) -> set[str]:
        return {r.get("url") for r in self._records}

    # ------------------------------------------------------------------
    # Changing
    # ------------------------------------------------------------------

    def add(self, record: dict) -> dict:
        """Put *record* at the top, replacing an older failure of the same URL."""
        record = _trimmed(record)
        url = record.get("url")
        self._records = [r for r in self._records if r.get("url") != url]
        self._records.insert(0, record)
        del self._records[MAX_RECORDS:]
        self._changed()
        return record

    def remove(self, ids) -> list[dict]:
        """Take the records with these ids off the list; returns them (for Undo)."""
        ids = set(ids)
        removed = [r for r in self._records if r.get("id") in ids]
        if removed:
            self._records = [r for r in self._records if r.get("id") not in ids]
            self._changed()
        return removed

    def remove_urls(self, urls) -> list[dict]:
        """Take the records of these episode URLs off the list; returns them."""
        urls = set(urls)
        return self.remove([r.get("id") for r in self._records if r.get("url") in urls])

    def clear(self) -> list[dict]:
        """Empty the list; returns what was on it (for Undo)."""
        removed, self._records = self._records, []
        if removed:
            self._changed()
        return removed

    def restore(self, records) -> None:
        """Put back records taken off with :meth:`remove` or :meth:`clear` (Undo).

        A URL that failed again in the meantime keeps its newer record.
        """
        present = self.urls()
        ids = {r.get("id") for r in self._records}
        back = [r for r in records if r.get("url") not in present and r.get("id") not in ids]
        if not back:
            return
        merged = self._records + back
        # Newest first again; the time is ISO 8601 with one offset, so it sorts.
        merged.sort(key=lambda r: str(r.get("time", "")), reverse=True)
        self._records = merged[:MAX_RECORDS]
        self._changed()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def flush(self) -> None:
        """Write pending changes now."""
        self._save_timer.stop()
        if not self._dirty:
            return
        self._dirty = False
        payload = {"version": _FORMAT_VERSION, "failed": self._records}
        temp = self._path.with_name(self._path.name + ".tmp")
        try:
            with open(temp, "w", encoding="utf-8", newline="\n") as f:
                json.dump(payload, f, ensure_ascii=False, indent=1, default=str)
            os.replace(temp, self._path)
        except OSError as exc:
            # A read-only program folder: the list still works, for this session.
            if not self._warned_write:
                self._warned_write = True
                print(f"[failed] Could not save {self._path}: {exc}")
            try:
                temp.unlink()
            except OSError:
                pass

    def _changed(self) -> None:
        self._dirty = True
        self._save_timer.start()
        self.changed.emit()

    def _load(self) -> None:
        try:
            text = self._path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return
        except OSError as exc:
            print(f"[failed] Could not read {self._path}: {exc}")
            return
        try:
            payload = json.loads(text)
            records = payload["failed"] if isinstance(payload, dict) else None
            if not isinstance(records, list):
                raise ValueError("no list of failed downloads")
        except (ValueError, KeyError, TypeError) as exc:
            # Keep the damaged file for a look, and start over.
            bad = self._path.with_name(self._path.name + ".bad")
            try:
                os.replace(self._path, bad)
                print(f"[failed] {self._path.name} could not be read ({exc}); "
                      f"kept as {bad.name}, starting with an empty list")
            except OSError:
                print(f"[failed] {self._path.name} could not be read ({exc})")
            return
        seen: set[str] = set()
        for record in records:
            if not isinstance(record, dict) or not record.get("url"):
                continue
            if record["url"] in seen:
                continue
            seen.add(record["url"])
            self._records.append(_trimmed(record))
        del self._records[MAX_RECORDS:]
