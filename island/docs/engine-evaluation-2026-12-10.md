# Town Story Engine, the plugins and Blender: evaluation and recommendation

For: the shareholder, through the CEO. Written by the chief of staff on 10 December 2026, from the team notes in
`research/engine-eval/` (security, engine-map, assets-rights, story-skill, plugins, blender-smoke, run, verify).
Revised the same day after two skeptics checked the first draft; what changed and why is in section 10.
Development stays paused until you answer the first questions in section 8.

**Update, same evening:** the rules were then read from the official pages (section 11), and the shareholder decided:
Roblox characters in our videos are accepted for this project, and the installs on their computer are approved.
The set-up brief for the contractor is `company/ENGINE-TEST.md`.

How to read the labels: **verified** means someone on the team checked it on disk, by running it, or by looking at
the pictures. **Unverified** means it comes from a web search summary, from memory, or from the engine's own claims.
**Estimate** means our arithmetic from a small sample.

---

## 1. The answer in five sentences

1. The Town Story Engine is real, free, not malware (as far as reading can tell), and it runs on this cloud machine:
   we rendered its own demo and a short scene of our own, offline, without changing its code; nothing we made with it
   is longer than 16 seconds.
2. **On what we have actually seen, the engine's pictures look better than our own Roblox Studio stills**: lit,
   textured, full backgrounds, real catalogue clothing and bouncy motion, against our flat-coloured stills with no
   motion yet; our Studio route's promise rests on experiments that are not finished.
3. Neither route has a castle, king, market or monster: **both must build every place and costume**, and the cost of
   one castle hall has not been measured in either; on this cloud machine the engine is far too slow for finished
   clips (about 55 to 110 hours per 2:45 clip), so it would have to run on your computer's graphics card, whose speed
   is unmeasured.
4. Our recommendation is **option 3, a mix, with the picture source decided by a short, cheap bake-off** rather than
   chosen today: keep our studio for story, your ElevenLabs voice, music, mix and checks in every case; first you
   decide whether stills are acceptable at all, someone reads the actual Roblox and YouTube rules, and we time the
   engine on your graphics card while the Studio motion experiments finish; then you see the same short scene from
   both routes side by side, before we build anything route-specific or spend any ElevenLabs credits.
5. **Install none of the plugins** (they are 2D explainer kits plus one imitation-Roblox skill its own author scored
   55 to 59 out of 100 on looks); Blender itself is fine and safe.

---

## 2. What each thing is, and what we found inside

### The Town Story Engine

- **What it is:** a free kit by a Roblox YouTuber ("CocajolaOffical") for "In this town..." comedy Shorts. Its docs
  aim at 30 to 150 seconds and its voice step defaults to an 89-second target (`--target 89`). One commit,
  `709befb`, dated 2026-11-27. 848 files, 286 MB. Python code plus Blender for the pictures. The code is MIT
  licensed; the bundled characters and models are not (section 5). Our read-only copy:
  `/home/user/cocajolaoffical/town-story-engine`.
- **Is there a length limit?** A quick search of `README.md` and of the code for a duration or beat cap found none
  (verified by search, not by running). Our longest run is 15.8 s, so whether it behaves at 2:45 and 70 to 100 beats
  is **unproven either way**.
- **How a clip is made** (verified by reading and by running):
  1. A script, one beat per sentence.
  2. `python make_video.py new <name> --script my.txt` writes a skeleton `bounce/clips/<name>/plan.json`.
  3. **Claude hand-writes the staging** in `plan.json`: which set, where each character stands (x, y, turn), and
     what they do on which word ("fall at word 10"). Our 5-beat scene took about 10 minutes plus 3 rounds of fixes,
     so **about 2 minutes per beat, measured once** (section 6 works out the per-clip cost).
  4. `python make_video.py voice <name> --target <seconds>` makes or takes the narration and times every word. A
     ready-made file at `bounce/clips/<name>/audio/vo_raw.mp3` (or `.wav`) always wins, so **your ElevenLabs
     narration can be dropped in** (verified with a Kokoro file).
  5. `make_video.py check <name>`, then `preview` (540x960), then `final` (1080x1920, 24 frames a second).
- **What it can show (verified):** 33 ready-made Roblox R6 characters (16 kids, 13 adults, 4 Christmas), bouncy
  walking, running, falling, sitting, waving and so on, 23 swappable face pictures, background crowds, many camera
  moves with a cut at least every 2.2 seconds, one-word captions, 141 sound effects chosen automatically, and a
  simple synthesised music bed.
- **What it cannot show (verified):** 19 sets, all modern (school, hallway, cafeteria, bedroom, park, driveway,
  dining room, doctor's office, playground, North Pole, five maze rooms). No castle, throne room, market, village,
  forest, cave or classroom. No king, cook, guard or knight costumes, no swords, crowns or barrels. No monsters beyond
  bugs, a dog, a turkey, a pigeon and a stone giant. No lip sync or blinking, no dialogue, no sword fights, no
  climbing, no dancing. Portrait only, hard cuts only.
- **Adding a place is programming.** The North Pole set is 85 lines of Blender Python plus a small JSON file. The
  1 to 3 hours per simple set is an **unmeasured estimate**. The maze set's stone walls and lanterns are a head start
  for a castle or dungeon, and the engine already has a working prop system (our scene showed its gaps: no spoon).
- **New characters** need a Roblox install on Windows or Mac (the builder reads the Roblox program folder) and, for
  new clothing, a Roblox API key. They cannot be made on this Linux machine. Whether a Roblox **Studio** install
  (which your computer has) is enough is not verified.
- **Its story advice** is built for the short "In this town" format you rejected. Its useful part is camera craft:
  "every sentence must be something the camera can show", "the rule fires with motion in the first second", and one
  planned beat per sentence. Its claims about what makes videos succeed are unsourced; its results file is an empty
  template (verified).
- **Bugs we found (verified by running):** its own demo plan fails its own check (2 problems) and uses a face,
  `confused`, that does not exist, so the previous face silently stays on. `tools/find_models.py` calls a file
  missing from the repo.

### Our own Roblox Studio route, for comparison (from `products/story-clips/roblox-test/REPORT.md`)

- Real Roblox characters posed by script inside Roblox Studio on your computer and captured as stills (verified, 11
  stills).
- **Its free wardrobe is small:** a search for free items made by Roblox returned 30 hairs, 14 shirts, 8 trousers,
  0 classic faces and 0 dynamic heads (verified in the report). No king, cook, guard, crown, sword, castle or market
  either: **sets must be built from Parts by script, from nothing**.
- Bodies only take poses in Run mode through animations; custom poses, holding a prop, child size and motion capture
  are experiments still in flight on your computer (verified in the report and handover).
- It needs your PC on, logged in, and the mouse left alone while it shoots. That is a **structural limit**: it cannot
  run as an unattended agent-owned pipeline, which is how the company is meant to work.

### The "LS Studio Plugins" (five archives)

Unpacked under `/tmp/claude-0/s/029038839925/scratchpad/dl/plugins/`. Read only; nothing was installed or run.

- **The YouTuber's page calls this a Roblox Studio workflow. That is wrong (verified):** "LS" is Lumenstick Studio,
  and no archive contains a Roblox Studio plugin, a Lua script or any Roblox file.
- `roblox-animation-skills`: one Claude skill, `blocky-3d-story-video`. It draws **imitation** Roblox bodies with
  hand-drawn faces in a headless web browser (Three.js and Remotion), not real Roblox items, at 720x960 by default.
  Its author's own scores for three test videos: 74 to 77 out of 100 overall, **55 to 59 on looks** (verified in its
  `lab/lessons.md`; the scores themselves are the author's). It is a more finished version of the code-drawn blocky
  route we already tried. No licence file; 18 of its sounds have unstated rights. Its trigger words ("make a video",
  "next video") are so broad it would take over our own studio requests.
- `2d-modern`: a wrapper that tells you to install another creator's plugin ("aiTrends 2D Studio"), not included.
- `2d-vintage`: 2D cartoon explainers. Its renderer opens a small web server on the whole local network that can hand
  out **any file on the computer** while a render runs (we confirmed the path trick with our own one-line test).
- `vox-style`: paper-collage explainers.
- `voxstyle-documentary`: a history documentary project. Its instructions tell Claude to run a setup script at the
  start of **every** chat (system installs with `sudo`, `pip --break-system-packages`, network probes of six sites).
- None has hooks, key requests or telemetry. They are not malicious; they are the wrong product, and some are
  careless with your computer.
- **Ideas worth copying into our own studio** (no install needed): a checker that re-transcribes the finished video
  and measures caption sync; a voice-over pace and pause check that trims only true silence; a "copied wording" check
  against reference scripts; caption safe margins for Shorts and TikTok (about 430 px above the bottom of a 1080x1920
  frame); checking stills at 15% and 85% of every moving shot; a stills contact sheet before any long render.

### Blender

- Official Blender 5.2.5 LTS for Linux from blender.org, at
  `/tmp/claude-0/s/029038839925/scratchpad/dl/blender/blender-5.2.5-linux-x64/blender`. Trusted software; the engine
  needs Blender 4.2 or newer.
- **It works here without a graphics card (verified):** EEVEE runs headless on software graphics (llvmpipe, Mesa
  25.2.8), with no installs, flags or settings: `blender -b --factory-startup -P <script.py>`.
- **It is slow here (verified, on a simple stand-in scene, warm frames):** about 6 s a frame at 540x960, 12 s at
  1080x1920 with 16 samples, 23 s at 32 samples. Four copies at once gain only about 10%. The engine's real scenes
  were **4 to 8 times slower** than this stand-in (section 3).

---

## 3. What happened when we ran it

A colleague ran the engine on this machine with **no network at all** (`unshare -n`), a cleaned environment
(`env -i`, scratch home folder), a separate Python venv, and a hand-written `settings.json` pointing at the Blender
above. `setup_check.py` was never run. The narration came from our own free Kokoro voice, made outside the engine and
dropped in as `audio/vo_raw.wav`. Nothing was spent. Full notes: `research/engine-eval/run.md`; independent check:
`research/engine-eval/verify.md`.

| What | Result | Numbers (as corrected by the inspector) |
|---|---|---|
| The engine's own demo, re-rendered | Worked; matches the author's demo shot for shot (ours 12.65 s at 540x960, the author's 10.63 s at 1080x1920, different voice) | 301 frames in about 28.5 min: about 5.5 s a frame |
| Our own 5-sentence scene ("the taster": a king's food taster, golden spoon) | Worked; passed the engine's check after 3 rounds | Writing `plan.json`: about 10 min, about 70 lines. Preview: 15.8 s, 380 frames in about 24 min: about 3.8 s a frame |
| Three full-quality 1080x1920 frames | Worked | 105 s, 90 s and 83 s each, **each including Blender start-up and scene load**, with a preview render running alongside; warm frames were not measured |
| Pipeline steps | Word timing (48 of 48 words), check, render, colour grade, captions, sound effects, music bed, mix, MP4 | all offline |

**What a full clip would take on this machine (estimate from the frames above):**

| Length | Frames | Preview (3.8 to 5.5 s a frame) | Final (50 to 100 s a frame) |
|---|---|---|---|
| 2:45 (800 words, the brief) | 3,960 | about 4 to 6 hours, plus up to 1 h of uneven tail | **about 55 to 110 hours**; the upper end includes start-up, so the truth is probably nearer the lower end |
| 1:35 to 1:55 (420 to 500 words, our spec) | 2,280 to 2,760 | about 2.5 to 4 hours | about 32 to 77 hours |

**On your computer's graphics card: unmeasured.** Two numbers exist and both are second-hand:
- The engine's own README says a 60-second video takes "roughly 5 to 30 minutes" on a normal computer
  (verified that the README says it; the speed itself is the author's claim, unverified). Scaled linearly that is
  **about 14 to 82 minutes for 2:45**, or about 8 to 58 minutes for 1:35 to 1:55.
- Our Blender tester guessed 15 minutes to an hour from general knowledge, but on a stand-in scene that turned out
  4 to 8 times lighter than the engine's real scenes, so that guess is weak.

The top of the author's own range is already over one hour. So we set the pass mark **in advance**: the engine is
worth pursuing only if one finished clip at the chosen length renders in **2 hours or less** on your PC (overnight
batches would still work at that speed). The test in section 8 measures it.

**What looked good (verified by eye):** clothing, hair and faces look like real Roblox; feet are on the ground; no
arms through bodies; backgrounds are full; captions are readable. Nobody has listened to the audio (Claude cannot
hear); only levels were measured.

**What looked bad in our scene (verified by eye):**
- The shot on the word "food" is a near-blank pale wall, and the engine's frame check did not catch it.
- 30 to 45% of most frames is empty cream ceiling with a hot light spot.
- When the taster "eats", the held knife floats above her head. There is no spoon prop, so a knife stood in.
- The third taster's fall happens off screen, so the punchline is not shown.
- Many frames are the same front-on stance with arms stuck out: limited acting.
- The room is the engine's Thanksgiving dining room; it does not read as a castle. No king costume or crown exists.
- In one close-up the caption sits on the mouth; in three others at the chin.

**Ranking on looks** (the inspector, for a viewer who loves the reference channel): (1) the reference channel,
(2) the engine author's demo, (3) our engine run (the demo re-run level with the author's at half resolution; our
own scene clearly below it), (4) our Roblox Studio stills. I looked at the pictures again for this revision and
agree: the Studio stills (`01-wide-shop.png`, `02-two-shot.png`, `04-closeup-boy-shocked.png`) are flat-colour
backdrops (a plain teal wall, a beige floor, an orange box for a safe), default faces, and no motion. The engine's
frames have sky, buildings, textures, crowds and movement. Verdict for the engine: **not publishable as it is;
possibly publishable after named fixes, none of which has been tried.** Verdict for Studio: **feasible (it can pose
and capture real characters), but no result yet reaches the reference look.**

**Pictures to look at** (the first two pairs are the side-by-side; a same-script comparison is step 6 of the plan):
- Engine vs Studio, closest comparable shots: `products/story-clips/build/engine-eval/demo_contact.jpg` (a two-person
  street shot is the third tile) next to `products/story-clips/roblox-test/02-two-shot.png`.
- Engine wide vs Studio wide: `products/story-clips/build/engine-eval/author-demo-sheet.jpg` next to
  `products/story-clips/roblox-test/01-wide-shop.png`.
- Our re-run of the demo: `products/story-clips/build/engine-eval/demo_preview_engine_run.mp4`
- Our own scene: `products/story-clips/build/engine-eval/taster_preview.mp4`, `taster_contact.jpg`, and full quality
  `taster_final_frame_1_seg0.png`, `taster_final_frame_2_seg1.png`, `taster_final_frame_3_seg5.png`
- The engine author's own demo: `/home/user/cocajolaoffical/town-story-engine/examples/demo/demo_preview.mp4`

---

## 4. Is it safe to run?

**Engine code: no malware found (verified by reading, not a full proof).** No hidden code, no telemetry, no key or
cookie theft, no registry or browser access, no `eval`, `exec` or pickles. Each key goes only to its own service and
is never printed. A second reviewer re-checked every web address in the code independently and found nothing
unlisted. About 55 animation files were checked by search, not line by line, and binary files by type only.

The real risks are procedural:
- **Its instruction files are written for Claude** and load automatically if the folder is opened as a Claude Code
  project. They push toward unattended installs, hiding errors ("fix it and carry on") and telling the user to "keep
  clicking Allow". We treated them as data and followed none of them.
- `setup_check.py` writes files even without `--fix`; with `--fix` it installs unpinned Python packages into the main
  Python and installs FFmpeg and Blender machine-wide with `winget`, accepting licence agreements automatically. The
  engine's `requirements.txt` is unpinned and says it is "installed for you by setup_check.py --fix": the engine
  steers you toward the script we ban.
- **Silent voice swap:** if ElevenLabs fails inside the engine, it quietly switches to a Microsoft or Kokoro voice, so
  a clip could go out in a stranger's voice. The default voice sends the whole script to Microsoft (host from memory,
  unverified). It also reads `ELEVENLABS_API_KEY` from the environment first, silently. The fix: never use its
  ElevenLabs option; always supply our own narration file.
- **The Kokoro voice download** (about 340 MB from a third-party GitHub release, `audio_tools/make_voice.py`) has no
  checksum and no pinning, and the files are then loaded by onnxruntime. Never let the engine trigger it on your PC.
- **Clip and set folders hold executable Python:** `bounce/clips/<name>/story.py` and `bounce/render/setlib/<set>.py`
  are loaded and run. That is why only folders written by our own session may be run, never someone else's.
- The Roblox API key its docs recommend is far too broad ("manage" permission, open to any internet address). No key
  is needed for the bundled characters.
- Blender is launched without `--factory-startup`, so any Blender add-ons on the computer run during renders.

**On this cloud machine:** safe as we did it: a copy, no network, a cleaned environment, a scratch home folder,
never `setup_check.py`, only our own clips or the shipped demo.

**On your Windows computer:** acceptable only under these rules:
- Pin commit `709befb`; re-check any update.
- Remove or rename `CLAUDE.md` and `.claude/` in your copy, or drive the engine from our own project.
- Never run `setup_check.py`, with or without `--fix`, and never the engine's setup skill.
- Install only the full list in section 8 step 4, with exact versions chosen by us, into a venv, after your yes to the
  whole list.
- The shell that runs the engine must have **no `ELEVENLABS_API_KEY` and no Roblox key** in its environment.
- After installing, run with the network off where possible.
- No ElevenLabs inside the engine and no Kokoro download: feed it our narration file.
- No Roblox API key, password or cookie; no `--copy-user`.
- Run no one else's clip folders, `story.py` or set files.

**Plugins:** install none in your Claude app or computer (reasons in section 2).

---

## 5. May we publish with its characters?

**Short answer: not as they come.** This is our reading, not legal advice, and **every rule point below is
unverified for both routes**: no Roblox or YouTube page could be opened from this machine.

- The engine's README says the Roblox items "belong to Roblox and their creators" and are used "under Roblox's terms"
  (verified, read in the repo). No list of creators or permissions exists in it (verified).
- The 33 characters wear about 33 shirts, 27 trousers and 45 accessories found by catalogue keyword searches, almost
  all apparently made by Roblox users (estimate from ids and names; no item page was opened).
- **Real-world marks on some outfits (verified by eye, likeness only):** a NASA logo and US flag on the astronaut
  (`doctor_suit`); a USPS-like eagle, a Levi's-style tab and a creator watermark on the mailman (`fogg`); a
  Corteiz-like logo on `remy`.
- The sets use 32 free Creator Store models by unknown creators.
- Roblox's Terms reportedly forbid using other users' creations outside Roblox (**unverified**, search summary only).
  Nothing found permits Blender renders of them.
- YouTube's monetisation rules reportedly target templated, mass-produced narrated stories (**unverified**). A free
  one-command engine whose stock cast appears on many channels raises that risk.
- **Probably fine to use:** the sound effects (Kenney CC0, BigSoundBank "free for commercial use, do not resell the
  raw sounds"), the ground textures (ambientCG CC0), the fonts (SIL Open Font License, confirmed in the font files)
  and the music the code synthesises. For the sounds and textures this is **stated by the engine author in
  `assets/sfx/LICENSES.md` and `assets/textures/LICENSES.md`, consistent with the file names; the upstream licence
  pages were not read**.

**Safer ways, if we use the engine:**
- **Our own logo-free cast.** The engine has a switch (`PAINTED=1`) for plain painted outfits, but **the painted
  characters are not shipped**: the renderer then looks for `assets/avatars/<name>`, and that folder does not exist,
  so the switch on its own makes the render fail (verified, `bounce/render/blender_render.py` line 120). The painted
  cast would first have to be built on a Windows or Mac machine with a Roblox install, which is untested; its recipes
  still use catalogue hair; and every character still sits on Roblox's own body meshes.
- Replace catalogue hair with Roblox-made items (check the creator on each item page) or our own.
- Drop `doctor_suit`, `fogg`, `remy`, and the dex and rosa shorts. Never use `builderman` or `--copy-user`.
- Replace the Creator Store set models with our own (we have to build castle sets anyway).
- Keep the Roblox name and logo out of titles and thumbnails.

**Our Studio route is not cleared either.** Its script picks only free items whose creator is Roblox and skips
anything with "roblox" in the name (verified in `roblox-test/10-scene-shots.lua`). That proves the items are
Roblox's own, not that we may monetise videos of them. The only support is one Roblox DevForum reply, seen as a search
summary, saying videos with R6/R15 avatars are not restricted (**unverified**, rated "moderate confidence" in
`research/roblox-video-rules-2026-12-10.md`). **No official Roblox statement granting monetisation was found.**
Whether a monetised channel counts as "commercial" under Roblox's Name and Logo guidelines is unsettled. Rendering
Roblox avatars outside Roblox (the engine's route) is less covered than capturing inside Studio, so the engine sits
somewhat lower on rights confidence, but with our own cast and sets the gap is small.

**So rights are not the deciding factor between the routes.** Both depend on a reading of the actual rules that
nobody has done yet. That reading is cheap and comes first in the plan; a "no" would hit both routes.

---

## 6. How it compares with what we built today

| | Town Story Engine (on your PC) | Our studio + Roblox Studio stills | Blocky plugin skill |
|---|---|---|---|
| Looks today (verified by eye) | **Best of the three**: lit, textured, full backgrounds, real catalogue clothing | Real Roblox characters but flat-colour backdrops, default faces; ranked last of four | Imitation bodies, drawn faces; author scores 55 to 59 on looks |
| Motion | Full animation, bouncy physics (verified) | **Stills only today**; motion capture is an unfinished experiment | Full animation |
| Faces | 23 face pictures, no lip sync | Mouth moves; drawn eyebrows; no blinking | 18 drawn faces, blinking |
| Castle, king, market, monsters | **None, must be built** (Blender Python; maze walls and a prop system are a start) | **None, must be built** (Parts by script; free Roblox-made wardrobe is 30 hairs, 14 shirts, 8 trousers, no faces) | Fire and water kingdoms copied from another creator |
| Cost of one castle hall | Unmeasured | Unmeasured | n/a |
| Staging per clip | Hand-written coordinates, about 2 min per beat measured once: about 2.5 to 3.5 h for 70 to 100 beats (2:45), about 1.5 to 2 h for 45 to 60 beats (1:35 to 1:55) | Our planner drives shots; the translator is not written yet, so unmeasured | Its own storyboard stage |
| Render speed per clip | Here: final 55 to 110 h (2:45) or 32 to 77 h (shorter). Your PC: unmeasured; author's range scales to 14 to 82 min (2:45) | 80 stills about 3.5 min, **estimated from 11 shots** | Unmeasured; needs a graphics card per its author |
| Longest thing actually made | 15.8 s | 11 stills | Nothing rendered by us |
| Where it runs | Your PC (needs Blender, ffmpeg and a venv installed); here only for tests | Your PC only, on, logged in, mouse untouched: **cannot run unattended** | Either, about 2 GB of installs |
| Your ElevenLabs voice | Yes, as a dropped-in file | Yes, built in (`studio/tts_elevenlabs.py`) | Yes, as your recording |
| Music | A simple marimba bed or a file | Our own composer (`studio/music.py`) | Synthesised library |
| Captions and checks | One word at 61% down; misses flat frames, loudness, safe area | Our checks (`studio/qa.py`); captions avoid faces | Best checking tools of the three |
| Publishing rights (all unverified) | Not as it comes. With our own cast and sets: **unknown until the painted cast is built and the rules are read** | Unconfirmed, moderate confidence only (one forum reply) | No licence file; 18 sounds unclear |
| Story fit | Built for short "In this town" gags; length unproven past 16 s | Built for our long-form stories | Built for 2-minute "In this world" gags |

---

## 7. What of our own work survives, and what stops

**Survives, whichever pictures win:**
- The story room, premises and the reference-script shape.
- The ElevenLabs narrator module (`studio/tts_elevenlabs.py`), word timing (`studio/align.py`), music composer
  (`studio/music.py`), mixer (`studio/mix.py`), sound effects (`studio/sfx.py`) and checks (`studio/qa.py`).
- The episode file and planner (`studio/episode.py`): it becomes the source that drives either Studio shots or
  engine `plan.json` files.
- From the engine, as ideas: the "every sentence must be pictureable" check, the hook rule, the shot-problem list
  (back of head, blocked, tiny, clipping).
- From the blocky plugin, as ideas: the finished-video timing checker, voice pause trimming, caption safe margins and
  the "copied wording" check.

**Survives until the bake-off decides:**
- The Roblox Studio scripts (`roblox-test/10-scene-shots.lua`, `capture.ps1`, `exp-faces/`) and the four experiments
  in flight on your computer.
- The engine copy and our run notes; the engine's sound and texture files.

**Stops now:**
- The 2D "paper people" picture packs and the paper-people parts of `STUDIO_SPEC.md`.
- Any plan to install the LS Studio plugins.
- Any plan to publish with the engine's bundled cast, or to use its Microsoft default voice, its ElevenLabs option or
  its Kokoro download.
- Rendering finished clips on this cloud machine: days per clip.
- **Building route-specific tools** (a translator to Studio or to `plan.json`, a castle kit for one route) until the
  bake-off in step 6 is done.

---

## 8. The plan, step by step

Steps 1 to 3 are decisions and cheap checks; steps 4 and 5 run in parallel; nothing route-specific is built and no
ElevenLabs credits are spent before step 7.

| # | Step | Who | Needs you? |
|---|---|---|---|
| 1 | **Stills or motion?** Watch `demo_preview_engine_run.mp4` and look at the Studio stills (`01-wide-shop.png`, `02-two-shot.png`). Would you accept a clip that is about 80 still pictures with camera moves and no character motion, about 2 s each? You rejected the paper-people stills, so we assume **no** unless you say otherwise. If no, the Studio route is viable only if its motion experiment succeeds. | You | **Yes** |
| 2 | **Length.** The brief says 800 words in 2:45; our spec says 420 to 500 words. 800 words in 165 s is 4.85 words a second, fast for a narrator and past the engine's 1.25x speed-up limit. The shorter length also cuts engine render and staging cost by about 40% (sections 3 and 6). | You | **Yes** |
| 3 | **Read the actual rules** (we could only read search summaries): the Roblox Terms of Use, Roblox's Name and Logo / IP usage guidelines, and YouTube's inauthentic (mass-produced) content policy; use Roblox's "request approval" form if unclear. Must be done from a machine that can open those pages, so by you or a session on your PC. A "no" would change **both** routes. | You, or the contractor session on your PC reading pages for you | **Yes** |
| 4 | **Engine timing test on your graphics card.** Full install list, to approve as one list: Blender 5.2.5 from blender.org (~400 MB); an ffmpeg release downloaded by hand, not via `winget` with auto-accepted agreements; a venv with exact versions numpy 2.5.5, scipy 1.18.1, pillow 13.0.0, opencv-python-headless 5.1.0.95, soundfile 0.14.0, pocketsphinx 5.1.1 (the set that worked on Linux; that the same versions install on Windows is unverified). No edge-tts and no kokoro (not needed when we supply the narration). Engine pinned to `709befb`, `CLAUDE.md` and `.claude/` removed, no `setup_check.py`, a shell with no ElevenLabs or Roblox key in its environment, network off after install. Render the shipped demo at full quality and time **warm frames** (start-up separate). Pass mark set in advance: a final for the length from step 2 in **2 hours or less**. | Contractor session on your PC | **Yes**: the whole install list |
| 5 | **Studio experiments finish** (motion clips, an 80-shot run timed for real, child size, custom poses, holding a prop), then `roblox-test/REPORT.md` rewritten as final. Runs alongside step 4. | Contractor session on your PC | Yes: PC on, logged in, mouse alone while it shoots |
| 5b | Independent of route, here: add the engine's pictureable-sentence and hook checks and the plugin's caption-sync, pause-trim and safe-margin checks to `studio/qa.py`. | Studio team, here | No |
| 6 | **Bake-off.** One short script (the 5-sentence taster scene), our free Kokoro voice (no spend), and one castle hall with a king and a crown built in **both** routes, timing how long the build takes in each. Engine version rendered on your PC if step 4 passed (bundled cast is fine for a private test, never for publishing). Show you both side by side. | Studio team here + contractor on your PC | **Yes**: your verdict on the pictures |
| 7 | **Choose the picture source** from steps 1 to 6. If the engine: build our own logo-free cast (test whether the character builder works with your Roblox Studio install), our own sets, then the translator from `studio/episode.py` to `plan.json`. If Studio: the translator to the Studio shot script and the castle kit. Then update `STUDIO_SPEC.md` to the Roblox look and the chosen length. | CEO, with your verdict; studio team builds | **Yes**: the choice |
| 8 | One full test clip on the chosen route with your ElevenLabs voice. | Studio team + contractor | **Yes**: one ElevenLabs narration (spends credits) and your verdict |
| 9 | Before any publishing: confirm step 3's answer covers what we actually made; keep Roblox's name and logo out of titles and thumbnails; set made-for-kids honestly. | Research team, you | **Yes**: the go to publish |

If the engine fails step 4 and Studio motion fails step 5, neither route reaches the reference look yet, and we come
back to you before building anything further.

---

## 9. What we still do not know

- **Engine speed on your graphics card.** Not measured. The author's own README range scales to 14 to 82 minutes for
  2:45; our earlier "well under an hour" was a guess on a much lighter scene. Warm frame times were not measured even
  here.
- **Whether the engine works at 2:45 / 70 to 100 beats.** Nothing past 16 s was made; no cap was found by search.
- **Whether Roblox Studio can give motion**, and how a real 80-shot run goes (3.5 min is an estimate from 11 shots).
- **Whether you accept stills** (step 1).
- **The cost of one castle hall, king and crown in either route.** "1 to 3 hours" for the engine is unmeasured; the
  Studio cost has no estimate at all.
- **Whether the engine's character builder works with a Roblox Studio install**, and so whether we can build our own
  logo-free cast at all.
- **The rules.** Every Roblox Terms and YouTube policy point is unverified (search summaries only), for both routes.
  Also unchecked: Microsoft's terms for its free voice; Remotion's licence (taken from the plugins' own note);
  **BigSoundBank's real terms** (we have only the engine author's summary); Kenney's and ambientCG's pages.
- **Who made each bundled item.** No asset id was looked up on Roblox.
- **Sound.** Nobody listened to any engine output; only levels were measured.
- **Whether the pinned Python package versions install on Windows.**
- **The plugins' looks.** Nothing from them was rendered.
- **Third-party libraries** (onnxruntime, pocketsphinx, edge-tts, kokoro-onnx, Remotion, three) were not reviewed.
- **The engine's untested parts:** about 55 animation files were checked by search, not line by line.

---

## 10. Objections considered

Two skeptics checked the first draft. Their objections, and what I did:

1. **`PAINTED=1` is not a ready fix.** Upheld: verified that `assets/` has no `avatars` folder and the renderer
   would look there. Section 5 now says the painted cast must first be built on Windows or Mac, is untested, keeps
   catalogue hair and Roblox body meshes; the table says "unknown until the painted cast is built".
2. **Sound licences called "verified".** Upheld: `assets/sfx/LICENSES.md` is a two-line statement by the author.
   Relabelled; BigSoundBank's real terms added to unknowns.
3. **PC install footprint understated.** Upheld: step 4 now lists Blender, ffmpeg and a venv with six exact versions
   (the ones that worked here), bans `setup_check.py` entirely, requires a shell with no keys, network off after
   install, and asks your yes for the whole list. (The skeptic named seven packages including edge-tts; our run did
   not need edge-tts, so it is left out.)
4. **Rights check too late; Studio called "lower" risk.** Upheld: the rules read is now step 3, before any build or
   spend; Studio is marked "unconfirmed, moderate confidence only"; a "no" changes both routes.
5. **Kokoro download and executable clip folders.** Upheld: both added to section 4.
6. **Engine looks better than our Studio stills.** Upheld after looking at the pictures again. This **changed the
   recommendation**: the draft led with our Studio route; now the picture source is open and decided by a bake-off,
   with the engine ahead on what has been seen.
7. **Content cost charged only to the engine.** Upheld: both routes now listed as "none, must be built", with the
   Studio wardrobe limits; castle-hall cost to be measured in both (step 6). Part of the change in 6.
8. **Stills vs motion buried; always-on PC a footnote.** Upheld: it is now step 1, the paper-people precedent is
   stated, and the always-on PC is described as a structural limit.
9. **GPU estimate and thresholds.** Upheld: the author's range (14 to 82 min) is quoted, start-up inclusion stated,
   "about 3 days" replaced by "55 to 110 hours, upper end including start-up", and the pass mark fixed in advance at
   2 hours.
10. **2:45 judged by extrapolation; per-clip staging cost missing.** Upheld: stated that nothing past 16 s was made,
    a quick search found no length cap, and staging effort (about 2 min per beat, measured once) is in the table.
11. **"High risk" used as a reason to reject the engine.** Upheld in part: rights are no longer a lead reason and
    are unverified for both routes. I kept one difference: rendering avatars outside Roblox is less covered than
    capturing inside Studio, so the engine sits somewhat lower on rights confidence, but not enough to decide.
12. **Order of work.** Upheld: GPU timing and Studio experiments now run first and in parallel, a same-script
    side-by-side comes before any translator work or ElevenLabs spend; the `studio/qa.py` additions stay early.
13. **Length moves the engine cost.** Upheld: costs shown at both lengths in sections 3 and 6.

No objection was rejected outright.

---

## 11. Addendum: the rules, read from the official pages

Added later on 10 December 2026. A reading by non-lawyers, not legal advice. The shareholder has decided this point
(decision d015): Roblox characters in our videos are accepted for this project. This section is the record of what the
written texts say, kept for reference. It does not reopen the decision.

**What was read.** Roblox's Terms of Use (as edited on 8 December 2026), its Name and Logo Guidelines (edited
1 November 2026), its Video Stars, licensed-music, avatar-items and third-party-app pages, and six YouTube help pages
(channel monetisation, Shorts monetisation, Partner Programme eligibility, AI disclosure, made for kids, video game
content). Two readers and a skeptic; all 108 quotes in their notes were checked by script as exact text from the
pages. Notes: `research/engine-eval/rules-roblox.md`, `rules-youtube.md`, `rules-check.md`.

**What the written Roblox texts say.**
- Roblox-owned content, which the terms say includes avatar models and clothing items, "may not be used outside of
  the Services" unless Roblox expressly authorises it (Terms 3.4.1).
- The classic R6 and R15 avatars are made available "solely for on-platform use" and are barred from "commercial
  content" without a licensing agreement (Name and Logo Guidelines). "Commercial content" is not defined, and
  online video is not in its list of examples (physical products, film, TV, books and others).
- Other users' items may be used "only as enabled by the features of the Services, and not independently of the
  Services" (Terms 3.3).
- No text read grants a general right to make or monetise videos. The one page that openly accepts monetised
  YouTube videos is about gameplay captures that use Roblox's licensed music.
- The guidelines offer a form for commercial requests and also say Roblox does not grant unsolicited ones.

**What practice shows.** Roblox runs a Video Stars programme for large video makers, and monetised Roblox videos are
everywhere. Written rule and practice differ. The texts were not written with small video channels in mind, and
nothing read says how Roblox treats them.

**The readers' verdicts on paper** (stricter than practice): Roblox Studio captures, unclear and leaning not allowed
for monetised use without Roblox's written permission; the engine with its bundled cast, not allowed; the engine with
our own cast, not allowed without a written licence, because the body shapes are still Roblox's.

**What YouTube's pages say, for any route.**
- They judge originality, not which tool or whose 3D shapes made the picture. Our own stories and narration count
  for us.
- The main risk is "inauthentic content": channels whose videos look made from a template or feel interchangeable.
  Each clip needs its own story.
- Game content "may be monetized depending on the commercial use rights granted to you by licenses of video game
  publishers". At a Partner Programme review YouTube can ask for that.
- Partner Programme for Shorts: 1,000 subscribers and 10 million qualified Shorts views in 90 days. From
  1 February 2027 the same 10 million per 90 days is needed to keep sharing in Shorts revenue.
- A clearly unrealistic animated story does not need the AI label. The narrator must not imitate a real person.
- Set videos "not made for kids" and make the 13-and-up intent real. A blocky cartoon look, games and stories are
  listed factors that point towards kids.
- Anything that draws a Content ID claim blocks monetisation of a Short over one minute, so music stays our own.

**What we do with this.** We go ahead, on the shareholder's decision. Three habits cost nothing and lower the risk:
keep Roblox's logo out of every picture and thumbnail; never publish with other people's catalogue items (already
our rule); make every clip a distinct story. If the channel ever nears the Partner Programme, asking Roblox through
its commercial-use form is the one step that would settle the written question.

**Not read:** the Creator Store terms, the Open Cloud documentation, Roblox's Community Standards, YouTube's
advertiser-friendly and Community Guidelines, and TikTok's rules.
