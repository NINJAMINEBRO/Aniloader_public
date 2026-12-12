"""Labels that behave in tight layouts.

``ElidedLabel`` - one line that ends in "…" when there is not room for all
of it (the whole text is then its tooltip), instead of clipping or forcing
its layout wider.  Used for pills.

``WrapLabel`` - a word-wrapping label with a fixed or maximum width.  Qt
asks a label how tall it needs to be at the width of the whole layout row,
not at the label's own (narrower) maximum width, so a layout that has to
fit its content - one inside a scroll area - comes out too short and
squeezes the label.  This one answers for the width it will really get.
"""

from PySide6 import QtCore, QtWidgets


class ElidedLabel(QtWidgets.QLabel):
    def __init__(self, text: str = "", parent=None):
        super().__init__(parent)
        self._full = ""
        self.setWordWrap(False)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Maximum,
                           QtWidgets.QSizePolicy.Policy.Fixed)
        self.setText(text)

    def setText(self, text: str) -> None:  # noqa: N802 - Qt naming
        self._full = text or ""
        super().setText(self._full)
        self.updateGeometry()
        self._elide()

    def text(self) -> str:
        return self._full

    def _extra_width(self) -> int:
        """The width the full text needs beyond what is shown now."""
        metrics = self.fontMetrics()
        return max(0, metrics.horizontalAdvance(self._full)
                   - metrics.horizontalAdvance(super().text()))

    def sizeHint(self) -> QtCore.QSize:  # noqa: N802
        hint = super().sizeHint()
        return QtCore.QSize(hint.width() + self._extra_width(), hint.height())

    def minimumSizeHint(self) -> QtCore.QSize:  # noqa: N802
        hint = super().minimumSizeHint()
        metrics = self.fontMetrics()
        chrome = hint.width() - metrics.horizontalAdvance(super().text())
        return QtCore.QSize(min(hint.width() + self._extra_width(),
                                chrome + metrics.horizontalAdvance("M…")), hint.height())

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._elide()

    def changeEvent(self, event) -> None:  # noqa: N802
        super().changeEvent(event)
        if event.type() in (QtCore.QEvent.Type.FontChange, QtCore.QEvent.Type.StyleChange):
            self._elide()

    def _elide(self) -> None:
        width = self.contentsRect().width()
        shown = (self.fontMetrics().elidedText(self._full, QtCore.Qt.TextElideMode.ElideRight,
                                               width)
                 if width > 0 else self._full)
        if shown != super().text():
            super().setText(shown)
        self.setToolTip(self._full if shown != self._full else "")


class WrapLabel(QtWidgets.QLabel):
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setWordWrap(True)

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return super().heightForWidth(min(width, self.maximumWidth()))
