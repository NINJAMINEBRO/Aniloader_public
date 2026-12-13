"""French interface texts - see i18n.py for how they are used."""

TRANSLATIONS: dict[str, str] = {
    # --- Main window --------------------------------------------------------
    "Settings": "Paramètres",
    "Update": "Mise à jour",
    "Update to {build}": "Mettre à jour vers {build}",
    "Installed build: {build}": "Version installée : {build}",
    "Available build: {build}": "Version disponible : {build}",
    "Type something...": "Tapez quelque chose...",
    "Confirm": "Confirmer",
    "Back": "Retour",
    "Under Development": "En développement",
    "Invalid URL": "URL invalide",
    "No enabled providers or languages for this site": "Aucun fournisseur ni aucune langue activés pour ce site",
    "No enabled providers for this site": "Aucun fournisseur activé pour ce site",
    "No enabled languages for this site": "Aucune langue activée pour ce site",
    "fetching titles: {sites}": "récupération des titres : {sites}",

    # --- Updating -----------------------------------------------------------
    "Update Aniloader": "Mettre à jour Aniloader",
    "Update from build {installed} to {available}?": "Passer de la version {installed} à la version {available} ?",
    "The new version is downloaded and started, and this one is removed once it has closed.":
        "La nouvelle version est téléchargée et lancée, et celle-ci est supprimée une fois fermée.",
    "{downloading} download(s) in progress and {queued} queued will be cancelled.  Part-finished episodes are deleted and can be queued again after the restart.":
        "{downloading} téléchargement(s) en cours et {queued} en attente seront annulés.  Les épisodes à moitié téléchargés sont supprimés et pourront être remis en file d'attente après le redémarrage.",
    "Yes": "Oui",
    "No": "Non",
    "Downloading…": "Téléchargement…",
    "Update failed": "Échec de la mise à jour",
    "Could not install the update:": "Impossible d'installer la mise à jour :",
    "No release has been published yet.": "Aucune version n'a encore été publiée.",
    "The version file lists a newer build, but there is no release to download from.":
        "Le fichier de version indique une version plus récente, mais aucune publication n'est disponible au téléchargement.",
    "The newest release has no .exe attached, so there is nothing to install.":
        "La dernière publication ne contient pas de .exe, il n'y a donc rien à installer.",
    "The download ended early - check your connection and try again.":
        "Le téléchargement s'est arrêté trop tôt - vérifiez votre connexion et réessayez.",
    "The download failed - check your connection and try again.":
        "Le téléchargement a échoué - vérifiez votre connexion et réessayez.",
    "Could not save the download:": "Impossible d'enregistrer le téléchargement :",
    "Could not download the update:": "Impossible de télécharger la mise à jour :",
    "Could not clear the previous build at:": "Impossible de supprimer la version précédente :",
    "Delete that file and try again.": "Supprimez ce fichier et réessayez.",
    "Could not move the current build aside:": "Impossible de mettre de côté la version actuelle :",
    "Updating needs write access to the app's folder.":
        "La mise à jour nécessite un accès en écriture au dossier de l'application.",
    "Could not install the new build:": "Impossible d'installer la nouvelle version :",
    "The update installed but would not start:": "La mise à jour est installée mais ne démarre pas :",
    "Start it yourself from:": "Lancez-la vous-même depuis :",
    "The update installed but stopped immediately after starting (exit code {code}).":
        "La mise à jour est installée mais s'est arrêtée juste après le démarrage (code de sortie {code}).",

    # --- Download panels ----------------------------------------------------
    "(retry {count}/{limit})": "(nouvel essai {count}/{limit})",
    "ffmpeg not found - install it and add it to your PATH, then retry":
        "ffmpeg introuvable - installez-le, ajoutez-le à votre PATH, puis réessayez",
    "already downloaded - skipping": "déjà téléchargé - ignoré",
    "could not create folder {folder}: {error}": "impossible de créer le dossier {folder} : {error}",
    "skipped: {language} / {provider} not available": "ignoré : {language} / {provider} non disponible",
    "Trying {combination}": "Essai : {combination}",
    "error with {provider}: {error}": "erreur avec {provider} : {error}",

    # --- Shutdown warning ---------------------------------------------------
    "All downloads are finished.": "Tous les téléchargements sont terminés.",
    "The PC will shut down in {seconds} seconds.": "Le PC va s'éteindre dans {seconds} secondes.",
    "The PC will shut down in 1 second.": "Le PC va s'éteindre dans 1 seconde.",
    "Cancel shutdown": "Annuler l'arrêt",
    "Closing this window lets the shutdown go ahead.":
        "Si vous fermez cette fenêtre, le PC s'éteindra quand même.",
    "Could not cancel the shutdown - run {command} to stop it.":
        "Impossible d'annuler l'arrêt - exécutez {command} pour l'annuler.",

    # --- Series pages -------------------------------------------------------
    "From:": "De :",
    "To:": "À :",
    "Fetching seasons…": "Récupération des saisons…",
    "No episodes found": "Aucun épisode trouvé",
    "Error: {message}": "Erreur : {message}",
    "Ep. {number} - {title}": "Ép. {number} - {title}",
    "Ep. {number} - {title}  (Overall: {overall})": "Ép. {number} - {title}  (Total : {overall})",
    "Movie {number} - {title}": "Film {number} - {title}",
    "Episode {number}": "Épisode {number}",
    "{count} episode": "{count} épisode",
    "{count} episodes": "{count} épisodes",
    "up to {quality} (hanime.tv doesn't serve 1080p without an account)":
        "jusqu'à {quality} (hanime.tv ne fournit pas le 1080p sans compte)",
    "This doesn't look like a hanime.tv video link.": "Ceci ne ressemble pas à un lien vidéo hanime.tv.",
    "aniworld.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "aniworld.to a refusé la requête (HTTP 403) et le navigateur de secours n'a pas pu passer non plus",
    "s.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "s.to a refusé la requête (HTTP 403) et le navigateur de secours n'a pas pu passer non plus",
    "Language: {names}": "Langue : {names}",
    "No animepahe language enabled - showing subtitles. Pick one in Settings → Languages":
        "Aucune langue animepahe activée - affichage en sous-titré. Choisissez-en une dans Paramètres → Langues",
    "Only available as {languages} - switch it on in Settings → Languages":
        "Disponible uniquement en {languages} - activez-la dans Paramètres → Langues",
    "no {language}": "sans {language}",
    "not on animepahe": "pas sur animepahe",
    "animepahe does not have season {seasons}": "animepahe n'a pas la saison {seasons}",
    "animepahe does not have seasons {seasons}": "animepahe n'a pas les saisons {seasons}",
    "starts at episode {number}": "commence à l'épisode {number}",
    "missing episode {numbers}": "épisode manquant {numbers}",
    "missing episodes {numbers}": "épisodes manquants {numbers}",
    "+{count} more": "+{count} autres",
    "Japanese · Sub": "Japonais · Sous-titré",

    # --- Settings -----------------------------------------------------------
    "General": "Général",
    "Search bars": "Barres de recherche",
    "Providers": "Fournisseurs",
    "Languages": "Langues",
    "Support": "Assistance",
    "App language:": "Langue de l'app :",
    "Restart Aniloader to switch to this language.": "Redémarrez Aniloader pour passer à cette langue.",
    "Theme:": "Thème :",
    "Dark": "Sombre",
    "Light": "Clair",
    "Neon": "Néon",
    "Neon color:": "Couleur néon :",
    "Aqua": "Aqua",
    "Green": "Vert",
    "Pink": "Rose",
    "Purple": "Violet",
    "Orange": "Orange",
    "Yellow": "Jaune",
    "Blue": "Bleu",
    "Red": "Rouge",
    "White": "Blanc",
    "Max quality:": "Qualité max. :",
    "Min quality:": "Qualité min. :",
    "Shutdown when done": "Éteindre une fois terminé",
    "ON": "OUI",
    "OFF": "NON",
    "Simultaneous DLs:": "Téléch. simultanés :",
    "More than 4 at once can cause occasional quality drops on some hosts - 3-4 is recommended.":
        "Plus de 4 à la fois peut parfois faire baisser la qualité chez certains hébergeurs - 3-4 est recommandé.",
    "Download delay:": "Délai entre téléch. :",
    "Retries:": "Nouvelles tentatives :",
    "Set Download Path": "Choisir le dossier de téléchargement",
    "No path set": "Aucun dossier choisi",
    "Select Download Folder": "Choisir le dossier de téléchargement",
    "Open Download Folder": "Ouvrir le dossier de téléchargement",
    "Could not open the download folder:": "Impossible d'ouvrir le dossier de téléchargement :",
    "Check that it still exists and that its drive is connected, or set a new download path.":
        "Vérifiez qu'il existe toujours et que son disque est connecté, ou choisissez un autre dossier de téléchargement.",
    "Website": "Site",
    "Search bar": "Barre de recherche",
    "Caching": "Cache",
    "Cache duration:": "Durée du cache :",
    "days": "jours",
    "Drag to reorder  ·  click to toggle": "Glissez pour réordonner  ·  cliquez pour activer",
    "Need help, found a bug or have an idea?  Get in touch on Discord, or find the source code and the latest version below.":
        "Besoin d'aide, un bug à signaler ou une idée ?  Contactez-moi sur Discord, ou trouvez ci-dessous le code source et la dernière version.",
    "Questions, bug reports and announcements": "Questions, rapports de bugs et annonces",
    "Source code and releases": "Code source et versions",
    "Official download page": "Page de téléchargement officielle",

    # --- Bug report (F12, Settings → Support) -------------------------------
    "Create bug report (F12)": "Créer un rapport de bug (F12)",
    "Download not working?  Press F12 anywhere in Aniloader, or click below, to save a bug report in the program folder - then send that file along with your message.":
        "Un téléchargement ne fonctionne pas ?  Appuyez sur F12 n'importe où dans Aniloader, ou cliquez ci-dessous, pour enregistrer un rapport de bug dans le dossier du programme - puis envoyez ce fichier avec votre message.",
    "Bug report saved": "Rapport de bug enregistré",
    "Send this file along with a short description of what went wrong.":
        "Envoyez ce fichier avec une courte description de ce qui n'a pas fonctionné.",
    "Open folder": "Ouvrir le dossier",
    "Bug report": "Rapport de bug",
    "Could not save the bug report:": "Impossible d'enregistrer le rapport de bug :",

    # --- Downloads (main page) ----------------------------------------------
    "Search for a series, or paste a link": "Recherchez une série ou collez un lien",
    "Downloading": "En cours",
    "Pending": "En attente",
    "Failed": "Échecs",
    "Nothing downloading": "Aucun téléchargement en cours",
    "Search for a series above, pick its episodes and confirm - the downloads show up here.":
        "Recherchez une série ci-dessus, choisissez ses épisodes et confirmez - les téléchargements apparaissent ici.",
    "The queue is empty": "La file d'attente est vide",
    "Episodes wait here until a download slot is free.":
        "Les épisodes attendent ici qu'un emplacement de téléchargement se libère.",
    "Starting…": "Démarrage…",
    "Cancelling…": "Annulation…",
    "Retry {count}/{limit}": "Nouvel essai {count}/{limit}",
    "Cancel download": "Annuler le téléchargement",
    "Remove from queue": "Retirer de la file",
    "Clear queue": "Vider la file",
    "Remove every waiting episode from the queue":
        "Retirer de la file tous les épisodes en attente",
    "Queued {count} episodes": "{count} épisodes ajoutés à la file",
    "Queued 1 episode": "1 épisode ajouté à la file",
    "Nothing new to download": "Rien de nouveau à télécharger",
    "{count} already downloaded": "{count} déjà téléchargés",
    "{count} already queued": "{count} déjà dans la file",
    "Removed from the queue": "Retiré de la file",
    "Queue cleared": "File vidée",
    "{count} episodes removed": "{count} épisodes retirés",
    "1 episode removed": "1 épisode retiré",
    "Undo": "Annuler",

    # --- Failed downloads ---------------------------------------------------
    "No failed downloads": "Aucun téléchargement échoué",
    "Downloads that run out of retries show up here, with what went wrong and a way to retry them.":
        "Les téléchargements qui ont épuisé leurs nouvelles tentatives apparaissent ici, avec la cause de l'échec et un moyen de les relancer.",
    "Select a failed download to see what went wrong.":
        "Sélectionnez un téléchargement échoué pour voir ce qui s'est mal passé.",
    "Retry": "Réessayer",
    "Retry all": "Tout réessayer",
    "Queue every failed download again, first":
        "Remettre tous les téléchargements échoués dans la file, en tête",
    "Retry selected": "Réessayer la sélection",
    "Retry {count}": "Réessayer {count}",
    "Dismiss": "Retirer",
    "Dismiss selected": "Retirer la sélection",
    "Dismiss {count}": "Retirer {count}",
    "Clear list": "Vider la liste",
    "Remove every entry from the Failed list": "Retirer toutes les entrées de la liste des échecs",
    "Copy link": "Copier le lien",
    "Copy links": "Copier les liens",
    "Copy error": "Copier l'erreur",
    "Copies the error and the log of the attempt, in English - for a bug report or a message asking for help":
        "Copie l'erreur et le journal de la tentative, en anglais - pour un rapport de bug ou une demande d'aide",
    "Technical details": "Détails techniques",
    "Failed at": "Échec le",
    "Attempts": "Tentatives",
    "{run} of {allowed}": "{run} sur {allowed}",
    "Saving to": "Enregistrement dans",
    "Episode page": "Page de l'épisode",
    "The host said: {detail}": "L'hébergeur a répondu : {detail}",
    "{count} downloads selected": "{count} téléchargements sélectionnés",
    "Yesterday, {time}": "Hier, {time}",
    "Link copied": "Lien copié",
    "{count} links copied": "{count} liens copiés",
    "Error details copied": "Détails de l'erreur copiés",
    "Retrying {count} downloads first": "{count} téléchargements relancés en priorité",
    "Retrying the download first": "Téléchargement relancé en priorité",
    "Nothing to retry": "Rien à réessayer",
    "Enable a provider and a language for {sites} in Settings to retry the rest.":
        "Activez un fournisseur et une langue pour {sites} dans les Paramètres pour réessayer le reste.",
    "{count} can no longer be downloaded with this version.":
        "{count} ne peuvent plus être téléchargés avec cette version.",
    "Dismissed": "Retiré",
    "{count} dismissed": "{count} retirés",
    "Failed list cleared": "Liste des échecs vidée",
    "{count} entries removed": "{count} entrées retirées",
    "1 entry removed": "1 entrée retirée",
    "Download failed": "Échec du téléchargement",
    "{count} downloads failed": "{count} téléchargements ont échoué",
    "Latest: {episode} - {reason}": "Dernier : {episode} - {reason}",
    "View": "Voir",

    # --- Why a download failed (Failed list) --------------------------------
    "Cancelled": "Annulé",
    "You cancelled this download. Retry to start it again.":
        "Vous avez annulé ce téléchargement. Réessayez pour le relancer.",
    "ffmpeg not found": "ffmpeg introuvable",
    "Put ffmpeg.exe next to Aniloader, or install ffmpeg and add it to your PATH.":
        "Placez ffmpeg.exe à côté d'Aniloader, ou installez ffmpeg et ajoutez-le à votre PATH.",
    "Nothing enabled to try": "Rien d'activé à essayer",
    "Enable at least one of this website's providers and languages in Settings.":
        "Activez dans les Paramètres au moins un fournisseur et une langue de ce site.",
    "Could not save the file": "Impossible d'enregistrer le fichier",
    "Check that the download folder exists, can be written to and has free space.":
        "Vérifiez que le dossier de téléchargement existe, est accessible en écriture et dispose d'espace libre.",
    "Unexpected error": "Erreur inattendue",
    "Something went wrong inside Aniloader. Press F12 to save a bug report and send it in.":
        "Un problème est survenu dans Aniloader. Appuyez sur F12 pour enregistrer un rapport de bug, puis envoyez-le.",
    "Access denied by the host (403)": "Accès refusé par l'hébergeur (403)",
    "The stream link expired or the host refused it. Retrying later usually works.":
        "Le lien du flux a expiré ou l'hébergeur l'a refusé. Réessayer plus tard fonctionne généralement.",
    "Video not found on the host (404)": "Vidéo introuvable chez l'hébergeur (404)",
    "The host no longer has this video. Enabling more providers in Settings may help.":
        "L'hébergeur n'a plus cette vidéo. Activer d'autres fournisseurs dans les Paramètres peut aider.",
    "Too many requests (429)": "Trop de requêtes (429)",
    "The host is limiting downloads. Raise the download delay in Settings → General, then retry.":
        "L'hébergeur limite les téléchargements. Augmentez le délai entre téléchargements dans Paramètres → Général, puis réessayez.",
    "Network error": "Erreur réseau",
    "The connection failed or timed out. Check your internet connection and retry.":
        "La connexion a échoué ou a expiré. Vérifiez votre connexion internet et réessayez.",
    "No link for your languages and providers": "Aucun lien pour vos langues et fournisseurs",
    "This episode is not offered in the languages and providers you enabled. Enable more of them in Settings.":
        "Cet épisode n'est pas proposé dans les langues et chez les fournisseurs que vous avez activés. Activez-en d'autres dans les Paramètres.",
    "No working stream found": "Aucun flux fonctionnel trouvé",
    "Every link was tried, but none could be downloaded in your quality range. Retry later, or widen the range or enable more providers.":
        "Tous les liens ont été essayés, mais aucun n'a pu être téléchargé dans votre plage de qualité. Réessayez plus tard, élargissez la plage ou activez d'autres fournisseurs.",
    "See the technical details, or press F12 to save a bug report.":
        "Consultez les détails techniques, ou appuyez sur F12 pour enregistrer un rapport de bug.",

    # --- Status bar and messages --------------------------------------------
    "{count} downloading": "{count} en cours",
    "{count} pending": "{count} en attente",
    "{count} failed": "{count} en échec",
    "Show the failed downloads": "Afficher les téléchargements échoués",
    "Try again": "Réessayer",
    "Close": "Fermer",
    "Copy path": "Copier le chemin",

    # --- Download languages (Settings → Languages, download progress) -------
    "Japanese · English Sub": "Japonais · Sous-titres anglais",
    "English Dub": "Doublage anglais",
    "Japanese · German Sub": "Japonais · Sous-titres allemands",
    "German Dub": "Doublage allemand",
    "Japanese · Portuguese (Brazil) Sub": "Japonais · Sous-titres portugais (Brésil)",
    "Japanese · Spanish Sub": "Japonais · Sous-titres espagnols",
    "Japanese · Spanish (Latin America) Sub": "Japonais · Sous-titres espagnols (Amérique latine)",
    "Japanese · French Sub": "Japonais · Sous-titres français",
    "Japanese · Indonesian Sub": "Japonais · Sous-titres indonésiens",
    "Japanese · Thai Sub": "Japonais · Sous-titres thaïs",
    "Japanese · Vietnamese Sub": "Japonais · Sous-titres vietnamiens",
}
