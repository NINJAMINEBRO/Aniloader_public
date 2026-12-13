"""Vietnamese interface texts - see i18n.py for how they are used."""

TRANSLATIONS: dict[str, str] = {
    # --- Main window --------------------------------------------------------
    "Settings": "Cài đặt",
    "Update": "Cập nhật",
    "Update to {build}": "Cập nhật lên {build}",
    "Installed build: {build}": "Bản đã cài: {build}",
    "Available build: {build}": "Bản mới có: {build}",
    "Type something...": "Nhập gì đó...",
    "Confirm": "Xác nhận",
    "Back": "Quay lại",
    "Under Development": "Đang phát triển",
    "Invalid URL": "URL không hợp lệ",
    "No enabled providers or languages for this site": "Không có nhà cung cấp hay ngôn ngữ nào được bật cho trang này",
    "No enabled providers for this site": "Không có nhà cung cấp nào được bật cho trang này",
    "No enabled languages for this site": "Không có ngôn ngữ nào được bật cho trang này",
    "fetching titles: {sites}": "đang tải danh sách phim: {sites}",

    # --- Updating -----------------------------------------------------------
    "Update Aniloader": "Cập nhật Aniloader",
    "Update from build {installed} to {available}?": "Cập nhật từ bản {installed} lên bản {available}?",
    "The new version is downloaded and started, and this one is removed once it has closed.":
        "Phiên bản mới sẽ được tải về và khởi chạy, còn bản này sẽ bị xóa sau khi đóng.",
    "{downloading} download(s) in progress and {queued} queued will be cancelled.  Part-finished episodes are deleted and can be queued again after the restart.":
        "{downloading} lượt tải đang chạy và {queued} lượt trong hàng chờ sẽ bị hủy.  Các tập tải dở sẽ bị xóa và có thể thêm lại vào hàng chờ sau khi khởi động lại.",
    "Yes": "Có",
    "No": "Không",
    "Downloading…": "Đang tải…",
    "Update failed": "Cập nhật thất bại",
    "Could not install the update:": "Không thể cài đặt bản cập nhật:",
    "No release has been published yet.": "Chưa có bản phát hành nào.",
    "The version file lists a newer build, but there is no release to download from.":
        "Tệp phiên bản báo có bản mới hơn, nhưng chưa có bản phát hành nào để tải.",
    "The newest release has no .exe attached, so there is nothing to install.":
        "Bản phát hành mới nhất không kèm tệp .exe, nên không có gì để cài đặt.",
    "The download ended early - check your connection and try again.":
        "Quá trình tải bị dừng giữa chừng - hãy kiểm tra kết nối và thử lại.",
    "The download failed - check your connection and try again.":
        "Tải xuống thất bại - hãy kiểm tra kết nối và thử lại.",
    "Could not save the download:": "Không thể lưu tệp đã tải:",
    "Could not download the update:": "Không thể tải bản cập nhật:",
    "Could not clear the previous build at:": "Không thể xóa bản trước đó tại:",
    "Delete that file and try again.": "Hãy xóa tệp đó và thử lại.",
    "Could not move the current build aside:": "Không thể di chuyển bản hiện tại sang chỗ khác:",
    "Updating needs write access to the app's folder.":
        "Cần quyền ghi vào thư mục của ứng dụng để cập nhật.",
    "Could not install the new build:": "Không thể cài đặt bản mới:",
    "The update installed but would not start:": "Bản cập nhật đã được cài nhưng không khởi động được:",
    "Start it yourself from:": "Hãy tự khởi chạy từ:",
    "The update installed but stopped immediately after starting (exit code {code}).":
        "Bản cập nhật đã được cài nhưng tắt ngay sau khi khởi động (mã thoát {code}).",

    # --- Download panels ----------------------------------------------------
    "(retry {count}/{limit})": "(thử lại {count}/{limit})",
    "ffmpeg not found - install it and add it to your PATH, then retry":
        "Không tìm thấy ffmpeg - hãy cài đặt, thêm vào PATH rồi thử lại",
    "already downloaded - skipping": "đã tải rồi - bỏ qua",
    "could not create folder {folder}: {error}": "không thể tạo thư mục {folder}: {error}",
    "skipped: {language} / {provider} not available": "bỏ qua: {language} / {provider} không khả dụng",
    "Trying {combination}": "Đang thử {combination}",
    "error with {provider}: {error}": "lỗi với {provider}: {error}",

    # --- Shutdown warning ---------------------------------------------------
    "All downloads are finished.": "Tất cả lượt tải đã xong.",
    "The PC will shut down in {seconds} seconds.": "Máy tính sẽ tắt sau {seconds} giây.",
    "The PC will shut down in 1 second.": "Máy tính sẽ tắt sau 1 giây.",
    "Cancel shutdown": "Hủy tắt máy",
    "Closing this window lets the shutdown go ahead.": "Nếu đóng cửa sổ này, máy tính vẫn sẽ tắt.",
    "Could not cancel the shutdown - run {command} to stop it.":
        "Không thể hủy tắt máy - hãy chạy {command} để dừng lại.",

    # --- Series pages -------------------------------------------------------
    "From:": "Từ:",
    "To:": "Đến:",
    "Fetching seasons…": "Đang tải các mùa…",
    "No episodes found": "Không tìm thấy tập nào",
    "Error: {message}": "Lỗi: {message}",
    "Ep. {number} - {title}": "Tập {number} - {title}",
    "Ep. {number} - {title}  (Overall: {overall})": "Tập {number} - {title}  (Tổng: {overall})",
    "Movie {number} - {title}": "Phim {number} - {title}",
    "Episode {number}": "Tập {number}",
    "{count} episode": "{count} tập",
    "{count} episodes": "{count} tập",
    "up to {quality} (hanime.tv doesn't serve 1080p without an account)":
        "tối đa {quality} (hanime.tv không cung cấp 1080p nếu không có tài khoản)",
    "This doesn't look like a hanime.tv video link.": "Đây có vẻ không phải là liên kết video của hanime.tv.",
    "aniworld.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "aniworld.to đã từ chối yêu cầu (HTTP 403) và trình duyệt dự phòng cũng không vượt qua được",
    "s.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "s.to đã từ chối yêu cầu (HTTP 403) và trình duyệt dự phòng cũng không vượt qua được",
    "Language: {names}": "Ngôn ngữ: {names}",
    "No animepahe language enabled - showing subtitles. Pick one in Settings → Languages":
        "Chưa bật ngôn ngữ nào của animepahe - đang hiển thị bản phụ đề. Hãy chọn một trong Cài đặt → Ngôn ngữ",
    "Only available as {languages} - switch it on in Settings → Languages":
        "Chỉ có bản {languages} - hãy bật trong Cài đặt → Ngôn ngữ",
    "no {language}": "không có {language}",
    "not on animepahe": "không có trên animepahe",
    "animepahe does not have season {seasons}": "animepahe không có mùa {seasons}",
    "animepahe does not have seasons {seasons}": "animepahe không có các mùa {seasons}",
    "starts at episode {number}": "bắt đầu từ tập {number}",
    "missing episode {numbers}": "thiếu tập {numbers}",
    "missing episodes {numbers}": "thiếu các tập {numbers}",
    "+{count} more": "+{count} tập khác",
    "Japanese · Sub": "Tiếng Nhật · Phụ đề",

    # --- Settings -----------------------------------------------------------
    "General": "Chung",
    "Search bars": "Thanh tìm kiếm",
    "Providers": "Nhà cung cấp",
    "Languages": "Ngôn ngữ",
    "Support": "Hỗ trợ",
    "App language:": "Ngôn ngữ ứng dụng:",
    "Restart Aniloader to switch to this language.": "Khởi động lại Aniloader để chuyển sang ngôn ngữ này.",
    "Theme:": "Giao diện:",
    "Dark": "Tối",
    "Light": "Sáng",
    "Neon": "Neon",
    "Neon color:": "Màu neon:",
    "Aqua": "Xanh ngọc",
    "Green": "Xanh lá",
    "Pink": "Hồng",
    "Purple": "Tím",
    "Orange": "Cam",
    "Yellow": "Vàng",
    "Blue": "Xanh dương",
    "Red": "Đỏ",
    "White": "Trắng",
    "Max quality:": "Chất lượng tối đa:",
    "Min quality:": "Chất lượng tối thiểu:",
    "Shutdown when done": "Tắt máy khi xong",
    "ON": "BẬT",
    "OFF": "TẮT",
    "Simultaneous DLs:": "Tải cùng lúc:",
    "More than 4 at once can cause occasional quality drops on some hosts - 3-4 is recommended.":
        "Tải hơn 4 tập cùng lúc đôi khi làm giảm chất lượng trên một số máy chủ - nên để 3-4.",
    "Download delay:": "Độ trễ giữa các lượt tải:",
    "Retries:": "Số lần thử lại:",
    "Set Download Path": "Chọn thư mục tải xuống",
    "No path set": "Chưa chọn thư mục",
    "Select Download Folder": "Chọn thư mục tải xuống",
    "Open Download Folder": "Mở thư mục tải xuống",
    "Could not open the download folder:": "Không thể mở thư mục tải xuống:",
    "Check that it still exists and that its drive is connected, or set a new download path.":
        "Hãy kiểm tra xem thư mục còn tồn tại và ổ đĩa của nó đã được kết nối chưa, hoặc chọn thư mục tải xuống khác.",
    "Website": "Trang web",
    "Search bar": "Thanh tìm kiếm",
    "Caching": "Bộ nhớ đệm",
    "Cache duration:": "Thời hạn bộ nhớ đệm:",
    "days": "ngày",
    "Drag to reorder  ·  click to toggle": "Kéo để sắp xếp  ·  nhấn để bật/tắt",
    "Need help, found a bug or have an idea?  Get in touch on Discord, or find the source code and the latest version below.":
        "Cần trợ giúp, phát hiện lỗi hay có ý tưởng?  Hãy liên hệ trên Discord, hoặc xem mã nguồn và phiên bản mới nhất bên dưới.",
    "Questions, bug reports and announcements": "Hỏi đáp, báo lỗi và thông báo",
    "Source code and releases": "Mã nguồn và các bản phát hành",
    "Official download page": "Trang tải xuống chính thức",

    # --- Bug report (F12, Settings → Support) -------------------------------
    "Create bug report (F12)": "Tạo báo cáo lỗi (F12)",
    "Download not working?  Press F12 anywhere in Aniloader, or click below, to save a bug report in the program folder - then send that file along with your message.":
        "Tải xuống không hoạt động?  Nhấn F12 ở bất kỳ đâu trong Aniloader, hoặc bấm nút bên dưới, để lưu báo cáo lỗi vào thư mục chương trình - rồi gửi tệp đó kèm tin nhắn của bạn.",
    "Bug report saved": "Đã lưu báo cáo lỗi",
    "Send this file along with a short description of what went wrong.":
        "Hãy gửi tệp này kèm một mô tả ngắn về sự cố đã xảy ra.",
    "Open folder": "Mở thư mục",
    "Bug report": "Báo cáo lỗi",
    "Could not save the bug report:": "Không thể lưu báo cáo lỗi:",

    # --- Downloads (main page) ----------------------------------------------
    "Search for a series, or paste a link": "Tìm một bộ phim hoặc dán liên kết",
    "Downloading": "Đang tải",
    "Pending": "Đang chờ",
    "Failed": "Thất bại",
    "Nothing downloading": "Không có gì đang tải",
    "Search for a series above, pick its episodes and confirm - the downloads show up here.":
        "Tìm một bộ phim ở trên, chọn các tập rồi xác nhận - các lượt tải sẽ hiện ở đây.",
    "The queue is empty": "Hàng chờ trống",
    "Episodes wait here until a download slot is free.":
        "Các tập chờ ở đây cho đến khi có chỗ tải trống.",
    "Starting…": "Đang bắt đầu…",
    "Cancelling…": "Đang hủy…",
    "Retry {count}/{limit}": "Thử lại {count}/{limit}",
    "Cancel download": "Hủy lượt tải",
    "Remove from queue": "Xóa khỏi hàng chờ",
    "Clear queue": "Xóa hàng chờ",
    "Remove every waiting episode from the queue": "Xóa mọi tập đang chờ khỏi hàng chờ",
    "Queued {count} episodes": "Đã thêm {count} tập vào hàng chờ",
    "Queued 1 episode": "Đã thêm 1 tập vào hàng chờ",
    "Nothing new to download": "Không có gì mới để tải",
    "{count} already downloaded": "{count} tập đã tải",
    "{count} already queued": "{count} tập đã có trong hàng chờ",
    "Removed from the queue": "Đã xóa khỏi hàng chờ",
    "Queue cleared": "Đã xóa hàng chờ",
    "{count} episodes removed": "Đã xóa {count} tập",
    "1 episode removed": "Đã xóa 1 tập",
    "Undo": "Hoàn tác",

    # --- Failed downloads ---------------------------------------------------
    "No failed downloads": "Không có lượt tải thất bại",
    "Downloads that run out of retries show up here, with what went wrong and a way to retry them.":
        "Các lượt tải đã hết số lần thử lại sẽ hiện ở đây, kèm lý do lỗi và cách thử lại.",
    "Select a failed download to see what went wrong.":
        "Chọn một lượt tải thất bại để xem lỗi là gì.",
    "Retry": "Thử lại",
    "Retry all": "Thử lại tất cả",
    "Queue every failed download again, first":
        "Đưa mọi lượt tải thất bại vào lại hàng chờ, lên đầu",
    "Retry selected": "Thử lại mục đã chọn",
    "Retry {count}": "Thử lại {count}",
    "Dismiss": "Bỏ qua",
    "Dismiss selected": "Bỏ qua mục đã chọn",
    "Dismiss {count}": "Bỏ qua {count}",
    "Clear list": "Xóa danh sách",
    "Remove every entry from the Failed list": "Xóa mọi mục khỏi danh sách thất bại",
    "Copy link": "Sao chép liên kết",
    "Copy links": "Sao chép các liên kết",
    "Copy error": "Sao chép lỗi",
    "Copies the error and the log of the attempt, in English - for a bug report or a message asking for help":
        "Sao chép lỗi và nhật ký của lần thử, bằng tiếng Anh - để gửi báo cáo lỗi hoặc tin nhắn nhờ trợ giúp",
    "Technical details": "Chi tiết kỹ thuật",
    "Failed at": "Thất bại lúc",
    "Attempts": "Số lần thử",
    "{run} of {allowed}": "{run}/{allowed}",
    "Saving to": "Lưu vào",
    "Episode page": "Trang tập phim",
    "The host said: {detail}": "Máy chủ báo: {detail}",
    "{count} downloads selected": "Đã chọn {count} lượt tải",
    "Yesterday, {time}": "Hôm qua, {time}",
    "Link copied": "Đã sao chép liên kết",
    "{count} links copied": "Đã sao chép {count} liên kết",
    "Error details copied": "Đã sao chép chi tiết lỗi",
    "Retrying {count} downloads first": "Đang thử lại {count} lượt tải trước tiên",
    "Retrying the download first": "Đang thử lại lượt tải này trước tiên",
    "Nothing to retry": "Không có gì để thử lại",
    "Enable a provider and a language for {sites} in Settings to retry the rest.":
        "Bật một nhà cung cấp và một ngôn ngữ cho {sites} trong Cài đặt để thử lại phần còn lại.",
    "{count} can no longer be downloaded with this version.":
        "{count} mục không còn tải được bằng phiên bản này.",
    "Dismissed": "Đã bỏ qua",
    "{count} dismissed": "Đã bỏ qua {count}",
    "Failed list cleared": "Đã xóa danh sách thất bại",
    "{count} entries removed": "Đã xóa {count} mục",
    "1 entry removed": "Đã xóa 1 mục",
    "Download failed": "Tải xuống thất bại",
    "{count} downloads failed": "{count} lượt tải thất bại",
    "Latest: {episode} - {reason}": "Mới nhất: {episode} - {reason}",
    "View": "Xem",

    # --- Why a download failed (Failed list) --------------------------------
    "Cancelled": "Đã hủy",
    "You cancelled this download. Retry to start it again.":
        "Bạn đã hủy lượt tải này. Hãy thử lại để bắt đầu lại.",
    "ffmpeg not found": "Không tìm thấy ffmpeg",
    "Put ffmpeg.exe next to Aniloader, or install ffmpeg and add it to your PATH.":
        "Đặt ffmpeg.exe cạnh Aniloader, hoặc cài ffmpeg và thêm vào PATH.",
    "Nothing enabled to try": "Không có gì được bật để thử",
    "Enable at least one of this website's providers and languages in Settings.":
        "Bật ít nhất một nhà cung cấp và một ngôn ngữ của trang web này trong Cài đặt.",
    "Could not save the file": "Không thể lưu tệp",
    "Check that the download folder exists, can be written to and has free space.":
        "Kiểm tra xem thư mục tải xuống có tồn tại, ghi được và còn dung lượng trống không.",
    "Unexpected error": "Lỗi không mong muốn",
    "Something went wrong inside Aniloader. Press F12 to save a bug report and send it in.":
        "Đã xảy ra lỗi bên trong Aniloader. Nhấn F12 để lưu báo cáo lỗi rồi gửi đi.",
    "Access denied by the host (403)": "Máy chủ từ chối truy cập (403)",
    "The stream link expired or the host refused it. Retrying later usually works.":
        "Liên kết luồng đã hết hạn hoặc bị máy chủ từ chối. Thử lại sau thường sẽ được.",
    "Video not found on the host (404)": "Không tìm thấy video trên máy chủ (404)",
    "The host no longer has this video. Enabling more providers in Settings may help.":
        "Máy chủ không còn video này. Bật thêm nhà cung cấp trong Cài đặt có thể giúp ích.",
    "Too many requests (429)": "Quá nhiều yêu cầu (429)",
    "The host is limiting downloads. Raise the download delay in Settings → General, then retry.":
        "Máy chủ đang giới hạn lượt tải. Tăng độ trễ giữa các lượt tải trong Cài đặt → Chung rồi thử lại.",
    "Network error": "Lỗi mạng",
    "The connection failed or timed out. Check your internet connection and retry.":
        "Kết nối bị lỗi hoặc hết thời gian chờ. Kiểm tra kết nối internet rồi thử lại.",
    "No link for your languages and providers":
        "Không có liên kết cho ngôn ngữ và nhà cung cấp của bạn",
    "This episode is not offered in the languages and providers you enabled. Enable more of them in Settings.":
        "Tập này không có ở các ngôn ngữ và nhà cung cấp bạn đã bật. Hãy bật thêm trong Cài đặt.",
    "No working stream found": "Không tìm thấy luồng nào hoạt động",
    "Every link was tried, but none could be downloaded in your quality range. Retry later, or widen the range or enable more providers.":
        "Đã thử mọi liên kết nhưng không cái nào tải được trong khoảng chất lượng của bạn. Hãy thử lại sau, nới rộng khoảng chất lượng hoặc bật thêm nhà cung cấp.",
    "See the technical details, or press F12 to save a bug report.":
        "Xem chi tiết kỹ thuật, hoặc nhấn F12 để lưu báo cáo lỗi.",

    # --- Status bar and messages --------------------------------------------
    "{count} downloading": "{count} đang tải",
    "{count} pending": "{count} đang chờ",
    "{count} failed": "{count} thất bại",
    "Show the failed downloads": "Hiện các lượt tải thất bại",
    "Try again": "Thử lại",
    "Close": "Đóng",
    "Copy path": "Sao chép đường dẫn",

    # --- Download languages (Settings → Languages, download progress) -------
    "Japanese · English Sub": "Tiếng Nhật · Phụ đề tiếng Anh",
    "English Dub": "Lồng tiếng Anh",
    "Japanese · German Sub": "Tiếng Nhật · Phụ đề tiếng Đức",
    "German Dub": "Lồng tiếng Đức",
    "Japanese · Portuguese (Brazil) Sub": "Tiếng Nhật · Phụ đề tiếng Bồ Đào Nha (Brazil)",
    "Japanese · Spanish Sub": "Tiếng Nhật · Phụ đề tiếng Tây Ban Nha",
    "Japanese · Spanish (Latin America) Sub": "Tiếng Nhật · Phụ đề tiếng Tây Ban Nha (Mỹ Latinh)",
    "Japanese · French Sub": "Tiếng Nhật · Phụ đề tiếng Pháp",
    "Japanese · Indonesian Sub": "Tiếng Nhật · Phụ đề tiếng Indonesia",
    "Japanese · Thai Sub": "Tiếng Nhật · Phụ đề tiếng Thái",
    "Japanese · Vietnamese Sub": "Tiếng Nhật · Phụ đề tiếng Việt",
}
