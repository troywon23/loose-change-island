# Dad's Real Score: what the engine lacks

**Not ready to stage. Added by Tully, late on 10 December.** This clip waits until the shareholder has judged Good Boy. The checker now fails this plan on two beats: 24 (Nora) and 29 (Dad) eat a pizza slice, and a held item floats beside the hand. Both beats must be restaged without eating before this plan is used. Its narration has not been sent to the contractor.

## Read me first, Reel

**What this is.** A first-draft plan for "Dad's Real Score", second pass (10 Dec 2026), after a review. It is a starting point, not a finished staging. Beats are numbered from 0, as the engine numbers them.

**How to set it up on your PC (engine clip name `dadscore`).**

1. In your engine folder: `python make_video.py new dadscore --script <this folder>/script.txt`. This writes the skeleton. It must give 79 beats.
2. Put the shareholder's recording (`dads-real-score.v2.vo_raw.mp3`, sent to you separately; it is not in this repo) at `bounce/clips/dadscore/audio/vo_raw.mp3`. Do this before step 3, so the engine never makes a voice of its own.
3. `python make_video.py voice dadscore --target 175`. The target is above the narration's length, so nothing is sped up. It should print `raw 156.9s  tidy 155.3s  speed 1.000  final 155.3s  words 607  unaligned 3`. Its `bounce/clips/dadscore/timings.json` should match `timings.json` here. If it does not, tell us before you stage: the word cues in the plan depend on it.
4. Copy `plan.json` from this folder over `bounce/clips/dadscore/plan.json`.
5. `python make_video.py check dadscore`. Expect 3 problems (props, see CHECKS.txt) and 7 picture waivers.
6. Render as you normally do.

**What was checked here, and what was not.**

- Checked: the engine's `check`, our plan checker (0 errors), and 18 single stills at 540x960 with 8 samples. The stills for this pass are listed below.
- Not checked: no whole render, no motion, no sound sync, no full-size frames. This machine has no graphics card. Every beat without a still is unseen. Movement between frames (walks, the bus, the dogs, waves) has never been watched.

**Look at these first.**

- **Dining beats 13, 23 to 29 and 48 to 63.** Dad and Nora now stand at the table instead of sitting (see item 8). Stills of 48 and 49 read well. The other 21 are unseen. A blurred dish sits in the bottom quarter of the frame.
- **Beat 33** ("in front of the whole school"): Nora stands with classmates around her. In the still, two classmates show beside her. It reads as "classmates", not quite "the whole school".
- **Beat 30** ("a pencil and two hundred questions"): the paper and the marker are at the bottom of the frame now. Her arms still stand out wide from the floor-sit pose.
- **Beat 70** (Dad's truck rolls past): Dad now waves from the pavement with the bus behind him.
- **Beats 47, 60 and 78**: three of the ten key pictures, restaged this pass. The stills read clearly.
- **Beats 9 and 71** (the dogs) and **beat 8**: changed last pass and never seen since, except 71.

**Stills of this pass** (scratch machine only, not in this repo): beats 30, 33, 47, 48, 49, 60, 64, 70, 78. The reviewer's stills covered 33, 47, 60, 64, 70 and 71 before this pass.

## What changed in this pass, and why

- **70**: Dad added on the pavement at [-5, -3], waving on "truck", with a shot on him from "Dad's". The reviewer put him at [0, -3], but Nora stands at [0, 1.5], right between him and the lens, so he moved left.
- **33**: Nora in the middle facing the lens, five classmates around and behind her, and the teacher at the side. The shot from "name" is on Nora, straight on. The teacher now has a face set from the start.
- **29**: Dad eats a pizza slice (the engine has no peas) and flexes on "called", inside his own shot. The cut to Nora stays on "delicious".
- **30 to 32**: the paper sits past her feet. The last shot of 30 is medium at shoulder height, straight on.
- **60**: one close shot on Dad. No point. Teary face, then happy on "whole".
- **Dining (13, 23 to 29, 48 to 63)**: no `sit` at all. The sit move ends with arms raised 38 degrees after a head whip, and it opened 23 beats in a row. Dad and Nora now stand in the gaps between chairs (x 6 and x -6, y -10). The reviewer suggested standing behind the chairs, but the chair backs stand 4.2 studs high at y -10.85 and would hide the chest, so they stand beside the chairs. The first still showed a table candle in front of Nora's face, so every dining shot now swings toward the middle of the table. Shots are size 0.85 at shoulder height.
- **47**: on "whispered" Hale turns to face the lens, and the close shot is straight on. The reviewer's az 30 put Nora between the lens and Hale (the engine's check found the block). Hale also stops a little short, so he does not touch Nora.
- **78**: one medium shot, with "41" shown over Dad from the start.
- **46**: "200" shows over Nora on "badge".
- **64**: size 0.8 at shoulder height. Nora fills the frame now, but her feet still point at the lens.
- **40**: the facepalm is gone, so Dad's crying face stays clear.
- **12**: the kid with the bike is now `ben`, whose eyes show. The classmate who was `ben` is now `jax`.
- **16**: "TUESDAY" shows over Hale from "Tuesday" to "car".
- **48 to 63**: the `dusk` look for "that night".
- **Street walkers**: off in every beat (`"life": [0, 0]`). The walkers come from the extras pool, and several of them have fringes over their eyes or default faces. If the street looks too empty, add walkers back and check their faces.
- **53**: a new picture waiver. Dad says "we sat side by side", but he is telling the story of his own test long ago, and he stands at the table.

## Things to build

The "Mr. Hale" split: the engine splits each "Mr. Hale" after "Mr.", so **beats 17, 38, 45, 49, 67 and 72** end on "Mr." and the next beat starts on "Hale". Beats 45 and 72 are only "Mr.", about a quarter of a second each.

Each item says what is missing, the beats that need it, and what stands in for it now. Swap in the real thing when it exists. Do not add a name to the plan before the engine knows it: an unknown name fails, or does nothing.

1. **A round number badge on the chest** (190, 38, 41, 200). This is the story's main picture.
   - Beats: 1, 2, 5, 6, 7, 19, 36, 38, 39, 46, 56, 58, 76, 77, 78.
   - Now: a floating number sign over the person's head, shown on the word (`"signs"`). Beats 1, 2 and 76 have a hand-to-chest pose (`cover`) as well. In beat 46 Hale reaches forward (`hold_forward`) and "200" appears over Nora.
   - Wanted: a badge on the chest with plain large digits, set per person per beat. Then drop the floating signs.
2. **A bin lorry (Dad's garbage truck)** that can drive past, stop, and show Dad's hand out of the window.
   - Beats: 8, 16, 70, 71, 74, 77, 78.
   - Now: the school bus (`"bus"`) passes behind on the school street in beats 8, 16, 70, 71 and 74. In 70, 74 and 78 Dad stands on the pavement and waves.
   - Wanted: a lorry that drives on a street with Dad in the cab and his arm out of the window.
3. **A long black car (Mr. Hale's)** that can stop at a corner, roll its window down, and pull up at a driveway.
   - Beats: 16, 17, 18, 20, 68, 70, 72, 73, 75.
   - Now: Hale stands at the kerb in his suit. In 68 he stands on the driveway. In 75 Nora waves at the street, not from a car window.
4. **A hall of desks for the test and the results** (rows of desks, a stage, a big screen).
   - Beats: 0, 30 to 47.
   - Now: the school corridor (`school_hall`). Nora sits on the floor with a sheet of paper (`homework`) and a marker for a pencil. The "whole school" is five named classmates around Nora (beat 33) and five with arms up (beat 40).
   - Wanted: an assembly hall with rows of desks, a stage for Hale (beats 45 to 47), and a big screen.
5. **Wall signs and screens with our words**: Nora's name and "200" on the big screen (33, 36, 38), the letter with a picture of the capital (41, 42), a calendar saying Tuesday (16, 69).
   - Now: floating signs "200" (36, 38, 39, 46), "3 DAYS LATER" (33) and "TUESDAY" (16, 69). The letter is a plain sheet of paper (`homework`).
6. **A street of houses with a corner.** "Our street" is a home street.
   - Beats: 3 to 8, 10, 11, 16 to 21, 70 to 78.
   - Now: the school street (`school_front`). The school sign shows behind people when the camera faces the school.
7. **Dogs that run to a person and can be patted.**
   - Beats: 9, 71.
   - Now: the engine's dog creature (`"turkeys"` with style `dog`). They run, but nobody pats them.
8. **Starting a beat already seated.** Each beat is a fresh scene, and `sit` always plays the whole drop onto the seat, ending with the arms up. A plan cannot start it early.
   - Beats: 13, 23 to 29, 48 to 63 (the dining table), 64 (the bed), 30 to 32 (the floor, where the drop happens on "sat" in 30 and again at the start of 31 and 32).
   - Now: the dining beats stand at the table. The bed and floor beats still drop.
   - Wanted: a way to place someone already seated, with arms down. Then seat Dad on `chair4` and Nora on `chair2` again.
9. **Food and table things**: a plate of peas and a fork (29), full dinner plates (48), a practice book (23 to 28), a newspaper and a mug of tea (13), a pencil (30 to 32), a sandwich on a packed bag (65).
   - Now: cereal bowls for plates, `homework` for the book, the newspaper and the test, a marker for a pencil, a pizza slice for the peas, the `mailbag` for Nora's bag. The sandwich is missing.
10. **An orange work vest for Dad** (15, 39, 40).
    - Now: Dad is `dad_rain`, the yellow raincoat and hat. It reads as work clothes.
11. **Small acts the engine has no verb for**: kneeling (10, 12), a kiss on the head (15: a hug stands in), clapping (40: arms up), a whisper (47: Hale steps in, turns and nods), tapping a badge (58: Dad points at Nora), gripping a hand (61: Nora reaches forward), shaking hands (31: a fast arm loop), a head shake (55, 59, 62: head turns left and right).
12. **Dawn and night light inside.** "Before the sun comes up" (13, 66) and "that night" (48 to 63) use the `dusk` look. 14 is dusk too.

## Cast used (bundled characters, no brand logos)

- Nora: `nora`. Dad: `dad_rain`. Mr. Hale: `principal`. The man with a 190: `mayor`. The delivery driver: `pizza_guy`. The teacher: `teacher`. The kid with the bike: `ben`. Street and hall people: `kai`, `mia`, `jax`, `milo`, `ivy`, `lunchlady`.
- Not used: `doctor_suit`, `fogg`, `remy` (logos). `theo` is no longer used: his fringe covers his eyes.

## The ten pictures that matter most

Spend your looking here first.

1. **Beat 7**: "My dad's badge says 41." Dad's first picture, and the number.
2. **Beat 16**: the black car stops and Dad's truck goes first. The mystery is set up here.
3. **Beat 36**: "Two hundred." Nora's score.
4. **Beat 40**: Dad cries at the back of the hall.
5. **Beat 47**: Hale whispers "Tell your dad I'm sorry." (still taken this pass)
6. **Beat 54**: "I wrote his name on my paper, and mine on his." The turn. Keep it simple and clear.
7. **Beat 60**: "This is my whole life." (still taken this pass)
8. **Beat 63**: "I stayed, so you could go."
9. **Beat 75**: "And this time, so did I." Nora waves.
10. **Beat 78**: "It's the highest score I've ever seen." The last line. (still taken this pass)

## Weak beats in this draft

- **Dining beats**: Dad and Nora stand at a dinner table, which is a little odd for "practised at the dining table" and "sat side by side". It is better than a hop in every beat. Swap back to seats when item 8 exists.
- **Beat 33**: reads as "classmates", not "the whole school". Needs the hall (item 4).
- **Beats 30 to 32**: Nora on the corridor floor, arms out wide from the sit pose. The paper and marker now show.
- **Beat 64**: Nora sits awake on the bed. She is large and her eyes are open, but her feet point at the lens.
- **Beats 9 and 71** (the dogs) and **beat 8** (Dad turns to the lens with the bus behind): changed last pass. 71 was seen by the reviewer and works. 9 and 8 are unseen.
- **Beats 45 and 72** ("Mr.") last a quarter of a second. Each uses the same framing as the beat after it, so the cut should not show.
- **Beats 16, 70, 74**: a yellow school bus stands in for Dad's garbage truck and may confuse viewers.
