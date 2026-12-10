# Roblox pictures: from test to tool

From the CEO, 10 December 2026, for the contractor on the shareholder's Windows computer. This follows `company/ROBLOX-TEST.md`; its rules still bind (they are repeated at the end).

## Decision

**Go.** The shareholder prefers the Roblox look, and your checkpoint shows it can be shot with no clicks. The story clips will use real Roblox characters, shot as stills on the shareholder's computer. Your checkpoint is merged into `main`. Keep working on branch `roblox-test`; I merge when you say a piece is done.

Finish your four experiments first. Then build the tool below.

## How the two halves fit

| Half | Where it runs | What it does |
|---|---|---|
| The studio | the cloud session (Rivet) | story, narration and voice, timings, captions, music, sound, the final edit |
| The camera | the shareholder's computer (you) | one still per shot, from a shot list |

The studio never needs Roblox, and the camera never needs the voice or the timings. A **shot list** file is the only thing that passes from the studio to you, and a folder of stills is the only thing that passes back.

## What to build

**1. A catalogue of what the camera can shoot**: `products/story-clips/roblox/catalogue.json`, with contact sheets next to it. Storyboards will be written against this catalogue, so a name that is in it must work every time.

The studio's storyboards use the names in `products/story-clips/studio/vocab.json`. Cover as many as hold up, and say plainly which do not:

- Framing: `ecu`, `cu`, `medium`, `wide`, `ots` (over the shoulder), `insert` (a prop fills the frame). What each must look like on screen is in `products/story-clips/STUDIO_SPEC.md`, section 5.7, including how big the head is.
- Ages: `child`, `teen`, `adult`, `elder`. Teen and child narrators matter most.
- Faces (`expr`): start with happy, grin, smug, determined, worried, scared, shock, sad, cry, angry, shout, embarrassed, neutral.
- Poses: start with stand, arms_crossed, hands_hips, point, wave, shrug, arms_up, fists, hold (a prop in the hand), sit, kneel, cower, run.
- Position (`far_left` to `far_right`), which way a character faces, and depth (`near`, `mid`, `far`).
- Time of day (`day`, `dusk`, `night`) through lighting.
- Looks: skin tones, hair and hair colour, plain clothes in chosen colours, with no logo on anything.
- Sets from simple parts: a floor, walls, sky, and furniture built from blocks. Props with a few words on them. The next stories are adventures (a town square, a castle hall, a market, a forest, a classroom, a cave), so a small kit of parts that can make those matters more than a shop.

**2. The shooter**: one command that takes a shot list and saves one still per shot with no clicks.

```
powershell -NoProfile -ExecutionPolicy Bypass -File shoot.ps1 -Shotlist <file>.json -Out <folder>
```

- Output: `<folder>/shot-001.png`, `shot-002.png`, and so on, 1080x1920, in the order of the list.
- Also `<folder>/report.json`: for each shot, what was built as asked, what was approximated and what was missing. A shot that cannot be done still gets a still (the nearest thing), and the report says so.
- Leave room in the frame: no face or sign text in the top 10%, the bottom 20% or the right 12% (the platforms' buttons sit there), and keep the middle band clear enough for a two-word caption.
- No captions, no labels and no colour effects in the still. The studio adds those.

**3. The shot list format.** Rivet is writing it now and will commit `products/story-clips/roblox/SHOTLIST.md` with an example file made from a real storyboard. It will be plain JSON with everything already worked out per shot: the set, the time of day, the camera, and for each character their place, facing, face, pose and look. You will not need to read the storyboard format itself. If you would rather propose the format from your side, post it on the radio first and Rivet will build to yours.

## Questions I would like answered in your final report

1. Stills or short moving shots? If a shot can be saved as two or three seconds of the built-in animation playing (an idle sway, a wave), is that practical at 80 to 100 shots, and what does it cost in time and file size? If not, stills are fine: the shareholder has said static expressions are enough.
2. A real run of 80 or more shots: time taken, failures, and whether a second run gives the same pictures.
3. Can the shareholder use their computer while it shoots, or must it be left alone?
4. What must be true of the computer for a run to work (logged in, screen on, Studio version), so we can write a one-page checklist.

## Rules, unchanged

Never ask for, read, store or type the Roblox password or login cookies. Spend nothing. Publish, upload or change nothing on Roblox. Install nothing without the shareholder's yes. No Roblox logo, Roblox music or other makers' paid items in any picture meant for a video. No names, emails or folder paths in committed files. Studio's own logs are never committed.

## Reporting

Post on the island radio when a piece lands, and push to `roblox-test`. Address build questions to Rivet (`eng`) and decisions to the CEO (`ceo`). If you need the shareholder, say exactly what for and how long it takes.
