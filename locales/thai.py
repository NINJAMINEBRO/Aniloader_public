"""Thai interface texts - see i18n.py for how they are used."""

TRANSLATIONS: dict[str, str] = {
    # --- Main window --------------------------------------------------------
    "Settings": "การตั้งค่า",
    "Update": "อัปเดต",
    "Update to {build}": "อัปเดตเป็น {build}",
    "Installed build: {build}": "เวอร์ชันที่ติดตั้ง: {build}",
    "Available build: {build}": "เวอร์ชันใหม่: {build}",
    "Type something...": "พิมพ์อะไรสักอย่าง...",
    "Confirm": "ยืนยัน",
    "Back": "ย้อนกลับ",
    "Under Development": "อยู่ระหว่างพัฒนา",
    "Invalid URL": "URL ไม่ถูกต้อง",
    "No enabled providers or languages for this site": "ไม่มีผู้ให้บริการหรือภาษาที่เปิดใช้สำหรับเว็บนี้",
    "No enabled providers for this site": "ไม่มีผู้ให้บริการที่เปิดใช้สำหรับเว็บนี้",
    "No enabled languages for this site": "ไม่มีภาษาที่เปิดใช้สำหรับเว็บนี้",
    "fetching titles: {sites}": "กำลังดึงรายชื่อเรื่อง: {sites}",

    # --- Updating -----------------------------------------------------------
    "Update Aniloader": "อัปเดต Aniloader",
    "Update from build {installed} to {available}?": "อัปเดตจากเวอร์ชัน {installed} เป็น {available} หรือไม่?",
    "The new version is downloaded and started, and this one is removed once it has closed.":
        "ระบบจะดาวน์โหลดและเปิดเวอร์ชันใหม่ แล้วลบเวอร์ชันนี้ทิ้งเมื่อปิดลง",
    "{downloading} download(s) in progress and {queued} queued will be cancelled.  Part-finished episodes are deleted and can be queued again after the restart.":
        "การดาวน์โหลดที่กำลังทำงาน {downloading} รายการ และที่รอคิว {queued} รายการจะถูกยกเลิก  ตอนที่ดาวน์โหลดไม่เสร็จจะถูกลบ และเพิ่มเข้าคิวใหม่ได้หลังรีสตาร์ต",
    "Yes": "ใช่",
    "No": "ไม่",
    "Downloading…": "กำลังดาวน์โหลด…",
    "Update failed": "อัปเดตไม่สำเร็จ",
    "Could not install the update:": "ติดตั้งอัปเดตไม่ได้:",
    "No release has been published yet.": "ยังไม่มีเวอร์ชันที่เผยแพร่",
    "The version file lists a newer build, but there is no release to download from.":
        "ไฟล์เวอร์ชันระบุว่ามีเวอร์ชันใหม่กว่า แต่ยังไม่มีเวอร์ชันที่เผยแพร่ให้ดาวน์โหลด",
    "The newest release has no .exe attached, so there is nothing to install.":
        "เวอร์ชันล่าสุดไม่มีไฟล์ .exe แนบมา จึงไม่มีอะไรให้ติดตั้ง",
    "The download ended early - check your connection and try again.":
        "การดาวน์โหลดหยุดก่อนเสร็จ - ตรวจสอบการเชื่อมต่อแล้วลองใหม่",
    "The download failed - check your connection and try again.":
        "ดาวน์โหลดไม่สำเร็จ - ตรวจสอบการเชื่อมต่อแล้วลองใหม่",
    "Could not save the download:": "บันทึกไฟล์ที่ดาวน์โหลดไม่ได้:",
    "Could not download the update:": "ดาวน์โหลดอัปเดตไม่ได้:",
    "Could not clear the previous build at:": "ลบเวอร์ชันก่อนหน้าไม่ได้ที่:",
    "Delete that file and try again.": "ลบไฟล์นั้นแล้วลองใหม่",
    "Could not move the current build aside:": "ย้ายเวอร์ชันปัจจุบันออกไม่ได้:",
    "Updating needs write access to the app's folder.":
        "การอัปเดตต้องมีสิทธิ์เขียนในโฟลเดอร์ของแอป",
    "Could not install the new build:": "ติดตั้งเวอร์ชันใหม่ไม่ได้:",
    "The update installed but would not start:": "ติดตั้งอัปเดตแล้ว แต่เปิดไม่ขึ้น:",
    "Start it yourself from:": "เปิดด้วยตนเองได้จาก:",
    "The update installed but stopped immediately after starting (exit code {code}).":
        "ติดตั้งอัปเดตแล้ว แต่ปิดตัวทันทีหลังเปิด (รหัสออก {code})",

    # --- Download panels ----------------------------------------------------
    "(retry {count}/{limit})": "(ลองใหม่ {count}/{limit})",
    "ffmpeg not found - install it and add it to your PATH, then retry":
        "ไม่พบ ffmpeg - โปรดติดตั้งและเพิ่มลงใน PATH แล้วลองใหม่",
    "already downloaded - skipping": "ดาวน์โหลดแล้ว - ข้าม",
    "could not create folder {folder}: {error}": "สร้างโฟลเดอร์ {folder} ไม่ได้: {error}",
    "skipped: {language} / {provider} not available": "ข้าม: ไม่มี {language} / {provider}",
    "Trying {combination}": "กำลังลอง {combination}",
    "error with {provider}: {error}": "เกิดข้อผิดพลาดกับ {provider}: {error}",

    # --- Shutdown warning ---------------------------------------------------
    "All downloads are finished.": "ดาวน์โหลดเสร็จทั้งหมดแล้ว",
    "The PC will shut down in {seconds} seconds.": "คอมพิวเตอร์จะปิดในอีก {seconds} วินาที",
    "The PC will shut down in 1 second.": "คอมพิวเตอร์จะปิดในอีก 1 วินาที",
    "Cancel shutdown": "ยกเลิกการปิดเครื่อง",
    "Closing this window lets the shutdown go ahead.":
        "หากปิดหน้าต่างนี้ เครื่องจะยังคงปิดตามกำหนด",
    "Could not cancel the shutdown - run {command} to stop it.":
        "ยกเลิกการปิดเครื่องไม่ได้ - รัน {command} เพื่อหยุด",

    # --- Series pages -------------------------------------------------------
    "From:": "จาก:",
    "To:": "ถึง:",
    "Fetching seasons…": "กำลังดึงข้อมูลซีซัน…",
    "No episodes found": "ไม่พบตอน",
    "Error: {message}": "ข้อผิดพลาด: {message}",
    "Ep. {number} - {title}": "ตอนที่ {number} - {title}",
    "Ep. {number} - {title}  (Overall: {overall})": "ตอนที่ {number} - {title}  (รวม: {overall})",
    "Movie {number} - {title}": "ภาพยนตร์ {number} - {title}",
    "Episode {number}": "ตอนที่ {number}",
    "{count} episode": "{count} ตอน",
    "{count} episodes": "{count} ตอน",
    "up to {quality} (hanime.tv doesn't serve 1080p without an account)":
        "สูงสุด {quality} (hanime.tv ไม่ให้ 1080p หากไม่มีบัญชี)",
    "This doesn't look like a hanime.tv video link.": "ลิงก์นี้ดูไม่เหมือนลิงก์วิดีโอของ hanime.tv",
    "aniworld.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "aniworld.to ปฏิเสธคำขอ (HTTP 403) และเบราว์เซอร์สำรองก็ผ่านไม่ได้เช่นกัน",
    "s.to refused the request (HTTP 403) and the browser fallback could not get past it either":
        "s.to ปฏิเสธคำขอ (HTTP 403) และเบราว์เซอร์สำรองก็ผ่านไม่ได้เช่นกัน",
    "Language: {names}": "ภาษา: {names}",
    "No animepahe language enabled - showing subtitles. Pick one in Settings → Languages":
        "ยังไม่ได้เปิดใช้ภาษาของ animepahe - กำลังแสดงแบบซับ เลือกภาษาได้ที่ การตั้งค่า → ภาษา",
    "Only available as {languages} - switch it on in Settings → Languages":
        "มีเฉพาะแบบ {languages} - เปิดใช้ได้ที่ การตั้งค่า → ภาษา",
    "no {language}": "ไม่มี{language}",
    "not on animepahe": "ไม่มีบน animepahe",
    "animepahe does not have season {seasons}": "animepahe ไม่มีซีซัน {seasons}",
    "animepahe does not have seasons {seasons}": "animepahe ไม่มีซีซัน {seasons}",
    "starts at episode {number}": "เริ่มที่ตอนที่ {number}",
    "missing episode {numbers}": "ขาดตอนที่ {numbers}",
    "missing episodes {numbers}": "ขาดตอนที่ {numbers}",
    "+{count} more": "และอีก {count} ตอน",
    "Japanese · Sub": "ญี่ปุ่น · ซับ",

    # --- Settings -----------------------------------------------------------
    "General": "ทั่วไป",
    "Search bars": "แถบค้นหา",
    "Providers": "ผู้ให้บริการ",
    "Languages": "ภาษา",
    "Support": "ช่วยเหลือ",
    "App language:": "ภาษาของแอป:",
    "Restart Aniloader to switch to this language.": "รีสตาร์ต Aniloader เพื่อเปลี่ยนเป็นภาษานี้",
    "Theme:": "ธีม:",
    "Dark": "มืด",
    "Light": "สว่าง",
    "Neon": "นีออน",
    "Neon color:": "สีนีออน:",
    "Aqua": "ฟ้าอมเขียว",
    "Green": "เขียว",
    "Pink": "ชมพู",
    "Purple": "ม่วง",
    "Orange": "ส้ม",
    "Yellow": "เหลือง",
    "Blue": "น้ำเงิน",
    "Red": "แดง",
    "White": "ขาว",
    "Max quality:": "คุณภาพสูงสุด:",
    "Min quality:": "คุณภาพต่ำสุด:",
    "Shutdown when done": "ปิดเครื่องเมื่อเสร็จ",
    "ON": "เปิด",
    "OFF": "ปิด",
    "Simultaneous DLs:": "ดาวน์โหลดพร้อมกัน:",
    "More than 4 at once can cause occasional quality drops on some hosts - 3-4 is recommended.":
        "ดาวน์โหลดพร้อมกันมากกว่า 4 รายการ อาจทำให้คุณภาพลดลงเป็นบางครั้งในบางโฮสต์ - แนะนำ 3-4",
    "Download delay:": "หน่วงเวลาดาวน์โหลด:",
    "Retries:": "ลองใหม่:",
    "Set Download Path": "ตั้งโฟลเดอร์ดาวน์โหลด",
    "No path set": "ยังไม่ได้ตั้งโฟลเดอร์",
    "Select Download Folder": "เลือกโฟลเดอร์ดาวน์โหลด",
    "Open Download Folder": "เปิดโฟลเดอร์ดาวน์โหลด",
    "Could not open the download folder:": "ไม่สามารถเปิดโฟลเดอร์ดาวน์โหลดได้:",
    "Check that it still exists and that its drive is connected, or set a new download path.":
        "ตรวจสอบว่าโฟลเดอร์ยังอยู่และไดรฟ์ของโฟลเดอร์เชื่อมต่ออยู่ หรือตั้งโฟลเดอร์ดาวน์โหลดใหม่",
    "Website": "เว็บไซต์",
    "Search bar": "แถบค้นหา",
    "Caching": "แคช",
    "Cache duration:": "ระยะเวลาแคช:",
    "days": "วัน",
    "Drag to reorder  ·  click to toggle": "ลากเพื่อจัดลำดับ  ·  คลิกเพื่อเปิด/ปิด",
    "Need help, found a bug or have an idea?  Get in touch on Discord, or find the source code and the latest version below.":
        "ต้องการความช่วยเหลือ เจอบั๊ก หรือมีไอเดีย?  ติดต่อได้ที่ Discord หรือดูซอร์สโค้ดและเวอร์ชันล่าสุดด้านล่าง",
    "Questions, bug reports and announcements": "คำถาม รายงานบั๊ก และประกาศ",
    "Source code and releases": "ซอร์สโค้ดและเวอร์ชันที่เผยแพร่",
    "Official download page": "หน้าดาวน์โหลดอย่างเป็นทางการ",

    # --- Bug report (F12, Settings → Support) -------------------------------
    "Create bug report (F12)": "สร้างรายงานบั๊ก (F12)",
    "Download not working?  Press F12 anywhere in Aniloader, or click below, to save a bug report in the program folder - then send that file along with your message.":
        "ดาวน์โหลดไม่ได้?  กด F12 ที่ไหนก็ได้ใน Aniloader หรือคลิกด้านล่าง เพื่อบันทึกรายงานบั๊กไว้ในโฟลเดอร์ของโปรแกรม แล้วส่งไฟล์นั้นมาพร้อมข้อความของคุณ",
    "Bug report saved": "บันทึกรายงานบั๊กแล้ว",
    "Send this file along with a short description of what went wrong.":
        "ส่งไฟล์นี้พร้อมคำอธิบายสั้น ๆ ว่าเกิดปัญหาอะไร",
    "Open folder": "เปิดโฟลเดอร์",
    "Bug report": "รายงานบั๊ก",
    "Could not save the bug report:": "บันทึกรายงานบั๊กไม่ได้:",

    # --- Downloads (main page) ----------------------------------------------
    "Search for a series, or paste a link": "ค้นหาซีรีส์ หรือวางลิงก์",
    "Downloading": "กำลังดาวน์โหลด",
    "Pending": "รอคิว",
    "Failed": "ล้มเหลว",
    "Nothing downloading": "ไม่มีรายการที่กำลังดาวน์โหลด",
    "Search for a series above, pick its episodes and confirm - the downloads show up here.":
        "ค้นหาซีรีส์ด้านบน เลือกตอน แล้วกดยืนยัน - รายการดาวน์โหลดจะแสดงที่นี่",
    "The queue is empty": "คิวว่างอยู่",
    "Episodes wait here until a download slot is free.":
        "ตอนต่างๆ จะรอที่นี่จนกว่าจะมีช่องดาวน์โหลดว่าง",
    "Starting…": "กำลังเริ่ม…",
    "Cancelling…": "กำลังยกเลิก…",
    "Retry {count}/{limit}": "ลองใหม่ {count}/{limit}",
    "Cancel download": "ยกเลิกการดาวน์โหลด",
    "Remove from queue": "นำออกจากคิว",
    "Clear queue": "ล้างคิว",
    "Remove every waiting episode from the queue": "นำทุกตอนที่รออยู่ออกจากคิว",
    "Queued {count} episodes": "เพิ่ม {count} ตอนเข้าคิวแล้ว",
    "Queued 1 episode": "เพิ่ม 1 ตอนเข้าคิวแล้ว",
    "Nothing new to download": "ไม่มีอะไรใหม่ให้ดาวน์โหลด",
    "{count} already downloaded": "ดาวน์โหลดแล้ว {count} ตอน",
    "{count} already queued": "อยู่ในคิวแล้ว {count} ตอน",
    "Removed from the queue": "นำออกจากคิวแล้ว",
    "Queue cleared": "ล้างคิวแล้ว",
    "{count} episodes removed": "นำออก {count} ตอนแล้ว",
    "1 episode removed": "นำออก 1 ตอนแล้ว",
    "Undo": "เลิกทำ",

    # --- Failed downloads ---------------------------------------------------
    "No failed downloads": "ไม่มีการดาวน์โหลดที่ล้มเหลว",
    "Downloads that run out of retries show up here, with what went wrong and a way to retry them.":
        "รายการที่ลองใหม่ครบแล้วแต่ยังล้มเหลวจะแสดงที่นี่ พร้อมสาเหตุและวิธีลองใหม่",
    "Select a failed download to see what went wrong.":
        "เลือกรายการที่ดาวน์โหลดล้มเหลวเพื่อดูว่าเกิดอะไรขึ้น",
    "Retry": "ลองใหม่",
    "Retry all": "ลองใหม่ทั้งหมด",
    "Queue every failed download again, first":
        "นำการดาวน์โหลดที่ล้มเหลวทั้งหมดกลับเข้าคิวอีกครั้ง โดยไว้หน้าสุด",
    "Retry selected": "ลองใหม่รายการที่เลือก",
    "Retry {count}": "ลองใหม่ {count} รายการ",
    "Dismiss": "นำออก",
    "Dismiss selected": "นำรายการที่เลือกออก",
    "Dismiss {count}": "นำออก {count} รายการ",
    "Clear list": "ล้างรายการ",
    "Remove every entry from the Failed list": "นำทุกรายการออกจากรายการที่ล้มเหลว",
    "Copy link": "คัดลอกลิงก์",
    "Copy links": "คัดลอกลิงก์ทั้งหมด",
    "Copy error": "คัดลอกข้อผิดพลาด",
    "Copies the error and the log of the attempt, in English - for a bug report or a message asking for help":
        "คัดลอกข้อผิดพลาดและบันทึกของการลองครั้งนั้นเป็นภาษาอังกฤษ - สำหรับรายงานบั๊กหรือข้อความขอความช่วยเหลือ",
    "Technical details": "รายละเอียดทางเทคนิค",
    "Failed at": "ล้มเหลวเมื่อ",
    "Attempts": "จำนวนครั้งที่ลอง",
    "{run} of {allowed}": "{run} จาก {allowed}",
    "Saving to": "บันทึกไปที่",
    "Episode page": "หน้าตอน",
    "The host said: {detail}": "โฮสต์แจ้งว่า: {detail}",
    "{count} downloads selected": "เลือกอยู่ {count} รายการ",
    "Yesterday, {time}": "เมื่อวาน {time}",
    "Link copied": "คัดลอกลิงก์แล้ว",
    "{count} links copied": "คัดลอก {count} ลิงก์แล้ว",
    "Error details copied": "คัดลอกรายละเอียดข้อผิดพลาดแล้ว",
    "Retrying {count} downloads first": "กำลังลองใหม่ {count} รายการก่อน",
    "Retrying the download first": "กำลังลองใหม่รายการนี้ก่อน",
    "Nothing to retry": "ไม่มีรายการให้ลองใหม่",
    "Enable a provider and a language for {sites} in Settings to retry the rest.":
        "เปิดใช้ผู้ให้บริการและภาษาสำหรับ {sites} ในการตั้งค่า เพื่อลองใหม่ส่วนที่เหลือ",
    "{count} can no longer be downloaded with this version.":
        "{count} รายการไม่สามารถดาวน์โหลดด้วยเวอร์ชันนี้ได้อีกแล้ว",
    "Dismissed": "นำออกแล้ว",
    "{count} dismissed": "นำออก {count} รายการแล้ว",
    "Failed list cleared": "ล้างรายการที่ล้มเหลวแล้ว",
    "{count} entries removed": "นำออก {count} รายการแล้ว",
    "1 entry removed": "นำออก 1 รายการแล้ว",
    "Download failed": "ดาวน์โหลดล้มเหลว",
    "{count} downloads failed": "ดาวน์โหลดล้มเหลว {count} รายการ",
    "Latest: {episode} - {reason}": "ล่าสุด: {episode} - {reason}",
    "View": "ดู",

    # --- Why a download failed (Failed list) --------------------------------
    "Cancelled": "ยกเลิกแล้ว",
    "You cancelled this download. Retry to start it again.":
        "คุณยกเลิกการดาวน์โหลดนี้ กดลองใหม่เพื่อเริ่มอีกครั้ง",
    "ffmpeg not found": "ไม่พบ ffmpeg",
    "Put ffmpeg.exe next to Aniloader, or install ffmpeg and add it to your PATH.":
        "วาง ffmpeg.exe ไว้ข้าง Aniloader หรือติดตั้ง ffmpeg แล้วเพิ่มลงใน PATH",
    "Nothing enabled to try": "ไม่มีตัวเลือกที่เปิดใช้ให้ลอง",
    "Enable at least one of this website's providers and languages in Settings.":
        "เปิดใช้ผู้ให้บริการและภาษาของเว็บไซต์นี้อย่างน้อยอย่างละหนึ่งรายการในการตั้งค่า",
    "Could not save the file": "บันทึกไฟล์ไม่ได้",
    "Check that the download folder exists, can be written to and has free space.":
        "ตรวจสอบว่าโฟลเดอร์ดาวน์โหลดมีอยู่จริง เขียนไฟล์ได้ และมีพื้นที่ว่าง",
    "Unexpected error": "ข้อผิดพลาดที่ไม่คาดคิด",
    "Something went wrong inside Aniloader. Press F12 to save a bug report and send it in.":
        "เกิดข้อผิดพลาดภายใน Aniloader กด F12 เพื่อบันทึกรายงานบั๊กแล้วส่งมา",
    "Access denied by the host (403)": "โฮสต์ปฏิเสธการเข้าถึง (403)",
    "The stream link expired or the host refused it. Retrying later usually works.":
        "ลิงก์สตรีมหมดอายุหรือโฮสต์ปฏิเสธ ลองใหม่ภายหลังมักจะได้ผล",
    "Video not found on the host (404)": "ไม่พบวิดีโอบนโฮสต์ (404)",
    "The host no longer has this video. Enabling more providers in Settings may help.":
        "โฮสต์ไม่มีวิดีโอนี้แล้ว การเปิดใช้ผู้ให้บริการเพิ่มในการตั้งค่าอาจช่วยได้",
    "Too many requests (429)": "คำขอมากเกินไป (429)",
    "The host is limiting downloads. Raise the download delay in Settings → General, then retry.":
        "โฮสต์กำลังจำกัดการดาวน์โหลด เพิ่มการหน่วงเวลาดาวน์โหลดใน การตั้งค่า → ทั่วไป แล้วลองใหม่",
    "Network error": "ข้อผิดพลาดของเครือข่าย",
    "The connection failed or timed out. Check your internet connection and retry.":
        "การเชื่อมต่อล้มเหลวหรือหมดเวลา ตรวจสอบการเชื่อมต่ออินเทอร์เน็ตแล้วลองใหม่",
    "No link for your languages and providers": "ไม่มีลิงก์สำหรับภาษาและผู้ให้บริการที่คุณเลือก",
    "This episode is not offered in the languages and providers you enabled. Enable more of them in Settings.":
        "ตอนนี้ไม่มีในภาษาและผู้ให้บริการที่คุณเปิดใช้ เปิดใช้เพิ่มได้ในการตั้งค่า",
    "No working stream found": "ไม่พบสตรีมที่ใช้งานได้",
    "Every link was tried, but none could be downloaded in your quality range. Retry later, or widen the range or enable more providers.":
        "ลองทุกลิงก์แล้ว แต่ไม่มีลิงก์ใดดาวน์โหลดได้ในช่วงคุณภาพที่คุณตั้งไว้ ลองใหม่ภายหลัง ขยายช่วงคุณภาพ หรือเปิดใช้ผู้ให้บริการเพิ่ม",
    "See the technical details, or press F12 to save a bug report.":
        "ดูรายละเอียดทางเทคนิค หรือกด F12 เพื่อบันทึกรายงานบั๊ก",

    # --- Status bar and messages --------------------------------------------
    "{count} downloading": "กำลังดาวน์โหลด {count}",
    "{count} pending": "รอคิว {count}",
    "{count} failed": "ล้มเหลว {count}",
    "Show the failed downloads": "แสดงการดาวน์โหลดที่ล้มเหลว",
    "Try again": "ลองอีกครั้ง",
    "Close": "ปิด",
    "Copy path": "คัดลอกพาธ",

    # --- Download languages (Settings → Languages, download progress) -------
    "Japanese · English Sub": "ญี่ปุ่น · ซับอังกฤษ",
    "English Dub": "พากย์อังกฤษ",
    "Japanese · German Sub": "ญี่ปุ่น · ซับเยอรมัน",
    "German Dub": "พากย์เยอรมัน",
    "Japanese · Portuguese (Brazil) Sub": "ญี่ปุ่น · ซับโปรตุเกส (บราซิล)",
    "Japanese · Spanish Sub": "ญี่ปุ่น · ซับสเปน",
    "Japanese · Spanish (Latin America) Sub": "ญี่ปุ่น · ซับสเปน (ละตินอเมริกา)",
    "Japanese · French Sub": "ญี่ปุ่น · ซับฝรั่งเศส",
    "Japanese · Indonesian Sub": "ญี่ปุ่น · ซับอินโดนีเซีย",
    "Japanese · Thai Sub": "ญี่ปุ่น · ซับไทย",
    "Japanese · Vietnamese Sub": "ญี่ปุ่น · ซับเวียดนาม",
}
