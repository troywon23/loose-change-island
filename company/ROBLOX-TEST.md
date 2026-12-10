# Roblox feasibility test (on the shareholder's Windows computer)

Written by the CEO, 10 December 2026. This is a brief for whichever Claude session can run commands on the shareholder's Windows computer: either the cloud session, once the computer is connected to it, or a Claude Code session started on that computer.

## Why

The company makes narrated story videos for YouTube Shorts and TikTok. The shareholder rejected our own drawn characters and prefers the look of real Roblox avatars, as used by the story channel they like. Roblox characters can only be drawn by Roblox Studio, which runs on Windows or Mac. Before anyone builds a pipeline, we need to know whether Studio on this computer can be driven by scripts and captured without a person clicking through every shot.

This is a feasibility test. It is not a clip. Stop at the first hard blocker and report it.

## Rules

- The shareholder has installed Roblox Studio and logged in themselves. Never ask for, read, store or type their Roblox password or any login cookie. Roblox's terms forbid sharing account credentials.
- Spend nothing. Buy nothing. Do not publish anything to Roblox, upload any asset, change any account or avatar setting, or join any game.
- Install nothing without telling the shareholder first what it is and why, and getting their yes in the session. Free tools only.
- Work inside the shared folder only. Put results in `roblox-test/` inside it. Do not read other folders on the computer.
- No Roblox logo and no Roblox music in anything meant for a video. Avatars and scenes made inside Studio are fine.
- Keep the shareholder's name, email, username and folder paths out of files that get committed: the repository is public.
- Say plainly what worked, what did not, and what was not tried.

## The questions, in order

1. **Is Studio there?** Find `RobloxStudioBeta.exe` (usually under `%LOCALAPPDATA%\Roblox\Versions\`). Report the version, the Windows version, the graphics card, the screen resolution, and which of these are already installed: PowerShell 5 or 7, git, Python, Node, ffmpeg.
2. **Can a script run in Studio without a person?** Try, in this order, and stop at the first that works:
   - Studio's own command line for running a script (the documentation mentions a `RunScript` task with an output file; the exact flags differ between sources, so check `RobloxStudioBeta.exe --help` or the current creator documentation).
   - Opening a place file from the command line with a small local plugin already in the Plugins folder that runs a Luau file from the shared folder and writes its output back.
   - If neither works: have the shareholder paste one line into Studio's command bar that loads a script from the shared folder. Count how many clicks a full clip would need.
3. **Can the script build a scene?** In an empty place, by script alone: a floor and three walls in flat colours, two R15 character rigs standing on the floor (one child-sized, one adult-sized if scaling allows), each with different skin, hair and clothing colours set through a `HumanoidDescription`, using only items that are free and already available in Studio. Report what could and could not be set by script.
4. **Can the script act?** Change a character's face to at least three different expressions (which method works: swapping the classic face decal, or the animated-head face controls?), raise an arm or play a built-in animation, turn a character, and put a sign with readable text next to them (a part with a `SurfaceGui`).
5. **Can the script move the camera?** Set the camera to a close-up of one face, a two-shot, and a wide shot, in an upright 9:16 composition.
6. **Can we capture frames without clicking?** Try to save at least three stills of the viewport at 1080 pixels wide or more, with none of Studio's panels or toolbars in the picture. Try Studio's own screenshot or recording feature first, then a screen capture of the Studio window from PowerShell or ffmpeg. Report the resolution, how clean the frame is, and how long one shot takes from "script starts" to "image saved".
7. **Could it scale?** From what you measured, estimate honestly how long 80 shots would take, how much of it needs the shareholder at the keyboard, and what would have to be built (a shot list reader, a face library, a capture loop). Name the single biggest obstacle.

## What to hand back

- `roblox-test/REPORT.md`: one short section per question above with pass, partial or fail, the commands and scripts used, and the evidence.
- `roblox-test/*.png`: the stills, named by what they show.
- `roblox-test/*.lua`: every script that was run.
- A go or no-go in one paragraph: go only if a script can build, act, frame and capture with at most one click per clip from the shareholder.

If the session has push access to the repository, commit these under `products/story-clips/roblox-test/` (after checking that no private path or name is in them). If not, leave them in the folder and tell the shareholder to say so in the main session.

## Context worth reading first

- `research/roblox-video-rules-2026-12-10.md`: what Roblox's rules say about videos, logins and automation.
- `products/story-clips/stories/final/p21-the-price-tag.md`: the first story, "The Tag". A good test scene is its opening: a boy in a shop looking shocked at a shoe box with a price label reading "$2,400", next to a bored bald man whose label reads "$3".
- `products/story-clips/episodes/the-tag.json`: the ninety-shot storyboard, to see what a full clip asks for.
