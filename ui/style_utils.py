"""Setting the dynamic properties the application stylesheet styles by.

A widget says what it is - ``role="caption"``, ``variant="primary"`` - and
ui/stylesheet.py decides how that looks.  Qt only re-reads a stylesheet rule
when the widget is polished again, so a property that changes after the widget
is on screen (the search box turning red, a banner switching kind) needs the
unpolish/polish these helpers do.
"""

from PySide6 import QtWidgets


def set_property(widget: QtWidgets.QWidget, name: str, value) -> QtWidgets.QWidget:
    """Set dynamic property *name* and restyle *widget* if it changed."""
    if widget.property(name) == value:
        return widget
    widget.setProperty(name, value)
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)
    # A new font size changes the size hint; let the layout know.
    widget.updateGeometry()
    widget.update()
    return widget


def set_role(label: QtWidgets.QWidget, role: str) -> QtWidgets.QWidget:
    """Text role of a label: title, subtitle, muted, caption, error, …"""
    return set_property(label, "role", role)


def set_variant(button: QtWidgets.QWidget, variant: str, kind: str | None = None) -> QtWidgets.QWidget:
    """Button style: primary, ghost, danger, success, pill, toggle, …"""
    if kind is not None:
        button.setProperty("kind", kind)
    return set_property(button, "variant", variant)


def set_state(widget: QtWidgets.QWidget, state: str | None) -> QtWidgets.QWidget:
    """Validation state of a field: ``"error"`` or None for normal."""
    return set_property(widget, "state", state or "")


def set_kind(widget: QtWidgets.QWidget, kind: str) -> QtWidgets.QWidget:
    """Meaning of a banner or pill button: info, success, warning, error/danger."""
    return set_property(widget, "kind", kind)


def set_pill(label: QtWidgets.QLabel, kind: str) -> QtWidgets.QLabel:
    """Show *label* as a small rounded badge: neutral, danger, warning, success, info."""
    return set_property(label, "pill", kind)


def make_card(frame: QtWidgets.QFrame) -> QtWidgets.QFrame:
    """Show *frame* as a raised card (surface colour, subtle border, round corners)."""
    return set_property(frame, "card", True)


def make_divider() -> QtWidgets.QFrame:
    """A 1 px horizontal line in the theme's border colour.

    Instead of QFrame.HLine, which Fusion draws in the palette's light and
    dark shades - a bright white line on the dark themes.
    """
    line = QtWidgets.QFrame()
    line.setObjectName("divider")
    line.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
    line.setFixedHeight(1)
    return line


def make_transparent_scroll(area: QtWidgets.QScrollArea) -> QtWidgets.QScrollArea:
    """A frameless scroll area whose background is whatever sits behind it."""
    area.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
    area.viewport().setAutoFillBackground(False)
    return set_property(area, "transparent", True)
