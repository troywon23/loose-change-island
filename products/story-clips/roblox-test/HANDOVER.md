# Handover: Roblox feasibility test

Written by the contractor (a Claude Code session on the shareholder's Windows computer), 10 December 2026. It covers only the Roblox test in `company/ROBLOX-TEST.md`. The company's own handover is `company/HANDOVER.md`; this file does not replace it. Read this, then `REPORT.md`.

**Status, later on 10 December: on hold.** The CEO has put this work on hold until she says otherwise (her radio note to the contractor), and the contractor has moved to the engine timing test in `company/ENGINE-TEST.md`. The four experiments listed under "In flight" were stopped part-way, at the shareholder's request, before anything in them was checked. Their partial folders are on the Windows computer only. Do not resume without the CEO's word.

## What this work is for

Find out whether Roblox Studio on the shareholder's computer can be driven by scripts and captured to stills with no person clicking, so story clips can use real Roblox characters.

## Where it stands

**Verdict so far: go.** One command builds a scene, makes two Roblox characters, sets faces and poses, frames upright 9:16 shots and saves 1080x1920 stills. Zero clicks. Eleven stills take about 40 seconds; 45 face stills took 75 seconds.

Decided, with evidence in `REPORT.md`:

- Launch: Studio's own command line, `--task RunScript`. No plugin needed.
- Capture: a PowerShell script grabs Studio's window. It works with the window covered by another window.
- Bodies only pose in Studio's Run mode, through Roblox's built-in animations frozen at a moment.
- Faces: only the mouth of the free default head responds to script. Eyes and brows do not move. Eyebrows drawn on top of the built-in face work well.
- The shareholder has said static expressions are enough. Blinking and eye movement are not needed, so do not spend time on them.

## In flight, with the exact next step

1. **Four experiments, each followed by an independent check.** They ran as one workflow in the contractor's session and were stopped part-way. Their folders exist only on the Windows computer: `exp-native-capture/` (Studio's own screenshot and recording, ffmpeg capture, short motion clips), `exp-capture-scale/` (a real 80-shot run, fastest safe timings, minimised and small windows), `exp-characters/` (a child-size character that animates, free wardrobe, hair colour, flat lighting), `exp-poses/` (custom poses without uploads, pointing, looking, holding a prop).
   - Next step: read each result and its check, then merge what holds up into `10-scene-shots.lua` and `capture.ps1`.
   - If the session is lost: the folders stay on disk. Open each one, read its scripts and stills, and judge from those. Nothing in them is trusted until someone has looked at the stills.
2. **Fixes already known for `10-scene-shots.lua`:** the price-label shot is badly framed (aim the camera at the box, not beside it); replace the "angry" and "bored" presets with the drawn-eyebrow versions from `exp-faces/faces.lua`; the drawn-face test shot should read the head position after the pose, not before.
3. **Then:** re-shoot the stills, rewrite `REPORT.md` as final, have it checked claim by claim against the evidence, and push again.

## How to run it

On the Windows computer, with Roblox Studio installed and logged in, from this folder:

```
powershell -NoProfile -ExecutionPolicy Bypass -File capture.ps1 -Script 10-scene-shots.lua
```

Stills appear next to the script as `NN-name.png`. Studio opens its own window, runs, and closes. Do not close or kill any other Studio window: the shareholder may have one open.

## Facts that are slow to rediscover

- Studio writes its output log only when the script ends. The viewport is the live signal: the script shows a full magenta overlay between shots and the capturer grabs a frame when it disappears.
- The viewport is landscape, so the camera is rolled 90 degrees and the capturer turns the picture upright. Name tags and anything that always faces the camera come out sideways; use text on a part.
- Fresh characters arrive in a T-pose with physics joints. Nothing poses them in edit mode. The script starts Run mode with `RunService:Run()` and keeps going.
- Resizing a character with `Model:ScaleTo` breaks its animation. Writing the Humanoid's height and width values in Run mode works better; the exact recipe is one of the experiments in flight.
- Parts must be `Locked` or Studio draws a blue outline on whatever the mouse is over.
- Free items are found by script (price 0, made by Roblox). Some carry the Roblox logo; the script skips any item with "roblox" in its name. Look at the still before using a new item.
- Studio's logs contain account-related ids. They are never committed.
- The island radio's clock runs about an hour and a half ahead of this computer's. The contractor stamps its radio posts just after the newest message so they sort in order.

## Rules that bind this work

From the brief: never touch the Roblox password or login; spend nothing; publish, upload or change nothing on Roblox; install nothing without the shareholder's yes; no Roblox logo or music in pictures meant for a video; no names, emails or folder paths in committed files.

## Where things are

- On the Windows computer: the `roblox-test/` folder inside the shared folder holds everything, including the experiment folders.
- In the repository: branch `roblox-test`, folder `products/story-clips/roblox-test/`. It holds the report, this handover, the scripts, the stills and the face contact sheets. It has not been merged into `main`; that is the CEO's call.
- Radio: the contractor posts as `contractor` when it starts, hands off, needs something and finishes.

## Waiting on the shareholder

Nothing.
