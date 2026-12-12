"""Application-wide theme engine.

Three themes - Dark, Light, Neon - each described by one set of design tokens
(ui/tokens.py).  From those tokens come the QPalette and the single application
stylesheet (ui/stylesheet.py); the Neon theme's tokens are built around a
user-selectable accent colour.

Widgets never carry colours of their own.  They take a role or variant property
that the stylesheet styles (see ui/style_utils.py), or - when they paint
themselves - read :func:`current_tokens` while painting, and repaint on
:data:`theme_notifier`'s ``changed`` signal.

Usage::

    from themes import apply_theme
    apply_theme(settings_state) # call on startup and on any theme change
"""

import sys

from PySide6 import QtCore, QtGui, QtWidgets

from ui import stylesheet
from ui import tokens as ui_tokens
from ui.tokens import ThemeTokens

# Available neon accent colours {display name: hex}
NEON_COLORS: dict[str, str] = {
    "Aqua":   "#00F7FF",
    "Green":  "#39FF14",
    "Pink":   "#FF007F",
    "Purple": "#BD00FF",
    "Orange": "#FF5C00",
    "Yellow": "#FFFF00",
    "Blue":   "#1F51FF",
    "Red":    "#FF073A",
    "White":  "#FAFAFF",
}

DEFAULT_NEON_COLOR = "Aqua"

# The body text size every other size steps away from (ui/tokens.py).
_BASE_POINT_SIZE = 10


class _ThemeNotifier(QtCore.QObject):
    """Emits ``changed`` after a theme has been applied."""

    changed = QtCore.Signal()


theme_notifier = _ThemeNotifier()
_current: ThemeTokens = ui_tokens.dark()
_font_applied = False


# ------------------------------------------------------------------
# Tokens and palette
# ------------------------------------------------------------------

def tokens_for(settings: dict) -> ThemeTokens:
    """The tokens of the theme *settings* asks for (Dark for anything unknown)."""
    theme = settings.get("theme", "Dark")
    if theme == "Light":
        return ui_tokens.light()
    if theme == "Neon":
        color_name = settings.get("neon_color", DEFAULT_NEON_COLOR)
        return ui_tokens.neon(NEON_COLORS.get(color_name, NEON_COLORS[DEFAULT_NEON_COLOR]).lower())
    return ui_tokens.dark()


def current_tokens() -> ThemeTokens:
    """The tokens of the theme on screen - for widgets that paint themselves."""
    return _current


def build_palette(t: ThemeTokens) -> QtGui.QPalette:
    """The QPalette for theme *t*, disabled colours included."""
    role = QtGui.QPalette.ColorRole
    colors = {
        role.Window: t.window,
        role.WindowText: t.text,
        role.Base: t.field,
        role.AlternateBase: t.surface,
        role.Text: t.text,
        role.Button: t.control,
        role.ButtonText: t.text,
        role.Highlight: t.accent,
        role.HighlightedText: t.on_accent,
        role.Mid: t.border_strong,
        role.Midlight: t.border,
        role.Dark: t.border_strong,
        role.BrightText: "#ffffff",
        role.Link: t.accent,
        role.LinkVisited: t.accent,
        role.ToolTipBase: t.surface,
        role.ToolTipText: t.text,
        role.PlaceholderText: t.text_faint,
    }
    palette = QtGui.QPalette()
    for color_role, value in colors.items():
        palette.setColor(color_role, QtGui.QColor(value))
    disabled = QtGui.QPalette.ColorGroup.Disabled
    for color_role in (role.WindowText, role.Text, role.ButtonText):
        palette.setColor(disabled, color_role, QtGui.QColor(t.text_faint))
    return palette


# ------------------------------------------------------------------
# Public API
# ------------------------------------------------------------------

def apply_theme(settings: dict) -> None:
    """Apply the active theme to the running QApplication.

    Switches to the Fusion style so QPalette colours are respected on all
    platforms.  Safe to call multiple times (e.g. on every change).
    """
    global _current
    app = QtWidgets.QApplication.instance()
    if app is None:
        return

    if app.style().name().lower() != "fusion":
        app.setStyle("Fusion")
    _apply_font(app)

    _current = tokens_for(settings)
    app.setPalette(build_palette(_current))
    app.setStyleSheet(stylesheet.build(_current))
    theme_notifier.changed.emit()


def _apply_font(app: QtWidgets.QApplication) -> None:
    """Give the whole app one modern base font, once, before widgets are built.

    Segoe UI on Windows at 10 pt - a step up from Qt's 9 pt default, which
    reads cramped.  Set on the application rather than in the stylesheet so
    that every widget measuring its text (the Settings rows size themselves
    from their labels) measures the font it is really drawn in.
    """
    global _font_applied
    if _font_applied:
        return
    _font_applied = True
    font = QtGui.QFont(app.font())
    if sys.platform == "win32" and "Segoe UI" in QtGui.QFontDatabase.families():
        font.setFamily("Segoe UI")
    font.setPointSize(_BASE_POINT_SIZE)
    app.setFont(font)
