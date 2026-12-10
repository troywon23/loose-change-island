# Town Story Engine: hands-on run on this machine

Date: 10 December 2026. Machine: Linux, 4 CPU cores, 15 GB memory, no graphics card (Blender draws with llvmpipe,
software OpenGL). Blender: official 5.2.5 LTS for Linux from the scratch folder. Engine: a copy of the read-only
clone, run offline.

## Bottom line

- **The engine runs on Linux with no graphics card, with no code changes.** The only setup was a hand-written
  `settings.json` (Blender path), a Python virtual environment with five packages, and a narration WAV placed
  where the engine looks for it. Blender 5.2.5 ran the engine's render script headless with EEVEE and no errors.
- **The whole pipeline worked end to end, offline:** word alignment (pocketsphinx), staging check, bake, render,
  colour grade, one-word captions, foley and accent sounds, a generated music bed, mix, MP4.
- **It is slow here.** At preview size (540x960, 8 samples) it takes about **5-6 s of wall time per frame**:
  29 min for the 12.6 s demo and 30 min for our 15.8 s scene. One full-quality 1080x1920 frame took
  **83-105 s** (including Blender start-up and scene load). A 2 min 45 s story is about 3,960 frames, so on this
  machine a preview would take roughly 5-6 hours. A final would take far longer: the time per final frame in a
  long run was **not measured**. My guess is 20-30 s, which comes to about one day.
- **Authoring a scene of ours was fast:** about 10 minutes from reading the manual to a plan that passes the
  engine's own check, with about 70 lines of JSON. The engine has no castle, crown or spoon, and some shots
  look wrong (see the faults list).
- The output looks like Roblox: the real catalogue clothing, faces and props, the bouncy motion and the captions
  are in the house style shown in the YouTuber's video. Our run of the demo matches the shipped
  `demo_preview.mp4` shot for shot, but at preview size.

## What a person should look at

All in `/home/user/loose-change-island/products/story-clips/build/engine-eval/`:

| file | what |
|---|---|
| `demo_preview_engine_run.mp4` | the engine's own demo, rendered here (540x960, 24 fps, 12.6 s, with sound) |
| `demo_contact.jpg` | 12 evenly spaced frames of it |
| `taster_preview.mp4` | our five-sentence royal taster opening (540x960, 24 fps, 15.8 s, with sound) |
| `taster_contact.jpg` | 12 evenly spaced frames of it (the sampling stops before the last beat; faults in that beat are listed below from frames I looked at separately) |
| `taster_final_frame_1_seg0.png` | full quality 1080x1920: the taster holding the "spoon", the king pointing |
| `taster_final_frame_2_seg1.png` | full quality close-up, `grin` face ("Sounds like a free dinner, right?") |
| `taster_final_frame_3_seg5.png` | full quality close-up, `terror` face ("The third didn't finish the soup.") |

Nobody has listened to the sound. I cannot hear audio, so the mix, the foley and the synth music bed are
unchecked.

## How it was run (safety conditions followed)

- I worked on a copy, made without `.git`: `/tmp/claude-0/s/029038839925/scratchpad/tse-run`. The clone was not
  touched.
- Every engine and Blender command ran inside `unshare -n --` (no network at all), under `env -i` with only PATH,
  HOME and LANG set. HOME pointed to the scratch folder `scratchpad/tsehome`, so no tokens were inherited.
- There was no `keys.env`, and ELEVENLABS_API_KEY and ROBLOX_API_KEY were not set (I checked). Nothing paid was
  called.
- I did not run `setup_check.py` at all. I wrote `settings.json` by hand.
- The packages were installed outside the namespace into a separate venv, `scratchpad/tse-venv`: numpy, scipy,
  pillow, opencv-python-headless, soundfile and pocketsphinx. edge-tts was not installed.
- **Voice:** the company's own Kokoro model, run outside the engine by a short script of mine
  (`scratchpad/evalscripts/kvo.py`, using `kokoro_onnx` and `products/story-clips/models/kokoro`). I used voice
  `am_puck` at speed 1.0 for the demo and `af_heart` at speed 0.9 (the house voice) for ours. Each WAV was placed
  at `bounce/clips/<name>/audio/vo_raw.wav`, so the engine never tried Microsoft or the Kokoro download.
- The only commands run were `make_video.py demo / new / voice / check / preview` on the demo and on our own
  clip, plus `bounce/run.py` for single frames. I reviewed the generated `story.py`: it is the 5-line stub from
  `make_video.py` (STUB) and loads `plan_story`.
- I ran everything as root. I did not set up a non-root user (a deviation from the auditor's preference).

### Exact commands that worked

```bash
S=/tmp/claude-0/s/029038839925/scratchpad
# copy without .git
mkdir -p $S/tse-run $S/tsehome
cd /home/user/cocajolaoffical/town-story-engine && tar --exclude=.git -cf - . | tar -xf - -C $S/tse-run
# venv (outside the namespace)
python3 -m venv $S/tse-venv
$S/tse-venv/bin/pip install numpy scipy pillow opencv-python-headless soundfile pocketsphinx
# settings.json, hand-written
cat > $S/tse-run/settings.json <<EOF
{ "voice": {"provider": "edge", "speed": 1.1},
  "blender": "$S/dl/blender/blender-5.2.5-linux-x64/blender",
  "render_jobs": 3 }
EOF
# narration with the company Kokoro model (offline), placed where the engine looks
E0="env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=$S/tsehome unshare -n --"
cd $S/evalscripts && $E0 python3 -I kvo.py $S/vo/demo.txt $S/vo/demo.wav am_puck 1.0
$E0 python3 -I kvo.py $S/vo/taster.txt $S/vo/taster.wav af_heart 0.9
mkdir -p $S/tse-run/bounce/clips/demo/audio && cp $S/vo/demo.wav $S/tse-run/bounce/clips/demo/audio/vo_raw.wav

# the engine, offline, clean environment
E="env -i PATH=$S/tse-venv/bin:/usr/local/bin:/usr/bin:/bin HOME=$S/tsehome LANG=C.UTF-8 unshare -n --"
cd $S/tse-run
$E python make_video.py demo                                   # A: voice align, check, render, post
$E python make_video.py new taster --text "$(cat $S/vo/taster.txt)"
cp $S/vo/taster.wav bounce/clips/taster/audio/vo_raw.wav
$E python make_video.py voice taster --target 17               # align only (no TTS: vo_raw exists)
#   ... write bounce/clips/taster/plan.json ...
$E python make_video.py check taster                           # 3 rounds to 0 problems
$E python make_video.py preview taster
# single full-quality frames (segment index in SEG, frame number local to the segment)
env -i PATH=$S/tse-venv/bin:/usr/local/bin:/usr/bin:/bin HOME=$S/tsehome LANG=C.UTF-8 SEG=1 unshare -n -- \
  python bounce/run.py bounce/clips/taster/story.py --fps 24 --res 1080x1920 --samples 24 --quality final \
  --frames 20-20 --sheet-only --out $S/final_frames/seg1
# contact sheet (12 evenly spaced frames)
ffmpeg -i out.mp4 -vf "select='not(mod(n\,N/12))',scale=270:480,tile=6x2" -frames:v 1 contact.jpg
```

(The settings are the same as `make_video.py final`: 1080x1920, 24 samples, quality final, with ray tracing.)

## A. The engine's own demo

- **Changes needed for Linux or for no graphics card: none to the engine's code.** I supplied the Blender path
  in `settings.json`. I used no `--factory-startup` (the engine does not pass it), but HOME is a scratch folder,
  so no user preferences load.
- What I had to supply: the narration WAV, because the default voice (edge) needs the internet and would fail in
  the namespace.
- One snag was mine, not the engine's: running `python -I make_video.py` with `-I` was the wrong approach, so I
  ran it without `-I`.
- **Timings:** started 16:01:50, first frames 16:02:37, finished 16:30:46: **about 29 min for 301 frames**
  (12.65 s). The engine runs 4 Blender processes at once (`--jobs 4` is hard-coded for previews). Each process
  ran at about 19-20 s per frame, which gives about 5.7 s per frame of wall time. The load average was 13 on 4
  cores, and each Blender used about 2.8 GB of memory. Voice alignment and check took seconds.
- The engine's `check` on its **own** demo reports 2 problems (Mia's back to the camera, and Leo blocking her
  in beat 2). The demo plan also uses a face called `confused` that does not exist in
  `assets/generated/faces/`: the renderer silently keeps the previous face.
- Output: `bounce/clips/demo/out.mp4` in the copy, plus a copy at
  `build/engine-eval/demo_preview_engine_run.mp4`. The sfx.json holds footsteps, body falls, a punch, cloth, a
  whoosh at the place change and a boing. There is no ambience (by design), and music is a "synth bed".

### Faults seen in `demo_contact.jpg` (and the shipped `demo_preview.mp4` has the same ones)

1. "over" (Leo's fall): a low "kick" shot where Mia's back and legs fill most of the frame and Leo lies tiny
   behind her. It is a back-of-head shot.
2. "name": Mia seen from behind (the check flagged it).
3. "hated": a high angle that looks down on the top of Leo's hat, so his face is barely visible.
4. "leo" (in the hallway): Leo on the floor, small and far down the corridor, with Mia partly hidden.
5. The end shots: Leo's head covers the school sign ("MAPLE HILL SCH...").
6. The captions sit on the torso (61 % down). In the medium shots they cover the chest, not the face. That is
   fine.
7. Feet sit on the ground and nothing clips through anything visibly. The backgrounds are full (school, street,
   hallway with extras).

## B. A scene of ours (royal taster opening)

The script was the five given sentences, used word for word. Kokoro `af_heart` read them in 17.3 s; the engine
tightened the pauses to **15.8 s**, and all 48 words aligned.

- **Set:** `dining_room`, the nearest match. It is a saved set described as "thanksgiving dinner": a long table,
  a ham, pies, candles, an autumn garland and a kitchen counter.
- **Cast:** taster `tess` (girl, red hair, glasses, striped jumper), king `mayor` (top hat, vest: the nearest
  thing to a king), cook `lunchlady` (chef's whites and toque). Also `remy`, `nora` and `ben` as tasters one to
  three.
- **Props:** the held item `knife` stood in for the golden spoon. A `cereal_bowl` on the table stood in for the
  food and the soup.
- **Shots:** 11 in all across 6 beats. That includes two close-ups of the taster with different faces (`grin`,
  then `terror`), a two-shot of taster and cook, and a three-person hook (cook runs in, king `smug` and pointing,
  taster `worried` and eating, then `joy` on "lives").
- **Authoring effort:** about **10 minutes** of my time, from reading `STORY_PIPELINE.md`, the plan format and
  the demo plan to a plan with 0 check problems. That is about 70 lines of JSON plus two small edits. It took 3
  check rounds: the cook's back to the camera, a prop the line names never in frame, a collision and a blocked
  shot.
- **Render:** preview **about 30 min for 380 frames** (16:30:51 to 17:01). The last 10 minutes were one long
  segment (beat 1, 166 frames) rendering alone, because the engine renders in parallel only across segments.
  The three full-quality 1080x1920 frames took **105 s, 90 s and 83 s** each. One preview job was still running
  at the same time, so these times are a little high.

### What could not be expressed

- **No castle.** No castle or throne-room set exists. The dining room is a cosy, Thanksgiving-styled house
  interior, and building a new set means writing Python (`render/setlib/<name>.py`).
- **No crown, no royal costume.** There is no king character. The mayor's top hat reads as "rich man" or
  "magician". A new character means `new_character.py` with Roblox catalogue ids (which the auditor ruled out)
  or a painted outfit.
- **No spoon.** I used a silver knife as the stand-in. A golden spoon would need a new builder in
  `render/proplib.py` (a few lines of Python). The `eat` verb raises the hand, but in the frames I looked at the
  knife ended up **above her head**, not at her mouth.
- **No soup bowl being eaten from.** `eat` without a hand item is only a hand-to-mouth motion. The bowl stays on
  the table and is never in his hand.
- **Faces:** the 24 stock faces cover everything I wanted (`grin`, `terror`, `worried`, `joy`, `smug`, `sus`,
  `pain`). An unknown name fails silently.
- **"Lasted a year / a month":** time passing cannot be shown. I staged it as each old taster falling over.
- **"lives", "dinner", "king", "castle", "soup", "spoon":** none of these is in the engine's picture-word list, so
  `check` does not demand them. The check only knows the words of the creator's earlier videos.

### Faults seen in `taster_contact.jpg`, the extra strip and the three full frames

1. **Camera too low, ceiling too big.** Shots at "chest" height in this room look up at the characters. In
   almost every shot the top 30-45 % of the frame is a blown-out white ceiling with a hot light spot, which is an
   empty background.
2. **"food" shot is broken:** the shot on `prop:food` shows a near-flat frame (a pale wall and a white blade, with
   no bowl readable). The engine's `frame_qc` did not flag it ("0 empty-frame problems").
3. **Captions over faces in close-ups:** on "free", "lives", "finish" and "soup" the one-word caption sits on the
   taster's mouth or chin. Captions are fixed at 61 % down, so any close-up puts them on the face.
4. **The hook does not read as a hook.** The cook takes a few steps in an empty room. It passes the engine's
   2.5-stud motion test, but it is not eye-catching, and the hook shows no "castle" rule.
5. **The knife is held up in the air** above her head while she "eats" (final frame 1). The king's pointing arm
   reaches across her (the "royal" frame).
6. **Foreground arm** ("golden" frame): the taster's own sleeve fills the left of the frame, and the king is cut
   by the left edge.
7. **Taster two ("second", "month"):** the wide shot makes her tiny in an empty room. After `fall_back` she is a
   small heap on the floor in the middle distance.
8. **Taster three:** he never holds the bowl, and his fall at "soup" happens **off-screen**. My plan cut to the
   girl's close-up one word before his fall, and he is only a sliver at the frame edge.
9. **Empty backgrounds:** I set no extras (`life [0, 0]`), so the hall has no guards, servants or diners. The set
   has no walkway lanes anyway.
10. **Close-up framing:** the "close" size still shows mostly jumper. The head is about 15-20 % of the frame
    height, and the face is small relative to a TikTok close-up.
11. **No clipping or floating feet** that I could see. Hair, glasses and accessories render cleanly at full
    quality, and the catalogue clothing textures look like real Roblox.

Most of these are mine to fix in plan.json (shot heights, which word to cut on, adding extras), and a second
round would remove several. The engine's own workflow expects one or two preview rounds. Each round costs about
30 minutes of rendering here for 16 seconds of clip.

## What this means for the decision (engineering view only)

- **It works, and it is the Roblox look the shareholder wants,** made from code rather than shot by hand in
  Roblox Studio, with captions, sound and a check built in. Authoring is quick once the manual is read.
- **The cost is rendering time on CPU.** A full 2:45 story is about 4,000 frames. On this machine that is
  roughly 5-6 h for a preview and about a day for a final (the final figure is an estimate). On a computer with
  a real graphics card EEVEE should be much faster; the README promises 5-30 minutes for a final, but that is
  not verified here. Possible speed-ups that I did not test: fewer, longer Blender jobs with the thread count
  set, or rendering at 12 fps for previews.
- **The content gap is in sets and costumes:** a castle, a king, a crown and a golden spoon all need new Python
  set or prop builders or new characters. The engine supports adding them, and it is the same kind of work the
  YouTuber did for each of his videos.
- The voice path works fine with our own Kokoro WAV or an ElevenLabs file dropped in as `vo_raw`. Its own
  alignment (pocketsphinx) aligned all 48 of 48 words. Our studio's word timings could be used instead.

## Not checked

- The audio: I did not listen to it. I did not measure loudness beyond the engine's own report (voice -20.1 dB
  RMS, bed -44.8 dB, 17 sfx events).
- A full-length `final` render. Only 3 single final frames were made.
- The `post` re-run and the music swap.
- Other sets and verbs (crowds, creatures, vehicles).
- Whether other Blender versions behave differently.
- Running as a non-root user.
