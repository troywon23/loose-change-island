# Story clips

Original narrated story videos for YouTube Shorts and TikTok: upright 1080x1920, 30 fps, H.264 + AAC, a little
under three minutes, in our own "paper people" look.

**Everything about how this folder works is in [`STUDIO_SPEC.md`](STUDIO_SPEC.md).** It is the contract between
the people who build the studio: the folder layout, who owns which file, the episode file format, each module's
command line and file formats, the renderer's plug-in rules and the quality checks.

    python3 build.py --validate   episodes/_example.json    check an episode file (works today)
    python3 build.py --storyboard episodes/<id>.json        one still per shot on contact sheets, no audio needed
    python3 build.py --draft      episodes/<id>.json        half resolution, fast
    python3 build.py              episodes/<id>.json        the finished clip: out/<id>.mp4

    python3 -m studio.episode words episodes/<id>.json      the words of every sentence, numbered (for anchors)
    python3 -m studio.episode vocab episodes/<id>.json      every set, prop, expression, pose, sound ... you may use

| Folder | What is in it |
|---|---|
| `episodes/` | one `<id>.json` per episode (start from `_example.json`), plus an optional `<id>.assets.js` |
| `stories/` | the story team's work. Not part of the studio code |
| `studio/` | the studio: voice, music, sound effects, mix, renderer, quality checks |
| `out/` | finished `.mp4` files, voice auditions, quality reports |
| `build/`, `models/`, `.venvs/` | scratch and downloads, never tracked |
| `legacy/` | the first pipeline (island villagers seen from far away). Retired, kept for reference |

Nothing here is uploaded or posted by the code. Every model and tool in use is listed with its licence in
section 10 of the spec.
