"""Segmented tabs with a count on each: ``Downloading 2  Pending 120  Failed 3``.

Painted rather than built from buttons, so a segment's label and its count
pill change colour together with its state.  A segment marked *alert* shows
its count as a red pill whenever it is above zero - how the Failed tab draws
the eye without a dialog.
"""

from dataclasses import dataclass

from PySide6 import QtCore, QtGui, QtWidgets

import themes

_PAD_X = 12
_PILL_GAP = 7
_PILL_PAD_X = 7
_HEIGHT_PAD = 14
_SPACING = 4


@dataclass
class _Segment:
    text: str
    count: int = 0
    alert: bool = False


class SegmentedTabs(QtWidgets.QWidget):
    """A row of mutually exclusive segments; emits ``currentChanged(index)``."""

    currentChanged = QtCore.Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._segments: list[_Segment] = []
        self._current = 0
        self._hover = -1
        self._pressed = -1
        self.setMouseTracking(True)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.TabFocus)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Maximum,
                           QtWidgets.QSizePolicy.Policy.Fixed)
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_Hover)
        themes.theme_notifier.changed.connect(self.update)

    # ------------------------------------------------------------------
    # API
    # ------------------------------------------------------------------

    def add_segment(self, text: str, *, alert: bool = False) -> int:
        self._segments.append(_Segment(text, alert=alert))
        self.updateGeometry()
        self.update()
        return len(self._segments) - 1

    def set_count(self, index: int, count: int) -> None:
        segment = self._segments[index]
        if segment.count != count:
            segment.count = count
            self.updateGeometry()
            self.update()

    def count_of(self, index: int) -> int:
        return self._segments[index].count

    def currentIndex(self) -> int:
        return self._current

    def setCurrentIndex(self, index: int) -> None:
        if not 0 <= index < len(self._segments) or index == self._current:
            return
        self._current = index
        self.update()
        self.currentChanged.emit(index)

    # ------------------------------------------------------------------
    # Geometry
    # ------------------------------------------------------------------

    def _fonts(self) -> tuple[QtGui.QFont, QtGui.QFont, QtGui.QFont]:
        label = QtGui.QFont(self.font())
        bold = QtGui.QFont(self.font())
        bold.setWeight(QtGui.QFont.Weight.DemiBold)
        pill = QtGui.QFont(bold)
        size = self.font().pointSizeF()
        if size > 0:
            pill.setPointSizeF(max(7.0, size - 1.5))
        return label, bold, pill

    def _segment_widths(self) -> list[int]:
        _label, bold, pill = self._fonts()
        label_metrics = QtGui.QFontMetrics(bold)
        pill_metrics = QtGui.QFontMetrics(pill)
        widths = []
        for segment in self._segments:
            width = 2 * _PAD_X + label_metrics.horizontalAdvance(segment.text)
            count_text = str(segment.count)
            # Room for a two-digit count at least, so the tabs don't shuffle
            # sideways as numbers tick over.
            width += _PILL_GAP + max(pill_metrics.horizontalAdvance(count_text),
                                     pill_metrics.horizontalAdvance("00")) + 2 * _PILL_PAD_X
            widths.append(width)
        return widths

    def _rects(self) -> list[QtCore.QRect]:
        rects, x = [], 0
        height = self.height()
        for width in self._segment_widths():
            rects.append(QtCore.QRect(x, 0, width, height))
            x += width + _SPACING
        return rects

    def sizeHint(self) -> QtCore.QSize:
        widths = self._segment_widths()
        width = sum(widths) + _SPACING * max(0, len(widths) - 1)
        height = QtGui.QFontMetrics(self._fonts()[1]).height() + _HEIGHT_PAD
        return QtCore.QSize(width, height)

    def minimumSizeHint(self) -> QtCore.QSize:
        return self.sizeHint()

    def _segment_at(self, pos: QtCore.QPoint) -> int:
        return next((i for i, rect in enumerate(self._rects()) if rect.contains(pos)), -1)

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------

    def mouseMoveEvent(self, event):
        index = self._segment_at(event.position().toPoint())
        if index != self._hover:
            self._hover = index
            self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor if index >= 0
                           else QtCore.Qt.CursorShape.ArrowCursor)
            self.update()

    def leaveEvent(self, event):
        self._hover = -1
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self._pressed = self._segment_at(event.position().toPoint())
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            index = self._segment_at(event.position().toPoint())
            pressed, self._pressed = self._pressed, -1
            if index >= 0 and index == pressed:
                self.setCurrentIndex(index)
            self.update()

    def keyPressEvent(self, event):
        key = event.key()
        if key in (QtCore.Qt.Key.Key_Left, QtCore.Qt.Key.Key_Up):
            self.setCurrentIndex(max(0, self._current - 1))
        elif key in (QtCore.Qt.Key.Key_Right, QtCore.Qt.Key.Key_Down):
            self.setCurrentIndex(min(len(self._segments) - 1, self._current + 1))
        else:
            super().keyPressEvent(event)

    def paintEvent(self, _event):
        tokens = themes.current_tokens()
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QtGui.QPainter.RenderHint.TextAntialiasing)
        label_font, bold_font, pill_font = self._fonts()
        label_metrics = QtGui.QFontMetrics(bold_font)
        pill_metrics = QtGui.QFontMetrics(pill_font)

        for index, (segment, rect) in enumerate(zip(self._segments, self._rects())):
            current = index == self._current
            box = QtCore.QRectF(rect).adjusted(0.5, 0.5, -0.5, -0.5)
            if current:
                painter.setPen(QtCore.Qt.PenStyle.NoPen)
                painter.setBrush(QtGui.QColor(tokens.accent_soft))
                painter.drawRoundedRect(box, 8, 8)
            elif index == self._hover or index == self._pressed:
                painter.setPen(QtCore.Qt.PenStyle.NoPen)
                painter.setBrush(QtGui.QColor(tokens.pressed if index == self._pressed
                                              else tokens.row_hover))
                painter.drawRoundedRect(box, 8, 8)
            if current and self.hasFocus():
                painter.setPen(QtGui.QPen(QtGui.QColor(tokens.accent), 1))
                painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)
                painter.drawRoundedRect(box, 8, 8)

            text_w = label_metrics.horizontalAdvance(segment.text)
            x = rect.left() + _PAD_X
            painter.setFont(bold_font if current else label_font)
            painter.setPen(QtGui.QColor(tokens.accent if current else tokens.text_muted))
            painter.drawText(QtCore.QRectF(x, rect.top(), text_w + 2, rect.height()),
                             QtCore.Qt.AlignmentFlag.AlignLeft
                             | QtCore.Qt.AlignmentFlag.AlignVCenter, segment.text)

            # The count pill.
            count_text = str(segment.count)
            pill_w = max(pill_metrics.horizontalAdvance(count_text),
                         pill_metrics.horizontalAdvance("0")) + 2 * _PILL_PAD_X
            pill_h = pill_metrics.height() + 2
            pill = QtCore.QRectF(x + text_w + _PILL_GAP, rect.center().y() - pill_h / 2 + 0.5,
                                 pill_w, pill_h)
            if segment.alert and segment.count > 0:
                background, color = tokens.danger, tokens.on_danger
            elif current:
                background, color = tokens.accent, tokens.on_accent
            else:
                background, color = tokens.control, tokens.text_muted
            painter.setPen(QtCore.Qt.PenStyle.NoPen)
            painter.setBrush(QtGui.QColor(background))
            painter.drawRoundedRect(pill, pill_h / 2, pill_h / 2)
            painter.setFont(pill_font)
            painter.setPen(QtGui.QColor(color))
            painter.drawText(pill, QtCore.Qt.AlignmentFlag.AlignCenter, count_text)
        painter.end()
