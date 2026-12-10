# Long-clip test kit

This kit tests one thing: does the Town Story Engine finish a long clip on the graphics card about as fast as our estimate (43 minutes for 2:45, so about 42 minutes for this 2:40 clip), and does anything break at that length? The brief is `company/ENGINE-LONG-TEST.md`.

There is no story here. The clip, named `long`, is the taster scene repeated ten times: 60 beats, 480 words.

## Files

- `make_long.py` builds `script.txt` and `plan.json` from the taster's files. Standard library only. Run `python3 make_long.py` to rebuild them.
- `script.txt` and `plan.json` are the generated files, committed as they are.
- The narration is not committed. It is too big (16 MB). Build it with the command below.

## What make_long.py fixes in the repeated beats

1. The shot aimed at the prop (`prop:food`) now looks at the taster. That shot showed an empty wall.
2. The beat with no shots (the first taster, `t1`) now has a medium shot on its character. It fell to a camera on the floor.
3. The face `joy` is now `grin`. `joy` draws closed eyes that vanish under the fringe and glasses.

It does not touch the framing. Close shots are still framed low, and the knife still floats. Those faults stay in this test. The test measures time and breakage, not looks.

## The narration

It joins the kit's `clips/taster/audio/vo_raw.wav` ten times with 0.35 seconds of silence between the copies, as a 48 kHz mono 16-bit WAV. There is no gap after the last copy.

Expect **175.75 seconds** (2:55.75), with a difference of 0.1 second at most. Ten copies of 17.26 s plus nine gaps of 0.35 s.

### On the PC (PowerShell, after the brief's prelude)

```powershell
ffmpeg -hide_banner -y -i "$Kit\clips\taster\audio\vo_raw.wav" -filter_complex "[0:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=mono,asplit=10[s0][s1][s2][s3][s4][s5][s6][s7][s8][s9];[s0]apad=pad_dur=0.35[p0];[s1]apad=pad_dur=0.35[p1];[s2]apad=pad_dur=0.35[p2];[s3]apad=pad_dur=0.35[p3];[s4]apad=pad_dur=0.35[p4];[s5]apad=pad_dur=0.35[p5];[s6]apad=pad_dur=0.35[p6];[s7]apad=pad_dur=0.35[p7];[s8]apad=pad_dur=0.35[p8];[p0][p1][p2][p3][p4][p5][p6][p7][p8][s9]concat=n=10:v=0:a=1[out]" -map "[out]" -ar 48000 -ac 1 -c:a pcm_s16le "$env:LCI_TSE\out\long_vo_raw.wav"
```

### On Linux (what we tested)

```bash
ffmpeg -hide_banner -y -i clips/taster/audio/vo_raw.wav -filter_complex "[0:a]aresample=48000,aformat=sample_fmts=s16:channel_layouts=mono,asplit=10[s0][s1][s2][s3][s4][s5][s6][s7][s8][s9];[s0]apad=pad_dur=0.35[p0];[s1]apad=pad_dur=0.35[p1];[s2]apad=pad_dur=0.35[p2];[s3]apad=pad_dur=0.35[p3];[s4]apad=pad_dur=0.35[p4];[s5]apad=pad_dur=0.35[p5];[s6]apad=pad_dur=0.35[p6];[s7]apad=pad_dur=0.35[p7];[s8]apad=pad_dur=0.35[p8];[p0][p1][p2][p3][p4][p5][p6][p7][p8][s9]concat=n=10:v=0:a=1[out]" -map "[out]" -ar 48000 -ac 1 -c:a pcm_s16le long_vo_raw.wav
```

(Run it from `products/story-clips/engine-test/`.) The Linux file is 16,870,798 bytes. A different ffmpeg build may give a different hash, so the hash is taken on the PC after building, never copied from Linux.

## Offline proof on Linux (no render)

See the numbers in `company/ENGINE-LONG-TEST.md`, section 2. They come from `make_video.py new`, `voice long --target 176` and `check long`, run with no network.
