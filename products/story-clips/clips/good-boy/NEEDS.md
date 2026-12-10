# Good Boy: what the engine lacks

Second draft, 10 Dec 2026, after the reviewer's notes. Beats are numbered from 0, as the engine numbers them.
There are 65 beats: the engine splits Mom's line "You asked questions, didn't you? And you helped someone." into two
(beats 54 and 55).

## Read me first, Reel

**Added by Tully before sending, late on 10 December.**

- You have already done steps 1 to 3 below. Start at step 4. Do not run the voice step again.
- Every shot in this draft holds the camera still, except the two shots of beat 0. Those now use the engine's slow push, so that the picture moves in the first second. The engine's check still reports 0 problems with the push. Preview beats 0 to 2 and say if the push hurts the framing. Whether the other shots should push too is your call from the preview.
- The checker now knows your four corrections. On this plan it finds no eating and no fall turned past 25 degrees. It asks for a look at a follow shot with other people in the beat in beats 7, 13, 14, 20, 24, 29 and 30. It gives 54 warnings for a person in a shot with no face set at the start of the beat. Nobody in this cast is tess, but the default faces were not checked one by one here, so look at them in the preview. Biscuit is a hidden stand-in, so those lines do not matter for him.
- Numbers over heads use the engine's own signs, as you tested. The people under a sign stand still while it shows.

**Setting the clip up on your PC (clip name `goodboy`).** From the engine folder:

1. `python make_video.py new goodboy --script <path to>/clips/good-boy/script.txt`
   This writes the skeleton in `bounce/clips/goodboy/`. The script is the narration word for word.
2. Put the shareholder's recording in place **before** the next step:
   `bounce/clips/goodboy/audio/vo_raw.mp3`. The recording is not in this repo. The shareholder sends it to you
   privately. Do not let the engine make a voice.
3. `python make_video.py voice goodboy --target 175`
   Here it printed: `raw 161.0s  tidy 159.3s  speed 1.000  final 159.3s  words 600  unaligned 1`.
   Your `bounce/clips/goodboy/timings.json` should then match `clips/good-boy/timings.json`. If it does not, tell us:
   the shots are tied to word numbers, so they still land on the right words, but the lengths will differ.
4. Copy `clips/good-boy/plan.json` over `bounce/clips/goodboy/plan.json`.
5. `python make_video.py check goodboy`. Here: **0 problems** and 14 picture waivers (each says why).
6. Look at stills of the beats below before you render the whole clip.

**What was checked here.** The engine's check (0 problems). Our plan checker (0 errors; the warnings are explained in
CHECKS.txt). Every shot is 0.5 s or longer and no shot runs past 3 s. 28 single-frame stills at 540x960, 8 samples,
over three rounds (mine, the reviewer's, mine again). That is all.

**What was not checked.** No whole render and no moving picture: this machine has no graphics card. So nobody has seen
motion, the timing of walks, the cuts against the voice, the pecks in motion, the `dusk` look, or the sound.
The engine's check skips hidden people, so it says nothing about Biscuit's framing (see the next section).

**Look at these first** (beat, frame at 24 fps from the start of the beat):

- **52** frame 30: "Biscuit put his chin on her knee". The hardest picture in the clip (see "Seated at the table").
- **22** frame 40: "he puts his chin on my knee". A two-shot of Sam and the dog.
- **64** frame 12, and **63**: the last two lines. The dog's face must be clear.
- **43** frame 30: the turn, the gold 99.
- **7** frame 88: the lamp post bump and the 97.
- **57** frame 20 and **10** frame 30: Mom's 41 must be readable above her head.
- **47** frame 14: the dog jumps up at the shocked man with the 97.
- **44, 48, 49**: the dog in front of the office desk with his 99 (48 seen and fine).

## How Biscuit is staged

The engine has a bundled dog, but only as a creature prop (the `"turkeys"` list, `"style": "dog"`). A shot cannot
be aimed at a creature, except through a spot, and house rule 1 forbids spots. So every Biscuit beat does this:

- a stand-in person named `biscuit` (cast `theo`) is placed where the dog is, sunk 2 studs (the 4th place number),
  and hidden at `"w0-0.5"` (the very start of the beat; a plain 0 can leave him visible for one frame);
- the dog creature rides on the stand-in: `{"id": "dog", "style": "dog", "scale": 1.0, "at": "biscuit", "trail": "biscuit"}`;
- shots are aimed `"on": "biscuit"`. Walk and turn verbs on `biscuit` move the dog with him. `"pecks"` dip the dog's
  head 28 degrees (lick, bite, chin on knee). Do not peck during a close on his face: we see the top of his head.

It works when the dog faces the camera side (stills of 18, 24, 48, 63). It fails when the dog has his back to the
camera or something stands between: then shoot the person he faces, with the dog in the foreground (beats 27, 47).
A **close** on the dog came out off centre and out of focus (the focus is on the stand-in's head, behind the dog's
face). Use medium on the dog.

**The real fix:** let a shot aim at a creature by its id, or give the engine a dog character. Then remove the
stand-in. Beats with Biscuit: 18-24, 26-29, 36-40, 43-49, 52, 59, 60, 62-64.

## Where people can stand (learned the hard way)

- **Dining room.** The table runs x -10..10, y -8.5..-3.5, top at 3.06. The chairs are on the far side, at y -10:
  chair1 x -8, chair2 x -4, chair3 x 0, chair4 x 4, chair5 x 8. **chair3 is right behind the ham** (a red cone
  1.1 studs tall at x 0): it covers the chest of whoever sits there. Do not use chair3. Two people on **neighbouring
  chairs** overlap (the engine's check says so at 0.33 s), so leave a chair between them. Mom is on chair5, Sam on
  chair2 (beats 10, 50-57; 62-64 use chair2 and chair4). In 23 Grandpa is on chair4 and Mom on chair1.
  A seated person's lap is under the table, so nothing can touch their knee in a front view.
- **Map room (the office).** The desk is x -4.2..4.2, y -4.6..-1.4, with its front panel facing the camera.
  Anything at y below -1.4 near x 0 is behind the desk. The dog stands at [0, 0.5], in front of it (44, 48, 49).

## What is missing

1. **Biscuit as an old dog.** The bundled dog is brown, young, with a red collar. The story wants an old dog with
   a grey nose. Beats: all the Biscuit beats. Now: the brown dog.
2. **Dog poses: sit, lie down, sleep, tilt the head, wag the tail, chin on a knee, lick.** The dog can only stand,
   walk, turn, hop (height keys) and dip his head (pecks).
   - sits by the door: beats 20, 21, 60. Now: stands by the door.
   - sat and listened: beat 23. Now: stands still and faces us.
   - asleep on Sam's feet: beat 20. Asleep in the meeting: beat 48. Now: stands, eyes open.
   - chin on a knee: beats 22, 52. Now: stands at the knee and dips his head.
   - licks the man's face: beat 47. Now: two head dips up at the man, seen from behind the dog.
   - tail thump under the table: beat 18. Head tilt: beat 64. Now: nothing; he looks at the lens.
3. **Number badges on chests.** Beats 1-10, 42-49, 53, 55, 57, 61, 63. Now: a floating sign over the head
   (`"signs"`), white rim for people, gold for Biscuit's 99. Signs face the +y side only, so shots that show a
   sign come from that side. Over a seated person the sign must be higher (z 7.8): at 6.0 and 7.2 it hid behind
   Mom's head in the beat 57 stills.
4. **Signs that follow a walker.** The engine puts a sign where the person stands at its show time and never moves
   it. So in this draft nobody with a badge walks while it shows. Beats where the story wants a walker with a badge:
   4 (the 38), 5 (31), 7 (the 97 man walks into the post), 9 (the 29 walks off), 24 (the dog's 16), 45 (the 99
   on the street), 59 (the 99 jumps out), 61 (the 52, 88 and 31 on the street). Now: they stand still (4, 5, 9,
   61); in 7 the 97 shows while he waits, goes when he walks, and comes back where he bumps the post; in 45 the 99
   shows when the dog stops; 24 and 59 have no sign.
5. **A hall of test desks.** Beats 29-43. Now: the cafeteria set; kids stand in a row in front of it.
   "Desk forty-two" (beat 29) is a floating "42" sign by a cafeteria table.
6. **Wall signs with our words (SIT, STAY, LISTEN).** Beats 14-17. Now: beat 14 a teacher points at the wall;
   beats 15-17 one kid each obeys the word, with the word on a floating sign over them.
7. **The list with "TURNS SIXTEEN TODAY".** Beat 26. Now: the lady holds a sheet and a floating sign reads
   "TURNS 16 TODAY".
8. **A clipboard and red minus marks.** Beats 30-35. Now: the man in grey holds a sheet (`homework`), draws with a
   marker (`draw`), and a red sign over him shows "-", then "- -", then "- - - -". The dry pen (beat 35): he
   scratches his head.
9. **The bitten blank paper.** Beat 40. Now: the man holds up a sheet, shocked; the dog dips at it.
10. **A lamp post the man can walk into.** Beat 7. The set has a street lamp but it is not a prop. Now: he walks a
    short way toward it, steps back with a shocked face and his hands on his head. No fall: a fallen man showed only
    his body in the still, not his face or his 97.
11. **A bin lorry and a paperclip.** Beats 8-9. Now: the bin man (`dad_rain`) works with his hands at nothing
    (`loop` scrub) on the driveway; in 9 he stands, sad, while Ben walks past.
12. **A delivery van and headlights.** Beats 11, 20, 21, 60. Now: Mom waves on the driveway; the dog waits by the
    house door. No headlights.
13. **A long black car.** Beats 3, 44, 58, 59. Now: beat 3 a mayor in a top hat; beat 44 the dog in the map room
    (the office); beat 58 Sam reacts to something off screen; beat 59 the dog hops in from the street side.
14. **A tie on the dog.** Beats 44, 59. Now: nothing.
15. **A car with its bonnet up and an oven.** Beat 13. Now: Mom works at a bike (the bike prop), then Sam rides off.
16. **A newspaper with Biscuit's face.** Beat 50. Now: Mom reads her phone, shocked.
17. **A clock on the dining room wall.** Beat 51. Now: two still shots of Mom, medium then close.
18. **A baby, a crib, a puppy.** Beat 19. Now: Grandpa, Sam and the dog in Sam's room today.
19. **Birthday cards.** Beat 0. Now: the teens hold a sheet of paper.
20. **Finger to the lips.** Beat 48. Now: the `think` pose (hand at the chin), worried faces.
21. **A parcel.** Beat 12. Now: Mom carries the `mailbag`.
22. **Dusk light on the street at the end.** Beats 58-61 use the engine's `dusk` look; not yet seen in a still.

## The ten pictures that matter most

Spend your looking here first. Beat numbers, then what must read.

1. **Beat 43** "Biscuit's said ninety-nine": the turn. Three plain shots: the dog, medium, with the gold 99 popping
   on "ninety-nine"; the man in grey, hands on head, from "highest"; the dog again from "history".
2. **Beat 64** "Who's a good boy?": the last line. The dog, medium, facing the lens, no sign, no head dip.
3. **Beat 63** "It only ever asked one thing": the dog, medium, gold 99 above him, from a slightly different angle.
4. **Beat 57** "So did I": Mom on chair5 with her 41 above her head.
5. **Beat 53** "she looked at my forty-four, and she smiled": Mom's look, Sam's 44 above his head, Mom's close smile.
6. **Beat 42** "Mine said forty-four": Sam, medium, white 44 over his head, a sad face.
7. **Beat 52** "Biscuit put his chin on her knee": Mom's teary face, then Mom and the dog beside her. Weak; see the
   last section.
8. **Beat 10** "My mom has a forty-one": the 41 pops above seated Mom (still seen: it reads).
9. **Beat 7** the lamp post: the 97 man bumps the post; his shocked face and the 97 large.
10. **Beat 22** "he puts his chin on my knee": Sam on the bed with the dog's head at his knee.

## Beats I am least sure of

- Beat 52: see "Seated at the table" below.
- Beat 22: the two-shot makes Sam smaller than a single shot, and we see the dog from behind at his knee
  (still: Sam's face is large and clear; the dog's head is at his knee, not on it).
- Beat 7: the bump reads (still: hands on head, shock, the 97 above him), but the lamp post is not in that frame.
- Beat 33: the girl's face was hidden behind her raised arm holding the pencil. The give now ends at word 7 so she
  lowers it. Not seen again.
- Beat 6: the mayor's 96 was hidden behind his top hat; raised to 6.6 studs. Not seen again.
- Beats 15-17: three shots of 0.6 s each, one word each. Short but over the 0.5 s floor.
- Beat 50: Mom walks behind the chairs, turns and sits within 3.9 s. The walk timing is a guess.
- Beat 47: the dog is seen from behind, jumping up at the man. It reads as a jump at his face, not a lick.

## Seated at the table

Beat 52, "Biscuit put his chin on her knee", is still weak. A seated person's knees are under the table, so a
front view cannot show a dog's chin on them. What I tried, with stills:

- v1: Mom on chair3, shot on Mom from the -x side: Mom small behind the ham, the dog's rump in front, head out of frame.
- v2 (the reviewer's fix): Mom on chair5, the dog comes round the table end to her side, one shot on Mom from the
  open +x end (az -60). Mom fills the frame, sad and teary, but the dog is out of frame: from that end he stands
  between the camera and her, below the lens.
- v3 (now): a medium on Mom first (az -25, teary), then from "chin" a shot on Mom and the dog together (az -50).
  The still shows the dog at the table end, close to her, his head at her side, and Mom small at the table with her
  head down. It says "the dog came to her". It does not show a chin on a knee.

What would fix it: a dog that can rest his head on a lap, a chair pulled out from the table, or Mom seated away from
the table (a sofa or a bench in the dining room). Then one shot on Mom with the dog's head on her knee in front.
