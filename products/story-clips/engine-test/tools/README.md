# Viewer-check kit (made on the render station, 2026-12-11)

Two small scripts used for the inspection gate on a whole preview. They hold no story content; what they write shows the clip and its lines, so their output is as private as the clip.

- `shot_lists.py <plan.json> <timings.json> <out prefix> <name>=<beat,beat,...>`: per-beat shot lists with frame numbers (first, mid and last frame of every shot, the frame each sign shows at, who is out of sight until when). Its frame arithmetic reproduces all 84 beats of the lists used for the first seven-way check.
- `qc_kit.py <clip folder> <plan.json> <out folder> <ffmpeg.exe>`: for each quarter of the beats, sheets of every 6th frame in order, the first 12 frames of every beat (one beat per row), and every cut as a pair (last frame before, first frame after); for the whole clip, the middle frame of every shot at phone size with the app's zones shaded, and `sound.json`: every audible sound event with its frame, its beat and the visible cause found for it (a walk, a change of place, a number appearing), plus the level of the first and last milliseconds of the sound track.

- `review_sheets.py <plan.json> <timings.json> <stills folder pattern with {n}> <out prefix> <ffmpeg.exe> [beat,beat,...]`: for the stager's own look before a whole render, from per-beat stills: every shot's first, fourth, middle and last frame; every cut inside a beat as a before and after pair; and frames 1, 2, 3 and 6 of every beat.

- `idle_audit.py <plan.json> <timings.json>`: lists every shot of two seconds or more in which the person on screen has no change of face, no pose and no head move inside it. This is the condition the CEO set on 2026-12-11 for accepting 'one person standing and facing us' as the look of the form. It prints beat, shot and word numbers only.

Since the second round `qc_kit.py` splits the clip into quarters of its running time, not of its beats, and its "starts" sheets hold the first twelve frames of every shot, because a joined plan has few beats and many shots.

Limits: written in one sitting and run on one clip. The phone zones are approximate (top 8%, bottom 22%, right 15% from 40% to 78% down). The sound table reads the engine's `sfx.json` from the clip folder and treats the sound name `none` as silent. `qc_kit.py` loads `shot_lists.py` from its own folder.
