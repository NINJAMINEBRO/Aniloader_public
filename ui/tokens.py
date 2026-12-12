"""Design tokens: every colour, radius and text size the interface uses.

Each theme is one :class:`ThemeTokens`.  The stylesheet (ui/stylesheet.py),
the palette (themes.py) and every widget that paints itself - the download
rows, the segmented tabs, the icons - read their colours from here, so a theme
is changed in exactly one place and nothing hard-codes a hex value of its own.

Colours are plain ``#rrggbb`` strings on purpose: the same value works in a
stylesheet and in ``QColor``.  Translucent effects (a soft red behind a red
pill, the Neon theme's glowing borders) are mixed into opaque colours here
rather than written as ``rgba()``, which QColor cannot parse.

The starting values are the palettes the app has always had - Catppuccin-like
Dark, Apple-like Light and the Neon theme with its user-picked accent - so the
app keeps its look while gaining a consistent system.
"""

from dataclasses import dataclass

# ----------------------------------------------------------------------
# Scales shared by every theme
# ----------------------------------------------------------------------

# Spacing, in px: margins and gaps come from this scale and nothing else, so
# the whole interface keeps one rhythm.
SPACE_XS = 4
SPACE_S = 8
SPACE_M = 12
SPACE_L = 16
SPACE_XL = 24

# Text sizes, in px.  The body text is the application font itself (10 pt,
# set in themes.py); these are the sizes stepping away from it.
FONT_CAPTION = 11
FONT_SMALL = 12
FONT_BODY = 13
FONT_LARGE = 14
FONT_SUBTITLE = 15
FONT_TITLE = 18
FONT_DISPLAY = 22

# Corner radii, in px.
RADIUS_S = 4
RADIUS_M = 6
RADIUS_L = 10


@dataclass(frozen=True)
class ThemeTokens:
    """One theme's colours.  Every field is a ``#rrggbb`` string."""

    name: str
    is_dark: bool

    # Surfaces, back to front.
    window: str          # the app background
    surface: str         # cards, panes, list areas
    control: str         # buttons
    field: str           # text fields, pickers, spin boxes
    field_focus: str     # a text field being typed in
    hover: str           # a control under the mouse
    pressed: str         # a control being clicked
    row_hover: str       # a list row under the mouse

    # Lines.
    border: str          # subtle: cards, dividers
    border_strong: str   # controls

    # Text, most to least prominent.
    text: str
    text_muted: str
    text_faint: str      # placeholders, disabled text

    # The theme's accent and what reads on top of it.
    accent: str
    accent_hover: str
    accent_pressed: str
    on_accent: str
    accent_soft: str     # selection and highlight backgrounds

    # Meaning.  *_soft is a tint for backgrounds behind that colour's text.
    success: str
    success_soft: str
    warning: str
    warning_soft: str
    danger: str
    danger_soft: str
    on_danger: str
    info: str
    info_soft: str

    # The green of the ON toggles - part of the app's look since its start.
    toggle_on: str
    toggle_on_border: str
    toggle_on_hover: str

    scrollbar: str
    scrollbar_hover: str
    watermark: str


# ----------------------------------------------------------------------
# Colour arithmetic
# ----------------------------------------------------------------------

def _rgb(color: str) -> tuple[int, int, int]:
    value = color.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def _hex(r: float, g: float, b: float) -> str:
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, round(c))) for c in (r, g, b)))


def mix(base: str, other: str, amount: float) -> str:
    """*base* moved *amount* (0-1) of the way towards *other*."""
    (r1, g1, b1), (r2, g2, b2) = _rgb(base), _rgb(other)
    return _hex(r1 + (r2 - r1) * amount, g1 + (g2 - g1) * amount, b1 + (b2 - b1) * amount)


def luminance(color: str) -> float:
    """Relative luminance (WCAG 2), 0 for black to 1 for white."""
    def channel(value: int) -> float:
        c = value / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(color)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(first: str, second: str) -> float:
    """WCAG contrast ratio between two colours, 1 to 21."""
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def readable_on(background: str, dark: str = "#111118", light: str = "#ffffff") -> str:
    """Whichever of *dark* and *light* reads better on *background*.

    What makes the Neon theme's Yellow and White accents usable: text on them
    turns dark instead of staying white.
    """
    return dark if contrast_ratio(background, dark) >= contrast_ratio(background, light) else light


# ----------------------------------------------------------------------
# Themes
# ----------------------------------------------------------------------

def _semantic(surface: str, soft: float, *, success: str, warning: str,
              danger: str, info: str) -> dict[str, str]:
    """The meaning colours, with their soft tints mixed against *surface*."""
    return {
        "success": success, "success_soft": mix(surface, success, soft),
        "warning": warning, "warning_soft": mix(surface, warning, soft),
        "danger": danger, "danger_soft": mix(surface, danger, soft),
        "on_danger": readable_on(danger),
        "info": info, "info_soft": mix(surface, info, soft),
    }


_TOGGLE = {
    "toggle_on": "#166034",
    "toggle_on_border": "#27ae60",
    "toggle_on_hover": "#1b6e3c",
}


def dark() -> ThemeTokens:
    window, surface, text, accent = "#1e1e2e", "#242436", "#cdd6f4", "#89b4fa"
    return ThemeTokens(
        name="Dark", is_dark=True,
        window=window, surface=surface,
        control="#313244", field="#2a2b3d", field_focus="#2a2b3d",
        hover="#3b3d52", pressed="#45475a", row_hover=mix(surface, text, 0.06),
        border="#35374b", border_strong="#45475a",
        text=text, text_muted="#a6adc8", text_faint="#6c7086",
        accent=accent, accent_hover=mix(accent, "#ffffff", 0.15),
        accent_pressed=mix(accent, "#000000", 0.12), on_accent="#1e1e2e",
        accent_soft=mix(surface, accent, 0.22),
        **_semantic(surface, 0.16, success="#a6e3a1", warning="#f9e2af",
                    danger="#f38ba8", info="#89dceb"),
        **_TOGGLE,
        scrollbar="#45475a", scrollbar_hover="#585b70",
        watermark=mix(window, text, 0.22),
    )


def light() -> ThemeTokens:
    window, surface, text, accent = "#f5f5f7", "#ffffff", "#1d1d1f", "#0071e3"
    return ThemeTokens(
        name="Light", is_dark=False,
        window=window, surface=surface,
        control="#e8e8ed", field="#ffffff", field_focus="#ffffff",
        hover="#dcdce2", pressed="#d0d0d7", row_hover=mix(surface, text, 0.04),
        border="#e0e0e5", border_strong="#c7c7cc",
        text=text, text_muted="#6e6e73", text_faint="#a0a0a5",
        accent=accent, accent_hover="#0077ed", accent_pressed="#0062c4",
        on_accent="#ffffff", accent_soft=mix(surface, accent, 0.12),
        **_semantic(surface, 0.12, success="#248a3d", warning="#b25000",
                    danger="#d70015", info="#0071a4"),
        **_TOGGLE,
        scrollbar="#c7c7cc", scrollbar_hover="#a0a0a5",
        watermark=mix(window, text, 0.22),
    )


def neon(accent: str) -> ThemeTokens:
    """The Neon theme around *accent*, one of themes.NEON_COLORS."""
    window, surface, text = "#0a0a0f", "#101017", "#e0e0e0"
    return ThemeTokens(
        name="Neon", is_dark=True,
        window=window, surface=surface,
        control="#14141d", field="#111118", field_focus=mix("#111118", accent, 0.12),
        hover="#1c1c28", pressed="#242434", row_hover=mix(surface, accent, 0.07),
        border=mix(window, accent, 0.28), border_strong=mix(window, accent, 0.42),
        text=text, text_muted="#9a9ab0", text_faint="#5a5a75",
        accent=accent, accent_hover=mix(accent, "#ffffff", 0.2),
        accent_pressed=mix(accent, "#000000", 0.2),
        on_accent=readable_on(accent, dark=window),
        accent_soft=mix(surface, accent, 0.18),
        **_semantic(surface, 0.16, success="#3dff8f", warning="#ffb020",
                    danger="#ff3b5c", info="#00e5ff"),
        **_TOGGLE,
        scrollbar=mix(window, accent, 0.35), scrollbar_hover=accent,
        watermark=mix(window, text, 0.22),
    )
