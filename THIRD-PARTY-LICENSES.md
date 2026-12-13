# Third-party licenses

Aniloader itself is licensed under the Apache License 2.0 - see `LICENSE.txt`.

It is distributed with, and builds on, the components below. Two of them are
copyleft and carry obligations that travel with every copy of the program, so
this notice and the license texts under `Licenses/` must be kept with any
redistribution, source or binary.

## Copyleft components

| Component | Version | License | Texts |
|---|---|---|---|
| **FFmpeg** (`ffmpeg.exe`, `ffprobe.exe`) | 8.0 / 8.1.1 `essentials_build-www.gyan.dev` | **GPL v3** | [`Licenses/FFmpeg/`](Licenses/FFmpeg/) |
| **Qt for Python** (PySide6, shiboken6) | 6.11.1 | **LGPL v3** | [`Licenses/Qt-PySide6/`](Licenses/Qt-PySide6/) |

**FFmpeg** is GPLv3 rather than LGPL because these builds are configured with
`--enable-gpl --enable-version3`. Aniloader does not link it: `ffmpeg.exe` and
`ffprobe.exe` are run as separate processes, so they are distributed alongside
Aniloader rather than built into it, and Aniloader's own code remains Apache
2.0. The `README.txt` in that folder records where the corresponding source
is, as GPLv3 section 6 requires.

**Qt/PySide6** is used as a shared library under LGPLv3. Qt is loaded from
ordinary DLLs and never statically linked, so a recipient can replace it with
their own build - the condition LGPLv3 section 4(d)(1) sets. That folder's
`README.txt` has the details and the source links.

## Permissive components

Installed from PyPI via `requirements.txt`; none constrains how Aniloader is
licensed or distributed:

| Package | License |
|---|---|
| requests | Apache-2.0 |
| aiohttp | Apache-2.0 / MIT |
| beautifulsoup4 | MIT |
| lxml | BSD-3-Clause |
| m3u8 | MIT |
| pycryptodome | BSD / public domain |
| seleniumbase | MIT |
| selenium | Apache-2.0 |
| psutil | BSD-3-Clause |
| PyInstaller *(build only)* | GPL-2.0-or-later, with the bootloader exception that permits shipping the frozen application under any license |

Also included: MIT, © 2023 ZKWolf (wolfswolke) -
[`Licenses/Wolfswolke/MIT.txt`](Licenses/Wolfswolke/MIT.txt).
