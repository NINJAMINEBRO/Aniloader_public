"""Indonesian interface texts - see i18n.py for how they are used."""

TRANSLATIONS: dict[str, str] = {
    # --- Main window --------------------------------------------------------
    "Settings": "Pengaturan",
    "Update": "Perbarui",
    "Update to {build}": "Perbarui ke {build}",
    "Installed build: {build}": "Versi terpasang: {build}",
    "Available build: {build}": "Versi tersedia: {build}",
    "Type something...": "Ketik sesuatu...",
    "Confirm": "Konfirmasi",
    "Back": "Kembali",
    "Under Development": "Dalam pengembangan",
    "Invalid URL": "URL tidak valid",
    "No enabled providers or languages for this site": "Tidak ada penyedia atau bahasa yang aktif untuk situs ini",
    "No enabled providers for this site": "Tidak ada penyedia yang aktif untuk situs ini",
    "No enabled languages for this site": "Tidak ada bahasa yang aktif untuk situs ini",
    "fetching titles: {sites}": "mengambil judul: {sites}",

    # --- Updating -----------------------------------------------------------
    "Update Aniloader": "Perbarui Aniloader",
    "Update from build {installed} to {available}?": "Perbarui dari versi {installed} ke {available}?",
    "The new version is downloaded and started, and this one is removed once it has closed.":
        "Versi baru akan diunduh dan dijalankan, lalu versi ini dihapus setelah ditutup.",
    "{downloading} download(s) in progress and {queued} queued will be cancelled.  Part-finished episodes are deleted and can be queued again after the restart.":
        "{downloading} unduhan yang berjalan dan {queued} yang mengantre akan dibatalkan.  Episode yang belum selesai diunduh akan dihapus dan bisa dimasukkan ke antrean lagi setelah dimulai ulang.",
    "Yes": "Ya",
    "No": "Tidak",
    "Downloading…": "Mengunduh…",
    "Update failed": "Pembaruan gagal",
    "Could not install the update:": "Tidak dapat memasang pembaruan:",
    "No release has been published yet.": "Belum ada rilis yang diterbitkan.",
    "The version file lists a newer build, but there is no release to download from.":
        "File versi menyebutkan versi yang lebih baru, tetapi belum ada rilis untuk diunduh.",
    "The newest release has no .exe attached, so there is nothing to install.":
        "Rilis terbaru tidak menyertakan file .exe, jadi tidak ada yang bisa dipasang.",
    "The download ended early - check your connection and try again.":
        "Unduhan berhenti sebelum selesai - periksa koneksi Anda dan coba lagi.",
    "The download failed - check your connection and try again.":
        "Unduhan gagal - periksa koneksi Anda dan coba lagi.",
    "Could not save the download:": "Tidak dapat menyimpan unduhan:",
    "Could not download the update:": "Tidak dapat mengunduh pembaruan:",
    "Could not clear the previous build at:": "Tidak dapat menghapus versi sebelumnya di:",
    "Delete that file and try again.": "Hapus file itu dan coba lagi.",
    "Could not move the current build aside:": "Tidak dapat memindahkan versi saat ini:",
    "Updating needs write access to the app's folder.":
        "Pembaruan membutuhkan izin tulis ke folder aplikasi.",
    "Could not install the new build:": "Tidak dapat memasang versi baru:",
    "The update installed but would not start:": "Pembaruan sudah terpasang tetapi tidak mau berjalan:",
    "Start it yourself from:": "Jalankan sendiri dari:",
    "The update installed but stopped immediately after starting (exit code {code}).":
        "Pembaruan sudah terpasang tetapi langsung berhenti setelah dijalankan (kode keluar {code}).",

    # --- Download panels ----------------------------------------------------
    "(retry {count}/{limit})": "(coba ulang {count}/{limit})",
    "ffmpeg not found - install it and add it to your PATH, then retry":
        "ffmpeg tidak ditemukan - pasang dan tambahkan ke PATH, lalu coba lagi",
    "already downloaded - skipping": "sudah diunduh - dilewati",
    "could not create folder {folder}: {error}": "tidak dapat membuat folder {folder}: {error}",
    "skipped: {language} / {provider} not available": "dilewati: {language} / {provider} tidak tersedia",
    "Trying {combination}": "Mencoba {combination}",
    "error with {provider}: {error}": "kesalahan pada {provider}: {error}",

    # --- Shutdown warning ---------------------------------------------------
    "All downloads are finished.": "Semua unduhan sudah selesai.",
    "The PC will shut down in {seconds} seconds.": "PC akan dimatikan dalam {seconds} detik.",
    "The PC will shut down in 1 second.": "PC akan dimatikan dalam 1 detik.",
    "Cancel shutdown": "Batalkan mematikan PC",
    "Closing this window lets the shutdown go ahead.":
        "Jika jendela ini ditutup, PC tetap akan dimatikan.",
    "Could not cancel the shutdown - run {command} to stop it.":
        "Tidak dapat membatalkan mematikan PC - jalankan {command} untuk menghentikannya.",

    # --- Series pages -------------------------------------------------------
    "From:": "Dari:",
    "To:": "Sampai:",
    "Fetching seasons…": "Mengambil musim…",
    "No episodes found": "Tidak ada episode yang ditemukan",
    "Error: {message}": "Kesalahan: {message}",
    "Ep. {number} - {title}": "Ep. {number} - {title}",
    "Ep. {number} - {title}  (Overall: {overall})": "Ep. {number} - {title}  (Keseluruhan: {overall})",
    "Movie {number} - {title}": "Film {number} - {title}",
    "Episode {number}": "Episode {number}",
    "{count} episode": "{count} episode",
    "{count} episodes": "{count} episode",
    "up to {quality} (hanime.tv doesn't serve 1080p without an account)":
        "hingga {quality} (hanime.tv tidak menyediakan 1080p tanpa akun)",
    "This doesn't look like a hanime.tv video link.": "Ini sepertinya bukan tautan video hanime.tv.",
    "aniworld.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "aniworld.to menolak permintaan (HTTP 403) dan browser cadangan juga tidak bisa menembusnya",
    "s.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "s.to menolak permintaan (HTTP 403) dan browser cadangan juga tidak bisa menembusnya",
    "Language: {names}": "Bahasa: {names}",
    "No animepahe language enabled - showing subtitles. Pick one in Settings → Languages":
        "Tidak ada bahasa animepahe yang aktif - menampilkan versi subtitle. Pilih salah satu di Pengaturan → Bahasa",
    "Only available as {languages} - switch it on in Settings → Languages":
        "Hanya tersedia sebagai {languages} - aktifkan di Pengaturan → Bahasa",
    "no {language}": "tanpa {language}",
    "not on animepahe": "tidak ada di animepahe",
    "animepahe does not have season {seasons}": "animepahe tidak memiliki musim {seasons}",
    "animepahe does not have seasons {seasons}": "animepahe tidak memiliki musim {seasons}",
    "starts at episode {number}": "dimulai dari episode {number}",
    "missing episode {numbers}": "episode {numbers} tidak ada",
    "missing episodes {numbers}": "episode {numbers} tidak ada",
    "+{count} more": "+{count} lainnya",
    "Japanese · Sub": "Jepang · Subtitle",

    # --- Settings -----------------------------------------------------------
    "General": "Umum",
    "Search bars": "Bilah pencarian",
    "Providers": "Penyedia",
    "Languages": "Bahasa",
    "Support": "Dukungan",
    "App language:": "Bahasa aplikasi:",
    "Restart Aniloader to switch to this language.": "Mulai ulang Aniloader untuk beralih ke bahasa ini.",
    "Theme:": "Tema:",
    "Dark": "Gelap",
    "Light": "Terang",
    "Neon": "Neon",
    "Neon color:": "Warna neon:",
    "Aqua": "Aqua",
    "Green": "Hijau",
    "Pink": "Merah muda",
    "Purple": "Ungu",
    "Orange": "Oranye",
    "Yellow": "Kuning",
    "Blue": "Biru",
    "Red": "Merah",
    "White": "Putih",
    "Max quality:": "Kualitas maks.:",
    "Min quality:": "Kualitas min.:",
    "Shutdown when done": "Matikan PC setelah selesai",
    "ON": "AKTIF",
    "OFF": "MATI",
    "Simultaneous DLs:": "Unduhan bersamaan:",
    "More than 4 at once can cause occasional quality drops on some hosts - 3-4 is recommended.":
        "Lebih dari 4 sekaligus kadang menurunkan kualitas di beberapa host - disarankan 3-4.",
    "Download delay:": "Jeda unduhan:",
    "Retries:": "Coba ulang:",
    "Set Download Path": "Atur folder unduhan",
    "No path set": "Belum ada folder",
    "Select Download Folder": "Pilih folder unduhan",
    "Open Download Folder": "Buka folder unduhan",
    "Could not open the download folder:": "Folder unduhan tidak dapat dibuka:",
    "Check that it still exists and that its drive is connected, or set a new download path.":
        "Periksa apakah folder itu masih ada dan drive-nya terhubung, atau atur folder unduhan baru.",
    "Website": "Situs",
    "Search bar": "Bilah pencarian",
    "Caching": "Cache",
    "Cache duration:": "Durasi cache:",
    "days": "hari",
    "Drag to reorder  ·  click to toggle": "Seret untuk mengurutkan  ·  klik untuk mengaktifkan",
    "Need help, found a bug or have an idea?  Get in touch on Discord, or find the source code and the latest version below.":
        "Butuh bantuan, menemukan bug, atau punya ide?  Hubungi saya di Discord, atau temukan kode sumber dan versi terbaru di bawah.",
    "Questions, bug reports and announcements": "Pertanyaan, laporan bug, dan pengumuman",
    "Source code and releases": "Kode sumber dan rilis",
    "Official download page": "Halaman unduhan resmi",

    # --- Bug report (F12, Settings → Support) -------------------------------
    "Create bug report (F12)": "Buat laporan bug (F12)",
    "Download not working?  Press F12 anywhere in Aniloader, or click below, to save a bug report in the program folder - then send that file along with your message.":
        "Unduhan tidak berhasil?  Tekan F12 di mana saja di Aniloader, atau klik di bawah, untuk menyimpan laporan bug di folder program - lalu kirim file tersebut bersama pesan Anda.",
    "Bug report saved": "Laporan bug disimpan",
    "Send this file along with a short description of what went wrong.":
        "Kirim file ini beserta penjelasan singkat tentang apa yang salah.",
    "Open folder": "Buka folder",
    "Bug report": "Laporan bug",
    "Could not save the bug report:": "Tidak dapat menyimpan laporan bug:",

    # --- Downloads (main page) ----------------------------------------------
    "Search for a series, or paste a link": "Cari serial, atau tempel tautan",
    "Downloading": "Mengunduh",
    "Pending": "Menunggu",
    "Failed": "Gagal",
    "Nothing downloading": "Tidak ada yang sedang diunduh",
    "Search for a series above, pick its episodes and confirm - the downloads show up here.":
        "Cari serial di atas, pilih episodenya lalu konfirmasi - unduhannya akan muncul di sini.",
    "The queue is empty": "Antrean kosong",
    "Episodes wait here until a download slot is free.":
        "Episode menunggu di sini sampai ada slot unduhan yang kosong.",
    "Starting…": "Memulai…",
    "Cancelling…": "Membatalkan…",
    "Retry {count}/{limit}": "Coba ulang {count}/{limit}",
    "Cancel download": "Batalkan unduhan",
    "Remove from queue": "Hapus dari antrean",
    "Clear queue": "Kosongkan antrean",
    "Remove every waiting episode from the queue": "Hapus semua episode yang menunggu dari antrean",
    "Queued {count} episodes": "{count} episode masuk antrean",
    "Queued 1 episode": "1 episode masuk antrean",
    "Nothing new to download": "Tidak ada yang baru untuk diunduh",
    "{count} already downloaded": "{count} sudah diunduh",
    "{count} already queued": "{count} sudah ada di antrean",
    "Removed from the queue": "Dihapus dari antrean",
    "Queue cleared": "Antrean dikosongkan",
    "{count} episodes removed": "{count} episode dihapus",
    "1 episode removed": "1 episode dihapus",
    "Undo": "Urungkan",

    # --- Failed downloads ---------------------------------------------------
    "No failed downloads": "Tidak ada unduhan yang gagal",
    "Downloads that run out of retries show up here, with what went wrong and a way to retry them.":
        "Unduhan yang kehabisan percobaan ulang muncul di sini, beserta penyebabnya dan cara mencobanya lagi.",
    "Select a failed download to see what went wrong.":
        "Pilih unduhan yang gagal untuk melihat apa yang salah.",
    "Retry": "Coba lagi",
    "Retry all": "Coba lagi semua",
    "Queue every failed download again, first":
        "Antrekan ulang semua unduhan yang gagal, paling depan",
    "Retry selected": "Coba lagi yang dipilih",
    "Retry {count}": "Coba lagi {count}",
    "Dismiss": "Abaikan",
    "Dismiss selected": "Abaikan yang dipilih",
    "Dismiss {count}": "Abaikan {count}",
    "Clear list": "Kosongkan daftar",
    "Remove every entry from the Failed list": "Hapus semua entri dari daftar unduhan gagal",
    "Copy link": "Salin tautan",
    "Copy links": "Salin semua tautan",
    "Copy error": "Salin kesalahan",
    "Copies the error and the log of the attempt, in English - for a bug report or a message asking for help":
        "Menyalin kesalahan dan log percobaan, dalam bahasa Inggris - untuk laporan bug atau pesan meminta bantuan",
    "Technical details": "Detail teknis",
    "Failed at": "Gagal pada",
    "Attempts": "Percobaan",
    "{run} of {allowed}": "{run} dari {allowed}",
    "Saving to": "Disimpan ke",
    "Episode page": "Halaman episode",
    "The host said: {detail}": "Pesan dari host: {detail}",
    "{count} downloads selected": "{count} unduhan dipilih",
    "Yesterday, {time}": "Kemarin, {time}",
    "Link copied": "Tautan disalin",
    "{count} links copied": "{count} tautan disalin",
    "Error details copied": "Detail kesalahan disalin",
    "Retrying {count} downloads first": "Mencoba lagi {count} unduhan lebih dulu",
    "Retrying the download first": "Mencoba lagi unduhan ini lebih dulu",
    "Nothing to retry": "Tidak ada yang perlu dicoba lagi",
    "Enable a provider and a language for {sites} in Settings to retry the rest.":
        "Aktifkan satu penyedia dan satu bahasa untuk {sites} di Pengaturan untuk mencoba lagi sisanya.",
    "{count} can no longer be downloaded with this version.":
        "{count} tidak bisa diunduh lagi dengan versi ini.",
    "Dismissed": "Diabaikan",
    "{count} dismissed": "{count} diabaikan",
    "Failed list cleared": "Daftar unduhan gagal dikosongkan",
    "{count} entries removed": "{count} entri dihapus",
    "1 entry removed": "1 entri dihapus",
    "Download failed": "Unduhan gagal",
    "{count} downloads failed": "{count} unduhan gagal",
    "Latest: {episode} - {reason}": "Terbaru: {episode} - {reason}",
    "View": "Lihat",

    # --- Why a download failed (Failed list) --------------------------------
    "Cancelled": "Dibatalkan",
    "You cancelled this download. Retry to start it again.":
        "Anda membatalkan unduhan ini. Coba lagi untuk memulainya kembali.",
    "ffmpeg not found": "ffmpeg tidak ditemukan",
    "Put ffmpeg.exe next to Aniloader, or install ffmpeg and add it to your PATH.":
        "Letakkan ffmpeg.exe di samping Aniloader, atau instal ffmpeg dan tambahkan ke PATH Anda.",
    "Nothing enabled to try": "Tidak ada yang aktif untuk dicoba",
    "Enable at least one of this website's providers and languages in Settings.":
        "Aktifkan setidaknya satu penyedia dan satu bahasa dari situs ini di Pengaturan.",
    "Could not save the file": "File tidak dapat disimpan",
    "Check that the download folder exists, can be written to and has free space.":
        "Pastikan folder unduhan ada, dapat ditulisi, dan masih memiliki ruang kosong.",
    "Unexpected error": "Kesalahan tak terduga",
    "Something went wrong inside Aniloader. Press F12 to save a bug report and send it in.":
        "Terjadi kesalahan di dalam Aniloader. Tekan F12 untuk menyimpan laporan bug, lalu kirimkan.",
    "Access denied by the host (403)": "Akses ditolak oleh host (403)",
    "The stream link expired or the host refused it. Retrying later usually works.":
        "Tautan stream kedaluwarsa atau ditolak host. Mencoba lagi nanti biasanya berhasil.",
    "Video not found on the host (404)": "Video tidak ditemukan di host (404)",
    "The host no longer has this video. Enabling more providers in Settings may help.":
        "Host tidak lagi memiliki video ini. Mengaktifkan lebih banyak penyedia di Pengaturan mungkin membantu.",
    "Too many requests (429)": "Terlalu banyak permintaan (429)",
    "The host is limiting downloads. Raise the download delay in Settings → General, then retry.":
        "Host membatasi unduhan. Naikkan jeda unduhan di Pengaturan → Umum, lalu coba lagi.",
    "Network error": "Kesalahan jaringan",
    "The connection failed or timed out. Check your internet connection and retry.":
        "Koneksi gagal atau habis waktu. Periksa koneksi internet Anda, lalu coba lagi.",
    "No link for your languages and providers": "Tidak ada tautan untuk bahasa dan penyedia Anda",
    "This episode is not offered in the languages and providers you enabled. Enable more of them in Settings.":
        "Episode ini tidak tersedia dalam bahasa dan penyedia yang Anda aktifkan. Aktifkan lebih banyak di Pengaturan.",
    "No working stream found": "Tidak ditemukan stream yang berfungsi",
    "Every link was tried, but none could be downloaded in your quality range. Retry later, or widen the range or enable more providers.":
        "Semua tautan sudah dicoba, tetapi tidak ada yang bisa diunduh dalam rentang kualitas Anda. Coba lagi nanti, perlebar rentangnya, atau aktifkan lebih banyak penyedia.",
    "See the technical details, or press F12 to save a bug report.":
        "Lihat detail teknis, atau tekan F12 untuk menyimpan laporan bug.",

    # --- Status bar and messages --------------------------------------------
    "{count} downloading": "{count} mengunduh",
    "{count} pending": "{count} menunggu",
    "{count} failed": "{count} gagal",
    "Show the failed downloads": "Tampilkan unduhan yang gagal",
    "Try again": "Coba lagi",
    "Close": "Tutup",
    "Copy path": "Salin jalur",

    # --- Download languages (Settings → Languages, download progress) -------
    "Japanese · English Sub": "Jepang · Subtitle Inggris",
    "English Dub": "Sulih Suara Inggris",
    "Japanese · German Sub": "Jepang · Subtitle Jerman",
    "German Dub": "Sulih Suara Jerman",
    "Japanese · Portuguese (Brazil) Sub": "Jepang · Subtitle Portugis (Brasil)",
    "Japanese · Spanish Sub": "Jepang · Subtitle Spanyol",
    "Japanese · Spanish (Latin America) Sub": "Jepang · Subtitle Spanyol (Amerika Latin)",
    "Japanese · French Sub": "Jepang · Subtitle Prancis",
    "Japanese · Indonesian Sub": "Jepang · Subtitle Indonesia",
    "Japanese · Thai Sub": "Jepang · Subtitle Thailand",
    "Japanese · Vietnamese Sub": "Jepang · Subtitle Vietnam",
}
