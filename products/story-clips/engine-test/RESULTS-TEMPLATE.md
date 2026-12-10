# Engine test results

Copy this file to `RESULTS.md` in this folder, fill it in, and push it on the branch `engine-test`. Brief: `company/ENGINE-TEST.md`.

Rules for this file: no names, no Windows user name, no machine name, no e-mail, no absolute path. Write paths as `$env:LCI_TSE\...` or relative to the engine folder. No pictures or videos next to it.

Write "not measured" or "not verified" where that is the truth. Do not leave a cell empty.

## 1. Result in three lines

- Pass mark (set in advance): one finished clip in **2 hours or less**.
- 2:45 clip (3,960 frames), best estimate: ___ h ___ min. Pass / fail.
- 1:45 clip (2,520 frames), best estimate: ___ h ___ min. Pass / fail.

## 2. Machine and versions

| Item | Value | How it was read |
|---|---|---|
| GPU name | | `nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv` |
| NVIDIA driver version | | same |
| GPU memory total | | same |
| Windows version | | `[Environment]::OSVersion.Version` |
| PowerShell version | | `$PSVersionTable.PSVersion` |
| Free disk before / after | | `Get-PSDrive` |
| How the blocks were run (PowerShell tool / Git Bash with -EncodedCommand / other) and whether the `throw` test passed | | brief, step 4.0 |
| Execution policy (report only) | | `Get-ExecutionPolicy -List` |
| Python used for the venv, and 64-bit? | | the venv line in step 4.4 |
| Python was already there? (yes / installed per-user) | | `py -0p` (versions only, no paths) |
| Requirements file used | py313 / py312 | |
| Blender version | | `& $Blender --version` (first line) |
| GPU probe line | | the `GPUINFO` line from the probe (brief, step 4.9) |
| Blender user folder inside `portable`? | yes / no | the `USERDIR` check (write yes or no only) |
| ffmpeg version line | | `ffmpeg -hide_banner -version` (first line) |
| ffmpeg has libx264? | yes / no | `ffmpeg -hide_banner -encoders` |
| Engine commit | | `git -C engine rev-parse HEAD` |

`pip freeze` output (exactly 11 packages; 10 if pocketsphinx would not install, brief 4.4):

```
(paste here)
```

## 3. Checks done

| Check | Expected | Got |
|---|---|---|
| Blender ZIP size | 405726688 bytes | |
| Blender ZIP SHA-256 | 1fad54a676c3bb08fdcb5a2ae1eaaf02f8c492af02bd5ca292bcdbb28b6bb29a | |
| Official `.sha256` file line agrees | yes | |
| pip install with `--require-hashes --only-binary=:all:` | passed | |
| `edge_tts` and `kokoro_onnx` absent | `None None` | |
| Engine HEAD | 709befbdfc002d8065014fffa1e86fe174f5b930 | |
| CLAUDE.md and .claude renamed in the clone command | yes | |
| `keys.env` absent | False | |
| ELEVENLABS_API_KEY / ROBLOX_API_KEY absent in the engine shell | prelude ran with no error | |
| Variable names the prelude cleared (names only, never values) | | |
| Engine used our Blender (path check during a final) | only True | |
| Either key set at user or machine level? (True/False only, never the value) | | |
| Kit WAV hashes after the pull | demo 1699a42c..., taster fcf94140... | |
| `vo_raw.wav` hashes unchanged after all runs (`Assert-Narration`) | demo 1699a42c..., taster fcf94140... | |
| No `vo_raw.mp3`, no new `%USERPROFILE%\.cache\kokoro` | none | |
| Voice lines in logs (`voice made with`, `did not work`, `Kokoro`, `No voice could be made`) | none | |
| Alignment | pocketsphinx on the PC / Linux fallback files | |

## 4. Whole runs

Frames and total wall time come from `out\times.txt` (the timed-run block, brief 5.0). Seconds per frame = total wall time / frames.
GPU columns come from the nvidia-smi log taken during that run. Mark a run "spoiled" if a time-out or a second render overlapped it, and give the re-run.

| Clip | Quality | Jobs | Frames | Total wall time (s) | Seconds per frame | GPU load avg / max (%) | GPU memory max (MiB) | Exit code | Notes |
|---|---|---|---|---|---|---|---|---|---|
| demo | preview | 4 (fixed) | | | | | | | |
| demo | final | 1 | | | | | | | |
| taster | preview | 4 (fixed) | | | | | | | |
| taster | final | 1 | | | | | | | |
| taster | final | 3 | | | | | | | |
| taster | final | 2 (if time) | | | | | | | |
| demo | final | 3 (if time) | | | | | | | |

`post taster` alone (grade, captions, mix, encode; no Blender): ___ s.

Best job count for the final: ___ . Why: ___ .

## 5. Start-up and warm frames (taster, segment 0, final quality)

| Run | Wall time (s) |
|---|---|
| `--frames 1-1`, first engine render (cold, brief 5.2; only the 4.9 probe ran before it) | |
| `--frames 1-1`, after the finals (warm, brief 5.6) | |
| `--frames 1-25`, after the finals | |

- Warm seconds per final frame = (T25 - T1 warm) / 24 = ___
- Cross-check from frame file times (median gap between frames 2 to 25): ___
- Start-up per Blender process (T1 warm minus one warm frame) = ___
- Cold start-up extra (T1 cold minus T1 warm) = ___
- Bake time before Blender starts (from the timestamped lines, "baked" line) = ___

## 6. Arithmetic for real clip lengths

Show the sums, not only the answers.

Method A, simple scaling from the taster final at the best job count:
- seconds per frame (whole run) = ___
- 2:45: 3,960 x ___ = ___ s = ___ h
- 1:45: 2,520 x ___ = ___ s = ___ h

Method B, from the parts (a long clip has more beats, so start-up and balance matter):
- Beats: 70 to 100 for 2:45, 45 to 60 for 1:45 (from the evaluation report).
- Parallel speed-up S = (taster final render time at jobs 1) / (at best jobs). Render time = total minus post.
- Time = beats x start-up / jobs + frames x warm seconds per frame / S + post time x frames / 380.
- 2:45: ___
- 1:45: ___

Which method you trust more, and why: ___

## 7. Pictures

I looked at these final frames (frame numbers only): ___

Faults seen (one line each: frame, what is wrong):
1.
2.

Did the demo's school sign letters differ from Linux? (expected: yes, Windows font) ___

Sound: nobody can hear the sound. Only say whether the MP4 has an audio track.

## 8. Exact commands that worked

Paths as `$env:LCI_TSE\...` only.

```powershell
(paste here)
```

## 9. Every problem and its fix

| Step | What happened (error text, trimmed, no paths) | What you did | Worked? |
|---|---|---|---|

## 10. Changes to the local engine copy

Paste only the output of `git -C "$env:LCI_TSE\engine" status --short` and `git -C "$env:LCI_TSE\engine" diff --stat -- . ':(exclude)CLAUDE.md' ':(exclude).claude'`. Never a plain `git diff`: it prints the untrusted files' text. Never paste engine file content here.

Expected: ` D CLAUDE.md`, four ` D .claude/skills/.../SKILL.md` lines, `?? CLAUDE.md.untrusted`, `?? _claude.untrusted/`, and nothing from `--stat`. `settings.json` does not show (the engine's `.gitignore` lists it).

```
(paste here)
```

Any other changed file: its name, why, and the CEO's yes. Its diff only after that yes.

## 11. What was installed, and how to remove it

| Item | Where | Size | How to remove |
|---|---|---|---|
| Blender 5.2.5 portable | `$env:LCI_TSE\blender` | | delete the folder |
| venv (11 packages, ffmpeg wheel inside) | `$env:LCI_TSE\venv` | | delete the folder |
| ffmpeg.exe copy | `$env:LCI_TSE\tools` | | delete the folder |
| Engine clone | `$env:LCI_TSE\engine` | | delete the folder |
| Logs, timings, videos | `$env:LCI_TSE\out` | | delete the folder |
| Per-user Python (only if none was there) | (say "per-user Python 3.13.x", no path; installer file name and SHA-256; which boxes were unticked) | | Settings, Apps (ask the shareholder first) |

Anything written outside `$env:LCI_TSE` that you saw (for example `%TEMP%\blender*` left behind, a crash file, a kokoro cache, the per-user Python's registry, Apps and Start-menu entries): ___

Commit author check in brief section 7 passed (the author line matched the one the brief gives): yes / no. ___

## 12. Where the videos are

Told the shareholder in the session where the finished videos are: yes / no. (Never write the path here.)

## 13. Not verified

List what you could not check.
