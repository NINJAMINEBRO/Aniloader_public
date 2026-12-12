"""Small monochrome icons, drawn from the icon font Windows ships with.

Windows 11 has *Segoe Fluent Icons* and Windows 10 *Segoe MDL2 Assets*; both
carry the glyphs below at the same code points.  Drawing from them means no
image files to bundle with PyInstaller, crisp icons at any display scaling, and
icons that take any colour.  Where neither font exists the icon falls back to a
plain Unicode character.

:func:`icon` returns a QIcon whose colour is looked up *when it is painted*,
from the active theme, so a theme change recolours every icon without anything
having to be set again.  :func:`draw_icon` is the same drawing for code that
paints itself (the download rows).
"""

from PySide6 import QtCore, QtGui

# name -> (glyph in the Segoe icon fonts, fallback character)
_GLYPHS: dict[str, tuple[str, str]] = {
    "settings":      ("\ue713", "⚙"),
    "retry":         ("\ue72c", "↻"),
    "close":         ("\ue711", "✕"),
    "copy":          ("\ue8c8", "⧉"),
    "warning":       ("\ue7ba", "⚠"),
    "error":         ("\ue783", "!"),
    "info":          ("\ue946", "i"),
    "success":       ("\ue73e", "✓"),
    "download":      ("\ue896", "↓"),
    "folder":        ("\ue838", "▤"),
    "delete":        ("\ue74d", "✕"),
    "chevron-down":  ("\ue70d", "▾"),
    "chevron-right": ("\ue76c", "▸"),
    "back":          ("\ue72b", "←"),
    "link":          ("\ue71b", "↗"),
    "external":      ("\ue8a7", "↗"),
    "undo":          ("\ue7a7", "↶"),
    "clock":         ("\ue823", "◷"),
    "bug":           ("\uebe8", "!"),
    "list":          ("\ue8fd", "≡"),
    "arrow-up":      ("\ue74a", "↑"),
}

_ICON_FONTS = ("Segoe Fluent Icons", "Segoe MDL2 Assets")
_UNSET = object()
_family = _UNSET

# Theme token each colour role is drawn in.
_ROLE_TOKENS = {
    "text": "text",
    "muted": "text_muted",
    "accent": "accent",
    "on_accent": "on_accent",
    "on_danger": "on_danger",
    "danger": "danger",
    "warning": "warning",
    "success": "success",
    "info": "info",
}


def _icon_family() -> str | None:
    """The icon font installed here, or None.  Asked once, after the app exists."""
    global _family
    if _family is _UNSET:
        families = set(QtGui.QFontDatabase.families())
        _family = next((name for name in _ICON_FONTS if name in families), None)
    return _family


def has_icon_font() -> bool:
    return _icon_family() is not None


def draw_icon(painter: QtGui.QPainter, rect: QtCore.QRectF, name: str,
              color: QtGui.QColor | str, scale: float = 0.82) -> None:
    """Draw icon *name* centred in *rect*, *scale* of its smaller side tall."""
    glyph, fallback = _GLYPHS.get(name, ("", "?"))
    family = _icon_family()
    painter.save()
    font = QtGui.QFont(family) if family else QtGui.QFont(painter.font())
    font.setPixelSize(max(6, int(min(rect.width(), rect.height()) * scale)))
    painter.setFont(font)
    painter.setPen(QtGui.QColor(color))
    painter.drawText(QtCore.QRectF(rect), QtCore.Qt.AlignmentFlag.AlignCenter,
                     glyph if family else fallback)
    painter.restore()


def _role_color(role: str, mode: QtGui.QIcon.Mode) -> QtGui.QColor:
    import themes  # deferred: themes imports nothing from here, but keep it lazy
    tokens = themes.current_tokens()
    if mode == QtGui.QIcon.Mode.Disabled:
        return QtGui.QColor(tokens.text_faint)
    return QtGui.QColor(getattr(tokens, _ROLE_TOKENS.get(role, "text")))


class _GlyphEngine(QtGui.QIconEngine):
    """Paints one glyph in the current theme's colour for its role."""

    def __init__(self, name: str, role: str):
        super().__init__()
        self._name = name
        self._role = role

    def paint(self, painter, rect, mode, state):
        painter.setRenderHint(QtGui.QPainter.RenderHint.TextAntialiasing)
        draw_icon(painter, QtCore.QRectF(rect), self._name, _role_color(self._role, mode))

    def pixmap(self, size, mode, state):
        return self.scaledPixmap(size, mode, state, 1.0)

    def scaledPixmap(self, size, mode, state, scale):
        scale = scale or 1.0
        device = QtCore.QSize(max(1, round(size.width() * scale)),
                              max(1, round(size.height() * scale)))
        pixmap = QtGui.QPixmap(device)
        pixmap.fill(QtCore.Qt.GlobalColor.transparent)
        painter = QtGui.QPainter(pixmap)
        self.paint(painter, QtCore.QRect(QtCore.QPoint(0, 0), device), mode, state)
        painter.end()
        pixmap.setDevicePixelRatio(scale)
        return pixmap

    def clone(self):
        return _GlyphEngine(self._name, self._role)

    def key(self):
        return "aniloader-glyph"


# Every icon handed out, with its engine.  Kept for the whole run on purpose:
# the QIcon owns its engine on the C++ side, and the Python object behind that
# engine has to outlive every copy of the icon a widget holds.  There are only
# a few dozen of them.
_cache: dict[tuple[str, str], tuple[QtGui.QIcon, _GlyphEngine]] = {}


def icon(name: str, role: str = "text") -> QtGui.QIcon:
    """Icon *name* that paints itself in the theme colour for *role*.

    *role* is one of text, muted, accent, on_accent, on_danger, danger,
    warning, success and info.
    """
    key = (name, role)
    if key not in _cache:
        engine = _GlyphEngine(name, role)
        _cache[key] = (QtGui.QIcon(engine), engine)
    return _cache[key][0]
