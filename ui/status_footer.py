"""The status bar along the bottom of every page.

Left: the "Made by NMB" credit and what is loading in the background (the
title fetches).  Right: how many episodes are downloading and waiting, and -
while there are any - a red "N failed" pill that opens the Failed list.  The
failure count is always one glance away, whatever page is open.
"""

from PySide6 import QtCore, QtWidgets

from i18n import tr
from ui import icons
from ui.style_utils import set_role, set_variant


class StatusFooter(QtWidgets.QStatusBar):
    failed_clicked = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("statusFooter")
        self.setSizeGripEnabled(False)

        watermark = QtWidgets.QLabel("Made by NMB")
        set_role(watermark, "watermark")
        self._fetch = QtWidgets.QLabel()
        set_role(self._fetch, "caption")
        self._counts = QtWidgets.QLabel()
        set_role(self._counts, "caption")

        self._failed = QtWidgets.QPushButton()
        set_variant(self._failed, "pill", kind="danger")
        self._failed.setIcon(icons.icon("warning", "on_danger"))
        self._failed.setIconSize(QtCore.QSize(12, 12))
        self._failed.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self._failed.setToolTip(tr("Show the failed downloads"))
        self._failed.clicked.connect(lambda _checked=False: self.failed_clicked.emit())
        self._failed.hide()

        self.addWidget(watermark)
        self.addWidget(self._fetch, 1)
        self.addPermanentWidget(self._counts)
        self.addPermanentWidget(self._failed)
        self.setContentsMargins(12, 1, 12, 3)

    def set_fetch_status(self, text: str) -> None:
        self._fetch.setText(text)

    def set_counts(self, active: int, pending: int, failed: int) -> None:
        parts = []
        if active:
            parts.append(tr("{count} downloading", count=active))
        if pending:
            parts.append(tr("{count} pending", count=pending))
        self._counts.setText("  ·  ".join(parts))
        self._counts.setVisible(bool(parts))
        self._failed.setText(tr("{count} failed", count=failed))
        self._failed.setVisible(failed > 0)
