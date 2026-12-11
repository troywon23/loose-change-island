# Town Story Engine: things it does by itself (audit of defaults), 11 December 2026

## Why this exists

The owner found two faults in the first clip that no checker had caught. Both were things the engine does on its own that the plan never asked for: a "ding" on every floating sign, and a full sit-down animation every time a "sit" verb runs. This audit looks for every other default of that kind, so we can check for them before a viewer does.

## How far to trust this

- **Method.** I read the engine source (Python only). I did not run the engine, Blender, or any of its code. File and line numbers refer to the engine's own folder layout (for example `bounce/tools/plan_story.py:804`) and were taken from the copy on this machine on 11 December 2026. The second reader recorded the version: commit 709befb, dated 27 November 2026.
- **Second reading (same day).** A second reader who did not write this audit opened every cited file and line and gave each of the 25 rows a status. Result: 16 confirmed, 8 corrected, 1 unsupported. The corrected rows are 5, 8, 10, 12, 13, 17, 19 and 24. The second reader also added rows 26 to 33 for defaults the first pass missed. Nobody has read those added rows a second time.
- **The correction that matters most.** Row 13 named `face` on the verb as the switch for every built-in face. For `shock`, `jump`, `hop`, `pop`, `get_up` and `sleep` the plan's `face` field is not read at all. For `fall` and `drop` it is read, but the face it sets lasts one frame, because the fall move sets its own faces straight after.
- **One read-only cross-check (first reader).** I counted sound names in the `sfx.json` from an earlier 5-beat smoke render. It matched what the source says: `whoosh` twice for two changes of place, and four `hit_soft_light` for two falls (two leg flops each). Its `amb.json` was empty, which matches ambience being off by default. I read only counts and names from it.
- **A second read-only cross-check (second reader).** The same smoke render keeps one `bake.json` per beat (`segs/<n>/bake.json` in the clip folder). It is text. It lists, for every frame, each person's face, whether they are visible, the camera, and the number of the current shot; and for the beat, every move event and every effect. I read face names, counts and camera numbers from it. Where it settled a row, the row says "seen in the baked data". This file is how a checker who cannot play video can still read motion.
- **Estimates.** "How often" figures are my arithmetic for an 84-beat, 157-second clip with about 70 signs and a dozen changes of place. I have not counted anything in the real plan. The second reader did not open the real plan either. Where a number depends on geometry or on what the plan contains, I say so.
- **Statuses.** "confirmed" means the second reader read the lines and they say exactly this. "corrected" means it is there but the row had something wrong, and the row is now fixed. "unsupported" means it could not be shown from reading. A switch described as "inferred" was worked out from the code and not tried.
- **Story privacy.** This file says nothing about any story.

## The rows, most likely to be noticed and most repeated first

| # | What the engine does by itself | Kind | Known? | Plan field that changes it | Can plan.json predict it? | Second reader |
|---|---|---|---|---|---|---|
| 1 | A "ding" at the show time of every sign | sound | KNOWN | `signs[].sfx` (a name; the gain cannot be set) | yes | confirmed |
| 2 | The whole sit-down at every "sit" verb | motion | KNOWN | none found | yes | confirmed |
| 3 | A footstep sound on every foot contact, extras included | sound | | none found | cast steps roughly; extras only after render | confirmed |
| 4 | A synthetic music bed under the whole clip | sound | | none in plan.json | no (always there) | confirmed |
| 5 | A fall plays about five sounds and a burst of lines | sound, other | | `gain` on a `fall` sets its thud only; the rest none found | yes | corrected |
| 6 | Every spoken word burned in as a one-word popping caption | caption | | none in plan.json | yes (word count) | confirmed |
| 7 | No state carries from beat to beat; every beat starts everyone standing at `place` with their own face | other | | none found | yes | confirmed |
| 8 | Every shot slowly pushes in for as long as it lasts | camera | | `shots[].move: "hold"` | yes | corrected (line numbers) |
| 9 | Beats with no `shots` get automatic cuts, kicks and punches | camera | | any entry in `shots` | yes | confirmed |
| 10 | Background extras walk, stand about and gesture on sets that have lanes | motion, sound | | `life: [0, 0]` | yes | corrected |
| 11 | A whoosh at every change of place | sound | | none found | yes | confirmed |
| 12 | Other verbs that play their own fixed sound | sound | | mostly none found | yes | corrected |
| 13 | Verbs set faces on their own (a fall shows scream, then pain) | face | | `face` on `wave`, `hug`, `high_five`, `photo`, `selfie` only; see the detail | yes | corrected |
| 14 | Every walk turns to its heading first and ends with a stop pose | motion | | `stop: false` for the stop only | yes | confirmed |
| 15 | Hands get a default item (phone, cookie, marker, camera) | other | | `item` on the verb | yes | confirmed |
| 16 | A plain `pose` relaxes to neutral after 1.6 seconds | motion | | `keep: true` or `hold: seconds` | yes | confirmed |
| 17 | `sink` grows a belly; `selfie` sinks a notch; `photo` raises a sunk target | motion | | top-level `belly: false`; `sink: 0`; `lift` | yes | corrected |
| 18 | Constant small sway on everyone; no blinking found | motion, face | | none found | no | confirmed |
| 19 | A colour grade on every frame, plus a default look per set | other | | `look` on the beat (grade is a command-line option) | partly | corrected (source of the looks) |
| 20 | Sound effects are not ducked; the mix is compressed and normalised | sound | | none found | no | confirmed |
| 21 | An unknown sound name is skipped without any message | sound | | n/a | yes | confirmed |
| 22 | An unknown set name falls back to "baseplate" | other | | n/a | yes | confirmed |
| 23 | `stand` on someone already standing | motion | | none found | yes | unsupported |
| 24 | Ambience beds exist but are switched off by default | sound | | none in plan.json | no | corrected (wording) |
| 25 | Anything added at the start or end of a clip | other | | n/a | n/a | confirmed (nothing found) |
| 26 | A sign pops in with a bounce, stays where the person stood, faces one side only, and stays to the end of the beat | motion | | `hide`, `z`, `size`, `color`, `pos`; the pop: none found | yes | added, confirmed |
| 27 | Before a beat's first shot the picture comes from a fixed camera aimed at the middle of the set | camera | | first shot `at: 0` | yes | added, confirmed |
| 28 | The background is blurred more the tighter the shot; no motion blur | camera | | none found | partly | added, confirmed |
| 29 | Moves add dust puffs, impact lines, sparkles and white flashes | other | | `flash: 0` on `selfie` and `photo` (inferred); the rest none found | yes | added, confirmed |
| 30 | A field left out is filled with a fixed value (no `set` means baseplate, `sit` with no `on` means the floor) | other | | the field itself | yes | added, confirmed |
| 31 | A wrong or missing time is replaced silently | other | | n/a | yes | added, confirmed |
| 32 | An unknown face name shows the character's own face, with no message | face | | n/a | yes | added, confirmed |
| 33 | The voice step trims pauses and can speed the voice up | sound | | none in plan.json | no | added, confirmed |

## Details

### 1. Sign ding (KNOWN)
- **What.** Every sign makes a "ding" at its show time, gain 0.5, unless the sign names another sound: `S.effect(show, "sfx", name=sg.get("sfx", "ding"), gain=0.5)`.
- **Where.** `bounce/tools/plan_story.py:804`; the sign itself is built at 792-803.
- **What a viewer notices.** A bell tone each time a sign appears. There is no ding sample in `assets/sfx`, so the mixer uses its own built-in 1760 Hz tone (`audio_tools/mix.py:23`). With 70 signs in a clip that is about 70 dings in 157 seconds.
- **Switch.** The `sfx` field on each sign. A name the mixer does not know is skipped silently (`mix.py:66-69`), so a made-up name should mean silence. That is my reading of the code; I have not run it.
- **Predictable.** Yes: count signs, and the signs with no `sfx`.
- **Status.** Confirmed.
- **Second reader.** Confirmed: the switch exists at line 804. Three things to know about it. The gain of 0.5 is fixed; no sign field sets it. The name must be text: `"sfx": null` would hand the mixer an empty name and it would stop with an error at `mix.py:54` (inferred, not run); an empty string `""` or any name with no sample and no built-in tone is skipped. And because of row 7, a sign that should stay over a head across several beats is a new sign in every beat, so it dings (and pops, row 26) again in each.

### 2. Sit-down at every "sit" (KNOWN)
- **What.** The `sit` verb always plays the full move: a lean with arms reaching, a drop, a head whip and an arm fling, then settles (`bounce/moves/sit.py:319-437`, anticipation at 366-367, head whip at 387, arm fling at 390). It first turns the body to the seat's direction (`sit.py:343`), then a seated sway runs to the end of the beat (`sit.py:539-567`, called from `plan_story.py:630`).
- **Where.** `bounce/tools/plan_story.py:620-631`.
- **What a viewer notices.** A person already seated sits down again at the start of every beat that says "sit". The cause is row 7: each beat starts everyone standing, so the plan must say "sit" again, and the engine plays the whole move again.
- **How often.** Once per `sit` verb. Eleven consecutive beats gave eleven sit-downs.
- **Switch.** None found. I found no way to start a beat already seated (`place` takes a 4th value, but it means "sunk this deep", `plan_story.py:466-470`).
- **Predictable.** Yes: count `sit` verbs and list the people who sit in consecutive beats.
- **Status.** Confirmed.
- **Second reader.** Confirmed, and I looked for a switch too. The handler passes only the seat, the scene and an optional face to the move (`plan_story.py:627`). A time before the beat is clamped to the beat start (`plan_story.py:119`, `122`, `125`), so the move cannot be pushed out of sight. A `sit` with no `on` sits on the floor (`plan_story.py:621`). One untested idea, not a switch: a `pose` verb takes a list of joint angles as well as a pose name (`bounce/moves/act.py:140-148`), so a seated shape could perhaps be keyed directly in two frames. Nobody has tried it, and the staging notes already record that a pose near a sit can drop a person through the floor.

### 3. Footsteps on every foot contact
- **What.** The walk move records a "step" event at every foot contact (`bounce/moves/walk.py:417-419`). The sound step then makes one footstep sample per event, picked by the floor under the feet: grass, concrete, tile, wood or carpet (`bounce/tools/foley.py:62-65`, surfaces in `bounce/core/setinfo.py:94-99`).
- **Level.** Gain is 0.14 for walk and carry, 0.16 stagger, 0.22 run, 0.11 scurry (`foley.py:27`). It is scaled by distance to the camera, `9 / distance` clamped to 0.15-1.0 (`foley.py:44`). Extras are scaled by 0.4 (`foley.py:28`, `58`). Anything under 0.04 is dropped (`foley.py:64`), so an extra's step is only heard within about 12 studs of the camera on a walk.
- **Rate.** One step per 5 frames at 30 fps for walk, so about 6 a second (`walk.py:79`). Run is 3.75 frames per step (about 8 a second); scurry is 2.5 (about 12 a second).
- **What a viewer notices.** A steady patter whenever anyone walks. It is more audible in close-ups, and more again if extras walk near the camera.
- **How often.** About 6 per second of cast walking. The number of steps in a walk is the distance divided by about 2 studs for a walk (`walk.py:390-391`). I have not counted this for the real plan.
- **Switch.** None found. The only handle is not having people walk.
- **Predictable.** The count of cast steps can be estimated from walk distances. Extras' steps and loudness depend on camera distance and show only after a render (`bake.json`).
- **Status.** Confirmed.
- **Second reader.** Confirmed. By the same arithmetic a cast walk is dropped too once the camera is more than about 31 studs away. A hidden person makes no step (`foley.py:39-40`, `56-57`). Seen in the baked data: the extras in the smoke render made 89 step events and none was loud enough to reach `sfx.json`; the 4 steps there are one cast run. So extras' steps are possible but were silent in that clip.

### 4. Music bed
- **What.** If there is no `audio/music.*` file in the clip folder, the mixer builds a synthetic bed (112 bpm marimba plucks, bass and shaker) and lays it under the whole clip (`audio_tools/mix.py:31-43`, chosen at `45-46`). It sits 21 dB under the voice by default (`bounce/tools/story_render.py:36`, `122-123`) and is ducked by up to 45 percent while the voice speaks (`mix.py:92-94`).
- **What a viewer notices.** Continuous background music for all 157 seconds, quieter while someone speaks.
- **Switch.** None in plan.json. The level is a command-line option (`--music-db`); a music file in the clip folder replaces the synthetic bed. A very large dB value should mute it (my inference, not run).
- **Predictable.** No, it is always there. The mixer prints `"music": "synth bed"` when it used the built-in one (`mix.py:98`), so that line is the thing to check.
- **Status.** Confirmed.
- **Second reader.** Confirmed. One limit on the switch: `--music-db` belongs to `story_render.py`. The usual commands `make_video.py preview` and `final` do not pass it (`make_video.py:260`, `263`), so through them the level is always 21 dB under the voice.

### 5. A fall is five sounds and a burst of lines
- **What.** One `fall` verb adds a `thud` at gain 0.8 (`plan_story.py:506-509`). The sound step then adds a `bodyfall` at 0.85 and a `punch_light` at 0.25 on impact (`foley.py:66-71`) and a soft hit at 0.3 for each leg flop, two of them (`foley.py:72-73`, flops at `bounce/moves/fall.py:200`). `drop` adds a louder `thud` at 1.0 plus an impact effect (`plan_story.py:510-516`); `fall_back` adds a `thud` at 0.8, 0.2 s after (`plan_story.py:517-520`). Each fall also draws impact lines and two dust puffs (`fall.py:137-149`, called at 205).
- **What a viewer notices.** A pile of impact sounds on one frame, and a flash of lines. The smoke clip's `sfx.json` shows exactly this: for two falls it had 2 `thud`, 2 `bodyfall`, 2 `punch_light` and 4 soft hits. `get_up` also adds a `cloth` rustle at 0.35 (`foley.py:74-75`, event at `fall.py:448`), and any jump or hop adds cloth on take-off and a step plus soft hit on landing (`foley.py:76-80`).
- **How often.** Once per fall, drop, fall_back, get_up, jump and hop.
- **Switch.** For the `fall` verb's own thud: `gain` on the verb (`plan_story.py:508`); 0 should make it silent (inferred, not run). The thuds of `drop` and `fall_back` are fixed. The body fall, the light punch and the two flops come from the sound step and have no switch.
- **Predictable.** Yes: count those verbs.
- **Status.** Corrected by the second reader. The first pass said "none found, the gains are fixed"; the `fall` thud's gain is a plan field. The impact lines are at `fall.py:137-149`, not 132-149. The gains 0.85, 0.25, 0.3 and 0.35 are before the distance scaling of row 3: in the smoke render the two body falls came out at 0.331 and 0.581. The name `thud` plays a soft-hit sample, not the built-in thud tone (`mix.py:49`).

### 6. One-word captions on every spoken word
- **What.** Every spoken word from `timings.json` is burned in alone, lowercased, with punctuation stripped, at about 61 percent of the frame height, and it pops in from 78 to 100 percent size over 3 frames (`bounce/tools/story_render.py:104-119`; style at `bounce/tools/post.py:44-46`, pop at `151-155`).
- **What a viewer notices.** A caption that changes on each word, with a pop each time. With about 600 words (the house length rule) that is about 600 pops. It sits in the middle of the frame, so it can cross signs and faces. That overlap shows only after a render.
- **Switch.** None in plan.json. A `captions.json` file in the clip folder replaces the words (a dub; `story_render.py:106-110`). I found no off switch.
- **Predictable.** The count, yes (words). The overlap with signs, no.
- **Status.** Confirmed.
- **Second reader.** Confirmed. Each word stays up until the next word starts, so there is a caption on screen through every pause, and the last word stays to the end of the clip (`story_render.py:113-114`). Only punctuation at the two ends of a word is stripped (`story_render.py:115`). A `captions.json` holding empty lists would give no captions at all (`story_render.py:107-119`, `post.py:184-187`); that is inferred, not run, and it is a file in the clip folder, not a plan field.

### 7. Nothing carries from one beat to the next
- **What.** Each beat is built as a fresh scene (`plan_story.py:457`) and rendered as its own segment (`story_render.py:50-62`). Every actor named in the beat is put at `place`, or spaced out in a row facing the camera if the beat gives none (`plan_story.py:462-465`), standing. A seated, held, carried or sunk state exists only if the beat says so again. Only `place`'s 4th value (sunk depth), `bugs` and `flying` can start a beat in a state (`plan_story.py:466-480`).
- **What a viewer notices.** A hard cut at every beat boundary and a reset of posture. This is the root of fault 2.
- **How often.** At every one of the 84 beat starts (83 boundaries).
- **Switch.** None found.
- **Predictable.** Yes: for each person, compare consecutive beats and flag a state that is not restated.
- **Status.** Confirmed.
- **Second reader.** Confirmed. Faces reset as well: a new beat starts each person on the character's own face until a face is set again. Seen in the baked data: a person who ended one beat on "pain" began the next with no face set, and a face set at time 0 was missing from frame 1 of its beat. Held items, signs (rows 1 and 26) and the background extras (row 10) start again too.

### 8. Every shot pushes in
- **What.** A shot defaults to `move: "push"` with `amount` 0.25 (`plan_story.py:881-884`). The camera opens fast and eases out, then keeps drifting in at 0.35 percent per frame for as long as the shot lasts (`bounce/camera/shots.py:68-69` hold the amounts and drifts, applied at `424-450`; described in the `shot` docstring at 473-492).
- **What a viewer notices.** Constant slow zooming, on every shot, with no still frame.
- **Switch.** `move: "hold"` on the shot, which gives zero amount and zero drift (`shots.py:68-69`, `426`). The plan cannot set `drift` itself (`plan_story.py:881-884` does not pass it).
- **Also.** If another person blocks the lens, the engine silently rotates your `az` by up to 135 degrees (`plan_story.py:880-888`). Whether that happens depends on positions, so only a render shows it.
- **Predictable.** The push, yes (shots with no `move`). The azimuth change, no.
- **Status.** Corrected by the second reader, line numbers only. The first pass cited `shots.py:55-57`, which are framing settings; the push and drift values are at 68-69. The facts hold. The drift is per 30-per-second reference frame, so about 11 percent a second. Seen in the baked data: four plan shots with no `move` grew the picture by 20 to 44 percent over 11 to 54 frames.

### 9. Automatic coverage for beats with no `shots`
- **What.** If a beat has no `shots` list, `_auto_shots` plans the cuts (`plan_story.py:897-898`, `927-962`): a cut at least every 2.2 seconds (`939-940`), a size and angle that cycles through a fixed list (`60-61`, `953`), a low wide shot with a camera kick 0.35 s before every fall impact (`930-931`, `946-951`), and a cut with a "punch" zoom at each entry in the `reactions` list (`932-934`, `960-962`).
- **The `reactions` list.** Verbs that append to it are `pose`, `shock`, `sit`, `eat`, `give`, `selfie`, `photo`, `sink` with `slam`, `pop`, `turkey`, `unturkey`, `bug`, `cure`, `hug`, `high_five`, `scoop`. Its only use is the automatic camera above (`plan_story.py:898`); with a `shots` list it is ignored.
- **What a viewer notices.** Many fast cuts, a jolt on every reaction, a shake on every fall.
- **How often.** If no beat had `shots`, at least about 70 cuts in 157 seconds from the 2.2 s rule alone.
- **Switch.** Any non-empty `shots` list turns the whole thing off for that beat (`plan_story.py:852`).
- **Predictable.** Yes: count beats without `shots`.
- **Status.** Confirmed.
- **Second reader.** Confirmed. Also: the very first automatic shot of the clip pushes in harder, 0.45 against 0.25 (`plan_story.py:957-959`). The kick knocks the camera back about 20 percent and leaves it tilted 4 degrees for the rest of the shot (`shots.py:83`, `646-686`); seen in the baked data, where the automatic fall shot ended rolled 4 degrees.

### 10. Background extras
- **What.** `life` defaults to `[4, 2]` (four walkers, two standing groups) whenever the set has walking lanes, else `[0, 0]` (`plan_story.py:836`). Lane sets are `baseplate`, `driveway`, `school_front`, `school_hall`, `cafeteria` and `park` (`bounce/core/setinfo.py:20-64`), plus `maze_gate`, `north_pole` and `playground` among the saved sets (`bounce/render/setlib/*.json`). Standing groups need spots, so a set with no spots (such as `baseplate`) gets walkers only. The extras are seeded from the beat number, so each beat has different people (`plan_story.py:843-845`). About half the walkers and every standing extra get a random face (`bounce/moves/crowd.py:67-68`, `94`). Standing extras also look around, nod, and strike a shrug, hands-on-hips or arms-crossed pose at random every second or two (`crowd.py:84-93`).
- **What a viewer notices.** Strangers walking behind the action, who change at every cut, and who make footsteps (row 3). They never look like a cast member (`plan_story.py:841`).
- **How often.** Up to 4 walkers per beat, so up to about 336 background walkers in an 84-beat clip if every beat is on a lane set. I have not counted real sets.
- **Switch.** `life: [0, 0]` on the beat.
- **Predictable.** Yes: the set name and the absence of `life`.
- **Status.** Corrected by the second reader. The switch is real (`plan_story.py:836-837`). The face lines were cited as `crowd.py:79, 92`; they are 67-68 and 94, and only about half the walkers get one. Two things were missing: the random gestures above, and that an extra who comes close to the lens is hidden for the whole of that shot, so an extra can be there in one shot of a beat and gone in the next (`bounce/core/anim.py:729-760`). Seen in the baked data: one beat showed three extras in one shot and two in the other. A beat with no `set` is on the baseplate (row 30), which has lanes, so it gets four walkers.

### 11. Whoosh at a change of place
- **What.** A `whoosh` at gain 0.2 at the start of any beat whose place differs from the previous beat's. A set and its "_night" twin count as the same place (`foley.py:81-82`, `91-92`; the previous set is passed at `story_render.py:86`). Nothing at the first beat.
- **How often.** Once per change: about 12 in this clip.
- **Switch.** None found. The `set` field decides it.
- **Predictable.** Yes. The smoke clip had two changes and two whooshes.
- **Status.** Confirmed.
- **Second reader.** Confirmed. A sign shown from the first word of such a beat puts its ding on the same instant as the whoosh.

### 12. Other verbs with a fixed built-in sound
All of these are written into `plan_story.py`. None has a plan field to silence it, except where noted.

| Verb | Sound (gain) | Line |
|---|---|---|
| `slide` | whoosh (0.5) | 523 |
| any walk verb with `plow` | whoosh (0.35) | 505 |
| `help_up` | boing (0.4), plus the helped person's get-up rustle | 533, 531 |
| `sink` | soft hit (0.4), or thud (0.9) with `slam` | 574, 579 |
| `pop` | boing (0.6), plus a hop's rustle, step and soft hit | 585, 582 |
| `turkey` | ui_pop (0.6) and sparkle (0.4) | 562, 563 |
| `unturkey` | sparkle (0.6) | 568 |
| `selfie` | ui_toggle (0.6), soft hit (0.3) | 601, 604 |
| `photo` | ui_toggle (0.7), rise (0.4) with a `target` | 611, 616 |
| `bug` | named by `sfx` on the verb, default soft hit (0.5); boing or whoosh (0.6) at stages 2 and 3 | 683, 685 |
| `cure` | sparkle (0.7) | 694 |
| `hug` | soft hit (0.35) | 707 |
| `high_five` | punch_light (0.8) | 719 |
| `draw` | ui_pop (0.3) | 733 |
| `scoop` | whoosh (0.4) | 743 |
| `fly` | whoosh (0.5) | 747 |
| `vanish` | ui_pop (0.5) | 755 |
| `bus` on a beat | bus_pass (0.45) | 192 |
| `sfx` verb with no `gain` | the named sound at 0.8 | 488 |

- **Silent verbs.** `sit`, `stand`, `turn`, `give`, `eat`, `lie`, `point`, `wave`, `nod`, `look` make no sound of their own. `sit` emits no sound event (no `event(` call in `sit.py`), so the "cloth" rustle on a sit event at `foley.py:74-75` is not reached by the plan's `sit` verb. The plan never calls `collapse_sit`, `hit_react` or `death_drop` (no match in `plan_story.py`).
- **Switch.** `selfie`'s second sound goes with `sink: 0`; `bug` can be renamed with `sfx` (stage 1 only); the `sfx` verb takes `gain`; nothing else found.
- **Predictable.** Yes: count the verbs.
- **Status.** Corrected by the second reader. Every line in the first table was right. Missing were: the second sound on `turkey` (sparkle at 0.4), the hop sounds that `pop` brings with it (`bounce/moves/jump.py:350-351` through `foley.py:76-80`), the get-up rustle inside `help_up` (`fall.py:448`), and the default gain of 0.8 on the plain `sfx` verb. The `plow` whoosh applies to `walk`, `run`, `scurry` and `carry` alike.

### 13. Verbs set a face by themselves
- **What a fall does.** `fall` and `drop` set the "love" face by default (`plan_story.py:507`, `513`), but only one thirtieth of a second before the fall move starts (`plan_story.py:130-135`). The fall move then sets "scream" at its own start and "pain" three frames after impact (`fall.py:161`, `201`). A fall onto the back (`fall_back`, or `fall` with `direction: -1`) sets "shock" and then "dizzy" instead. `get_up` shows "pain" then "neutral" (`fall.py:425-433`, `421`).
- **What the other verbs do.** `wave` defaults to "happy" (`549`), `hug` to "happy" (`704`), `high_five` to "happy" (`715`), `photo` to "happy" (`608`), `selfie` to "smug" (`598`), and `shock` to "shock" (`bounce/moves/act.py:323`). `jump` sets "angry" in the crouch and "joy" in the air (`bounce/moves/jump.py:74-75`, `240`, `255`); `hop` and `pop` set "joy" (`jump.py:84`, `344`). `sleep` sets "sleep" (`plan_story.py:640`). The face then stays until another is set or the beat ends.
- **What a viewer notices.** On a fall: at most one frame of heart eyes, about a quarter of a second of scream, then the pain face for the rest of the beat. On a jump: an angry face, then a joyful one, whatever the scene.
- **How often.** Per use of those verbs.
- **Switch.** `face` on the verb works for `wave`, `hug`, `high_five`, `photo` and `selfie`. On `fall` and `drop` it only replaces the one-frame heart face; `"face": null` should remove that frame (inferred, not run). On `shock`, `jump`, `hop`, `pop`, `get_up` and `sleep` the plan's `face` field is not read at all (for example `plan_story.py:546`). The only handle on those is a separate `face` verb timed a little after the built-in one. Two faces set at exactly the same time are ordered by name, not by which the plan wrote last (`bounce/core/anim.py:226-228`), so give the later one a small offset (inferred, not run).
- **Predictable.** Yes: count the verbs, and for each fall the time of its impact.
- **Status.** Corrected by the second reader. The first pass said a heart-eyed face shows "for the half-second before someone trips" and that the fall switches to "pain and later dizzy". Seen in the baked data, in both falls of the smoke render: "love" on exactly one frame, "scream" on the next six or seven, then "pain" to the end of the beat. "dizzy" belongs to falls onto the back only. The first pass also gave `face` on the verb as the switch for all of these, which is wrong for `shock` and the others listed above; and it missed the `jump`, `hop`, `pop` and `sleep` faces. The staging notes say a fall with no `face` "shows love" and advise giving the fall a face; by this reading that advice changes one frame only. Someone who can look at frames should check a fall and settle it.

### 14. Walk: turn first, stop pose last
- **What.** A `walk` first turns to its heading if it is more than 10 degrees off, with a rise and a quick whip (`bounce/moves/walk.py:380-387`), and ends with a weight-forward stop, a head nod and arm swing (`walk.py:248-274`, `473`). A standalone `turn` verb does a crouch, a spin, an arm fling and a head tilt (`walk.py:195-237`). `run` does not stop by default (`plan_story.py:494`).
- **How often.** Once per walk, scurry or carry; once per `turn`. Also `sit` turns to the seat first (`sit.py:343`) and `give` and `hug` make both people turn to face each other (`use.py:121-122`; `plan_story.py:703`).
- **Switch.** `stop: false` removes the stop pose only. The turn has none found.
- **Predictable.** Yes: count walk, turn, give and hug verbs.
- **Status.** Confirmed.
- **Second reader.** Confirmed, with small additions. A `turn` of less than 2 degrees does nothing (`walk.py:211-212`), and a walk shorter than a tenth of a stud is skipped (`walk.py:378-379`). A `scurry`, or a `run` told to stop, ends with a dust puff (`walk.py:471-472`). `high_five` and `draw` on a person also turn people to face each other (`plan_story.py:714`, `727`). A `turn` with no `yaw` turns to face the camera side (row 30).

### 15. Default items in hands
- **What.** `hold` with no `item` holds a "phone" (`plan_story.py:590`). `give` with no `item` hands over a "cookie" (`674-675`). `draw` defaults to a "marker" (`724`), `photo` to a "camera" (`609`), and `selfie` always uses a phone (`599`).
- **Switch.** `item` on the verb.
- **Predictable.** Yes.
- **Status.** Confirmed.
- **Second reader.** Confirmed; `selfie` has no item field. Also: holding anything other than a phone or camera raises the right arm straight out in front for as long as it is held, unless the verb says `arm: "down"` (`plan_story.py:592-595`).

### 16. A plain `pose` relaxes by itself
- **What.** After a `pose` verb, arms and body go back to "neutral" after 1.6 seconds unless something else moves them first (`plan_story.py:775-785`). It applies to `pose` only.
- **What a viewer notices.** A held gesture drops after 1.6 s, which can look like a twitch.
- **Switch.** `keep: true`, or `hold: <seconds>` on the verb.
- **Predictable.** Yes.
- **Status.** Confirmed.
- **Second reader.** Confirmed. It only happens when there are at least 0.3 s before that person's next upper-body verb and 0.4 s before the beat ends (`plan_story.py:782-784`).

### 17. Sinking grows a belly; selfie and photo move the body
- **What.** `sink` also grows a belly in proportion to the depth (`plan_story.py:416-417`, `431-432`); `belly: false` at the top of the plan stops it (`453`). `selfie` sinks the person a notch of 0.3 studs unless `sink` is 0 (`602-603`). `photo` raises a named `target` by 0.4 studs, but only a target who is already sunk; it never lifts anyone above the floor (`612-614`).
- **Predictable.** Yes.
- **Status.** Corrected by the second reader. The first pass said `photo` "lifts the target by 0.4 studs". The line takes the larger of zero and the depth less the lift, so a person standing on the floor does not move. The sparkle and the "rise" sound still play for any named target (`615-616`). The amount is the `lift` field. `belly: false` is a field of the whole plan, not of a beat or a verb.

### 18. Constant sway; no blinking found
- **What.** Every actor with no action gets a small continuous drift of about 1.5 degrees on torso, head and arms (`plan_story.py:770-774`; `sit.py:572-610`, `use.py:17-41`). Seated people drift slightly sideways too (`sit.py:593`).
- **Blinking.** Not found. A search for "blink" across the engine's Python and Markdown found nothing. The face is a still picture swapped by name, or the avatar's own face when no face is set (`bounce/render/blender_render.py:597-600`).
- **What a viewer notices.** Slight lifelike drift, and faces that never blink. I have not seen a render.
- **Switch.** None found.
- **Predictable.** No; it is always on.
- **Status.** Confirmed for the sway; "not found" for blinking.
- **Second reader.** Confirmed; I repeated the search for "blink" and found nothing. The sideways drift applies to a seated pose held by the `alive` verb; a person who used `sit` gets the larger seated sway of row 2 instead.

### 19. Colour grade and set looks
- **What.** A "vivid" grade is applied to every frame (`story_render.py:35`, `94-96`, preset at `bounce/tools/grade.py:22`). Each set has its own default look, such as "day", "hall", "hall_night". The renderer takes it from `bounce/render/sets.py:94-105`: a fixed table for the built-in sets, the saved set's own file for the others, and otherwise "day", or "night" if the set name ends in "night". A beat's `look` overrides it (`plan_story.py:458-459`).
- **Switch.** The grade is a command-line option, not a plan field. Look is the beat's `look`.
- **Predictable.** The look, partly from set names. The grade, no.
- **Status.** Corrected by the second reader. The first pass cited `setinfo.py:20-64` for the default looks. That table carries the same names, but the renderer does not read it; it reads `sets.py`. The grade option is not passed by `make_video.py`, so through the usual commands the grade is always "vivid".

### 20. Mix: effects are not ducked; compressed and normalised
- **What.** Only the music is ducked under the voice (`mix.py:92-94`). Effects are scaled so a gain of 1.0 peaks about 5 dB over the voice (`mix.py:61`), then the whole mix goes through a compressor and loudness normalisation to -14 LUFS with a -1 dB peak ceiling (`mix.py:97`).
- **What a viewer notices.** Effects can sit on top of speech. Normalisation lifts the whole mix if the clip is quiet.
- **Switch.** None found.
- **Predictable.** No. The mixer's printed summary has `voice_rms_db`, `sfx_rms_db`, `bed_rms_db` and `sfx_events` (`mix.py:98`).
- **Status.** Confirmed.
- **Second reader.** Confirmed. The "5 dB over the voice" figure is exact for the built-in tones, which are levelled first (`mix.py:67`); a sample from `assets/sfx` keeps whatever level its file has. The printed summary also has `amb_rms_db` and `music`.

### 21. Unknown sound names vanish silently
- **What.** The mixer looks in `assets/sfx` first, then in 10 built-in tones (whoosh, pop, sparkle, ding, boing, thud, sad, rise, fall, tick). If neither has the name, the event is skipped with no message (`mix.py:49-59`, `66-69`). A few names are aliased (`thud` plays `hit_soft`, `mix.py:49`).
- **Switch.** n/a.
- **Predictable.** Yes: compare every `sfx` name in the plan with the two lists.
- **Status.** Confirmed.
- **Second reader.** Confirmed. `assets/sfx` holds 36 sample names in this copy. There is no sample for ding, sparkle, boing or rise, so those four always play the built-in tone.

### 22. Unknown set names fall back to baseplate
- **What.** The set lookup for sound, steps, ambience and extras falls back to the name before the last underscore, then to "baseplate" (`setinfo.py:84-88`). A mistyped set therefore gets grass steps and walking extras. The renderer does the same in its own way: a name it does not know is built as the baseplate (`bounce/render/sets.py:1033-1047`).
- **Predictable.** Yes: set names against the set list and `bounce/render/setlib`.
- **Status.** Confirmed.
- **Second reader.** Confirmed, and the part the first pass left unchecked (what the renderer does) is now read and added above. The engine's own `check` command does print "unknown set" (`make_video.py:168-169`); a render does not. A night name with no entry of its own, such as a park at night, borrows the day set's lanes, so it gets the day set's extras.

### 23. `stand` on someone already standing
- **What.** `stand` (`plan_story.py:632-633`) always plays the stand-up move. Because row 7 resets everyone to standing, a `stand` at the top of the next beat after a `sit` acts on a person who is already standing.
- **What a viewer notices.** Not known. The move keys a forward bow of 36 degrees with the arms out in front, an unroll back to upright and a small step back (`sit.py:463-485`). The first pass expected the legs to fold to a sitting angle first (`sit.py:465`). A layer in the same move takes over the leg angles from wherever they start (`sit.py:238-276`, used at `501`), so on a standing person the legs may not fold at all. Nobody has seen it.
- **Switch.** None found.
- **Status.** Unsupported (inferred from reading, not run). The second reader could not settle it by reading either, and thinks the "legs fold" part is probably wrong. Look at the first frames of one such beat before acting on this row.

### 24. Ambience is off by default
- **What.** Ambience beds are defined for the nine built-in sets (`setinfo.py:20-64`, 26 to 34 dB under the voice); the ten saved sets have none. `story_render.py` only uses them with `--ambience` (`story_render.py:33`, `88-89`). A comment there says the engine's own user heard them as hiss. The smoke clip's `amb.json` was empty.
- **Switch.** Command-line only.
- **Predictable.** No. Check that `amb.json` is empty.
- **Status.** Corrected by the second reader, wording only. The first pass said "every set" and "the owner heard them as hiss". The comment in the engine is about the engine author's user, not our owner. `make_video.py` never passes `--ambience`, so through the usual commands ambience is always off.

### 25. Anything added at the start or end of a clip
- **Not found.** I searched `bounce/run.py`, `bounce/tools/story_render.py` and `make_video.py` for intro, outro, title, logo, watermark and fade, and found nothing that adds a card. What I did find: the first beat starts at 0 and the last ends at the voice length (`plan_story.py:103-104`), a 0.05 s fade-out on the audio (`mix.py:95`), and the video is cut to the shorter of picture and sound (`story_render.py:128-129`). Other files in the engine (the avatar and rendering code) I did not search for this.
- **Second reader.** Confirmed. I repeated the search across all of the engine's Python except the avatar import tools, and found only short audio fades and animation fades. See row 27 for what the first frames can show.

### 26. Signs: pop-in, fixed place, one facing (added by the second reader)
- **What.** A sign grows from a fifth of its size to 1.2 times and back to full size in the first 0.22 s after its show time (`bounce/render/sets.py:1234-1237`). This happens even when the sign is there from the first frame of the beat. A sign `over` a person is put where that person stands at the show time and does not follow them afterwards (`plan_story.py:794-796`; the sign has no path). It always faces the set's default camera side (`sets.py:1218`, `1233`). With no `hide` it stays to the end of the beat. It hangs 6.4 studs up over a person and has a yellow rim unless told otherwise (`plan_story.py:796`, `802`).
- **What a viewer notices.** A bounce on every sign. With row 7, a number that should simply stay over a head bounces in again at the start of every beat, at the same instant as its ding. A sign over someone who then walks is left behind. From a side angle a sign is seen edge-on.
- **How often.** Once per sign: about 70 on the first clip, by the first reader's count.
- **Switch.** `hide`, `z`, `size`, `color` and `pos` exist on a sign. For the pop-in: none found.
- **Predictable.** Yes: count signs; list signs shown from a beat's first word in consecutive beats; list signs over a person who has a walk verb in the same beat.
- **Status.** Confirmed by reading. No sign was in the smoke render, so this is not seen in data.

### 27. Before the first shot, a fixed camera (added by the second reader)
- **What.** Each beat has a built-in camera 14 studs from the middle of the set, looking at a point 3 studs up, not at anyone (`bounce/core/anim.py:526`, `606`). A shot only takes over at its own time (`anim.py:617-622`). A shot time under 0.06 s is moved to the beat start (`plan_story.py:874-875`); anything later leaves the opening frames on the fixed camera.
- **A trap in the first beat.** Beat 0 starts at time 0 of the clip, but `"w0"` there means the moment the first word starts (`plan_story.py:103`, `116-125`). If the voice opens with more than 0.06 s of silence, a first shot written as `"at": "w0"` leaves the very first frames of the clip on the fixed camera. This is inferred from the code and not seen; the smoke clip's voice starts at 0.
- **What a viewer notices.** The first frames of a beat show the middle of the set from a distance, then a cut.
- **Switch.** Give every beat a first shot with `"at": 0`.
- **Predictable.** Yes: for each beat, the `at` of its first shot.
- **Status.** Confirmed by reading. The staging notes already carry the rule that a beat's first shot is at 0.

### 28. Background blur by shot size; no motion blur (added by the second reader)
- **What.** The renderer blurs the background by itself: little or none on a wide shot, more as the shot gets tighter, up to 4 to 10 pixels at preview size depending on the look (`bounce/render/blender_render.py:519-548`; the tables are per look in `bounce/render/sets.py:41-93`). It is on unless a fixed value is passed, and nothing passes one (`bounce/run.py:58`, `84`). Motion blur is switched off (`run.py:57`).
- **What a viewer notices.** Soft backgrounds behind close faces; sharp, slightly stuttering fast moves. I have not seen a render.
- **Switch.** None found in the plan. A beat's `look` picks which look's table is used, and the "aerial" look has no blur; that is a side effect, not a switch.
- **Predictable.** Partly: tighter shots blur more.
- **Status.** Confirmed by reading.

### 29. Dust, impact lines, sparkles and flashes (added by the second reader)
- **What.** Several moves draw their own effects. A landing from a `jump` or `hop` gives a dust puff (`bounce/moves/jump.py:317-319`, `362-364`). A stopping `scurry` or `run` gives one (`walk.py:471-472`). A fall gives impact lines and two puffs (`fall.py:137-149`). `sink` with `slam` gives a dust ring and a ground impact (`plan_story.py:575-576`). `pop` gives dust and a sparkle (`584`, `586`). `turkey`, `unturkey`, `vanish`, `cure`, `high_five`, `bug` at stages 2 and 3, and `photo` with a target give sparkles. `selfie` and `photo` wash the whole frame toward white, about half strength, fading within 5 or 6 frames (`600`, `610`).
- **What a viewer notices.** Small bursts on the floor, stars, and a white flash.
- **Switch.** `flash: 0` on `selfie` or `photo` should remove the flash (inferred from `bounce/tools/post.py:165-179`, not run). The rest: none found.
- **Predictable.** Yes: count the verbs.
- **Status.** Confirmed for the calls. Seen in the baked data for falls: each had one impact and two dust effects. I did not read how each effect is drawn.

### 30. Fields left out are filled in (added by the second reader)
- **What.** A beat with no `set` is on "baseplate" (`plan_story.py:109`, `457`), which has lanes and so brings four walkers (row 10). A `sit` with no `on` sits on the floor (`621`). A `turn` with no `yaw` turns to yaw 0, the camera side (`555`). A `point` with no `xy` points at the spot 8 studs from the middle of the set on the camera side (`551`). A verb with no `at` happens at the beat start (`486`). A `hug` with no `until` lasts 1.6 s, then the arms drop (`699`, `705-706`); a `draw` lasts 1.2 s (`723`). A `drop` falls from 8 studs over 0.7 s (`511-512`); a `slide` goes 6 studs (`522`); `fly` rises 5 studs (`746`); `sink` goes down 0.3 studs (`571`). A person with no `place` is stood in a row with the others, 3.5 studs apart, facing the camera side (`463-464`). A shot with no `on` frames everyone in the beat (`873`); its size is "medium", its height "chest", its angle 0 (`879-882`).
- **What a viewer notices.** A person on the floor instead of a chair; strangers in a beat that forgot its set; a gesture that ends early.
- **Switch.** Write the field.
- **Predictable.** Yes: list each verb and beat with the field missing.
- **Status.** Confirmed by reading.

### 31. Wrong or missing times are replaced silently (added by the second reader)
- **What.** An `at` the engine cannot read becomes the beat start (`plan_story.py:120-122`). A word number past the end of the beat becomes its last word (`123`). A time before the beat start becomes the beat start (`119`, `125`). A plan word that is not found in the timings takes a nearby word's time (`94-100`). With no `timings.json` at all, every word is timed at 2.6 words a second (`85-88`). None of these prints anything.
- **What a viewer notices.** An action or a sign on the wrong word.
- **Switch.** n/a.
- **Predictable.** Yes: check every `at` against the beat's word count, and the plan's words against the timings.
- **Status.** Confirmed by reading. The staging notes already list these.

### 32. An unknown face name shows the character's own face (added by the second reader)
- **What.** A face is a picture file looked up by name. If there is no file of that name, the renderer keeps the character's own face and says nothing (`bounce/render/blender_render.py:410-414`, `597-600`). This copy has 24 face names: angry, blank, blushing, cry, dizzy, evil, furious, grin, happy, joy, love, neutral, pain, sad, scream, shock, sleep, smug, sob, sus, talk, teary, terror, worried.
- **What a viewer notices.** The wrong expression, or a default face with no eyes on some characters.
- **How often.** Per unknown name. The engine's own demo plan uses one face name that has no file.
- **Switch.** n/a.
- **Predictable.** Yes: every face name in the plan against the list.
- **Status.** Confirmed by reading. The staging notes already list this.

### 33. The voice step changes the voice (added by the second reader)
- **What.** `make_video.py voice` trims silence at both ends, caps every pause at 0.22 s, and speeds the voice up, by at most a quarter, whenever it is longer than `--target`, which defaults to 89 seconds (`make_video.py:238`, `84-85`; `bounce/tools/vo_prep.py:21-22`, `44-51`; `audio_tools/narrate.py:69-71`). With no recording in the clip folder it makes a voice of its own (`make_video.py:81-83`).
- **What a viewer notices.** A faster, tighter voice than the one recorded.
- **Switch.** None in plan.json. `--target` on the command line; a target above the real length leaves the speed alone.
- **Predictable.** No. The step prints the raw length, the tidied length, the speed and the final length; a speed of 1.000 is the thing to check.
- **Status.** Confirmed for the lines cited. The staging notes already list this. I did not read the rest of the voice tools.

## What to check on every clip because of this

Plan checks (these can be counted from plan.json and timings.json before any render):

1. Count signs and signs with no `sfx` field. Every one will ding. Name a quiet or deliberate sound only where the story needs it. The name must be text, never `null`.
2. List every person who has a `sit` verb in more than one consecutive beat. Each one re-sits. Treat any person who sits twice in a row as a fault. List every `sit` with no `on` (it sits on the floor).
3. List each `stand` that follows a `sit` in an earlier beat (row 23).
4. Count beats with no `shots`. Each gets automatic cuts, kicks and punches. Aim for none. Check that every beat's first shot is at `"at": 0`, and that beat 0 does not use `"w0"` for it (row 27).
5. Count shots with no `move`. Each pushes in forever. Set `move: "hold"` on most.
6. Count `fall`, `drop` and `fall_back` verbs. Each shows scream then pain (or shock then dizzy) whatever `face` it carries. Where that is unwanted, the plan needs a separate `face` verb timed after the impact. Count `jump`, `hop`, `pop` and `shock` verbs too (row 13).
7. Count changes of `set` (whooshes), and walk, scurry, run and carry verbs (footsteps).
8. List beats on lane sets with no `life` field (extras and their footsteps). Set `life: [0, 0]` where they do not belong. List beats with no `set` (row 30).
9. Count `hold` or `give` verbs with no `item` (phone, cookie), and plain `pose` verbs with no `keep` (they relax after 1.6 s).
10. Compare every `sfx` name with the available sounds, and every face name with the 24 known faces. Flag unknown names (a silent sound, a default face) and unknown set names.
11. Count the verbs in row 12 so the fixed sounds are known in advance.
12. For signs: list signs that show from a beat's first word in two or more beats in a row (each one bounces in and dings again), and signs over a person who walks in that beat (row 26).

Render checks (an agent can read these as text, not by listening):

13. Print the clip's `sfx.json` summary: count per sound name, events per 10 seconds, and any second with more than 3 events. Compare it with the plan counts above.
14. Read the mixer's printed line: `music` should say what we intend, `sfx_events` should match, and `sfx_rms_db` should not be near `voice_rms_db`.
15. Check `amb.json` is empty (unless we asked for ambience).
16. For motion, compare each person's pose and place across beat boundaries (row 7), and look for a sit, a stand or a fall that starts at a beat's first frame.
17. Read each beat's `bake.json` (in `segs/<n>/` of the clip folder). For each person, print the runs of each face by frame: a run of one or two frames is a flash, and a face nobody wrote is a built-in one (row 13). Print the frame where each shot starts and how far the picture has zoomed by the shot's end (row 8). Count the extras and the frames where one is hidden (row 10). List the move events (step, impact, flop, up, takeoff, land) and the effects with their names.
18. Read the voice step's printed line: the speed should be 1.000 (row 33).

## Not checked

- I did not run anything, so every claim is from reading.
- I did not read `bounce/moves/jump.py` beyond its event lines, `bounce/render/sets.py` in full, `blender_render.py` beyond the face lines, `bounce/camera/shots.py` beyond its settings and the shot code, or `bounce/moves/act.py` beyond the poses and shock.
- I did not look at `audio_tools/make_voice.py`, `voice.py`, `narrate.py` or `tts.py`, so anything the voice step adds (leading silence, trimming) is not covered.
- I did not search the whole engine for start-of-clip additions (row 25).
- Whether the saved sets in `bounce/render/setlib` carry sounds or looks beyond the lanes and surface I counted: only the JSON keys for lanes, ambience and surface were read.
- Real counts for the actual 84-beat plan: not made.

Second reader, in addition:

- I ran nothing of the engine either. Every status comes from reading the source at commit 709befb, plus the two read-only looks at the 5-beat smoke render (its `sfx.json` and its five `bake.json` files). That render has no signs, no sit, no jump and no selfie, so rows 1, 2, 26 and the jump faces in row 13 rest on reading alone.
- I did not open the real plan or the real clip. Every "how often" figure for the 84-beat clip is still the first reader's estimate.
- Row 23 is still unsupported.
- These switches and effects are inferred from the code and were not tried: an unknown or empty sign `sfx` name is silent (the staging notes say this one was tried on the render machine); `"sfx": null` on a sign stops the mixer; `gain: 0` on a `fall` silences its thud; `"face": null` on a `fall` removes the one-frame heart face; a later `face` verb overrides a built-in face; `flash: 0` removes a camera flash; an empty `captions.json` removes captions; the beat-0 `"w0"` camera gap (row 27); the seated-pose idea in row 2.
- Not read: `audio_tools/make_voice.py`, `voice.py`, `tts.py` and most of `narrate.py`; `bounce/tools/dub.py`; how effects are drawn in `bounce/render/sets.py`; `sets_school.py`, `proplib.py`, `creatures.py`; the framing code in `shots.py` (lines 352-420) and the follow code; the air poses in `jump.py`; the avatar import tools. A default hiding in those is not in this audit.
- The eight added rows (26 to 33) have had one reader only.
