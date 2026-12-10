# PC download list for the Town Story Engine test (2026-12-10)

Checked from the Linux machine with pip and curl. Nothing was installed. Nothing was run from the engine. The Blender ZIP was not downloaded.

## 1. Python packages (Windows x64)

Python 3.13: every pin has a ready-made wheel. No change to the pins.
Python 3.12: one change. pocketsphinx 5.1.1 has NO Windows wheel for 3.12 (PyPI lists 5.1.1 but only 5.0.3 and 5.0.4 have cp312 win_amd64 wheels). Nearest is pocketsphinx 5.0.4. It is a different version from the Linux run, so behaviour is not verified. Prefer Python 3.13.

Notes:
- opencv-python-headless 5.1.0.95 is an abi3 wheel (cp37-abi3-win_amd64). The download needed `--abi cp313 --abi abi3 --abi none` (same for 3.12). Same file for both Pythons.
- Dependencies are the same as on Linux: cffi 2.1.1, pycparser 3.12, sounddevice 0.5.6, typing_extensions 4.16.0. On Windows the sounddevice and soundfile wheels are py3-none-win_amd64 and carry their own PortAudio and libsndfile DLLs, so no system library is needed (not run to confirm).

Wheels (sha256 from `pip hash`):

| Package | Py3.13 wheel | Py3.13 sha256 | Py3.12 sha256 |
|---|---|---|---|
| numpy 2.5.5 | cp313-win_amd64 | e0608d1585557b68dcb6a70a41654f7536567960afad79d91752d2863b242b68 | 919eb420662b0b4ba34889df503f3d5329775b0c1d5f7e5f5af4fba8315b1e30 |
| scipy 1.18.1 | cp313-win_amd64 | 559ed65f60c1af5a03f3912605a1b5114f522c7c32fb23c3376ae8f03219fe28 | 5e4d44984abc0020154ea81b247adeddcc3ac5527b975ff798bd1ba0adc513c2 |
| pillow 13.0.0 | cp313-win_amd64 | 9dda0788a9932776a75d8bcc020076edc308ce2508b51f6739a45e3158b3fc42 | ff3fe9eb621fbb9db4c4be33ab946f6bac5f98ab50ca8d3260503653656c961b |
| opencv-python-headless 5.1.0.95 | cp37-abi3-win_amd64 | 2fd11ce2e88feb28869ad5762a31546ce0062e7c55c130c425ccd3918a19e4fa | same |
| soundfile 0.14.0 | py2.py3-none-win_amd64 | 299491d3499460fb1b74bb4bd78b57ffc2d243a5fafa7b6ec1b264875c78453e | same |
| pocketsphinx | 5.1.1 cp313-win_amd64 | 2ba7e6789a67119f581b85d156e523cd1876af5d30ebacbf7ed3cd85f61ec382 | 5.0.4 cp312: fd4f9bf9e3643ab00dd7978b64f34876189f4720231636b5185e8e8589c49e16 |
| cffi 2.1.1 | cp313-win_amd64 | 1aa5645c30469b09530c4ebca77ebf8f17618293c58f8549cb1a543a50236e7d | f53e442b08449d42821fa4a4fba000095af9f62742a500f978a9f557ec44339a |
| pycparser 3.12 | py3-none-any | a076f3f489b39b43ed13563a1dafe42447445bec2e294154ec5c57fcdda4c85e | same |
| sounddevice 0.5.6 | py3-none-win_amd64 | 7f4162f514f007b0bf25a3ccfed3f1705bc2ec311888a90232729eec4f57a4f4 | same |
| typing_extensions 4.16.0 | py3-none-any | 481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8 | same |
| imageio-ffmpeg 0.8.2 | py3-none-win_amd64 | c5d528e1daa9c17c71d7a600c31e1a0983ca739a20dd014159b2b7431b0b1ea7 | same |

## 2. Requirements files

- /home/user/loose-change-island/products/story-clips/engine-test/requirements-win-py313.txt
- /home/user/loose-change-island/products/story-clips/engine-test/requirements-win-py312.txt

Each has every package with `--hash=sha256:`. Verified here: `pip install --dry-run --require-hashes --only-binary=:all:` with the Windows platform flags resolves both files and lists all 11 packages. Not verified: an actual install on Windows.
Command on the PC: `python -m pip install --require-hashes --only-binary=:all: -r <file>` inside a venv in the one install folder.

## 3. ffmpeg without an installer: imageio-ffmpeg

- Version 0.8.2 (newest on PyPI when checked). File imageio_ffmpeg-0.8.2-py3-none-win_amd64.whl. sha256 c5d528e1daa9c17c71d7a600c31e1a0983ca739a20dd014159b2b7431b0b1ea7.
- Inside: imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe, 105,423,872 bytes (about 100 MiB). So the build is ffmpeg 9.0.2 (from the file name; I did not run it, it is a Windows exe).
- It is a real static build. Its embedded configure string includes --enable-gpl --enable-version3 --enable-libx264 --enable-libx265 and more. So the exe is a GPL build.
- imageio-ffmpeg has no dependencies (no Requires-Dist in METADATA). Requires Python 3.10 or newer.
- Licence note in the wheel: BSD-2-Clause, copyright 2019-2025 imageio. That covers the Python wrapper only. The ffmpeg exe is GPL v3 per its build flags. We only use it on the PC and do not redistribute it, so this is fine for us. Do not commit it.
- No ffprobe in the wheel. The engine does not need it (from the Linux run).
- Expose as ffmpeg.exe: after the pip install, copy
  `<venv>\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe`
  to `<install folder>\tools\ffmpeg.exe`, and put `<install folder>\tools` on PATH for the engine shell only (session PATH, not a system change). Then check `ffmpeg -version` shows 9.0.2.
- Both requirements files include it.

## 4. Blender 5.2.5 for Windows x64 (portable ZIP)

- Listing fetched from https://download.blender.org/release/Blender5.2/
- File: blender-5.2.5-windows-x64.zip
- Size: 405,726,688 bytes (listing and HTTP content-length agree)
- Date on listing: 24-Nov-2026
- URL: https://download.blender.org/release/Blender5.2/blender-5.2.5-windows-x64.zip
- Checksum file: https://download.blender.org/release/Blender5.2/blender-5.2.5.sha256
- SHA-256 of the ZIP: 1fad54a676c3bb08fdcb5a2ae1eaaf02f8c492af02bd5ca292bcdbb28b6bb29a
- Other 5.2.5 Windows files, NOT to use: windows-x64.msi (ae8eedb6e564752b370ec26881de734273371146b94fc6be0eab4b6e74447baf), windows-x64.msix (d09dda260974f742943c54898aeb6a2565e40302951b43deb12ca181eb389961), and the arm64 ones.
- Check on the PC: `Get-FileHash <zip> -Algorithm SHA256` must equal the value above. Unzip into the one install folder. No installer, no admin.
- Not verified: the ZIP contents, that it runs, that it uses the RTX 4070 SUPER. The checksum file is on the same host as the ZIP, so it guards against a bad download, not against a hacked host.

## 5. Python itself, if the PC has none (UNVERIFIED, from memory)

python.org is not reachable from here. From memory: the official python.org Windows installer (64-bit) offers "Install Now" (per-user by default) and a "Customize installation" path. Keep "Install launcher for all users (recommended)" UNticked and do not tick "Install for all users" (the all-users choice needs admin). Per-user installs go under the user's AppData\Local\Programs\Python folder. The Python install manager from the Microsoft Store is another route but is not on the approved list. Reel should first run `py -0` or `python --version` and only install if 3.13 (or 3.12) is missing, then report it. Unverified: exact wording of the installer screens, and whether this installer prompts for UAC on this PC (if it does, stop and ask).

## What was NOT verified

- No install, no run of any Windows file, no run of the engine.
- Behaviour of pocketsphinx 5.0.4 on 3.12 versus 5.1.1.
- The ffmpeg version beyond the file name; its encoders (e.g. NVENC) on the PC.
- Python installer details (section 5).
