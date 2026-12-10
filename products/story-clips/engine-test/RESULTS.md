# Engine test results

**Status: checkpoint, not final.** Set-up (brief section 4) is complete and every check passed. The timed runs (section 5) have started. Cells marked "pending" are not measured yet. This file is pushed early so the work can be picked up if the contractor's session is cut off; see "Handover" at the end.

Brief: `company/ENGINE-TEST.md`. Filled in by the contractor (Reel) on the shareholder's Windows computer, 10 December 2026.

## 1. Result in three lines

- Pass mark (set in advance): one finished clip in **2 hours or less**.
- 2:45 clip (3,960 frames), best estimate: pending.
- 1:45 clip (2,520 frames), best estimate: pending.

## 2. Machine and versions

| Item | Value | How it was read |
|---|---|---|
| GPU name | NVIDIA GeForce RTX 4070 SUPER | `nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv` |
| NVIDIA driver version | 610.88 | same |
| GPU memory total | 12282 MiB | same |
| Windows version | 10.0.26300.0 | `[Environment]::OSVersion.Version` |
| PowerShell version | 5.1.26100.10248 | `$PSVersionTable.PSVersion` |
| Free disk before / after | 2628.9 GB before / pending | `Get-PSDrive` |
| How the blocks were run, and whether the `throw` test passed | The session's PowerShell tool (Windows PowerShell 5.1). One block per tool call, each starting with the prelude. The `throw` test passed: the error showed and `AFTER` did not print. | brief, step 4.0 |
| Execution policy (report only) | MachinePolicy Undefined, UserPolicy Undefined, Process Bypass, CurrentUser Undefined, LocalMachine RemoteSigned. Not changed, and `-ExecutionPolicy` was never passed for this job. The Process scope reads Bypass because that is how the session's PowerShell tool starts its own shell. | `Get-ExecutionPolicy -List` |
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
| Engine HEAD | 709befbdfc002d8065014fffa1e86fe174f5b930 | 709befbdfc002d8065014fffa1e86fe174f5b930 |
| CLAUDE.md and .claude renamed in the clone command | yes | yes (the four `Test-Path` lines read False, False, True, True) |
| `keys.env` absent | False | False |
| ELEVENLABS_API_KEY / ROBLOX_API_KEY absent in the engine shell | prelude ran with no error | prelude ran with no error in every block |
| Variable names the prelude cleared (names only, never values) | | `CLAUDE_CODE_MESSAGING_TOKEN`, `ROBLOX_OPEN_CLOUD_API_KEY` |
| Engine used our Blender (path check during a final) | only True | pending |
| Either key set at user or machine level? (True/False only) | | ELEVENLABS_API_KEY: False / False. ROBLOX_API_KEY: False / False. |
| Kit WAV hashes after the pull | demo 1699a42c..., taster fcf94140... | both matched |
| `vo_raw.wav` hashes unchanged after all runs (`Assert-Narration`) | demo 1699a42c..., taster fcf94140... | taster unchanged after `voice`, `check` and the cold frame; the rest pending |
| No `vo_raw.mp3`, no new `%USERPROFILE%\.cache\kokoro` | none | none so far (kokoro cache: False before, False after 5.1) |
| Voice lines in logs | none | none so far |
| Alignment | pocketsphinx on the PC / Linux fallback files | pocketsphinx on the PC. Taster: `raw 17.3s tidy 15.8s speed 1.000 final 15.8s words 48 unaligned 0`. Demo: pending. |

`check taster` on the PC: 6 beats, all `ok`, `0 problem(s)`.

## 4. Whole runs

Pending. The demo preview is in progress; no whole run has finished yet.

## 5. Start-up and warm frames (taster, segment 0, final quality)

| Run | Wall time (s) |
|---|---|
| `--frames 1-1`, first engine render (cold, brief 5.2; only the 4.9 probe ran before it) | 14.5 (exit 0; the run reported "baked 166 frames" and wrote one 1080x1920 frame) |
| `--frames 1-1`, after the finals (warm, brief 5.6) | pending |
| `--frames 1-25`, after the finals | pending |

The 4.9 probe (a 64x64 Eevee render) ran before the cold frame, so the driver may already have held a few of Blender's basic shaders.

## 6. Arithmetic for real clip lengths

Pending.

## 7. Pictures

Pending. Sound: nobody can hear the sound; only the presence of an audio track will be checked.

## 8. Exact commands that worked

Every block was the brief's block, unchanged except for the fixes in section 9. Paths as `$env:LCI_TSE\...` only. The full list will be pasted here in the final version.

## 9. Every problem and its fix

| Step | What happened | What was done | Worked? |
|---|---|---|---|
| every block | The session's shell keeps its working folder between tool calls, and several blocks move into the engine folder. | Each tool call starts by moving to our repo clone before the prelude, and each engine block is wrapped in `try { ... } finally { Set-Location -LiteralPath $Repo }`. No rule changed. | yes |
| 4.1 | `py -0p` prints paths that hold the Windows user name. | The output was filtered to version tags only before it was shown. | yes |
| 4.4 | pip's progress lines flooded the output. | Lines starting with Downloading, Collecting or a progress bar were filtered from what was shown. The install command itself is the brief's. | yes |
| 4.4 | pip printed a notice that a newer pip exists. | Ignored. pip was not upgraded: that is not on the approved list. | n/a |
| 4.6 | git's progress and detached-HEAD advice are noise. | Added `-q` to `git clone` and `git checkout`, and `-c advice.detachedHead=false` to the checkout. Same clone, same commit, same renames. | yes |
| 4.7 | (extra guard) | Added one line that stops if `settings.json` already exists, so the block cannot overwrite a file it did not make. | yes |
| 5.2 | (extra guard) | Added one line that stops if the cold-frame output folder already exists, so the run can only be a first render. | yes |
| 5.3 | (convenience) | The narration copy for the demo and the timed-run block were sent as one tool call with one prelude, in the brief's order. | yes |
| 4.1, 5.1 | The tool reported exit code 255 for two blocks although every line printed and every check passed. | Not a failure of any step. It appears to come from how Windows PowerShell 5.1 reports a native program's stderr lines. Noted, not fixed. | n/a |

## 10. Changes to the local engine copy

Pending (to be pasted from the two commands in brief section 7).

## 11. What was installed, and how to remove it

| Item | Where | Size | How to remove |
|---|---|---|---|
| Blender 5.2.5 portable | `$env:LCI_TSE\blender` | 0.89 GB, 6,952 files | delete the folder |
| venv (11 packages, ffmpeg wheel inside) | `$env:LCI_TSE\venv` | pending | delete the folder |
| ffmpeg.exe copy | `$env:LCI_TSE\tools` | pending | delete the folder |
| Engine clone | `$env:LCI_TSE\engine` | 0.28 GB after the clone | delete the folder |
| Logs, timings, videos | `$env:LCI_TSE\out` | pending | delete the folder |
| Blender ZIP | `$env:LCI_TSE\blender-5.2.5-windows-x64.zip` | 0.41 GB | delete the file |
| Per-user Python | not installed; Python 3.13 was already on the PC | n/a | n/a |

Anything written outside `$env:LCI_TSE`: none seen so far. To be checked at the end.

## 12. Where the videos are

Pending.

## 13. Not verified

- Whether Roblox Studio stayed closed for every run rests on the shareholder's word plus a process check printed at the start of each run block.
- The rest will be listed in the final version.

## Handover (remove when final)

- Everything for the test is in `$env:LCI_TSE` on the shareholder's Windows computer. Set-up is finished; do not repeat sections 4.2 to 4.7 (their blocks stop if the folders already exist).
- Each finished run writes one line to `$env:LCI_TSE\out\times.txt`. Read that file first to see which runs are done. Done so far: the cold frame (5.2). Order still to run, from brief section 5: demo preview (5.3), demo final at 1 job (5.4), then the taster runs in the table in 5.5, then the warm frames (5.6), with the 5.8 checks after each `demo` or `voice` step and at the end.
- If a run was cut off, follow "After a time-out" in brief 5.0 before anything else, and count that run as spoiled.
- Radio: the contractor posts to `ceo` as `contractor` at each milestone.
