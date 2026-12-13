"""Spanish interface texts - see i18n.py for how they are used."""

TRANSLATIONS: dict[str, str] = {
    # --- Main window --------------------------------------------------------
    "Settings": "Ajustes",
    "Update": "Actualizar",
    "Update to {build}": "Actualizar a {build}",
    "Installed build: {build}": "Versión instalada: {build}",
    "Available build: {build}": "Versión disponible: {build}",
    "Type something...": "Escribe algo...",
    "Confirm": "Confirmar",
    "Back": "Atrás",
    "Under Development": "En desarrollo",
    "Invalid URL": "URL no válida",
    "No enabled providers or languages for this site": "No hay proveedores ni idiomas activados para este sitio",
    "No enabled providers for this site": "No hay proveedores activados para este sitio",
    "No enabled languages for this site": "No hay idiomas activados para este sitio",
    "fetching titles: {sites}": "obteniendo títulos: {sites}",

    # --- Updating -----------------------------------------------------------
    "Update Aniloader": "Actualizar Aniloader",
    "Update from build {installed} to {available}?": "¿Actualizar de la versión {installed} a la {available}?",
    "The new version is downloaded and started, and this one is removed once it has closed.":
        "La nueva versión se descarga y se inicia, y esta se elimina en cuanto se cierre.",
    "{downloading} download(s) in progress and {queued} queued will be cancelled.  Part-finished episodes are deleted and can be queued again after the restart.":
        "Se cancelarán {downloading} descarga(s) en curso y {queued} en cola.  Los episodios a medio descargar se eliminan y se pueden volver a poner en cola tras el reinicio.",
    "Yes": "Sí",
    "No": "No",
    "Downloading…": "Descargando…",
    "Update failed": "Error al actualizar",
    "Could not install the update:": "No se pudo instalar la actualización:",
    "No release has been published yet.": "Todavía no se ha publicado ningún lanzamiento.",
    "The version file lists a newer build, but there is no release to download from.":
        "El archivo de versión indica una versión más nueva, pero no hay ningún lanzamiento para descargar.",
    "The newest release has no .exe attached, so there is nothing to install.":
        "El último lanzamiento no incluye ningún .exe, así que no hay nada que instalar.",
    "The download ended early - check your connection and try again.":
        "La descarga terminó antes de tiempo - comprueba tu conexión y vuelve a intentarlo.",
    "The download failed - check your connection and try again.":
        "La descarga falló - comprueba tu conexión y vuelve a intentarlo.",
    "Could not save the download:": "No se pudo guardar la descarga:",
    "Could not download the update:": "No se pudo descargar la actualización:",
    "Could not clear the previous build at:": "No se pudo eliminar la versión anterior en:",
    "Delete that file and try again.": "Elimina ese archivo y vuelve a intentarlo.",
    "Could not move the current build aside:": "No se pudo apartar la versión actual:",
    "Updating needs write access to the app's folder.":
        "Para actualizar se necesita permiso de escritura en la carpeta de la app.",
    "Could not install the new build:": "No se pudo instalar la nueva versión:",
    "The update installed but would not start:": "La actualización se instaló, pero no se inicia:",
    "Start it yourself from:": "Iníciala tú mismo desde:",
    "The update installed but stopped immediately after starting (exit code {code}).":
        "La actualización se instaló, pero se cerró justo después de iniciarse (código de salida {code}).",

    # --- Download panels ----------------------------------------------------
    "(retry {count}/{limit})": "(reintento {count}/{limit})",
    "ffmpeg not found - install it and add it to your PATH, then retry":
        "No se encontró ffmpeg - instálalo, añádelo a tu PATH y vuelve a intentarlo",
    "already downloaded - skipping": "ya descargado - se omite",
    "could not create folder {folder}: {error}": "no se pudo crear la carpeta {folder}: {error}",
    "skipped: {language} / {provider} not available": "omitido: {language} / {provider} no disponible",
    "Trying {combination}": "Probando {combination}",
    "error with {provider}: {error}": "error con {provider}: {error}",

    # --- Shutdown warning ---------------------------------------------------
    "All downloads are finished.": "Todas las descargas han terminado.",
    "The PC will shut down in {seconds} seconds.": "El PC se apagará en {seconds} segundos.",
    "The PC will shut down in 1 second.": "El PC se apagará en 1 segundo.",
    "Cancel shutdown": "Cancelar apagado",
    "Closing this window lets the shutdown go ahead.":
        "Si cierras esta ventana, el PC se apagará igualmente.",
    "Could not cancel the shutdown - run {command} to stop it.":
        "No se pudo cancelar el apagado - ejecuta {command} para detenerlo.",

    # --- Series pages -------------------------------------------------------
    "From:": "Desde:",
    "To:": "Hasta:",
    "Fetching seasons…": "Obteniendo temporadas…",
    "No episodes found": "No se encontraron episodios",
    "Error: {message}": "Error: {message}",
    "Ep. {number} - {title}": "Ep. {number} - {title}",
    "Ep. {number} - {title}  (Overall: {overall})": "Ep. {number} - {title}  (Total: {overall})",
    "Movie {number} - {title}": "Película {number} - {title}",
    "Episode {number}": "Episodio {number}",
    "{count} episode": "{count} episodio",
    "{count} episodes": "{count} episodios",
    "up to {quality} (hanime.tv doesn't serve 1080p without an account)":
        "hasta {quality} (hanime.tv no ofrece 1080p sin una cuenta)",
    "This doesn't look like a hanime.tv video link.": "Esto no parece un enlace de vídeo de hanime.tv.",
    "aniworld.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "aniworld.to rechazó la solicitud (HTTP 403) y el navegador de respaldo tampoco pudo superarla",
    "s.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "s.to rechazó la solicitud (HTTP 403) y el navegador de respaldo tampoco pudo superarla",
    "Language: {names}": "Idioma: {names}",
    "No animepahe language enabled - showing subtitles. Pick one in Settings → Languages":
        "Ningún idioma de animepahe activado - se muestran subtítulos. Elige uno en Ajustes → Idiomas",
    "Only available as {languages} - switch it on in Settings → Languages":
        "Solo disponible como {languages} - actívalo en Ajustes → Idiomas",
    "no {language}": "sin {language}",
    "not on animepahe": "no está en animepahe",
    "animepahe does not have season {seasons}": "animepahe no tiene la temporada {seasons}",
    "animepahe does not have seasons {seasons}": "animepahe no tiene las temporadas {seasons}",
    "starts at episode {number}": "empieza en el episodio {number}",
    "missing episode {numbers}": "falta el episodio {numbers}",
    "missing episodes {numbers}": "faltan los episodios {numbers}",
    "+{count} more": "+{count} más",
    "Japanese · Sub": "Japonés · Subtitulado",

    # --- Settings -----------------------------------------------------------
    "General": "General",
    "Search bars": "Barras de búsqueda",
    "Providers": "Proveedores",
    "Languages": "Idiomas",
    "Support": "Soporte",
    "App language:": "Idioma de la app:",
    "Restart Aniloader to switch to this language.": "Reinicia Aniloader para cambiar a este idioma.",
    "Theme:": "Tema:",
    "Dark": "Oscuro",
    "Light": "Claro",
    "Neon": "Neón",
    "Neon color:": "Color neón:",
    "Aqua": "Aguamarina",
    "Green": "Verde",
    "Pink": "Rosa",
    "Purple": "Morado",
    "Orange": "Naranja",
    "Yellow": "Amarillo",
    "Blue": "Azul",
    "Red": "Rojo",
    "White": "Blanco",
    "Max quality:": "Calidad máx.:",
    "Min quality:": "Calidad mín.:",
    "Shutdown when done": "Apagar al terminar",
    "ON": "SÍ",
    "OFF": "NO",
    "Simultaneous DLs:": "Descargas simultáneas:",
    "More than 4 at once can cause occasional quality drops on some hosts - 3-4 is recommended.":
        "Más de 4 a la vez puede bajar la calidad de vez en cuando en algunos servidores - se recomiendan 3-4.",
    "Download delay:": "Pausa entre descargas:",
    "Retries:": "Reintentos:",
    "Set Download Path": "Elegir carpeta de descargas",
    "No path set": "Ninguna carpeta elegida",
    "Select Download Folder": "Seleccionar carpeta de descargas",
    "Open Download Folder": "Abrir carpeta de descargas",
    "Could not open the download folder:": "No se pudo abrir la carpeta de descargas:",
    "Check that it still exists and that its drive is connected, or set a new download path.":
        "Comprueba que todavía existe y que su unidad está conectada, o elige otra carpeta de descargas.",
    "Website": "Sitio web",
    "Search bar": "Barra de búsqueda",
    "Caching": "Caché",
    "Cache duration:": "Duración de la caché:",
    "days": "días",
    "Drag to reorder  ·  click to toggle": "Arrastra para ordenar  ·  haz clic para activar",
    "Need help, found a bug or have an idea?  Get in touch on Discord, or find the source code and the latest version below.":
        "¿Necesitas ayuda, encontraste un error o tienes una idea?  Escríbeme en Discord, o encuentra abajo el código fuente y la última versión.",
    "Questions, bug reports and announcements": "Preguntas, informes de errores y anuncios",
    "Source code and releases": "Código fuente y lanzamientos",
    "Official download page": "Página oficial de descarga",

    # --- Bug report (F12, Settings → Support) -------------------------------
    "Create bug report (F12)": "Crear informe de error (F12)",
    "Download not working?  Press F12 anywhere in Aniloader, or click below, to save a bug report in the program folder - then send that file along with your message.":
        "¿Una descarga no funciona?  Pulsa F12 en cualquier parte de Aniloader, o haz clic abajo, para guardar un informe de error en la carpeta del programa - luego envía ese archivo junto con tu mensaje.",
    "Bug report saved": "Informe de error guardado",
    "Send this file along with a short description of what went wrong.":
        "Envía este archivo junto con una breve descripción de lo que salió mal.",
    "Open folder": "Abrir carpeta",
    "Bug report": "Informe de error",
    "Could not save the bug report:": "No se pudo guardar el informe de error:",

    # --- Downloads (main page) ----------------------------------------------
    "Search for a series, or paste a link": "Busca una serie o pega un enlace",
    "Downloading": "Descargando",
    "Pending": "Pendientes",
    "Failed": "Fallidas",
    "Nothing downloading": "No se está descargando nada",
    "Search for a series above, pick its episodes and confirm - the downloads show up here.":
        "Busca una serie arriba, elige sus episodios y confirma - las descargas aparecen aquí.",
    "The queue is empty": "La cola está vacía",
    "Episodes wait here until a download slot is free.":
        "Los episodios esperan aquí hasta que quede libre un hueco de descarga.",
    "Starting…": "Iniciando…",
    "Cancelling…": "Cancelando…",
    "Retry {count}/{limit}": "Reintento {count}/{limit}",
    "Cancel download": "Cancelar descarga",
    "Remove from queue": "Quitar de la cola",
    "Clear queue": "Vaciar cola",
    "Remove every waiting episode from the queue":
        "Quitar de la cola todos los episodios en espera",
    "Queued {count} episodes": "{count} episodios en cola",
    "Queued 1 episode": "1 episodio en cola",
    "Nothing new to download": "Nada nuevo que descargar",
    "{count} already downloaded": "{count} ya descargados",
    "{count} already queued": "{count} ya en cola",
    "Removed from the queue": "Quitado de la cola",
    "Queue cleared": "Cola vaciada",
    "{count} episodes removed": "{count} episodios quitados",
    "1 episode removed": "1 episodio quitado",
    "Undo": "Deshacer",

    # --- Failed downloads ---------------------------------------------------
    "No failed downloads": "No hay descargas fallidas",
    "Downloads that run out of retries show up here, with what went wrong and a way to retry them.":
        "Las descargas que agotan sus reintentos aparecen aquí, con lo que salió mal y una forma de reintentarlas.",
    "Select a failed download to see what went wrong.":
        "Selecciona una descarga fallida para ver qué salió mal.",
    "Retry": "Reintentar",
    "Retry all": "Reintentar todo",
    "Queue every failed download again, first":
        "Volver a poner en cola todas las descargas fallidas, al principio",
    "Retry selected": "Reintentar selección",
    "Retry {count}": "Reintentar {count}",
    "Dismiss": "Descartar",
    "Dismiss selected": "Descartar selección",
    "Dismiss {count}": "Descartar {count}",
    "Clear list": "Vaciar lista",
    "Remove every entry from the Failed list": "Quitar todas las entradas de la lista de fallidas",
    "Copy link": "Copiar enlace",
    "Copy links": "Copiar enlaces",
    "Copy error": "Copiar error",
    "Copies the error and the log of the attempt, in English - for a bug report or a message asking for help":
        "Copia el error y el registro del intento, en inglés - para un informe de error o un mensaje pidiendo ayuda",
    "Technical details": "Detalles técnicos",
    "Failed at": "Falló el",
    "Attempts": "Intentos",
    "{run} of {allowed}": "{run} de {allowed}",
    "Saving to": "Se guarda en",
    "Episode page": "Página del episodio",
    "The host said: {detail}": "El servidor respondió: {detail}",
    "{count} downloads selected": "{count} descargas seleccionadas",
    "Yesterday, {time}": "Ayer, {time}",
    "Link copied": "Enlace copiado",
    "{count} links copied": "{count} enlaces copiados",
    "Error details copied": "Detalles del error copiados",
    "Retrying {count} downloads first": "Reintentando primero {count} descargas",
    "Retrying the download first": "Reintentando primero la descarga",
    "Nothing to retry": "Nada que reintentar",
    "Enable a provider and a language for {sites} in Settings to retry the rest.":
        "Activa un proveedor y un idioma para {sites} en Ajustes para reintentar el resto.",
    "{count} can no longer be downloaded with this version.":
        "{count} ya no se pueden descargar con esta versión.",
    "Dismissed": "Descartada",
    "{count} dismissed": "{count} descartadas",
    "Failed list cleared": "Lista de fallidas vaciada",
    "{count} entries removed": "{count} entradas quitadas",
    "1 entry removed": "1 entrada quitada",
    "Download failed": "Descarga fallida",
    "{count} downloads failed": "{count} descargas fallidas",
    "Latest: {episode} - {reason}": "La última: {episode} - {reason}",
    "View": "Ver",

    # --- Why a download failed (Failed list) --------------------------------
    "Cancelled": "Cancelada",
    "You cancelled this download. Retry to start it again.":
        "Cancelaste esta descarga. Reinténtala para empezarla de nuevo.",
    "ffmpeg not found": "No se encontró ffmpeg",
    "Put ffmpeg.exe next to Aniloader, or install ffmpeg and add it to your PATH.":
        "Pon ffmpeg.exe junto a Aniloader, o instala ffmpeg y añádelo a tu PATH.",
    "Nothing enabled to try": "Nada activado que probar",
    "Enable at least one of this website's providers and languages in Settings.":
        "Activa en Ajustes al menos un proveedor y un idioma de este sitio.",
    "Could not save the file": "No se pudo guardar el archivo",
    "Check that the download folder exists, can be written to and has free space.":
        "Comprueba que la carpeta de descargas existe, que se puede escribir en ella y que tiene espacio libre.",
    "Unexpected error": "Error inesperado",
    "Something went wrong inside Aniloader. Press F12 to save a bug report and send it in.":
        "Algo falló dentro de Aniloader. Pulsa F12 para guardar un informe de error y envíalo.",
    "Access denied by the host (403)": "El servidor denegó el acceso (403)",
    "The stream link expired or the host refused it. Retrying later usually works.":
        "El enlace del stream caducó o el servidor lo rechazó. Reintentar más tarde suele funcionar.",
    "Video not found on the host (404)": "Vídeo no encontrado en el servidor (404)",
    "The host no longer has this video. Enabling more providers in Settings may help.":
        "El servidor ya no tiene este vídeo. Activar más proveedores en Ajustes puede ayudar.",
    "Too many requests (429)": "Demasiadas solicitudes (429)",
    "The host is limiting downloads. Raise the download delay in Settings → General, then retry.":
        "El servidor está limitando las descargas. Sube la pausa entre descargas en Ajustes → General y reintenta.",
    "Network error": "Error de red",
    "The connection failed or timed out. Check your internet connection and retry.":
        "La conexión falló o tardó demasiado. Comprueba tu conexión a internet y reintenta.",
    "No link for your languages and providers": "Sin enlace para tus idiomas y proveedores",
    "This episode is not offered in the languages and providers you enabled. Enable more of them in Settings.":
        "Este episodio no está disponible en los idiomas y proveedores que activaste. Activa más en Ajustes.",
    "No working stream found": "No se encontró ningún stream que funcione",
    "Every link was tried, but none could be downloaded in your quality range. Retry later, or widen the range or enable more providers.":
        "Se probaron todos los enlaces, pero ninguno se pudo descargar en tu rango de calidad. Reintenta más tarde, amplía el rango o activa más proveedores.",
    "See the technical details, or press F12 to save a bug report.":
        "Mira los detalles técnicos o pulsa F12 para guardar un informe de error.",

    # --- Status bar and messages --------------------------------------------
    "{count} downloading": "{count} descargando",
    "{count} pending": "{count} pendientes",
    "{count} failed": "{count} fallidas",
    "Show the failed downloads": "Mostrar las descargas fallidas",
    "Try again": "Intentar de nuevo",
    "Close": "Cerrar",
    "Copy path": "Copiar ruta",

    # --- Download languages (Settings → Languages, download progress) -------
    "Japanese · English Sub": "Japonés · Subtítulos en inglés",
    "English Dub": "Doblaje en inglés",
    "Japanese · German Sub": "Japonés · Subtítulos en alemán",
    "German Dub": "Doblaje en alemán",
    "Japanese · Portuguese (Brazil) Sub": "Japonés · Subtítulos en portugués (Brasil)",
    "Japanese · Spanish Sub": "Japonés · Subtítulos en español",
    "Japanese · Spanish (Latin America) Sub": "Japonés · Subtítulos en español (Latinoamérica)",
    "Japanese · French Sub": "Japonés · Subtítulos en francés",
    "Japanese · Indonesian Sub": "Japonés · Subtítulos en indonesio",
    "Japanese · Thai Sub": "Japonés · Subtítulos en tailandés",
    "Japanese · Vietnamese Sub": "Japonés · Subtítulos en vietnamita",
}
