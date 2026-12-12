"""An inline banner: a message that stays in the page until it is dealt with.

For things that need noticing but not a dialog - an update that failed to
install.  Hidden until :meth:`Banner.show_message`; the user closes it.
"""

from PySide6 import QtCore, QtWidgets

from i18n import tr
from ui import icons
from ui.style_utils import set_kind, set_variant

_ICONS = {"info": ("info", "info"), "success": ("success", "success"),
          "warning": ("warning", "warning"), "error": ("error", "danger")}


class Banner(QtWidgets.QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("banner")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_StyledBackground)
        self._on_action = None

        self._icon = QtWidgets.QLabel()
        self._icon.setFixedSize(18, 18)
        self._text = QtWidgets.QLabel()
        self._text.setWordWrap(True)
        self._text.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.TextSelectableByMouse)
        self._action = QtWidgets.QPushButton()
        set_variant(self._action, "ghost")
        self._action.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self._action.clicked.connect(self._run_action)
        close = QtWidgets.QPushButton()
        set_variant(close, "icon")
        close.setIcon(icons.icon("close", "muted"))
        close.setIconSize(QtCore.QSize(12, 12))
        close.setFixedSize(24, 24)
        close.setToolTip(tr("Close"))
        close.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        close.clicked.connect(self.hide)

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 8, 8)
        layout.setSpacing(10)
        layout.addWidget(self._icon, 0, QtCore.Qt.AlignmentFlag.AlignTop)
        layout.addWidget(self._text, 1)
        layout.addWidget(self._action, 0, QtCore.Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(close, 0, QtCore.Qt.AlignmentFlag.AlignTop)
        self.hide()

    def show_message(self, kind: str, text: str, action_text: str = "", on_action=None) -> None:
        icon_name, role = _ICONS.get(kind, _ICONS["info"])
        set_kind(self, kind)
        self._icon.setPixmap(icons.icon(icon_name, role).pixmap(QtCore.QSize(18, 18),
                                                                self.devicePixelRatioF()))
        self._text.setText(text)
        self._on_action = on_action
        self._action.setText(action_text)
        self._action.setVisible(bool(action_text and on_action))
        self.show()

    def _run_action(self) -> None:
        if self._on_action is not None:
            self.hide()
            self._on_action()
