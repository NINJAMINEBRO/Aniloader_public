from PySide6 import QtWidgets, QtCore, QtGui
from urllib.parse import urlparse
from pathlib import Path
import ctypes
import os
import subprocess
import sys
import time
import traceback
import browser_fetch
import validations as validate
import url_autocorrect
import site_mirrors
import settings_manager
import cache_manager
import i18n
import bug_report
import session_log
from app_paths import base_dir
from i18n import N_, tr
# Site modules are imported explicitly (not filesystem-scanned) so PyInstaller
# bundles them and they stay discoverable in a frozen build, where scanning the
# package directory returns nothing. To add a site: add it here and to the
# registration loop in __init__.
from pages import anikototv_to, animepahe_ch, aniworld_to, bs_to, hanime_tv, reanime_cz, s_to
from settings_page import SettingsPage
from title_fetcher import TitleFetcher
from fetch_status import FetchStatusTracker
from title_delegate import TitleDelegate
from themes import apply_theme
from download_jobs import SiteContext, episode_code
from download_manager import DownloadManager
from shutdown_popup import ShutdownPopup
import updater
import version
from rounded_popup import round_combo_popup, round_popup
from ui import icons
from ui.banner import Banner
from ui.downloads_view import DownloadsView
from ui.status_footer import StatusFooter
from ui.style_utils import make_card, set_role, set_state, set_variant
from ui.toast import ToastHost

# The site page modules, in the order they are registered.  See the import of
# the pages above: listed by hand so PyInstaller bundles them.
SITE_MODULES = (anikototv_to, animepahe_ch, aniworld_to, bs_to, hanime_tv, reanime_cz, s_to)

# F12 presses closer together than this make one bug report, not several:
# the report no longer opens a dialog that would hold the next press back.
_BUG_REPORT_INTERVAL = 2.0

# Widest the site pages' selection card gets, so the pickers stay together on
# a wide window.
_SITE_CARD_MAX_WIDTH = 680


def _site_context(mod) -> SiteContext:
    """The download context of site page module *mod*."""
    return SiteContext(
        site=mod.HOSTNAME,
        providers=tuple(getattr(mod, "SUPPORTED_PROVIDERS", ())),
        languages=tuple(getattr(mod, "SUPPORTED_LANGUAGES", ())),
        # Optional: site-internal language codes and episode URL converter.
        # When present, the download worker uses them to resolve the episode
        # page URL into a provider-specific redirect URL before downloading.
        language_codes=dict(getattr(mod, "LANGUAGE_CODES", {})),
        url_converter=getattr(mod, "get_provider_url", None),
        # A site may be wired up for browsing before it can download -
        # hanime.tv is.  Such a page gets no Confirm button, since the only
        # thing it could do there is fail.
        downloads_supported=getattr(mod, "DOWNLOADS_SUPPORTED", True),
    )


def _selection_text(episodes: list[tuple]) -> str:
    """A site page's selected range, for the bug report: how many, first and last."""
    if not episodes:
        return "nothing"

    def describe(episode: tuple) -> str:
        url, _series, season_label, ep_num, title = episode
        return f"{season_label} E{episode_code(ep_num)} - {title}  <{url}>"

    series = episodes[0][1]
    if len(episodes) == 1:
        return f"1 episode of {series!r}: {describe(episodes[0])}"
    return (f"{len(episodes)} episodes of {series!r}, from {describe(episodes[0])}"
            f" to {describe(episodes[-1])}")


def _reveal_in_explorer(path: Path) -> None:
    """Open the folder holding *path*, with the file selected where possible."""
    try:
        if sys.platform == "win32":
            # One string, quoted by hand: explorer reads its command line itself
            # and wants the path quoted right after "/select,".  (A Windows
            # path cannot contain a quote, so this cannot break.)
            subprocess.Popen(f'explorer /select,"{path}"')
        else:
            QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(path.parent)))
    except OSError as exc:
        print(f"[bugreport] Could not open the folder: {exc}")


def _exit_now() -> None:
    """End the process on the spot, whatever its threads are still doing.

    On Windows os._exit() alone is not enough: it still lets every DLL clean up
    after itself, and Qt then complains in the console about each thread that
    was cut off ("QThreadStorage: entry 1 destroyed before end of thread").
    TerminateProcess skips that step.
    """
    if sys.platform == "win32":
        kernel32 = ctypes.WinDLL("kernel32")
        kernel32.GetCurrentProcess.restype = ctypes.c_void_p
        kernel32.TerminateProcess.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        kernel32.TerminateProcess(kernel32.GetCurrentProcess(), 0)
    os._exit(0)


class MyWidget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(f"Aniloader by NMB - {version.display()}")

        self.settings_state = settings_manager.load()
        # First, before anything is built: every widget takes its text from it.
        i18n.set_language(self.settings_state.get("app_language", i18n.DEFAULT_LANGUAGE))
        apply_theme(self.settings_state)

        # {url: [title, alt_title?]} - master title store
        self._url_titles: dict[str, list[str]] = {}
        # {url: site} - fast site lookup used by TitleDelegate and completions
        self._url_to_site: dict[str, str] = {}
        # Lower-cased search index derived from _url_titles, built on demand and
        # dropped whenever the titles change.  None means "rebuild on next search".
        self._search_index: list[tuple[str, str, tuple[str, ...]]] | None = None
        # {site: {url, ...}} - tracks which URLs belong to each site for removal
        self._site_urls: dict[str, set[str]] = {}
        # {site: TitleFetcher} - live background threads
        self._fetchers: dict[str, TitleFetcher] = {}
        # sites whose in-memory data came from a live scrape (not a cache load)
        self._scraped_sites: set[str] = set()
        # False during __init__ so startup toggle callbacks don't force re-scrapes
        self._initialized: bool = False

        # Display name of the series the user most recently navigated to -
        # used as the top-level download folder name.
        self._current_series_name: str = ""
        # ...and its link and website, for bug reports.
        self._current_series_url: str = ""
        self._current_site: str = ""
        # The search box's error as English text, for bug reports ("" if none).
        self._entry_error: str = ""
        # time.monotonic() of the last F12, for the debounce.
        self._last_bug_report: float = -_BUG_REPORT_INTERVAL

        # Every website that can download, by name: the download queue needs
        # them to retry a failed download - even one from an earlier session.
        # Each page module must expose HOSTNAME (str) and build_content().
        self._site_modules = [mod for mod in SITE_MODULES
                              if hasattr(mod, "HOSTNAME") and hasattr(mod, "build_content")]
        self._site_contexts: dict[str, SiteContext] = {
            mod.HOSTNAME: _site_context(mod) for mod in self._site_modules
        }

        # Download subsystem: owns the queue, the workers, the Failed list and
        # shutdown-when-done.  The main page shows it (see DownloadsView) and
        # feeds it episodes via enqueue().
        self.download_manager = DownloadManager(
            self.settings_state,
            {site: ctx for site, ctx in self._site_contexts.items() if ctx.downloads_supported},
            parent=self,
        )

        # The status bar under every page: background activity, the download
        # counts and - while there are any - the failed downloads.  Made before
        # the pages: Settings flips its website toggles on while it is built,
        # and each site without an up-to-date title cache then starts loading
        # its titles, which is shown here.
        self.footer = StatusFooter()
        self.footer.failed_clicked.connect(self._show_failed_downloads)
        self.download_manager.counts_changed.connect(self.footer.set_counts)
        self.footer.set_counts(*self.download_manager.counts())

        # Non-blocking messages, in the bottom-right corner above the footer.
        self.toasts = ToastHost(
            self, bottom_offset=lambda: self.footer.height() if self.footer.isVisible() else 0)

        self._fetch_status = FetchStatusTracker(self)
        self._fetch_status.updated.connect(self._on_fetch_status_updated)

        # ===== Stacked Widget =====
        self.stacked = QtWidgets.QStackedWidget()
        self.stacked.addWidget(self._build_main_page())  # index 0
        self.stacked.addWidget(                          # index 1
            SettingsPage(
                self.settings_state,
                on_back=lambda: self.stacked.setCurrentIndex(0),
                on_site_toggle=self._on_site_toggle,
                on_cache_toggle=self._on_cache_toggle,
                on_bug_report=self._create_bug_report,
                notify=self._notify,
            )
        )

        # One page per site module in the pages/ package.  Modules are listed
        # explicitly (see SITE_MODULES) rather than filesystem-scanned, so
        # they're bundled by PyInstaller and still found in a frozen build.
        # To add a site: import it above and add it to SITE_MODULES.
        #
        # Each entry is (page, url_label, content_widget, SiteContext).
        self._host_pages: dict[str, tuple] = {}

        for mod in self._site_modules:
            context = self._site_contexts[mod.HOSTNAME]
            page, label, content = self._build_host_page(
                mod.build_content,
                context=context,
                show_confirm=context.downloads_supported,
            )
            self._host_pages[mod.HOSTNAME] = (page, label, content, context)
            self.stacked.addWidget(page)
        # Fallback for unrecognised hostnames
        self._fallback_page, self._fallback_label, _ = self._build_host_page(
            self._build_fallback_content, show_confirm=False
        )
        self.stacked.addWidget(self._fallback_page)

        # Clear any lingering error whenever the user returns to the main page,
        # regardless of how they got back (Settings ← Back, content ← Back, etc.)
        self.stacked.currentChanged.connect(
            lambda idx: self._clear_entry_error() if idx == 0 else None
        )

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self.stacked, 1)
        root.addWidget(self.footer)

        # F12 saves a bug report, on every page.  An application shortcut, so
        # it also works while a dropdown or the search suggestions are open -
        # each of those is a window of its own.  Presses within a moment of
        # each other make one report (see _create_bug_report).
        self._bug_report_shortcut = QtGui.QShortcut(
            QtGui.QKeySequence(QtCore.Qt.Key.Key_F12), self)
        self._bug_report_shortcut.setContext(QtCore.Qt.ShortcutContext.ApplicationShortcut)
        self._bug_report_shortcut.setAutoRepeat(False)
        self._bug_report_shortcut.activated.connect(self._create_bug_report)

        # Give every QComboBox dropdown the same rounded corners as the search
        # bar popup.  This covers the season/episode range pickers on each site
        # page plus the theme, neon-colour and quality selectors in Settings -
        # all of them are children of this widget and built by now.
        for combo in self.findChildren(QtWidgets.QComboBox):
            round_combo_popup(combo)

        # Start background fetches for every site that is already enabled
        for site, value in self.settings_state.items():
            if site in validate.supported_websites() and value:
                self._start_fetch(site)

        # Ask GitHub whether a newer build has been published.  Runs in the
        # background so a slow or unreachable GitHub never holds up startup.
        self._latest_build: int = 0
        self._update_checker = updater.UpdateChecker(self)
        self._update_checker.result_ready.connect(self._on_update_check_finished)
        self._update_checker.start()

        # All startup callbacks have fired; manual toggles from here on should
        # force a fresh scrape and may safely persist to cache.
        self._initialized = True

    # ------------------------------------------------------------------
    # Shutdown
    # ------------------------------------------------------------------

    def closeEvent(self, event):
        """Close instantly, cleaning up downloads but never blocking on fetches.

        Download workers get cancel() - which kills the in-flight ffmpeg/ffprobe
        and removes the partial file - and are waited on just long enough for
        that cleanup to finish.  Title fetchers can't be interrupted mid-scrape,
        so they are never waited on: the window is hidden immediately and, if
        anything is still running, the process exits hard via _exit_now.  That
        skips object teardown, so an abandoned fetcher can't trigger a "QThread
        destroyed while running" abort - the close is instant even mid-fetch.
        """
        # First, as the _exit_now below skips everything after it: the next
        # session's bug report tells a normal close from a crash by this line.
        session_log.mark_closing()
        # The Failed list's last changes may still be waiting to be written.
        try:
            self.download_manager.flush()
        except Exception:
            traceback.print_exc()
        # Vanish right away so closing always feels instant.
        self.hide()

        running = [t for t in self.findChildren(QtCore.QThread) if t.isRunning()]
        for t in running:
            # No late slot should fire into a torn-down UI, and no finishing
            # worker should relaunch the queue while we're shutting down.
            t.blockSignals(True)

        # Stop downloads cleanly (kills ffmpeg, deletes the partial file) and
        # wait only as long as that cleanup needs - fast, since ffmpeg is killed.
        workers = [t for t in running if hasattr(t, "cancel")]
        for w in workers:
            w.cancel()
        for w in workers:
            w.wait(10000)

        # Anything still running is a title fetcher mid-scrape (uninterruptible).
        # Discard it - and the hidden Chrome it may be using - and exit hard
        # rather than wait: that's what keeps the close instant, and _exit_now
        # avoids the destroy-while-running abort.
        if any(t.isRunning() for t in self.findChildren(QtCore.QThread)):
            try:
                browser_fetch.kill_browsers()
            finally:
                _exit_now()

        super().closeEvent(event)

    # ------------------------------------------------------------------
    # Updates
    # ------------------------------------------------------------------

    def _on_update_check_finished(self, latest_build: int) -> None:
        """Show the update button when the published build is newer than ours.

        A failed check arrives as 0 and is ignored - being offline is not
        something to nag the user about.
        """
        if latest_build <= version.BUILD:
            return
        self._latest_build = latest_build
        self.update_button.setText(tr('Update to {build}', build=latest_build))
        self.update_button.setToolTip(
            tr("Installed build: {build}", build=version.BUILD) + "\n"
            + tr("Available build: {build}", build=latest_build)
        )
        self.update_button.setVisible(True)
        print(f"[update] Build {latest_build} available (running {version.BUILD})")

    def _on_update_clicked(self) -> None:
        """Confirm, then download the new build and restart into it."""
        # From source there is no single file to swap, so hand the user the
        # release page instead of pretending to update.
        if not updater.is_frozen():
            QtGui.QDesktopServices.openUrl(QtCore.QUrl(updater.RELEASES_PAGE))
            return

        downloading, queued = self.download_manager.pending_work()
        warning = ""
        if downloading or queued:
            warning = "\n\n" + tr(
                "{downloading} download(s) in progress and {queued} queued "
                "will be cancelled.  Part-finished episodes are deleted and can "
                "be queued again after the restart.",
                downloading=downloading, queued=queued,
            )

        box = QtWidgets.QMessageBox(
            QtWidgets.QMessageBox.Icon.Question,
            tr("Update Aniloader"),
            tr("Update from build {installed} to {available}?",
               installed=version.BUILD, available=self._latest_build)
            + "\n\n"
            + tr("The new version is downloaded and started, and this one is "
                 "removed once it has closed.")
            + warning,
            QtWidgets.QMessageBox.StandardButton.Yes
            | QtWidgets.QMessageBox.StandardButton.No,
            self,
        )
        box.setDefaultButton(QtWidgets.QMessageBox.StandardButton.No)
        # Qt only translates its standard buttons for a few languages, so they
        # are labelled here like everything else.
        yes = box.button(QtWidgets.QMessageBox.StandardButton.Yes)
        yes.setText(tr("Yes"))
        box.button(QtWidgets.QMessageBox.StandardButton.No).setText(tr("No"))
        box.exec()
        if box.clickedButton() is not yes:
            return

        self.banner.hide()
        self.update_button.setEnabled(False)
        self.update_button.setText(tr('Downloading…'))
        self._update_downloader = updater.UpdateDownloader(self)
        self._update_downloader.progress.connect(self._on_update_progress)
        self._update_downloader.done.connect(self._on_update_downloaded)
        self._update_downloader.start()

    def _on_update_progress(self, percent: int) -> None:
        text = tr('Downloading…')
        self.update_button.setText(f"{text} {percent}%" if percent >= 0 else text)

    def _on_update_downloaded(self, ok: bool, payload: str) -> None:
        """Swap in the downloaded build and restart, or report why we can't."""
        if ok:
            try:
                updater.apply_update(Path(payload))
            except updater.UpdateError as exc:
                ok, payload = False, str(exc)
            except Exception as exc:            # noqa: BLE001 - shown to the user
                ok, payload = False, f"{tr('Could not install the update:')}\n{exc}"

        if not ok:
            self.update_button.setEnabled(True)
            self.update_button.setText(tr('Update to {build}', build=self._latest_build))
            # In the page rather than a dialog: nothing is lost, and the
            # update can simply be tried again.
            self.banner.show_message(
                "error", f"{tr('Update failed')}: {payload}",
                tr("Try again"), self._on_update_clicked,
            )
            self.stacked.setCurrentIndex(0)
            return

        # The new build is already running; close this one so it stops holding
        # the replaced file open.
        self.close()

    # ------------------------------------------------------------------
    # Page builders
    # ------------------------------------------------------------------

    def _build_main_page(self) -> QtWidgets.QWidget:
        page = QtWidgets.QWidget()

        # ===== Header: name, update, settings =====
        title = QtWidgets.QLabel("Aniloader")
        set_role(title, "title")

        self.settings_button = QtWidgets.QPushButton(tr('Settings'))
        set_variant(self.settings_button, "ghost")
        self.settings_button.setIcon(icons.icon("settings"))
        self.settings_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.settings_button.clicked.connect(lambda: self.stacked.setCurrentIndex(1))

        # Hidden until the version check finds a newer published build.
        self.update_button = QtWidgets.QPushButton(tr('Update'))
        set_variant(self.update_button, "success")
        self.update_button.setIcon(icons.icon("arrow-up", "success"))
        self.update_button.setVisible(False)
        self.update_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.update_button.clicked.connect(self._on_update_clicked)

        header = QtWidgets.QHBoxLayout()
        header.setSpacing(8)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.update_button)
        header.addWidget(self.settings_button)

        # Problems worth more than a toast (a failed update) show up here.
        self.banner = Banner()

        # ===== Search card: the box and Confirm in one row =====
        prompt = QtWidgets.QLabel(tr("Search for a series, or paste a link"))
        set_role(prompt, "section")

        self.entry = QtWidgets.QLineEdit()
        self.entry.setPlaceholderText(tr("Type something..."))
        self.entry.setProperty("variant", "large")
        self.entry.setMinimumWidth(280)
        self.entry.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding,
                                 QtWidgets.QSizePolicy.Policy.Fixed)
        self.entry.setClearButtonEnabled(True)
        self.entry.setLayoutDirection(QtCore.Qt.LayoutDirection.LeftToRight)
        self.entry.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        self.entry.textEdited.connect(self._clear_entry_error)
        self.entry.textEdited.connect(self.update_completions)
        self.entry.returnPressed.connect(self._on_confirm)

        # QStringListModel works reliably with QCompleter's internal proxy filter.
        # The model stores URLs (always unique); the delegate resolves each URL
        # to a human-readable title + site label for display.
        self.completer_model = QtCore.QStringListModel(self)
        self.completer = QtWidgets.QCompleter(self.completer_model, self)
        self.completer.setCaseSensitivity(QtCore.Qt.CaseSensitivity.CaseInsensitive)
        # UnfilteredPopupCompletion: show all model items as-is.
        # update_completions() handles all filtering manually, so we don't want
        # the completer to re-filter URL strings against the typed text.
        self.completer.setCompletionMode(
            QtWidgets.QCompleter.CompletionMode.UnfilteredPopupCompletion
        )
        self.entry.setCompleter(self.completer)
        # When the user picks a suggestion the activated signal delivers the URL
        # directly - no title→URL reverse lookup required.
        self.completer.activated.connect(self._on_completion_activated)
        # Attach the custom delegate - every row renders "Title - site.name"
        popup = self.completer.popup()
        popup.setItemDelegate(TitleDelegate(self._url_titles, self._url_to_site, popup))
        # Every row is the same fixed height (TitleDelegate._ROW_HEIGHT), so tell
        # the view that.  Without it QListView asks the delegate for a sizeHint
        # on *every* row to work out its geometry, and each of those lays the
        # text out - with thousands of matches that alone costs hundreds of ms
        # per keystroke.
        popup.setUniformItemSizes(True)

        # Frame the popup like the QComboBox dropdowns: the theme stylesheet
        # targets this object name (see ui/stylesheet.py) so the border colour
        # tracks the active theme.  round_popup() then clips it to rounded
        # corners with the same bitmap-mask technique the combo dropdowns use.
        popup.setObjectName("searchCompleterPopup")
        round_popup(popup)

        self.confirm_button = QtWidgets.QPushButton(tr("Confirm"))
        set_variant(self.confirm_button, "primary")
        self.confirm_button.setMinimumWidth(110)
        self.confirm_button.setMinimumHeight(self.entry.sizeHint().height())
        self.confirm_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.confirm_button.clicked.connect(self._on_confirm)

        self.error_label = QtWidgets.QLabel()
        set_role(self.error_label, "error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()

        search_row = QtWidgets.QHBoxLayout()
        search_row.setSpacing(8)
        search_row.addWidget(self.entry, 1)
        search_row.addWidget(self.confirm_button)

        search_card = QtWidgets.QFrame()
        make_card(search_card)
        search_layout = QtWidgets.QVBoxLayout(search_card)
        search_layout.setContentsMargins(16, 12, 16, 14)
        search_layout.setSpacing(8)
        search_layout.addWidget(prompt)
        search_layout.addLayout(search_row)
        search_layout.addWidget(self.error_label)

        # ===== Downloads: Downloading | Pending | Failed =====
        self.downloads_view = DownloadsView(self.download_manager, self.toasts)
        self.downloads_view.reveal_requested.connect(self._reveal_main_page)

        main_layout = QtWidgets.QVBoxLayout(page)
        main_layout.setContentsMargins(20, 14, 20, 14)
        main_layout.setSpacing(12)
        main_layout.addLayout(header)
        main_layout.addWidget(self.banner)
        main_layout.addWidget(search_card)
        main_layout.addWidget(self.downloads_view, 1)   # expands to fill the page

        return page

    def _build_host_page(
        self,
        content_builder,
        *,
        context: SiteContext | None = None,
        show_confirm: bool = True,
    ) -> tuple[QtWidgets.QWidget, QtWidgets.QLabel, QtWidgets.QWidget]:
        """Build the shared chrome (back button + centred title) for a host page.

        Calls *content_builder()* for the body widget, which is shown in a card
        below the title.

        Parameters
        ----------
        content_builder:
            Zero-argument callable that returns the site-specific body widget.
        context:
            The website's :class:`SiteContext` - its providers, languages,
            language codes and URL converter - handed to the download queue
            with the episodes.
        show_confirm:
            When True a Confirm button is added that kicks off downloads for
            the episode range selected in *content*.

        Returns
        -------
        (page_widget, url_label, content_widget)
        """
        page = QtWidgets.QWidget()

        back_button = QtWidgets.QPushButton(tr('Back'))
        set_variant(back_button, "ghost")
        back_button.setIcon(icons.icon("back"))
        back_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        back_button.clicked.connect(lambda: self.stacked.setCurrentIndex(0))

        # Same width as the back button, so the title is centred on the page.
        mirror = QtWidgets.QWidget()
        mirror.setFixedWidth(back_button.sizeHint().width())

        url_label = QtWidgets.QLabel()
        url_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        url_label.setWordWrap(True)
        set_role(url_label, "title")

        top_layout = QtWidgets.QHBoxLayout()
        top_layout.addWidget(back_button, 0, QtCore.Qt.AlignmentFlag.AlignTop)
        top_layout.addWidget(url_label, 1)
        top_layout.addWidget(mirror)

        content = content_builder()

        card = QtWidgets.QFrame()
        make_card(card)
        card.setMaximumWidth(_SITE_CARD_MAX_WIDTH)
        card.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding,
                           QtWidgets.QSizePolicy.Policy.Maximum)
        card_layout = QtWidgets.QVBoxLayout(card)
        card_layout.setContentsMargins(20, 16, 20, 16)
        card_layout.setSpacing(14)
        card_layout.addWidget(content)
        if show_confirm and context is not None:
            confirm_btn = QtWidgets.QPushButton(tr("Confirm"))
            set_variant(confirm_btn, "primary")
            confirm_btn.setIcon(icons.icon("download", "on_accent"))
            confirm_btn.setMinimumWidth(130)
            confirm_btn.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
            # QPushButton.clicked emits checked:bool as a positional arg.
            # Absorb it with _ so the bound context keeps its value.
            confirm_btn.clicked.connect(
                lambda _=False, ctx=context: self._on_download_confirm(content, ctx)
            )
            confirm_row = QtWidgets.QHBoxLayout()
            confirm_row.addStretch()
            confirm_row.addWidget(confirm_btn)
            card_layout.addLayout(confirm_row)

        card_row = QtWidgets.QHBoxLayout()
        card_row.addStretch()
        card_row.addWidget(card, 1)
        card_row.addStretch()

        page_layout = QtWidgets.QVBoxLayout(page)
        page_layout.setContentsMargins(20, 14, 20, 14)
        page_layout.setSpacing(16)
        page_layout.addLayout(top_layout)
        page_layout.addLayout(card_row)
        page_layout.addStretch()

        return page, url_label, content

    def _build_fallback_content(self) -> QtWidgets.QWidget:
        w = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(w)
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        label = QtWidgets.QLabel(tr("Under Development"))
        label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        set_role(label, "muted")
        layout.addWidget(label)
        return w

    # ------------------------------------------------------------------
    # Confirm / validation / routing
    # ------------------------------------------------------------------

    def _on_confirm(self):
        url = self._resolve_entry_url(self.entry.text().strip())
        if not validate.is_valid_url(url):
            self._show_entry_error(N_("Invalid URL"))
            return

        # A link pasted from a backup domain names the same series as the
        # primary one, so it is folded onto the primary here - before the title
        # lookup and before routing - and the rest of the app never sees the
        # mirror.  site_mirrors puts it back at request time if that domain is
        # the one currently answering.
        url = site_mirrors.to_canonical(url)
        parsed = urlparse(url)
        host = site_mirrors.canonical(parsed.hostname) or ""
        last_segment = parsed.path.rstrip("/").split("/")[-1]
        titles = self._url_titles.get(url)
        display_text = titles[0] if titles else last_segment.replace("-", " ")

        host_entry = self._host_pages.get(host)
        if host_entry is not None:
            page, label, content, context = host_entry

            # Guard: require at least one enabled provider and one enabled language
            # that this site actually supports before allowing navigation.
            # Skipped for a site that cannot download yet - it has no providers or
            # languages by definition, and refusing to open it over that would
            # report a settings problem the user has no way to fix.
            if context.downloads_supported:
                enabled_providers = settings_manager.get_enabled_providers(
                    self.settings_state, list(context.providers)
                )
                enabled_languages = settings_manager.get_enabled_languages(
                    self.settings_state, list(context.languages)
                )
                if not enabled_providers and not enabled_languages:
                    self._show_entry_error(N_("No enabled providers or languages for this site"))
                    return
                if not enabled_providers:
                    self._show_entry_error(N_("No enabled providers for this site"))
                    return
                if not enabled_languages:
                    self._show_entry_error(N_("No enabled languages for this site"))
                    return
        else:
            page, label, content = self._fallback_page, self._fallback_label, None

        self._clear_entry_error()
        # Remember the series name for the download folder structure.
        self._current_series_name = display_text
        self._current_series_url = url
        self._current_site = host or parsed.hostname or ""
        session_log.note(f"[open] {self._current_site}: {display_text!r} - {url}")
        label.setText(display_text)
        if content is not None and hasattr(content, "load"):
            content.load(url)
        self.stacked.setCurrentWidget(page)

    def _resolve_entry_url(self, raw: str) -> str:
        """Return the URL to open for the typed text, repairing it if it won't work.

        A hand-typed link often fails over something obvious - a missing
        ``https://``, a lower-cased bs.to slug, an episode URL where the series
        URL belongs. When :mod:`url_autocorrect` can say with confidence what
        was meant, the repaired link is used *and written back into the entry*,
        so the address on screen is always the one actually being opened - the
        same feedback a browser's address bar gives.  Anything it can't repair
        confidently is returned untouched and fails validation as before.
        """
        fix = url_autocorrect.autocorrect(raw, self._url_to_site)
        if fix is None:
            return raw
        print(f"[url] Autocorrected {raw!r} → {fix.url!r} ({fix.reason})")
        # setText emits textChanged, not textEdited, so this doesn't re-enter
        # the _clear_entry_error / update_completions hookups.
        self.entry.setText(fix.url)
        self.entry.setCursorPosition(len(fix.url))
        return fix.url

    def _show_entry_error(self, message: str = N_("Invalid URL")):
        """Mark the search box red and say why under it.

        *message* is the English text: it is shown translated, and kept as it
        is for bug reports.
        """
        self._entry_error = message
        session_log.note(f"[open] refused {self.entry.text().strip()!r}: {message}")
        set_state(self.entry, "error")
        self.error_label.setText(tr(message))
        self.error_label.show()

    def _clear_entry_error(self):
        self._entry_error = ""
        set_state(self.entry, None)
        self.error_label.hide()

    # ------------------------------------------------------------------
    # Download orchestration
    # ------------------------------------------------------------------

    def _on_download_confirm(self, content: QtWidgets.QWidget, context: SiteContext) -> None:
        """Queue downloads for every episode in the content widget's selected range.

        Only widgets that expose ``get_selected_urls()`` participate - other
        site pages remain no-ops until they implement that interface.
        """
        if not hasattr(content, "get_selected_urls"):
            return

        episodes = content.get_selected_urls()
        if not episodes:
            return

        summary = self.download_manager.enqueue(episodes, context)
        self._report_enqueue(summary)

        # Confirming a download closes this page and returns to the main menu
        # (where the downloads are shown), and clears the search entry so it's
        # ready for the next series.
        self.entry.clear()
        self._clear_entry_error()
        self.stacked.setCurrentIndex(0)
        if summary.queued:
            self.downloads_view.show_tab(0)

    def _report_enqueue(self, summary) -> None:
        """Say what a Confirm queued - and what it left out, and why."""
        notes = []
        if summary.already_downloaded:
            notes.append(tr("{count} already downloaded", count=summary.already_downloaded))
        if summary.already_queued:
            notes.append(tr("{count} already queued", count=summary.already_queued))
        if summary.queued:
            title = (tr("Queued {count} episodes", count=summary.queued) if summary.queued > 1
                     else tr("Queued 1 episode"))
            self.toasts.show("  ·  ".join(notes), title=title, kind="success", key="enqueue",
                             timeout_ms=3500)
        else:
            self.toasts.show("  ·  ".join(notes), title=tr("Nothing new to download"),
                             kind="info", key="enqueue")

    # ------------------------------------------------------------------
    # Feedback
    # ------------------------------------------------------------------

    def _notify(self, kind: str, title: str, message: str) -> None:
        """A short non-blocking message (toast) - for pages without their own."""
        self.toasts.show(message, title=title, kind=kind, timeout_ms=7000)

    def _reveal_main_page(self) -> None:
        if self.isMinimized():
            self.showNormal()
        self.stacked.setCurrentIndex(0)
        self.activateWindow()

    def _show_failed_downloads(self) -> None:
        """The footer's failure pill: open the Failed list, whatever page is open."""
        self.stacked.setCurrentIndex(0)
        self.downloads_view.show_failed()

    # ------------------------------------------------------------------
    # Bug report (F12)
    # ------------------------------------------------------------------

    def _create_bug_report(self) -> None:
        """Save a bug report next to the program and say where (see bug_report)."""
        app = QtWidgets.QApplication.instance()
        # The shutdown countdown promises that no key does anything in it.
        if isinstance(app.activeWindow(), ShutdownPopup):
            return
        # A held or double-pressed F12 makes one report.
        now = time.monotonic()
        if now - self._last_bug_report < _BUG_REPORT_INTERVAL:
            return
        self._last_bug_report = now
        # An open dropdown or suggestion list would sit on top of the message.
        popup = app.activePopupWidget()
        if popup is not None:
            popup.close()

        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.CursorShape.WaitCursor)
        try:
            downloads = ui = None
            try:
                downloads = self.download_manager.report_snapshot()
            except Exception:
                traceback.print_exc()
            try:
                ui = self._bug_report_ui_context()
            except Exception:
                traceback.print_exc()
            desktop = QtCore.QStandardPaths.writableLocation(
                QtCore.QStandardPaths.StandardLocation.DesktopLocation)
            # The program folder, where people are told to look; the desktop
            # if that cannot be written to.
            path, error = bug_report.create(
                settings=self.settings_state, downloads=downloads, ui=ui,
                folders=[base_dir(), desktop],
            )
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()

        if path is not None:
            print(f"[bugreport] Saved {path}")
        else:
            print(f"[bugreport] Could not save the bug report: {error}")
        self._show_bug_report_result(path, error)

    def _bug_report_ui_context(self) -> dict:
        """What the window shows right now, in English, for the bug report."""
        current = self.stacked.currentWidget()
        content = None
        if current is self.stacked.widget(0):
            page = "main page"
        elif current is self.stacked.widget(1):
            page = "Settings"
        elif current is self._fallback_page:
            page = "unsupported website"
        else:
            page = "?"
            for site, (site_page, _label, site_content, *_rest) in self._host_pages.items():
                if site_page is current:
                    page, content = f"{site} series page", site_content
                    break

        context = {
            "page": page,
            "series_name": self._current_series_name,
            "series_url": self._current_series_url,
            "site": self._current_site,
            "entry": self.entry.text(),
            "entry_error": self._entry_error,
            "latest_build": self._latest_build if self._latest_build > version.BUILD else 0,
            "sites": [
                {
                    "site": site,
                    "enabled": bool(self.settings_state.get(site, False)),
                    "cache": bool(self.settings_state.get(f"{site}_cache", False)),
                    "titles": len(self._site_urls.get(site, ())),
                    "loading": site in self._fetchers and self._fetchers[site].isRunning(),
                }
                for site in site_mirrors.SITE_MIRRORS
            ],
        }
        status_label = getattr(content, "status_label", None)
        if status_label is not None and status_label.text():
            context["page_status"] = status_label.text()
        if content is not None and hasattr(content, "get_selected_urls"):
            try:
                context["selection"] = _selection_text(content.get_selected_urls())
            except Exception as exc:
                context["selection"] = f"could not be read: {exc!r}"
        return context

    def _show_bug_report_result(self, path: Path | None, error: str) -> None:
        """Tell the user where the report is - or why there is none.

        A toast that stays until closed: the path is there to be read, copied
        or opened, but nothing waits for it.
        """
        if path is None:
            self.toasts.show(f"{tr('Could not save the bug report:')}\n{error}",
                             title=tr("Bug report"), kind="error", key="bug-report",
                             timeout_ms=0)
            return
        self.toasts.show(
            f"{path}\n\n" + tr("Send this file along with a short description of what went wrong."),
            title=tr("Bug report saved"), kind="success", key="bug-report", timeout_ms=0,
            actions=[
                (tr("Open folder"), lambda: _reveal_in_explorer(path)),
                (tr("Copy path"), lambda: QtGui.QGuiApplication.clipboard().setText(str(path))),
            ],
        )

    # ------------------------------------------------------------------
    # Autocomplete
    # ------------------------------------------------------------------

    def _on_completion_activated(self, url: str):
        # The model stores URLs directly - no reverse lookup needed.
        # Defer one event-loop tick so our setText fires after the completer's
        # own insertion, guaranteeing the URL value wins.
        QtCore.QTimer.singleShot(0, lambda: self._apply_completion(url))

    def _apply_completion(self, url: str):
        self.entry.setText(url)
        self.entry.setCursorPosition(len(url))
        self._clear_entry_error()

    # Most suggestions the popup will ever show at once.  A single letter can
    # match tens of thousands of titles, and handing all of them to the popup is
    # what made typing lag: the user only ever sees about ten rows, and the
    # buckets below are ordered by relevance, so anything past this is noise
    # that costs time to build.  Narrowing the query is what surfaces the rest.
    MAX_COMPLETIONS = 10000

    def _search_entries(self) -> list[tuple[str, str, tuple[str, ...]]]:
        """``(url, primary_lower, alt_titles_lower)`` for every searchable title.

        Lower-casing 36k titles takes ~15ms, which is fine once but not on every
        keystroke, so the result is cached until the titles themselves change
        (see :meth:`_invalidate_search_entries`).

        A URL whose title list is empty is deliberately left out: that is how a
        site says "this link is mine, but do not offer it as its own row".
        anikototv uses it for the seasons it folds into one series - the series
        is searched for once, while each season's own address stays a link the
        app recognises and routes.
        """
        if self._search_index is None:
            self._search_index = [
                (url, titles[0].lower(), tuple(t.lower() for t in titles[1:]))
                for url, titles in self._url_titles.items()
                if titles
            ]
        return self._search_index

    def _invalidate_search_entries(self) -> None:
        """Drop the cached search index; the next search rebuilds it."""
        self._search_index = None

    def update_completions(self, text: str):
        text = text.strip()
        if not text:
            self.completer.popup().hide()
            return

        text_lower = text.lower()

        # Five priority buckets:
        #   b0 - exact match on primary title
        #   b1 - primary title starts with the query
        #   b2 - an alt title starts with the query
        #   b3 - query appears anywhere in the primary title
        #   b4 - query appears anywhere in an alt title
        #
        # Each bucket stores URLs (the model's item strings).  Using URLs as
        # keys means two sites that share the same title both appear as
        # distinct rows - no title-based deduplication is needed.
        b0, b1, b2, b3, b4 = [], [], [], [], []

        for url, first_lower, others_lower in self._search_entries():
            if first_lower == text_lower:
                b0.append(url)
            elif first_lower.startswith(text_lower):
                b1.append(url)
            elif any(t.startswith(text_lower) for t in others_lower):
                b2.append(url)
            elif text_lower in first_lower:
                b3.append(url)
            elif any(text_lower in t for t in others_lower):
                b4.append(url)

        # Take whole buckets in priority order, stopping at the cap - so the
        # rows that do show are always the best matches, not an arbitrary slice.
        results: list[str] = []
        for bucket in (b0, b1, b2, b3, b4):
            results += bucket
            if len(results) >= self.MAX_COMPLETIONS:
                results = results[: self.MAX_COMPLETIONS]
                break

        self.completer_model.setStringList(results)

        if results:
            self.completer.complete()

    # ------------------------------------------------------------------
    # Title fetching
    # ------------------------------------------------------------------

    def _start_fetch(self, site: str, force: bool = False) -> None:
        """Spawn a background TitleFetcher for *site* (no-op if one is already running).

        Cache-first behaviour when caching is enabled for *site*:
          - If a valid (non-stale) cache file exists the titles are loaded
            immediately and no network request is made.
          - If the cache exists but has expired the cached titles are loaded
            right away (so the search bar is usable instantly) and a background
            fetch is still started to refresh them.
          - If no cache file exists a normal background fetch is performed.

        Pass ``force=True`` to always run a network fetch even when the cache is
        fresh (e.g. after a manual search-bar re-enable).  The cache is still
        pre-loaded so completions are available instantly while the fetch runs.
        """
        if site in self._fetchers and self._fetchers[site].isRunning():
            return

        if self.settings_state.get(f"{site}_cache", False):
            payload = cache_manager.load_cache(site)
            if payload:
                # Make titles available immediately from cache
                self._apply_titles(site, payload.get("data", {}))
                if not force:
                    cache_days = self.settings_state.get("cache_days", 7)
                    if not cache_manager.is_stale(payload, cache_days):
                        return  # Cache is fresh - skip the network request entirely

        # Network fetch (no cache, stale cache, or forced refresh)
        fetcher = TitleFetcher(site, self)
        fetcher.titles_ready.connect(self._on_titles_ready)
        # Built-in finished (after run() returns): drop the thread from the
        # registry and delete it so finished fetchers don't accumulate.
        fetcher.finished.connect(self._on_fetcher_thread_finished)
        self._fetchers[site] = fetcher
        self._fetch_status.add(site)
        fetcher.start()

    def _apply_titles(self, site: str, data: dict, from_scrape: bool = False) -> None:
        """Insert a {url: titles} mapping into the live lookup tables for *site*.

        Called both when loading from cache (synchronously in the main thread)
        and from _on_titles_ready (after a live scrape).  Pass ``from_scrape=True``
        in the latter case so _on_cache_toggle knows the data is fresh.
        """
        if from_scrape:
            self._scraped_sites.add(site)
        self._site_urls[site] = set(data.keys())
        for url, titles in data.items():
            self._url_titles[url] = titles
            self._url_to_site[url] = site
        self._invalidate_search_entries()

    def _on_titles_ready(self, site: str, data: dict):
        """Slot called in the main thread when a TitleFetcher finishes."""
        # Clear whatever was loaded before (live data or stale cache)
        self._remove_site_titles(site)
        self._fetch_status.remove(site)
        # Discard results if the site was toggled off while we were fetching
        if not self.settings_state.get(site, False):
            return
        self._apply_titles(site, data, from_scrape=True)
        # Persist the fresh results when caching is enabled for this site
        if data and self.settings_state.get(f"{site}_cache", False):
            cache_manager.save_cache(site, data)

    def _on_fetcher_thread_finished(self) -> None:
        """Drop a finished TitleFetcher from the registry and delete it.

        Connected to the thread's built-in ``finished`` (fired once run() has
        returned), so the QThread object is freed instead of lingering as a
        child for the rest of the session.
        """
        fetcher = self.sender()
        if fetcher is None:
            return
        for site, existing in list(self._fetchers.items()):
            if existing is fetcher:
                del self._fetchers[site]
                break
        fetcher.deleteLater()

    def _remove_site_titles(self, site: str):
        """Remove every title that belongs to *site* from all lookup structures."""
        self._scraped_sites.discard(site)
        for url in self._site_urls.pop(site, set()):
            self._url_titles.pop(url, None)
            self._url_to_site.pop(url, None)
        self._invalidate_search_entries()

    def _on_site_toggle(self, site: str, enabled: bool):
        """Called by SettingsPage whenever a website toggle changes."""
        if enabled:
            self._start_fetch(site, force=self._initialized)
        else:
            self._remove_site_titles(site)

    def _on_cache_toggle(self, site: str, enabled: bool):
        """Called by SettingsPage whenever a site's cache toggle changes.

        When the user switches caching ON and titles for that site were freshly
        scraped during this session (not just loaded from an existing cache file),
        write them to disk immediately so the next startup can skip the scrape.
        No action is needed when caching is turned off - the existing cache file
        is left intact and will simply be ignored.
        """
        if not enabled:
            return
        # Only persist if the in-memory data actually came from a live scrape.
        # Titles loaded from the cache file must not reset the cache timestamp.
        if site not in self._scraped_sites:
            return
        urls = self._site_urls.get(site, set())
        if not urls:
            return  # Nothing in memory yet; cache will be written after the next fetch
        data = {url: self._url_titles[url] for url in urls if url in self._url_titles}
        if data:
            cache_manager.save_cache(site, data)

    def _on_fetch_status_updated(self, text: str):
        """Slot wired to FetchStatusTracker.updated - shown in the status bar."""
        self.footer.set_fetch_status(text)