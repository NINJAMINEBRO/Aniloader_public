"""The Downloads area of the main page: Downloading | Pending | Failed.

One card with segmented tabs, each with its count - the Failed one red while
there is anything on it - over the three lists.  It wires the lists' buttons
to the :class:`~download_manager.DownloadManager` and reports what happened in
toasts: Undo after removing or clearing, a summary after a retry, and a
heads-up when a download fails while the Failed list is not in view.
"""

from PySide6 import QtCore, QtWidgets

import failure_reasons
from i18n import tr
from ui import icons
from ui.download_delegates import ActiveDownloadDelegate, PendingDelegate
from ui.failed_panel import FailedPanel
from ui.formatting import record_heading
from ui.list_views import DownloadListView
from ui.segmented import SegmentedTabs
from ui.style_utils import make_card, set_variant

DOWNLOADING, PENDING, FAILED = range(3)


class DownloadsView(QtWidgets.QFrame):
    """The downloads card.  *toasts* is the window's ui.toast.ToastHost.

    Emits ``reveal_requested`` when it wants to be on screen - a toast's
    "View" pressed while another page is open.
    """

    reveal_requested = QtCore.Signal()

    def __init__(self, manager, toasts, parent=None):
        super().__init__(parent)
        self._manager = manager
        self._toasts = toasts
        # Failures since the last "download failed" toast was closed or seen,
        # so a burst of them makes one toast that counts up.
        self._unseen_failures: list[dict] = []
        make_card(self)

        # ----- header: tabs and the current tab's actions ------------------
        self.tabs = SegmentedTabs()
        self.tabs.add_segment(tr("Downloading"))
        self.tabs.add_segment(tr("Pending"))
        self.tabs.add_segment(tr("Failed"), alert=True)

        self._clear_queue = self._action_button(tr("Clear queue"), "delete",
                                                tr("Remove every waiting episode from the queue"),
                                                self._on_clear_queue)
        self._retry_all = self._action_button(tr("Retry all"), "retry",
                                              tr("Queue every failed download again, first"),
                                              self._on_retry_all, role="accent")
        self._clear_failed = self._action_button(tr("Clear list"), "delete",
                                                 tr("Remove every entry from the Failed list"),
                                                 self._on_clear_failed)

        header = QtWidgets.QHBoxLayout()
        header.setContentsMargins(12, 10, 12, 6)
        header.setSpacing(6)
        header.addWidget(self.tabs)
        header.addStretch()
        header.addWidget(self._clear_queue)
        header.addWidget(self._retry_all)
        header.addWidget(self._clear_failed)

        divider = QtWidgets.QFrame()
        divider.setObjectName("cardDivider")
        divider.setFixedHeight(1)

        # ----- the three lists ------------------------------------------------
        self.active_list = DownloadListView(
            ActiveDownloadDelegate(),
            empty_icon="download",
            empty_title=tr("Nothing downloading"),
            empty_hint=tr("Search for a series above, pick its episodes and confirm - "
                          "the downloads show up here."),
        )
        self.active_list.setModel(manager.active_model)
        self.active_list.animate_while(
            lambda item: item is not None and item.percent < 0 and not item.cancelling)
        self.active_list.action_triggered.connect(self._on_active_action)

        self.pending_list = DownloadListView(
            PendingDelegate(),
            empty_icon="clock",
            empty_title=tr("The queue is empty"),
            empty_hint=tr("Episodes wait here until a download slot is free."),
        )
        self.pending_list.setModel(manager.pending_model)
        self.pending_list.action_triggered.connect(self._on_pending_action)

        self.failed_panel = FailedPanel(manager.failed_model, notify=self._notify)
        self.failed_panel.retry_requested.connect(self.retry)
        self.failed_panel.dismiss_requested.connect(self.dismiss)

        self._stack = QtWidgets.QStackedWidget()
        self._stack.addWidget(self.active_list)
        self._stack.addWidget(self.pending_list)
        self._stack.addWidget(self.failed_panel)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 4)
        layout.setSpacing(0)
        layout.addLayout(header)
        layout.addWidget(divider)
        layout.addWidget(self._stack, 1)

        self.tabs.currentChanged.connect(self._on_tab_changed)
        manager.counts_changed.connect(self._on_counts_changed)
        manager.download_failed.connect(self._on_download_failed)
        self._on_counts_changed(*manager.counts())
        self._on_tab_changed(self.tabs.currentIndex())

    @staticmethod
    def _action_button(text, icon, tooltip, slot, role="text") -> QtWidgets.QPushButton:
        button = QtWidgets.QPushButton(text)
        set_variant(button, "ghost")
        button.setIcon(icons.icon(icon, role))
        button.setToolTip(tooltip)
        button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda _checked=False: slot())
        return button

    # ------------------------------------------------------------------
    # Tabs and counts
    # ------------------------------------------------------------------

    def show_tab(self, index: int) -> None:
        self.tabs.setCurrentIndex(index)

    def show_failed(self) -> None:
        self.show_tab(FAILED)
        self.failed_panel.select_first()
        self.failed_panel.list.setFocus()

    def failed_in_view(self) -> bool:
        window = self.window()
        return (self.isVisible() and self.tabs.currentIndex() == FAILED
                and window is not None and window.isActiveWindow())

    def _on_tab_changed(self, index: int) -> None:
        self._stack.setCurrentIndex(index)
        if index == FAILED:
            self._unseen_failures.clear()
            self._toasts.dismiss("download-failed")
        self._update_actions()

    def _on_counts_changed(self, active: int, pending: int, failed: int) -> None:
        self.tabs.set_count(DOWNLOADING, active)
        self.tabs.set_count(PENDING, pending)
        self.tabs.set_count(FAILED, failed)
        self._update_actions()

    def _update_actions(self) -> None:
        index = self.tabs.currentIndex()
        self._clear_queue.setVisible(index == PENDING)
        self._clear_queue.setEnabled(self.tabs.count_of(PENDING) > 0)
        has_failed = self.tabs.count_of(FAILED) > 0
        self._retry_all.setVisible(index == FAILED)
        self._retry_all.setEnabled(has_failed)
        self._clear_failed.setVisible(index == FAILED)
        self._clear_failed.setEnabled(has_failed)

    # ------------------------------------------------------------------
    # Row buttons
    # ------------------------------------------------------------------

    def _on_active_action(self, action: str, item) -> None:
        if action == "cancel":
            self._manager.cancel(item.job.url)

    def _on_pending_action(self, action: str, item) -> None:
        if action != "remove":
            return
        removed = self._manager.remove_queued([item.job.url])
        if removed:
            self._toasts.show(
                item.job.title or item.job.series, title=tr("Removed from the queue"),
                actions=[(tr("Undo"), lambda: self._manager.restore_queued(removed))],
                key="queue-undo",
            )

    def _on_clear_queue(self) -> None:
        removed = self._manager.clear_queue()
        if removed:
            self._toasts.show(
                tr("{count} episodes removed", count=len(removed)) if len(removed) > 1
                else tr("1 episode removed"), title=tr("Queue cleared"),
                actions=[(tr("Undo"), lambda: self._manager.restore_queued(removed))],
                key="queue-undo", timeout_ms=8000,
            )

    # ------------------------------------------------------------------
    # Failed list
    # ------------------------------------------------------------------

    def retry(self, ids: list) -> None:
        summary = self._manager.retry_failed(ids)
        self._report_retry(summary)

    def _on_retry_all(self) -> None:
        self._report_retry(self._manager.retry_all_failed())

    def _report_retry(self, summary) -> None:
        lines = []
        if summary.already_downloaded:
            lines.append(tr("{count} already downloaded", count=summary.already_downloaded))
        if summary.already_queued:
            lines.append(tr("{count} already queued", count=summary.already_queued))
        if summary.blocked_sites:
            lines.append(tr("Enable a provider and a language for {sites} in Settings "
                            "to retry the rest.", sites=", ".join(summary.blocked_sites)))
        elif summary.unavailable:
            lines.append(tr("{count} can no longer be downloaded with this version.",
                            count=summary.unavailable))
        if summary.queued:
            title = tr("Retrying {count} downloads first", count=summary.queued) \
                if summary.queued > 1 else tr("Retrying the download first")
            self._toasts.show("\n".join(lines), title=title,
                              kind="warning" if summary.unavailable else "success", key="retry")
        elif lines:
            self._toasts.show("\n".join(lines), title=tr("Nothing to retry"),
                              kind="warning" if summary.unavailable else "info", key="retry")

    def dismiss(self, ids: list) -> None:
        removed = self._manager.dismiss_failed(ids)
        if removed:
            title = tr("Dismissed") if len(removed) == 1 \
                else tr("{count} dismissed", count=len(removed))
            message = record_heading(removed[0]) if len(removed) == 1 else ""
            self._toasts.show(message, title=title, key="failed-undo",
                              actions=[(tr("Undo"), lambda: self._manager.restore_failed(removed))])

    def _on_clear_failed(self) -> None:
        removed = self._manager.clear_failed()
        if removed:
            self._toasts.show(
                tr("{count} entries removed", count=len(removed)) if len(removed) > 1
                else tr("1 entry removed"), title=tr("Failed list cleared"),
                actions=[(tr("Undo"), lambda: self._manager.restore_failed(removed))],
                key="failed-undo", timeout_ms=8000,
            )

    def _on_download_failed(self, record: dict) -> None:
        """Say so - unless the Failed list is in view, where the new row says it."""
        if self.failed_in_view():
            return
        self._unseen_failures.append(record)
        info = failure_reasons.reason(record.get("reason", ""))
        count = len(self._unseen_failures)
        if count == 1:
            title = tr("Download failed")
            message = f"{record_heading(record)}\n{tr(info.title)}"
        else:
            title = tr("{count} downloads failed", count=count)
            message = tr("Latest: {episode} - {reason}", episode=record_heading(record),
                         reason=tr(info.title))
        toast = self._toasts.show(message, title=title, kind="error", key="download-failed",
                                  timeout_ms=9000, actions=[(tr("View"), self._view_failed)])
        if not toast.property("countsFailures"):
            # The count starts over once this toast is gone.
            toast.setProperty("countsFailures", True)
            toast.closed.connect(self._unseen_failures.clear)

    def _view_failed(self) -> None:
        self.reveal_requested.emit()
        self.show_failed()

    def _notify(self, kind: str, title: str, message: str) -> None:
        self._toasts.show(message, title=title, kind=kind, timeout_ms=2500, key="copied")
