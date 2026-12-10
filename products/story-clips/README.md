# Story clips

Original narrated story videos for YouTube Shorts and TikTok: upright 1080x1920, 30 fps, H.264 + AAC in `.mp4`,
a little under three minutes, 420 to 500 spoken words, our own "paper people" look, a synthetic narrator, original
music and a few sound effects.

You write one JSON file (the episode). One command turns it into a finished clip and checks it.

    python3 build.py episodes/demo-studio.json      -> out/demo-studio.mp4

The contract behind everything (file formats, command lines, drawing rules, quality limits) is
[`STUDIO_SPEC.md`](STUDIO_SPEC.md). This README is the short version for someone who starts tonight.

## 1. Your first hour

1. Read section 5 of the spec (the episode file) and open `episodes/_example.json` (every feature once, 76 words)
   and `episodes/demo-studio.json` (a longer one: three characters, four sets, a prop that is not in the library).
2. Copy one to `episodes/<id>.json`. The `id` must equal the file name. Write the narration first, one sentence per
   entry, ids `S1`, `S2` ...
3. See the words numbered, and every name you may use:

       python3 -m studio.episode words episodes/<id>.json
       python3 -m studio.episode vocab episodes/<id>.json

4. Add shots. A shot is `{"at": "S4:door", "set": ..., "cam": ..., "chars": {...}, "props": {...}}`. It starts on that
   word and lasts until the next shot. Cut on the noun (`"at": "S5:$20"`). Only `set`, `time` and `tint` carry over.
5. Check it (under a second), then look at it (a few seconds, no audio needed), then build it:

       python3 build.py --validate   episodes/<id>.json
       python3 build.py --storyboard episodes/<id>.json     -> build/<id>/storyboard/sheet-NN.png  (10 shots a sheet)
       python3 build.py --draft      episodes/<id>.json     -> out/<id>.draft.mp4 (half size, every second frame)
       python3 build.py              episodes/<id>.json     -> out/<id>.mp4 and the quality checks

   Open the sheets with an image viewer or the Read tool and look at every shot before you build. Nobody on staff can
   watch or hear a clip, so the only evidence a clip is good is numbers (the checks) and pictures you looked at.

## 2. The rules the picture lives by (from the spec, section 2)

Faces lead: at least 35% of shots are close-ups (`ecu`, `cu`), at most 15% wide. Every cut shows something new.
A new shot every 1 to 3 seconds (60 to 90 a clip). Captions are one or two words, planned for you. Props carry a few
words of text, never more than about 4 words a second, and text on a prop is written in capitals. Nothing important in
the top 10%, bottom 20% or rightmost 12% of the frame. The validator and planner warn when you break these.

## 3. Commands

| Command | What it does | Time (4 cores) |
|---|---|---|
| `python3 build.py --validate episodes/<id>.json` | checks the file: names, anchors, ranges | under 1 s |
| `python3 build.py --storyboard episodes/<id>.json` | a still per shot on numbered contact sheets; real timing if the voice was built, else an estimate | about 3 s for 28 shots |
| `python3 build.py --draft episodes/<id>.json` | voice, music, mix, half-size picture, cheap checks | see the build report |
| `python3 build.py episodes/<id>.json` | everything, then `studio.qa` | see below |
| `python3 -m studio.qa out/<id>.mp4 --episode episodes/<id>.json` | only the checks and the sheets, on an existing file | about a minute |

Options: `--force` (ignore what is already built), `--workers N` (render processes, default 4), `--no-qa`.

Caching: every step keeps a stamp (a hash of its inputs and its own source), so changing one shot re-renders only the
150-frame chunks it touches, and the voice speaks again only the sentences whose text changed. Changing a narration
sentence changes the timing of everything after it, so the whole picture re-renders. `build/<id>/build_report.json` has
the seconds each step took.

Lower-level commands (all run from this folder): `python3 -m studio.voice episodes/<id>.json`,
`python3 -m studio.music build/<id>/plan.json`, `python3 -m studio.sfx ...`, `python3 -m studio.mix ...`,
`node studio/render/render.js --plan build/<id>/plan.json --out build/<id>/video.mp4`,
`node studio/render/render.js --plan PLAN --stills DIR --times 12.5,13` (stills at given seconds),
`node studio/render/render.js --gallery out/style` (every expression, pose, set, prop on sheets),
`python3 -m studio.ears FILE --episode episodes/<id>.json` (what a speech recogniser hears).

## 4. What a build writes

| Where | What |
|---|---|
| `out/<id>.mp4` | the finished clip. Also `out/<id>.qa.json`, `out/<id>.qa.txt` and `out/<id>.qa/` (a copy of the sheets) |
| `build/<id>/plan.json` | the episode with every default filled in and every time in seconds and frames |
| `build/<id>/narration.wav`, `words.json` | the voice and when each word is spoken (the master clock) |
| `build/<id>/mix.wav`, `mix.json` | voice + music + effects at -14 LUFS, and its measurements |
| `build/<id>/video.mp4`, `render_report.json` | the picture, and where every face, caption and text landed |
| `build/<id>/qa/` | `summary.json` and `summary.txt` (pass or fail per check), `sheet-NN.png` (one frame per shot, taken from the FINAL file, caption words under it), `every2s-NN.png`, `hook.png`, `phone.png`, `captions.json`, `shots.json` |
| `build/<id>/build_report.json` | seconds per step against the budget |

## 5. Reading the quality report

`build/<id>/qa/summary.txt` lists failures first. A **hard** check failing means the clip is not ready (exit code 1);
**warn** means look. Checks: container (H.264 + AAC, 1080x1920, 30 fps, frame count, audio length), shot count and length,
every cut visible, no dead or frozen frames, no black frames, caption timing (never late, at most one frame early) and
placement, head sizes and safe areas and text sizes (from the render report), loudness (-14 LUFS) and true peak,
a clean ending, and the words a speech recogniser hears in the final mix.

What the checks cannot say: whether the voice sounds natural, whether the music is good, whether a face is funny or
a motion feels right. For those, open the sheets in `build/<id>/qa/` (`sheet-NN.png` first, then `hook.png` and
`phone.png`) and look. Write down what you saw. The shareholder is the judge of voice and music.

## 6. Adding a drawing only one episode needs

Put a file next to the episode: `episodes/<id>.assets.js`. It is a plain script with the same rules as a renderer
pack (spec section 7). Example (`episodes/demo-studio.assets.js` draws the school's strange machine; its text is
`"BUTTON 1|BUTTON 2|BUTTON 3|PRICE 1|PRICE 2|PRICE 3"` and its states light a button or show the prices):

```js
(function (S) {
  'use strict';
  S.prop('my_prop', {
    size: [26, 34], anchor: 'bottom', states: ['closed', 'open'], text: { max: 20 },
    draw: function (c, o) {
      if (!o.held) S.contact(c, 28);                                         // soft shadow on the floor
      S.shape(c, S.pal.sky, function () { S.rr(c, -13, -30, 26, 30, 7); });  // fill + the house outline
      S.text(c, o.text, -9, -22, 18, 11, { color: S.pal.ink });             // text fitted into a box
    }
  });
})(window.Studio);
```

Rules: units (1 unit = 1/100 of an adult), draw only through the `S.` helpers, palette colours only (`S.pal`),
`S.rand('seed')` instead of `Math.random`, write the registration call as `S.prop('name',` on one line (the validator
finds names by reading the file as text, so do not write such a call inside a comment), everything that moves is a
function of `o.t` or `o.T`. Then use it in the episode as `"props": {"my_prop": {"text": "...", "state": "open"}}`.
Look at it: `node studio/render/render.js --plan build/<id>/dry/plan.json --stills DIR`, or add it to a pack
(`studio/render/packs/<theme>.js`) if every episode should have it. New sets, hair, accessories, costumes and effects work
the same way (`S.set`, `S.hair`, `S.accessory`, `S.costume`, `S.effect`).

Library today: 24 sets, 56 props, 13 hair styles, 13 accessories, 11 costumes, 16 effects, 26 expressions, 19 poses,
17 actions (`python3 -m studio.episode vocab`). Prop text that is smaller than 48 px on a full frame fails the check:
on a busy prop (a vending machine) use a close `insert` shot of it.

## 7. Licences (everything used, from spec section 10)

Only software and models whose licence allows public, monetised videos. Nothing here is uploaded or posted by the code.

| What | Used for | Licence |
|---|---|---|
| Kokoro-82M v1.0 ONNX, built-in voices (`af_heart` is the house narrator) | narration | Apache-2.0 (model card: "license: apache-2.0") |
| `kokoro-onnx` | runs Kokoro | MIT |
| `espeakng-loader` / espeak-ng | turns text into phonemes | not yet read (spec section 10 is still open; espeak-ng is usually GPL-3.0, which covers the tool, not the audio) |
| faster-whisper `small.en`, `faster-whisper`, `ctranslate2` | checking only, never in a clip | MIT |
| FluidR3 GM soundfont | every music instrument | MIT ("I hereby release Fluid under the MIT license") |
| fluidsynth | plays the notes | LGPL-2.1+ |
| Inter and Inter Display | captions and prop text | SIL OFL 1.1 |
| ffmpeg 6.1.1 with libx264 | encoding, measuring | GPL (we run it and publish only its output) |
| Playwright and Chromium | draw the frames | Apache-2.0 |
| numpy, soundfile, mido, pillow, onnxruntime, jsonschema | libraries | BSD-3, BSD-3, MIT, MIT-CMU, MIT, MIT |
| ElevenLabs (shareholder's own voice `Wr8yiIbcbo8AudNTJeJm`, model `eleven_v4`), through its web API | narration | the shareholder's paid ElevenLabs plan (commercial use); not run locally |
| Piper voices and `piper-tts` | the retired first voice, fallback only | voice data public domain; `piper-tts` GPL-3.0-or-later |

Sound effects are synthesised in numpy; the music is composed in code; every picture is drawn in code. No third-party
art, music or samples. Never clone or imitate a real person's voice.

## 8. The narrator (voice engines)

`voice.engine` in an episode picks the engine. The studio's own default (`house`) is the free Kokoro voice. The shareholder's
chosen narrator is their own ElevenLabs voice, used by `episodes/the-tag.json`:

    "voice": { "engine": "elevenlabs", "voice": "Wr8yiIbcbo8AudNTJeJm", "model": "eleven_v4" }

and, per narration sentence, `"direction": "excited"` (sent as `[excited]` before the sentence), `"after": "pause"` (sent as
`[pause]` after it) and `"paragraph_after": true` (a blank line). Run `python3 -m studio.tts_elevenlabs plan episodes/<id>.json`
to see the exact text, its size and whether it is already in the cache. `say`, `speed`, `gap` and `pause_after` do nothing here.

**Every ElevenLabs request spends the shareholder's monthly characters.** One request per episode, the whole narration. Everything
that comes back is kept in `build/_elevenlabs_cache/` (not tracked by git) under a hash of voice, model, settings and the exact
text, so the same text is never paid for twice; changing one word of one sentence changes the text, and the next build is a new
request. Before a request the build prints how many characters it will spend and what the account has left; it refuses more than
6,000 in one build unless you run the voice step yourself with `python3 -m studio.voice episodes/<id>.json --max-chars N` first (the
full build then finds it in the cache), and it
prints what was really spent afterwards. Nothing in the tools reads or stores an API key: the network proxy adds it.
`python3 -m studio.tts_elevenlabs seed ...` puts audio that was already paid for into the cache.

Check word timing against an independent recogniser: `python3 -m studio.align --compare episodes/<id>.json`.

## 9. What git tracks

Tracked: `build.py`, `studio/` (code), `episodes/*.json` and `*.assets.js`, `STUDIO_SPEC.md`, this README, `out/*.mp4`,
`out/*.mp3` (auditions), the style sheets and reports in `out/`, `legacy/`.
Never tracked (see `.gitignore`): `build/` (scratch), `models/` (downloads from huggingface.co only), `.venvs/`,
`*.wav`, `*.mid`, `__pycache__/`. Nobody commits or pushes from the studio tooling; the person who owns the repo does.

| Folder | What is in it |
|---|---|
| `episodes/` | one `<id>.json` per episode (start from `_example.json`), plus an optional `<id>.assets.js` |
| `stories/` | the story team's work. Not part of the studio code |
| `studio/` | voice, music, sound effects, mix, renderer, quality checks |
| `out/` | finished `.mp4` files, voice auditions, quality reports, style sheets |
| `legacy/` | the first pipeline (island villagers seen from far away). Retired, kept for reference |

## 9. Known limits

Nobody has heard the voice or the music, or watched a clip play; every judgement so far rests on measurements and on
single frames. Motion (blinks, shakes, transitions, walk cycles) is unjudged. Kokoro cannot stress a word, so emphasis
reaches the captions only. See the hand-back notes of each track and section 12 of the spec.
