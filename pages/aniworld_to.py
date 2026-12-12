from PySide6 import QtWidgets, QtCore
from bs4 import BeautifulSoup
import aiohttp
import asyncio
import threading

import browser_fetch
import session_log
import site_mirrors
from i18n import tr
from ui.style_utils import set_role

# The hostname this page handles (without www.)
HOSTNAME = "aniworld.to"

# Providers this site actually supports.
SUPPORTED_PROVIDERS = ["VOE", "Vidmoly", "Doodstream", "Filemoon", "Vidoza", "SpeedFiles"]

# Languages this site actually supports.
SUPPORTED_LANGUAGES = ["German Dub", "Japanese · German Sub", "Japanese · English Sub"]

# Maps global language display names → aniworld ``data-language-id`` values.
# Every hoster button on an episode page carries the numeric id of its track:
#   1 = German Dub, 2 = Japanese with English subtitles,
#   3 = Japanese with German subtitles.
# The id is matched rather than the button's human-readable label
# ("Deutsch · Synchron"), which is wording the site is free to change.
LANGUAGE_CODES: dict[str, str] = {
    "German Dub":             "1",
    "Japanese · English Sub": "2",
    "Japanese · German Sub":  "3",
}

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# Series pages used to live under /anime/stream/<slug>; the redesign moved them
# to /anime/<slug>.  Links in the old shape still turn up - typed from memory,
# pasted from old bookmarks, or read from a title cache written before the
# change - so they are rewritten onto the new path rather than refused.
_OLD_SERIES_PATH = "/anime/stream/"
_SERIES_PATH = "/anime/"


def _modernise(url: str) -> str:
    """*url* with an old ``/anime/stream/`` path moved onto ``/anime/``."""
    return url.replace(_OLD_SERIES_PATH, _SERIES_PATH, 1)


# Per-process cache: episode URL -> parsed page, or None if it could not be had.
# get_provider_url is invoked once per (language, quality, provider) combination
# for the *same* episode page, and the page content is identical across all of
# them.  Caching means the page is fetched - and Cloudflare cleared - at most
# once per episode instead of for every lookup.
_page_cache: dict[str, BeautifulSoup | None] = {}
# Episodes whose available combinations have already been listed, so a run of
# unavailable combos reports the page's contents once instead of per attempt.
_reported: set[str] = set()
_page_lock = threading.Lock()


# ------------------------------------------------------------------
# Cloudflare-aware page fetching
# ------------------------------------------------------------------

def _fetch_episode_html(url: str) -> str:
    """Return the HTML of an episode page, transparently defeating Cloudflare.

    Fast path: a plain request through site_mirrors, so a backup domain answers
    when aniworld.to does not.  Only when every domain comes back refused - a
    Cloudflare challenge - or the request fails outright is the real-browser
    path tried.
    """
    try:
        response = site_mirrors.http_get(url, headers=_HEADERS)
        if not browser_fetch.looks_like_cloudflare(response.text, response.status_code):
            return response.text
    except Exception as exc:
        print(f"[aniworld] requests fetch failed for {url}: {exc}")

    print(f"[aniworld] Cloudflare detected, using browser fallback for {url}")
    return browser_fetch.fetch(url, "aniworld")


def _episode_page(episode_url: str) -> BeautifulSoup | None:
    """The parsed episode page, fetched once per episode.

    None means the page could not be fetched at all - reported here, so the
    caller can treat None purely as "no URL".
    """
    with _page_lock:
        if episode_url in _page_cache:
            return _page_cache[episode_url]

    html = _fetch_episode_html(episode_url)
    soup = BeautifulSoup(html, "lxml") if html else None
    if soup is None:
        print(f"[aniworld] could not load {episode_url}")

    with _page_lock:
        _page_cache[episode_url] = soup
    return soup


def _report_missing(episode_url: str, soup: BeautifulSoup,
                    language_code: str, provider: str) -> None:
    """Say what the episode *does* offer when the asked-for combination is absent.

    Without this, "not available" is indistinguishable from a page that could
    not be parsed at all.  Printed once per episode, since the worker asks about
    many combinations in a row.
    """
    with _page_lock:
        if episode_url in _reported:
            return
        _reported.add(episode_url)

    offered = sorted({
        f"{b.get('data-language-id')} ({b.get('data-language-label')}) / {b.get('data-provider-name')}"
        for b in soup.find_all("button")
        if b.get("data-language-id") and b.get("data-provider-name")
    })
    print(f"[aniworld] {episode_url} offers: {', '.join(offered) or 'nothing'} "
          f"(asked for {language_code} / {provider})")


# ------------------------------------------------------------------
# URL converter  (episode page URL → provider redirect URL)
# ------------------------------------------------------------------

def get_provider_url(episode_url: str, language_code: str, provider: str) -> str | None:
    """Resolve an aniworld episode page URL to a provider redirect URL.

    Each hoster on an episode page is a ``<button>`` carrying
    ``data-language-id``, ``data-provider-name`` and ``data-play-url``.  The
    button matching *language_code* and *provider* is looked up and its play
    URL - ``/r?t=…``, which redirects to the hoster - returned as an absolute
    URL on whichever of the site's domains is currently answering.

    Returns ``None`` when the language/provider combination is not available
    for this episode or when the page cannot be fetched.

    Parameters
    ----------
    episode_url:
        Full aniworld episode URL, e.g.
        ``https://aniworld.to/anime/<slug>/staffel-1/episode-1``.
    language_code:
        Site-internal language id from ``LANGUAGE_CODES``, e.g. ``"1"``.
    provider:
        Provider display name as it appears on the site, e.g. ``"VOE"``.
    """
    try:
        episode_url = _modernise(episode_url)
        soup = _episode_page(episode_url)
        if soup is None:
            return None  # unreachable - _episode_page reported it

        button = soup.find(
            "button",
            {"data-language-id": language_code, "data-provider-name": provider},
        )
        if not button:
            _report_missing(episode_url, soup, language_code, provider)
            return None  # language or provider not available for this episode
        href = button.get("data-play-url", "")
        if not href:
            return None
        # The provider downloader fetches this redirect itself, outside
        # site_mirrors' retry loop, so it is handed the domain currently known
        # to be up rather than the canonical one.
        return site_mirrors.live_url(site_mirrors.absolute(HOSTNAME, href))

    except Exception as exc:
        print(f"[aniworld] get_provider_url({episode_url!r}, {language_code!r}, {provider!r}): {exc}")
        return None


# ------------------------------------------------------------------
# Series-name extraction
# ------------------------------------------------------------------

def _series_name_from_url(series_url: str) -> str:
    """Derive a human-readable series name from an aniworld series/episode URL.

    aniworld URLs are shaped like
    ``https://aniworld.to/anime/<slug>/staffel-1/episode-1`` - the path
    segment right after ``anime/`` is the series slug.  The slug is turned into
    a tidy folder name (hyphens → spaces, title-cased).
    """
    try:
        slug = _modernise(series_url).split(_SERIES_PATH, 1)[1].split("/", 1)[0]
    except IndexError:
        slug = ""
    slug = slug.strip()
    if not slug:
        return "Unknown Series"
    return slug.replace("-", " ").title()


# ------------------------------------------------------------------
# Background worker
# ------------------------------------------------------------------

class _SeasonFetcher(QtCore.QThread):
    """Runs get_seasons() in a background thread and emits the result."""

    data_ready = QtCore.Signal(dict)
    error = QtCore.Signal(str)

    def __init__(self, url: str, parent=None):
        super().__init__(parent)
        self._url = url

    def run(self):
        try:
            self.data_ready.emit(asyncio.run(get_seasons(self._url)))
        except Exception as exc:
            # The page only shows the message; the log keeps where it came from.
            session_log.note_exception(
                f"[{HOSTNAME}] the season list of {self._url} failed to load:")
            self.error.emit(str(exc))


# ------------------------------------------------------------------
# Content widget
# ------------------------------------------------------------------

class AniWorldContent(QtWidgets.QWidget):
    """Body widget for aniworld.to series pages."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._seasons_data: dict[str, list[tuple]] = {}
        self._fetcher: _SeasonFetcher | None = None
        # Series page URL of the currently loaded series - used to derive the
        # top-level download folder name in get_selected_urls().
        self._series_url: str = ""
        self._build()

    def _build(self):
        self.status_label = QtWidgets.QLabel()
        self.status_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        set_role(self.status_label, "caption")

        from_label = QtWidgets.QLabel(tr("From:"))
        to_label = QtWidgets.QLabel(tr("To:"))
        # At least the 35px the English labels had, more when a translation
        # needs it.
        label_width = max(35, from_label.sizeHint().width(), to_label.sizeHint().width())
        from_label.setFixedWidth(label_width)
        to_label.setFixedWidth(label_width)

        self.season_start = QtWidgets.QComboBox()
        self.season_start.setFixedWidth(110)
        self.season_end = QtWidgets.QComboBox()
        self.season_end.setFixedWidth(110)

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
        # Remember the series URL so we can derive the download folder name.
        self._series_url = url

        if self._fetcher and self._fetcher.isRunning():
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

    def get_selected_urls(self) -> list[tuple]:
        """Return (url, series_name, season_label, ep_num_in_season, title).

        Inclusive of both endpoints, in natural season/episode order.  The
        series name is shared by every tuple and used as the top-level
        download folder.
        """
        if not self._seasons_data:
            return []

        series_name = _series_name_from_url(self._series_url)
        start_url = self.episode_start.currentData()
        end_url   = self.episode_end.currentData()

        results: list[tuple] = []
        collecting = False

        for season_key, episodes in self._seasons_data.items():
            label = _season_label(season_key)
            for ep_num, title, _overall, url in episodes:
                if url == start_url:
                    collecting = True
                if collecting:
                    results.append((url, series_name, label, ep_num, title))
                if collecting and url == end_url:
                    return results

        return results  # fallback - should not normally be reached

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _clear_controls(self):
        for cb in (self.season_start, self.episode_start,
                   self.season_end, self.episode_end):
            cb.blockSignals(True)
            cb.clear()
            cb.blockSignals(False)
        self._seasons_data = {}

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

    def _on_data_ready(self, raw: dict):
        self.status_label.clear()

        overall = 0
        for season_key in sorted(raw, key=_season_sort_key):
            is_movies = not season_key.split("_", 1)[1].isdigit()
            season_episodes = []
            for ep_key in sorted(raw[season_key], key=lambda k: int(k.split("_")[1])):
                ep_num = int(ep_key.split("_")[1])
                url, title = next(iter(raw[season_key][ep_key].items()))
                if not is_movies:
                    overall += 1
                season_episodes.append((ep_num, title, overall if not is_movies else None, url))
            self._seasons_data[season_key] = season_episodes

        for cb in (self.season_start, self.season_end):
            cb.blockSignals(True)
            for key in self._seasons_data:
                cb.addItem(_season_label(key), userData=key)
            cb.blockSignals(False)

        self.season_end.blockSignals(True)
        self.season_end.setCurrentIndex(self.season_end.count() - 1)
        self.season_end.blockSignals(False)

        self._populate_episodes(self.season_start, self.episode_start)
        self._populate_episodes(self.season_end, self.episode_end)

        self.episode_end.setCurrentIndex(self.episode_end.count() - 1)
        self._set_controls_enabled(True)

    def _populate_episodes(
            self,
            season_cb: QtWidgets.QComboBox,
            episode_cb: QtWidgets.QComboBox,
    ):
        episodes = self._seasons_data.get(season_cb.currentData(), [])
        episode_cb.blockSignals(True)
        episode_cb.clear()
        for ep_num, title, overall, url in episodes:
            text = (
                tr("Ep. {number} - {title}  (Overall: {overall})",
                   number=ep_num, title=title, overall=overall)
                if overall is not None
                else tr("Movie {number} - {title}", number=ep_num, title=title)
            )
            episode_cb.addItem(text, userData=url)
        episode_cb.blockSignals(False)

    def _on_error(self, msg: str):
        self.status_label.setText(tr("Error: {message}", message=msg))
        self._set_controls_enabled(False)


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _season_sort_key(key: str) -> int:
    part = key.split("_", 1)[1]
    return -1 if not part.isdigit() else int(part)


def _season_label(key: str) -> str:
    part = key.split("_", 1)[1]
    return "Movies" if not part.isdigit() else f"Season {part}"


# ------------------------------------------------------------------
# Page entry point (consumed by menu.py auto-discovery)
# ------------------------------------------------------------------

def build_content() -> QtWidgets.QWidget:
    return AniWorldContent()


# ------------------------------------------------------------------
# Scraping
# ------------------------------------------------------------------
# Every page is asked for with a plain request first, through site_mirrors, so
# aniworld.cc or the bare-IP mirror answers when aniworld.to does not.  A page
# that every domain refuses - Cloudflare turning the request away - is loaded
# again in an undetected browser instead (see browser_fetch).  Chrome is only
# started once a page has actually been refused, and one browser serves every
# refused page of the series, so a blocked season list costs a single launch
# rather than one per season.

async def get_seasons(url: str) -> dict:
    """Fetch all seasons and their episodes concurrently.
    Movies are listed under Season_Movies.
    """
    url = _modernise(url)
    with browser_fetch.Browser("aniworld") as browser:
        async with aiohttp.ClientSession(headers=_HEADERS) as session:
            html = await _fetch_page(session, url)
            refused = html is None
            if refused:
                html = _fetch_refused_page(browser, url)

            soup = BeautifulSoup(html, "lxml")
            page_elements = soup.select("#season-nav a[href]")
            if refused and not page_elements:
                raise RuntimeError(tr(
                    "aniworld.to refused the request (HTTP 403) and the browser "
                    "fallback could not get past it either"
                ))

            season_items = [
                (element.text.strip().replace("Filme", "0"),
                 site_mirrors.absolute(HOSTNAME, element.get("href")))
                for element in page_elements
            ]

            pages = await asyncio.gather(
                *(_fetch_page(session, season_url) for _season, season_url in season_items)
            )

        # Refused season pages are loaded only once every plain request is
        # back: it is one browser, driven one page at a time, and blocking in
        # it mid-gather would stall the requests still in flight.
        results = [
            _parse_episodes(page if page is not None else _fetch_refused_page(browser, season_url))
            for page, (_season, season_url) in zip(pages, season_items)
        ]

    return {
        # The films tab is mapped to the sentinel season "0" above; turn only
        # that exact value into the Movies key.  Using str.replace("0", ...)
        # here would corrupt every season number containing a 0 (10, 20, …),
        # relabelling them as extra "Movies" entries.
        ("Season_Movies" if season == "0" else f"Season_{season}"): episodes
        for (season, _), episodes in zip(season_items, results)
    }


async def _fetch_page(session: aiohttp.ClientSession, url: str) -> "str | None":
    """The page at *url*, or None when every domain refused it.

    A refusal (HTTP 403 and the like) is what the browser fallback can get
    past.  Anything else - no domain reachable at all - is raised, since a
    browser would fail on it just the same.
    """
    try:
        return await site_mirrors.fetch_text(session, url)
    except site_mirrors.SiteRefused:
        return None


def _fetch_refused_page(browser: browser_fetch.Browser, url: str) -> str:
    """Load a page aniworld refused through the browser."""
    print(f"[aniworld] {url} was refused - loading it in the browser instead")
    return browser.fetch(url)


def _parse_episodes(html: str) -> dict:
    """The episodes listed on one season page, as ``{Episode_<n>: {url: title}}``.

    Each episode is a ``tr.episode-row`` whose ``onclick`` navigates to the
    episode page.  Its title cell carries the German title in a ``<strong>``
    and the English one in a ``<span>``; the English title is used, as it was
    before the redesign, and the German one stands in when it is missing.
    """
    soup = BeautifulSoup(html, "lxml")
    episodes_dict = {}

    for episode_num, row in enumerate(soup.select("tr.episode-row"), start=1):
        onclick = row.get("onclick", "")
        if "'" not in onclick:
            continue
        href = onclick.split("'")[1]

        cell = row.find("td", class_="episode-title-cell")
        english = cell.find("span", class_="episode-title-eng") if cell else None
        german = cell.find("strong", class_="episode-title-ger") if cell else None
        episode_title = (
            (english.get_text(strip=True) if english else "")
            or (german.get_text(strip=True) if german else "")
            or f"Episode {episode_num}"
        )
        # Some episodes append an "[Episode 001]" marker to the title. It is
        # always at the end, so cut everything from the marker onward so it
        # doesn't leak into the title (and the filename).
        if " [Episode " in episode_title:
            episode_title = episode_title[:episode_title.index(" [Episode ")]
        episodes_dict[f"Episode_{episode_num}"] = {
            site_mirrors.absolute(HOSTNAME, href): episode_title
        }

    return episodes_dict
