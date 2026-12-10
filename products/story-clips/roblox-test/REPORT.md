# Roblox feasibility test: report

Run on 10 December 2026 by a contractor (a Claude Code session on the shareholder's Windows computer).

**Status: checkpoint, not final.** Four follow-up experiments are still running; see `HANDOVER.md` in this folder for what is in flight and the exact next steps. This file will be rewritten when they finish.

## Verdict: go

One command builds the scene, poses and animates two Roblox characters, changes their faces, frames upright 9:16 shots and saves 1080x1920 stills, with **zero clicks** from the shareholder. The last run saved 11 stills in 39.5 seconds. Some items below are marked as not checked; none of them is a known blocker. The biggest open risk is that the capture reads Studio's window, so the computer must be on, logged in and showing a desktop while a clip is shot.

## 1. Is Studio there? Pass

- `RobloxStudioBeta.exe` found under `%LOCALAPPDATA%\Roblox\Versions\`, version 0.750.0.7502041.
- Windows 11 Home, build 26300.
- Graphics: NVIDIA GeForce RTX 4070 SUPER, plus AMD Radeon integrated graphics.
- Two monitors. Studio opened on a 3840x2160 one (150% scaling).
- Installed: Windows PowerShell 5.1 (not 7), git, Python 3.14, Node, ffmpeg 8.1.1.
- Nothing was installed for this test.

## 2. Can a script run without a person? Pass (first route)

Studio's own command line works:

```
RobloxStudioBeta.exe --task RunScript --runScriptFile <abs path>.lua --outputFile <abs path>.log --quitAfterExecution
```

- `--help` prints nothing and just opens Studio; the flags came from the creator documentation (`create.roblox.com/docs/studio/command-line-interface`).
- It opens a new Studio window on an empty Baseplate ("Place1"), runs the script with command-bar permissions, and quits. `00-smoke.lua` took about 5 seconds end to end.
- The output file is only written when the script ends, so it cannot be used as a live signal (`01-probe.lua`).
- A second Studio window already open is left alone.
- Not tried: the local-plugin route and the paste-one-line route (not needed). Studio also ships `StudioMCP.exe`; not tried.

## 3. Can the script build a scene? Pass, child size partial

Script: `10-scene-shots.lua`.

- Floor and three walls in flat colours: works.
- R15 rigs: `Players:CreateHumanoidModelFromDescription` works from the command line.
- Skin and clothing colours through `HumanoidDescription` body colours: works.
- Free items: `AvatarEditorService:SearchCatalog` with price 0 and creator "Roblox" returned 30 hairs, 14 shirts, 8 trousers, 0 classic faces, 0 dynamic heads. Hair, shirt and trousers applied by asset id.
- The first free shirt carries the Roblox logo, so the script skips any item with "roblox" in its name.
- Hair colour: not settable as a colour; pick a hair item of the wanted colour. Tinting was not tried.
- Child size, partial:
  - `HumanoidDescription.HeightScale = 0.5` is accepted but the body is built at roughly 0.9.
  - `Model:ScaleTo(0.7)` shrinks the rig but breaks it once animated (stuck T-pose, bent legs).
  - Writing the Humanoid's `BodyHeightScale` (0.62) and width values in Run mode gives a visibly shorter character that animates correctly (`02-two-shot.png`). It looks about three quarters of adult height, not 0.62; the exact ratio was not measured.

## 4. Can the script act? Pass

- **Faces: the animated-head `FaceControls` method works, for the mouth only.** Fresh rigs have no face decal; the default head already has `FaceControls`, and setting its properties changes the face at once. Seen: neutral, smile, open smile, shocked open mouth, frown, pucker, lopsided smirk.
- Face survey (`exp-faces/faces.lua`, contact sheets `exp-faces/sheet-1.jpg` to `sheet-4.jpg`, differences in `exp-faces/psnr.txt`): every control was set to 1 in turn on the free default head, 45 stills in 75 seconds. Mouth and jaw controls change the picture. All eye and eyebrow controls (look direction, eye closing, lid raising, every brow control) gave frames identical to each other, so the built-in face cannot blink, wink, look sideways or move a brow.
- **Eyebrows drawn on top of the built-in face work**: two small dark bars on a `SurfaceGui` on the front of the head, rotated per expression. With them angry, sad, shocked and smug read clearly. Drawn half-closed eyelids work but show as a slightly off-colour patch.
- The shareholder has said static expressions are enough for the videos; blinking is not needed.
- The two close-ups `05-closeup-boy-angry.png` and `06-closeup-man-bored.png` use the old presets without drawn brows and read as sad and neutral. To be re-shot.
- Classic decal swap: fail. A decal placed on the new head smears across it (`10-test-decal-on-head.png`).
- Drawn face (shapes on a `SurfaceGui`): works as a fallback, but the built-in face must be blanked first. The blanked version (`11-test-drawn-face.png`) was saved but not inspected.
- **Body poses need Run mode.** In edit mode rigs render in a T-pose: joints are `AnimationConstraint`s that only move when physics runs. What was tried in edit mode and failed: `Transform` on the joint, `Animator:StepAnimations`, moving arm parts directly (moves the whole body), and swapping the joints for `Motor6D` (mangles the arms).
- What works: `RunService:Run()` from the script, then Roblox's built-in animations (idle, wave, cheer) through `Animator:LoadAnimation`, frozen at a chosen moment with `AdjustSpeed(0)`. See `08-two-shot-acting.png`: the boy waves, both characters are turned.
- Turning a character: `PivotTo` works.
- Sign with readable text: a part with a `SurfaceGui` works ("$2,400", "$3").
- Custom poses beyond the built-in animations (for example pointing at the box) were not tried.

## 5. Can the script move the camera? Pass

- `workspace.CurrentCamera` with `CameraType = Scriptable` obeys `CFrame` and `FieldOfView` in edit and Run mode.
- Upright 9:16: the viewport is landscape, so the camera is rolled 90 degrees and the capturer turns the picture back. Close-up, two-shot and wide all framed this way.
- Side effect: anything that always faces the camera (name tags, `BillboardGui`) comes out sideways. Name tags are switched off; use `SurfaceGui` for labels.

## 6. Can we capture frames without clicking? Pass

Script: `capture.ps1` (PowerShell 5.1, no extra tools).

- Studio's own screenshot feature was not tried; no script-callable version of it was found in the time available.
- Method: `PrintWindow` on the Studio window. The Lua script shows a full-viewport magenta overlay between shots; the capturer measures the viewport from it, and grabs a frame when it disappears.
- Resolution: viewport 2456x1604, cropped to 1381x2456 after turning upright, saved at 1080x1920. No upscaling.
- Cleanliness: no panels or toolbars. A blue hover outline appeared on whatever was under the mouse; fixed by setting `Locked = true` on every part. The capturer also parks the mouse on Studio's title bar once.
- Timing, last run: window up at 3 s, first still at about 10 s, then one still every 2.45 s (0.8 s and 1.6 s of that are cautious waits). Overlay-off to file saved: about 0.63 s.
- Covered window: works. Two captures were run at the same time, each with its own maximised Studio window on the same monitor, and both gave 11 correct stills.
- Not tested yet: Studio's window minimised (in flight). A locked screen will not be tested.

## 7. Could it scale?

- 80 shots at today's settings: about 10 s start-up plus 80 x 2.45 s, roughly 3.5 minutes. With shorter waits, perhaps 2 minutes. This is an estimate from 11 shots, not a measured 80-shot run.
- Shareholder at the keyboard: none, beyond leaving the computer on, logged in to Windows and Studio, with the mouse left alone for those minutes.
- To build: a reader that turns the storyboard JSON into shots; a face library of `FaceControls` presets; a pose library (built-in animations plus frozen moments, and probably some custom animations); a set and prop builder; a character wardrobe with a logo filter.
- **Biggest obstacle:** bodies only pose in Run mode through animations. Every pose the stories need that is not a built-in animation must be authored, and the child-size rig needs a proper fix.

## Stills

All eleven come from one unattended run of `10-scene-shots.lua`.

- Opened and looked at from that run: `02`, `05`, `06`, `07`, `08`. From an identical parallel run of the same script: `09` (cheer animation, correct) and `11` (drawn face on a blanked head, works, but the camera is off-centre because the pose moved the head).
- Only seen in earlier runs of the same shots: `01`, `04`, `10`. Not opened at all: `03`.
- Known flaws: `07-sign-price-label.png` is badly framed (the "$" is cut off); `05` and `06` do not read as angry and bored (see section 4).

## Committing

- Pushed as a checkpoint to branch `roblox-test`, under `products/story-clips/roblox-test/`. Push access was confirmed first with a dry run.
- Studio's `*.out.log` files are left out on purpose: Studio writes account-related ids into them.
- The committed files contain no names or folder paths (checked with a text search before the commit).
