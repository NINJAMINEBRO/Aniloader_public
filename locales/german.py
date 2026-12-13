"""German interface texts - see i18n.py for how they are used."""

TRANSLATIONS: dict[str, str] = {
    # --- Main window --------------------------------------------------------
    "Settings": "Einstellungen",
    "Update": "Update",
    "Update to {build}": "Update auf {build}",
    "Installed build: {build}": "Installierter Build: {build}",
    "Available build: {build}": "Verfügbarer Build: {build}",
    "Type something...": "Etwas eingeben...",
    "Confirm": "Bestätigen",
    "Back": "Zurück",
    "Under Development": "In Entwicklung",
    "Invalid URL": "Ungültige URL",
    "No enabled providers or languages for this site": "Keine aktivierten Anbieter oder Sprachen für diese Seite",
    "No enabled providers for this site": "Keine aktivierten Anbieter für diese Seite",
    "No enabled languages for this site": "Keine aktivierten Sprachen für diese Seite",
    "fetching titles: {sites}": "Titel werden geladen: {sites}",

    # --- Updating -----------------------------------------------------------
    "Update Aniloader": "Aniloader aktualisieren",
    "Update from build {installed} to {available}?": "Von Build {installed} auf {available} aktualisieren?",
    "The new version is downloaded and started, and this one is removed once it has closed.":
        "Die neue Version wird heruntergeladen und gestartet, diese hier wird entfernt, sobald sie geschlossen ist.",
    "{downloading} download(s) in progress and {queued} queued will be cancelled.  Part-finished episodes are deleted and can be queued again after the restart.":
        "{downloading} laufende und {queued} wartende Download(s) werden abgebrochen.  Halb fertige Folgen werden gelöscht und können nach dem Neustart erneut eingereiht werden.",
    "Yes": "Ja",
    "No": "Nein",
    "Downloading…": "Wird heruntergeladen…",
    "Update failed": "Update fehlgeschlagen",
    "Could not install the update:": "Das Update konnte nicht installiert werden:",
    "No release has been published yet.": "Es wurde noch kein Release veröffentlicht.",
    "The version file lists a newer build, but there is no release to download from.":
        "Die Versionsdatei nennt einen neueren Build, aber es gibt kein Release zum Herunterladen.",
    "The newest release has no .exe attached, so there is nothing to install.":
        "Am neuesten Release hängt keine .exe, es gibt also nichts zu installieren.",
    "The download ended early - check your connection and try again.":
        "Der Download wurde vorzeitig beendet - prüfe deine Verbindung und versuche es erneut.",
    "The download failed - check your connection and try again.":
        "Der Download ist fehlgeschlagen - prüfe deine Verbindung und versuche es erneut.",
    "Could not save the download:": "Der Download konnte nicht gespeichert werden:",
    "Could not download the update:": "Das Update konnte nicht heruntergeladen werden:",
    "Could not clear the previous build at:": "Der vorherige Build konnte nicht entfernt werden:",
    "Delete that file and try again.": "Lösche diese Datei und versuche es erneut.",
    "Could not move the current build aside:": "Der aktuelle Build konnte nicht beiseitegelegt werden:",
    "Updating needs write access to the app's folder.":
        "Zum Aktualisieren wird Schreibzugriff auf den Ordner der App benötigt.",
    "Could not install the new build:": "Der neue Build konnte nicht installiert werden:",
    "The update installed but would not start:": "Das Update wurde installiert, startet aber nicht:",
    "Start it yourself from:": "Starte es selbst von hier:",
    "The update installed but stopped immediately after starting (exit code {code}).":
        "Das Update wurde installiert, hat sich aber direkt nach dem Start beendet (Exit-Code {code}).",

    # --- Download panels ----------------------------------------------------
    "(retry {count}/{limit})": "(Wiederholung {count}/{limit})",
    "ffmpeg not found - install it and add it to your PATH, then retry":
        "ffmpeg nicht gefunden - installiere es, füge es deinem PATH hinzu und versuche es erneut",
    "already downloaded - skipping": "bereits heruntergeladen - wird übersprungen",
    "could not create folder {folder}: {error}": "Ordner {folder} konnte nicht erstellt werden: {error}",
    "skipped: {language} / {provider} not available": "übersprungen: {language} / {provider} nicht verfügbar",
    "Trying {combination}": "Versuche {combination}",
    "error with {provider}: {error}": "Fehler bei {provider}: {error}",

    # --- Shutdown warning ---------------------------------------------------
    "All downloads are finished.": "Alle Downloads sind fertig.",
    "The PC will shut down in {seconds} seconds.": "Der PC fährt in {seconds} Sekunden herunter.",
    "The PC will shut down in 1 second.": "Der PC fährt in 1 Sekunde herunter.",
    "Cancel shutdown": "Herunterfahren abbrechen",
    "Closing this window lets the shutdown go ahead.":
        "Schließt du dieses Fenster, fährt der PC trotzdem herunter.",
    "Could not cancel the shutdown - run {command} to stop it.":
        "Das Herunterfahren konnte nicht abgebrochen werden - führe {command} aus, um es zu stoppen.",

    # --- Series pages -------------------------------------------------------
    "From:": "Von:",
    "To:": "Bis:",
    "Fetching seasons…": "Staffeln werden geladen…",
    "No episodes found": "Keine Folgen gefunden",
    "Error: {message}": "Fehler: {message}",
    "Ep. {number} - {title}": "Folge {number} - {title}",
    "Ep. {number} - {title}  (Overall: {overall})": "Folge {number} - {title}  (Gesamt: {overall})",
    "Movie {number} - {title}": "Film {number} - {title}",
    "Episode {number}": "Folge {number}",
    "{count} episode": "{count} Folge",
    "{count} episodes": "{count} Folgen",
    "up to {quality} (hanime.tv doesn't serve 1080p without an account)":
        "bis {quality} (hanime.tv liefert 1080p nur mit Konto)",
    "This doesn't look like a hanime.tv video link.": "Das sieht nicht nach einem hanime.tv-Videolink aus.",
    "aniworld.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "aniworld.to hat die Anfrage abgelehnt (HTTP 403) und auch der Browser-Fallback kam nicht durch",
    "s.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "s.to hat die Anfrage abgelehnt (HTTP 403) und auch der Browser-Fallback kam nicht durch",
    "Language: {names}": "Sprache: {names}",
    "No animepahe language enabled - showing subtitles. Pick one in Settings → Languages":
        "Keine animepahe-Sprache aktiviert - Untertitel werden angezeigt. Wähle eine unter Einstellungen → Sprachen",
    "Only available as {languages} - switch it on in Settings → Languages":
        "Nur als {languages} verfügbar - aktiviere es unter Einstellungen → Sprachen",
    "no {language}": "{language} fehlt",
    "not on animepahe": "nicht auf animepahe",
    "animepahe does not have season {seasons}": "animepahe hat Staffel {seasons} nicht",
    "animepahe does not have seasons {seasons}": "animepahe hat die Staffeln {seasons} nicht",
    "starts at episode {number}": "beginnt bei Folge {number}",
    "missing episode {numbers}": "fehlende Folge {numbers}",
    "missing episodes {numbers}": "fehlende Folgen {numbers}",
    "+{count} more": "+{count} weitere",
    "Japanese · Sub": "Japanisch · Untertitel",

    # --- Settings -----------------------------------------------------------
    "General": "Allgemein",
    "Search bars": "Suchleisten",
    "Providers": "Anbieter",
    "Languages": "Sprachen",
    "Support": "Support",
    "App language:": "App-Sprache:",
    "Restart Aniloader to switch to this language.": "Starte Aniloader neu, um zu dieser Sprache zu wechseln.",
    "Theme:": "Design:",
    "Dark": "Dunkel",
    "Light": "Hell",
    "Neon": "Neon",
    "Neon color:": "Neonfarbe:",
    "Aqua": "Aqua",
    "Green": "Grün",
    "Pink": "Pink",
    "Purple": "Lila",
    "Orange": "Orange",
    "Yellow": "Gelb",
    "Blue": "Blau",
    "Red": "Rot",
    "White": "Weiß",
    "Max quality:": "Max. Qualität:",
    "Min quality:": "Min. Qualität:",
    "Shutdown when done": "Herunterfahren, wenn fertig",
    "ON": "AN",
    "OFF": "AUS",
    "Simultaneous DLs:": "Gleichzeitige DLs:",
    "More than 4 at once can cause occasional quality drops on some hosts - 3-4 is recommended.":
        "Mehr als 4 gleichzeitig können bei manchen Hostern gelegentlich die Qualität senken - 3-4 werden empfohlen.",
    "Download delay:": "Download-Verzögerung:",
    "Retries:": "Wiederholungen:",
    "Set Download Path": "Download-Pfad festlegen",
    "No path set": "Kein Pfad festgelegt",
    "Select Download Folder": "Download-Ordner auswählen",
    "Open Download Folder": "Download-Ordner öffnen",
    "Could not open the download folder:": "Der Download-Ordner konnte nicht geöffnet werden:",
    "Check that it still exists and that its drive is connected, or set a new download path.":
        "Prüfe, ob er noch existiert und sein Laufwerk angeschlossen ist, oder lege einen neuen Download-Pfad fest.",
    "Website": "Website",
    "Search bar": "Suchleiste",
    "Caching": "Cache",
    "Cache duration:": "Cache-Dauer:",
    "days": "Tage",
    "Drag to reorder  ·  click to toggle": "Ziehen zum Sortieren  ·  Klicken zum Umschalten",
    "Need help, found a bug or have an idea?  Get in touch on Discord, or find the source code and the latest version below.":
        "Brauchst du Hilfe, hast du einen Fehler gefunden oder eine Idee?  Melde dich auf Discord, oder finde unten den Quellcode und die neueste Version.",
    "Questions, bug reports and announcements": "Fragen, Fehlermeldungen und Ankündigungen",
    "Source code and releases": "Quellcode und Releases",
    "Official download page": "Offizielle Download-Seite",

    # --- Bug report (F12, Settings → Support) -------------------------------
    "Create bug report (F12)": "Fehlerbericht erstellen (F12)",
    "Download not working?  Press F12 anywhere in Aniloader, or click below, to save a bug report in the program folder - then send that file along with your message.":
        "Ein Download funktioniert nicht?  Drück irgendwo in Aniloader F12 oder klick unten, um einen Fehlerbericht im Programmordner zu speichern - und schick diese Datei dann mit deiner Nachricht.",
    "Bug report saved": "Fehlerbericht gespeichert",
    "Send this file along with a short description of what went wrong.":
        "Schick diese Datei mit einer kurzen Beschreibung, was schiefgelaufen ist.",
    "Open folder": "Ordner öffnen",
    "Bug report": "Fehlerbericht",
    "Could not save the bug report:": "Der Fehlerbericht konnte nicht gespeichert werden:",

    # --- Downloads (main page) ----------------------------------------------
    "Search for a series, or paste a link": "Suche nach einer Serie oder füge einen Link ein",
    "Downloading": "Aktiv",
    "Pending": "Ausstehend",
    "Failed": "Fehlgeschlagen",
    "Nothing downloading": "Keine aktiven Downloads",
    "Search for a series above, pick its episodes and confirm - the downloads show up here.":
        "Suche oben nach einer Serie, wähle die Folgen aus und bestätige - die Downloads erscheinen dann hier.",
    "The queue is empty": "Die Warteschlange ist leer",
    "Episodes wait here until a download slot is free.":
        "Folgen warten hier, bis ein Download-Platz frei wird.",
    "Starting…": "Startet…",
    "Cancelling…": "Wird abgebrochen…",
    "Retry {count}/{limit}": "Wiederholung {count}/{limit}",
    "Cancel download": "Download abbrechen",
    "Remove from queue": "Aus der Warteschlange entfernen",
    "Clear queue": "Warteschlange leeren",
    "Remove every waiting episode from the queue":
        "Alle wartenden Folgen aus der Warteschlange entfernen",
    "Queued {count} episodes": "{count} Folgen eingereiht",
    "Queued 1 episode": "1 Folge eingereiht",
    "Nothing new to download": "Nichts Neues zum Herunterladen",
    "{count} already downloaded": "{count} bereits heruntergeladen",
    "{count} already queued": "{count} bereits in der Warteschlange",
    "Removed from the queue": "Aus der Warteschlange entfernt",
    "Queue cleared": "Warteschlange geleert",
    "{count} episodes removed": "{count} Folgen entfernt",
    "1 episode removed": "1 Folge entfernt",
    "Undo": "Rückgängig",

    # --- Failed downloads ---------------------------------------------------
    "No failed downloads": "Keine fehlgeschlagenen Downloads",
    "Downloads that run out of retries show up here, with what went wrong and a way to retry them.":
        "Downloads, deren Wiederholungen aufgebraucht sind, erscheinen hier - mit dem Grund und der Möglichkeit, sie erneut zu versuchen.",
    "Select a failed download to see what went wrong.":
        "Wähle einen fehlgeschlagenen Download aus, um zu sehen, was schiefgelaufen ist.",
    "Retry": "Wiederholen",
    "Retry all": "Alle wiederholen",
    "Queue every failed download again, first":
        "Alle fehlgeschlagenen Downloads erneut einreihen - an erster Stelle",
    "Retry selected": "Auswahl wiederholen",
    "Retry {count}": "{count} wiederholen",
    "Dismiss": "Verwerfen",
    "Dismiss selected": "Auswahl verwerfen",
    "Dismiss {count}": "{count} verwerfen",
    "Clear list": "Liste leeren",
    "Remove every entry from the Failed list": "Alle Einträge aus der Fehlerliste entfernen",
    "Copy link": "Link kopieren",
    "Copy links": "Links kopieren",
    "Copy error": "Fehler kopieren",
    "Copies the error and the log of the attempt, in English - for a bug report or a message asking for help":
        "Kopiert den Fehler und das Protokoll des Versuchs, auf Englisch - für einen Fehlerbericht oder eine Bitte um Hilfe",
    "Technical details": "Technische Details",
    "Failed at": "Fehlgeschlagen am",
    "Attempts": "Versuche",
    "{run} of {allowed}": "{run} von {allowed}",
    "Saving to": "Speicherort",
    "Episode page": "Folgenseite",
    "The host said: {detail}": "Der Host meldete: {detail}",
    "{count} downloads selected": "{count} Downloads ausgewählt",
    "Yesterday, {time}": "Gestern, {time}",
    "Link copied": "Link kopiert",
    "{count} links copied": "{count} Links kopiert",
    "Error details copied": "Fehlerdetails kopiert",
    "Retrying {count} downloads first": "{count} Downloads werden zuerst wiederholt",
    "Retrying the download first": "Der Download wird zuerst wiederholt",
    "Nothing to retry": "Nichts zu wiederholen",
    "Enable a provider and a language for {sites} in Settings to retry the rest.":
        "Aktiviere in den Einstellungen einen Anbieter und eine Sprache für {sites}, um den Rest zu wiederholen.",
    "{count} can no longer be downloaded with this version.":
        "{count} können mit dieser Version nicht mehr heruntergeladen werden.",
    "Dismissed": "Verworfen",
    "{count} dismissed": "{count} verworfen",
    "Failed list cleared": "Fehlerliste geleert",
    "{count} entries removed": "{count} Einträge entfernt",
    "1 entry removed": "1 Eintrag entfernt",
    "Download failed": "Download fehlgeschlagen",
    "{count} downloads failed": "{count} Downloads fehlgeschlagen",
    "Latest: {episode} - {reason}": "Zuletzt: {episode} - {reason}",
    "View": "Anzeigen",

    # --- Why a download failed (Failed list) --------------------------------
    "Cancelled": "Abgebrochen",
    "You cancelled this download. Retry to start it again.":
        "Du hast diesen Download abgebrochen. Wiederhole ihn, um ihn neu zu starten.",
    "ffmpeg not found": "ffmpeg nicht gefunden",
    "Put ffmpeg.exe next to Aniloader, or install ffmpeg and add it to your PATH.":
        "Lege ffmpeg.exe neben Aniloader oder installiere ffmpeg und füge es zum PATH hinzu.",
    "Nothing enabled to try": "Nichts zum Ausprobieren aktiviert",
    "Enable at least one of this website's providers and languages in Settings.":
        "Aktiviere in den Einstellungen mindestens einen Anbieter und eine Sprache dieser Website.",
    "Could not save the file": "Die Datei konnte nicht gespeichert werden",
    "Check that the download folder exists, can be written to and has free space.":
        "Prüfe, ob der Download-Ordner existiert, beschreibbar ist und genug freien Speicher hat.",
    "Unexpected error": "Unerwarteter Fehler",
    "Something went wrong inside Aniloader. Press F12 to save a bug report and send it in.":
        "In Aniloader ist etwas schiefgelaufen. Drücke F12, um einen Fehlerbericht zu speichern, und schick ihn ein.",
    "Access denied by the host (403)": "Zugriff vom Host verweigert (403)",
    "The stream link expired or the host refused it. Retrying later usually works.":
        "Der Stream-Link ist abgelaufen oder der Host hat ihn abgelehnt. Ein späterer Versuch klappt meistens.",
    "Video not found on the host (404)": "Video beim Host nicht gefunden (404)",
    "The host no longer has this video. Enabling more providers in Settings may help.":
        "Der Host hat dieses Video nicht mehr. Weitere Anbieter in den Einstellungen zu aktivieren, kann helfen.",
    "Too many requests (429)": "Zu viele Anfragen (429)",
    "The host is limiting downloads. Raise the download delay in Settings → General, then retry.":
        "Der Host begrenzt Downloads. Erhöhe die Download-Verzögerung unter Einstellungen → Allgemein und versuche es dann erneut.",
    "Network error": "Netzwerkfehler",
    "The connection failed or timed out. Check your internet connection and retry.":
        "Die Verbindung ist fehlgeschlagen oder hat zu lange gedauert. Prüfe deine Internetverbindung und versuche es erneut.",
    "No link for your languages and providers": "Kein Link für deine Sprachen und Anbieter",
    "This episode is not offered in the languages and providers you enabled. Enable more of them in Settings.":
        "Diese Folge gibt es nicht in den Sprachen und bei den Anbietern, die du aktiviert hast. Aktiviere weitere in den Einstellungen.",
    "No working stream found": "Kein funktionierender Stream gefunden",
    "Every link was tried, but none could be downloaded in your quality range. Retry later, or widen the range or enable more providers.":
        "Alle Links wurden versucht, aber keiner ließ sich in deinem Qualitätsbereich herunterladen. Versuche es später erneut, erweitere den Bereich oder aktiviere mehr Anbieter.",
    "See the technical details, or press F12 to save a bug report.":
        "Sieh dir die technischen Details an oder drücke F12, um einen Fehlerbericht zu speichern.",

    # --- Status bar and messages --------------------------------------------
    "{count} downloading": "{count} aktiv",
    "{count} pending": "{count} ausstehend",
    "{count} failed": "{count} fehlgeschlagen",
    "Show the failed downloads": "Fehlgeschlagene Downloads anzeigen",
    "Try again": "Erneut versuchen",
    "Close": "Schließen",
    "Copy path": "Pfad kopieren",

    # --- Download languages (Settings → Languages, download progress) -------
    "Japanese · English Sub": "Japanisch · Englische Untertitel",
    "English Dub": "Englische Synchro",
    "Japanese · German Sub": "Japanisch · Deutsche Untertitel",
    "German Dub": "Deutsche Synchro",
    "Japanese · Portuguese (Brazil) Sub": "Japanisch · Portugiesische Untertitel (Brasilien)",
    "Japanese · Spanish Sub": "Japanisch · Spanische Untertitel",
    "Japanese · Spanish (Latin America) Sub": "Japanisch · Spanische Untertitel (Lateinamerika)",
    "Japanese · French Sub": "Japanisch · Französische Untertitel",
    "Japanese · Indonesian Sub": "Japanisch · Indonesische Untertitel",
    "Japanese · Thai Sub": "Japanisch · Thailändische Untertitel",
    "Japanese · Vietnamese Sub": "Japanisch · Vietnamesische Untertitel",
}
