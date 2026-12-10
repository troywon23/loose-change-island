# Town Story Engine: how it works and what it can and cannot show

Evaluation team, 10 December 2026. Method: read the files and looked at the engine's own demo video (three stills). **No engine code was run** (not even setup). Every statement below comes from reading the code and docs unless it says "not tested". Anything I did not read is listed at the end.

Engine folder: `/home/user/cocajolaoffical/town-story-engine` (called "the engine"). Company studio: `/home/user/loose-change-island/products/story-clips` ("our studio").

---

## 0. Short verdict (for the decision)

- The engine is a real, coherent, working pipeline (script text + a hand-staged `plan.json` + a voice file in, finished 1080x1920 `out.mp4` with captions, foley and a mixed track out). Its demo (10.6 s) shows the real Roblox look the shareholder prefers: R6 blocky characters in real catalogue clothing, spring-physics "bounce" animation, EEVEE lighting.
- It was built for **30 to 150 s "In this town..." comedy shorts in modern school/home/park places**, with **mute characters acting out one narrated line per beat**. It does that well.
- It has **no medieval or fantasy content at all**: no castle, throne room, market, forest (one snowy pine model only), cave, classroom (only a hallway and a cafeteria), no king/guard/cook costumes, no monster creatures beyond bugs, turkeys, a dog and a stone giant. Every one of the company's next-story places would be a **new set written as Blender Python code** (60 to 110 lines each, plus testing).
- Everything is **portrait 9:16, 24 fps**, rendered by Blender (EEVEE) frame by frame. Render speed on a machine **without a graphics card is unknown** (see section 8). The shareholder's Windows computer has an RTX 4070 SUPER (from the company's own Roblox test), which is the machine this was designed for.
- **Faces are 23 flat face pictures swapped on the head in one frame. No lip sync, no blinking, no eyebrows.** Characters never speak; the narrator does.
- **ElevenLabs is wired in a basic way**: one text-to-speech request with `eleven_multilingual_v2`, no timestamps, no emotion tags. Word timing for captions is recovered afterwards by **forced alignment with pocketsphinx** (a local speech tool), not from ElevenLabs. A ready-made narration file can be supplied (`audio/vo_raw.mp3` always wins), which is how our studio's ElevenLabs output would plug in.
- A word-count mismatch to flag: the task text says stories of about 800 words in 2:45. Our own `STUDIO_SPEC.md` says **420 to 500 words**, hard limit 179 s. 800 words in 165 s is 4.8 words a second, about 1.7 times faster than a natural narrator; the engine's own speed-up cap is 1.25. Whoever writes stories needs to know which number is right.

---

## 1. The pipeline, script to `out.mp4`

All commands are run from the engine folder. `<name>` is a clip folder at `bounce/clips/<name>/`.

| # | Step | Command | Writes | Who writes what |
|---|---|---|---|---|
| 0 | Setup (once) | `python setup_check.py --fix` | `settings.json`; installs Python packages, FFmpeg, Blender via winget/brew | Person clicks "allow"; needs Blender 4.2 or newer |
| 1 | Script | (by hand or Claude; there is a skill `town-story-scripts`, **not read**) | `script.txt` | Claude/person writes the narration text |
| 2 | New clip | `python make_video.py new <name> --script my.txt` (or `--text "..."`) | `script.txt`, a stub `story.py`, and a **skeleton `plan.json`**: one beat per sentence, `set: baseplate`, empty `place` and `do` | Automatic skeleton only |
| 3 | **Staging** | none: **Claude edits `plan.json` by hand** | `plan.json` | **Claude, every video.** For each beat: set, a start position (x, y, yaw) for each character, a list of actions tied to words, optional camera shots, props, extras, effects |
| 4 | Voice | `python make_video.py voice <name> --target <seconds>` | `audio/vo_raw.*` (skipped if one exists), `audio/vo.wav`, `timings.json` | Automatic. Voice is made from `script.txt` with the provider in `settings.json`; then `vo_prep.py` trims pauses, speeds up by at most 1.25x towards the target, and forced-aligns every word |
| 5 | Check | `python make_video.py check <name>` | prints problems | Claude must fix every problem and re-run (see section 9) |
| 6 | Preview | `python make_video.py preview <name>` | 540x960 render, contact sheets, then `frame_qc.py` | Automatic; Claude looks at the sheets |
| 7 | Final | `python make_video.py final <name>` | `out.mp4` (1080x1920, 24 fps, AAC 192k) | Automatic |
| 8 | Re-do grade/captions/mix only | `python make_video.py post <name>` | | Automatic |
| - | Music | none | `audio/music.(wav\|mp3)` | Person/Claude drops in a file. Otherwise a synthesised bed is used (section 7) |

What `story_render.py` does inside `preview`/`final`: one **separate Blender process per beat** (`bounce/run.py`, up to `--jobs` in parallel, 3 by default) renders PNG frames; frames are joined; colour grade `vivid`; foley from baked events; one-word captions burned in; `audio_tools/mix.py` mixes to -14 LUFS; ffmpeg encodes.

### Is the plan authored by Claude each time? Yes.

`plan.json` is hand-written JSON, one object per sentence ("beat"). The engine has no automatic staging from prose: the only automatic parts are camera shot choice, extras, footsteps and effects once the beat has its set, marks and verbs. The CLAUDE.md for the engine tells Claude to do this by following `bounce/STORY_PIPELINE.md` (a 440-line rulebook).

Real excerpt of `examples/demo/plan.json` (first beat, 10-second demo; compacted from the file's indented JSON):

```json
{ "cast": { "leo": "red", "mia": "mia" },
  "beats": [
    { "text": "In this town, every time someone says your name, you fall over.",
      "set": "school_front",
      "place": { "leo": [-10, 0.5, -90], "mia": [8, -1.5, 90] },
      "do": [
        { "who": "leo", "do": "run",  "to": [0, 0.5], "at": 0 },
        { "who": "mia", "do": "wave", "at": "w5" },
        { "who": "leo", "do": "face", "face": "shock", "at": "w8" },
        { "who": "leo", "do": "fall", "at": "w10" } ],
      "life": [2, 1] },
    { "text": "Leo! Leo! Leo!", "set": "school_hall",
      "place": { "leo": [-2.5, 0.5, 60], "mia": [2.5, 0.5, -60] },
      "do": [ { "who": "mia", "do": "face", "face": "joy", "at": 0 },
              { "who": "leo", "do": "fall", "at": "w1" },
              { "who": "mia", "do": "shock", "at": "w2" } ],
      "sfx": [["boing", "w0", 0.6]],
      "shots": [ { "on": "leo", "size": "wide", "height": "chest", "az": 35, "at": 0 },
                 { "on": "mia", "size": "medium", "height": "chest", "az": -35, "at": "w2" } ] } ] }
```

Format rules (docstring of `bounce/tools/plan_story.py`): `"at": "w5"` = the start of the beat's 6th word (0-based), `"w5+0.3"` offsets in seconds, or a plain number of seconds from the beat start. Coordinates are in studs (a character is about 5 studs tall), yaw 0 faces the camera. The demo file is 3,043 bytes for 5 beats (indented), about 600 bytes a beat; a 40-beat story would be roughly 25 KB of JSON that Claude writes with exact numbers.

Beat times come from `timings.json`; if a word in a beat does not match the timing words, the engine looks forward 4 words and otherwise falls back silently to the previous time (`_time_beats`). So the script text and the voiced text must stay identical.

### Alternative: hand-written `story.py` or scene scripts

For things the verbs cannot do, a Python `story.py` can define `SEGMENTS` and a `build(i)` that returns an `anim.Scene` (channels per body part, camera, props, effects). That is Python, not JSON.

---

## 2. What it can show

### 2.1 Sets and places (19 names)

Built into code (`core/setinfo.py`, `render/sets.py`, `render/sets_school.py`):

| Set | What it is |
|---|---|
| `baseplate`, `baseplate_night` | the flat Roblox green plate, day and night; for "abstract" scenes |
| `driveway` | suburban house, yard, driveway |
| `school_front` | sidewalk, road, school building, bench, bus lane (a school bus can drive past) |
| `school_hall`, `school_hall_night` | long hallway with lockers; after hours with moonlight |
| `cafeteria` | tables, serving line, trays |
| `bedroom` | bed, desk, mirror, beanbag |
| `park` | grass, path, benches, trees |

Saved in `render/setlib/*.py + .json` (each built for one earlier video): `north_pole` (Santa's workshop, snow, sleigh, reindeer, pines), `dining_room` (Thanksgiving table), `doctor_office`, `playground` (night by default, day option), `map_room`, and five maze sets (`maze_gate`, `maze_hall`, `maze_deadend`, `maze_exit`, `maze_aerial`; block-stone walls with ivy, lanterns, a plaza, a pizza shop).

Lighting "looks": `day`, `night`, `interior`, `hall`, `hall_night`, `room`, `dusk` (orange sky, low sun). Indoor sets hide any wall the camera is behind, so every angle works.

### 2.2 Props

- **Held in a hand (12)**: controller, mug, knife, soda, toothbrush, ticket, remote, cookie, pizza_slice, homework, tray, phone, camera; also marker, pool_noodle, oven_mitt, mailbag, map_paper, pizza_box (flat), pizza_box_open.
- **Placed (about 35)**: lamp, lamp_broken, mud, cookie_jar, plates_broken, plate_stack, pizza_box, nest, night_light, homework_desk, console, skateboard, bike, swing_set, bleachers, stairs, microphone, soccer_ball, cereal_bowl, wedding_arch, rocking_chair, shelf_photo, sandbox, slide, jungle_gym, exam_bed, medical_cabinet, maze_door, maze_slab, door_leaf, statue_broken, puddle, fallen_slab, map_stack, map_pile, finish_ribbon.
- **Catalogue models** (`assets/models`, only **32 bundled**, 8.5 MB): trophy, wall clock, Christmas tree, vending machine, snowy pine, snowman, street lamp, school bus, school chair and desk, bookshelf, presents, hedge arch, playground, bush, park bench, food tray, flower bed, trash can, picnic bench, picket fence, mailbox, cafeteria table, houses, reindeer, sleigh, and a few unnamed. Their own docs say "many catalogue models are broken", so each must be previewed.
- Props are procedural boxes with bevels (chunky Roblox style) plus floating **text signs** (`"signs": [{"text": "3 DAYS", "over": "lily"}]`) and in-world 3D text on set walls.

### 2.3 Creatures

`render/creatures.py`: beetle, ladybug, firefly, cootie (small bug), queen (crowned bug), dog, gatekeeper (a 23-stud stone giant), plus turkey and pigeon (a turkey with `style: pigeon`). Characters can "poof" into a creature and back. These are boxes and spheres, not Roblox models.

### 2.4 Character moves and acting

Verbs in plan.json: walk, run, scurry, carry, stagger (gaits); fall, fall_back, drop (from the sky), sink (into the floor, with belly growth and a pit), pop, slide, backwards, get_up, help_up, jump (dx, dy, height), hop, pose (named pose), look, nod, shock, wave, point, face, turn, alive, hide, show, sfx, hold (item), sit (on a named seat or floor or swing), stand, lie, sleep, eat, ride (bike), give, selfie, photo, loop (repeat an arm motion), hug, high_five, draw, scoop, bug (3 infection stages), cure, fly, land, rock_race, turkey/unturkey. Named poses: rest, point, both_arms_up, hands_on_head, hands_on_face, shrug, arms_crossed, hold_forward, scrub, headscrub, cover, hips, facepalm, think, flex_r/flex_l, wave.

Animation is the "Potemer-style" spring system (fast key poses, 15 to 25 percent overshoot, settle, one pose roughly every 9 to 10 frames). It is the engine's strongest part and matches the Roblox YouTuber look. **Not available**: fighting/sword swings, climbing, dancing, throwing (props can be moved along a path but a character's throw is not a verb), pushing, opening doors with a hand (`open_door` is named in the picture-check list, but I did not find a verb for it in the plan code I read), cooking/stirring beyond the generic `loop`, running while carrying things at different speeds, dialogue gestures timed to speech.

### 2.5 Faces: 23, swapped as pictures

`assets/generated/faces/`: angry, blank, blushing, cry, dizzy, evil, furious, grin, happy, joy, love, neutral, pain, sad, scream, shock, sleep, smug, sob, sus, talk, teary, terror, worried. (The demo plan uses `"confused"`, which is **not** in that folder; the picture-name list in `ENGINE.md` also lacks it. I did not find where an unknown face name is handled; it appears to render the demo fine, so there may be a fallback, not verified.) A face is a flat decal; it changes on a single frame, "1 frame before the body moves". The code never uses the `talk` face (no match found in `bounce/`), so **there is no mouth movement while narrating**. No blinking, no eyebrows, no eye direction. Side and back views show no face, which is why `check` rejects shots where the face is turned more than 80 degrees from the camera.

### 2.6 Crowds

- Background extras: `"life": [walkers, idle groups]` per beat, walking set lanes and standing at set "spots". Extras come from a pool of the bundled characters (never the cast).
- `followers`: a block of up to about 40 extras behind a leader, walking where he walks, popping in on a cue, copying an action, then turning and leaving.
- Extras within 5.5 studs of the lens, or blocking the subject, are hidden for the whole shot (never mid-shot).

### 2.7 Camera

Portrait only (aspect hard-coded to 9/16). Shot sizes: `wide`, `medium`, `close`, `xclose`, `group`, or a number. Heights: chest, ground, high, top, shoulder, or studs. `az` = angle around the subject. Moves: push, pull, orbit, hold (with drift), follow, over-the-shoulder (`ots`), `punch`, `shout`, `kick`, `slap`, `jolt`, `counter`, `crash` (zoom), `dutch` (tilt), `jerk`, `shake`, `handheld`, `whip` (whip pan), `fly` (fly-through). Also framing a spot (`{"x","y","yaw"}`) or a prop (`"prop:name"`), and an aerial `frames` box. If no shots are written, the engine picks them: a cut at least every 2.2 s, rotating size/angle table, a low "kick" shot on every fall, a punch on reactions, and it rotates the angle if another character blocks the line of sight.

### 2.8 Effects, text, captions, transitions

- Effects (3D, in Blender): dust puffs, sparkles, impact strokes, plus a full-frame **flash** (post), depth-of-field, bloom, distance haze, motion blur off by default. Sound effects named in the plan: sparkle, ding, boing, rise, thud, fire_alarm, whoosh, etc.
- Text on screen: **one-word captions only** in the story pipeline (lowercase, Fredoka Bold, white, thick black outline, soft shadow, pop-in, centred about 61 percent down). `post.py` also has title/subtitle/shout styles from an older workflow, but `story_render.py` only emits the `word` style. In-world 3D signs exist (see props). No lower-thirds, no story title cards, no gold emphasis words.
- Transitions: **hard cuts only**; a "whoosh" sound plays only when the place changes. No fades, dips or wipes (the `whip` camera move is a pan, not a transition).
- Colour: `tools/grade.py` preset `vivid` on every frame.

---

## 3. What it cannot do or has no parts for

The company's next stories: castles, markets, village squares, forests, caves, classrooms; kings, cooks, guards, monsters; a cast of 3 to 8.

| Need | Engine status |
|---|---|
| Castle, throne room, dungeon | **No set.** Closest parts: `maze_kit.py` has 36-stud block-stone walls with ivy, lanterns (emissive plus lights) and a corridor builder; `maze_hall` and `maze_gate` are stone hall/plaza sets. A castle courtyard or dungeon could reuse these (my judgment, not tried). A throne room needs new furniture (throne, banners, long table, torches). |
| Market, village square | **No set.** `school_front` (street plus houses), `driveway` and the maze plaza have houses and lamps; nothing medieval: no stalls, crates, barrels, awnings, well, cobblestones (only concrete/asphalt/grass textures). |
| Forest | **No set.** `sets_school._round_tree` makes simple round trees in `park`; the only bundled tree model is a snowy pine. A forest or a cave would need new trees/rocks (procedural). |
| Cave | **No set, no rocks, no stalactites.** Dark looks exist (`night`, `hall_night`). |
| Classroom | **No set.** The picture check accepts `school_hall` as the stand-in for the word "classroom", but there is no room with desks and a board. One bundled model, "School Chair and Desk", exists (not placed by any set I read). |
| Kitchen, tavern | `dining_room` (table, ham) only. The picture check lists `set:kitchen` and `set:bathroom` as valid evidence, but **neither exists**. |
| King, queen, guard, cook, knight, wizard | **No costumes.** Bundled cast: modern kids, adults, Christmas characters, doctor, astronaut suit, mayor in a top hat, lunch lady with a chef hat and coat. A crown or armour would be a Roblox catalogue accessory id, which means a Roblox API key and a local Roblox install (section 5). |
| Monsters, dragons, wolves, ogres, ghosts, skeletons | **No creatures** except bugs, dog, turkey, pigeon, stone giant. Each new creature is a Python builder of boxes and spheres in `creatures.py` (about 20 to 40 lines each from the ones I read). |
| Sword fights, chases through a forest, climbing, dancing | No verbs. Chases are fine (`run`); fights and climbing would need new moves written in `moves/`. |
| Speaking characters, dialogue, lip sync | None. Narration only. |
| Landscape 16:9, square | Not supported (portrait hard-coded). |
| Transitions other than hard cuts | None. |

---

## 4. How much work is a new set?

Read `render/setlib/north_pole.py` and `.json`.

- **North Pole set: 85 lines of Python plus a 9-line JSON.** It is Blender (`bpy`) code that calls helpers from `sets.py` (1,460 lines) and `sets_school.py` (757 lines): `Batch` (merged boxes), `mat`/`emit_mat`/`_noise_mat` (materials), `plane`, `K.text` (3D lettering), `K.place(model_id, ...)` (drop in a bundled catalogue model), `occ=True` (hide it when it blocks the shot). It builds a workshop out of about 25 coloured boxes and tilted roof slabs, candy canes in a loop, 70 scattered pines, and places 9 catalogue models by Roblox id.
- The JSON gives the use description, look, floor type for footsteps, the clear acting area (`stage`), background walking `lanes` and idle `spots`.
- Other saved sets are 31 to 107 lines (`maze_hall` 31, `maze_aerial` 52, `playground` 62, `doctor_office` 79, `dining_room` 88, `maze_gate` 98, `map_room` 107).
- The engine's own recipe (STORY_PIPELINE 0d): write `build(rng, lk)`; write the JSON; preview every catalogue model (`tools/model_preview.py`); render six stills with `settest.py`; look for empty sky, void, or a camera inside a prop.
- Constraints: actors stay near the origin and the camera comes from +y, so that side must stay clear. Walls need `cutaway(...)`. Models only come from the 32 bundled ones unless a Roblox API key lets new ids be downloaded (and then they may be "broken").
- Rough effort (my estimate, not measured): a simple set from boxes, 1 to 3 hours of a Claude session including the preview loop; a believable castle or market with many props and textures longer, and without stone/wood/cobble textures it will look flat (ground textures bundled: ambientCG CC0, 8.3 MB). I did not render anything to confirm.

---

## 5. Characters

- **33 bundled**, each a JSON recipe (`avatars_classic/<name>.json`) plus a built folder (`assets/avatars_classic/<name>/`, 64 MB): kids red (Leo), mia, jax, nora, theo, zoe, ben, kai, lily, remy, tess, skye, rosa, milo, ivy, dex; adults mom, dad, dad_rain, teacher, principal, lunchlady, mayor, grandma, doctor, doctor_suit, fogg (mailman), gary (long grey beard), pizza_guy; Christmas santa, mrsclaus, elves pip and holly. Lineup image: `assets/cast_lineup.jpg`. All are **R6 blocky bodies** with a shirt texture, pants texture and 0 to 3 catalogue accessories; 45 distinct accessory ids are used across the cast.
- **Children and adults**: a single `height` scale (the bundled range is 0.85 to 1.25; kids are 1.0, adults 1.1 to 1.25). The body shape is the same; there is no child body. Age reads from height, clothes and hair.
- **Old people**: grandma (grey hair buns, floral cardigan) and gary (grey beard) exist; a new old character is a hair/beard accessory id plus clothes, so it works only from bundled items or items downloaded with a key.
- **Medieval costumes**: only possible by finding Roblox catalogue items (crown, armour, hat) and downloading them. Not bundled. The `tools/find_models.py` and `classic_cast.py` call Roblox's public catalogue search (not read in full).
- **How a new one is made**: `python new_character.py <name> --like <existing> --shirt-from <x> --pants-from <y> --hair-from <z> --skin <name or #hex> --height 1.15 --role "..."` (mix and match from existing pieces), or `--shirt <id|png>`, `--pants <id|png>`, `--hair <id>` (repeatable), `--bald`, `--copy-user <RobloxName>`.
- **What needs what** (from `new_character.py`, `build_avatar.py`, `rbx/composite.py`, `rbx/fetch.py`, CHARACTERS.md):
  - Making **any** new character, even mix-and-match, needs a **local Roblox installation**: `rbx/composite.py` reads `%LOCALAPPDATA%\Roblox\Versions\*\content\avatar\compositing\*.mesh` and fails with a KeyError on Linux. The shareholder's Windows computer has Roblox Studio, which probably qualifies (not verified that Studio's folder contains those meshes). On this Linux machine it would not run.
  - A clothing/hair item **not already in `assets/cache`** needs `ROBLOX_API_KEY` in `keys.env` (Roblox Open Cloud, `legacy-asset:manage`, created on the owner's own Roblox account). `--copy-user` also needs the key.
  - Videos that use only the 33 bundled characters need neither Roblox nor a key.
  - The engine states it never asks for a Roblox password or cookie (README) and I saw no code that does (outbound hosts in the Python code: roblox.com APIs, api.elevenlabs.io, github.com, blender.org, python.org).
- **Licence caution**: the code is MIT; the Roblox avatar items and models are Roblox's and their creators', "bundled so the tool works out of the box; use them under Roblox's terms". Whether monetised Shorts using bundled catalogue clothing and models are allowed was **not checked**; it needs a reading of Roblox terms before the company relies on it.

---

## 6. Voice

- **Providers** (`audio_tools/make_voice.py`): `edge` (free Microsoft voices via `edge-tts`, default), `kokoro` (free, offline, ~340 MB download), `elevenlabs`. If the chosen one fails it falls back to edge, then kokoro.
- **ElevenLabs wiring**: a plain `POST https://api.elevenlabs.io/v1/text-to-speech/<voice_id>` with `model_id: eleven_multilingual_v2`, `stability 0.45`, `similarity_boost 0.8`, `speed` clamped to 0.7 to 1.2, whole script in one request, key from `keys.env`. **It does not use the `/with-timestamps` endpoint, character timestamps, or forced alignment from ElevenLabs.**
- **Caption timing**: `bounce/tools/vo_prep.py` takes whatever audio is in `audio/vo_raw.*`, trims long pauses (`maxp` 0.22 s), speeds it up by `min(1.25, max(1.0, length/target))`, then **force-aligns each script word with pocketsphinx** (local, offline) and writes `timings.json` (`words`, `times` [start, end], `duration`). `narrate.py`'s own docstring says pocketsphinx alignment is accurate; `voice.py` quotes a median error of 0.03 s on a reference short (their claim, not verified here). Unaligned words are filled by syllable weight; the report prints the unaligned count.
- **Supplying a ready-made narration**: yes. Put the file at `bounce/clips/<name>/audio/vo_raw.mp3` (or `.wav`); `make_video.py voice` skips generation if any `vo_raw.*` exists. The text in `script.txt` must be the spoken words in order. Our studio's ElevenLabs `narration.wav` would go there. Caveat: `vo_prep` still tightens pauses and may speed it up (up to 1.25x) toward `--target`, so pass a `--target` at or above the real length to avoid any change; I did not check whether setting target very high fully disables the pause trim (it does not: `tidy` always runs).
- **Per-line emotion directions**: not supported. The engine's ElevenLabs model (`multilingual_v2`) takes no square-bracket delivery tags, and the script text is both the voice text and the alignment text, so inserting tags would break alignment. Our studio's `eleven_v4` tags (`direction`, `after`) have no counterpart. With a supplied file this does not matter: the delivery is whatever our studio produced.
- Other voice facts: a one-voice narrator only (characters are mute); non-English dubs via `dub.py` with faster-whisper (not needed for us).

---

## 7. Music and sound effects

- **Music**: the engine has **no music library and no music chooser**. If `audio/music.(wav|mp3)` exists it is tiled to the length and used; otherwise `mix.py` synthesises a quiet bed: 112 bpm, C major I-V-vi-IV, marimba plucks, bass, shaker. The README suggests free YouTube Audio Library or pixabay tracks and says a downloaded track should be checked for vocals. Level: 21 dB under the voice, ducked under speech. It does not follow the story's emotional shape (builds, a turn, a drop-out before the last line) as our studio's music module does. Our studio's `music.wav` can be dropped in.
- **Sound effects**: `assets/sfx/` has **141 samples** (29 MB): Kenney CC0 packs (steps on 5 surfaces, hits, punches, metal, wood, door open/close, UI sounds) and BigSoundBank (body falls, whooshes, birds, bus pass, fire alarm, 6 ambience beds; "free for commercial use, do not resell the raw sounds"). Chosen **automatically**: foley from baked events (footsteps per floor surface and distance to camera, body falls, landings, cloth, jumps), a whoosh at place changes, plus story accents the plan names (`sparkle`, `ding`, `boing`, `rise`, `thud`, `fire_alarm`, ...). Ambience beds are off by default (the previous user found them hissy). No fantasy sounds (swords, magic, dragons, crowd murmur, horses).
- Mix: effects calibrated to about 5 dB over the voice RMS, master -14 LUFS (same target as our studio).

---

## 8. Limits and numbers

- **Format**: 1080x1920 final, **24 fps**, H.264 + AAC 192k; preview 540x960 at 8 samples; final 32 samples (`make_video.py final` passes 24 samples, `--quality final`: raytraced GI, shadow rays). Our studio's spec is 30 fps; converting would be a ffmpeg step or a code change in `plan_story.FPS`.
- **Built for**: "about 30 to 150 s" (CLAUDE.md); default voice target **89 s** (`--target`); demo is 10.6 s. The longest example I can see is the 150 s ceiling in the docs. I found no code that rejects 165 s. The things that scale with length are below.
- **Render time**: documented figures only, none measured by me. Docstrings: "about 25 s per 100 frames at 540x960" (preview, from ENGINE.md; `blender_render.py` says about 0.2 s a frame). README: "a 60-second video takes roughly 5 to 30 minutes in full quality, depending on the computer", graphics card makes it faster. Linear extrapolation to 165 s at 24 fps (3,960 frames): about 14 to 82 minutes on that same range. **Time on this machine (4 cores, no GPU) is unknown.** EEVEE normally needs OpenGL; software OpenGL (Mesa) rendering in headless Blender is slow and was not tried. The engine's Blender code uses properties (`use_raytracing`, `ray_tracing_options`) that exist in Blender 4.2 and later; each is set inside try/except, so on a Blender where a property is missing the setting is silently skipped. The installed Blender here is 5.2.5; I did not run it.
- **Process model**: every **beat** is its own Blender process (`story_render.render_seg`), which rebuilds the set and every actor each time. 40 to 80 beats means 40 to 80 Blender start-ups; the cost of each start-up was not measured. Frames are PNGs on disk (3,960 PNG files at 1080x1920 is several GB).
- **Shots per minute**: the auto-camera cuts at least every 2.2 s (27+ a minute); `check` fails any shot over 3.05 s. 100 shots in 165 s = 1.65 s average fits. Explicit `shots` per beat are allowed.
- **Hard-coded to "In this town" sixty-second videos** (things that would fight a 165 s, 100-shot adventure):
  1. `check` insists the **first beat has a "hook" in the first second**: a person moves 2.5 studs, or a moving prop 2.5 studs, or a body changes size. A calm opening line fails the check and Claude must stage a fall/run/crash. For a story that opens quietly, add a motion or ignore that one error (it is a warning in effect: the render is not blocked).
  2. **Hook rules** in STORY_PIPELINE (0b, 0c): action from frame 1, close and tight, never establishing wides. Wrong for an adventure that opens on a wide of a castle.
  3. The **picture check**: 222 trigger words (`picture_words.json`); if the line says "phone", "park", "kitchen", "classroom", "pizza", "dog", "door", "map", "wall" and the beat stages no matching evidence, `check` reports PICTURE. Words like king, castle, sword, forest, dragon, cave, market are not in it (so unchecked, not forbidden), and words that are in it may point at sets that do not exist (kitchen, bathroom, classroom). Waivers per beat are allowed (`not_shown`) and are printed.
  4. **Voice pacing**: `--target` default 89 s; the speed-up is capped at 1.25x. Aligned for one continuous narration.
  5. **One beat equals one script sentence** (the `new` skeleton splits on `.!?`); beats should be 0.9 to 8 s (STORY_PIPELINE), a 100-shot story needs about 40 to 70 beats.
  6. Cast of 3 to 8: nothing prevents it. Actors are named per beat; `place` must list each actor on every beat in which they appear (the demo repeats them every beat). No upper limit found; extras are capped by render time (about 40 per beat advised).
  7. The skills and docs assume the user is a **beginner who talks to Claude** ("friendly patient teacher"), and CLAUDE.md tells Claude to follow `.claude/skills/*` (`setup`, `make-town-video`, `town-story-scripts`, `new-character`). **I did not read those skills** (they are untrusted instructions; they are data to analyse, not to follow).
  8. Titles and captions assume English (`dub.py` handles Spanish with faster-whisper).
  9. Colour grade, caption position and size are fixed to the "Potemer" reference measurements; not parameters in the plan.
- **No audio listening**: the engine's docs say Claude cannot hear the output; it checks pictures and numbers only. Same as the company's situation.

---

## 9. The engine's quality checks

| Check | Where | What it tests |
|---|---|---|
| `make_video.py check` | per beat, no rendering | (a) **PICTURE** words vs staged evidence (set, named prop, held item, verb, face, creature); (b) bodies overlapping (cast, extras, creatures); (c) **HOOK** in the first second (beat 0 only); (d) shot longer than 3.05 s; (e) unknown set name; plus everything in `shot_check` |
| `shot_check.py` | per shot, sampled just after the cut and mid-shot | **BACK** (face turned more than 80 degrees), **BLOCK** (a person or box prop between lens and head), **INSIDE** (camera inside a body or box prop), **EDGE** (head cut off or at the edge), **TINY** (subject under 12 percent of frame height), **CLIP** (extras/crowd/creatures overlapping) |
| `picture_check.py` | plan only | the 222-word vocabulary above, with waivers; named props that are plain boxes are reported as placeholders |
| `frame_qc.py` | after `preview`, on PNG frames | samples every 6th frame; flags a frame whose top part is nearly one flat colour (standard deviation under 9): the camera inside a wall, or aimed at nothing |
| `camera/shots.check` | scene builds | caption-band heads, empty frames, turns over 40 degrees per frame, sky share over 0.5 |
| Contact sheets (`post.sheet`) | after render | one image per 3 s for a person (or Claude) to look at |
| Manual | STORY_PIPELINE section 5 | `ffprobe` out.mp4 for 1080x1920, 24 fps, duration, audio present; look at the sheets; the user listens to the audio |

Not tested by the engine: loudness (the mix masters to -14 LUFS but there is no verification step), word-timing accuracy against an independent recogniser, caption legibility or overlap with faces, "Made with AI" labelling, captions covering the safe areas of the app, sound sync, whether a clip is dull. No numeric picture-quality gate beyond flat frames.

---

## 10. Comparison with our studio

Our studio (`STUDIO_SPEC.md` sections 1, 5, 6, and README): an **episode JSON** (narration sentences with ids, cast, shots anchored to words like `S4:door`, music and sfx cues) -> ElevenLabs (shareholder's own voice, `eleven_v4`, one request with `/with-timestamps` and per-sentence `[direction]` tags, cached, with a character spend guard) -> `words.json` as the master clock -> `plan.json` -> music composed in code (FluidR3 via fluidsynth), sfx synthesised in numpy, mix at -14 LUFS -> a Playwright/Chromium **2D canvas renderer** (paper people, packs of sets/props) in 150-frame chunks, 30 fps, a frame a pure function of (plan, words, frame) -> ffmpeg mux -> `studio.qa` checks (container, shot count, every cut visible, no frozen/black frames, caption timing and placement, head sizes, safe areas, loudness, clean ending, speech-recogniser words).

### 10.1 If the engine drew the pictures, what of ours is still needed

| Our part | Still needed? | Notes |
|---|---|---|
| Story team, script, episode narration split into sentences | **Yes** | The engine's beats are the same idea as our narration sentences |
| **Storyboard/episode file** | **Yes, plus a translator** | Our shot list (anchors, cam names, chars, props) would have to become the engine's plan.json (marks, verbs, shots) by hand or by a new converter. Our shots say *what is on screen* (close-up of a face with an expression); the engine needs *where people stand and what they do*. This is the largest new work |
| ElevenLabs voice (`tts_elevenlabs`, cache, spend guard) | **Yes, keep** | Engine accepts our `narration.wav` as `audio/vo_raw.*`. Its own ElevenLabs call is weaker (no tags, no cache, no timestamps, no spend guard) |
| Word timing (`words.json`, character timestamps) | **Yes, keep, convert** | The engine wants `timings.json` {words, times[start,end], duration}. We can write that file directly from our `words.json` and skip the engine's pocketsphinx step; that would need either writing the file by hand-made script or calling `vo_prep` (which re-aligns and may trim/speed). Easy, small adapter. |
| Music composer | **Yes, keep** | Engine has no real music; our `music.wav` drops in |
| SFX / mix (-14 LUFS, ducking) | **Partly** | The engine's foley (footsteps by surface, falls, etc.) replaces much of our sfx for Roblox-style action; our mix could stay as the final master (the engine's mix is basic). Overlap |
| Captions | Overlap | Both do one-word captions timed to the voice. Ours does gold emphasis words, safe-area and face avoidance, 30 fps, Inter Display. The engine's are Fredoka, always 61 percent, no face avoidance |
| Renderer (paper people, 24 sets, 56 props) | **Replaced** by Blender | The rejected style goes away |
| `studio.qa` | **Yes, keep and adapt** | Container checks must change to 24 fps (or convert); loudness, clean-ending, caption timing, recogniser check still apply and the engine has none of them |
| Cast/vocab validator | Replace | Our vocabulary would be the engine's 33 characters, 19 sets |
| 30 vs 24 fps | Decide | ffmpeg `-r 30` duplicates frames; or change `FPS` in `plan_story.py` and re-time |
| Machine | Different | Ours renders on any Linux CPU with Node and Chromium; the engine's best performance is a Windows PC with a GPU (the shareholder's), which a pipeline owned by agents here cannot call unless a run is started there |

### 10.2 Where the two overlap

Voice timing; captions; sound effects; mix and loudness; render orchestration (their per-beat Blender jobs vs our 150-frame chunks); contact sheets and a check step. The engine's unique value is only the **look and the animation** (3D Roblox characters, spring motion, camera language, sets). Everything around it we already have or do better.

### 10.3 Other route: stills from Roblox Studio (the company's test)

`products/story-clips/roblox-test/REPORT.md` shows Roblox Studio on the shareholder's PC making stills with poses, mouth-only faces, 1080x1920 stills at about 2.45 s each, free Roblox characters and items, and the mouth moves (the engine cannot). It has no engine-style animation. The engine has motion and camera language but flat decal faces; the Studio route has real Roblox rigs and the full catalogue, but stills only. I did not evaluate how the two could be combined beyond noting that the engine's avatar builder needs the same local Roblox install.

---

## 11. Findings that change the decision, ranked

1. **No fantasy/medieval content**: castle, market, forest, cave, classroom, king/cook/guard costumes, monsters are all new work. Of the six places, only the stone-wall and lantern kit (`maze_kit.py`) is a head start.
2. **Staging is manual and exact**: Claude must write coordinates and word-timed verbs for ~40 to 70 beats per story, then iterate on `check` messages and contact sheets. No automatic staging from the script.
3. **Characters do not talk and have fixed faces**: acceptable for a narrated story, but no lip sync and no blinking.
4. **Dependencies on Windows + Roblox + GPU** for new characters and good render time. This Linux box (no GPU) cannot make characters at all and its render speed is unknown.
5. **ElevenLabs** is only supported as plain TTS; our module is better and its output can be injected.
6. **Hook rule and "In this town" assumptions**: soft problems, easy to override.
7. **Licence**: MIT code; Roblox catalogue assets "under Roblox's terms"; needs checking before monetising.
8. **Word-count conflict** (800 vs 420 to 500) in the brief.

---

## 12. What I did not check

- I **ran nothing**: no engine code, no Blender, no render. All performance claims are the engine's own text or my extrapolation.
- I **did not read** `.claude/skills/*/SKILL.md` (4 skills), `bounce/moves/*.py` and `bounce/camera/shots.py` beyond their function lists and docstrings, most of `sets.py` and `sets_school.py` (read only the helper signatures and the `north_pole` set), `bounce/core/anim.py` beyond its header, `blender/props.py`, `blender/rbx_import.py`, `tools/classic_cast.py`, `find_models.py`, `make_cast.py`, `build_avatar.py` beyond the top and the user-copy part, `bounce/tools/grade.py`, `dub.py`, `foley.py` beyond the docstring, `compare.py`, `plot_curves.py`, `thumb*.py`. `BOUNCE_ANIMATION_GUIDE.md` (45 KB) and `STYLE.md` I only skimmed by headings.
- I did not verify that the plan's verbs list in my section 2.4 is complete (I extracted it from the docstring, `STORY_PIPELINE.md` and the dispatch grep, not by reading every branch).
- I did not check whether the `confused` face or an unknown face name falls back safely, nor `open_door`.
- I did not verify that Roblox Studio's install folder contains the compositing meshes the avatar builder needs.
- I did not check the Roblox terms of use for bundled catalogue assets, ElevenLabs terms, or any web source: **no web search was used**; everything here is from the files on disk.
- I did a quick text search of the Python code for outbound hosts and for `eval`, `exec`, `os.system`, `shell=True`, `base64` (none found except benign `winget`/`pip` strings); I did **not** audit binary assets (`.npz` models, PNG, WAV) or the 848 files in full, so this is not a security clearance.
- I looked at 5 frames of `examples/demo/demo_preview.mp4` (the look is the Roblox style the shareholder wants: textured streets, lockers, bloom, soft shadows, one-word captions) and the 33-character lineup picture. I did not watch motion or hear audio.
