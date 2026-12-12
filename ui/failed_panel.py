"""The Failed tab: what failed, why, and what can be done about it.

The list of failed downloads sits beside a details pane for the one picked:
the reason in plain words with a hint what to do, when it failed, where it
was going to be saved, the episode's link, and the technical details - the
error and the log of the attempt - for whoever helps with a bug report.

Rows can be retried or dismissed from their hover buttons, the details
pane, the context menu or the keyboard (Enter retries, Delete dismisses,
Ctrl+C copies the links), one or many at a time.  The panel only *asks* for
those through its signals; ui/downloads_view.py does them.
"""

from PySide6 import QtCore, QtGui, QtWidgets

import bug_report
import failure_reasons
from i18n import tr
from ui import icons
from ui.download_delegates import FailedDelegate
from ui.download_models import ITEM_ROLE
from ui.flow_layout import FlowLayout
from ui.formatting import full_time, record_heading
from ui.labels import ElidedLabel
from ui.list_views import DownloadListView
from ui.style_utils import make_transparent_scroll, set_pill, set_property, set_role, set_variant

# Below this width the details go under the list instead of beside it.
_SIDE_BY_SIDE_MIN_WIDTH = 660
# How the room is first shared out: list : details, side by side and stacked.
_SPLIT_SIDE_BY_SIDE = (3, 2)
_SPLIT_STACKED = (1, 1)


def _copy(text: str) -> None:
    QtGui.QGuiApplication.clipboard().setText(text)


class _DetailsPane(QtWidgets.QWidget):
    """The details of the selected failure(s)."""

    retry = QtCore.Signal()
    dismiss = QtCore.Signal()
    copy_link = QtCore.Signal()
    copy_error = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._record: dict | None = None
        # Shown one at a time.  Not a QStackedLayout: that is as wide as its
        # widest page even while another one shows, and the multi-selection
        # buttons would then hold the single-failure page wider than the pane.
        self._pages = [self._build_empty(), self._build_single(), self._build_multi()]
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        for page in self._pages:
            layout.addWidget(page)
        self._show_page(0)

    def _show_page(self, index: int) -> None:
        for number, page in enumerate(self._pages):
            page.setVisible(number == index)

    # -- pages -----------------------------------------------------------------

    def _build_empty(self) -> QtWidgets.QWidget:
        page = QtWidgets.QWidget()
        label = QtWidgets.QLabel(tr("Select a failed download to see what went wrong."))
        label.setWordWrap(True)
        label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        set_role(label, "muted")
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.addWidget(label, 1)
        return page

    def _build_single(self) -> QtWidgets.QWidget:
        page = QtWidgets.QWidget()

        self._heading = QtWidgets.QLabel()
        self._heading.setWordWrap(True)
        set_role(self._heading, "subtitle")
        self._title = QtWidgets.QLabel()
        self._title.setWordWrap(True)
        set_role(self._title, "muted")

        # One line, shortened with "…" if the pane is too narrow for it.
        self._reason = ElidedLabel()
        self._detail = QtWidgets.QLabel()
        self._detail.setWordWrap(True)
        self._detail.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.TextSelectableByMouse)
        set_role(self._detail, "caption")
        self._hint = QtWidgets.QLabel()
        self._hint.setWordWrap(True)

        self._when = self._value_label()
        self._site = self._value_label()
        self._runs = self._value_label()
        self._path = self._value_label(selectable=True)
        self._link = self._value_label(selectable=True)
        form = QtWidgets.QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(6)
        form.setLabelAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        form.setRowWrapPolicy(QtWidgets.QFormLayout.RowWrapPolicy.WrapLongRows)
        for label, value in ((tr("Failed at"), self._when), (tr("Website"), self._site),
                             (tr("Attempts"), self._runs), (tr("Saving to"), self._path),
                             (tr("Episode page"), self._link)):
            name = QtWidgets.QLabel(label)
            set_role(name, "caption")
            form.addRow(name, value)

        retry = self._button(tr("Retry"), "retry", "primary", self.retry)
        dismiss = self._button(tr("Dismiss"), "close", "", self.dismiss)
        copy_link = self._button(tr("Copy link"), "link", "", self.copy_link)
        copy_error = self._button(tr("Copy error"), "copy", "", self.copy_error)
        copy_error.setToolTip(tr("Copies the error and the log of the attempt, in English - "
                                 "for a bug report or a message asking for help"))
        buttons = FlowLayout(spacing=8)
        for button in (retry, dismiss, copy_link, copy_error):
            buttons.addWidget(button)

        self._toggle = QtWidgets.QToolButton()
        set_variant(self._toggle, "disclosure")
        self._toggle.setText(tr("Technical details"))
        self._toggle.setCheckable(True)
        self._toggle.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self._toggle.setIcon(icons.icon("chevron-right", "muted"))
        self._toggle.setIconSize(QtCore.QSize(10, 10))
        self._toggle.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self._toggle.toggled.connect(self._show_technical)
        self._technical = QtWidgets.QPlainTextEdit()
        self._technical.setReadOnly(True)
        self._technical.setLineWrapMode(QtWidgets.QPlainTextEdit.LineWrapMode.NoWrap)
        set_role(self._technical, "code")
        self._technical.setMinimumHeight(180)
        self._technical.hide()

        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(6)
        layout.addWidget(self._heading)
        layout.addWidget(self._title)
        layout.addSpacing(6)
        layout.addWidget(self._reason, 0, QtCore.Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self._detail)
        layout.addWidget(self._hint)
        layout.addSpacing(8)
        layout.addLayout(form)
        layout.addSpacing(10)
        layout.addLayout(buttons)
        layout.addSpacing(6)
        layout.addWidget(self._toggle, 0, QtCore.Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self._technical)
        layout.addStretch()
        return page

    def _build_multi(self) -> QtWidgets.QWidget:
        page = QtWidgets.QWidget()
        self._multi_heading = QtWidgets.QLabel()
        set_role(self._multi_heading, "subtitle")
        self._multi_reasons = QtWidgets.QLabel()
        self._multi_reasons.setWordWrap(True)
        set_role(self._multi_reasons, "muted")
        retry = self._button(tr("Retry selected"), "retry", "primary", self.retry)
        dismiss = self._button(tr("Dismiss selected"), "close", "", self.dismiss)
        copy_link = self._button(tr("Copy links"), "link", "", self.copy_link)
        row = FlowLayout(spacing=8)
        for button in (retry, dismiss, copy_link):
            row.addWidget(button)
        layout = QtWidgets.QVBoxLayout(page)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        layout.addWidget(self._multi_heading)
        layout.addWidget(self._multi_reasons)
        layout.addSpacing(6)
        layout.addLayout(row)
        layout.addStretch()
        return page

    @staticmethod
    def _value_label(selectable: bool = False) -> QtWidgets.QLabel:
        label = QtWidgets.QLabel()
        label.setWordWrap(True)
        label.setMinimumWidth(60)
        if selectable:
            label.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.TextSelectableByMouse)
            label.setCursor(QtCore.Qt.CursorShape.IBeamCursor)
        return label

    @staticmethod
    def _button(text: str, icon: str, variant: str, signal) -> QtWidgets.QPushButton:
        button = QtWidgets.QPushButton(text)
        button.setIcon(icons.icon(icon, "on_accent" if variant == "primary" else "text"))
        if variant:
            set_variant(button, variant)
        button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(lambda _checked=False: signal.emit())
        return button

    # -- content ---------------------------------------------------------------

    def show_records(self, records: list[dict]) -> None:
        if not records:
            self._record = None
            self._show_page(0)
            return
        if len(records) > 1:
            self._record = None
            self._multi_heading.setText(tr("{count} downloads selected", count=len(records)))
            counts: dict[str, int] = {}
            for record in records:
                title = tr(failure_reasons.reason(record.get("reason", "")).title)
                counts[title] = counts.get(title, 0) + 1
            self._multi_reasons.setText("\n".join(
                f"{count} × {title}" for title, count in
                sorted(counts.items(), key=lambda pair: -pair[1])))
            self._show_page(2)
            return

        record = records[0]
        same = self._record is not None and self._record.get("id") == record.get("id")
        self._record = record
        info = failure_reasons.reason(record.get("reason", ""))
        self._heading.setText(record_heading(record))
        self._title.setText(record.get("title", ""))
        self._title.setVisible(bool(record.get("title")))
        self._reason.setText(tr(info.title))
        set_pill(self._reason, info.kind)
        detail = record.get("reason_detail", "")
        self._detail.setText(tr("The host said: {detail}", detail=detail) if detail else "")
        self._detail.setVisible(bool(detail))
        self._hint.setText(tr(info.hint))
        self._when.setText(full_time(record.get("time", "")))
        self._site.setText(record.get("site", "") or "?")
        self._runs.setText(tr("{run} of {allowed}", run=record.get("run", "?"),
                              allowed=record.get("runs_allowed", "?")))
        path = record.get("output_path", "")
        # Break opportunities after separators: a path has no spaces to wrap at.
        self._path.setText(path.replace("\\", "\\​").replace("/", "/​") or "-")
        self._path.setToolTip(path)
        url = record.get("url", "")
        self._link.setText(url.replace("/", "/​"))
        self._link.setToolTip(url)
        if not same:
            self._toggle.setChecked(False)
        elif self._toggle.isChecked():
            self._technical.setPlainText(bug_report.failure_text(record))
        self._show_page(1)

    def _show_technical(self, shown: bool) -> None:
        self._toggle.setIcon(icons.icon("chevron-down" if shown else "chevron-right", "muted"))
        if shown and self._record is not None:
            self._technical.setPlainText(bug_report.failure_text(self._record))
        self._technical.setVisible(shown)


class FailedPanel(QtWidgets.QWidget):
    """The Failed list and the details of its selection.

    Signals carry record ids, in list order.  *notify* is
    ``notify(kind, title, message)`` for short confirmations ("Link copied").
    """

    retry_requested = QtCore.Signal(list)
    dismiss_requested = QtCore.Signal(list)

    def __init__(self, model, notify=None, parent=None):
        super().__init__(parent)
        self._model = model
        self._notify = notify

        self.list = DownloadListView(
            FailedDelegate(),
            empty_icon="success",
            empty_title=tr("No failed downloads"),
            empty_hint=tr("Downloads that run out of retries show up here, "
                          "with what went wrong and a way to retry them."),
        )
        self.list.setModel(model)
        self.list.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.ExtendedSelection)
        self.list.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        self.list.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._show_menu)
        self.list.action_triggered.connect(self._on_row_action)
        self.list.selectionModel().selectionChanged.connect(self._refresh)
        for signal in (model.rowsInserted, model.rowsRemoved, model.modelReset):
            signal.connect(self._refresh)

        self._details = _DetailsPane()
        self._details.retry.connect(lambda: self._request(self.retry_requested))
        self._details.dismiss.connect(lambda: self._request(self.dismiss_requested))
        self._details.copy_link.connect(self.copy_links)
        self._details.copy_error.connect(self.copy_error)
        details_area = QtWidgets.QScrollArea()
        details_area.setWidgetResizable(True)
        details_area.setWidget(self._details)
        details_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        make_transparent_scroll(details_area)
        details_area.setMinimumWidth(260)
        self._details_area = details_area

        self._splitter = QtWidgets.QSplitter(QtCore.Qt.Orientation.Horizontal)
        self._splitter.setChildrenCollapsible(False)
        self._splitter.setHandleWidth(9)
        self._splitter.addWidget(self.list)
        self._splitter.addWidget(details_area)
        self._splitter.setStretchFactor(0, 3)
        self._splitter.setStretchFactor(1, 2)
        self._split(_SPLIT_SIDE_BY_SIDE)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._splitter)

        # Keys work while the list has focus.
        for keys, slot in (((QtGui.QKeySequence.StandardKey.Delete,), self._dismiss_selected),
                           ((QtCore.Qt.Key.Key_Return, QtCore.Qt.Key.Key_Enter),
                            self._retry_selected),
                           ((QtGui.QKeySequence.StandardKey.Copy,), self.copy_links)):
            for key in keys:
                shortcut = QtGui.QShortcut(QtGui.QKeySequence(key), self.list)
                shortcut.setContext(QtCore.Qt.ShortcutContext.WidgetShortcut)
                shortcut.activated.connect(slot)

    # ------------------------------------------------------------------
    # Selection
    # ------------------------------------------------------------------

    def selected_records(self) -> list[dict]:
        rows = sorted(index.row() for index in self.list.selectionModel().selectedRows())
        return [r for r in (self._model.item_at(row) for row in rows) if r is not None]

    def selected_ids(self) -> list[str]:
        return [r["id"] for r in self.selected_records()]

    def _refresh(self, *_args) -> None:
        self._details.show_records(self.selected_records())

    def select_first(self) -> None:
        if self._model.rowCount() and not self.list.selectionModel().hasSelection():
            self.list.setCurrentIndex(self._model.index(0))

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _request(self, signal) -> None:
        ids = self.selected_ids()
        if ids:
            signal.emit(ids)

    def _retry_selected(self) -> None:
        self._request(self.retry_requested)

    def _dismiss_selected(self) -> None:
        self._request(self.dismiss_requested)

    def _on_row_action(self, action: str, record: dict) -> None:
        if action == "retry":
            self.retry_requested.emit([record["id"]])
        elif action == "dismiss":
            self.dismiss_requested.emit([record["id"]])

    def copy_links(self) -> None:
        records = self.selected_records()
        if not records:
            return
        _copy("\n".join(r.get("url", "") for r in records))
        if self._notify is not None:
            self._notify("success", tr("Link copied") if len(records) == 1
                         else tr("{count} links copied", count=len(records)), "")

    def copy_error(self) -> None:
        records = self.selected_records()
        if not records:
            return
        _copy("\n\n".join(bug_report.failure_text(r) for r in records))
        if self._notify is not None:
            self._notify("success", tr("Error details copied"), "")

    def _show_menu(self, pos: QtCore.QPoint) -> None:
        index = self.list.indexAt(pos)
        if not index.isValid():
            return
        if not self.list.selectionModel().isSelected(index):
            self.list.setCurrentIndex(index)
        count = len(self.selected_ids())
        menu = QtWidgets.QMenu(self)
        menu.addAction(icons.icon("retry", "accent"),
                       tr("Retry") if count == 1 else tr("Retry {count}", count=count),
                       self._retry_selected)
        menu.addSeparator()
        menu.addAction(icons.icon("link"), tr("Copy link") if count == 1 else tr("Copy links"),
                       self.copy_links)
        menu.addAction(icons.icon("copy"), tr("Copy error"), self.copy_error)
        menu.addSeparator()
        menu.addAction(icons.icon("close", "danger"),
                       tr("Dismiss") if count == 1 else tr("Dismiss {count}", count=count),
                       self._dismiss_selected)
        menu.exec(self.list.viewport().mapToGlobal(pos))

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def resizeEvent(self, event):
        super().resizeEvent(event)
        orientation = (QtCore.Qt.Orientation.Horizontal
                       if self.width() >= _SIDE_BY_SIDE_MIN_WIDTH
                       else QtCore.Qt.Orientation.Vertical)
        if self._splitter.orientation() != orientation:
            side_by_side = orientation == QtCore.Qt.Orientation.Horizontal
            self._splitter.setOrientation(orientation)
            self._details_area.setMinimumWidth(260 if side_by_side else 0)
            self._details_area.setMinimumHeight(0 if side_by_side else 140)
            self._split(_SPLIT_SIDE_BY_SIDE if side_by_side else _SPLIT_STACKED)

    def _split(self, weights: tuple[int, int]) -> None:
        """Share the splitter's room out in proportion to *weights*.

        QSplitter treats the sizes it is given as weights until the handle is
        dragged, then keeps the dragged proportion.  They are scaled up here
        because it raises each one to its widget's minimum size first - small
        weights would come out as those minimums instead.
        """
        self._splitter.setSizes([weight * 10_000 for weight in weights])
