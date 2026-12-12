"""Painted rows for the download lists: running, queued and failed downloads.

Delegates rather than a widget per row: the queue can hold a thousand
episodes, and a list view with a delegate only ever paints what is on screen.
Each delegate lays a row out in one place (:meth:`_RowDelegate.layout`), used
for painting *and* for finding what the mouse is over, so a button is always
clicked exactly where it is drawn.  The interaction itself - hover, clicks,
tooltips - is handled by :class:`ui.list_views.DownloadListView`.

All colours come from the active theme's tokens, read at paint time.
"""

import time
from dataclasses import dataclass

from PySide6 import QtCore, QtGui, QtWidgets

import failure_reasons
import themes
from i18n import tr
from ui import icons
from ui.download_models import ITEM_ROLE, ActiveItem, QueuedItem
from ui.formatting import episode_heading, record_heading, when

PAD_X = 14
PAD_Y = 9
LINE_GAP = 3
BUTTON = 28
BUTTON_GAP = 2
BAR_HEIGHT = 6
PILL_PAD_X = 7
PILL_GAP = 6
_ELIDE = QtCore.Qt.TextElideMode.ElideRight
_LEFT = QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignVCenter
_RIGHT = QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter
_CENTER = QtCore.Qt.AlignmentFlag.AlignCenter


@dataclass(frozen=True)
class Action:
    name: str        # what the view reports: "cancel", "remove", "retry", "dismiss"
    icon: str        # ui.icons name
    role: str        # its colour while hovered: danger, accent, …
    tooltip: str


class _Fonts:
    """The fonts a row is drawn with, derived from the view's own font."""

    def __init__(self, base: QtGui.QFont):
        self.body = QtGui.QFont(base)
        self.title = QtGui.QFont(base)
        self.title.setWeight(QtGui.QFont.Weight.DemiBold)
        self.small = QtGui.QFont(base)
        size = base.pointSizeF()
        if size > 0:
            self.small.setPointSizeF(max(7.0, size - 1.0))
        else:
            self.small.setPixelSize(max(9, base.pixelSize() - 1))
        self.small_bold = QtGui.QFont(self.small)
        self.small_bold.setWeight(QtGui.QFont.Weight.DemiBold)

    def height(self, font: QtGui.QFont) -> int:
        return QtGui.QFontMetrics(font).height()


def pill_colors(tokens, kind: str) -> tuple[str, str]:
    """``(background, text)`` of a status pill of *kind*."""
    return {
        "neutral": (tokens.control, tokens.text_muted),
        "accent": (tokens.accent_soft, tokens.accent),
        "info": (tokens.info_soft, tokens.info),
        "success": (tokens.success_soft, tokens.success),
        "warning": (tokens.warning_soft, tokens.warning),
        "danger": (tokens.danger_soft, tokens.danger),
    }.get(kind, (tokens.control, tokens.text_muted))


def reason_color(tokens, kind: str) -> str:
    return {"danger": tokens.danger, "warning": tokens.warning}.get(kind, tokens.text_muted)


def _pill_width(font: QtGui.QFont, text: str) -> int:
    return QtGui.QFontMetrics(font).horizontalAdvance(text) + 2 * PILL_PAD_X


def _draw_pill(painter: QtGui.QPainter, rect: QtCore.QRectF, text: str, kind: str,
               font: QtGui.QFont, tokens) -> None:
    background, color = pill_colors(tokens, kind)
    painter.save()
    painter.setPen(QtCore.Qt.PenStyle.NoPen)
    painter.setBrush(QtGui.QColor(background))
    radius = rect.height() / 2
    painter.drawRoundedRect(rect, radius, radius)
    painter.setPen(QtGui.QColor(color))
    painter.setFont(font)
    painter.drawText(rect, _CENTER, text)
    painter.restore()


def _draw_text(painter: QtGui.QPainter, rect: QtCore.QRectF, text: str, font: QtGui.QFont,
               color: str, align=_LEFT) -> bool:
    """Draw *text* elided to *rect*; True when it had to be shortened."""
    metrics = QtGui.QFontMetrics(font)
    shown = metrics.elidedText(text, _ELIDE, max(0, int(rect.width())))
    painter.setFont(font)
    painter.setPen(QtGui.QColor(color))
    painter.drawText(rect, align, shown)
    return shown != text


class _RowDelegate(QtWidgets.QStyledItemDelegate):
    """Shared row chrome - hover and selection backgrounds, dividers, buttons."""

    # Whether the row's buttons show only while the row is hovered or selected.
    buttons_on_hover = True

    def __init__(self, parent=None):
        super().__init__(parent)
        # Set by the view: the row under the mouse, the button under it, and
        # the button being held down (row, action name).
        self.hover_row = -1
        self.hover_action: str | None = None
        self.pressed: tuple[int, str] | None = None

    # -- per row type --------------------------------------------------------

    def actions(self, item) -> list[Action]:
        return []

    def row_height(self, fonts: _Fonts) -> int:
        raise NotImplementedError

    def paint_content(self, painter, rect: QtCore.QRect, item, fonts: _Fonts, tokens,
                      content_right: int, row: int) -> None:
        raise NotImplementedError

    def tooltip_text(self, item) -> str:
        return ""

    # -- layout ----------------------------------------------------------------

    @staticmethod
    def content_right(rect: QtCore.QRect, buttons: int) -> int:
        """Where a row's text ends when *buttons* buttons sit to its right."""
        if not buttons:
            return rect.right() - PAD_X
        first_left = (rect.right() - PAD_X + 6 - BUTTON + 1
                      - (buttons - 1) * (BUTTON + BUTTON_GAP))
        return first_left - 8

    def layout(self, rect: QtCore.QRect, item) -> list[tuple[Action, QtCore.QRect]]:
        """The buttons of the row in *rect*, right-aligned and vertically centred."""
        actions = self.actions(item)
        placed = []
        right = rect.right() - PAD_X + 6
        top = rect.center().y() - BUTTON // 2 + 1
        for action in reversed(actions):
            placed.append((action, QtCore.QRect(right - BUTTON + 1, top, BUTTON, BUTTON)))
            right -= BUTTON + BUTTON_GAP
        placed.reverse()
        return placed

    def action_at(self, rect: QtCore.QRect, item, pos: QtCore.QPoint, row: int,
                  selected: bool) -> str | None:
        if not self._buttons_visible(row, selected):
            return None
        for action, button in self.layout(rect, item):
            if button.contains(pos):
                return action.name
        return None

    def action_tooltip(self, item, name: str) -> str:
        return next((a.tooltip for a in self.actions(item) if a.name == name), "")

    def _buttons_visible(self, row: int, selected: bool) -> bool:
        return not self.buttons_on_hover or row == self.hover_row or selected

    # -- Qt ------------------------------------------------------------------

    def sizeHint(self, option, index):
        return QtCore.QSize(200, self.row_height(_Fonts(option.font)))

    def paint(self, painter, option, index):
        item = index.data(ITEM_ROLE)
        if item is None:
            return
        tokens = themes.current_tokens()
        fonts = _Fonts(option.font)
        rect = option.rect
        row = index.row()
        selected = bool(option.state & QtWidgets.QStyle.StateFlag.State_Selected)
        hovered = row == self.hover_row

        painter.save()
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QtGui.QPainter.RenderHint.TextAntialiasing)

        background = QtCore.QRectF(rect.adjusted(4, 2, -4, -2))
        if selected:
            painter.setPen(QtCore.Qt.PenStyle.NoPen)
            painter.setBrush(QtGui.QColor(tokens.accent_soft))
            painter.drawRoundedRect(background, 6, 6)
            bar = QtCore.QRectF(background.left(), background.top() + 6, 3,
                                background.height() - 12)
            painter.setBrush(QtGui.QColor(tokens.accent))
            painter.drawRoundedRect(bar, 1.5, 1.5)
        elif hovered:
            painter.setPen(QtCore.Qt.PenStyle.NoPen)
            painter.setBrush(QtGui.QColor(tokens.row_hover))
            painter.drawRoundedRect(background, 6, 6)
        elif row < index.model().rowCount() - 1:
            next_selected = False
            view = option.widget
            if view is not None and view.selectionModel() is not None:
                next_selected = view.selectionModel().isRowSelected(row + 1, index.parent())
            if not next_selected and row + 1 != self.hover_row:
                painter.setPen(QtGui.QPen(QtGui.QColor(tokens.border), 1))
                y = rect.bottom()
                painter.drawLine(rect.left() + PAD_X, y, rect.right() - PAD_X, y)

        buttons = self.layout(rect, item)
        content_right = self.content_right(rect, len(buttons))
        self.paint_content(painter, rect, item, fonts, tokens, content_right, row)

        if self._buttons_visible(row, selected):
            for action, button in buttons:
                self._paint_button(painter, button, action, tokens, row)
        painter.restore()

    def _paint_button(self, painter, rect: QtCore.QRect, action: Action, tokens, row: int):
        hovered = row == self.hover_row and self.hover_action == action.name
        pressed = self.pressed == (row, action.name)
        if hovered or pressed:
            painter.setPen(QtCore.Qt.PenStyle.NoPen)
            painter.setBrush(QtGui.QColor(tokens.pressed if pressed else tokens.hover))
            painter.drawRoundedRect(QtCore.QRectF(rect), 6, 6)
        if action.role == "accent":
            color = tokens.accent
        elif hovered or pressed:
            color = tokens.danger if action.role == "danger" else tokens.text
        else:
            color = tokens.text_muted
        icons.draw_icon(painter, QtCore.QRectF(rect).adjusted(7, 7, -7, -7), action.icon, color, 1.0)


class ActiveDownloadDelegate(_RowDelegate):
    """A running download: episode, step, progress bar and Cancel."""

    buttons_on_hover = False

    def actions(self, item: ActiveItem) -> list[Action]:
        if item.cancelling:
            return []
        return [Action("cancel", "close", "danger", tr("Cancel download"))]

    def row_height(self, fonts: _Fonts) -> int:
        return (PAD_Y + fonts.height(fonts.title) + LINE_GAP + fonts.height(fonts.small)
                + LINE_GAP + 5 + BAR_HEIGHT + PAD_Y + 2)

    def paint_content(self, painter, rect, item: ActiveItem, fonts, tokens, content_right, row):
        if item.cancelling:
            # Its Cancel button is gone; keep the room, so nothing jumps sideways.
            content_right = self.content_right(rect, 1)
        x = rect.left() + PAD_X
        y = rect.top() + PAD_Y
        title_h = fonts.height(fonts.title)
        small_h = fonts.height(fonts.small)
        job = item.job

        # Line 1: the episode, and a pill for anything out of the ordinary.
        pills = []
        if item.cancelling:
            pills.append((tr("Cancelling…"), "neutral"))
        elif item.run > 1:
            pills.append((tr("Retry {count}/{limit}", count=item.run - 1,
                             limit=max(1, item.runs_allowed - 1)), "warning"))
        pill_right = content_right
        pill_h = small_h + 2
        for text, kind in reversed(pills):
            width = _pill_width(fonts.small_bold, text)
            pill = QtCore.QRectF(pill_right - width, y + (title_h - pill_h) / 2, width, pill_h)
            _draw_pill(painter, pill, text, kind, fonts.small_bold, tokens)
            pill_right -= width + PILL_GAP
        heading = episode_heading(job.series, job.season, job.episode_code)
        _draw_text(painter, QtCore.QRectF(x, y, pill_right - x - 4, title_h), heading,
                   fonts.title, tokens.text)

        # Line 2: the title and what the worker is doing.
        y += title_h + LINE_GAP
        step = item.status or tr("Starting…")
        _draw_text(painter, QtCore.QRectF(x, y, content_right - x, small_h),
                   f"{job.title}  ·  {step}" if job.title else step, fonts.small, tokens.text_muted)

        # Line 3: the progress bar, and the percentage when it is known.
        y += small_h + LINE_GAP + 5
        percent_w = QtGui.QFontMetrics(fonts.small_bold).horizontalAdvance("100%") + 6
        track = QtCore.QRectF(x, y, max(10, content_right - x - percent_w - 8), BAR_HEIGHT)
        self._paint_bar(painter, track, item, tokens)
        if item.percent >= 0:
            painter.setFont(fonts.small_bold)
            painter.setPen(QtGui.QColor(tokens.text_muted))
            painter.drawText(QtCore.QRectF(track.right() + 4, y - 6, percent_w + 4, BAR_HEIGHT + 12),
                             _RIGHT, f"{item.percent}%")

    @staticmethod
    def _paint_bar(painter, track: QtCore.QRectF, item: ActiveItem, tokens) -> None:
        radius = track.height() / 2
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(QtGui.QColor(tokens.control if tokens.is_dark else tokens.border))
        painter.drawRoundedRect(track, radius, radius)
        fill_color = QtGui.QColor(tokens.text_faint if item.cancelling else tokens.accent)
        painter.setBrush(fill_color)
        if item.percent >= 0:
            width = track.width() * item.percent / 100
            if width > 0:
                painter.drawRoundedRect(QtCore.QRectF(track.left(), track.top(),
                                                      max(width, track.height()), track.height()),
                                        radius, radius)
            return
        # Unknown size: a segment sweeping across, clipped to the track.
        segment = track.width() * 0.28
        phase = (time.monotonic() % 1.6) / 1.6
        left = track.left() - segment + (track.width() + segment) * phase
        painter.save()
        path = QtGui.QPainterPath()
        path.addRoundedRect(track, radius, radius)
        painter.setClipPath(path)
        painter.drawRoundedRect(QtCore.QRectF(left, track.top(), segment, track.height()),
                                radius, radius)
        painter.restore()

    def tooltip_text(self, item: ActiveItem) -> str:
        lines = [episode_heading(item.job.series, item.job.season, item.job.episode_code)]
        if item.job.title:
            lines.append(item.job.title)
        if item.status:
            lines.append(item.status)
        return "\n".join(lines)


class PendingDelegate(_RowDelegate):
    """A queued episode: its place in the queue, the episode, Remove on hover."""

    def actions(self, item: QueuedItem) -> list[Action]:
        return [Action("remove", "close", "danger", tr("Remove from queue"))]

    def row_height(self, fonts: _Fonts) -> int:
        return max(BUTTON, fonts.height(fonts.body)) + 10

    def paint_content(self, painter, rect, item: QueuedItem, fonts, tokens, content_right, row):
        x = rect.left() + PAD_X
        top, height = rect.top(), rect.height()
        number_w = QtGui.QFontMetrics(fonts.small).horizontalAdvance("0000")
        painter.setFont(fonts.small)
        painter.setPen(QtGui.QColor(tokens.text_faint))
        painter.drawText(QtCore.QRectF(x, top, number_w, height), _RIGHT, str(row + 1))
        x += number_w + 12

        right = content_right
        if item.retry:
            text = tr("Retry {count}/{limit}", count=item.retry, limit=max(1, item.retry_limit))
            width = _pill_width(fonts.small_bold, text)
            pill_h = fonts.height(fonts.small) + 2
            _draw_pill(painter, QtCore.QRectF(right - width, top + (height - pill_h) / 2,
                                              width, pill_h), text, "warning", fonts.small_bold,
                       tokens)
            right -= width + PILL_GAP

        job = item.job
        heading = episode_heading(job.series, job.season, job.episode_code)
        metrics = QtGui.QFontMetrics(fonts.body)
        available = max(0, right - x - 4)
        heading_w = min(metrics.horizontalAdvance(heading),
                        int(available * (0.62 if job.title else 1.0)))
        _draw_text(painter, QtCore.QRectF(x, top, heading_w, height), heading, fonts.body,
                   tokens.text)
        if job.title:
            title_x = x + heading_w + 10
            _draw_text(painter, QtCore.QRectF(title_x, top, max(0, right - title_x - 4), height),
                       job.title, fonts.body, tokens.text_muted)

    def tooltip_text(self, item: QueuedItem) -> str:
        job = item.job
        lines = [episode_heading(job.series, job.season, job.episode_code)]
        if job.title:
            lines.append(job.title)
        return "\n".join(lines)


class FailedDelegate(_RowDelegate):
    """A failed download: the episode, why it failed, when; Retry / Dismiss on hover."""

    def actions(self, record: dict) -> list[Action]:
        return [Action("retry", "retry", "accent", tr("Retry")),
                Action("dismiss", "close", "danger", tr("Dismiss"))]

    def row_height(self, fonts: _Fonts) -> int:
        return PAD_Y + fonts.height(fonts.title) + LINE_GAP + fonts.height(fonts.small) + PAD_Y + 2

    def paint_content(self, painter, rect, record: dict, fonts, tokens, content_right, row):
        x = rect.left() + PAD_X
        y = rect.top() + PAD_Y
        title_h = fonts.height(fonts.title)
        small_h = fonts.height(fonts.small)

        heading = record_heading(record)
        metrics = QtGui.QFontMetrics(fonts.title)
        title = record.get("title", "")
        available = max(0, content_right - x)
        heading_w = min(metrics.horizontalAdvance(heading), int(available * (0.6 if title else 1)))
        _draw_text(painter, QtCore.QRectF(x, y, heading_w, title_h), heading, fonts.title,
                   tokens.text)
        if title:
            title_x = x + heading_w + 10
            _draw_text(painter, QtCore.QRectF(title_x, y, max(0, content_right - title_x), title_h),
                       title, fonts.body, tokens.text_muted)

        y += title_h + LINE_GAP
        info = failure_reasons.reason(record.get("reason", ""))
        color = reason_color(tokens, info.kind)
        icon_rect = QtCore.QRectF(x, y + 1, small_h - 2, small_h - 2)
        icons.draw_icon(painter, icon_rect, "warning" if info.code != "cancelled" else "close",
                        color, 0.9)
        text_x = icon_rect.right() + 6
        reason_text = tr(info.title)
        reason_w = min(QtGui.QFontMetrics(fonts.small_bold).horizontalAdvance(reason_text),
                       max(0, int(content_right - text_x)))
        _draw_text(painter, QtCore.QRectF(text_x, y, reason_w, small_h), reason_text,
                   fonts.small_bold, color)
        meta = "  ·  ".join(part for part in (record.get("site", ""), when(record.get("time", "")))
                           if part)
        meta_x = text_x + reason_w + 8
        if meta and meta_x < content_right:
            _draw_text(painter, QtCore.QRectF(meta_x, y, content_right - meta_x, small_h),
                       "·  " + meta, fonts.small, tokens.text_muted)

    def tooltip_text(self, record: dict) -> str:
        info = failure_reasons.reason(record.get("reason", ""))
        lines = [record_heading(record)]
        if record.get("title"):
            lines.append(record["title"])
        lines.append(tr(info.title))
        if record.get("reason_detail"):
            lines.append(record["reason_detail"])
        return "\n".join(lines)
