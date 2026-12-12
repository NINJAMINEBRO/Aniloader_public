"""Small text helpers shared by the download views."""

from datetime import datetime, timedelta

from PySide6 import QtCore

import i18n
from i18n import tr


def episode_heading(series: str, season: str, episode_code: str) -> str:
    """``Series · Season 1 E03`` - how a download row names its episode."""
    return f"{series} · {season} E{episode_code}"


def record_heading(record: dict) -> str:
    return episode_heading(record.get("series", "?"), record.get("season", "?"),
                           str(record.get("episode", "?")))


def when(iso_time: str) -> str:
    """A failure time as people say it: ``14:32``, ``Yesterday, 14:32``, ``9 Dec, 14:32``."""
    try:
        moment = datetime.fromisoformat(iso_time).astimezone()
    except (TypeError, ValueError):
        return str(iso_time or "")
    locale = i18n.qt_locale()
    clock = locale.toString(QtCore.QTime(moment.hour, moment.minute),
                            QtCore.QLocale.FormatType.ShortFormat)
    today = datetime.now().astimezone().date()
    if moment.date() == today:
        return clock
    if moment.date() == today - timedelta(days=1):
        return tr("Yesterday, {time}", time=clock)
    pattern = "d MMM" if moment.year == today.year else "d MMM yyyy"
    day = locale.toString(QtCore.QDate(moment.year, moment.month, moment.day), pattern)
    return f"{day}, {clock}"


def full_time(iso_time: str) -> str:
    """A failure time in full, for the details pane."""
    try:
        moment = datetime.fromisoformat(iso_time).astimezone()
    except (TypeError, ValueError):
        return str(iso_time or "")
    locale = i18n.qt_locale()
    day = locale.toString(QtCore.QDate(moment.year, moment.month, moment.day),
                          QtCore.QLocale.FormatType.LongFormat)
    clock = locale.toString(QtCore.QTime(moment.hour, moment.minute),
                            QtCore.QLocale.FormatType.ShortFormat)
    return f"{day}, {clock}"
