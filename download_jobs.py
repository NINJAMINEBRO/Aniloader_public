"""What a download is: the website it is from, one queued episode, how it ended.

These are plain data, shared by the queue (download_manager), the worker that
runs a job (download_worker), the failed-downloads list (failed_downloads) and
the views that show them - so none of those has to know how the others store
things.
"""

from dataclasses import dataclass, field
from typing import Callable


def episode_code(ep_num: "int | float") -> str:
    """The episode number as written after the "E": ``7`` → ``"07"``.

    animepahe numbers its recaps and specials between the episodes they follow
    (``12.5``); those keep their fraction - ``"12.5"`` - so the file sorts right
    after episode 12 instead of overwriting it.
    """
    if isinstance(ep_num, float):
        if not ep_num.is_integer():
            whole, fraction = str(ep_num).split(".", 1)
            return f"{int(whole):02d}.{fraction}"
        ep_num = int(ep_num)
    return f"{ep_num:02d}"


@dataclass(frozen=True, eq=False)
class SiteContext:
    """Everything a download needs to know about the website it comes from.

    One per site page module (pages/), built at startup and looked up by
    :attr:`site`.  A failed download only stores that name, which is what lets
    it be retried after a restart: the URL converter is a function and cannot
    be saved, but it can be found again.
    """

    site: str                              # canonical host, e.g. "aniworld.to"
    providers: tuple[str, ...] = ()        # supported, in the site's order
    languages: tuple[str, ...] = ()
    # {language display name: the site's own code for it}
    language_codes: dict = field(default_factory=dict)
    # (episode_url, language_code, provider) -> provider URL or None
    url_converter: Callable | None = None
    downloads_supported: bool = True


@dataclass(frozen=True, eq=False)
class DownloadJob:
    """One episode, queued or downloading."""

    url: str
    series: str
    season: str
    episode: "int | float"
    title: str
    context: SiteContext

    @property
    def site(self) -> str:
        return self.context.site

    @property
    def episode_code(self) -> str:
        return episode_code(self.episode)

    @property
    def label(self) -> str:
        """``Series - Season 1 E03 - Title``, for logs and bug reports."""
        return f"{self.series} - {self.season} E{self.episode_code} - {self.title}"


@dataclass(frozen=True, eq=False)
class DownloadResult:
    """How one run of a download ended - the worker's only message to the GUI.

    Built in the worker thread from copies of everything the run collected,
    then sent over a queued signal; the GUI thread never reads the worker
    object itself, which may be gone by the time the signal is handled.
    """

    url: str
    success: bool
    combo: str = ""                  # "German Dub / 1080p / VOE" on success
    cancelled: bool = False          # stopped on request, not a failure
    error: str = ""                  # why, when no single combination says so
    folder_error: str = ""           # the download folder could not be created
    output_path: str = ""
    tried: dict = field(default_factory=dict)       # enabled languages/qualities/providers
    attempts: tuple = ()             # one dict per combination tried
    log: tuple = ()                  # every line the run printed or noted
    seconds: float = 0.0
