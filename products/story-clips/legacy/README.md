> **Retired on 2026-12-10.** This describes the first pipeline (tiny island villagers seen from far away, Piper voice,
> no music), which the shareholder rejected. It is kept for reference and no longer runs from this folder.
> The studio is described in `../STUDIO_SPEC.md`. One correction to the text below: the installed `piper-tts` 1.9.0
> is GPL-3.0-or-later, not MIT (see the licence register in the spec).

# Story clips

Makes a 1080x1920, 30 fps, H.264 + AAC short story video from an episode file.

    pip install piper-tts      # once
    python3 build.py episodes/episode-001.json     # writes out/episode-001.mp4 (about 6 minutes)

Needs `ffmpeg` and Node with `playwright` (preinstalled Chromium).
The voice model is downloaded on first run into `voices/` (git-ignored) from huggingface.co.

## How it works
1. `build.py` speaks each phrase separately with Piper, so every phrase's length is exact, and
   joins them with short gaps. Captions (2 to 4 words) are timed inside each phrase's audio span,
   sharing the time by letter count, so phrase starts and ends are exact and the word chunks
   within a phrase are an estimate.
2. `render.js` loads `render.html`, which runs the island's own `island/js/world.js` (read only),
   steps it one frame at a time, pans and zooms over it, draws the graphics, captions and the
   always-on "Made with AI" and series labels (`fx.js`), and pipes frames to ffmpeg.

## Episode file (`episodes/*.json`)
A list of `phrases`. Each has `text` (spoken, numbers spelled out), optional `caption`
(what is shown, e.g. digits), `cam` (`at`: a staff id like `"ceo"` or a tile `[x, y]`, and
`zoom`: `[start, end]`, 0.68 = whole island), optional `signs` (name tags to show), `fx`
(`ledger`, `count`, `niche`, `test`, `test_blocked`, `cost`, `question`) and `act`
(`walk`, `home`, `react`, `send` between staff ids). New graphics scenes go in `fx.js`.
The plain script is also written to `out/<id>.script.txt`.
Keep spoken words around 110 to 140 so the clip lands between 40 and 55 seconds.

## Voice and licence
`en_GB-cori-high` (Piper, rhasspy/piper-voices). Its MODEL_CARD says the dataset is LibriVox
recordings, licence: public domain, so no attribution is required. We still say so here:
voice by the Piper project, trained on LibriVox public-domain recordings. Piper itself is MIT.
(`en_US-ryan-high` was rejected: CC BY-NC-SA. `en_US-lessac-high` was rejected: licence not stated in the card.)

## Fonts and art
Inter (installed on the machine). All visuals are drawn in code; the island art is this
company's own `island/` page.
