"""reanime.cz - series pages and downloading.

reanime.cz is an English site despite its domain: Japanese audio with subtitles,
plus English dubs.  Its pages are built from plain JSON endpoints, which are
asked directly - no browser is needed anywhere:

    /api/v1/anime/<slug>             the entry: ids, titles, season numbers, relations
    /api/v1/anime/<slug>/episodes    its episodes, paginated
    /api/flix/<anilist>/<episode>    the episode's servers (flixcloud.cc embeds)

Like AniList, which its catalogue is built from, the site lists every season of
a show as an entry of its own.  This page puts them back together: opening any
season follows the entry's prequel/sequel links and keeps the entries that share
its TMDB show id, numbered by their TVDB season ("Attack on Titan Season 3 Part
2" is season 3).  The season that was opened is preselected, so the default
download is still just what was clicked.

Every server of an episode points at the same flixcloud.cc video, so the
language decides which audio and subtitle tracks are taken from it rather than
which file is fetched - see ``downloaders/Flixcloud.py``.
"""

import asyncio
import json
import threading
from urllib.parse import parse_qs, urlencode, urlsplit

import aiohttp
from PySide6 import QtWidgets, QtCore

import session_log
import site_mirrors
from downloaders import Flixcloud, common
from i18n import tr
from ui.style_utils import set_role

# The hostname this page handles (without www.)
HOSTNAME = "reanime.cz"
SITE = f"https://{HOSTNAME}"

# Every episode plays from flixcloud.cc.
# settings_manager.get_enabled_providers(settings_state, SUPPORTED_PROVIDERS)
# returns the intersection with the global list in user-configured priority order.
SUPPORTED_PROVIDERS = ["Flixcloud"]

# Languages this site actually supports, using the global display names as keys.
# The sub languages are soft subtitle tracks inside the video, so which of them
# an episode has varies; get_provider_url() checks before offering one.
SUPPORTED_LANGUAGES = [
    "English Dub",
    "Japanese · English Sub",
    "Japanese · Portuguese (Brazil) Sub",
    "Japanese · Spanish Sub",
    "Japanese · Spanish (Latin America) Sub",
    "Japanese · German Sub",
    "Japanese · French Sub",
    "Japanese · Indonesian Sub",
    "Japanese · Thai Sub",
    "Japanese · Vietnamese Sub",
]

# Maps global language display names to the site-internal identifiers, in the
# same form anikototv and animepahe use: ``"dub"``, or ``"sub:<code>"`` with a
# key of downloaders/Vidstream.py's SUBTITLE_LANGUAGES.
LANGUAGE_CODES: dict[str, str] = {
    "English Dub": "dub",
    "Japanese · English Sub": "sub:eng",
    "Japanese · Portuguese (Brazil) Sub": "sub:por-br",
    "Japanese · Spanish Sub": "sub:spa",
    "Japanese · Spanish (Latin America) Sub": "sub:spa-la",
    "Japanese · German Sub": "sub:deu",
    "Japanese · French Sub": "sub:fra",
    "Japanese · Indonesian Sub": "sub:ind",
    "Japanese · Thai Sub": "sub:tha",
    "Japanese · Vietnamese Sub": "sub:vie",
}

_API_HEADERS = {**common.HEADERS, "Accept": "application/json"}

# Season grouping walks these links only; the others (side stories, spin-offs,
# characters' cameos) lead to different shows.
_RELATION_TYPES = {"PREQUEL", "SEQUEL"}
# Catalogue entries that are not watchable shows at all.
_SKIP_FORMATS = {"MUSIC", "CM", "PV"}
# Upper bound on the entries looked at for one series, so a sprawling franchise
# costs a bounded number of requests.  The walk is breadth-first, so the seasons
# nearest the one that was opened are always among them.
_MAX_RELATED = 30
# Episodes asked for per request.
_EPISODE_PAGE = 500

# Entry metadata by slug, and episode servers by (slug, episode).  The download
# worker asks get_provider_url() once per language × quality combination for
# the same episode, so both are remembered rather than re-requested.
_meta_cache: dict[str, dict] = {}
_servers_cache: dict[tuple[str, str], list[dict]] = {}
_cache_lock = threading.Lock()


# ------------------------------------------------------------------
# URLs and entry fields
# ------------------------------------------------------------------

def slug_from_url(url: str) -> str:
    """The entry slug of an ``/anime/<slug>`` or ``/watch/<slug>?ep=N`` link."""
    segments = [s for s in urlsplit(url or "").path.split("/") if s]
    if len(segments) >= 2 and segments[0] in ("anime", "watch"):
        return segments[1]
    return ""


def episode_from_url(url: str) -> str:
    """The ``ep`` number of a watch link, as written; "" when there is none."""
    values = parse_qs(urlsplit(url or "").query).get("ep")
    return values[0].strip() if values else ""


def series_url(slug: str) -> str:
    return f"{SITE}/anime/{slug}"


def episode_url(slug: str, number: "int | float") -> str:
    """The watch link of one episode - the form the site itself links to."""
    return f"{SITE}/watch/{slug}?ep={number}"


def entry_title(entry: dict) -> str:
    """An entry's display title: English, else romaji - what the site shows."""
    title = entry.get("title") if isinstance(entry.get("title"), dict) else {}
    for key in ("english", "romaji", "user_preferred", "native"):
        value = title.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def _series_name_from_slug(slug: str) -> str:
    """Fallback series name, used only until the entry itself has been read.

    reanime slugs are the title followed by a six-character id
    (``frieren-beyond-journey-s-end-yw2a3j``); the id is dropped and the rest
    title-cased.
    """
    head, sep, tail = slug.rpartition("-")
    if sep and head and len(tail) == 6 and tail.isalnum():
        slug = head
    slug = slug.replace("-", " ").strip()
    return slug.title() if slug else "Unknown Series"


def _season_number(entry: dict) -> int:
    """The entry's season on TVDB (else TMDB); 0 for specials or unknown."""
    seasons = entry.get("external_seasons") if isinstance(entry.get("external_seasons"), dict) else {}
    for key in ("tvdb", "tmdb"):
        value = seasons.get(key)
        if isinstance(value, int) and value > 0:
            return value
    return 0


def _start_key(entry: dict) -> tuple:
    """Sort key for when an entry started airing; unknown dates go last."""
    start = entry.get("start_date") if isinstance(entry.get("start_date"), dict) else {}
    year = start.get("year") or entry.get("season_year") or 9999
    return year, start.get("month") or 13, start.get("day") or 32


def _format(entry: dict) -> str:
    return str(entry.get("format") or "").upper()


def _has_episodes(entry: dict) -> bool:
    return bool(entry.get("subbed") or entry.get("dubbed"))


def _episode_number(value) -> "int | float | None":
    """An episode number as the worker wants it: int when whole, else float."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number < 0 or number != number:  # negative or NaN
        return None
    return int(number) if number.is_integer() else number


# ------------------------------------------------------------------
# Season grouping
# ------------------------------------------------------------------

async def _fetch_json(session, url: str) -> dict | None:
    # Through site_mirrors, so reanime.to answers if reanime.cz does not.
    text = await site_mirrors.fetch_text(
        session, url, timeout=aiohttp.ClientTimeout(total=30)
    )
    try:
        data = json.loads(text)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


async def _entry(session, slug: str) -> dict | None:
    """The metadata of one entry, or None when the site doesn't know it."""
    data = await _fetch_json(session, f"{SITE}/api/v1/anime/{slug}")
    if not (isinstance(data, dict) and data.get("anime_id")):
        return None
    with _cache_lock:
        _meta_cache[slug] = data
    return data


async def _related_entries(session, opened: dict) -> list[dict]:
    """Every entry reachable from *opened* over prequel/sequel links.

    The links themselves are taken loosely - entries list themselves as their
    own sequel, and a film can sit between two seasons - so the walk passes
    through anything it reaches and the caller decides what belongs.
    """
    visited = {opened["anime_id"]}
    found = [opened]
    frontier = [opened]
    while frontier and len(visited) < _MAX_RELATED:
        slugs: list[str] = []
        for entry in frontier:
            for relation in entry.get("relations") or []:
                if not isinstance(relation, dict):
                    continue
                slug = relation.get("anime_id")
                if (relation.get("relation_type") in _RELATION_TYPES
                        and _format(relation) not in _SKIP_FORMATS
                        and isinstance(slug, str) and slug
                        and slug not in visited and slug not in slugs):
                    slugs.append(slug)
        slugs = slugs[:_MAX_RELATED - len(visited)]
        if not slugs:
            break
        visited.update(slugs)
        entries = await asyncio.gather(*(_entry(session, s) for s in slugs),
                                       return_exceptions=True)
        frontier = [e for e in entries if isinstance(e, dict)]
        found.extend(frontier)
    return found


async def _season_members(session, opened: dict) -> list[dict]:
    """The entries that make up the series *opened* belongs to, oldest first.

    Grouped by TMDB show id: AniList's relation data alone also joins spin-offs
    and recaps, while TMDB files a show's seasons under one id.  A film is never
    grouped - its id is a film id, a different numbering altogether.
    """
    tmdb_id = opened.get("themoviedb_id")
    if not (isinstance(tmdb_id, int) and tmdb_id > 0) or _format(opened) == "MOVIE":
        return [opened]

    members = [
        entry for entry in await _related_entries(session, opened)
        if entry is opened or (
            entry.get("themoviedb_id") == tmdb_id
            and _format(entry) != "MOVIE"
            and _has_episodes(entry)
        )
    ]
    return sorted(members, key=_start_key)


def _season_labels(members: list[dict]) -> list[str]:
    """One label per member, in order.

    "Season N" from the TVDB season; a second entry of the same season - the
    second cour of a split season - is "Season N Part 2", and so on.  Each
    label is its own folder, and download_worker reads the season number from
    "Season N" at the start, so both halves are filed as season N without their
    episode numbers colliding.  An entry with no season number (an OVA or
    special) is labelled with its own title, which the worker files as S00.
    """
    if len(members) == 1:
        number = _season_number(members[0])
        return [f"Season {number}" if number > 0 else "Season 1"]

    labels: list[str] = []
    parts: dict[int, int] = {}
    for entry in members:
        number = _season_number(entry)
        if number <= 0:
            labels.append(entry_title(entry) or "Specials")
            continue
        parts[number] = parts.get(number, 0) + 1
        labels.append(f"Season {number}" if parts[number] == 1
                      else f"Season {number} Part {parts[number]}")
    return labels


def _series_name(members: list[dict], opened: dict) -> str:
    """The name of the series: its first season's title, where there is one."""
    numbered = [m for m in members if _season_number(m) > 0]
    anchor = (min(numbered, key=lambda m: (_season_number(m), _start_key(m)))
              if numbered else opened)
    return entry_title(anchor) or entry_title(opened)


async def _episodes(session, slug: str) -> list[tuple]:
    """``[(ep_num, title, episode_url), ...]`` for one entry, in episode order.

    Only episodes that can be played - with a sub or a dub - are listed; the
    site keeps announced, unaired ones in the same list.
    """
    episodes: dict = {}
    offset = 0
    try:
        while True:
            data = await _fetch_json(
                session,
                f"{SITE}/api/v1/anime/{slug}/episodes?"
                + urlencode({"limit": _EPISODE_PAGE, "offset": offset}),
            )
            items = data.get("data") if isinstance(data, dict) else None
            if not isinstance(items, list) or not items:
                break
            for item in items:
                if not isinstance(item, dict) or item.get("playable") is False:
                    continue
                if not (item.get("subbed") or item.get("dubbed")):
                    continue
                number = _episode_number(item.get("episode_number", item.get("number")))
                if number is None or number in episodes:
                    continue
                title = str(item.get("title") or "").strip()
                episodes[number] = (number, title or f"Episode {number}",
                                    episode_url(slug, number))
            offset += len(items)
            total = data.get("total")
            if not isinstance(total, int) or offset >= total:
                break
    except Exception as exc:
        print(f"[reanime] episode list failed for {slug}: {exc}")
    return [episodes[n] for n in sorted(episodes)]


async def get_seasons(url: str) -> tuple[list[tuple[str, list]], str, int]:
    """Fetch every season of the series *url* belongs to, with its episodes.

    Returns ``([(season_label, [(ep_num, title, episode_url), ...]), ...],
    series_name, opened_index)``, seasons oldest first.  *opened_index* is the
    position of the season *url* names, or -1 when that one has no playable
    episodes (yet).

    Intended to be called from a background thread (e.g. _SeasonFetcher).
    """
    slug = slug_from_url(url)
    if not slug:
        raise ValueError("not a reanime.cz anime link")

    async with aiohttp.ClientSession(headers=_API_HEADERS) as session:
        opened = await _entry(session, slug)
        if opened is None:
            raise ValueError(f"reanime.cz has no anime {slug!r}")
        members = await _season_members(session, opened)
        labels = _season_labels(members)
        episode_lists = await asyncio.gather(
            *(_episodes(session, entry["anime_id"]) for entry in members)
        )

    seasons: list[tuple[str, list]] = []
    opened_index = -1
    for entry, label, episodes in zip(members, labels, episode_lists):
        # A season with nothing playable is left out rather than shown as a
        # pickable range with nothing in it.
        if not episodes:
            continue
        if entry is opened:
            opened_index = len(seasons)
        seasons.append((label, episodes))
    return seasons, _series_name(members, opened), opened_index


# ------------------------------------------------------------------
# URL converter  (episode page URL → flixcloud download URL)
# ------------------------------------------------------------------

def _get_json(url: str) -> dict | None:
    """GET *url* as JSON through site_mirrors; None unless it answers 200."""
    resp = site_mirrors.http_get(url, headers=_API_HEADERS, timeout=20)
    if resp.status_code != 200:
        return None
    data = resp.json()
    return data if isinstance(data, dict) else None


def _entry_sync(slug: str) -> dict | None:
    """Entry metadata for *slug* (cached; usually already read by the page)."""
    with _cache_lock:
        cached = _meta_cache.get(slug)
    if cached is not None:
        return cached
    data = _get_json(f"{SITE}/api/v1/anime/{slug}")
    if not (isinstance(data, dict) and data.get("anime_id")):
        return None
    with _cache_lock:
        _meta_cache[slug] = data
    return data


def _servers_url(entry: dict, number: str) -> str | None:
    """The episode-servers endpoint for one episode, built as the site does.

    The site keys it on the AniList id and adds the MAL id; an entry with no
    AniList id is looked up by its TMDB show and season instead.
    """
    anilist = entry.get("anilist_id") or 0
    mal = entry.get("mal_id") or 0
    tmdb = entry.get("themoviedb_id") or 0
    if not (anilist or mal or tmdb):
        return None
    params: dict = {}
    if mal:
        params["mal"] = mal
    if not anilist and tmdb:
        seasons = entry.get("external_seasons") if isinstance(entry.get("external_seasons"), dict) else {}
        season = seasons.get("tmdb")
        params["tmdb"] = tmdb
        params["season"] = 1 if season is None else season
    query = urlencode(params)
    return f"{SITE}/api/flix/{anilist}/{number}" + (f"?{query}" if query else "")


def _servers(slug: str, number: str) -> list[dict]:
    """The servers of one episode (cached once found)."""
    key = (slug, number)
    with _cache_lock:
        cached = _servers_cache.get(key)
    if cached is not None:
        return cached

    entry = _entry_sync(slug)
    url = _servers_url(entry, number) if entry else None
    data = _get_json(url) if url else None
    listed = data.get("servers") if data and data.get("success") else None
    servers = [s for s in listed or [] if isinstance(s, dict)]
    # Only a successful lookup is cached so a transient failure isn't
    # remembered for the rest of the session.
    if servers:
        with _cache_lock:
            _servers_cache[key] = servers
    return servers


def get_provider_url(episode_url: str, language_code: str, provider: str) -> str | None:
    """Resolve a reanime watch URL to the URL ``downloaders/Flixcloud.py`` takes.

    Finds the episode's flixcloud video among its servers for the requested
    track - ``"dub"`` or ``"sub:<code>"`` - and names the audio and subtitles
    to take from it.  Returns None when the episode has no such track: no dub
    servers (not dubbed yet), or no complete subtitle track in that language.

    Parameters
    ----------
    episode_url:
        Watch URL, e.g. ``https://reanime.cz/watch/one-piece-xamk74?ep=1100``.
    language_code:
        Site-internal language code from ``LANGUAGE_CODES``.
    provider:
        Provider display name from ``SUPPORTED_PROVIDERS``.
    """
    if provider != "Flixcloud":
        return None
    try:
        slug, number = slug_from_url(episode_url), episode_from_url(episode_url)
        if not (slug and number):
            return None

        track, _, subtitle = language_code.partition(":")
        wanted = ("dub", "s-dub") if track == "dub" else ("sub", "s-sub")
        access_id = None
        for server in _servers(slug, number):
            # Hard-subbed servers are the same video with subtitles burned in
            # by the player; the download is the clean file either way.
            if server.get("dataType") not in wanted or server.get("hardsub"):
                continue
            access_id = Flixcloud.access_id_from_link(server.get("dataLink"))
            if access_id:
                break
        if not access_id:
            return None

        if track == "dub":
            return Flixcloud.download_url(access_id, "eng")
        # Every sub language is checked, English included: a video without
        # that subtitle track would only be the raw Japanese.
        if not subtitle or not Flixcloud.subtitle_available(access_id, subtitle):
            return None
        return Flixcloud.download_url(access_id, "jpn", subtitle)

    except Exception as exc:
        print(f"[reanime] get_provider_url({episode_url!r}, {language_code!r}, {provider!r}): {exc}")
        return None


# ------------------------------------------------------------------
# Background worker
# ------------------------------------------------------------------

class _SeasonFetcher(QtCore.QThread):
    """Runs get_seasons() in a background thread and emits the result."""

    # ([(season_label, [(ep_num, title, url), ...]), ...], series_name, opened_index)
    data_ready = QtCore.Signal(list, str, int)
    error = QtCore.Signal(str)

    def __init__(self, url: str, parent=None):
        super().__init__(parent)
        self._url = url

    def run(self):
        try:
            seasons, series_name, opened_index = asyncio.run(get_seasons(self._url))
            self.data_ready.emit(seasons, series_name, opened_index)
        except Exception as exc:
            # The page only shows the message; the log keeps where it came from.
            session_log.note_exception(
                f"[{HOSTNAME}] the season list of {self._url} failed to load:")
            self.error.emit(str(exc))


# ------------------------------------------------------------------
# Content widget
# ------------------------------------------------------------------

class ReanimeContent(QtWidgets.QWidget):
    """Body widget for reanime.cz anime pages.

    Call load(url) whenever the user navigates here; it fires a background
    fetch and populates the season and episode combos when data arrives, with
    the season that was opened preselected.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        # [(season_label, [(ep_num, title, episode_url), ...]), ...], oldest
        # first.  A list rather than a dict, as on anikototv: it keeps the
        # order, and nothing guarantees two labels never coincide.
        self._seasons_data: list[tuple[str, list[tuple]]] = []
        self._fetcher: _SeasonFetcher | None = None
        # URL most recently loaded + the series name read from the site - used
        # as the top-level download folder in get_selected_urls().
        self._series_url: str = ""
        self._series_name: str = ""
        self._build()

    def _build(self):
        self.status_label = QtWidgets.QLabel()
        self.status_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        set_role(self.status_label, "caption")

        # "From:" / "To:" labels - identical width keeps the columns aligned
        from_label = QtWidgets.QLabel(tr("From:"))
        to_label = QtWidgets.QLabel(tr("To:"))
        # At least the 35px the English labels had, more when a translation
        # needs it.
        label_width = max(35, from_label.sizeHint().width(), to_label.sizeHint().width())
        from_label.setFixedWidth(label_width)
        to_label.setFixedWidth(label_width)

        # Wide enough for "Season 3 Part 2" and for the titles OVAs and
        # specials are labelled with.
        self.season_start = QtWidgets.QComboBox()
        self.season_start.setFixedWidth(190)
        self.season_end = QtWidgets.QComboBox()
        self.season_end.setFixedWidth(190)

        self.episode_start = QtWidgets.QComboBox()
        self.episode_start.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed,
        )
        self.episode_end = QtWidgets.QComboBox()
        self.episode_end.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed,
        )

        self.season_start.currentIndexChanged.connect(self._on_season_start_changed)
        self.season_end.currentIndexChanged.connect(self._on_season_end_changed)
        self.episode_start.currentIndexChanged.connect(self._on_episode_start_changed)
        self.episode_end.currentIndexChanged.connect(self._on_episode_end_changed)

        from_row = QtWidgets.QHBoxLayout()
        from_row.setSpacing(8)
        from_row.addWidget(from_label)
        from_row.addWidget(self.season_start)
        from_row.addWidget(self.episode_start)

        to_row = QtWidgets.QHBoxLayout()
        to_row.setSpacing(8)
        to_row.addWidget(to_label)
        to_row.addWidget(self.season_end)
        to_row.addWidget(self.episode_end)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)
        layout.addWidget(self.status_label)
        layout.addLayout(from_row)
        layout.addLayout(to_row)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def load(self, url: str) -> None:
        """Called by menu.py each time the user navigates to this page."""
        # Remember the URL and seed a provisional name from it so
        # get_selected_urls() always has something even before data arrives.
        self._series_url = url
        self._series_name = _series_name_from_slug(slug_from_url(url))

        if self._fetcher and self._fetcher.isRunning():
            # Abandon the previous fetch - its signal is disconnected so any
            # late result will be silently dropped.
            self._fetcher.data_ready.disconnect()
            self._fetcher.error.disconnect()

        self._clear_controls()
        self._set_controls_enabled(False)
        self.status_label.setText(tr("Fetching seasons…"))

        self._fetcher = _SeasonFetcher(url, self)
        self._fetcher.data_ready.connect(self._on_data_ready)
        self._fetcher.error.connect(self._on_error)
        # Built-in finished (after run() returns) deletes the thread so finished
        # or abandoned fetchers don't accumulate over a session.
        self._fetcher.finished.connect(self._cleanup_fetcher)
        self._fetcher.start()

    def get_selected_urls(self) -> list[tuple]:
        """Return (url, series_name, season_label, ep_num, title) for the range.

        Inclusive of both endpoints, oldest season first.  Every tuple shares
        the series name, so all the seasons of one series land in a single
        download folder with a sub-folder each.
        """
        if not self._seasons_data:
            return []

        series_name = self._series_name or _series_name_from_slug(slug_from_url(self._series_url))
        start_url = self.episode_start.currentData()
        end_url = self.episode_end.currentData()

        results: list[tuple] = []
        collecting = False
        for label, episodes in self._seasons_data:
            for ep_num, title, url in episodes:
                if url == start_url:
                    collecting = True
                if collecting:
                    results.append(
                        (url, series_name, label, ep_num, title or f"Episode {ep_num}")
                    )
                if collecting and url == end_url:
                    return results

        return results  # fallback - should not normally be reached

    def _cleanup_fetcher(self):
        """Delete a finished fetcher thread (built-in finished) so it doesn't leak.

        Clears the reference only when this is still the current fetcher, so an
        abandoned earlier fetch cleans itself up without disturbing a newer one.
        """
        fetcher = self.sender()
        if self._fetcher is fetcher:
            self._fetcher = None
        if fetcher is not None:
            fetcher.deleteLater()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _clear_controls(self):
        for cb in (self.season_start, self.episode_start,
                   self.season_end, self.episode_end):
            cb.blockSignals(True)
            cb.clear()
            cb.blockSignals(False)
        self._seasons_data = []

    def _set_controls_enabled(self, enabled: bool):
        for cb in (self.season_start, self.episode_start,
                   self.season_end, self.episode_end):
            cb.setEnabled(enabled)

    # ------------------------------------------------------------------
    # Range auto-correction
    # ------------------------------------------------------------------

    def _on_season_start_changed(self):
        self._populate_episodes(self.season_start, self.episode_start)
        if self.season_start.currentIndex() > self.season_end.currentIndex():
            self.season_end.blockSignals(True)
            self.season_end.setCurrentIndex(self.season_start.currentIndex())
            self.season_end.blockSignals(False)
            self._populate_episodes(self.season_end, self.episode_end)
            self.episode_end.setCurrentIndex(self.episode_end.count() - 1)

    def _on_season_end_changed(self):
        self._populate_episodes(self.season_end, self.episode_end)
        if self.season_end.currentIndex() < self.season_start.currentIndex():
            self.season_start.blockSignals(True)
            self.season_start.setCurrentIndex(self.season_end.currentIndex())
            self.season_start.blockSignals(False)
            self._populate_episodes(self.season_start, self.episode_start)
            self.episode_start.setCurrentIndex(0)
        elif (self.season_end.currentIndex() == self.season_start.currentIndex()
              and self.episode_end.currentIndex() < self.episode_start.currentIndex()):
            # Moving "To" back onto the "From" season restarts its episode list
            # at the first episode, which can fall before "From" - and a range
            # that runs backwards would queue everything after "From" instead.
            self.episode_end.blockSignals(True)
            self.episode_end.setCurrentIndex(self.episode_start.currentIndex())
            self.episode_end.blockSignals(False)

    def _on_episode_start_changed(self):
        if (self.season_start.currentIndex() == self.season_end.currentIndex()
                and self.episode_start.currentIndex() > self.episode_end.currentIndex()):
            self.episode_end.blockSignals(True)
            self.episode_end.setCurrentIndex(self.episode_start.currentIndex())
            self.episode_end.blockSignals(False)

    def _on_episode_end_changed(self):
        if (self.season_start.currentIndex() == self.season_end.currentIndex()
                and self.episode_end.currentIndex() < self.episode_start.currentIndex()):
            self.episode_start.blockSignals(True)
            self.episode_start.setCurrentIndex(self.episode_end.currentIndex())
            self.episode_start.blockSignals(False)

    # ------------------------------------------------------------------
    # Data arrival
    # ------------------------------------------------------------------

    def _on_data_ready(self, seasons: list, series_name: str, opened_index: int):
        self.status_label.clear()
        self._seasons_data = [(label, episodes) for label, episodes in seasons]
        if series_name:
            self._series_name = series_name

        if not self._seasons_data:
            self.status_label.setText(tr("No episodes found"))
            self._set_controls_enabled(False)
            return

        # The season is carried as its position in _seasons_data rather than by
        # its label.
        for cb in (self.season_start, self.season_end):
            cb.blockSignals(True)
            for position, (label, _episodes) in enumerate(self._seasons_data):
                cb.addItem(label, userData=position)
            cb.blockSignals(False)

        # The range starts out as the season that was opened - the search lists
        # every season on its own, so that is the one that was asked for.  With
        # nothing playable there (yet), the whole series is offered instead.
        if 0 <= opened_index < len(self._seasons_data):
            first = last = opened_index
        else:
            first, last = 0, len(self._seasons_data) - 1
        for cb, index in ((self.season_start, first), (self.season_end, last)):
            cb.blockSignals(True)
            cb.setCurrentIndex(index)
            cb.blockSignals(False)

        self._populate_episodes(self.season_start, self.episode_start)
        self._populate_episodes(self.season_end, self.episode_end)

        self.episode_start.setCurrentIndex(0)
        self.episode_end.setCurrentIndex(self.episode_end.count() - 1)
        self._set_controls_enabled(True)

    def _populate_episodes(
            self,
            season_cb: QtWidgets.QComboBox,
            episode_cb: QtWidgets.QComboBox,
    ):
        position = season_cb.currentData()
        episodes = (
            self._seasons_data[position][1]
            if isinstance(position, int) and 0 <= position < len(self._seasons_data)
            else []
        )
        episode_cb.blockSignals(True)
        episode_cb.clear()
        for ep_num, title, url in episodes:
            episode_cb.addItem(tr("Ep. {number} - {title}", number=ep_num, title=title), userData=url)
        episode_cb.blockSignals(False)

    def _on_error(self, msg: str):
        self.status_label.setText(tr("Error: {message}", message=msg))
        self._set_controls_enabled(False)


# ------------------------------------------------------------------
# Page entry point (consumed by menu.py)
# ------------------------------------------------------------------

def build_content() -> QtWidgets.QWidget:
    """Return the body widget shown below the shared title bar."""
    return ReanimeContent()
