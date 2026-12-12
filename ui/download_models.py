"""List models over the download state, for the views in ui/downloads_view.py.

* :class:`ActiveDownloadsModel` - the episodes downloading right now, with
  their live status line and progress;
* :class:`PendingQueueModel` - the queue itself, in order.  It *is* the
  queue's storage: the manager pops from its front and appends to its back,
  so the view is updated row by row, never rebuilt - which keeps a queue of a
  thousand episodes cheap;
* :class:`FailedDownloadsModel` - the Failed list, mirrored from a
  :class:`~failed_downloads.FailedDownloadStore`.

Every row's object is available under :data:`ITEM_ROLE`; the delegates in
ui/download_delegates.py paint from it.
"""

from dataclasses import dataclass

from PySide6 import QtCore

from download_jobs import DownloadJob

ITEM_ROLE = int(QtCore.Qt.ItemDataRole.UserRole) + 1

_NO_PARENT = QtCore.QModelIndex()


@dataclass(eq=False)
class ActiveItem:
    """One running download, as the Downloading tab shows it."""

    job: DownloadJob
    run: int = 1              # 1 = first try, 2 = first retry, …
    runs_allowed: int = 1
    started: float = 0.0      # time.time()
    status: str = ""          # latest progress line, translated
    percent: int = -1         # 0-100, -1 while unknown
    cancelling: bool = False


@dataclass(eq=False)
class QueuedItem:
    """One episode waiting in the queue."""

    job: DownloadJob
    retry: int = 0            # which automatic retry this is (0 = none)
    retry_limit: int = 0


class _ListModel(QtCore.QAbstractListModel):
    """A flat list of Python objects; row text comes from :meth:`_display`."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items: list = []

    def rowCount(self, parent=_NO_PARENT):
        return 0 if parent.isValid() else len(self._items)

    def data(self, index, role=QtCore.Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self._items):
            return None
        item = self._items[index.row()]
        if role == ITEM_ROLE:
            return item
        if role == QtCore.Qt.ItemDataRole.DisplayRole:
            return self._display(item)
        return None

    def _display(self, item) -> str:
        return str(item)

    def item_at(self, row: int):
        return self._items[row] if 0 <= row < len(self._items) else None

    def items(self) -> list:
        return list(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def _insert(self, row: int, items: list) -> None:
        if not items:
            return
        row = max(0, min(row, len(self._items)))
        self.beginInsertRows(_NO_PARENT, row, row + len(items) - 1)
        self._items[row:row] = items
        self.endInsertRows()

    def _remove_rows(self, rows) -> list[tuple[int, object]]:
        """Remove the rows at *rows* (any order); returns ``(row, item)`` pairs, ascending."""
        rows = sorted(set(r for r in rows if 0 <= r < len(self._items)))
        removed = [(r, self._items[r]) for r in rows]
        # Contiguous runs, back to front, so earlier row numbers stay valid.
        runs: list[list[int]] = []
        for r in rows:
            if runs and r == runs[-1][1] + 1:
                runs[-1][1] = r
            else:
                runs.append([r, r])
        for first, last in reversed(runs):
            self.beginRemoveRows(_NO_PARENT, first, last)
            del self._items[first:last + 1]
            self.endRemoveRows()
        return removed


class ActiveDownloadsModel(_ListModel):
    """The running downloads, in the order they started."""

    def _display(self, item: ActiveItem) -> str:
        return item.job.label

    def add(self, item: ActiveItem) -> None:
        self._insert(len(self._items), [item])

    def row_of(self, url: str) -> int:
        return next((i for i, item in enumerate(self._items) if item.job.url == url), -1)

    def get(self, url: str) -> ActiveItem | None:
        row = self.row_of(url)
        return self._items[row] if row >= 0 else None

    def take(self, url: str) -> ActiveItem | None:
        row = self.row_of(url)
        if row < 0:
            return None
        return self._remove_rows([row])[0][1]

    def update(self, url: str, **changes) -> None:
        """Change fields of *url*'s row (status, percent, cancelling) and repaint it."""
        row = self.row_of(url)
        if row < 0:
            return
        item = self._items[row]
        changed = False
        for name, value in changes.items():
            if getattr(item, name) != value:
                setattr(item, name, value)
                changed = True
        if changed:
            index = self.index(row)
            self.dataChanged.emit(index, index)

    def urls(self) -> list[str]:
        return [item.job.url for item in self._items]


class PendingQueueModel(_ListModel):
    """The download queue, front first."""

    def _display(self, item: QueuedItem) -> str:
        return item.job.label

    def append(self, items: list[QueuedItem]) -> None:
        self._insert(len(self._items), list(items))

    def insert_front(self, items: list[QueuedItem]) -> None:
        self._insert(0, list(items))

    def pop_front(self) -> QueuedItem | None:
        if not self._items:
            return None
        return self._remove_rows([0])[0][1]

    def urls(self) -> set[str]:
        return {item.job.url for item in self._items}

    def remove_urls(self, urls) -> list[tuple[int, QueuedItem]]:
        """Take these episodes out of the queue; ``(position, item)`` pairs for Undo."""
        urls = set(urls)
        return self._remove_rows([i for i, item in enumerate(self._items) if item.job.url in urls])

    def clear(self) -> list[tuple[int, QueuedItem]]:
        if not self._items:
            return []
        removed = list(enumerate(self._items))
        self.beginResetModel()
        self._items = []
        self.endResetModel()
        return removed

    def restore(self, pairs: list[tuple[int, QueuedItem]]) -> None:
        """Put removed items back where they were (as near as the queue allows now).

        Consecutive positions go back as one insertion, so undoing "Clear
        queue" on a thousand episodes is a single model change.
        """
        start, batch = 0, []
        for position, item in sorted(pairs, key=lambda pair: pair[0]):
            if batch and position == start + len(batch):
                batch.append(item)
                continue
            if batch:
                self._insert(start, batch)
            start, batch = position, [item]
        if batch:
            self._insert(start, batch)

    def head(self, count: int) -> list[QueuedItem]:
        return self._items[:count]


class FailedDownloadsModel(_ListModel):
    """The Failed list, newest first, following a FailedDownloadStore.

    Changes are applied as row removals and insertions rather than a reset,
    so the view keeps its selection and scroll position when a record comes
    or goes.
    """

    def __init__(self, store, parent=None):
        super().__init__(parent)
        self._store = store
        self._items = store.records()
        store.changed.connect(self._sync)

    def _display(self, record: dict) -> str:
        return f"{record.get('series', '')} - {record.get('title', '')}"

    def row_of(self, record_id: str) -> int:
        return next((i for i, r in enumerate(self._items) if r.get("id") == record_id), -1)

    def _sync(self) -> None:
        new = self._store.records()
        new_ids = [r.get("id") for r in new]
        keep = set(new_ids)
        self._remove_rows([i for i, r in enumerate(self._items) if r.get("id") not in keep])
        present = {r.get("id") for r in self._items}
        for position, record in enumerate(new):
            if record.get("id") not in present:
                self._insert(position, [record])
        if [r.get("id") for r in self._items] != new_ids:
            # Reordered rather than added or removed (an Undo can do that).
            self.beginResetModel()
            self._items = new
            self.endResetModel()
