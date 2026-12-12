"""The one application stylesheet, built from a theme's tokens.

Widgets do not carry stylesheets of their own.  They say what they *are* with
a dynamic property, and this sheet decides how that looks:

* ``QPushButton[variant=…]`` - ``primary`` (the main action of a view),
  ``ghost`` (quiet, toolbar-like), ``danger``, ``success`` (the update button),
  ``solid-success`` (the shutdown warning's cancel button), ``pill`` with a
  ``kind`` (the footer's failure badge), ``toggle`` / ``toggle-bare`` (the
  ON/OFF switches in Settings), ``icon`` (a bare glyph button) and
  ``toast-action``;
* ``QLabel[role=…]`` - ``display``, ``title``, ``subtitle``, ``section``,
  ``muted``, ``caption``, ``small``, ``error``, ``warning``, ``countdown``,
  ``watermark``;  ``QLabel[pill=…]`` - a small rounded status badge
  (``neutral``, ``danger``, ``warning``, ``success``, ``info``);
* ``QFrame[card="true"]`` - a raised panel;  ``QLineEdit[state="error"]``;
  ``QLineEdit[variant="large"]`` (not "size": that name is taken by QWidget's
  own ``size`` property, which a dynamic property cannot shadow).

ui.style_utils sets these properties (and re-polishes when one changes later).
"""

from ui import tokens as tk
from ui.tokens import ThemeTokens, mix

_TEMPLATE = """\
/* ---------------------------------------------------------------- base */
QToolTip {{
    color: {text};
    background-color: {surface};
    border: 1px solid {border_strong};
    padding: 5px 8px;
}}

/* ----------------------------------------------------------- text roles */
QLabel[role="display"] {{ font-size: {f_display}px; font-weight: 700; }}
QLabel[role="title"] {{ font-size: {f_title}px; font-weight: 600; }}
QLabel[role="subtitle"] {{ font-size: {f_subtitle}px; font-weight: 600; }}
QLabel[role="section"] {{ font-size: {f_small}px; font-weight: 600; color: {text_muted}; }}
QLabel[role="muted"] {{ color: {text_muted}; }}
QLabel[role="caption"] {{ color: {text_muted}; font-size: {f_caption}px; }}
QLabel[role="small"] {{ font-size: {f_caption}px; }}
QLabel[role="error"] {{ color: {danger}; font-size: {f_small}px; }}
QLabel[role="warning"] {{ color: {warning}; font-size: {f_caption}px; }}
QLabel[role="countdown"] {{ color: {warning}; font-size: {f_title}px; font-weight: 600; }}
QLabel[role="watermark"] {{ color: {watermark}; font-size: {f_large}px; font-weight: 600; }}

{pills}

/* --------------------------------------------------------------- cards */
QFrame[card="true"] {{
    background-color: {surface};
    border: 1px solid {border};
    border-radius: {r_l}px;
}}
QFrame#cardDivider, QFrame#divider {{ background-color: {border}; border: none; }}

/* ------------------------------------------------------------- buttons */
QPushButton {{
    background-color: {control};
    color: {text};
    border: 1px solid {border_strong};
    border-radius: {r_m}px;
    padding: 5px 14px;
}}
QPushButton:hover {{ background-color: {hover}; }}
QPushButton:pressed {{ background-color: {pressed}; }}
QPushButton:focus {{ border-color: {focus_ring}; }}
QPushButton:disabled {{
    color: {text_faint};
    background-color: {control_disabled};
    border-color: {border};
}}

QPushButton[variant="primary"] {{
    background-color: {accent};
    color: {on_accent};
    border: 1px solid {accent};
    font-weight: 600;
    padding: 5px 18px;
}}
QPushButton[variant="primary"]:hover {{ background-color: {accent_hover}; border-color: {accent_hover}; }}
QPushButton[variant="primary"]:pressed {{ background-color: {accent_pressed}; border-color: {accent_pressed}; }}
QPushButton[variant="primary"]:focus {{ border-color: {text}; }}
QPushButton[variant="primary"]:disabled {{
    background-color: {accent_disabled};
    border-color: {accent_disabled};
    color: {text_faint};
}}

QPushButton[variant="ghost"] {{
    background-color: transparent;
    border: 1px solid transparent;
    color: {text_muted};
}}
QPushButton[variant="ghost"]:hover {{ background-color: {hover}; color: {text}; }}
QPushButton[variant="ghost"]:pressed {{ background-color: {pressed}; }}
QPushButton[variant="ghost"]:focus {{ border-color: {focus_ring}; }}
QPushButton[variant="ghost"]:disabled {{ color: {text_faint}; background-color: transparent; }}

QPushButton[variant="danger"] {{
    background-color: transparent;
    color: {danger};
    border: 1px solid {danger_border};
}}
QPushButton[variant="danger"]:hover {{ background-color: {danger_soft}; }}
QPushButton[variant="danger"]:pressed {{ background-color: {danger_pressed}; }}

QPushButton[variant="success"] {{
    background-color: {success_soft};
    color: {success};
    border: 1px solid {success_border};
    font-weight: 600;
    padding: 5px 12px;
}}
QPushButton[variant="success"]:hover {{ background-color: {success_hover}; }}
QPushButton[variant="success"]:disabled {{
    color: {text_faint};
    background-color: {control_disabled};
    border-color: {border};
}}

QPushButton[variant="solid-success"] {{
    background-color: {toggle_on};
    color: #ffffff;
    border: 1px solid {toggle_on_border};
    font-size: {f_body}px;
    font-weight: 600;
    padding: 6px 18px;
}}
QPushButton[variant="solid-success"]:hover {{ background-color: {toggle_on_hover}; }}

/* Qt draws square corners when two radii add up to more than the height:
   min-height keeps every pill at least 2 x its radius tall. */
QPushButton[variant="pill"] {{
    border-radius: 9px;
    padding: 1px 10px;
    min-height: 16px;
    font-size: {f_caption}px;
    font-weight: 600;
}}
QPushButton[variant="pill"][kind="danger"] {{
    background-color: {danger};
    color: {on_danger};
    border: 1px solid {danger};
}}
QPushButton[variant="pill"][kind="danger"]:hover {{ background-color: {danger_hover}; border-color: {danger_hover}; }}

QPushButton[variant="toggle"], QPushButton[variant="toggle-bare"] {{
    background-color: {control};
    color: {text};
    border: 1px solid {border_strong};
    border-radius: {r_s}px;
}}
QPushButton[variant="toggle"] {{ padding: 6px 16px; text-align: left; }}
QPushButton[variant="toggle-bare"] {{ padding: 6px 4px; text-align: center; }}
QPushButton[variant="toggle"]:hover, QPushButton[variant="toggle-bare"]:hover {{
    border: 1px solid {accent};
}}
QPushButton[variant="toggle"]:checked, QPushButton[variant="toggle-bare"]:checked {{
    background-color: {toggle_on};
    color: #ffffff;
    border: 1px solid {toggle_on_border};
}}
QPushButton[variant="toggle"]:checked:hover, QPushButton[variant="toggle-bare"]:checked:hover {{
    background-color: {toggle_on_hover};
}}

QPushButton[variant="icon"] {{
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: {r_s}px;
    padding: 2px;
}}
QPushButton[variant="icon"]:hover {{ background-color: {hover}; }}
QPushButton[variant="icon"]:pressed {{ background-color: {pressed}; }}

QPushButton[variant="toast-action"] {{
    background-color: transparent;
    border: 1px solid transparent;
    color: {accent};
    font-weight: 600;
    padding: 3px 8px;
}}
QPushButton[variant="toast-action"]:hover {{ background-color: {accent_soft}; }}

QToolButton[variant="disclosure"] {{
    background-color: transparent;
    border: none;
    color: {text_muted};
    padding: 4px 2px;
    font-weight: 600;
}}
QToolButton[variant="disclosure"]:hover {{ color: {text}; }}

/* -------------------------------------------------------------- fields */
QLineEdit, QSpinBox, QComboBox, QPlainTextEdit {{
    background-color: {field};
    color: {text};
    border: 1px solid {border_strong};
    border-radius: {r_m}px;
    padding: 4px 8px;
    selection-background-color: {accent};
    selection-color: {on_accent};
}}
QLineEdit:hover, QSpinBox:hover, QComboBox:hover {{ border-color: {border_hover}; }}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QPlainTextEdit:focus {{
    border-color: {accent};
    background-color: {field_focus};
}}
QLineEdit:disabled, QSpinBox:disabled, QComboBox:disabled {{
    color: {text_faint};
    background-color: {field_disabled};
    border-color: {border};
}}
QLineEdit[state="error"], QLineEdit[state="error"]:focus {{ border-color: {danger}; }}
QLineEdit[variant="large"] {{ padding: 7px 12px; font-size: {f_large}px; }}
QPlainTextEdit[role="code"] {{
    font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
    font-size: {f_small}px;
    padding: 6px;
}}

QComboBox::drop-down {{ border: none; width: 20px; }}
QComboBox QAbstractItemView {{
    background-color: {field};
    color: {text};
    border: 1px solid {border_strong};
    outline: none;
    selection-background-color: {accent_soft};
    selection-color: {text};
}}
QListView#searchCompleterPopup {{
    background-color: {field};
    color: {text};
    border: 1px solid {border_strong};
    padding: 4px;
    outline: none;
    selection-background-color: {accent_soft};
    selection-color: {text};
}}

/* The Settings steppers: a borderless spin box inside a framed box. */
QFrame#stepperBox {{
    background-color: {field};
    border: 1px solid {border_strong};
    border-radius: {r_s}px;
}}
QSpinBox[embedded="true"], QSpinBox[embedded="true"]:focus, QSpinBox[embedded="true"]:hover {{
    border: none;
    background: transparent;
    padding: 2px 0 2px 4px;
}}

/* ---------------------------------------------------------------- tabs */
QTabWidget::pane {{
    background-color: {surface};
    border: 1px solid {border};
    border-radius: {r_l}px;
    top: -1px;
}}
QTabBar::tab {{
    background: transparent;
    color: {text_muted};
    padding: 7px 14px;
    border: none;
    border-bottom: 2px solid transparent;
    margin-right: 2px;
}}
QTabBar::tab:selected {{ color: {accent}; border-bottom: 2px solid {accent}; }}
QTabBar::tab:hover:!selected {{ color: {text}; border-bottom: 2px solid {border_strong}; }}

/* --------------------------------------------------------- scroll bars */
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {scrollbar}; border-radius: 3px; min-height: 28px; }}
QScrollBar::handle:horizontal {{ background: {scrollbar}; border-radius: 3px; min-width: 28px; }}
QScrollBar::handle:hover {{ background: {scrollbar_hover}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; border: none; background: none; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}

QScrollArea[transparent="true"],
QScrollArea[transparent="true"] > QWidget,
QScrollArea[transparent="true"] > QWidget > QWidget {{
    background: transparent;
    border: none;
}}

/* --------------------------------------------------------------- lists */
QListView[flat="true"] {{ background: transparent; border: none; outline: none; }}

/* --------------------------------------------------------------- menus */
QMenu {{
    background-color: {surface};
    color: {text};
    border: 1px solid {border_strong};
    padding: 4px;
}}
QMenu::item {{ padding: 6px 22px 6px 10px; border-radius: {r_s}px; background: transparent; }}
QMenu::item:selected {{ background-color: {accent_soft}; color: {text}; }}
QMenu::item:disabled {{ color: {text_faint}; }}
QMenu::separator {{ height: 1px; background: {border}; margin: 4px 6px; }}
QMenu::icon {{ padding-left: 8px; }}

QSplitter::handle {{ background: transparent; }}
QSplitter::handle:hover {{ background: {border}; }}

/* ----------------------------------------------------------- feedback */
QStatusBar#statusFooter {{
    background-color: {window};
    border-top: 1px solid {border};
}}
QStatusBar#statusFooter::item {{ border: none; }}

QFrame#toast {{
    background-color: {surface};
    border: 1px solid {border_strong};
    border-radius: {r_l}px;
}}
QLabel#toastTitle {{ font-weight: 600; }}
QLabel#toastMessage {{ color: {text_muted}; }}

QFrame#banner {{ border-radius: {r_m}px; border: 1px solid {border_strong}; background-color: {surface}; }}
QFrame#banner[kind="error"] {{ background-color: {danger_soft}; border-color: {danger_border}; }}
QFrame#banner[kind="warning"] {{ background-color: {warning_soft}; border-color: {warning_border}; }}
QFrame#banner[kind="success"] {{ background-color: {success_soft}; border-color: {success_border}; }}
QFrame#banner[kind="info"] {{ background-color: {info_soft}; border-color: {info_border}; }}
"""


_PILL_RULE = (
    'QLabel[pill="{kind}"] {{ background-color: {background}; color: {color};'
    ' border-radius: 9px; padding: 1px 8px; min-height: 16px; font-size: {size}px;'
    ' font-weight: 600; }}'
)


def _pills(t: ThemeTokens) -> str:
    """One complete rule per pill kind.

    Written out in full rather than sharing a bare ``QLabel[pill]`` rule:
    Qt's support for attribute-presence selectors is not something to lean on.
    """
    kinds = {
        "neutral": (t.control, t.text_muted),
        "danger": (t.danger_soft, t.danger),
        "warning": (t.warning_soft, t.warning),
        "success": (t.success_soft, t.success),
        "info": (t.info_soft, t.info),
    }
    return "\n".join(
        _PILL_RULE.format(kind=kind, background=background, color=color, size=tk.FONT_CAPTION)
        for kind, (background, color) in kinds.items()
    )


def build(t: ThemeTokens) -> str:
    """The application stylesheet for theme *t*."""
    values = {name: getattr(t, name) for name in t.__dataclass_fields__}
    values.update(
        pills=_pills(t),
        # Derived shades, so the template stays free of colour arithmetic.
        focus_ring=mix(t.border_strong, t.accent, 0.6),
        control_disabled=mix(t.control, t.window, 0.5),
        field_disabled=mix(t.field, t.window, 0.5),
        accent_disabled=mix(t.accent, t.window, 0.6),
        border_hover=mix(t.border_strong, t.text, 0.25),
        danger_border=mix(t.surface, t.danger, 0.45),
        danger_pressed=mix(t.surface, t.danger, 0.28),
        danger_hover=mix(t.danger, "#ffffff" if t.is_dark else "#000000", 0.12),
        warning_border=mix(t.surface, t.warning, 0.45),
        success_border=mix(t.surface, t.success, 0.45),
        success_hover=mix(t.surface, t.success, 0.26),
        info_border=mix(t.surface, t.info, 0.45),
        f_caption=tk.FONT_CAPTION, f_small=tk.FONT_SMALL, f_body=tk.FONT_BODY,
        f_large=tk.FONT_LARGE, f_subtitle=tk.FONT_SUBTITLE, f_title=tk.FONT_TITLE,
        f_display=tk.FONT_DISPLAY,
        r_s=tk.RADIUS_S, r_m=tk.RADIUS_M, r_l=tk.RADIUS_L,
    )
    return _TEMPLATE.format(**values)
