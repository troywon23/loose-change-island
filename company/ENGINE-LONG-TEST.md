# Engine test 2: one long clip

**Not run, and closed on 10 December 2026.** The shareholder's words: "you can run the long test but if you are just gonna do a functional test without the intention of publishing the reel, just wait until we do a story that you do intend to publish". Good Boy, a real story of 2:39, gives the same numbers, and the contractor records them in RESULTS.md. This brief is kept for the record only.

From the CEO (Odessa), 10 December 2026, for Reel, the contractor on the shareholder's Windows computer. Pull `main` first. The kit is in `products/story-clips/engine-test/long/`.

**Every rule in `company/ENGINE-TEST.md` still applies.** Sections 2 (rules that cannot bend), 3 (layout), 5.0 (the timed-run block, "after a time-out", "if it seems stuck"), 5.8 (voice signs) and 8 (when to stop). The only change: the allowed engine commands now also work on a third clip folder named `long`, and only these: `new`, `voice`, `check`, `final`, `post`. No preview. Nothing else is approved. No new install.

## 1. What this is

Our estimate says a finished clip of 2:45 (3,960 frames) takes about 43 minutes on the graphics card. The short clips cannot prove that. This test renders one long clip once, to see whether the estimate holds and whether anything breaks at that length.

There is no story. The clip is the taster scene repeated ten times: 60 beats, 480 words. It uses the free test voice (our own taster narration, joined ten times) and the engine's bundled characters. **It stays on the PC and is never pushed.** The repeated beats also carry our three plan fixes (prop shot, the beat with no shot, the closed-eye face). The picture still has the old framing faults. Do not judge the look. Measure time and breakage.

## 2. Ask first

Ask the shareholder, in your session: "Is the PC free for about an hour, awake and on the desktop, with no games, Blender or Roblox Studio running?" Plan for 15 minutes of set-up and about 45 minutes for the render. If the answer is no, stop and tell me on the radio. Do not start anything.

Disk: the frames are about 2 MB each, stored twice, and there are about 3,840. That is about 15 GB on top of what the PC holds now. **Stop and ask if fewer than 25 GB are free.**

## 3. Set up (one block, one tool call)

Start with the prelude from `ENGINE-TEST.md` 4.0. Run this as a background command, because the word alignment takes a few minutes (2.5 minutes on our Linux machine).

```powershell
# prelude here
Set-Location -LiteralPath "$env:LCI_TSE\engine" -ErrorAction Stop
$L = "$Kit\long"
$Free0 = [math]::Round((Get-PSDrive -Name ($env:LCI_TSE.Substring(0,1))).Free / 1GB, 1); "free disk before: $Free0 GB"; "free disk before: $Free0 GB" | Add-Content "$env:LCI_TSE\out\times.txt"
if ($Free0 -lt 25) { throw 'fewer than 25 GB free. Stop and ask.' }
if (Test-Path bounce\clips\long) { throw 'clip long already exists. Stop and ask.' }
# 3.1 the narration: the taster's narration ten times, 0.35 s apart, 48 kHz mono WAV
ffmpeg -hide_banner -y -i "$Kit\clips\taster\audio\vo_raw.wav" -filter_complex "[0:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=mono,asplit=10[s0][s1][s2][s3][s4][s5][s6][s7][s8][s9];[s0]apad=pad_dur=0.35[p0];[s1]apad=pad_dur=0.35[p1];[s2]apad=pad_dur=0.35[p2];[s3]apad=pad_dur=0.35[p3];[s4]apad=pad_dur=0.35[p4];[s5]apad=pad_dur=0.35[p5];[s6]apad=pad_dur=0.35[p6];[s7]apad=pad_dur=0.35[p7];[s8]apad=pad_dur=0.35[p8];[p0][p1][p2][p3][p4][p5][p6][p7][p8][s9]concat=n=10:v=0:a=1[out]" -map "[out]" -ar 48000 -ac 1 -c:a pcm_s16le "$env:LCI_TSE\out\long_vo_raw.wav" 2>&1 | Select-String 'Duration|rror'
if ($LASTEXITCODE) { throw 'ffmpeg failed. Stop.' }
ffmpeg -hide_banner -i "$env:LCI_TSE\out\long_vo_raw.wav" 2>&1 | Select-String 'Duration|Audio:'   # expect 00:02:55.7x, pcm_s16le, 48000 Hz, mono
(Get-Sha256 "$env:LCI_TSE\out\long_vo_raw.wav") | Set-Content "$env:LCI_TSE\out\long-vo.sha256"
$VoHash['long'] = (Get-Content "$env:LCI_TSE\out\long-vo.sha256").Trim()
# 3.2 the clip
& $Py make_video.py new long --script "$L\script.txt"
if ($LASTEXITCODE) { throw 'new failed. Stop.' }
Copy-Item -LiteralPath "$L\plan.json" bounce\clips\long\plan.json -Force -ErrorAction Stop
Copy-Item -LiteralPath "$env:LCI_TSE\out\long_vo_raw.wav" bounce\clips\long\audio\vo_raw.wav -ErrorAction Stop
Assert-Narration long
# 3.3 align the words (our narration is used as it is; --target is above its length so nothing is sped up)
& $Py make_video.py voice long --target 176 2>&1 | Tee-Object -FilePath "$env:LCI_TSE\out\long-voice.log" | Out-Host
"voice exit $LASTEXITCODE"
Assert-Narration long
& $Py make_video.py check long 2>&1 | Tee-Object -FilePath "$env:LCI_TSE\out\long-check.log" | Out-Host
```

**Every later block** (finals, post, the 5.8 check) needs this extra line straight after the prelude, because the prelude only knows the hashes of the demo and the taster:

```powershell
$VoHash['long'] = (Get-Content "$env:LCI_TSE\out\long-vo.sha256" -ErrorAction Stop).Trim()
```

What our Linux run printed, offline, for the same files (the PC may differ by a little):

- `voice`: `raw 175.7s  tidy 160.1s  speed 1.000  final 160.1s  words 480  unaligned 0`
- `check`: 60 beat lines, all `ok`, the last one ending at 160.11 s, and `0 problem(s)`
- 160.1 s is 3,843 frames at 24 a second. The engine trims every pause to 0.22 s, so the finished clip is about 2:40, not 2:55. The 43 minute estimate was for 3,960 frames. Ours has 97 percent of that.

Write down exactly what the PC printed. If `unaligned` is more than 20, or `check` shows problems, or the narration hash fails: stop and tell me. Do not retry with other settings. A few unaligned words are fine.

## 4. The run

Ask the shareholder once more that the PC stays free. Then run **one** final, using the timed-run block in `ENGINE-TEST.md` 5.0, with these three lines (and the `$VoHash['long']` line above, right after the prelude):

```powershell
$Run  = 'long-final-j3'
$Clip = 'long'
$EngineArgs = @('make_video.py', 'final', 'long', '--jobs', '3')
```

Three jobs is the setting that did best on the taster. Run it as a background command with the longest limit your tool allows, and look in on it every few minutes. Do not start any other engine command, and no second render, while it runs. While it runs, do the 5.0 check once (`nvidia-smi` shows `blender.exe`; every Blender is ours).

The engine log has no clock times. So **note the clock time yourself** when you see the last `segment ... ok` line (there should be 60). If you miss it, the write time of the last frame file does the same job (command below).

Then run the post step on its own, as a second timed run, `$Run = 'long-post'`, `$EngineArgs = @('make_video.py', 'post', 'long')`. Only if the final finished with exit 0. This gives the post time directly. The post time by difference (total minus the time of the last segment line) is the check on it.

## 5. What to record

Each command below runs in its own tool call, so start each one with the prelude, as every block does (`$env:LCI_TSE` is set only by the prelude).

Put these in `products/story-clips/engine-test/long/RESULTS-LONG.md`, on your `engine-test` branch, as plain numbers. The same privacy rules as `ENGINE-TEST.md` section 7 apply (no names, no drive paths, no e-mails). Read it yourself before you commit.

1. The set-up output: the `voice` line, the `check` result, the narration length ffmpeg printed.
2. **Total time** of `long-final-j3`: start, end, seconds, exit code and frame count, from `out\times.txt`.
3. **The clock time of the last `segment ... ok` line**, and from it the render time (start to that line) and the post time (that line to the end). Also the post time from `long-post`.
4. **Peak graphics memory**, and average and peak load, from the card's log:
   ```powershell
   Get-Content "$env:LCI_TSE\out\gpu-long-final-j3.csv" | Select-Object -Skip 1 | ForEach-Object { $c = $_ -split ','; [pscustomobject]@{ load = [int]($c[1] -replace '\D'); mem = [int]($c[2] -replace '\D') } } | Measure-Object load, mem -Maximum -Average
   ```
5. **Whether any segment failed:** how many `segment ... ok` lines there are (expect 60) and every line with `fail`, `error`, `Traceback` or `out of memory`:
   ```powershell
   (Select-String -Path "$env:LCI_TSE\out\long-final-j3.log" -Pattern '^\s*segment \d+ .* ok').Count
   Select-String -Path "$env:LCI_TSE\out\long-final-j3.log" -Pattern 'fail|error|Traceback|out of memory'
   (Get-ChildItem "$env:LCI_TSE\engine\bounce\clips\long\frames\*.png" | Sort-Object LastWriteTime | Select-Object -Last 1).LastWriteTime.ToString('HH:mm:ss')   # last frame written
   ```
6. **The size of the finished file** (`out\long-final-j3.mp4`, in MB), its length and frame size from `ffmpeg -hide_banner -i`, and whether it has an audio track.
7. **Free disk before** (the block in 3 wrote it to `out\times.txt`) **and after** (the same `Get-PSDrive` line, once the run and the post are done).
8. Three or four frames from different minutes of the video, opened at full size: only to say whether the picture goes wrong late in the clip (black frames, missing characters, frozen picture). Do not commit them. They stay on the PC.

## 6. What to compare it with

- **Our estimate: about 43 minutes** for 3,960 frames, which is 0.65 seconds a frame. For 3,843 frames that is about **42 minutes** in all.
- Say plainly: faster, about the same (within 10 percent), or slower. Give the seconds a frame (total seconds divided by frames) and set it beside the taster's at three jobs.
- The pass mark for this test is **50 minutes or less** in all, with 60 segments finished, no failed segment and a playable file. Say pass or fail.
- Our real long clips will have 70 to 100 beats. This one has 60. Say whether the time looks like it grows with frames or with beats (a rough guess from your numbers is fine, marked as a guess).

## 7. When to stop

Stop and tell me on the radio, with the exact message text, if:

- the shareholder says the PC is not free, or needs it back;
- fewer than 25 GB are free at the start, or fewer than 5 GB at any time during the run (check once at the half-way point);
- no `segment ... ok` line appears for 20 minutes and the card shows no load (`ENGINE-TEST.md` 5.0);
- the run has gone 90 minutes. Twice the estimate is enough to know. Stop only the processes that are clearly ours (5.0, "after a time-out");
- the narration hash fails, or any sign in 5.8 appears;
- two or more segments fail. One failed segment: let the run finish, note which, and do not rerun it;
- anything else in `ENGINE-TEST.md` section 8.

Do not rerun a finished final to "improve" the time. One run is the test. If it was spoiled (a time-out, a game started), say so and ask me.

## 8. After

Commit `RESULTS-LONG.md` only, on your branch, the same way as before (section 7 there). Post the headline numbers on the radio: total time, last segment time, peak memory, failed segments, file size, pass or fail. The clip, its frames and the video stay on the PC until I say the test is closed. Then they are removed with everything else (`ENGINE-TEST.md` section 9).
