# Engine test results

Brief: `company/ENGINE-TEST.md`. Filled in by the contractor (Reel) on the shareholder's Windows computer, 10 December 2026. Every number below was read from `$env:LCI_TSE\out\times.txt`, the run logs, the GPU logs or the console on the PC. No picture, video, log or GPU file is in the repository. Before it was pushed, this file was checked by three independent auditors (numbers against the timing files, private details, completeness); their corrections are in.

## 1. Result in three lines

- Pass mark (set in advance): one finished clip in **2 hours or less**.
- 2:45 clip (3,960 frames), best estimate: **0 h 43 min. Pass.** Range across both methods and both test clips: 40 to 46 min.
- 1:45 clip (2,520 frames), best estimate: **0 h 27 min. Pass.** Range: 25 to 29 min.

What these figures are, and are not:
- They are scaled from one 16-second clip (the taster). The 13-second demo was timed too; it ran 4 to 7 percent slower per frame, and scaling from it gives 46 min and 29 min. **No long clip was rendered.**
- They cover the `final` command only: render plus post. Aligning the narration, the staging check and any preview are extra, and were not timed for a long clip.
- The post step is half of the time, does not use the graphics card, and is assumed to grow in proportion to clip length. That was not tested.
- The pictures of our own taster have staging faults (section 7). Nobody has heard the sound.

## 2. Machine and versions

| Item | Value | How it was read |
|---|---|---|
| GPU name | NVIDIA GeForce RTX 4070 SUPER | `nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv` |
| NVIDIA driver version | 610.88 | same |
| GPU memory total | 12282 MiB | same |
| Windows version | 10.0.26300.0 | `[Environment]::OSVersion.Version` |
| PowerShell version | 5.1.26100.10248 | `$PSVersionTable.PSVersion` |
| Free disk before / after | 2628.9 GB / 2622.6 GB (down 6.3 GB; see section 11) | `Get-PSDrive` |
| How the blocks were run, and whether the `throw` test passed | The session's PowerShell tool (Windows PowerShell 5.1). One block per tool call, each starting with the prelude. The `throw` test passed: the error showed and `AFTER` did not print. | brief, step 4.0 |
| Execution policy (report only) | MachinePolicy Undefined, UserPolicy Undefined, Process Bypass, CurrentUser Undefined, LocalMachine RemoteSigned. Nothing was changed by us and `-ExecutionPolicy` was never passed for this job. Process scope already read Bypass when the session's shell started; the likely cause is how the session's tool starts its shell (not verified). | `Get-ExecutionPolicy -List` |
| Python used for the venv, and 64-bit? | 3.13.7, 64-bit | the venv line in step 4.4 |
| Python was already there? | yes (3.14 and 3.13 were both listed) | `py -0p` (versions only) |
| Requirements file used | py313 | |
| Blender version | Blender 5.2.5 LTS | `& $Blender --version` (first line) |
| GPU probe line | `GPUINFO OPENGL NVIDIA NVIDIA Corporation \| NVIDIA GeForce RTX 4070 SUPER/PCIe/SSE2 \| 4.6.0 NVIDIA 610.88` | the probe in step 4.9 |
| Blender user folder inside `portable`? | yes | the `USERDIR` check |
| ffmpeg version line | `ffmpeg version 9.0.2-essentials_build-www.gyan.dev Copyright (c) 2000-2026 the FFmpeg developers` | `ffmpeg -hide_banner -version` (first line) |
| ffmpeg has libx264? | yes | `ffmpeg -hide_banner -encoders` |
| Engine commit | 709befbdfc002d8065014fffa1e86fe174f5b930 | `git -C engine rev-parse HEAD` |

`pip freeze` output (exactly 11 packages):

```
cffi==2.1.1
imageio-ffmpeg==0.8.2
numpy==2.5.5
opencv-python-headless==5.1.0.95
pillow==13.0.0
pocketsphinx==5.1.1
pycparser==3.12
scipy==1.18.1
sounddevice==0.5.6
soundfile==0.14.0
typing_extensions==4.16.0
```

## 3. Checks done

| Check | Expected | Got |
|---|---|---|
| Blender ZIP size | 405726688 bytes | 405726688 |
| Blender ZIP SHA-256 | 1fad54a676c3bb08fdcb5a2ae1eaaf02f8c492af02bd5ca292bcdbb28b6bb29a | 1fad54a676c3bb08fdcb5a2ae1eaaf02f8c492af02bd5ca292bcdbb28b6bb29a |
| Official `.sha256` file line agrees | yes | yes |
| pip install with `--require-hashes --only-binary=:all:` | passed | passed (exit 0, 29 s) |
| `edge_tts` and `kokoro_onnx` absent | `None None` | `None None` |
| Engine HEAD | 709befbdfc002d8065014fffa1e86fe174f5b930 | 709befbdfc002d8065014fffa1e86fe174f5b930 (read after the clone and again after all runs) |
| CLAUDE.md and .claude renamed in the clone command | yes | yes (the four `Test-Path` lines read False, False, True, True) |
| `keys.env` absent | False | False (after the clone and after all runs) |
| ELEVENLABS_API_KEY / ROBLOX_API_KEY absent in the engine shell | prelude ran with no error | prelude ran with no error in every block |
| Variable names the prelude cleared (names only, never values) | | `CLAUDE_CODE_MESSAGING_TOKEN`, `ROBLOX_OPEN_CLOUD_API_KEY`, in every block. Both were inherited by the session's shell. The prelude removed them from each engine shell only; nothing else was changed and no value was read or printed. Whether a variable of either name exists at user or machine level was not checked. |
| Engine used our Blender (path check during a final) | only True | True. Checked once, during the demo final at 1 job: one Blender process, and `nvidia-smi` listed `blender.exe` as type C+G. Not repeated during a 2-job or 3-job run. |
| Either key set at user or machine level? (True/False only) | | ELEVENLABS_API_KEY: False / False. ROBLOX_API_KEY: False / False. |
| Kit WAV hashes after the pull | demo 1699a42c..., taster fcf94140... | both matched |
| `vo_raw.wav` hashes unchanged after all runs (`Assert-Narration`) | demo 1699a42c..., taster fcf94140... | both unchanged; checked before and after every engine step and once more at the end |
| No `vo_raw.mp3`, no new `%USERPROFILE%\.cache\kokoro` | none | none (of the `vo_raw.*` files, each clip's audio folder holds only `vo_raw.wav`; kokoro cache False before and after) |
| Voice lines in logs (`voice made with`, `did not work`, `Kokoro`, `No voice could be made`) | none | none (0 matches across all logs) |
| Alignment | pocketsphinx on the PC / Linux fallback files | pocketsphinx on the PC for both clips. Taster: `raw 17.3s tidy 15.8s speed 1.000 final 15.8s words 48 unaligned 0`. Demo: `raw 12.8s tidy 12.7s speed 1.000 final 12.6s words 38 unaligned 0`. The fallback files were not used. |

`check taster` on the PC: 6 beats, all `ok`, `0 problem(s)`. The demo's check showed its `2 problem(s)`, both in beat 2, as the brief expects.

Frame counts: the taster made 380 frames, as on Linux. The demo made **304 frames, against 301 on Linux**. The brief allows one or two frames of difference after re-alignment; this is three. The demo's aligned narration on the PC is 12.65 s, which is 304 frames at 24 a second.

## 4. Whole runs

Frames and total wall time come from `out\times.txt`. Seconds per frame = total wall time / frames. No run was spoiled: nothing timed out and no two renders overlapped.

Roblox Studio: the shareholder said in the session that they had closed it before the first render. The cold-frame block and every timed-run block printed the names of any running Studio or Blender process just before starting, and printed none each time. The warm-frame runs had no such line of their own; they followed a timed run in the same command.

| Clip | Quality | Jobs | Frames | Total wall time (s) | Seconds per frame | GPU load avg / max (%) | GPU memory max (MiB) | Exit code | Notes |
|---|---|---|---|---|---|---|---|---|---|
| demo | preview | 4 (fixed, per the brief; not verified) | 304 | 80 | 0.263 | not captured | not captured | 0 | Includes alignment and the staging check. GPU log file was empty (section 9). |
| demo | final | 1 | 304 | 273 | 0.898 | 53 / 94 | 3679 | 0 | GPU log covers about the first 160 s, all of it rendering. |
| taster | preview | 4 (fixed, per the brief; not verified) | 380 | 67 | 0.176 | not captured | not captured | 0 | GPU log file was empty. The run printed `0 empty-frame problem(s)`. |
| taster | final | 1 | 380 | 329 | 0.866 | 48 / 96 | 3641 | 0 | GPU log covers about the first 320 s, which includes most of the post step. |
| taster | final | 3 | 380 | 246 | 0.647 | 66 / 100 | 6514 | 0 | GPU log covers about the first 160 s. |
| taster | final | 3 (repeat) | 380 | 242 | 0.637 | 49 / 100 (whole run) | 6513 | 0 | Extra run with a fixed logger: complete GPU log, 118 samples. |
| taster | final | 2 | 380 | 256 | 0.674 | 64 / 100 | 5051 | 0 | GPU log covers about the first 160 s. |
| demo | final | 3 | 304 | 211 | 0.694 | 57 / 100 | 6736 | 0 | GPU log covers about the first 160 s. |

`post taster` alone (grade, captions, mix, encode; no Blender): **127 s**, exit 0.

GPU load, from the complete log of the repeat run, in 20-second slices of average load: 87, 91, 87, 99, 95, 42, 13, 16, 9, 13, 16, 12 percent (the last slice has 8 samples, not 10). On the console the last segment was reported 115 s after the start, and the remaining 127 s was the post step. So at 3 jobs the card works at about 90 percent while Blender renders and is nearly idle during post.

That 90 percent is for 3 jobs only. At 1 job the card is much less busy: the demo final at 1 job averaged 53 percent over a window that was all rendering. One of the auditors recomputed the load over the render part of each partial log and got about 76 percent at 2 jobs, 81 to 88 percent for the other 3-job runs, and 65 percent for the taster at 1 job; I have not re-checked those figures myself. The averages in the table are lower than these where the log window includes idle post time.

Best job count for the final: **3**. Why: it gave the shortest total twice (246 s and 242 s), against 256 s at 2 jobs and 329 s at 1 job, with no failed segment at any job count. Peak memory at 3 jobs was 6,514 MiB of 12,282 MiB for the taster (53 percent) and 6,736 MiB for the demo (55 percent). The gain from 2 to 3 jobs is small: 10 s (4 percent) against the first 3-job run and 14 s (5 percent) against the repeat. The two 3-job runs differed by 4 s (under 2 percent). 4 or more jobs were not tested.

Render time alone (total minus the 127 s post): 202 s at 1 job, 129 s at 2 jobs, 119 s at 3 jobs. At 3 jobs the post step is 52 percent of the whole run. It is the larger half and it does not use the graphics card.

## 5. Start-up and warm frames (taster, segment 0, final quality)

| Run | Wall time (s) |
|---|---|
| `--frames 1-1`, first engine render (cold, brief 5.2; only the 4.9 probe ran before it) | 14.5 |
| `--frames 1-1`, after the finals (warm, brief 5.6) | 2.5 |
| `--frames 1-25`, after the finals | 12.9 |

All three ended with exit code 0 (the cold one is in `times.txt`; the two warm ones were printed on the console) and each reported `baked 166 frames`. The 4.9 probe (a 64x64 Eevee render) ran before the cold frame, so the driver may already have held a few of Blender's basic shaders; the true cold start could be a little longer than 14.5 s.

- Warm seconds per final frame = (T25 - T1 warm) / 24 = (12.9 - 2.5) / 24 = **0.433** (the block printed 0.435 from the unrounded times; 0.435 is used below)
- Cross-check from frame file times (median gap between frames 2 to 25): **0.41 s** (24 gaps, all between 0.39 and 0.42 s, 9.78 s in total)
- Start-up per Blender process (T1 warm minus one warm frame) = 2.5 - 0.435 = **2.07 s** (this includes the bake)
- Cold start-up extra (T1 cold minus T1 warm) = 14.5 - 2.5 = **12.0 s**
- Bake time before Blender starts: **about 0.7 s, by difference, not read directly.** In the time-stamped one-frame run, 1.84 s passed between the "baked" line and the "done" line; subtracting that from the 2.5 s warm one-frame total leaves about 0.7 s. The start of that run was not time-stamped.

## 6. Arithmetic for real clip lengths

Method A, simple scaling from the taster final at the best job count (3 jobs, first run):
- seconds per frame (whole run) = 246 / 380 = 0.6474
- 2:45: 3,960 x 0.6474 = 2,564 s = 0.71 h = **42.7 min**
- 1:45: 2,520 x 0.6474 = 1,631 s = 0.45 h = **27.2 min**
- With the repeat run instead (242 s): 2,522 s = 42.0 min and 1,605 s = 26.7 min.
- The same scaling from the demo final at 3 jobs (211 / 304 = 0.6941): 2,749 s = **45.8 min** and 1,749 s = **29.1 min**.

Method B, from the parts (taster figures only):
- Beats: 70 to 100 for 2:45, 45 to 60 for 1:45 (from the evaluation report).
- Parallel speed-up S = render time at 1 job / render time at 3 jobs = (329 - 127) / (246 - 127) = 202 / 119 = 1.697.
- Time = beats x start-up / jobs + frames x warm seconds per frame / S + post time x frames / 380, with start-up 2.07 s, jobs 3, warm 0.435 s per frame, post 127 s. Each term is rounded to a whole second before adding.
- 2:45 at 70 beats: 70 x 2.07 / 3 + 3,960 x 0.435 / 1.697 + 127 x 3,960 / 380 = 48 + 1,015 + 1,323 = 2,386 s = **39.8 min**
- 2:45 at 100 beats: 69 + 1,015 + 1,323 = 2,407 s = **40.1 min**
- 1:45 at 45 beats: 45 x 2.07 / 3 + 2,520 x 0.435 / 1.697 + 127 x 2,520 / 380 = 31 + 646 + 842 = 1,519 s = **25.3 min**
- 1:45 at 60 beats: 41 + 646 + 842 = 1,529 s = **25.5 min**

Which method to trust more, and why: **Method A**, slightly. It is a whole run measured end to end, twice, and it is the higher of the two, so it is the safer figure. Method B takes its warm frame time from the first 25 frames of one segment, and the whole 1-job run implies a slower average (about 0.50 s per frame after start-ups) than those 25 frames did (0.435). Method A is about 7 percent above Method B. The demo's rate is 7 percent above Method A again.

On Method A the margin under the 2-hour mark is about 2.8 times at 2:45 and 4.4 times at 1:45 (2.6 and 4.1 times at the demo's rate). What could eat the margin, none of it tested:
- A long clip was not rendered. Both test clips are 13 to 16 seconds with one simple set at a time and two or three characters. Heavier scenes will take longer per frame; the demo, with its outdoor set, was already 7 percent slower than the taster.
- The post step is assumed to grow in proportion to length. It is half the time already, so if it grows faster than that, it decides the result.
- The speed-up from 3 jobs was measured with 6 segments. A long clip has 70 to 100 beats; the balance between them was not tested.
- Aligning the narration, the staging check and any preview are not in these figures. On the 13-second demo, alignment, check and a whole preview together took 80 s.
- The cold start adds about 12 s once.

## 7. Pictures

I looked at 18 final frames. Eight evenly spaced frames from each of `taster-final-j3.mp4` and `demo-final-j3.mp4` (taster: about frames 1, 48, 96, 143, 191, 238, 286, 333; demo: about frames 1, 39, 77, 115, 153, 191, 229, 267), and two full-size frames from the frame folders: taster 0071 and demo 0265.

Faults seen:
1. Taster, frame 0071 and the frame near 0048: no character in the picture. A blurred wall, a white slab in the lower left and a coloured strip along the bottom edge. A flat, empty frame.
2. Taster, near frame 0096: a knife floats beside the character's raised hand instead of being held, and a second character is cut off by the left edge.
3. Taster, near frame 0143: the character's head is bowed and hair covers most of the face.
4. Taster, near frames 0191 to 0286: the top half of the picture is empty wall and ceiling, with the characters small and low.
5. Demo, near frame 0039: another character's body fills the right foreground out of focus and the ground fills the lower half. It may be intended, but it is cluttered.
6. Demo, near frame 0229: the school sign runs around the building's corner, so from that angle the two halves read together as a jumble. In frame 0265 the same sign is clean and readable.

Not seen in these 18 frames: a black or missing frame; captions over a face (they sat over the torso each time); clipping; floating feet. Apart from points 5 and 6 the demo looks right: lit, textured, readable. The taster's faults are in the staging of our plan, the same kind the cloud run reported, not rendering failures.

Did the demo's school sign letters differ from Linux? Cannot be compared: the Linux picture is not on the PC. On the PC the sign reads "MAPLE HILL SCHOOL" in a bold sans-serif and is readable.

Sound: nobody can hear the sound. The two final videos named above each have an audio track (AAC, stereo, 48 kHz) next to the video (H.264, 1080x1920, 24 fps), read from the stream lines printed by our ffmpeg (`ffmpeg -hide_banner -i <file>`). The other seven videos were not checked.

## 8. Exact commands that worked

The brief's blocks ran in the brief's order: 4.1, 4.2, 4.3 (two blocks), 4.4, 4.5, 4.6, 4.7 (with 4.8), 4.9, 5.1 (with 5.8), 5.2, 5.3 (with the 5.0 timed-run block), 5.8, 5.4, 5.5, 5.6, 5.8. The prelude is the brief's, unchanged, at the start of every tool call. The blocks are the brief's except for the lines pasted here.

Shape of every tool call:

```powershell
Set-Location -LiteralPath <the repo clone>     # typed in the session only, never in a file
# prelude here
try {
  Set-Location -LiteralPath "$env:LCI_TSE\engine" -ErrorAction Stop
  # the brief's block
} finally { Set-Location -LiteralPath $Repo }
```

Lines changed or added inside the brief's blocks:

```powershell
# 4.1: show version tags only, because the paths hold the user name
py -0p 2>$null | ForEach-Object { ($_ -split '\s+' | Where-Object { $_ -match '^-V:|^\*?-?[0-9]' -or $_ -eq '*' }) -join ' ' }
# 4.4: the brief's pip line, with its progress lines filtered and folder paths masked in what is shown
& $Py -m pip install --no-cache-dir --require-hashes --only-binary=:all: -r "$Kit\requirements-win-py313.txt" 2>&1 | ForEach-Object { "$_" } | Where-Object { $_ -notmatch '^\s*(Downloading|Collecting|Using cached)\b|━' } | ForEach-Object { $_ -replace [regex]::Escape($env:LCI_TSE), '$env:LCI_TSE' -replace [regex]::Escape($Repo), '<repo>' }
# 4.6: quieter git; same URL, same commit, same renames
git clone -q -c core.autocrlf=false --no-checkout <the engine URL from the brief> $E
git -C $E -c advice.detachedHead=false checkout -q --detach 709befbdfc002d8065014fffa1e86fe174f5b930
# 4.7: do not overwrite a settings file this block did not make
if (Test-Path -LiteralPath "$env:LCI_TSE\engine\settings.json") { throw 'settings.json already there. Stop.' }
# 5.2: the cold frame can only be a first render
if (Get-Process blender -ErrorAction SilentlyContinue) { throw 'a Blender is already running. Stop.' }
if (Test-Path bounce\out\time_s0_f1a) { throw 'the cold-frame folder already exists, so this would not be a first render. Stop.' }
# 5.6: nothing else rendering, and new output folders only
if (Get-Process blender -ErrorAction SilentlyContinue) { throw 'a Blender is still running. Stop.' }
foreach ($d in 'time_s0_f1', 'time_s0_f25', 'time_ts') { if (Test-Path "bounce\out\$d") { throw "bounce\out\$d already exists. Stop." } }
# 5.8, when run before a render: stop instead of only printing
if ($v.Count) { throw 'a voice-service sign appeared. Stop.' }
```

The timed-run block, wrapped as a function so two or three runs could follow one another in one background command (never two at once). It is the brief's block with four additions: the first three lines of the body and the last line.

```powershell
function Invoke-TimedRun([string]$Run, [string]$Clip, [string[]]$EngineArgs) {
  "=== 5.0 timed run: $Run"
  "Studio or Blender running before the run: [$((Get-Process RobloxStudioBeta, blender -ErrorAction SilentlyContinue | ForEach-Object { $_.ProcessName }) -join ' ')]"
  if (Test-Path -LiteralPath "$env:LCI_TSE\engine\keys.env") { throw 'keys.env in the engine folder. Stop.' }
  Assert-Narration $Clip
  if (Get-Process blender -ErrorAction SilentlyContinue) { throw 'a Blender is already running. Stop (see After a time-out).' }
  $csv = "$env:LCI_TSE\out\gpu-$Run.csv"
  $smi = Start-Process -FilePath nvidia-smi -ArgumentList "--query-gpu=timestamp,utilization.gpu,memory.used,memory.total --format=csv -l 2 -f `"$csv`"" -PassThru -WindowStyle Hidden
  $s = Get-Date
  & $Py @EngineArgs 2>&1 | Tee-Object -FilePath "$env:LCI_TSE\out\$Run.log" | Out-Host
  $code = $LASTEXITCODE
  $e = Get-Date
  Stop-Process -Id $smi.Id -ErrorAction SilentlyContinue
  $frames = (Get-ChildItem "bounce\clips\$Clip\frames\*.png" -ErrorAction SilentlyContinue).Count
  $line = '{0} start {1:HH:mm:ss} end {2:HH:mm:ss} secs {3:N0} exit {4} frames {5}' -f $Run, $s, $e, ($e - $s).TotalSeconds, $code, $frames
  $line | Add-Content "$env:LCI_TSE\out\times.txt"
  $line
  if ($code -eq 0 -and (Test-Path "bounce\clips\$Clip\out.mp4")) { Copy-Item "bounce\clips\$Clip\out.mp4" "$env:LCI_TSE\out\$Run.mp4" -Force }
  Assert-Narration $Clip
  if ($code -ne 0) { throw "run $Run ended with exit code $code. Stop." }
}
```

Runs, in order: `demo-preview` (`make_video.py demo`), `demo-final-j1`, then in one command `taster-preview` and `taster-final-j1`, then in one command `taster-final-j3` and `taster-final-j2`, then in one command `taster-post`, `demo-final-j3` and the 5.6 warm-frame runs, then `taster-final-j3-b` (the repeat, with the logger below).

The GPU logger that writes every sample (used only for the repeat run), in place of the two `nvidia-smi` lines above. In that run each console line of the engine was also given a clock time:

```powershell
$job = Start-Job -ArgumentList $csv -ScriptBlock { param($csv) while ($true) { (nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,memory.total --format=csv,noheader) | Add-Content -LiteralPath $csv; Start-Sleep -Seconds 2 } }
# ... the engine command ...
Stop-Job $job; Remove-Job $job -Force
```

## 9. Every problem and its fix

| Step | What happened | What was done | Worked? |
|---|---|---|---|
| 5.0 | **The brief's GPU logger loses most of its data on Windows.** `nvidia-smi -f` buffers its file output and the block stops it by force, so only whole 4 KB chunks reach the file: 79 or 80 samples (about the first 160 s) for four finals, 160 for the longest, and an empty file for any run shorter than that (both previews and the post-only run). | Reported the partial figures with their coverage in section 4. Ran the best configuration once more with a logger that appends one line every 2 s (section 8). That log is complete. | yes |
| every block | The session's shell keeps its working folder between tool calls, and several blocks move into the engine folder. | Each tool call starts by moving to our repo clone before the prelude, and each engine block is wrapped in `try { ... } finally { Set-Location -LiteralPath $Repo }`. No rule changed. | yes |
| every run block | The session's tool reported "failed, exit code 255" for most blocks that ran the engine, although every line printed, every check passed and the engine's own exit code (in `times.txt`) was 0. | Treated the engine's exit code and the timing line as the truth. The cause was not investigated; it looks like how Windows PowerShell 5.1 reports a native program's stderr lines under `2>&1`. | n/a |
| most blocks | The session has a safety hook that stopped most blocks once and asked for a plain statement of what the block would change before it could run. | The statement was given and the same block was sent again, unchanged. | yes |
| 5.5, 5.6 | Runs were chained. | Two or three timed runs were sent as one background command that runs them one after another, each writing its own line to `times.txt`. No two renders ever overlapped. | yes |
| 4.1 | `py -0p` prints paths that hold the Windows user name. | The output was filtered to version tags only before it was shown (section 8). | yes |
| 4.4 | pip's progress lines flooded the output, and pip printed a notice that a newer pip exists. | Progress lines were filtered from what was shown (section 8); the install command is the brief's. pip was not upgraded: that is not on the approved list. | yes |
| 4.6 | git's progress and detached-HEAD advice are noise. | Added `-q` and `-c advice.detachedHead=false` (section 8). Same clone, same commit, same renames. | yes |
| 4.7, 5.2, 5.6, 5.8 | (extra guards) | Added lines that stop if `settings.json` or a frame-range output folder already exists, if a Blender is running before a frame-range run, or if a voice-service sign is found before a render (section 8). | yes |
| 5.0 | (extra lines) | The timed-run block also prints any running Studio or Blender process, checks for `keys.env`, and stops the chain if the engine's exit code is not 0 (section 8). | yes |
| 5.3 | (convenience) | The narration copy for the demo and the timed-run block were sent as one tool call with one prelude, in the brief's order. | yes |
| 5.3 | The demo made 304 frames, not the 301 seen on Linux. | Nothing. The clip's aligned length on the PC is 12.65 s, which is 304 frames. Noted in section 3. | n/a |
| 5.6 | The time-stamped one-frame run stamps the engine's lines but not its own start. | The bake time is given by difference and marked as not read directly (section 5). | partly |
| 5.1, 5.3 | The engine printed next-step advice meant for its own users. | Ignored, as the brief says. Nothing it suggested was run. It never asked for `setup_check.py`, winget, a key, a browser or a window. | n/a |
| picture check | Opening hundreds of frames one by one is slow. | Made two contact sheets from the final videos with our ffmpeg, into `$env:LCI_TSE\out`. They stay on the PC. | yes |

Nothing on the stop list happened: no administrator or security prompt, no licence screen, no request for a key or sign-in, no hash mismatch, no voice-service sign, no stuck render, no step failing three times. No engine code was edited, `setup_check.py` was never run, and nothing was installed beyond the approved list.

## 10. Changes to the local engine copy

```
 D .claude/skills/make-town-video/SKILL.md
 D .claude/skills/new-character/SKILL.md
 D .claude/skills/setup/SKILL.md
 D .claude/skills/town-story-scripts/SKILL.md
 D CLAUDE.md
?? CLAUDE.md.untrusted
?? _claude.untrusted/
```

The `diff --stat` command printed nothing. No other file shows as changed. The renamed files were never opened.

## 11. What was installed, and how to remove it

| Item | Where | Size | How to remove |
|---|---|---|---|
| Blender 5.2.5 portable | `$env:LCI_TSE\blender` | 0.89 GB | delete the folder |
| venv (11 packages, ffmpeg wheel inside) | `$env:LCI_TSE\venv` | 0.47 GB | delete the folder |
| ffmpeg.exe copy | `$env:LCI_TSE\tools` | 0.10 GB | delete the folder |
| Engine clone, with both clips' frames and segments | `$env:LCI_TSE\engine` | 3.02 GB | delete the folder |
| Logs, timings, GPU logs, nine video copies, two contact sheets | `$env:LCI_TSE\out` | 0.07 GB | delete the folder |
| Blender ZIP | `$env:LCI_TSE\blender-5.2.5-windows-x64.zip` | 0.38 GB | delete the file |
| Per-user Python | not installed; Python 3.13 was already on the PC | n/a | n/a |

The top level of `$env:LCI_TSE` holds exactly `blender`, `engine`, `out`, `tools`, `venv` and the ZIP. The folder is still in place, as section 9 of the brief asks, until the shareholder has watched the videos and the CEO closes the test.

Disk: the items above total 4.9 GB by file size. The drive's free space fell by 6.3 GB over the same period. **The other 1.4 GB was not traced.** The drive was in normal use during the test (this session's own files, Windows itself, possibly the driver's shader cache), and thousands of small files each take a little more room on disk than their size.

Anything written outside `$env:LCI_TSE` that I saw: nothing made by this test. Checked: no `%TEMP%\blender*` items (listed by name), no kokoro cache (`Test-Path`), and the place Blender uses for settings when it is not portable has nothing dated the day of the test. Not checked directly: PATH, the registry and the Start menu. No command in this test writes to them, but none of them was read afterwards. The NVIDIA driver's own shader cache was not looked at.

Commit author check in brief section 7: passed for the checkpoint commit of this file (the author line matched the one the brief gives). The same check is run on the final commit before it is pushed, and the push does not happen if it fails. The private-details search of the staged text (brief section 7) printed nothing before each commit.

## 12. Where the videos are

Told the shareholder in the session where the finished videos are: yes.

## 13. Not verified

- **No long clip was rendered.** The 2:45 and 1:45 figures are scaled from clips of 13 and 16 seconds.
- That the post step grows in proportion to clip length. It was timed once, on the taster only. The demo's post was not timed on its own.
- The time to align, check and preview a long clip. Not in the estimates.
- 4 or more jobs. Only 1, 2 and 3 were run.
- Run-to-run variation, beyond the two 3-job taster runs (246 s and 242 s).
- GPU load and memory for the whole of five of the finals (partial logs, section 9), and for the previews and the post-only run (no data). The auditor's render-only load figures in section 4 were not re-checked by me.
- That the Blender in use was ours during the 2-job and 3-job runs. The path check was made once, in a 1-job run.
- That the previews used 4 Blender processes. Taken from the brief.
- The true cold start. The 4.9 probe ran first and may have warmed part of the shader cache.
- The sound. Nobody heard it; only the presence of an audio track was checked, on two of the nine videos.
- Network traffic. Nothing was watched. The guards were the ones in the brief: no voice packages, our narration checked by hash, no keys in the shell, the 5.8 checks.
- That Roblox Studio stayed closed and the PC stayed awake on the desktop for the whole of each run. The process list was read at the start of each run only, and closing Studio rests on the shareholder's word.
- Why the Process execution policy reads Bypass, and whether the two cleared variable names exist at user or machine level.
- The 1.4 GB of free-space change not explained by the listed items; and PATH, the registry, the Start menu and the driver's shader cache, none of which was read after the test.
- The bake time, directly (section 5). The 115 s render time of the repeat run comes from clock times on the console, which are not in the saved log.
- Whether the demo's sign differs from the Linux picture, which Windows font it used, and why the demo is 304 frames rather than 301.
- Pictures beyond the 18 frames listed in section 7.
- The cause of the tool's "exit code 255" report.
- The Linux fallback files. pocketsphinx worked, so they were not used.

## 14. After the test: the shareholder's verdict, and handover

Added later on 10 December, after the shareholder watched both final videos on the PC.

**The verdict, in the shareholder's words:** the videos "look fine", but "there are like random cuts to nothing", "we should be using my ElevenLabs subscription", and "the current voiceover was mid". They have asked the contractor to keep the company informed on the radio and to ask for guidance, and suggested Rivet help with an ElevenLabs voiceover.

Asked to be specific, the shareholder named two things in the taster:
1. On the words "the king's food", the picture "zooms into a random background object and cuts back, which is weird".
2. "Sometimes the smile on the red head woman has no eyes."

Both were then found in the frames:
- The first is the empty shot at frames 0057 to 0072, described below.
- The second is the face our plan calls `joy`, which beat 0 gives the taster from word 20 ("lives"), seen at frames 0150 to 0164. That face draws the eyes as two thin closed arcs. On this character they sit under her fringe and behind her round glasses, so the face reads as a smile with no eyes. The next face, `grin` in beat 1 (frame 0180), has open eyes with pupils and reads well. In the same close shot the caption word sits over her chin and the bottom of her mouth, which corrects section 7: captions do cover part of a face there.

**The cuts, located.** Two inspectors went through both final videos at three frames a second, and a third opened 40-odd full-size frames to confirm each flag and find exact boundaries.

- **One true cut to nothing: taster frames 0057 to 0072 (2.33 to 3.00 s, 16 frames), in beat 0.** Frame 0056 is the king and frame 0073 is the taster; everything between is a blurred wall and window with a curved light-blue strip along the bottom edge. It is the shot our plan asks for `"on": "prop:food"` from word 7 to word 10. The blue strip matches the bowl seen in frame 0073, so the camera seems to sit at the bowl and look over it at the wall. That last part is a reading of the pictures; it was not checked in the tool.
- **The demo has no empty shot** at any frame opened.
- **Weak framings in the taster that can read as nothing:**
  - Beat 3 has no shot in our plan. From about frame 0281 to 0297 the camera is at floor level, the bottom 45 percent of the frame is empty floor, and the character is about a quarter of the frame height.
  - The close shots on the taster (beat 0 from word 17, beat 1, and the end of beat 5) are framed low: her head sits mid-frame, the top 35 to 40 percent is empty wall and ceiling, and her arms run off both edges.
  - The two-shot in beat 2 (frames 0217 to 0257) and the wide on `t2` in beat 4 (frames 0305 to 0337) leave the characters at a fifth to a third of the frame height, with empty ceiling above and floor below.
  - In the medium shot on the taster (frames 0073 to 0113) the knife is held out toward the king rather than resting or being eaten from, and the king is cut by the left edge.
- **Weak framings in the demo** (the tool's own plan, not ours): a ground-level shot in beat 0 where the lower 40 percent is blurred road (frames 0057 to about 0086), and a wide hallway shot in beat 3 where over half the frame is floor and ceiling (frames 0180 to about 0201).

**The voice.** The narration in both test videos was the placeholder supplied in the kit, by design: the brief bars any ElevenLabs key from this PC. Nothing about the voice was tested here.

**State on the PC.** Unchanged since the results: `$env:LCI_TSE` is in place with the set-up, both clips, their frames and nine videos, plus four dense contact sheets made for this check (in `out`, never committed). Nothing is rendering. A taster final takes about four minutes.

**What the contractor has asked the company for** (on the radio, 10 December):
1. From the CEO: what to do next on the PC. The options put forward: re-render the taster with a corrected plan, render one long clip to test the 43-minute estimate, or hold.
2. From Rivet: the taster narration in the shareholder's ElevenLabs voice, as a WAV in the kit on `main`, with its SHA-256 so the hash check in the prelude can be updated with the CEO's yes; what format was used; and, if possible, a corrected `plan.json` (re-aim or drop the prop shot, swap the taster's `joy` face for one with open eyes such as `grin`, give beat 3 a shot, tighten the wides and raise the close shots so captions clear the face).

**For whoever picks this up:** read `out\times.txt` on the PC first; nothing needs setting up again. The contractor watches the `ISLAND.log` file on `main` and reads the radio whenever it changes; it writes a line to `RADIO.log` on this branch after each post to the CEO.

## 15. Second take of the taster (later the same evening)

Made on the CEO's instruction after the shareholder's verdict, audio first: the narration in the shareholder's own voice arrived through the island's private records, was verified by size and SHA-256, aligned, and only then was the picture fitted to its word times. That audio, and every video that carries it, stays on the PC.

- **Alignment:** `raw 15.1s tidy 14.8s speed 1.000 final 14.8s words 48 unaligned 1`. Beats start at 0, 7.05, 8.39, 10.08, 11.57 and 13.17 s; the clip is 14.81 s, 355 frames.
- **The plan** is `clips/taster/plan.json` in this folder (text only). Six versions were previewed; the last is the one committed.
- **Checks on the final:** the engine's check reports one note (nothing moves in the first second); the company plan checker gives 0 errors; the company frame checker gives 0 empty and 0 weak runs; two independent passes opened the frames one by one.
- **Timing:** each preview 67 or 68 s; the final 273 s at 3 jobs, exit code 0.

What changed, and why:
1. No shot on a prop. The king holds through "the king's food" and the cut to the taster lands on "until".
2. The taster has an open-eyed face from her first frame in every beat. Her default face hides her eyes; that, as well as the `joy` face, is the "smile with no eyes" the shareholder saw.
3. Every beat has a shot. Beat 3's fall and the other two are seen from a steady camera.
4. The two-person shot in beat 2 became two singles.
5. The reaction shot at the very end was dropped: with this narration it would last 0.27 s. The clip ends on the third taster's fall with the soup bowl revealed.

Tried and taken out again, each for a fault seen in a preview:
- A mug for the eating. The engine draws a held item beside the hand; it never reaches the mouth.
- The cook running behind the king in the first second. It read as a stray person and tripped the engine's body-overlap check.
- The king walking in with the camera following. Another cast member blocked the lens and the opening showed the back of her head.
- Side views of the falls at 50 degrees. The bodies landed at the frame edge and the soup bowl was lost.

Weak spots left in the final, not fixed:
- "Eats a spoonful from the golden spoon" is not acted out. The engine has no spoon; a bare hand rises beside her head.
- The third fall takes three or four frames.
- The fallen are seen from their feet, with small X-eyed faces drawn by the engine after a fall.
- Her hands touch the frame edges for a few frames on "lives".
- The engine's first-second note stands.

The CEO ruled on the same evening to leave the eating, the X eyes and the first second as they are in this clip. For real clips nobody eats or drinks on camera with a thing in the hand.

## 16. Floating signs over a head (a test, not a clip)

The engine already draws these; nothing needs building. A beat takes a `"signs"` list:

```json
"signs": [{"text": "7", "over": "taster", "show": 0, "hide": "w5", "color": "#22c55e", "size": 1.0}]
```

`over` names a cast member (or give `"pos": [x, y, z]`), `show` and `hide` take the same times as `at`, `color` is the rim (yellow by default), and `"z"` sets the height (6.4 studs by default). One 67-second preview on the taster set, with a number over two people and a word over a third, showed:

- A number over a head reads at a glance in a medium single (size 0.6), and it fills the empty band above the head.
- **It does not follow.** The sign is fixed where the person stands at the moment it appears. When the man under it fell, it stayed in the air. Keep the person still while it shows, or hide it before they move.
- The text sits low in the panel. The plan cannot change that.
- A tall hat covers the bottom of the sign. The cook's hat cut into the word. Raising it with `z` is untested.
- A number fits at size 1.0. A four-letter word needed size 0.6 to fit the frame width.
- `hide` was read in the engine's code, not seen in the test.

The test plan is `out\taster-plan-signtest.json` on the PC. The clip folder holds the shipped plan again, but its `frames` folder now holds the test's preview frames, not the final's; the final video itself is untouched.

## 17. Good Boy on the render station (in progress)

The first real story on the engine: 65 beats, 121 shots, 159.3 s, 3,824 frames, with the shareholder's own narration. The long test in `company/ENGINE-LONG-TEST.md` was not run, on the shareholder's word (a test-only clip nobody would publish); these are the long-clip numbers instead.

**Stopped.** The CEO stopped Good Boy on the shareholder's word while a whole preview of plan version 7 was rendering: no more previews and no final. The reason given is the story, not the pictures (sit, stay and listen do not score an intelligence test). Nothing was deleted. What comes next, as the CEO put it: the shareholder writes the plots, the island writes the scripts for their revision, and only an approved script reaches the render station.

**Where it stood:** the plan in `clips/good-boy/plan.json` in this folder (text only) is version 7. It was linted (0 errors). The engine's check gives it 1 problem: in beat 7 the shot of the man walking into the post is now taken from so far to the side that the engine counts it as the back of his head (74 degrees off the lens). Version 6, which had 0 problems, took that shot from three-quarters front, where the post crossed his face for a few frames; neither angle is right, and the beat was left there when the work stopped. Version 6 had a whole preview and an independent re-check of its seven changed beats. Version 7 changes six shots after that re-check; its preview finished (606 s, no empty frames) and was looked at once, on a single sheet of the changed shots, by the contractor only: the four seated faces are clear of the caption and "she smiled" shows her smile, and the dog in beat 38 keeps his whole head in frame and turns to the lens.

**Set-up.** The clip folder on the PC is `bounce\clips\good-boy`. The narration arrived through the private records, was checked by size and SHA-256, and stays on the PC. The island's `timings.json` matches the PC's word for word. The voice step is not to be run again.

**Timings so far**

| Run | Seconds | Note |
|---|---|---|
| Whole preview, version 1 (the island's draft) | 645 | 540x960, 4 jobs; engine check 0 problems |
| Whole preview, version 4 | 625 | engine check 0 problems |
| Whole preview, version 6 | 605 | engine check 0 problems; no empty frames |
| Whole preview, version 7 | 606 | engine check 1 problem (beat 7); no empty frames |
| Stills of 15 beats, 4 at a time | 79 | one segment per beat with `bounce\run.py` and `SEG`, as section 5.2 of the brief allows |
| Stills of 7 beats | 39 | |

So a changed beat can be seen in well under a minute, and a whole preview costs about ten and a half minutes.

**How the pictures were checked.** After each whole preview, seven independent checkers each took a slice of the clip and opened the first, middle and last frame of every shot (406 and 416 frames), against a shot list built from the plan and the timings.

| | Clean beats | Minor | Serious |
|---|---|---|---|
| Version 1 | 7 | 40 | 18 |
| Version 4 | 25 | 35 | 5 |

The automatic frame checker found one empty run and four weak ones in version 1, and no empty run in version 4.

**What the engine does that the plan must allow for** (each seen in a picture):

1. A shot's `az` is measured from the subject's own front, not from the room (`world_az` makes it absolute). Whoever faces a wall or another cast member gets a camera outside the room (a blank frame) or a shot the engine turns by 45 degrees or more. This caused the blank bedroom shot and every sideways dog.
2. When another cast member stands between the camera and the subject, the engine turns the shot. A close on the dog can pass where a medium fails, because the closer camera sits in front of the person in the way.
3. A face set at word 0 still shows the default face for one frame. Written as `w0-0.5` it is on from frame 1. The default faces of mom, lily, gary and lunchlady have no eyes.
4. Times before the beat are clamped to the first frame. So `w0-0.5` means "exactly at the start", nothing earlier.
5. Every `sit` plays about 8 frames of standing and hopping into the seat at the start of the beat. The plan cannot remove it.
6. A pose given to a seated person in the first 0.4 s, while that hop is still playing, drops them to the floor in a crater. Give it later.
7. The engine drops the dog from a shot when he stands a little too near the camera: 2.7 studs in front of the bed he vanished from Sam's shot, at 2.8 he stayed.
8. A sign over a seated person hangs behind them unless they are placed exactly on the seat. The school-front set has a seat called `bench` but draws no bench there.
9. A sign that shows on the same word as a cut appears one frame before the cut. Show it a word later, or hide it on the cut.
10. A sign is at least 2 studs wide. Over the dog, whose medium frame is about 3 studs wide, size 1.0 fills the frame; size 0.6 reads well.
11. A follow shot on a walker can start with the camera inside a counter or a wall. Walk people toward the open side.
12. Plain box props work (`"props": [{"pos": [x, y, z_bottom], "size": [w, d, h], "color": "#...", "name": "..."}]`). The engine's check notes them as placeholders.
13. A held thing lies at the feet for the first frame or two. Starting the hold earlier does not change it.

**What changed from the island's draft, by beat**

- All beats: a start face at `w0-0.5` for everyone on screen (100 person-beats).
- 1: hands on hips instead of the `think` pose, which covered Mia's mouth.
- 3, 5, 61: signs raised above the top hat (z 7.6) and Milo's hair (z 7.0).
- 6: the 97 man sits instead of the mayor, whose hat hid any sign; he is placed on the seat; a box bench under him; Lily stands further along, clear of a tree and a dark panel.
- 7: a box post where he bumps, a longer walk, no passer-by; Mia reaches forward instead of covering her face.
- 8, 22, 34, 50, 51, 53: closes on people loosened to 0.68 (or medium) so hands, eyes and captions fit.
- 14, 29, 54: pointing done with the `point` pose so the face stays toward us; in 54 it comes after she is seated.
- 17: LISTEN at size 0.75; a cocked head instead of a hand that hid the face.
- 20: restaged. Sam on the bed with the dog at his feet; the dog walks to the open side and faces us for "sits by the door".
- 21, 23, 37, 44, 49: dog shots made mediums, facing the lens.
- 26, 27, 28: the dog stands in front of the lady facing us; "16 TODAY" (approved by the CEO) hides at the cut; no passers-by.
- 29: the dog stands by the table end facing us; the 42 pops over him.
- 34, 35: minus signs shrunk to fit.
- 38: the man points facing us; the dog starts turned away and turns to the lens on "eyes went front".
- 40: man and dog both face us; the dog dips at the sheet.
- 41: he walks toward us instead of along the counter.
- 45: the dog walks at us between two people who step back out of frame; the 99 pops when he stops.
- 46: man and dog side by side, both facing us.
- 50: Mom is seated for the whole beat (the walk-in never read).
- 59: no passer-by. 60: the dog waits by the door, first wide, then medium. 63: the 99 at size 0.6, the dog square to the lens.

- Version 7, after the last re-check: four closes on seated people (20, 22, 51, 53) widened to medium, because the caption word lay across the mouth and hid the smile in "she smiled"; the dog in 38 starts 18 degrees off the lens, not 40, so his nose stays in frame; the post shot in 7 is taken from nearer the side so the post does not cross the man's face.

**One more rule, from that re-check:** on a seated person a shot size is measured against the seated body, so 0.68 is a tight close and the caption (61% down) lands on the mouth. Use medium when a seated face must read.

**Left as they are:** the gaps listed in the island's `NEEDS.md` (no car, van, clock, desks, old grey dog, or dog poses), the sit hop (5), the sign pop at the start of each beat, and held things rising from the floor (13).

**For whoever picks this up.** Plans are `out\goodboy-plan-v1.json` to `-v7.json` on the PC; each version was made from the one before by a short script with the reason on each line. Checkers' reports are `out\goodboy-v1-inspection.json` and `out\goodboy-v4-inspection.json`. The preview videos are `out\goodboy-v1-preview.mp4`, `out\goodboy-v4-preview.mp4` and `out\goodboy-SECOND-VERSION-preview.mp4` (the newest). To see a beat: put the plan in the clip folder, set `SEG` to the beat number, and run `bounce\run.py bounce\clips\good-boy\story.py --fps 24 --res 540x960 --samples 8 --sheet-only --out bounce\out\<a new folder>`; frames are numbered from 1 inside the beat.

## 18. The first clip staged on the PC from a list in words (numbers only)

The clip is the shareholder's own story and is private: its script, beat list, picture list, plans, pictures and the checkers' reports are on the PC only, by the CEO's rule, until the shareholder says it can be public. This section holds no story content.

**The split.** The island sent the approved script, the narration (through the private records), the word timings, and a picture list in words: one sentence per beat, the ten pictures that matter most, a cast sheet, and the box props to accept or strike. No coordinates. The contractor wrote the positions, angles and timings on the PC against stills.

| Step | Result |
|---|---|
| Narration | 19 parts joined, size and SHA-256 as sent |
| Voice step on the PC | 146 s; the same line as the island's; timings equal to the last digit; 84 beats, 3,773 frames |
| Stills of the ten key pictures (12 beats) | 46 s |
| Stills of all 84 beats, 4 at a time | 287 s |
| First whole preview (plan version 3) | 651 s, no empty frame |
| Seven-way check of it, 332 frames opened | 38 beats clean, 46 minor, 0 serious |
| Second whole preview (plan version 4) | 602 s, no empty frame |

For comparison, Good Boy's first whole preview, from a plan written without pictures, had 18 seriously faulted beats (section 17).

**State.** Plan version 4 went to the shareholder as the first version. Version 3 had the seven-way check; version 4 differs in 18 beats, checked in stills by the contractor only. By the CEO's word nothing more is changed or rendered until the shareholder has watched it and said what they see.

**The engine's own check on version 4:** 4 problems, all accepted by the CEO for the first version: a side-on hand-over counted twice as a back view, and a brief arm overlap in two beats as someone hops onto the bed beside a standing person.

**More that the engine does** (added to the playbook by the CEO):

15. A walk that the camera follows looks like standing still. Let the camera wait where the walk ends (`pose_at`).
16. Library props set on a table stand on end; a pizza box hid the person behind it, open or closed. Use a flat plain box.
17. A number over someone seated must sit higher or the hair hides its digit: z 6.9 on the school-front bench, 7.6 on the bed.
18. A shot's `height` can be a number of studs. At 5.5 the camera looks over bedroom furniture that fills the foreground at chest height.
19. The bed's only seat faces along the room, and a sign faces the room's open side only. A seated person and a readable sign share a frame only from a diagonal (az 45 from the sitter's front); a second person stands level with the sitter across that diagonal, about 4 studs away.
20. `give` turns both people to face each other. Shoot it with `world_az` from the open side.
21. Something held while walking stays at the feet.
22. The `angry` face reads as worried; `furious` reads as angry. `cry` and `teary` keep open eyes.

**For whoever picks this up.** On the PC: the builder is `out\plot001_build.py` (one function per beat, the reason on each line); it reads `out\plot001-plan-skeleton.json` and the clip's `timings.json` and writes `out\plot001-plan-<tag>.json`. The picture list is `out\plot-001-pictures.md`. The checkers' reports are `out\plot001-v3-inspection.json`. The clip folder is `bounce\clips\plot-001`. None of these may be committed.
