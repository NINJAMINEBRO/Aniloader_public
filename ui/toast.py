"""Toasts: short messages that appear in a corner and go away on their own.

They replace the message boxes routine events used to open: a toast never
blocks, never takes focus, and can carry an action or two (Undo, View, Open
folder).  :class:`ToastHost` stacks them in the bottom-right corner of a
window, at most :data:`MAX_TOASTS` at a time; a toast given a *key* is updated
in place when one with that key is still showing, so repeated events don't
pile up.  A toast stays while the mouse is over it.
"""

from typing import Callable

from PySide6 import QtCore, QtGui, QtWidgets

from i18n import tr
from ui import icons
from ui.style_utils import set_variant

MAX_TOASTS = 3
_MARGIN = 16
_GAP = 8
_WIDTH = 380
_FADE_MS = 160

# kind -> (icon, icon colour role)
_KINDS = {
    "info": ("info", "info"),
    "success": ("success", "success"),
    "warning": ("warning", "warning"),
    "error": ("error", "danger"),
}


class Toast(QtWidgets.QFrame):
    """One toast; see :meth:`ToastHost.show`."""

    closed = QtCore.Signal()

    def __init__(self, parent: QtWidgets.QWidget, key: str | None):
        super().__init__(parent)
        self.key = key
        self.setObjectName("toast")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_StyledBackground)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        self._closing = False
        self._timeout = 0
        self._remaining = 0

        self._icon = QtWidgets.QLabel()
        self._icon.setFixedSize(20, 20)
        self._title = QtWidgets.QLabel()
        self._title.setObjectName("toastTitle")
        self._title.setWordWrap(True)
        self._message = QtWidgets.QLabel()
        self._message.setObjectName("toastMessage")
        self._message.setWordWrap(True)
        self._message.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.TextSelectableByMouse)

        close = QtWidgets.QPushButton()
        set_variant(close, "icon")
        close.setIcon(icons.icon("close", "muted"))
        close.setIconSize(QtCore.QSize(12, 12))
        close.setFixedSize(24, 24)
        close.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        close.setToolTip(tr("Close"))
        close.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        close.clicked.connect(self.dismiss)

        self._actions = QtWidgets.QHBoxLayout()
        self._actions.setContentsMargins(0, 2, 0, 0)
        self._actions.setSpacing(4)

        text = QtWidgets.QVBoxLayout()
        text.setContentsMargins(0, 1, 0, 0)
        text.setSpacing(2)
        text.addWidget(self._title)
        text.addWidget(self._message)
        text.addLayout(self._actions)

        top = QtWidgets.QHBoxLayout(self)
        top.setContentsMargins(14, 12, 8, 12)
        top.setSpacing(10)
        top.addWidget(self._icon, 0, QtCore.Qt.AlignmentFlag.AlignTop)
        top.addLayout(text, 1)
        top.addWidget(close, 0, QtCore.Qt.AlignmentFlag.AlignTop)

        self._effect = QtWidgets.QGraphicsOpacityEffect(self)
        self._effect.setOpacity(0.0)
        self.setGraphicsEffect(self._effect)
        self._fade = QtCore.QPropertyAnimation(self._effect, b"opacity", self)
        self._fade.setDuration(_FADE_MS)
        self._fade.finished.connect(self._on_fade_finished)

        self._timer = QtCore.QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.dismiss)

    # ------------------------------------------------------------------

    def set_content(self, *, kind: str, title: str, message: str,
                    actions, timeout_ms: int) -> None:
        icon_name, role = _KINDS.get(kind, _KINDS["info"])
        self._icon.setPixmap(icons.icon(icon_name, role).pixmap(QtCore.QSize(18, 18),
                                                                self.devicePixelRatioF()))
        self._title.setText(title)
        self._title.setVisible(bool(title))
        self._message.setText(message)
        self._message.setVisible(bool(message))

        while self._actions.count():
            widget = self._actions.takeAt(0).widget()
            if widget is not None:
                widget.deleteLater()
        for label, callback in actions:
            button = QtWidgets.QPushButton(label)
            set_variant(button, "toast-action")
            button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
            button.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
            button.clicked.connect(lambda _checked=False, run=callback: self._run_action(run))
            self._actions.addWidget(button)
        self._actions.addStretch()

        self._timeout = timeout_ms
        if timeout_ms > 0 and not self.underMouse():
            self._timer.start(timeout_ms)
        else:
            self._timer.stop()

    def _run_action(self, callback: Callable) -> None:
        self.dismiss()
        try:
            callback()
        except Exception:
            import traceback
            traceback.print_exc()

    def appear(self) -> None:
        self.show()
        self.raise_()
        self._fade.stop()
        self._fade.setStartValue(self._effect.opacity())
        self._fade.setEndValue(1.0)
        self._fade.start()

    def dismiss(self) -> None:
        if self._closing:
            return
        self._closing = True
        self._timer.stop()
        self._fade.stop()
        self._fade.setStartValue(self._effect.opacity())
        self._fade.setEndValue(0.0)
        self._fade.start()

    def close_now(self) -> None:
        self._closing = True
        self._timer.stop()
        self._fade.stop()
        self._on_fade_finished()

    @property
    def closing(self) -> bool:
        return self._closing

    def _on_fade_finished(self) -> None:
        if self._closing:
            self.hide()
            self.closed.emit()
            self.deleteLater()

    # Hovering keeps it: a toast being read or reached for should not vanish.
    def enterEvent(self, event):
        if self._timer.isActive():
            self._remaining = self._timer.remainingTime()
            self._timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self._timeout > 0 and not self._closing:
            self._timer.start(max(self._remaining, 1500))
        super().leaveEvent(event)


class ToastHost(QtCore.QObject):
    """Shows toasts over *window*, in its bottom-right corner.

    *bottom_offset* says how much of the window's bottom edge to keep clear -
    the status bar's height.
    """

    def __init__(self, window: QtWidgets.QWidget, bottom_offset: Callable[[], int] = lambda: 0):
        super().__init__(window)
        self._window = window
        self._bottom_offset = bottom_offset
        self._toasts: list[Toast] = []
        window.installEventFilter(self)

    def show(self, message: str = "", *, title: str = "", kind: str = "info",
             actions=(), timeout_ms: int = 5000, key: str | None = None) -> Toast:
        """Show a toast (or update the one with *key*) and return it.

        *kind* is info, success, warning or error.  *actions* are ``(label,
        callback)`` pairs, shown as buttons that run the callback and close the
        toast.  *timeout_ms* 0 keeps the toast until it is closed.
        """
        toast = next((t for t in self._toasts if key is not None and t.key == key
                      and not t.closing), None)
        if toast is None:
            toast = Toast(self._window, key)
            toast.closed.connect(lambda t=toast: self._forget(t))
            self._toasts.append(toast)
            live = [t for t in self._toasts if not t.closing]
            for old in live[:-MAX_TOASTS]:
                old.close_now()
        toast.set_content(kind=kind, title=title, message=message, actions=list(actions),
                          timeout_ms=timeout_ms)
        self._relayout()
        toast.appear()
        return toast

    def dismiss(self, key: str) -> None:
        for toast in list(self._toasts):
            if toast.key == key:
                toast.dismiss()

    def toasts(self) -> list[Toast]:
        return [t for t in self._toasts if not t.closing]

    def _forget(self, toast: Toast) -> None:
        if toast in self._toasts:
            self._toasts.remove(toast)
        self._relayout()

    def _relayout(self) -> None:
        window = self._window
        width = min(_WIDTH, max(220, window.width() - 2 * _MARGIN))
        y = window.height() - self._bottom_offset() - _MARGIN
        for toast in reversed(self._toasts):
            height = toast.heightForWidth(width)
            if height < 0:
                height = toast.sizeHint().height()
            toast.setFixedWidth(width)
            toast.setFixedHeight(height)
            y -= height
            toast.move(window.width() - _MARGIN - width, y)
            toast.raise_()
            y -= _GAP

    def eventFilter(self, obj, event):
        if obj is self._window and event.type() in (QtCore.QEvent.Type.Resize,
                                                    QtCore.QEvent.Type.LayoutRequest):
            self._relayout()
        return False
