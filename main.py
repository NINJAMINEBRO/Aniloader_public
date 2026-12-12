import sys

# First, before anything else is imported: from here on everything printed is
# also kept for bug reports (F12).  The site pages import SeleniumBase, which
# would otherwise take over the error hook the report relies on - see
# session_log.install().
import session_log
session_log.install()

from PySide6 import QtCore, QtWidgets  # noqa: E402 - after session_log on purpose
from menu import MyWidget as Menu  # noqa: E402
import updater  # noqa: E402


def _log_qt_message(mode, _context, message) -> None:
    """Qt's own warnings, printed so they reach the log like everything else."""
    print(f"[qt] {getattr(mode, 'name', mode)}: {message}", file=sys.stderr)


# Smallest the window may get - every page is laid out to work at this size -
# and the range its first size is picked from.
MIN_SIZE = (720, 520)
START_MIN = (800, 600)
START_MAX = (1100, 760)


def _place_window(window: QtWidgets.QWidget) -> None:
    """Size the window to the screen it opens on, and centre it there.

    About 70% of the screen, kept between a comfortable minimum and a size
    beyond which the lists only get emptier - and never larger than the
    screen itself, on a small laptop display.
    """
    window.setMinimumSize(*MIN_SIZE)
    screen = window.screen() or QtWidgets.QApplication.primaryScreen()
    if screen is None:
        window.resize(*START_MIN)
        return
    area = screen.availableGeometry()
    width = min(max(int(area.width() * 0.7), START_MIN[0]), START_MAX[0], area.width())
    height = min(max(int(area.height() * 0.7), START_MIN[1]), START_MAX[1], area.height())
    window.resize(max(width, MIN_SIZE[0]), max(height, MIN_SIZE[1]))
    frame = window.frameGeometry()
    frame.moveCenter(area.center())
    window.move(frame.topLeft())


if __name__ == '__main__':
    QtCore.qInstallMessageHandler(_log_qt_message)

    # If this launch came from an update, the build it replaced is still sat
    # next to us -s delete it now that nothing is running from it.
    updater.cleanup_previous_build()

    app = QtWidgets.QApplication([])

    widget = Menu()
    _place_window(widget)
    widget.show()

    exit_code = app.exec()
    # No Python handler while Qt tears itself down.
    QtCore.qInstallMessageHandler(None)
    session_log.mark_closing()
    sys.exit(exit_code)
