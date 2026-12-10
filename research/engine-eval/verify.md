# Inspector check of the Town Story Engine run report

Inspector: evaluation team. I did not run the engine. I opened every contact sheet and still, made the author-demo
sheet, and used ffprobe, ffmpeg and file timestamps. Audio was not listened to (I cannot hear); only level
measurements below.

## Verdict in one line

The report is mostly honest and its picture faults are real, but its timing numbers are off in two places, and its
"about a day for a final" is not supported by its own measurements (they point to roughly 3 to 4.5 days on this
machine). The taster clip is **not publishable as it is**. The engine's output is **good enough only after named fixes**,
and those fixes are content work (new set, character, prop) that nobody has shown yet.

## 1. Do the files exist and what are they (ffprobe)

| file | size | resolution | fps | duration | frames | sound | notes |
|---|---|---|---|---|---|---|---|
| demo_preview_engine_run.mp4 | 4.8 MB | 540x960 | 24 | 12.65 s | 301 | AAC, yes | mean -17.5 dB, peak -3.9 dB (no clipping) |
| taster_preview.mp4 | 3.8 MB | 540x960 | 24 | 15.83 s | 380 | AAC, yes | mean -17.4 dB, peak -3.9 dB |
| author's demo_preview.mp4 | 10.1 MB | **1080x1920** | 24 | 10.63 s | 255 | AAC, yes | mean -16.7 dB |
| 3 final stills | about 2 MB each | 1080x1920 | n/a | n/a | n/a | n/a | exist |
| demo_contact.jpg, taster_contact.jpg | exist | | | | | | open fine |

- All claimed files exist and the numbers (540x960, 24 fps, 12.6 s, 15.8 s, 301 and 380 frames) match the report.
- "Shot for shot" is fair: the tile order in our demo sheet matches the author's sheet (street, grass fall, hallway,
  school sign). But the lengths differ (12.65 s against 10.63 s) because the narration is Kokoro, not the author's
  voice. The author's demo is also 1080x1920, twice our size, so the demo comparison is not like for like.
- Shot changes (ffmpeg scene detection, so a soft cut could be missed): taster cuts at 1.8, 2.3, 3.0, 5.1, 6.9, 8.9,
  11.0, 11.7, 12.6, 14.3, 15.0 s. The longest shot is about 2.1 s. Demo: nine cuts, longest gap about 1.4 s. Author's
  demo: longest gap about 2.1 s. **The "a shot at least every 3 to 4 seconds" test passes with room to spare.**
- Sound exists in both clips; levels are sane. Whether voice, foley and music sound good is unchecked.

## 2. Pictures, with my own eyes

### Do the characters act?
Partly. Faces change (tess: angry, then joy with blush on "lives", grin, terror; the king smug). Bodies fall over,
a hand goes up, a chef walks in. But many frames are the same front-on stand with both arms stuck out at the sides
(demo tiles "it", "long", "leo", "something", "can"; taster "free", "lasted", and final stills 2 and 3). It reads as
a puppet in an A-pose, not acting. The reference channel's frames have far more varied poses and camera angles.

### Captions
White bold outlined one-word captions at 61 % down. Readable everywhere. In the demo they sit on chests, clear of
faces. In the taster, "free" sits on the mouth and chin (tile 7). "lives", "finish" and "soup" sit at the chin and
neck line, touching the face area but not covering the mouth; the report's wording "on the mouth or chin" is right
for "free" and slightly too strong for the other three. The "close" shot is the main cause.

### Visual faults, by frame (taster_contact.jpg tile names are the caption word)
1. **"food" tile (tile 3): broken.** Pale wall and a white blade, no bowl, no character. Confirmed. A dead shot at
   2.3 s, on the line that sets up the whole story.
2. **Ceiling.** Top 30 to 45 % of nearly every taster frame is empty cream ceiling with a hot light patch (tiles
   "in", "taster", "golden", "lives", "free", and final stills 2 and 3). The report calls it white; it is a warm
   cream, but the fault is real. It wastes the vertical frame.
3. **Knife.** Final still 1: the knife stands up above the hand, nowhere near the mouth. Confirmed. The "spoon" is a
   knife anyway.
4. **Close-ups mostly sweater.** Final stills 2 and 3: the head, hair included, is about 25 % of the frame height
   (the report says face 15 to 20 %). The rest is striped jumper with arms stuck out. The face is the right size for
   a close-up but the shot wastes the lower half on the body.
5. **Taster two is tiny** ("second", "lasted", "month" tiles): a far figure in an empty hall, then a small heap. No
   drama.
6. **Taster three** ("the", "third" tail frames): smiling, standing, arms by his sides. His fall is not seen; the cut
   goes to the girl ("finish", "soup") with only a sliver of him at the edge. The last beat of the story, the joke
   ("didn't finish the soup"), is therefore not shown. Confirmed.
7. **Left-edge crop** on the "golden" tile: the king is cut by the frame edge and the taster's sleeve fills the
   left. Confirmed.
8. **Empty room.** No extras, no throne, no royal anything. The dining room is a cosy autumn house (paper
   garland, wooden chairs). It does not read as a castle. Confirmed.
9. **Texture softness.** At 1080x1920 the sweater and leg textures are blurry and the hair and glasses edges are
   a little soft (final stills 2 and 3). Not a deal-breaker, but it is not crisp.
10. **Demo (and the author's demo, same faults):** "over" tile is a low shot of a back with Leo tiny behind; "hated"
    is looking down at the top of a hat; "leo" in the hallway has Leo tiny at the far end; the school sign is covered
    by Leo's head ("MAPLE HILL SCH..."). Confirmed.

What I could not confirm from the stills: the "king's pointing arm reaches across her" claim. In final still 1 the
king is at the left edge with no visible pointing arm, so that part of the report is unclear.

Good points the report is fair about: backgrounds and clothing look like real Roblox, feet are grounded, I saw no
clipping or floating, full-quality hair and accessories render cleanly.

## 3. Timing claims against file timestamps

| claim | evidence | verdict |
|---|---|---|
| Demo about 29 min (16:01:50 to 16:30:46) | plan and bake 16:02:04 to 16:02:07; last frame 16:29:36; out.mp4 16:30:43. 301 frames. | Holds: about 27.5 min to the last frame, 28.5 to the finished MP4. About 5.5 s per frame. |
| Taster preview about 30 min (16:30:51 to 17:01) | bake files 16:30:52; **last frame 16:54:48; out.mp4 16:56:03**. 17:01 is when the output files were copied. | **Overstated.** Real time is about 24 min of rendering, 25 min to the MP4. That is 3.8 s per frame, not 5 to 6. |
| "Last 10 min were one 166-frame segment alone" | seg 5 finished 16:47:30, seg 0 finished 16:54:28 | About 7 min, and the three final-frame jobs ran during part of it (16:51 to 16:55), so it was not alone. |
| Final frames 105, 90, 83 s | seg0 16:51:08 to 16:52:53 (about 105 s); seg1 to 16:54:23 (90 s); seg5 to 16:55:46 (83 s) | Holds. They overlapped with the preview job (until 16:54:48) so the first two are a bit high. |
| Authoring about 10 min | plan.json written 16:13:34, 4.9 KB; script.txt 16:13:02 | Plausible. Plan files are written about 32 s after `new` (the file times only show the last edit, not the 3 check rounds). |
| "5-6 s per frame at preview" | demo 5.5 s, taster 3.8 s | Fair for the demo, high for the taster. Use 4 to 5.5. |

### Recomputed estimate for a 165 s clip (3,960 frames at 24 fps)

- **Preview (540x960, 8 samples):** 3,960 x 3.8 to 5.5 s = **4.2 to 6.0 hours**, if the segments are balanced so all
  four cores stay busy. The engine splits only across segments, so one long segment makes the tail run on one job
  (seen in the taster run). Add up to an hour. The report's 5 to 6 hours is the top of this range, so it is fair,
  slightly pessimistic.
- **Final (1080x1920, 24 samples):** not measured over a run. Measured: 83 to 105 s for a single frame including
  Blender start-up and scene load, with another job running. A sanity check: four times the pixels and three times the
  samples is about 12 times the preview compute, which is 12 x 5 s = about 60 s per frame. A long run would amortise
  the start-up, so I take **50 to 100 s per frame, and 3,960 x 50 to 100 s = about 55 to 110 hours, or 2.3 to 4.6
  days**, with about 3 days the middle case. Running more jobs in parallel does not help much because each Blender
  already uses all four cores at the software-rendering limit. **The report's "20 to 30 s per frame, about a day" is a
  guess and the measurements point the other way.** It should be corrected before anyone relies on it.
- Not verified at all: any speed on a computer with a graphics card (the README's 5 to 30 min promise is unchecked).

## 4. Ranking for a viewer who loves the reference channel

1. **(a) The reference.** Custom models for every story (king with crown and beard, dragon, car, portal, giant
   ducks), huge expressive face close-ups with a big red mouth, wild camera, readable captions, a different look every
   shot. Nothing here comes near this variety.
2. **(b) The engine author's demo.** Real clothes and faces, sunny school, grounded feet, a clean 1080x1920 picture,
   bounce and falls, a shot about every 1 to 2 s. It looks like a polished Roblox render, though stiff and
   repetitive, with the faults in the list above.
3. **(c) What our colleague got here.** The demo re-run is essentially (b) at half the resolution and a different
   voice, so it ranks level with (b) on content. The **taster** is clearly below (b): cream ceiling, empty hall,
   dead "food" shot, knife in the air, no castle, no king, off-screen ending.
4. **(d) The company's Roblox Studio stills.** Sharp, simple, nice big shocked face (04), but a flat blue backdrop, no
   environment, and they are single stills with no motion, sound or captions. They show the look but not a clip.
   The shareholder still likes the look of Roblox; (d) is the plainest of the four.

### How far is (c) from (b), and why
For the demo: about nothing in content, a step down in sharpness (540x960 against 1080x1920). For the taster: a
clear step down. The cause is **authoring and set choice, not software rendering**:
- *Authoring skill:* a first-time author, one pass, no extras, camera heights not tuned, cuts timed badly, one rule
  broken by the check not catching a flat shot. The author's demo was tuned over many rounds, though it still has its
  own faults.
- *Missing content:* no castle, king, crown or spoon in the engine. That is the largest gap and needs new Python
  builders or characters.
- *Preview quality:* the half resolution and 8 samples explain softness, not the layout faults.
- *Software rendering:* it costs time (hours), not looks. I have no sign that llvmpipe changed the picture; I did not
  compare a GPU render, so that is unverified.

## 5. Is the output good enough to publish?

- **As it is: no.** The taster clip has a dead opening shot, an empty non-castle set, a floating-knife eat, and the
  last beat off screen. It would lose the viewer against the reference style.
- **After named fixes: possibly, with caveats.** The fixes I can name, none tried:
  1. A castle or throne-room set (new set file in Python) and a king character with a crown (new character).
  2. A spoon prop builder (a few lines) and a fix for the eat verb so the item reaches the mouth.
  3. Lower the camera pitch or raise it so the ceiling is cropped; move captions off the mouth in close-ups.
  4. Re-time the cut so the third taster's fall is on screen; add extras (guards, servants).
  5. Make the engine's frame check catch near-flat frames like "food".
  6. Render on a computer with a graphics card. On this CPU machine a final is about 3 days per clip, which kills any
     daily output.
- **The decision:** the engine is a real, working, free starting point with the right look, but today it needs both
  heavy per-story content work and different hardware. It should not be adopted as the production line on this
  machine. It could be kept as a possible route once a graphics-card render has been measured and a castle test
  scene looks right.

## 6. What I did not check
- Audio quality, voice-over fit, music and foley (levels only).
- The plan.json, the engine's code, or the other plugins.
- Any GPU speed, or a full-length render of any kind.
- Whether llvmpipe output differs from a GPU render.
- Colleague's authoring time of about 10 minutes (only file times).
