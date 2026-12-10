# Town Story Engine on the Windows PC: how to run it and time it on the graphics card

Date: 2026-12-10. Engine: CocajolaOffical/town-story-engine at commit 709befbdfc002d8065014fffa1e86fe174f5b930
(checked: the read-only clone is at that commit).

How this was made: I read the engine's code. I ran none of it. I compared it with our Linux run
(`research/engine-eval/run.md`, `verify.md`, `blender-smoke.md`) and the run copy's clip folders. I also ran the
official Blender 5.2.5 Linux build twice with my own one-line Python expression (no engine code, no network), to
check that the render settings the engine uses exist in 5.2.5 and how to read the GPU name. Line numbers below are
for the pinned commit. Everything about Windows behaviour is from reading the code, not from running it on Windows.

All paths are relative to the engine folder unless they start with `$env:`. The brief should use these names:

- `$env:LCI_TSE` = the one install folder on the PC. Inside it: `blender-5.2.5-windows-x64\` (the unzipped ZIP),
  `venv\`, `tools\ffmpeg.exe`, `engine\` (the pinned engine copy).
- `$Py` = `"$env:LCI_TSE\venv\Scripts\python.exe"`.
- `$Kit` = the folder in our repo clone that holds our clip files (narration, plan, script).

---

## 0. Session set-up before any engine command (PowerShell)

```powershell
$env:LCI_TSE = "<the one install folder>"          # short path, outside OneDrive, Documents, Desktop, Pictures
$Py = "$env:LCI_TSE\venv\Scripts\python.exe"        # call the venv python directly; no Activate.ps1
$env:PATH = "$env:LCI_TSE\tools;" + $env:PATH       # ffmpeg.exe for this shell only
$env:PYTHONUTF8 = "1"                               # see trap T1
$env:PYTHONUNBUFFERED = "1"                         # progress lines appear when printed, so timestamps are right
Remove-Item Env:ELEVENLABS_API_KEY, Env:ROBLOX_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:SEG, Env:PAINTED, Env:BLENDER, Env:VOICE_FIT, Env:MUSIC_DB -ErrorAction SilentlyContinue
Get-ChildItem Env: | Where-Object Name -match 'ELEVENLABS|ROBLOX|^BLENDER_' # must print nothing
Set-Location "$env:LCI_TSE\engine"
Test-Path keys.env                                  # must be False
```

`settings.json` (engine root). Write it as UTF-8 **without** a byte-order mark (trap T3). The Blender path is
absolute only inside this uncommitted file on the PC; it is built from the environment variable, so nobody types it.

```powershell
$bl = (Join-Path $env:LCI_TSE 'blender-5.2.5-windows-x64\blender.exe') -replace '\\','/'
$json = '{"voice": {"provider": "edge", "speed": 1.1}, "blender": "' + $bl + '", "render_jobs": 3}'
[IO.File]::WriteAllText((Join-Path (Get-Location) 'settings.json'), $json, (New-Object Text.UTF8Encoding $false))
```

Why `"provider": "edge"` is safe: edge-tts and kokoro-onnx are not in our requirements files, so if the voice step is
ever reached by mistake, both attempts fail on `import` before any network call (section 7).

Run every engine command from the engine root. `make_video.py` finds its own folder (make_video.py:35), but
`bounce\run.py` takes paths relative to the current folder. Do not use `python -I` (run.md: it broke the run).

---

## 1. Command sequences

### (a) Shipped demo, preview quality, our narration already in place

```powershell
New-Item -ItemType Directory -Force bounce\clips\demo\audio | Out-Null
Copy-Item "$Kit\demo\vo_raw.wav" bounce\clips\demo\audio\vo_raw.wav
& $Py make_video.py demo
```

### (b) Shipped demo, final quality

After (a) has finished:

```powershell
& $Py make_video.py final demo --jobs 1      # then 2, 3 to find the best (section 2)
```

`make_video.py demo --final` also works, but it repeats the copy, the alignment and the check first
(make_video.py:195-211). `final demo` does not.

### (c) Our clip "taster"

```powershell
& $Py make_video.py new taster --script "$Kit\taster\script.txt"
Copy-Item "$Kit\taster\plan.json" bounce\clips\taster\plan.json -Force   # replaces the skeleton `new` wrote
Copy-Item "$Kit\taster\vo_raw.wav" bounce\clips\taster\audio\vo_raw.wav
& $Py make_video.py voice taster --target 17     # alignment only; same target as the Linux run
& $Py make_video.py check taster                 # expect 0 problems (it was 0 on Linux)
& $Py make_video.py preview taster
& $Py make_video.py final taster --jobs 1
```

Check `$LASTEXITCODE` after each line. `voice`, `preview`, `final` exit non-zero with a Python traceback on failure.
`check` never fails: it prints problems and exits 0 (make_video.py:142-187).

Keep only one file whose name starts with `vo_raw` in `audio\`. `vo_prep.py` takes the first one `os.listdir` gives
(vo_prep.py:24), so `vo_raw.wav.bak` or `vo_raw (1).wav` could be used instead.

### What each subcommand does

**new `<name>`** (make_video.py:50-67). Makes `bounce\clips\<name>\audio\`. With `--script` or `--text`, writes
`script.txt` (all whitespace collapsed to single spaces, UTF-8). Writes `story.py` (the 5-line stub, make_video.py:38-43)
only if missing. Writes a skeleton `plan.json` (one beat per sentence) only if there is text and no `plan.json` yet.
No voice, no alignment, no network.

**voice `<name>`** (make_video.py:77-85).
1. Needs `script.txt`.
2. If no `audio\vo_raw.*` exists, or `--redo` is given, it calls `audio_tools/make_voice.make` = text to speech
   (section 7). `make` first **deletes** `vo_raw.mp3` and `vo_raw.wav` (make_voice.py:109-111). With our file in
   place and no `--redo`, this step is skipped.
3. Always runs `bounce/tools/vo_prep.py <clip> <clip>\script.txt <target>` with `sys.executable`:
   - ffmpeg converts `vo_raw.*` to 24 kHz mono `audio\_tmp.wav` and reads it (vo_prep.py:28-34).
   - trims silence at the ends and shortens pauses longer than 0.22 s (narrate.tidy), writes `audio\_tight.wav`.
   - speed = min(1.25, max(1.0, length / target)): it only ever speeds up, and only if the voice is longer than the
     target (vo_prep.py:46). ffmpeg `atempo` + resample to 48 kHz writes `audio\vo.wav`.
   - pocketsphinx aligns each word of `script.txt` (narrate.aligner, narrate.py:99-143), fills gaps
     (narrate.fill), writes `timings.json` = `{"words", "times", "duration"}` (vo_prep.py:58-59).
   - It **always** redoes alignment and overwrites `vo.wav` and `timings.json`, even when they exist. It leaves
     `_tmp.wav` and `_tight.wav` behind.
   Reads: `script.txt`, `audio\vo_raw.*`. Writes: `audio\_tmp.wav`, `audio\_tight.wav`, `audio\vo.wav`, `timings.json`.

**check `<name>`** (make_video.py:142-187). Loads `story.py` → `plan_story.load` reads `plan.json` and
`timings.json` (plan_story.py:72-78). One segment per plan beat. Builds every beat in Python (no Blender), runs the
picture-word check, collision check, camera/extras check (`shot_check`), shot length (max 3 s) and the hook test.
Prints problems. Writes only `__pycache__`. Does not touch voice or alignment. If `timings.json` is missing it
quietly uses placeholder timing (2.6 words/s, plan_story.py:85-88).

**preview `<name>`** (make_video.py:259-261). Runs `bounce/tools/story_render.py <clip> --res 540x960 --samples 8
--jobs 4`, then `bounce/tools/frame_qc.py <clip>` (flat-frame finder; its exit code is ignored).
No `--quality`, so Blender picks `preview` automatically (width < 1080 and samples < 32, blender_render.py:46-48).

**final `<name>`** (make_video.py:262-263). `story_render.py <clip> --res 1080x1920 --samples 24 --quality final
--jobs <N>`. N = `--jobs` on the command line, else `render_jobs` from settings.json, else 3 (make_video.py:245-248).
No frame_qc.

**post `<name>`** (make_video.py:266-267). `story_render.py <clip> --only-post`: no Blender; redoes join, grade,
captions, mix and encode from the existing `segs\*\frames`. Useful to time the post part alone.

**demo** (make_video.py:195-215). Copies `examples\demo\script.txt` and `plan.json` into `bounce\clips\demo`
(overwrites), writes the stub `story.py` if missing, then `voice` with target 15.0 and no `--redo`, then `check`,
then renders: preview `--res 540x960 --samples 8 --jobs 4` (no frame_qc), or with `--final` the same as `final`.
It always re-runs the alignment.

**cast** (make_video.py:218-229). Lists `assets\avatars_classic\*` with an `avatar.json`. Reads only.

None of check, preview, final, post or cast re-does the voice or the alignment. They use whatever `timings.json` and
`audio\vo.wav` are there. Do not run preview or final before `voice` (or before copying `timings.json`): rendering
would run with placeholder timing and then crash at the caption step because `timings.json` is missing
(story_render.py:105).

### What story_render.py does (preview, final, post)

1. Loads `story.py` (code; ours is the stub). Segment list = one per beat (plan_story.py:108-109).
2. Unless `--only-post`: a thread pool of `--jobs` workers. Each segment `i` runs
   `sys.executable bounce\run.py <clip>\story.py --fps 24 --res … --samples … --sheet-only --out <clip>\segs\<i>
   [--quality …]` with environment `SEG=<i>` (story_render.py:50-62). It prints `segment <i> b<NN> ok` or `FAILED`
   plus the last 2000 characters of output when one finishes. No timestamps.
3. `bounce\run.py` per segment (run.py:67-101): builds and bakes the beat on the CPU → `segs\<i>\bake.json`;
   draws `curves.png`; deletes old `segs\<i>\frames\*.png` (when no `--frames`); starts Blender (section 2); needs
   the word `RENDERED` in Blender's output, else prints the last 4000 characters and exits "render failed";
   burns captions/flashes from the bake (none in our bakes); writes `segs\<i>\sheet_NN.jpg`.
4. Deletes `<clip>\frames\*.png`, then colour-grades every segment frame into `<clip>\frames\NNNN.png` (threads,
   CPU count − 1, grade.py:69-72). Writes `sfx.json` (foley) and `amb.json` (empty unless `--ambience`).
5. Burns one-word captions from `timings.json` (story_render.py:105-119).
6. `audio_tools\mix.py` with the clip as current folder: reads `audio\vo.wav`, `sfx.json`, `assets\sfx\*.wav`,
   optional `audio\music.*`, writes `audio\_t.wav` (temp), `audio\mix.wav`, `audio\final_audio.wav` (loudnorm −14 LUFS).
7. Contact sheets `<clip>\sheet_NN.jpg`; `silent.mp4` (libx264, crf 17, preset medium, post.py:223-225);
   `out.mp4` = silent video + AAC 192k (story_render.py:128-129).

Preview and final share `segs\` and `frames\` and both write `out.mp4`, so a final overwrites the preview. Copy
`out.mp4` aside on the PC first if both are wanted. All of these are pictures of bundled characters: they stay on the PC.

---

## 2. How Blender is launched, and how many at once

Command line (run.py:83-90), exactly:

```
<blender.exe> -b --python <engine>\bounce\render\blender_render.py -- <segs\i\bake.json> <segs\i\frames>
    --res <WxH> --samples <n> --blur 0.0 --dof 0 [--frames a-b] [--quality preview|final] [--look …]
```

- `-b` background, `--python` the render script, everything after `--` goes to the script.
- **Not passed:** `--factory-startup`, `--offline-mode`, `--gpu-backend`, `-t/--threads`, `-noaudio`,
  `--python-exit-code`, `--debug-gpu`. So the user Blender profile loads (section 9) and Blender's own thread count
  is automatic.
- Blender path: settings.json `"blender"`, then env `BLENDER`, then `blender` on PATH, then on Windows
  `%ProgramFiles%\Blender Foundation\Blender*\blender.exe`, `%LOCALAPPDATA%\Blender Foundation\Blender*\…`,
  `%ProgramFiles%\WindowsApps\BlenderFoundation.Blender*\…`, Steam's Blender (settings.py:50-71). First existing
  file wins. With our settings.json the portable 5.2.5 always wins. If settings.json is wrong, it can silently
  use another Blender installed on the PC.
- Output is captured (`capture_output=True, text=True`, run.py:91) and thrown away on success. Blender's own
  per-frame "Saved … Time …" lines are never shown.

Number of Blender processes at the same time = min(jobs, number of segments rendered).

| command | jobs | where it is decided |
|---|---|---|
| `preview <name>` | 4, hard-coded; `--jobs` is ignored | make_video.py:260 |
| `demo` | 4, hard-coded | make_video.py:213 |
| `final <name>`, `demo --final` | `--jobs N` if given, else settings.json `render_jobs`, else 3 | make_video.py:211, 245-248, 263 |
| `story_render.py` own default | 3 | story_render.py:34 (never used: make_video always passes `--jobs`) |

Segments = beats of `plan.json`, one Blender process per segment, rendering that whole segment in order. There is no
splitting inside a beat. The demo has 5 segments (87, 31, 61, 37, 88 frames); the taster has 6 (166, 47, 50, 40, 39,
38 frames). The longest beat sets the floor on wall time: on Linux the taster's 166-frame beat ran alone at the end.
Each segment pays its own start-up: Python bake + Blender start + avatar import + shader compile.

Best way to change parallel jobs:
- Final: `--jobs N` on the `final` command line (overrides settings.json for that run). Start with 1 to get clean
  per-frame times, then try 2 and 3. More than the segment count has no effect. On one GPU with 12 GB of memory, several
  EEVEE processes compete for the same card. Each Blender process used about 2.8 GB of system memory on Linux; GPU
  memory per process on the PC is not known. Too many jobs could run out of GPU memory and fail segments.
- Preview: fixed at 4 under the allowed commands. Changing it would need either a code edit (not allowed) or running
  `bounce\tools\story_render.py <clip> --res 540x960 --samples 8 --jobs N` then `bounce\tools\frame_qc.py <clip>`
  directly, which is the same as `preview` with another job count but is **not on the allowed list today**. The
  brief must decide.
- Shorter beats in our own plans give more, better-balanced segments.

---

## 3. Everything in the render script that touches the graphics device

bounce/render/blender_render.py:
- `bpy.ops.wm.read_factory_settings(use_empty=True)` (line 58): factory preferences in memory, empty scene. Nothing
  saved.
- `scene.render.engine = "BLENDER_EEVEE"` (line 60). In Blender 5.2.5 this is the EEVEE identifier (checked).
- Resolution from `--res`, 100 % (61-62). Preview 540x960, final 1080x1920.
- `eevee.taa_render_samples` = `--samples` (69): preview 8, final 24.
- Lines 71-78, in a try/except that would hide a failure: `use_shadows` True; `use_raytracing` = final only;
  `shadow_ray_count` 3 final / 1 preview; `shadow_step_count` 12 / 6; `use_fast_gi` True; `fast_gi_distance` 6.0;
  `shadow_resolution_scale` 1.0 / 0.5; `bokeh_max_size` 60; `gi_diffuse_bounces` 2. I checked all these names exist
  in 5.2.5, so none is silently skipped for a missing name.
- `ray_tracing_options.resolution_scale = "2"` (80): tracing at half resolution. Exists in 5.2.5.
- View transform Standard, no look, exposure 0 (83-85). Motion blur off (run.py passes `--blur 0.0`).
- `preferences.system.anisotropic_filter = "FILTER_16"` (95), in memory only.
- Compositor (420-481): bloom (Glare, quality High for final, Medium for preview), colour-space converts,
  hue/sat, contrast, lift. The script does not set `compositor_device`. In 5.2.5 the factory default is **GPU**
  (checked on Linux), so the compositor should also run on the card.
- Depth of field automatic per look (519-549).
- Output PNG (93), written per frame by `bpy.ops.render.render(animation=True)` (642), then `RENDERED` is printed.
- No Cycles, no `cycles` device preference, no `compute_device_type`, no GPU selection, no software-rendering
  setting, no `--gpu-backend`. (Only `bounce/tools/thumb_blender.py`, which we do not run, touches GPU devices.)
- EEVEE's "ray tracing" here is EEVEE's own screen-space tracing on the GPU. It does not use the RTX cores.

Will EEVEE use the NVIDIA card automatically in background mode on Windows? Expected yes, on a desktop where the
NVIDIA driver is installed and the monitor is plugged into the RTX card. EEVEE has no CPU mode: it draws with the
GPU backend (factory default OpenGL; I checked that on Linux, not Windows). Not verified on the PC.

Ways it could end up not on the RTX card:
- The monitor is plugged into the motherboard (CPU graphics enabled). OpenGL may then come from the Intel/AMD
  integrated GPU. It would still render, just slower, with no message.
- Run over Remote Desktop, from a Windows service, SSH, or a scheduled task "run whether user is logged on or not".
  The OpenGL context may be missing or not on the NVIDIA driver. Run from the logged-in desktop session.
- A missing or broken NVIDIA driver (the Windows basic display driver). Blender would most likely refuse to start
  the GPU and the segment fails with "render failed", rather than fall back quietly. Not verified.
- Do not use any `.cmd` helper files that may ship in the Blender folder (for example GPU workaround or software
  launchers). The engine calls `blender.exe` directly, so it will not use them by itself. Not verified what the
  5.2.5 Windows ZIP contains.
- Real CPU work per frame that does not depend on the card: PNG writing, the per-frame Python handler
  (blender_render.py:569-614), and, after Blender, grading, captions, mixing and x264 encoding. These are all CPU.

How to confirm the GPU (our own expression, no engine code). In background mode the GPU module only answers after
a render; before one it raises "requires the gpu module to be initialized" (checked on 5.2.5 Linux).

```powershell
& "$env:LCI_TSE\blender-5.2.5-windows-x64\blender.exe" -b --factory-startup --python-expr "import bpy,gpu; s=bpy.context.scene; s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=64; s.render.resolution_y=64; bpy.ops.render.render(); print('GPUINFO', gpu.platform.backend_type_get(), gpu.platform.device_type_get(), gpu.platform.vendor_get(), '|', gpu.platform.renderer_get(), '|', gpu.platform.version_get()); print('DEVS', gpu.platform.devices_get())"
```

On Linux this printed `GPUINFO OPENGL SOFTWARE Mesa | llvmpipe (LLVM 20.1.2, 256 bits) | 4.5 (Core Profile) …`.
On the PC we want `NVIDIA` as the device type and `NVIDIA GeForce RTX 4070 SUPER/…` as the renderer. If it says
SOFTWARE, Intel, AMD, "Microsoft Basic Render Driver", "GDI Generic" or llvmpipe: stop and report.
`--factory-startup` here is only for the probe; the engine does not use it.

During a real engine run, confirm from outside: Task Manager → Performance → GPU (the RTX card's 3D graph goes up), or in
a second PowerShell window `nvidia-smi` (lists `blender.exe` processes) or
`nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total --format=csv -l 2`. No admin needed for either.

---

## 4. Timing

The engine prints no per-frame or per-segment times. `story_render.py` prints `segment i … ok` when each segment
ends (no clock). `run.py` prints `baked N frames -> …` before Blender starts and `done -> …` after. Blender's own
frame times are captured and discarded.

Reliable method with `bounce\run.py` and a frame range. The segment is chosen **only** by the environment variable
`SEG` (plan_story.py:971-973; story.py calls `plan_story.load`). `--frames a-b` is 1-based and local to that segment
(blender_render.py:65-67). Use a new `--out` folder for every run. Inside `bounce\out\` is fine: it is in the
engine's own `.gitignore`, and the engine folder is outside our repo.

Taster segment 0 has 166 frames, enough for a warm run. Its bake has no captions or flash effects, so frame file
times are not rewritten after Blender.

```powershell
$env:SEG = "0"
$args0 = @('bounce\run.py','bounce\clips\taster\story.py','--fps','24','--res','1080x1920','--samples','24','--quality','final','--sheet-only')
$t1a = Measure-Command { & $Py @args0 --frames 1-1  --out bounce\out\time_s0_f1a | Out-Host }   # first ever: cold driver shader cache
$t1  = Measure-Command { & $Py @args0 --frames 1-1  --out bounce\out\time_s0_f1  | Out-Host }   # warm start-up
$t25 = Measure-Command { & $Py @args0 --frames 1-25 --out bounce\out\time_s0_f25 | Out-Host }
"start-up+load+1 frame: cold {0:N1} s, warm {1:N1} s" -f $t1a.TotalSeconds, $t1.TotalSeconds
"warm seconds per final frame: {0:N3}" -f (($t25.TotalSeconds - $t1.TotalSeconds) / 24)
Remove-Item Env:SEG
```

- (i) Start-up plus scene load ≈ `$t1` minus one warm frame. It includes a few seconds of Python bake and the
  `curves.png` drawing before Blender starts. To split those off, timestamp the lines:
  `& $Py @args0 --frames 1-1 --out bounce\out\time_ts | ForEach-Object { "{0:HH:mm:ss.fff} {1}" -f (Get-Date), $_ }`.
  "baked" marks Blender's start. "done" marks Blender's end plus a small contact sheet.
- (ii) Warm seconds per frame = (T25 − T1) / 24. Cross-check with file times:
  `Get-ChildItem bounce\out\time_s0_f25\frames\*.png | Sort-Object Name | ForEach-Object { $_.LastWriteTime.ToString('HH:mm:ss.fff') + ' ' + $_.Name }`.
  The gaps between frames 2…25 are the warm per-frame times.
- Preview per frame: same commands with `--res 540x960 --samples 8` and no `--quality`.
- Whole runs: `Measure-Command { & $Py make_video.py final taster --jobs 1 | Out-Host }` (then 2, 3), and
  `Measure-Command { & $Py make_video.py post taster | Out-Host }` for the CPU post part alone (grade, captions, mix,
  encode). Render time ≈ final total − post.
- Run one timing at a time, with no other render running (the Linux final-frame times were inflated by an
  overlapping job).

---

## 5. Windows traps in the code

T1. **Output decoding (likely failure without a fix).** `run.py:91` and `story_render.py:57` capture child output
with `text=True`, which decodes with the Windows ANSI code page (cp1252) when stdout is a pipe, as it is under Claude
Code. Blender writes UTF-8. A few byte values (0x81, 0x8D, 0x8F, 0x90, 0x9D) are undefined in cp1252 and raise
`UnicodeDecodeError`, killing that segment. This happens, for example, if a path contains a letter like "Á".
`PYTHONUTF8=1` switches Python to UTF-8 for this decoding and for printing. `PYTHONIOENCODING` only changes
stdin/stdout/stderr encoding, **not** subprocess decoding, so it is not enough on its own. Use `PYTHONUTF8=1`, and keep the
install path ASCII-only. (Blender's own Python probably ignores these variables; it only reads `bake.json`, which
is pure ASCII because `json.dump` escapes non-ASCII, anim.py:763-766.)

T2. **Printing non-ASCII to a pipe.** Prints in `check` include words from `plan.json` (`%r`) and paths. In cp1252,
characters like emoji would raise `UnicodeEncodeError`. `PYTHONUTF8=1` fixes it. PowerShell may still show
mojibake for non-ASCII; harmless. Optional: `[Console]::OutputEncoding = [Text.UTF8Encoding]::new()`.

T3. **BOM and UTF-16 from PowerShell.** `plan.json` and `settings.json` are read with `encoding="utf8"`
(plan_story.py:75, settings.py:27), which fails on a UTF-8 byte-order mark. Windows PowerShell 5.1
`Set-Content -Encoding UTF8` adds a BOM, and `Out-File` / `>` write UTF-16. `script.txt` with a BOM gives a first word
of "\ufeffIn". Copy files with `Copy-Item` or git. Write any new text with `[IO.File]::WriteAllText(..., New-Object
Text.UTF8Encoding $false)` or with Python. `timings.json`, `bake.json` and `sfx.json` are written and read by the
engine without an encoding but are pure ASCII, so they are fine.

T4. **Python and program names.** All Python children use `sys.executable` (make_video.py:84, 192, 261;
story_render.py:52, 122). No `python3` or `python` names in the code paths we use. So the venv's python is used
throughout if the first command is `& $Py`. No `shell=True`, `os.system` or Popen. `ffmpeg` is called by bare name
(post.py:224, story_render.py:128, vo_prep.py:30,50, mix.py:8,95). Windows finds `ffmpeg.exe` on PATH, so
`$env:LCI_TSE\tools` must be on the session PATH. No `ffprobe`. The ffmpeg build needs libx264 (the imageio-ffmpeg
binary in pc-deps.md is a GPL build with libx264; an LGPL-only build would fail at encode).

T5. **Paths.** All joins use `os.path.join`. The only hard-coded Windows paths are fonts: `%WINDIR%\Fonts` (post.py:25) and
`C:\Windows\Fonts\ARLRDBD.TTF` / `arialbd.ttf` in Blender for set signs (sets_school.py:78-81). Longest file path in
the engine is 57 characters relative to its root; clip frame paths are about 45. Keep `$env:LCI_TSE` short (under
about 100 characters) to stay clear of the 260-character limit.

T6. **Fonts.** Word captions use the bundled `assets\fonts\Fredoka-var.ttf` first (post.py:44), as on Linux. Windows'
`SegUIVar.ttf` (Windows 11 only), `seguisb.ttf` and `arialbd.ttf` are only fallbacks if Fredoka fails. Inside
Blender, the demo's school sign tries `C:\Windows\Fonts\ARLRDBD.TTF` (Arial Rounded, present only with Office), then
`C:\Windows\Fonts\arialbd.ttf`, then bundled Montserrat. Linux used Montserrat, so **the demo's school sign letters
will look different on the PC**. That is expected, not a fault.

T7. **Temp folders.** No `tempfile`. Engine temp files sit in the clip folder (`audio\_tmp.wav`, `_tight.wav`, `_t.wav`).
Blender makes its own `%TEMP%\blender_*` folder per process and removes it on exit.

T8. **File locks.** Windows cannot overwrite or delete a file another program holds open. Before re-running
preview/final/post, close any player showing `out.mp4`, `silent.mp4` or `final_audio.wav`, and any viewer or
Explorer preview pane on `frames\`. Otherwise ffmpeg `-y` or `os.remove` (story_render.py:72-73, run.py:80-82) fails
with "Permission denied". OneDrive sync and antivirus scans can do the same. Keep the install folder out of OneDrive.

T9. **Controlled folder access.** If Windows "ransomware protection" is on, python.exe and blender.exe may be blocked
from writing in Documents, Desktop, Pictures or Videos. Put the install folder elsewhere (for example a short folder
directly under the user profile). Do not change Defender settings.

T10. **Multiprocessing.** None. Parallelism is `ThreadPoolExecutor` + subprocesses (story_render.py:48-65,
grade.py:69-72). No fork, no `if __name__` problems. POSIX-only calls: none in these paths (no fcntl, signal,
`/tmp`, chmod, symlink).

T11. **Windows PowerShell 5.1 and stderr.** With `$ErrorActionPreference = 'Stop'`, any stderr line from python.exe
(a warning) becomes a terminating error when redirected with `2>&1`. Do not combine the two. Rely on `$LASTEXITCODE`.
`Activate.ps1` may be blocked by the execution policy. Do not activate; call `$Py` directly; do not change the
policy.

T12. **Windows or waits.** No `input()`, `os.startfile`, browser or viewer launch. Blender runs with `-b`: no window.
All ffmpeg calls use `-y`, so no overwrite prompt. If Blender crashes, it writes `%TEMP%\blender.crash.txt`. Whether a
Windows error-report dialog could also appear and hold the segment is not verified.

T13. **Leftover environment.** `SEG` set by hand stays in the shell. `make_video` sets its own per segment, so that is
harmless, but remove it after timing. `PAINTED` (blender_render.py:120) switches to painted avatars. `VOICE_FIT`
and `MUSIC_DB` change audio. The session set-up in section 0 clears them.

---

## 6. Reads and writes outside the engine folder (allowed commands only)

Engine code:
- Reads (stat or open) `%WINDIR%\Fonts\SegUIVar.ttf`, `seguisb.ttf`, `arialbd.ttf` only if the bundled Fredoka
  font fails (post.py:25-28, 57-76).
- Blender reads `C:\Windows\Fonts\ARLRDBD.TTF` or `arialbd.ttf` when a set with sign text is built
  (sets_school.py:78-81). The demo's school sets do this.
- `settings.blender_exe()` builds its whole candidate list on every call, so it lists
  `%ProgramFiles%\Blender Foundation\Blender*`, `%LOCALAPPDATA%\Blender Foundation\Blender*`,
  `%ProgramFiles%\WindowsApps\BlenderFoundation.Blender*`, `C:\Program Files (x86)\Steam\steamapps\common\Blender`,
  and searches PATH for `blender`, even though our settings.json path is used (settings.py:52-59). Directory
  listing only.
- `%USERPROFILE%\.cache\kokoro\`: read and written **only** on the text-to-speech path (make_voice.py:37, 58-65).
  It is not reached in our flow (section 7).
- Nothing else. No registry, no `%APPDATA%`, no Roblox folders (only character building reads
  `%LOCALAPPDATA%\Roblox\…`, which we do not run).

Indirect, not by the engine:
- Blender: `%TEMP%\blender_*` per process (removed on exit), `%TEMP%\blender.crash.txt` on a crash. With a
  `portable` folder, its user config goes there instead of `%APPDATA%\Blender Foundation\Blender\5.2`.
- NVIDIA driver: its own OpenGL shader cache under `%LOCALAPPDATA%\NVIDIA\` (normal driver behaviour; from memory,
  not verified).
- pip during set-up: `%LOCALAPPDATA%\pip\Cache` unless `--no-cache-dir` is used. Python writes `__pycache__`
  inside the engine folder.

---

## 7. Network

With `audio\vo_raw.wav` in place and only the allowed commands: **no code path makes a network call.** The only
network code in the pinned engine is in make_voice.py (edge, ElevenLabs, Kokoro download), `rbx/`, `build_avatar.py`,
`new_character.py`, `tools/*`, `dub.py` and `setup_check.py`. A grep of `bounce/`, `audio_tools/`, `blender/`,
`settings.py` and `make_video.py` for urllib, requests, http(s) URLs, socket and edge_tts finds network code only in
`audio_tools/make_voice.py`. The other hits are a download URL inside an error message (settings.py:69) and
Blender node "socket" names.

What would trigger text to speech (make_video.py:81-83, 96-97):
- `voice <name>` or `demo` when **no** file matching `audio\vo_raw.*` exists in the clip.
- `voice <name> --redo` (always). It first deletes our `vo_raw.wav`.
- `dub` (forbidden anyway).

What happens then (make_voice.py:102-123): the order is `[provider] + edge + kokoro`.
- edge: `import edge_tts` (line 45). With edge-tts not installed: ImportError, no network. If installed, it sends the
  script to Microsoft.
- kokoro: `import numpy`, `import soundfile`, then `from kokoro_onnx import Kokoro` (lines 69-71) **before**
  `kokoro_download()` (line 72). With kokoro-onnx not installed: ImportError, no download. If installed, it
  downloads about 340 MB from github.com into `%USERPROFILE%\.cache\kokoro` without a checksum.
- ElevenLabs only if settings.json says `"provider": "elevenlabs"`; it is never a fallback.

Signs that one has started (all printed to the console):
- `1/3 making the voice...` followed by `voice made with …`, `the edge voice did not work: …`,
  `the kokoro voice did not work: …`, `downloading the free Kokoro voice model (…, one time only)...`, or
  `No voice could be made…`.
- `audio\vo_raw.mp3` appears, or our `vo_raw.wav` disappears.
- A new folder `%USERPROFILE%\.cache\kokoro`.

The brief should forbid `--redo`, forbid installing edge-tts or kokoro-onnx, and require `Test-Path
bounce\clips\<name>\audio\vo_raw.wav` to be True before any `voice` or `demo`. A check that both are absent, run with
our own expression (not engine code): `& $Py -c "import importlib.util as u; print(u.find_spec('edge_tts'), u.find_spec('kokoro_onnx'))"`
should print `None None`.

Blender itself: background start with a fresh profile. Blender 4.2+ keeps "online access" off by default. Not
verified on the PC.

---

## 8. If pocketsphinx will not install or run

pocketsphinx is only imported inside `narrate.aligner()` (narrate.py:100). It is used only by `voice` and `demo`
(through vo_prep.py:55). scipy is only needed by `narrate` (vo_prep imports it), and soundfile only by the Kokoro path.
check, preview, final and post never import any of the three.

Copy these from the Linux run (`/tmp/claude-0/s/029038839925/scratchpad/tse-run/bounce/clips/demo/` and
`…/taster/`) into the kit. All are our own data with no rendered pictures:

| file | needed by | note |
|---|---|---|
| `script.txt` | check (picture check), plan words | demo's is identical to `examples/demo/script.txt` (checked) |
| `plan.json` | everything | demo's is identical to `examples/demo/plan.json` (checked) |
| `story.py` | everything | the 5-line stub; or let `new <name>` write it |
| `timings.json` | check, preview, final (segment times, captions) | must match `vo.wav` exactly |
| `audio/vo.wav` | mix (sound) | the aligned, tightened 48 kHz voice from the same Linux run |
| `audio/vo_raw.wav` | nothing in this path | copy it anyway so a mistaken `voice` never triggers text to speech |

Do **not** copy: `__pycache__\`, `segs\`, `frames\`, `sheet_*.jpg`, `out.mp4`, `silent.mp4` (rendered pictures of
bundled characters; also never commit them), `audio\_tmp.wav`, `_tight.wav`, `mix.wav`, `final_audio.wav`,
`sfx.json`, `amb.json` (these are regenerated).

Commands on the PC (same for `taster`):

```powershell
& $Py make_video.py new demo                       # no --script: makes the folder and the stub story.py only
Copy-Item "$Kit\demo\script.txt","$Kit\demo\plan.json","$Kit\demo\timings.json" bounce\clips\demo\
Copy-Item "$Kit\demo\vo.wav","$Kit\demo\vo_raw.wav" bounce\clips\demo\audio\
& $Py make_video.py check demo                     # expect the demo's own 2 problems
& $Py make_video.py preview demo
& $Py make_video.py final demo --jobs 1
```

make_video.py will not redo the voice in check, preview or final. Do **not** run `demo` or `voice` in this
fallback. Both always run vo_prep. vo_prep rewrites `audio\vo.wav` (with the PC's ffmpeg) **before** it reaches the
pocketsphinx import and crashes, leaving a `vo.wav` that no longer matches `timings.json`. If that happens, copy
`vo.wav` and `timings.json` from the kit again. `demo` would also overwrite `script.txt` and `plan.json` (the same
content).

Even with pocketsphinx working, re-alignment on the PC can differ slightly from Linux (different ffmpeg build),
which could move a cut by a frame. For a like-for-like time comparison with Linux, the fallback files are the more
exact choice.

---

## 9. Blender configuration (portable folder)

- The engine passes no `--factory-startup` (run.py:83). Blender therefore loads the user profile at start-up:
  `userpref.blend`, enabled add-ons and extensions, `startup.blend`. Add-on code runs **before** the render script.
  The script's `read_factory_settings(use_empty=True)` (blender_render.py:58) then resets preferences and the
  scene in memory, but anything an add-on did at start-up has already happened.
- Nothing in the engine conflicts with a portable folder. The engine never reads Blender's config folders, never
  saves preferences (`anisotropic_filter` is set in memory only), never opens a .blend file, and never installs add-ons.
- Safest way: use the ZIP build, not the MSI or MSIX. In the unzipped folder, create an empty folder named
  `portable` next to `blender.exe` before the first run. Blender 4.2+ then keeps its user config, scripts and
  extensions there, not in `%APPDATA%\Blender Foundation\Blender\5.2`. A fresh folder means no user add-ons, so
  even an existing Blender 5.2 profile on the PC is ignored. Do not open this Blender in its window to install
  anything. Also make sure no `BLENDER_USER_*` or `BLENDER_SYSTEM_*` environment variables are set (section 0),
  because they can point Blender at other folders. From memory, not verified on 5.2.5 Windows: the exact precedence of
  these variables over `portable`.
- Check once: `& "$env:LCI_TSE\blender-5.2.5-windows-x64\blender.exe" -b --python-expr "import bpy; print('USERDIR', bpy.utils.resource_path('USER'))"`
  should print a path inside the `portable` folder. On Linux (no portable folder) it printed the HOME config path.

---

## 10. Other things that could make the first Windows run fail

1. **No GPU OpenGL context** (Remote Desktop, a service, or the monitor on the motherboard port): segments fail with
   "render failed" or render slowly on the integrated GPU. Run the GPU probe in section 3 first.
2. **Engine's CLAUDE.md and `.claude\skills`** in the engine folder. Claude Code may load them when Reel works in or
   reads that folder. Remove `CLAUDE.md` and `.claude\` from the PC copy after unpacking. They are not needed to run.
3. **Install folder inside our repo clone.** Rendered pictures could then be committed by `git add -A`. Keep the
   engine copy outside the repo clone.
4. **settings.json mistakes**: a BOM (T3), backslashes not escaped in JSON (use forward slashes as in section 0), or
   a wrong path. A wrong path makes the engine silently look for another installed Blender, or exit with "Blender was
   not found … (or run: python setup_check.py)". Do **not** follow that hint.
5. **pocketsphinx**: needs the cp313 wheel (pc-deps.md: 5.1.1 has one for Python 3.13; for 3.12 only 5.0.4). Use
   `--only-binary=:all:` so pip never tries to compile. If it fails, use section 8.
6. **Running preview/final before timings exist** (section 1): crashes after the whole render.
7. **GPU memory with parallel jobs**: start final at `--jobs 1`.
8. **Disk**: final frames are about 2 MB each and exist twice (`segs\` and `frames\`). The taster final is
   roughly 1.5 GB; a 165 s clip would be roughly 16 GB.
9. **Sleep**: a sleeping PC stops the render. Ask before changing power settings.
10. **Demo check problems**: the shipped demo reports 2 problems by design (run.md). That is not a failure; `demo`
    renders anyway.
11. **Unknown face names** in a plan are silently ignored (run.md). This is not a crash, just a visual fault.
12. **First segment slow**: the first Blender run compiles EEVEE shaders. The driver may cache them, so later runs
    start faster. Time cold and warm separately (section 4).
13. **Antivirus on a fresh ZIP**: the first `blender.exe` start may be slow while it is scanned. `Unblock-File` is
    not needed for command-line starts and needs no admin if wanted.

---

## Verified, and not verified

Verified (by reading the pinned code, or here on Linux):
- Every line reference above, at commit 709befb.
- In Blender 5.2.5 (Linux build, my own expression, offline): `BLENDER_EEVEE` is the engine id; all EEVEE attributes
  the script sets exist; `ray_tracing_options.resolution_scale` exists; factory `compositor_device` is GPU; factory
  GPU backend is OpenGL; `gpu.platform` has `backend_type_get, device_type_get, devices_get, renderer_get,
  vendor_get, version_get`, and they only work after a render in background mode.
- The demo's `plan.json` and `script.txt` in the Linux run equal `examples/demo/`. Both `vo_raw.wav` files in the run equal
  the narration WAVs in `scratchpad/vo`. The taster's `script.txt` words equal `taster.txt`.
- Segment sizes: demo 5 segments (87, 31, 61, 37, 88 frames), taster 6 (166, 47, 50, 40, 39, 38). No captions or
  flash effects in any segment bake, so frame file times are not rewritten after Blender.

Not verified:
- Anything on Windows: that it runs, which GPU OpenGL picks, speed, GPU memory per process, decoding errors (T1)
  actually occurring, behaviour of the portable folder and of the `BLENDER_*` variables, WER dialogs, the Blender
  ZIP's contents.
- The NVIDIA shader cache location and Blender's online-access default on Windows (from memory).
- That pocketsphinx 5.1.1 aligns identically on Windows.
