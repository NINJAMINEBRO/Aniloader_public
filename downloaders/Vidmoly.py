"""Vidmoly downloader.

Vidmoly embeds an HLS master playlist in a ``sources: [{file:"…m3u8"}]`` block.
The master lists every rendition, so quality selection works exactly like VOE.
Every request - the master, the variant playlists and the final ffmpeg mux -
needs a ``vidmoly.to`` Referer header.
"""

from re import compile
import threading

from downloaders import common

# The player config is written either compactly - sources: [{file:"…"}] - or
# spaced out with single quotes - sources: [{ file: '…' }] - depending on which
# of Vidmoly's domains (vidmoly.to / .net / .biz) serves the embed, so both the
# whitespace and the quote character are left open.
VIDMOLY_PATTERN = compile(
    r"""sources\s*:\s*\[\s*\{\s*file\s*:\s*(?P<quote>["'])(?P<url>.+?)(?P=quote)"""
)

_REFERER = "https://vidmoly.to/"

# Per-process caches so the worker's quality loop doesn't re-resolve the same
# embed page / master playlist once per tier.
_master_cache: dict[str, str | None] = {}
_variants_cache: dict[str, dict[str, common.HlsVariant]] = {}
_cache_lock = threading.Lock()


def _headers() -> dict:
    return {**common.HEADERS, "Referer": _REFERER}


def _get_master(url: str) -> str | None:
    """Return the HLS master-playlist URL embedded in the Vidmoly page (cached)."""
    with _cache_lock:
        if url in _master_cache:
            return _master_cache[url]

    master = None
    try:
        html = common.http_get(url, headers=_headers()).text
        m = VIDMOLY_PATTERN.search(html)
        if m:
            link = m.group("url")
            if link.startswith("//"):
                link = "https:" + link
            master = link
    except Exception:
        master = None

    # Option A: only cache a successful resolution so a transient failure isn't
    # remembered for the rest of the session (the "restart fixes it" bug).
    if master:
        with _cache_lock:
            _master_cache[url] = master
    return master


def _get_variants(master_url: str) -> dict[str, common.HlsVariant]:
    """Fetch and parse *master_url* into ``{tier: HlsVariant}`` (cached)."""
    with _cache_lock:
        if master_url in _variants_cache:
            return _variants_cache[master_url]

    variants: dict[str, common.HlsVariant] = {}
    try:
        text = common.http_get(master_url, headers=_headers()).text
        variants = common.parse_hls_master(text, master_url)
    except Exception:
        variants = {}

    # Option A: only cache a non-empty parse (see VOE._get_variants).
    if variants:
        with _cache_lock:
            _variants_cache[master_url] = variants
    return variants


def find_content_url(url: str) -> str | None:
    return _get_master(url)


def _resolve_target_url(url: str, quality: str | None) -> common.HlsVariant | None:
    master = _get_master(url)
    if not master:
        return None
    if not quality:
        # The whole master: ffmpeg picks its audio itself.
        return common.HlsVariant(master)
    variants = _get_variants(master)
    if variants:
        return variants.get(quality)  # None ⇒ tier unavailable, try next
    # Single-quality media playlist (no renditions).
    return common.HlsVariant(master)


def download(url, download_path, file_name, quality=None):
    target = _resolve_target_url(url, quality)
    if not target:
        return False
    # Vidmoly's variants carry their own sound today; should a master ever
    # list it as a separate rendition, that is muxed in as a second input.
    return common.run_ffmpeg(target.url, download_path, file_name, referer=_REFERER,
                             audio_url=target.audio_url)