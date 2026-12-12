"""The list view the download lists are shown in.

A QListView painted by one of the delegates in ui/download_delegates.py, that
adds what a delegate cannot do on its own:

* hover tracking and the rows' buttons - pressed, released, reported through
  :attr:`DownloadListView.action_triggered` with the row's item;
* tooltips for those buttons, and the full text of a row;
* an empty state - a short title and hint - instead of a blank box;
* a gentle repaint while a row shows a progress bar of unknown length.
"""

from PySide6 import QtCore, QtGui, QtWidgets

import themes
from ui import icons
from ui.download_models import ITEM_ROLE


class DownloadListView(QtWidgets.QListView):
    """A download list; see the module docstring."""

    action_triggered = QtCore.Signal(str, object)    # (action name, the row's item)

    def __init__(self, delegate, *, empty_icon: str, empty_title: str, empty_hint: str,
                 parent=None):
        super().__init__(parent)
        self._delegate = delegate
        delegate.setParent(self)
        self.setItemDelegate(delegate)
        self._empty_icon = empty_icon
        self._empty_title = empty_title
        self._empty_hint = empty_hint
        self._pressed: tuple[int, str] | None = None

        self.setProperty("flat", True)
        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.setMouseTracking(True)
        self.setUniformItemSizes(True)          # fast with thousands of rows
        self.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.NoSelection)
        self.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        self.viewport().setAutoFillBackground(False)
        self.setMinimumHeight(90)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding,
                           QtWidgets.QSizePolicy.Policy.Expanding)

        # Repaints rows whose progress is unknown, so their bar sweeps.
        self._animation = QtCore.QTimer(self)
        self._animation.setInterval(40)
        self._animation.timeout.connect(self._animate)
        self._animated = None

        themes.theme_notifier.changed.connect(self.viewport().update)

    # ------------------------------------------------------------------
    # Progress animation
    # ------------------------------------------------------------------

    def animate_while(self, predicate) -> None:
        """Keep repainting while ``predicate(item)`` is true for any row."""
        self._animated = predicate
        model = self.model()
        if model is not None:
            for signal in (model.rowsInserted, model.rowsRemoved, model.dataChanged,
                           model.modelReset):
                signal.connect(self._update_animation)
        self._update_animation()

    def _update_animation(self, *_args) -> None:
        if self._animated is None or self.model() is None:
            return
        model = self.model()
        wanted = self.isVisible() and any(
            self._animated(model.data(model.index(row, 0), ITEM_ROLE))
            for row in range(model.rowCount()))
        if wanted and not self._animation.isActive():
            self._animation.start()
        elif not wanted and self._animation.isActive():
            self._animation.stop()

    def _animate(self) -> None:
        if not self.isVisible():
            self._animation.stop()
            return
        self.viewport().update()

    def showEvent(self, event):
        super().showEvent(event)
        self._update_animation()

    def hideEvent(self, event):
        super().hideEvent(event)
        self._animation.stop()

    # ------------------------------------------------------------------
    # Hover, buttons, tooltips
    # ------------------------------------------------------------------

    def _hit(self, pos: QtCore.QPoint) -> tuple[QtCore.QModelIndex, str | None]:
        index = self.indexAt(pos)
        if not index.isValid():
            return index, None
        item = index.data(ITEM_ROLE)
        selected = self.selectionModel() is not None and self.selectionModel().isSelected(index)
        action = self._delegate.action_at(self.visualRect(index), item, pos, index.row(),
                                          selected)
        return index, action

    def _set_hover(self, row: int, action: str | None) -> None:
        delegate = self._delegate
        if (delegate.hover_row, delegate.hover_action) == (row, action):
            return
        delegate.hover_row, delegate.hover_action = row, action
        self.viewport().setCursor(QtCore.Qt.CursorShape.PointingHandCursor if action
                                  else QtCore.Qt.CursorShape.ArrowCursor)
        self.viewport().update()

    def mouseMoveEvent(self, event):
        index, action = self._hit(event.position().toPoint())
        self._set_hover(index.row() if index.isValid() else -1, action)
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        self._set_hover(-1, None)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            index, action = self._hit(event.position().toPoint())
            if action is not None:
                # A button in the row: no selection change underneath it.
                self._pressed = (index.row(), action)
                self._delegate.pressed = self._pressed
                self.viewport().update()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if self._pressed is not None and event.button() == QtCore.Qt.MouseButton.LeftButton:
            pressed, self._pressed = self._pressed, None
            self._delegate.pressed = None
            index, action = self._hit(event.position().toPoint())
            self.viewport().update()
            if index.isValid() and (index.row(), action) == pressed:
                self.action_triggered.emit(action, index.data(ITEM_ROLE))
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        _index, action = self._hit(event.position().toPoint())
        if action is not None:
            # The second click of a quick double click on a button is a click.
            self.mousePressEvent(event)
            return
        super().mouseDoubleClickEvent(event)

    def viewportEvent(self, event):
        if event.type() == QtCore.QEvent.Type.ToolTip:
            index, action = self._hit(event.pos())
            if index.isValid():
                item = index.data(ITEM_ROLE)
                text = (self._delegate.action_tooltip(item, action) if action
                        else self._delegate.tooltip_text(item))
                if text:
                    QtWidgets.QToolTip.showText(event.globalPos(), text, self.viewport())
                    return True
            QtWidgets.QToolTip.hideText()
            event.ignore()
            return True
        return super().viewportEvent(event)

    # ------------------------------------------------------------------
    # Empty state
    # ------------------------------------------------------------------

    def set_empty_text(self, title: str, hint: str) -> None:
        self._empty_title, self._empty_hint = title, hint
        self.viewport().update()

    def paintEvent(self, event):
        model = self.model()
        if model is not None and model.rowCount() > 0:
            super().paintEvent(event)
            return
        tokens = themes.current_tokens()
        painter = QtGui.QPainter(self.viewport())
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QtGui.QPainter.RenderHint.TextAntialiasing)
        area = QtCore.QRectF(self.viewport().rect()).adjusted(24, 12, -24, -12)

        title_font = QtGui.QFont(self.font())
        title_font.setWeight(QtGui.QFont.Weight.DemiBold)
        hint_font = QtGui.QFont(self.font())
        title_h = QtGui.QFontMetrics(title_font).height()
        flags = int(QtCore.Qt.AlignmentFlag.AlignHCenter | QtCore.Qt.TextFlag.TextWordWrap)
        hint_rect = QtGui.QFontMetrics(hint_font).boundingRect(
            QtCore.QRect(0, 0, int(area.width()), 1000), flags, self._empty_hint)
        icon_size = 28 if area.height() > 120 else 0
        block = icon_size + (10 if icon_size else 0) + title_h + 4 + hint_rect.height()
        top = area.top() + max(0.0, (area.height() - block) / 2)

        if icon_size:
            icons.draw_icon(painter, QtCore.QRectF(area.center().x() - icon_size / 2, top,
                                                   icon_size, icon_size),
                            self._empty_icon, tokens.text_faint, 1.0)
            top += icon_size + 10
        painter.setFont(title_font)
        painter.setPen(QtGui.QColor(tokens.text_muted))
        painter.drawText(QtCore.QRectF(area.left(), top, area.width(), title_h),
                         QtCore.Qt.AlignmentFlag.AlignCenter, self._empty_title)
        top += title_h + 4
        painter.setFont(hint_font)
        painter.setPen(QtGui.QColor(tokens.text_faint))
        painter.drawText(QtCore.QRectF(area.left(), top, area.width(), hint_rect.height() + 2),
                         flags, self._empty_hint)
        painter.end()
