# Studio spec

The contract between everyone who builds the story-clip studio. Version 1, written by the studio architect on
10 December 2026. If you are building a module, read sections 3, 4 and 6 and the sections named for your track.
If you are writing an episode, read section 5 and copy `episodes/_example.json`.

**If this spec is wrong or unclear:** build your side to match what it says, and report the problem in your
hand-back. Do not quietly do something else: four other people are building against these same words.

| Section | For whom |
|---|---|
| 1. What a finished clip is | everyone |
| 2. What the reference teaches: readability rules | render track, storyboard artists, quality checks |
| 3. Layout and ownership | everyone |
| 4. Ground rules | everyone |
| 5. The episode file | storyboard artists, and anyone who reads `plan.json` |
| 6. Module contracts: command lines and file formats | every track |
| 7. Renderer plug-ins and drawing conventions | render track, pack authors |
| 8. Performance targets | render track, integration |
| 9. Quality checks | integration, and every track for its own output |
| 10. Licence register | voice track, anyone who adds a model or a tool |
| 11. Inherited code: what was kept and what is wrong with it | voice and music tracks |
| 12. What is not known yet | the CEO |

---

## 1. What a finished clip is

- Upright **1080x1920, 30 frames a second, H.264 video with AAC audio, in `.mp4`**.
- A little under three minutes: **420 to 500 spoken words**, one narrator, first person. Hard limit 179 seconds.
- Picture: close-up shots of our own cartoon characters ("paper people") with very readable faces, in ordinary
  places, with props that carry a few words of text. **A new shot every one to three seconds: 60 to 90 shots.**
  Captions show one or two words at a time, timed to the voice.
- Sound: a natural-sounding narrator; original music that follows the story (builds, lifts at the turn, drops out
  before the last line, ends cleanly); a few sound effects; mixed so the voice is always clear.
- A small "Made with AI" tag, on for the first three seconds unless the episode says otherwise.

The shareholder's verdict on the first sample (tiny villagers seen from far away, Piper voice, no music): "The clip
sucks. The voiceover is bad. We need other voiceovers. No music is not great either. We need to add music."
Everything below exists to answer those four sentences.

---

## 2. What the reference teaches: readability rules

The shareholder pointed to a channel of avatar story shorts. I looked at three images of its public preview frames:
a sheet of 36 frames from different videos, a strip of six frames in a row from one video, and one frame at full
size. We learn its **readability and shot rhythm**. We do **not** imitate its look: no blocky characters, no
borrowed faces, assets, logos or art from any company.

What is in those images (counted by eye on the sheets; nobody measured pixels except where a number is given):

- **Faces are big.** In 8 of the 36 frames a head is about a third of the frame height or more. About half of the
  rest are one or two figures from the knees up. Only about 7 of 36 are wide views.
- **Expressions are huge and simple.** Eyes are plain dark ovals. A shocked mouth is a red hole about a quarter
  of the face. I could tell shock, anger and joy apart on a sheet where each frame is only 200 pixels wide.
- **Every frame is a different shot.** The six frames in a row from one video are: a contract filling the screen,
  an over-the-shoulder hand-over of a toy, a low wide view of a figure in the sky above a crowd, an over-the-shoulder
  view of a marked test paper, a shocked close-up, a laughing close-up. Six cuts, six framings, six subjects.
- **Props state the premise in a few words.** 9 of the 36 frames carry text inside the picture: a contract
  ("TEN THOUSAND DOLLARS FOR YOUR LITTLE SISTER'S FAVORITE TOY."), a sign ("SPEED LIMIT: 12"), a poster
  ("SKATE OR DIE"), odds floating over heads ("1 in 1,000,000", "1 in 2").
- **Captions are one or two words.** Of 36 captions, 31 are one word, 4 are two words, 1 is three. White with a
  dark outline, lower case as spoken, with the key word in capitals ("DAYS", "LITTLE"). They sit at about 74% of
  the frame height (measured: 268 of 360 pixels on the sheet, 1435 of 1920 on the full frame) and never on a face.
- **The word and the picture agree.** On the full-size frame the caption says "toy" and the toy is the brightest
  thing on screen, just above the word.
- **Backgrounds stay out of the way.** Sky, grass, plain walls. The face is the lightest large shape with the
  darkest marks on it.

Rules our studio must meet, and where each one is checked:

| # | Rule | Checked by |
|---|---|---|
| R1 | **Faces lead.** At least 35% of shots are `ecu` or `cu`; at most 15% are `wide`. In a `cu` the head is 33% to 50% of the frame height (table in 5.7). | planner warning (episodes of 40 shots or more); render report (9.3) |
| R2 | **Every cut shows something new.** Two shots in a row may not have the same place, framing, people and faces. | validator warning |
| R3 | **Cut every 1 to 3 seconds.** No shot under 0.4 s. A shot over 3.2 s gets a warning, over 4.5 s a stronger one. 60 to 90 shots in an episode. | planner |
| R4 | **Expressions read small.** Every expression must be told apart from every other when the whole character is 120 px tall, and on a contact sheet 300 px wide. A shout or shock mouth is at least 30% of the head height; each eye at least 12%. Dark features on a light face. | expression gallery, looked at (9.4) |
| R5 | **Props carry the premise in few words.** Text limits per prop (5.10). On a prop insert, no more than 4 words per second of shot. Text never smaller than 48 px on a full-size frame. | validator, planner, render report |
| R6 | **Captions are one or two words**, as written, key word in gold capitals, and never on a face. | planner builds them (5.9); render report (9.3) |
| R7 | **Cut on the noun.** When the narration names a thing or a person, cut to it on that word (`"at": "S5:$20"`). | storyboard artist; reviewer looks at the sheets |
| R8 | **Backgrounds are quieter than faces.** Sets are flat, a little lighter and less saturated than characters, with no pure white and no large dark areas behind a head. Coral and gold are saved for what the story is about. | stage wash (7.5), set gallery, looked at |
| R9 | **No dead frame.** Something moves in every frame: a blink, breathing, a slow camera drift. | frame-difference check (9.3) |
| R10 | **Nothing important under the platforms' buttons.** Keep faces, prop text and captions out of the top 10%, the bottom 20% and the right 12% of the frame. | render report (9.3) |

Our captions sit higher than the reference's (64% against 74%): that is the CEO's art direction, and it keeps them
clear of the bottom 20%.

---

## 3. Layout and ownership

```
products/story-clips/
  STUDIO_SPEC.md                 this file
  README.md                      a short pointer to this file
  build.py                       one command to build an episode
  episodes/
    _example.json                the worked example (section 5)
    _example.assets.js           drawings only that episode needs (section 7)
    <id>.json                    one per episode
    <id>.assets.js               optional
  stories/                       the story team's. NOT part of the studio. Do not touch
  studio/
    __init__.py                  shared constants: paths, 1080x1920, 30 fps, 48 kHz
    episode.py                   reads, checks and times episode files (the only reader of the hand-written file)
    episode.schema.json          JSON Schema of the episode file
    vocab.json                   every name and colour the studio knows (one source for Python and JavaScript)
    voice.py  align.py  ears.py  tts_<engine>.py        voice track
    music.py  sfx.py  mix.py                            music track
    render/
      render.js                  the Node driver
      stage.html  stage.js       the page and the frame loop
      characters.js  camera.js  captions.js
      sets.js  props.js          the core sets and props
      packs/<theme>.js           more sets, props, hair, accessories, costumes, effects
    qa.py                        quality checks and contact sheets
  out/                           finished .mp4 files, auditions, quality reports
  build/                         scratch. build/<id>/ per episode, build/_cache/ shared. Never tracked
  models/                        downloaded models. Never tracked
  .venvs/                        one Python environment per voice engine that needs its own. Never tracked
  legacy/                        the first pipeline. Retired, kept for reference
```

| Owner | Files | May also write to |
|---|---|---|
| **Architect** | `STUDIO_SPEC.md`, `README.md`, `.gitignore`, `studio/__init__.py`, `studio/episode.py`, `studio/episode.schema.json`, `studio/vocab.json`, `episodes/_example.json`, `episodes/_example.assets.js`, `legacy/` | |
| **Voice track** | `studio/voice.py`, `studio/align.py`, `studio/ears.py`, `studio/tts_*.py` | `models/`, `.venvs/`, `out/auditions/`, `build/_cache/voice/` |
| **Music track** | `studio/music.py`, `studio/sfx.py`, `studio/mix.py` | `out/auditions/sfx/`, `out/auditions/music/` |
| **Render track, core** | `studio/render/render.js`, `stage.html`, `stage.js`, `characters.js`, `camera.js`, `captions.js` | `build/_gallery/` |
| **Render track, packs** | `studio/render/sets.js`, `studio/render/props.js`, `studio/render/packs/*.js` (one author per pack file) | `build/_gallery/` |
| **Integration** | `build.py`, `studio/qa.py` | `out/<id>.mp4`, `out/<id>.qa.*`, `out/<id>.qa/` |
| **Storyboard artists** | `episodes/<id>.json`, `episodes/<id>.assets.js` | |
| **Story team** | `stories/` | |

Rules of ownership:

1. **Edit only your own files.** If you need a change in someone else's file, say so in your hand-back.
2. **`studio/vocab.json` and `studio/episode.py` belong to the architect.** A track that needs a new core name, a
   new field or a changed default asks for it. Until then: packs can add sets, props, hair, accessories, costumes
   and effects without touching either file (section 7).
3. **`build.py` is a skeleton** written by the architect so that `--validate` works on day one. Integration owns it
   and may rewrite it, as long as the commands in 6.6 keep their meaning.
4. `out/episode-001.mp4` is the first sample the shareholder saw. The island's records point at it. Leave it.

---

## 4. Ground rules

**Money, network, licences.**

- Spend nothing. No paid services or APIs, no accounts, no sign-ups, no uploads or posts. No git commit or push.
- Package registries (PyPI, npm, apt) work. **Model files come only from `huggingface.co`** (served from
  `us.aws.cdn.hf.co`). If a download is refused, stop that step and report the host. No mirrors, no retries elsewhere.
- Use only software and models whose licence allows public, monetised videos. Read the licence in the model card or
  the package, quote the line, and add a row to section 10 (the voice track owns new rows; tell the architect).
- Never clone or imitate a real person's voice. Built-in or openly licensed synthetic voices only.
- No third-party art, characters, music or samples. The one exception is a licensed instrument soundfont
  (FluidR3 GM, MIT, already installed). Everything visual is drawn in our code.

**Nobody on staff can hear or watch.** Every statement about quality must rest on a number you measured or on
frames you extracted and looked at with the Read tool. When something cannot be judged, say so in plain words.

**How modules run.**

- The working directory is always `products/story-clips/`. Python modules run as `python3 -m studio.<name> ...`,
  the renderer as `node studio/render/render.js ...`. `build.py` does exactly this.
- Import shared constants from `studio` (`ROOT`, `BUILD`, `OUT`, `MODELS`, `FPS`, `WIDTH`, `HEIGHT`,
  `SAMPLE_RATE`, `SAMPLES_PER_FRAME`, `build_dir(id)`). Do not compute your own paths from `__file__`.
- Exit code 0 means the outputs named in section 6 exist and are valid. 1 means failure, with a message that names
  the file and the reason. 2 means wrong usage.
- Print progress lines if you like; print **one summary line last** with the numbers that matter (seconds of
  audio, loudness, frames, time taken).
- Write only inside `build/<id>/`, `build/_cache/` and the places listed for you in section 3. Temporary files go
  in `build/<id>/tmp/`.
- **Be repeatable.** The same inputs give the same output. Seeds come from the plan, never from the clock.
  No `Math.random`, no `Date.now`, no unseeded `random` or `numpy.random`.
- **Do not redo finished work.** Keep a stamp (a hash of your inputs and of your own source files) beside your
  output and skip the work when it matches. `--force` ignores stamps.
- Python 3.13 has numpy, soundfile, mido, pillow, onnxruntime, kokoro-onnx, faster-whisper, piper-tts and
  jsonschema. There is **no scipy and no librosa**. An engine that needs packages which clash with these gets its
  own environment in `.venvs/<engine>/`.
- Node 22 has Playwright and Chromium. `require('playwright')` works from any folder and `chromium.launch()`
  needs no options. Never install Playwright or browsers.

**Numbers everyone shares.**

| | |
|---|---|
| Picture | 1080 x 1920, 30 frames a second, square pixels |
| Sound | 48 000 Hz, 16-bit PCM `.wav`. One frame is exactly 1600 samples |
| Length | every `.wav` and the video of one build have the same length: `frames` frames = `frames * 1600` samples |
| Time | seconds from the first frame of the clip, as decimal numbers. Frame `f` covers `f/30` up to `(f+1)/30` |
| The master clock | the narration. `sentences.json` and `words.json` say when every word is spoken; everything else follows |

---

## 5. The episode file

`episodes/<id>.json` is written by hand. It is JSON, with two kindnesses: `// comments` and trailing commas are
allowed. `studio/episode.py` is the only code that reads it. It reports every mistake at once, with the line number,
the shot and the field:

```
_example.json: ERROR   line 59  shot 5 (at S4) field chars.me: unknown word "suprised". Did you mean "surprised" or "upset"? ...
_example.json: ERROR   line 46  shot 2 (at S1:Grandma) field at: the anchor "S1:Grandma": the word "Grandma" is not in S1. Its words are: 1:On  2:my  3:ninth  4:birthday,  5:Grandpa ...
```

Three commands for the person writing one:

```
python3 build.py --validate episodes/<id>.json         check it. Exit 0 = good
python3 -m studio.episode words episodes/<id>.json     every sentence with its words numbered
python3 -m studio.episode vocab episodes/<id>.json     every name you may use, packs and your assets file included
```

### 5.1 The smallest episode

```json
{
  "meta": { "id": "tiny", "title": "Tiny" },
  "narration": [ "I lost my tooth.", "Then I found it — in my sandwich." ],
  "cast": { "me": {} },
  "shots": [
    { "at": "S1", "set": "bedroom", "chars": { "me": "sad" } },
    { "at": "S2", "chars": { "me": "shock" } },
    { "at": "S2:sandwich", "cam": "insert", "props": { "plate": {} } }
  ]
}
```

That is a valid episode. Everything not written has a default: a close-up when there is one character, a slow
camera drift, the house narrator, warm music that drops out before the last sentence. The full worked example,
with every feature used once, is `episodes/_example.json` (76 words, 15 shots).

Top level: `meta`, `narration`, `cast`, `shots` are required. `voice`, `music`, `sfx` are optional. A field whose
name starts with `_` is ignored (use it to park something), except inside `cast`, `chars` and `props`, where the
keys are names. Most blocks also accept a `"note"` for humans.

### 5.2 `meta`

| Field | Type | Values | Default |
|---|---|---|---|
| `id` | text | lower-case letters, digits, `-`, `_`. **Must equal the file name** without `.json`. Becomes `out/<id>.mp4` | required |
| `title` | text | | required |
| `ai_tag` | text | `intro` (first three seconds), `always`, `off` | `intro` |
| `series` | text | free | none |

### 5.3 `voice`

| Field | Type | Values | Default |
|---|---|---|---|
| `engine` | text | the `<engine>` of a `studio/tts_<engine>.py`, or `house` | `house` |
| `voice` | text | a voice of that engine, or `house` | `house` |
| `speed` | number | 0.7 to 1.4 | 1.0 |
| `say` | block | word as written -> how to say it: `{"$20": "twenty dollars", "Nguyen": "win"}` | `{}` |
| `lead` | number | silence before the first word, 0 to 1 s | 0.2 |
| `tail` | number | time after the last word, 0.3 to 3 s | 1.2 |
| `gap` | number | one fixed pause between sentences, 0 to 2 s | natural pauses |
| `model` | text | `elevenlabs` engine only: the model id | `eleven_v4` |
| `settings` | block | `elevenlabs` engine only: `voice_settings` sent with the request (`stability`, `similarity_boost`, `style`, `speed`, `use_speaker_boost`) | none sent |
| `sent_text` | text | `elevenlabs` engine only: a text file sent instead of the text built from the narration | built from the narration |

`house` means "the narrator the studio chose after the auditions". The voice track sets it in one place in
`studio/voice.py`. Episodes should not name a voice unless they need a different one.

**The `elevenlabs` engine** (`studio/tts_elevenlabs.py`) is the shareholder's chosen narrator: `"voice": {"engine": "elevenlabs",
"voice": "<voice id>", "model": "eleven_v4"}`. Here `voice.voice` is the ElevenLabs voice id. The whole narration is ONE request
(`/v1/text-to-speech/<id>/with-timestamps`), so `speed`, `gap`, `say`, and a sentence's `pause_after` and `speed` are ignored (the
validator warns); the delivery comes from directions in square brackets, set per sentence (5.4). Every request costs the
shareholder's characters, so the module keeps a cache (`build/_elevenlabs_cache/`, key = hash of voice id, model, settings, output
format and exact text: the same text is never requested twice), prints the characters it will spend and the account's allowance
before a real request, refuses over 6,000 characters per build unless the command line says `--max-chars N`, and prints the
characters actually spent afterwards. `python3 -m studio.tts_elevenlabs plan episodes/<id>.json` shows hit or miss and spends nothing.

The left side of `say` is **one word exactly as written in the narration**, punctuation left off. Captions always
show the written word; the voice says the right side.

### 5.4 `narration`

An ordered list. One entry is one sentence: one call to the voice, one breath. Each entry is a block, or just text.

| Field | Type | Values | Default |
|---|---|---|---|
| `id` | text | `S` and a number, optionally one letter: `S7`, `S7a` | `S` + position in the list |
| `text` | text | what the captions show. Stars mark stress: `I *never* got it back.` | required |
| `pause_after` | number | 0 to 3 s of silence after this sentence | a natural pause, 0.22 to 0.35 s |
| `emphasis` | list | words of this sentence, by text or by number: `["never"]` or `[2]` | the starred words |
| `say` | block | like `voice.say`, for this sentence only | `{}` |
| `speed` | number | 0.7 to 1.4, multiplies `voice.speed` | 1.0 |
| `direction` | text | `elevenlabs` engine only: a delivery tag placed before the sentence. `"excited"` is sent as `[excited] ` (letters, spaces, comma, hyphen; the brackets are added) | none |
| `after` | text | `elevenlabs` engine only: a tag placed after the sentence, such as `"pause"` or `"long pause"`, sent as ` [pause]` | none |
| `paragraph_after` | true/false | `elevenlabs` engine only: a blank line between this sentence and the next | false |

- Give sentences ids (`S1`, `S2` ...). Shots point at them. To add a sentence later without renumbering, use a
  letter: `S7a` goes between `S7` and `S8`. An id is a name, not a position.
- Write numbers and symbols the way they should be **shown** (`$20`), and add a `say` entry for how they are spoken.
- An emphasised word is shown in gold capitals and gets its own caption. How much the voice can stress it depends
  on the engine (section 12).
- **Words are counted one way everywhere** (`studio.episode.split_words`): split at spaces; a piece with no letter
  or digit (a lone dash, `...`) belongs to the word before it. `"it — in"` is two words: `it —` and `in`.
- More than 30 words in one sentence gets a warning: split it.

### 5.5 Anchors: saying when

An anchor names a moment on the narration. Shots, sound cues, music cues, overlays, effects and actions use them.

| You write | It means |
|---|---|
| `"S4"` | the first word of sentence S4 |
| `"S4:3"` | the third word of S4. `"S4:-1"` is its last word |
| `"S4:door"` | the word "door" in S4 (capitals and punctuation do not matter). `"S4:door#2"` is the second "door" |
| `"S4:end"` | the end of S4's last word |
| `"S4:door+0.3"`, `"S4-0.2"` | any of the above, plus or minus seconds (5 at most) |
| `12.5` or `"@12.5"` | 12.5 seconds from the start of the clip |
| `"+1.5"` | in a shot's `at` only: 1.5 seconds after the previous shot starts |
| `"start"`, `"end"` | the start or end of the shot (in overlays and effects) or of the clip (in music) |

Prefer a word by its text: it survives when someone edits the sentence, and the file reads like the story.
A word made only of digits must be given by number (`"S5:9"`), because `"S5:20"` means word 20.

**A shot starts two frames before its word** (0.067 s), because a cut that arrives late feels wrong and a cut
that arrives early feels right. Sound cues, music cues, overlays and actions land exactly on the word.

### 5.6 `cast`

A block of characters, keyed by id. The id is what shots use (`me`, `mom`, `mr_patel`).

| Field | Type | Values | Default |
|---|---|---|---|
| `name` | text | shown nowhere unless a label uses it; for humans and reports | the id, capitalised |
| `age` | text | `child`, `teen`, `adult`, `elder` | `adult` |
| `skin` | text | `pale`, `light`, `tan`, `olive`, `brown`, `deep`, or a hex colour | `tan` |
| `hair` | text or block | `"style colour"`, for example `"bob auburn"`, or `{"style": "bob", "color": "auburn"}` | `"short brown"` |
| `outfit` | text or block | `"top bottom"` or `"top bottom shoes"` colours, or `{"top": .., "bottom": .., "shoes": ..}` | a different top for each character, `navy`, `grey_dark` |
| `accessory` | text or list | one accessory, two at most: `"glasses"` or `["glasses", "mustache"]` | none |
| `costume` | text | what they wear, drawn in the outfit colours | `tee` |
| `height` | number | 0.8 to 1.2 | 1.0 |

Characters are told apart by outline first: age, hair shape, one accessory. Then by colour. The validator warns
when two characters share age, hair style and accessory, or the same top colour. Colours are palette names (5.10)
or hex. Animals and objects that act are props (ask a pack author for a `cat`).

### 5.7 `shots`

An ordered list. A shot starts at its anchor and lasts until the next shot starts. The first shot starts at 0.

| Field | Type | Values | Default |
|---|---|---|---|
| `at` | anchor | when the shot starts (5.5) | required |
| `set` | text or block | a set name, or `{"name": "classroom", "board": "MATH TEST"}` for sets with options | **carries over** from the shot before. The first shot must name one |
| `time` | text | `day`, `dusk`, `night` | **carries over**; starts as `day` |
| `tint` | text | `none`, `warm`, `cold`, `sad`, `danger`, `dream`, `flashback` | **carries over**; starts as `none` |
| `cam` | text or block | framing, move, focus: see below | by content: see below |
| `chars` | block | character id -> how they are in this shot: see below | nobody |
| `props` | block | prop name -> its text, or a block: see below | none |
| `overlays` | list | labels, big words, counters, meters: see below | none |
| `fx` | text, block or list | effects: see below | none |
| `transition` | text | how the shot arrives: `cut`, `fade`, `dip_black`, `flash`, `whip_left`, `whip_right` | `cut` |
| `sfx` | text or list | sounds that play when the shot starts: `"whoosh"`, `"knock -3"`, or blocks as in 5.8 | none |
| `cap` | text | where captions go: `auto`, `low` (72% height), `off` | `auto` |
| `id` | text | a name for this shot, so later shots can copy it | none |
| `like` | text | `"prev"` or the `id` of an earlier shot: start from that shot's camera, characters and props | nothing copied |
| `note` | text | for humans | |

**Only three things carry over from shot to shot: `set`, `time`, `tint`.** Everything else is written per shot,
or copied on purpose with `like`.

**`like`.** `"like": "prev"` (or a shot id) copies that shot's camera, characters and props. What you then write
replaces parts of the copy: `"chars": {"me": "sad"}` changes only the face of `me` and keeps the pose, place and
held prop; `"chars": {"mom": null}` takes `mom` out; a `cam` that names a framing keeps the old focus but not the
old move. Actions, the talking flag, overlays, effects, sounds and transitions are never copied.

**`cam`: the camera.** Words in a line, or a block.

```
"cam": "cu"                                   a close-up of the only (or first, or talking) character
"cam": "cu push on mom"                       framing, move, who
"cam": "ots on grandpa over me"               over my shoulder, looking at grandpa
"cam": "insert snap"                          the first prop fills the frame, the camera snaps in
"cam": {"frame": "cu", "move": "push", "on": "mom", "tilt": -3}
```

| Field | Values | Default |
|---|---|---|
| `frame` | `ecu`, `cu`, `medium`, `wide`, `ots`, `insert` (also accepted: `extreme_close_up`, `close_up`, `over_shoulder`, `prop_insert`) | one character: `cu`. Two or more: `medium`. No character but a prop: `insert`. Nothing: `wide` |
| `move` | `drift`, `static`, `push`, `pull`, `pan_left`, `pan_right`, `shake`, `snap` (also: `push_in`, `pull_out`, `pan`, `zoom`) | `drift` |
| `on` | a character or prop of this shot, or `all` | `medium`/`wide` with several characters: `all`. `insert`: the first prop. Otherwise the talking character, else the first |
| `over` | for `ots` only: whose shoulder we look over | the other character |
| `tilt` | -12 to 12 degrees | 0 |

What each framing means on screen. Head size is the head of the `on` character as a share of the frame height;
this is what the renderer must produce and what the render report is checked against.

| Framing | What it is | Head height (allowed range) | Eye line, from the top |
|---|---|---|---|
| `ecu` | extreme close-up: eyes and mouth; the top of the hair may leave the frame | 0.56 (0.50 to 0.62) | 0.30 |
| `cu` | close-up: head and shoulders | 0.40 (0.33 to 0.50) | 0.33 |
| `medium` | one to three figures, whole body or cut at the knees | 0.21 (0.17 to 0.26) | 0.27 |
| `wide` | establishing shot: the place and where everyone stands | 0.10 (0.07 to 0.13) | 0.40 |
| `ots` | over the shoulder: the `over` character is a dark back-of-head and shoulder shape in a bottom corner, no face | 0.30 (0.26 to 0.36) | 0.32 |
| `insert` | prop insert: the prop fills up to 78% of the usable width or 42% of the height; its text is the picture | none | prop centre at 0.38 |

With `on: all` the camera fits everyone listed (zooming out from the table's size as far as needed). `medium` and
`wide` must show every prop of the shot completely. The picture is composed around **x = 47% of the width**, not
the true centre, because the right 12% belongs to the platforms.

Moves: `drift` is a slow push of 3% with a slight sway, so no frame is dead. `static` holds still (the characters
still blink and breathe). `push` goes in 12% over the shot; `pull` comes out 12%. `pan_left` / `pan_right` travel
40 units across the set. `shake` is half a second of decaying shake, then drift. `snap` starts 15% wide and snaps
in within five frames, then drifts: use it on a prop with text or on a face at the moment of shock.

**`chars`: who is in the frame.** A block: character id -> a line of words, or a block.

```
"chars": { "me": "sad" }
"chars": { "me": "shock+sweat arms_up left", "mom": "angry hands_hips right talk" }
"chars": { "me": "determined kneel holds:coin", "dad": "smug jump@S4:3" }
"chars": { "grandpa": { "expr": "teary", "pose": "sit", "look": "down", "action": { "do": "slump", "at": "S8:two" } } }
```

In the line form the words can come in any order; each word belongs to exactly one list, so there is no confusion.

| Field (block form) | In a line | Values | Default |
|---|---|---|---|
| `expr` | `shock`, `sad+tears` | an expression (5.10), plus any extras joined with `+` | `neutral` |
| `pose` | `arms_up` | a pose (5.10) | `hold` when holding something, else `stand` |
| `pos` | `left`, `x:-40` | `far_left` (-75), `left` (-28), `center` (0), `right` (28), `far_right` (75), or a number of units | by count and order: 1 -> 0; 2 -> -28, 28; 3 -> -50, 0, 50; 4 -> -75, -25, 25, 75 |
| `face` | `faces_left`, `faces_right`, `front`, `back_view` | `left`, `right`, `front`, `back` | alone: `front`. With others: toward them |
| `depth` | `near`, `mid`, `far` | how close to the camera: `far` is smaller and paler | `mid` |
| `action` | `jump`, `jump@S4:3` | an action (5.10), or a list. `{"do": "jump", "at": "S4:3"}` waits for a word | none; starts with the shot |
| `holds` | `holds:letter` | a prop of this shot, or a prop type (then one is made) | nothing |
| `talk` | `talk` | `true` / `false`: the mouth moves with the narrated words of this shot | `false` |
| `look` | `looks:mom` | `left`, `right`, `up`, `down`, `camera`, or a character or prop of this shot | where they face |
| `scale` | `scale:0.8` | 0.3 to 2.0 | 1.0 |

Positions are in **units**: one unit is one hundredth of an adult's height, measured across the set from its
centre. In a `medium` shot about 108 units fit across the frame; in a `wide` shot about 240.

**`props`.** A block: a name -> the text on the prop, or a block. If the name is a prop type you can leave `type` out.

```
"props": { "sign": "SPEED LIMIT 12" }
"props": { "contract": { "type": "paper", "text": "CONTRACT\nTEN THOUSAND DOLLARS\nFOR YOUR SISTER'S TOY" } }
"props": { "door": { "state": "open", "pos": "far_right" }, "poster": { "text": "SPACE RACE", "pos": [-40, 120] } }
```

| Field | Values | Default |
|---|---|---|
| `type` | a prop type (5.10, packs, or your assets file) | the prop's name |
| `text` | the **exact** text shown. `\n` forces a new line. Each type has a length limit | none |
| `pos` | a place name, a number of units across, or `[x, y]` with `y` units above the floor | held: in the hand. Otherwise the first free place of 0, 45, -45, 75, -75 |
| `state` | a state of that type: `open`, `closed`, `on`, `off` ... | the type's first state |
| `slot` | `floor`, `wall`, `table`, `sky`, `held` | the type's own |
| `scale` | 0.2 to 4 | 1.0 |

A character holds a prop with `holds:<name>`. Text on props is drawn exactly as written, in the house lettering,
fitted to the prop. Write it in capitals.

**`overlays`.** Things drawn over the scene, under the captions. A list of blocks; the first key says what it is.

| You write | What it is | Other fields |
|---|---|---|
| `{"label": "1 in 2", "on": "me"}` | a small card floating over a head or a prop (18 characters at most) | `on` (required; default the first character), `color` |
| `{"words": "THREE DAYS LATER"}` | big on-screen words (28 characters at most) | `style`: `title`, `stamp`, `shout`, `whisper`; `pos`: `top`, `center` |
| `{"counter": [0, 10000], "prefix": "$"}` | a number that counts from the first value to the second | `prefix`, `suffix`, `decimals` (0 to 2), `title` (14 characters), `on`, `color` |
| `{"meter": [0.2, 0.9], "title": "TRUST"}` | a bar that moves between two levels, each from 0 to 1 | `title`, `on`, `color` |

Every overlay also takes `at` and `until` (anchors; default: the whole shot). A counter or meter runs from its
`at` to its `until`. Without `on`, counters, meters and words sit in the upper part of the frame, below the top 10%.

**`fx`: effects.** `"fx": "rain"`, `"fx": "glow on jar"`, `"fx": ["flash", {"type": "darken", "strength": 0.4}]`.
Block fields: `type` (5.10), `on` (a character or prop), `color`, `strength` (0 to 1), `at`, `until`.

### 5.8 `music` and `sfx`

```json
"music": {
  "tempo": 96,
  "sections": [ ["S1", "playful"], ["S7", "tense"], ["S9", "warm"] ],
  "cues": [ ["S6", "sting"], ["S9", "lift"], ["S10:end", "drop_out"], ["S12:end+0.1", "end"] ]
},
"sfx": [ "S3:coins cash", { "at": "S6:nothing", "sound": "hit", "gain": -3 }, "S12:end ding -6" ]
```

`music` may be a block, one mood name (`"music": "mystery"`), or `null` for no music.

| Field | Type | Values | Default |
|---|---|---|---|
| `sections` | list | `[anchor, mood]` pairs or `{"at": .., "mood": ..}`. A mood lasts until the next section | one section, `warm` (with a warning) |
| `mood` | text | short for one section from the start | |
| `cues` | list | `[anchor, cue]` pairs or `{"at": .., "cue": ..}` | see below |
| `tempo` | number | 50 to 180 beats a minute | the first mood's own tempo |
| `key` | text | `"D"`, `"F#"`, `"Am"` | the first mood's own key |
| `seed` | whole number | changes the tune, not the shape | derived from the episode id |
| `level` | number | -12 to +6 dB against the house level | 0 |

Moods: `playful`, `mystery`, `tense`, `sad`, `warm`, `triumph`, `sneaky`, `calm`, `none` (silence).

| Cue | What the music does |
|---|---|
| `build` | starts a rise that peaks at the next cue |
| `lift` | lifts: fuller, brighter, higher. Put it on the turn of the story |
| `sting` | one short accent |
| `drop_out` | falls silent within a quarter of a second, and stays silent until `resume`, `lift` or `end` |
| `resume` | comes back in |
| `end` | the final chord lands here, rings, and is silent before the clip ends |

If you write no `drop_out`, the music drops out at the end of the second-to-last sentence. If you write no `end`,
the final chord lands a tenth of a second after the last word. So with no cues at all the last line is spoken over
silence and the clip ends on one chord. If you write no `lift`, you get a warning.

`sfx` entries: `"<anchor> <sound>"`, `"<anchor> <sound> <gain in dB>"`, or a block with `at`, `sound`, `gain`
(-24 to +12, default 0) and `pan` (-1 left to 1 right, default 0). The anchor is the moment the sound **hits**
(see the table in 6.3). A shot's own `sfx` plays when the shot starts. Use a few: sound effects are seasoning.

### 5.9 `plan.json`: the episode with times

Nobody but `studio/episode.py` reads the hand-written file. Everything after the voice step reads
**`build/<id>/plan.json`**: the same episode with every short form expanded, every default filled in, every colour
as hex, and every anchor turned into seconds and frame numbers. It is plain JSON.

```
python3 -m studio.episode plan episodes/<id>.json          needs build/<id>/words.json (the voice step)
python3 -m studio.episode plan episodes/<id>.json --dry    no audio needed: estimated timing, written to build/<id>/dry/
```

Python code can call `studio.episode.load(path)` (the resolved episode, no times) and
`studio.episode.make_plan(path, dry=False)`.

| Key | Content |
|---|---|
| `version`, `id`, `title`, `ai_tag`, `series`, `file` | from `meta` |
| `timeline_id`, `timing` | the fingerprint of the voice timing this plan was made from, and `real` or `estimate` |
| `fps`, `width`, `height`, `frames`, `duration` | 30, 1080, 1920, the number of frames, `frames / 30` |
| `voice` | `engine`, `voice`, `speed`, `say`, `lead`, `tail`, `gap` |
| `narration[]` | `index`, `id`, `text` (no stars), `emphasis` (word numbers), `pause_after`, `start`, `end` |
| `cast{}` | per id: `name`, `age`, `skin` (hex), `hair {style, color}`, `outfit {top, bottom, shoes}` (hex), `accessories[]`, `costume`, `height` |
| `shots[]` | see below |
| `captions[]` | `text`, `words` (indexes into `words.json`), `key` (true for an emphasised word), `sentence`, `start`, `end`, `f0`, `f1` |
| `music` | `tempo`, `key`, `seed`, `level`, `sections[] {mood, at, start, end}`, `cues[] {cue, at, t, auto}` |
| `sfx[]` | `sound`, `at`, `t`, `gain`, `pan`, `shot` (index, or null), sorted by `t` |
| `stats` | words, sentences, shots, captions, median / longest / shortest shot, words a minute, count of each framing |
| `warnings[]` | everything the validator and planner warned about, as text |

A shot in the plan:

| Key | Content |
|---|---|
| `index`, `n`, `id`, `at` | 0-based index, 1-based number, optional id, the anchor as written |
| `start`, `end`, `f0`, `f1` | seconds, and frames: the shot owns frames `f0` up to but not including `f1` |
| `set {name, ...options}`, `time`, `tint` | after carrying over |
| `cam {frame, move, on, over, tilt}` | all filled in |
| `chars[]` | `id`, `expr`, `mods[]`, `pose`, `x` (units), `depth`, `face`, `look`, `holds`, `talk`, `scale`, `actions[] {do, t}` |
| `props[]` | `id`, `type`, `text`, `state`, `slot`, `x` (units; null when held), `y` (units above the floor, or null = the slot's own height), `scale`, `held_by` |
| `overlays[]` | `type` and its fields, `on`, `start`, `end` (seconds, inside the shot) |
| `fx[]` | `type`, `on`, `color`, `strength`, `start`, `end` |
| `transition`, `cap` | |
| `words [a, b]` | the words of `words.json` spoken during this shot: indexes `a` up to but not including `b` |

**Captions are decided here, once**, so the storyboard, the renderer and the checks agree:

- one word per caption, in the order spoken;
- two words when the first is a short joining word (`a`, `the`, `my`, `I`, `to`, `and` ...), both are in the same
  sentence, neither is emphasised, nothing is punctuated between them, they are spoken less than 0.25 s apart, and
  together they are 13 characters or fewer;
- the text is the word as written, without quotes, commas, full stops, colons or dashes; `?`, `!`, `$`, `%` and
  apostrophes stay; an emphasised word is in capitals and `key` is true;
- a caption appears on the frame in which its first word starts (never late, at most one frame early) and stays
  until the next caption appears, or 0.35 s after its last word ends, whichever comes first.

### 5.10 The names you can use

Everything here is in `studio/vocab.json`, which is the single source for Python and JavaScript. Capitals and
hyphens are forgiven (`Close-Up` works). `python3 -m studio.episode vocab` prints the live lists.

**Sets** (12, every one must exist): `void` (one flat colour, for inserts and dramatic close-ups), `bedroom`,
`kitchen`, `living_room`, `front_door` (outside a house), `classroom`, `school_hall` (lockers), `cafeteria`,
`office` (a desk, for a principal or a boss), `street`, `park`, `shop`.

**Props** (26). The number is the most characters of text; the bracket lists the states, the default first.
`note` (40), `paper` (90), `letter` (60) [closed/open], `sign` (28), `poster` (36), `banner` (30),
`phone` (48) [on/off/buzz], `laptop` (60) [open/closed], `book` (20) [closed/open], `box` (16) [closed/open],
`gift` [closed/open], `backpack`, `key`, `coin` (4), `cash` (8), `clock` (5), `calendar` (14),
`door` (14) [closed/open], `table`, `chair`, `cup` (8), `plate` [empty/full], `ball`, `trophy` (12),
`lamp` [on/off], `vending_machine` (14) [on/off/broken].

**Hair styles** (12): `short`, `crop`, `side_part`, `spiky`, `curly`, `afro`, `bob`, `long`, `ponytail`, `pigtails`,
`bun`, `bald`. **Hair colours:** `black`, `brown`, `chestnut`, `auburn`, `ginger`, `blonde`, `grey`, `white`, `blue`, `pink`.

**Accessories** (12): `glasses`, `cap`, `beanie`, `bow`, `headband`, `scarf`, `tie`, `headphones`, `backpack`,
`crown`, `mustache`, `beard`. **Costumes** (10): `tee`, `hoodie`, `shirt`, `dress`, `suit`, `apron`, `uniform`,
`pajamas`, `coat`, `overalls`.

**Expressions** (26). Each must be told apart from all the others at 120 px (rule R4).

| Name | Eyes | Brows | Mouth and extras |
|---|---|---|---|
| `neutral` | open ovals | level | short line |
| `happy` | open | relaxed | closed smile |
| `grin` | happy arcs | raised | wide open smile with a white strip of teeth |
| `laugh` | squeezed shut | raised | big open laugh, head tipped back |
| `smug` | half closed | one raised | smirk to one side |
| `love` | huge, two highlights | raised | small open smile, blush |
| `proud` | closed | relaxed | pleased smile, chin up |
| `determined` | narrowed | low, angled in | firm straight line |
| `thinking` | looking up and aside | one raised | small, off centre |
| `suspicious` | narrowed, looking sideways | low and level | tight line |
| `worried` | wide | raised in the middle | small wavy line |
| `scared` | very wide, tiny pupils | high | small open "o", trembling |
| `shock` | huge | shot up | a huge open oval, at least 30% of the head |
| `sad` | lowered | raised in the middle | curve down |
| `teary` | wet, tear pools on the lower lids | raised in the middle | wobbly line |
| `cry` | shut, curved down | raised in the middle | wide open wail, streams of tears |
| `angry` | narrowed | low, angled in | curve down showing teeth |
| `rage` | narrowed | low, angled in | huge open shout, face flushed coral |
| `shout` | open | raised | huge open mouth (calling out, not angry) |
| `embarrassed` | looking away | uneven | wavy line, strong blush |
| `disgust` | one squinted | uneven | zigzag, tongue out |
| `tired` | half closed, bags under them | drooping | small flat line |
| `relieved` | closed | relaxed | soft open sigh, a small puff of air |
| `blank` | dots | none | flat line (deadpan) |
| `wink` | one shut, one open | one raised | small smile |
| `asleep` | shut lines | relaxed | small open, "z" marks |

Also accepted: `smile` (happy), `surprised` / `shocked` (shock), `afraid` (scared), `mad` (angry), `furious`
(rage), `crying` (cry), `nervous` (worried), `confused` (thinking), `sleepy` (tired), `deadpan` (blank), `yell`
(shout), `upset` (sad).

**Face extras** (join with `+`): `tears` (streams), `sweat` (one drop at the temple), `blush`, `sparkle` (stars in
the eyes), `gloom` (dark lines over the forehead, face greyed), `vein` (anger mark at the temple), `pale` (colour
drained from the face).

**Poses** (19): `stand`, `hold` (one hand forward, holding), `arms_up`, `arms_crossed`, `hands_hips`, `point`,
`wave`, `shrug`, `facepalm`, `hands_face` (both hands on the cheeks), `think` (hand at the chin), `fists`,
`reach`, `hug`, `sit`, `kneel`, `lie`, `cower`, `run`.

**Actions** (17), each a short motion that starts with the shot or on its word: `walk_in`, `walk_out` (0.6 s),
`run_in`, `run_out` (0.3 s), `pop_in` (0.2 s), `jump` (one hop, 0.4 s), `bounce` (three small hops), `shake`
(tremble, 0.7 s), `freeze` (all movement stops and the colour drains until the shot ends), `nod`, `shake_head`,
`turn_away`, `turn_to`, `lean_in`, `slump`, `fall`, `spin`.

**Effects** (10): `flash`, `glow`, `rain`, `confetti`, `darken`, `spotlight`, `speed_lines`, `snow`, `sparkles`, `vignette`.

**Sounds** (14): `whoosh`, `swish`, `pop`, `ding`, `sparkle`, `hit`, `thud`, `knock`, `click`, `tick`, `buzz`,
`bell`, `cash`, `riser`.

**Colours.** `ink` #16243F, `navy` #24365C, `cream` #FFF8EA, `white` #FFFFFF; `teal` #2F9C95, `sand` #EAD7A9,
`coral` #EE6C5B, `gold` #F5B83D, each with `_light` and `_dark`; `sky` #BFE3E6, `leaf` #7DB87A, `leaf_dark`,
`wood` #B98A5E, `wood_dark`, `brick` #C9806B, `plum` #7A5C8E, `rose` #E9A0B4, `grey` #9AA5B1, `grey_light`,
`grey_dark`. Skin: `pale` #F9DCC4, `light` #F1C7A3, `tan` #DDA77B, `olive` #C68E5E, `brown` #9A6841, `deep` #6B4429.

### 5.11 What the validator checks

`python3 build.py --validate episodes/<id>.json` renders nothing and takes well under a second (measured: 0.08 s
for 457 words and 92 shots). It stops on:

- broken JSON, with line and column (a missing comma is named as such); a key written twice in one block;
- unknown fields (with "did you mean"), wrong types, numbers out of range;
- names that do not exist: sets, props, hair, accessories, costumes, effects, expressions, poses, actions, moods,
  cues, sounds, colours. Names from packs and from `<id>.assets.js` count (it scans those files);
- references that point at nothing: a character not in the cast, `on` / `over` / `holds` / `looks` naming
  something not in the shot, an anchor naming a sentence or a word that is not there (it prints the sentence's
  words, numbered);
- shots out of order; a first shot with no set; an over-the-shoulder shot without two characters; a prop insert
  with no prop; prop text over its limit; an `id` that differs from the file name; a `like` that points forward.

It warns about: two shots in a row with the same picture (R2), two characters with the same outline, a `say`
entry that matches no word, a sentence over 30 words, word and shot counts outside 420 to 500 and 60 to 90
(ignore for a demo), no music block. With timing (the planner, real or `--dry`) it also stops on a shot shorter
than 0.4 s, a clip longer than 179 s, a sound after the end; and warns about long shots, text that cannot be read
in the time given (R5), too few close-ups or too many wides (R1), no `lift`.

The JSON Schema (`studio/episode.schema.json`) describes the same hand-written form for editors that can use one.
`python3 -m studio.episode selfcheck` proves that the schema, `vocab.json` and the example agree.

---

## 6. Module contracts

### 6.0 The pipeline

```
episodes/<id>.json
      |  studio.episode (load, check)
      v
  [voice]  ->  build/<id>/narration.wav  sentences.json  words.json        the master clock
      |  studio.episode plan
      v
  build/<id>/plan.json  ------------------------------------------.
      |                 |                  |                      |
   [music]            [sfx]             (waits)                [render]
   music.wav         sfx.wav               |                   video.mp4 (no sound)
      '-----------------+---->  [mix]  ----'                      |
                               mix.wav                            |
                                  '------------  [build.py: mux]  +-->  out/<id>.mp4  ->  [qa]  out/<id>.qa.json
```

Music, sound effects and rendering need only `plan.json`, so they can run at the same time.

Files in `build/<id>/`:

| File | Written by | Format |
|---|---|---|
| `narration.wav` | voice | 48 kHz, **mono**, 16-bit. Voice only, with the lead and tail silence |
| `sentences.json`, `words.json` | voice, through `studio.episode.write_timeline` | 6.1 |
| `voice.json` | voice | its report |
| `plan.json` | `studio.episode` | 5.9 |
| `music.wav`, `music.mid`, `music.json` | music | 48 kHz **stereo** 16-bit; the notes; its report |
| `sfx.wav`, `sfx.json` | sfx | 48 kHz stereo 16-bit; its report |
| `mix.wav`, `mix.json` | mix | 48 kHz stereo 16-bit; its report with measured loudness |
| `video.mp4`, `render_report.json` | render | H.264, no sound; where every face, caption and text landed |
| `chunks/`, `tmp/` | render, anyone | scratch |
| `storyboard/sheet-NN.png`, `storyboard/stills/` | build.py `--storyboard` | contact sheets |
| `dry/sentences.json`, `dry/words.json`, `dry/plan.json` | `studio.episode plan --dry` | estimated timing, for storyboards. Never mixed with the real files |
| `build_report.json` | build.py | seconds per step against the budget |

**Every `.wav` here has exactly `plan.frames * 1600` samples.** Pad with silence or trim; never hand over a file
of another length.

### 6.1 Voice: `studio/voice.py`, `align.py`, `ears.py`, `tts_<engine>.py`

```
python3 -m studio.voice episodes/<id>.json [--force]
    reads   the episode, through studio.episode.load(path)
    writes  build/<id>/narration.wav  sentences.json  words.json  voice.json

python3 -m studio.voice --auditions [--engines a,b] [--voices x,y] [--text FILE]
    writes  out/auditions/<engine>-<voice>.mp3   out/auditions/audition.json   out/auditions/audition.txt

python3 -m studio.ears FILE.wav (--episode episodes/<id>.json | --text "what was said") [--words build/<id>/words.json] [--out report.json]
    listens with a speech recogniser and prints a JSON report (9.1)
```

What the voice step must do:

1. **One call to the engine per narration entry.** Do not split sentences again (the old splitter broke "Mr. Whiskers"
   in two, section 11). The text to speak is `" ".join(studio.episode.spoken_words(ep, sentence))`: the written
   words with the `say` replacements. The speed is `voice.speed * sentence.speed`.
2. **Engines are plug-ins.** `voice.engine` = `kokoro` means `studio/tts_kokoro.py`. Each engine module has:
   ```python
   NAME = "kokoro"
   LICENCE = "Apache-2.0"                       # and a row in section 10
   def voices() -> list[str]: ...
   def synth(text: str, voice: str, speed: float) -> tuple[numpy.ndarray, int]: ...   # float32 mono, its sample rate
   def word_times(text, voice, speed, audio, sr) -> list[tuple[float, float]] | None  # optional: exact times from the engine
   ```
   An engine that needs its own packages lives in `.venvs/<engine>/` and is called as a subprocess by its module.
   `house` is defined in one place: `HOUSE = {"engine": ..., "voice": ...}` at the top of `voice.py`.
3. **Cache each sentence** in `build/_cache/voice/`, keyed by engine, engine version, voice, speed and spoken
   text. Changing one sentence re-speaks one sentence.
4. **Stitch.** `lead` seconds of silence; then each sentence, trimmed to its sound (20 ms of silence at most on each
   side, 5 ms fades); after each sentence its `pause_after`, else `voice.gap`, else a natural pause (0.22 s after
   `!`, 0.27 s after a full stop, 0.32 s after `?`, 0.35 s after `...`); then silence up to the end. The clip length
   is the last word's end + `tail`, rounded up to a whole frame.
5. **Level and format.** Resample to 48 kHz with a proper resampler (ffmpeg's is fine; not linear interpolation).
   Bring the narration to **-20 LUFS** integrated (within 0.5), peak at or below -3 dBFS, by one fixed gain. No noise
   gate, no heavy compression.
6. **Word times that are real** (`align.py`). `words.json` holds one entry for every written word
   (`studio.episode.split_words`). A written word spoken as several (`$20`) gets one entry that spans them all.
   Use, in order of preference: durations from the engine itself; forced alignment; speech-recogniser word times
   mapped onto the written words. The syllable estimate in the inherited `voice.py` is **not** good enough for the
   final clip: measured against the recogniser it is off by 97 ms on average and 246 ms at the 90th percentile.
   Target: median within 50 ms and 90th percentile within 120 ms of an independent recogniser (9.1). Record the
   method in `source`.
   **`elevenlabs`** is a whole-narration engine: it has `synthesize_episode(ep, vcfg, max_chars, verbose)` instead of per-sentence
   `synth`, and `voice.py` calls that when it exists. The alignment gives a time for every sent character; a written word starts at
   its first letter or digit and ends at its last, bracketed text is skipped. The module then (a) moves every time 110 ms earlier
   (measured: the alignment's clock is late), (b) gives a word that the model squeezed into a few ms after a direction the time of
   the space after it, (c) puts word edges on the real silences of the audio next to them. Decoded to 48 kHz mono, first word at
   `voice.lead`, one fixed gain to -20 LUFS (peak at or below -3 dBFS), exactly `frames * 1600` samples.
7. **Write the two timing files only through** `studio.episode.write_timeline(ep, sentence_times, word_times,
   folder, timing="real", source="...", voice={...})`. It checks the order and the counts and produces exactly:

```json
// sentences.json
{ "version": 1, "episode": "_example", "timeline_id": "fa9748bb25", "timing": "real", "source": "engine_durations",
  "fps": 30, "frames": 873, "duration": 29.1, "sample_rate": 48000, "samples": 1396800, "lead": 0.2, "tail": 1.2,
  "voice": { "engine": "kokoro", "voice": "af_heart", "speed": 1.0 },
  "sentences": [ { "index": 0, "id": "S1", "text": "On my ninth birthday, Grandpa gave me an empty jar.", "start": 0.2, "end": 3.524 } ] }

// words.json: the same header, then
  "words": [ { "index": 0, "sentence": 0, "sid": "S1", "n": 1, "word": "On", "start": 0.2, "end": 0.361 } ]
```

   `index` counts from 0 across the clip; `sentence` is the sentence's index; `n` is the word's number inside its
   sentence, from 1 (the number anchors use); `word` is the word as written. Words never overlap, each lies inside
   its sentence, and a sentence's `start` and `end` are its first word's start and its last word's end.
8. `voice.json`: per sentence the spoken text, seconds, words a minute, cache hit; the engine, voice, licence line;
   the timing source; total seconds of speech.
9. **Auditions** are for the shareholder, who can hear. Speak the same paragraph (about 60 words, with a question,
   an exclamation and quoted speech) in every candidate, write an `.mp3` each, and a table with what we *can*
   measure: seconds, words a minute, word error rate, the misheard words, pitch spread in semitones, longest pause,
   clipping, licence. Say in the table that nobody here heard them.

`ears.py` is the studio's measuring instrument in place of ears. It keeps the recogniser (faster-whisper
`small.en`, in `models/whisper/`, already downloaded) and reports: the words heard, word error rate against the
script (after normalising numbers and punctuation), each misheard word, the recogniser's own word times, and, given
a `words.json`, the median and 90th-percentile difference between our word starts and the recogniser's. The quality
checks run it on `narration.wav` and again on `mix.wav`.

### 6.2 Music: `studio/music.py`

```
python3 -m studio.music build/<id>/plan.json [--force]
    reads   plan.json (music, frames, duration, narration times)
    writes  build/<id>/music.wav  music.mid  music.json
python3 -m studio.music --auditions      writes out/auditions/music/<mood>.mp3 and a sheet of pictures (see 9.2)
```

- **Composed in code, played through FluidR3_GM.sf2 with fluidsynth at 48 kHz.** No loops, no samples, no
  third-party MIDI. The same plan gives the same `music.mid`, note for note.
- **Moods by section** (`plan.music.sections`): all nine moods exist. A change of mood happens on the bar line
  nearest the section start and takes at most one bar. `none` is silence.
- **Cues** (`plan.music.cues`, times in `t`):

| Cue | Must be true of `music.wav` |
|---|---|
| `lift` | lands on a bar line (stretch the bars by at most 4% to make it so). In the 4 s after it the music is at least 2 dB louder or 10% brighter (spectral centroid) than in the 4 s before |
| `build` | a rise over one or two bars that ends on the next cue |
| `sting` | one accent whose attack is within 20 ms of `t` and which is over within 1 s |
| `drop_out` | below -60 dBFS within 0.25 s after `t`, and stays there until `resume`, `lift` or `end` |
| `resume` | back in on the next beat |
| `end` | the final chord's attack is within 20 ms of `t`. After it nothing new starts. Below -60 dBFS for the last 0.15 s of the file |

- **Level:** as composed, about -20 LUFS (within 2), peak at or below -3 dBFS, not ducked. Ducking is the mix's job.
- `music.json`: tempo and key per section, the seed, bars, each cue with the time it actually landed, loudness, peak.

### 6.3 Sound effects: `studio/sfx.py`

```
python3 -m studio.sfx build/<id>/plan.json [--force]
    reads   plan.json (sfx)
    writes  build/<id>/sfx.wav  sfx.json
python3 -m studio.sfx --list
python3 -m studio.sfx --auditions        writes out/auditions/sfx/<sound>.mp3 and a sheet of pictures (see 9.2)
```

- Synthesised in numpy. No samples. All 14 core sounds exist. `NAMES` lists them.
- Each cue of `plan.sfx` is placed so that its **hit point** is within 5 ms of `t`:

| Sound | What it is | Hit point |
|---|---|---|
| `whoosh`, `swish` | air sweep, 0.5 s and 0.2 s, for cuts and fast moves | its loudest moment (the middle) |
| `riser` | 1.5 s rise | its end |
| `pop`, `click`, `tick`, `thud`, `hit` | short percussive sounds, from light to heavy | the attack |
| `ding`, `bell`, `cash`, `sparkle` | soft bell; school bell; till; rising chimes | the first attack |
| `knock` | three knocks | the first knock |
| `buzz` | a phone vibrating twice | the start |

- A sound cut off by the end of the clip fades out over 20 ms. A cue is never an error because of where it falls.
- Levels are set per sound against a voice at -20 LUFS (a table in `sfx.py`), plus the cue's `gain`; `pan` moves it.
  Peak of `sfx.wav` at or below -3 dBFS.
- `sfx.json`: each cue with sound, time, peak level.

### 6.4 Mix: `studio/mix.py`

```
python3 -m studio.mix build/<id>/plan.json [--force]
    reads   narration.wav  music.wav  sfx.wav  words.json  plan.json
    writes  build/<id>/mix.wav  mix.json
```

- The voice is in the centre and is never moved in time.
- **The music ducks under speech.** Speech spans come from `words.json` (words closer than 0.35 s count as one
  span). While someone speaks the music is at least 16 dB below the voice (target 18). In a pause of 0.6 s or more
  it may come up to 10 dB below. It gets out of the way within 80 ms and comes back over 0.4 to 0.7 s.
- Sound effects are never louder than 4 dB below the voice.
- **Loudness:** -14.0 LUFS integrated (within 0.5); true peak at or below -1.0 dBTP.
- **One fixed gain plus a peak limiter. No automatic loudness riding.** ffmpeg's `loudnorm` silently switches from
  "linear" to "dynamic" when the peak ceiling is in the way; the only soundtrack the old code built went through
  that switch and its loudness range fell from 6.7 to 2.7 LU (section 11). If you use `loudnorm`, read its report and
  fail unless it says `Normalization Type: Linear`. The loudness range of `mix.wav` must be at least 70% of the
  range before the final gain.
- `mix.json`: `lufs`, `true_peak_db`, `lra`, `voice_rms_db`, `music_under_voice_db`, `music_in_pauses_db`,
  `gain_db`, `normalization` ("linear"), `samples`.

### 6.5 Render: `studio/render/`

```
node studio/render/render.js --plan build/<id>/plan.json --out build/<id>/video.mp4
                             [--workers 4] [--scale 0.5] [--step 2] [--frames A-B] [--force]
    reads   plan.json, and words.json beside it (same timeline_id)
    writes  the video (no sound) and build/<id>/render_report.json

node studio/render/render.js --plan PLAN --stills DIR [--at 0.6]       one image per shot: DIR/shot-001.jpg ...
node studio/render/render.js --plan PLAN --stills DIR --times 12.5,13   images at given seconds: DIR/t-012.500.jpg
node studio/render/render.js --gallery build/_gallery                  every registered thing, on sheets (9.4)
node studio/render/render.js --registry                                JSON list of every registered name, to stdout
node studio/render/render.js --check-determinism --plan PLAN           draws 30 frames twice in shuffled order, compares
```

The video: H.264 High profile, `yuv420p`, 1080x1920, 30 fps constant, exactly `plan.frames` frames, no audio
stream, keyframe every 60 frames with closed groups, about CRF 20 with preset `medium`, BT.709 tags, `+faststart`.
`build.py` copies this stream into the final file without re-encoding it, so this encode is the final quality.

How it must work:

1. **A frame is a pure function of (plan, words, frame number).** `Studio.draw(f)` can be called for any frame, in
   any order, on any worker, and gives the same pixels. No state is carried from frame to frame. The old renderer
   stepped a live simulation and could not be split; this is why it is retired.
2. **Render in chunks of 150 frames, whatever the number of workers.** Workers take chunks from a queue; each
   chunk goes to its own encoder and becomes `build/<id>/chunks/c0000.mp4`; the chunks are then joined without
   re-encoding. Because the chunk size is fixed, the result does not depend on how many workers ran. A chunk whose
   stamp matches is not rendered again, so a crash or a one-shot edit costs minutes, not the whole render.
3. **Get frames out of the page with `canvas.toDataURL('image/jpeg', 0.92)`, not `page.screenshot`.** Measured on
   this machine (section 8): 49 against 27 frames a second with four workers.
4. `--scale 0.5` renders 540x960. `--step 2` draws every second frame and shows each twice (still 30 fps in the
   file). Together they are the draft. Layout is computed at full size and scaled, so a draft is the same picture.
5. **Fonts:** wait for `document.fonts`, then check that Inter Display at weight 900 is really available, and stop
   with an error if it is not. A silent fallback font would change every caption.
6. **Nothing from outside:** no network, no images, no web fonts. `render.js` hands the page `studio/vocab.json`
   as `window.STUDIO_VOCAB`, then the plan and the words, then loads `stage.js`, `characters.js`, `camera.js`,
   `captions.js`, `sets.js`, `props.js`, every `packs/*.js` in alphabetical order, and last the episode's
   `<id>.assets.js` if there is one. Inside the page `Math.random` and `Date.now` throw.
7. **Draw order of a frame:** far layer, mid layer, floor, contact shadows, wall props, characters and floor props
   (sorted by depth, then left to right), held props, near layer, time-of-day and tint grade, lights, world effects,
   paper grain, overlays, screen effects, captions, the AI tag.
8. **Life:** every character blinks (every 2.5 to 4.5 s, a seeded pattern per character, four frames a blink) and
   breathes (0.6 units up and down, three seconds a cycle) in every shot, including `static`. A character with
   `talk` opens its mouth on each word of the shot for 60% of the word's length.
9. **Captions** (`captions.js`) draw `plan.captions` exactly: which words, which frames. Style: Inter Display,
   weight 900, 104 px, shrunk to fit 820 px wide, never under 72 px; white; an `ink` outline 16 px wide with round
   joins; a soft `ink` shadow below. Centre x = 508 px (47%), centre y = 64% of the height. A caption pops in from
   112% to 100% size over four frames. A `key` caption is gold `#FFC83D` and pops from 118%. **A caption never
   covers a face:** if its box touches the feature box of any visible face, move it to 72%; `cap: low` forces 72%;
   `cap: off` hides captions for the shot. Each caption's final place goes in the render report.
10. **The AI tag:** the words "Made with AI", Inter 600 at 24 px, cream on an `ink` pill at 60% opacity, 46 px
    high, top left at x = 48, y = 204 (just under the top 10%). `intro`: frames 0 to 89, then fades over 10 frames.
    `always`: every frame. `off`: never.
11. **Transitions** happen in the first frames of the arriving shot and must also be pure functions of the frame
    number: `fade` (8 frames, the shot before held on its last frame underneath), `dip_black` (5 frames out of
    `ink`; the shot before also goes to `ink` over its last 5), `flash` (white, fading over 3 frames), `whip_left` /
    `whip_right` (6 frames of sideways streak).
12. **Time of day and tint** are applied by the stage to the whole scene after it is drawn (7.5). Packs draw in
    daylight colours only.

`render_report.json`, so that picture rules can be checked without anyone watching:

```json
{ "plan": "build/_example/plan.json", "timeline_id": "...", "frames": 873, "scale": 1, "seconds": 41.2,
  "shots": [ { "n": 1, "frame": 26, "framing": "medium", "px_per_unit": 9.1,
               "faces": [ { "id": "me", "head": [212, 330, 310, 286], "features": [248, 420, 238, 150], "head_share": 0.149 } ],
               "texts": [ { "what": "prop jar", "text": "FILL ME", "box": [400, 700, 220, 90], "font_px": 61 } ],
               "captions": [ { "text": "On my", "box": [330, 1170, 356, 118], "font_px": 104, "y_share": 0.64, "moved": false } ],
               "warnings": [] } ],
  "warnings": [] }
```

Boxes are `[x, y, width, height]` in full-size pixels, taken at the shot's 60% frame. `features` is the box around
eyes, brows and mouth.

### 6.6 `build.py`

```
python3 build.py episodes/<id>.json                 voice, plan, music, sfx, mix, render, mux, checks -> out/<id>.mp4
python3 build.py --validate   episodes/<id>.json    studio.episode validate. No audio, no rendering
python3 build.py --storyboard episodes/<id>.json    stills and contact sheets -> build/<id>/storyboard/sheet-NN.png
python3 build.py --draft      episodes/<id>.json    half size, every second frame -> out/<id>.draft.mp4
    options   --force   --workers N   --no-qa
```

- Runs each module with exactly the command lines above, stops at the first failure and names the step and its owner.
- **The final file:** `ffmpeg -i video.mp4 -i mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000
  -ac 2 -t <frames/30> -movflags +faststart out/<id>.mp4`. The picture is not encoded a second time.
- **`--storyboard`** needs no audio and takes under two minutes. If `build/<id>/words.json` exists and still
  matches the narration it uses the real timing, otherwise the estimate (`plan --dry`; on the example the estimate
  was 29.1 s against 28.6 s with the real voice, and no sentence was off by more than 0.55 s). Then `render.js
  --stills`, then `python3 -m studio.qa sheets`. **Sheet format:** 10 shots a sheet, 5 across and 2 down; each still
  300x533; under each: the shot number, its anchor, its length, its framing and move, and the caption words spoken
  during it; a header with the episode id, the sheet number and whether the timing is real or estimated. A
  90-shot episode is 9 sheets of about 1580x1330 px, small enough to look at one by one.
- **`--draft`** is the same pipeline with `--scale 0.5 --step 2`, a faster encoder setting, and only the cheap checks.
  Its picture goes to `build/<id>/video.draft.mp4`, so a draft never replaces a full render.
- Writes `build/<id>/build_report.json` with the seconds each step took and whether the total met the budget (section 8).

### 6.7 `studio/qa.py`

```
python3 -m studio.qa check out/<id>.mp4 --plan build/<id>/plan.json [--draft]
    writes  out/<id>.qa.json   out/<id>.qa.txt   out/<id>.qa/sheet-NN.png  hook.png  phone.png
    exit    0 when every hard check passes, 1 otherwise
python3 -m studio.qa sheets --plan PLAN --stills DIR --out DIR       contact sheets from stills (the format in 6.6)
```

What it checks is section 9.

---

## 7. Renderer plug-ins and drawing conventions

Six kinds of thing can be added without touching the core: **sets, props, hair styles, accessories, costumes,
effects.** A pack (`studio/render/packs/<theme>.js`) adds them for every episode. An assets file
(`episodes/<id>.assets.js`) adds them for one episode. Both are plain scripts with the same rules.

### 7.1 A tiny example

This is `episodes/_example.assets.js`. It was run against a stand-in for the API below (it parses, registers
`jar`, and its drawing code uses only the helpers listed here). It has not been drawn by a real renderer yet.

```js
(function (S) {
  'use strict';
  S.prop('jar', {
    size: [26, 34],            // width, height in units
    anchor: 'bottom',          // (0, 0) is the middle of its base; up is negative y
    states: ['empty', 'full'],
    text: { max: 20 },         // longest text this prop can show
    draw: function (c, o) {
      var P = S.pal;
      if (!o.held) S.contact(c, 28);                                         // soft shadow on the floor
      S.shape(c, P.sky, function () { S.rr(c, -13, -30, 26, 30, 7); });      // glass: flat fill + the house outline
      if (o.state === 'full') {                                              // coins: flat shapes, no outline
        var r = S.rand('jar-coins');
        for (var i = 0; i < 14; i++) {
          var x = -9 + r() * 18, y = -4 - r() * 14;
          S.flat(c, i % 3 ? P.gold : P.gold_dark, function () { c.arc(x, y, 2.6, 0, Math.PI * 2); });
        }
      }
      S.shadow(c, function () { S.rr(c, 3, -30, 10, 30, 7); });              // the one soft shadow shape, on the right
      S.shape(c, P.wood, function () { S.rr(c, -10, -34, 20, 5, 2); });      // lid
      if (o.text) {
        S.shape(c, P.cream, function () { S.rr(c, -10, -23, 20, 13, 2); });  // paper label
        S.text(c, o.text, -9, -22, 18, 11, { color: P.ink });                // fitted text in the house lettering
      }
    }
  });
})(window.Studio);
```

### 7.2 Registering

```js
S.set(name, def)   S.prop(name, def)   S.hair(name, def)   S.accessory(name, def)   S.costume(name, def)   S.effect(name, def)
```

- `S` is `window.Studio`. A file is one `(function (S) { ... })(window.Studio);` and leaves nothing else behind.
- **Write the call as `S.<kind>('name',` with the name as plain quoted text on the same line.** The validator
  finds names by reading the file as text. For the same reason, do not write such a call inside a comment.
- Names are lower-case with underscores. Registering a name twice is an error that names both files.
- A pack starts with a comment: who owns it and what is in it.

| Kind | `def` | Drawn in |
|---|---|---|
| **set** | `far(c,o)`, `mid(c,o)`, `floor(c,o)`, optional `near(c,o)`, optional `lights(c,o)`; `size: [width, height]` in units; `table_y` (height of table tops, default 38); `options` (names of options the episode may pass, such as `board`) | stage units. (0, 0) is the centre of the set at the line where the characters' feet stand |
| **prop** | `size: [w, h]`; `anchor`: `bottom`, `center` or `grip`; `slot`: `floor`, `wall`, `table`, `sky`, `held`; optional `states: [...]`; optional `text: {max: N}`; `draw(c,o)` | stage units, (0, 0) at the anchor |
| **hair** | `back(c,o)` (behind the head), `front(c,o)` (over it) | head space |
| **accessory** | `slot`: `head`, `face`, `chin`, `neck`, `back`; `draw(c,o)` | head space for `head`, `face`, `chin`; torso space for `neck`, `back` |
| **costume** | optional `back(c,o)` (behind the body: a hood, a cape), `front(c,o)` (over the torso), `sleeves`: `top` or `skin`, `legs`: `bottom` or `skin` | torso space |
| **effect** | `layer`: `world` or `screen`; `draw(c,o)` | `world`: stage units, under the grade. `screen`: 1080x1920 pixels, over everything but captions |

What `o` holds:

| Field | Meaning |
|---|---|
| `o.t`, `o.T`, `o.f` | seconds since the shot started; seconds since the clip started; the frame number. **Everything that moves is a function of these** |
| `o.k` | for effects: 0 to 1, how far through its time |
| `o.time` | `day`, `dusk`, `night` (for `lights`, and for props that glow) |
| `o.state`, `o.text`, `o.held`, `o.scale` | for props |
| `o.color` | hair: the hair colour. Effects and overlays: the colour asked for, or null |
| `o.colors` | costumes: `{top, bottom, shoes, skin}` |
| `o.opt` | sets: the options from the episode (`{"board": "MATH TEST"}`) |
| `o.strength`, `o.target` | effects: 0 to 1; the box `{x, y, w, h}` of the thing it is `on`, or null |
| `o.rand` | the same as `S.rand` |

### 7.3 Coordinates and units

- **One unit is one hundredth of an adult's standing height.** Everything in the world is drawn in units:
  characters, props, sets. A door is about 110 units tall, a phone 8 by 14, a table top 38 above the floor.
- **x grows to the right, y grows downward** (as on a canvas). Up is negative: the top of an adult's head is at
  y = -100, the floor at y = 0.
- The context `c` arrives already moved, scaled and (for a character facing left) mirrored. Draw as if the thing
  faces right. Do not call `setTransform` or `resetTransform`. Balance every `save` with a `restore`.

| Body | Height | Head height | Head as a share |
|---|---|---|---|
| `child` | 74 | 34 | 46% |
| `teen` | 88 | 38 | 43% |
| `adult` | 100 | 42 | 42% |
| `elder` | 94 | 40 | 43% |

The figure (drawn by `characters.js`): a large rounded head, a short pear-shaped body, stubby arms and legs,
mitten hands. Not blocky; nothing like any existing franchise.

- **Head space** (hair, head / face / chin accessories): (0, 0) is the centre of the head. The head is 100 wide
  and 92 high, whatever the age: x from -50 to 50, y from -46 to 46. `S.headPath(c)` traces its outline.
  **Keep out of the face zone** (x from -36 to 36, y from -14 to 40): eyes, brows and mouth live there.
  A hair style must change the outline of the head: reach at least 6 units beyond it somewhere.
- **Torso space** (costumes, neck / back accessories): (0, 0) is the base of the neck; the torso is 100 wide at
  its widest and 100 from neck to hip. The core draws the body, arms and legs in the outfit colours; a costume
  adds what makes it a hoodie or an apron.
- **Sets** are 800 units wide by default (x from -400 to 400), so there is room to pan. Characters stand between
  x = -200 and 200. The wall meets the floor at **y = -14** (so feet stand a little in front of the wall); the
  floor runs down to y = +120. Keep the floor plain: captions sit over it.

Three depth layers give parallax when the camera moves: `far` moves at 0.3 of the camera's travel, `mid` at 0.7,
the floor with characters and props at 1.0, `near` at 1.3. Use `near` sparingly: one or two low shapes at the
edges, never across the middle.

### 7.4 The helpers: draw only through these

| Helper | What it does |
|---|---|
| `S.pal.<name>` | a palette colour (5.10): `S.pal.teal`, `S.pal.sand_light` |
| `S.tone(color, k)` | the colour a step lighter (k > 0) or darker (k < 0), k from -1 to 1 |
| `S.shape(c, fill, pathFn)` | begins a path, runs `pathFn`, fills it flat, strokes it with **the house outline** |
| `S.flat(c, fill, pathFn)` | the same with no outline: for details inside a shape, and for `far` layers |
| `S.soft(c, fill, pathFn)` | flat fill with the soft outline (0.6 units, `ink` at 30%): for `mid` layers |
| `S.line(c, pathFn)` | a detail line in `ink`, 0.6 of the outline width, round ends |
| `S.shadow(c, pathFn)` | **the one soft shadow shape**: `ink` at 14%, no outline |
| `S.contact(c, width)` | the soft oval shadow where a thing meets the floor |
| `S.rr(c, x, y, w, h, r)` | adds a rounded rectangle to the path |
| `S.blob(c, x, y, w, h)` | adds the studio's rounded "pebble" shape (rounder than an oval, softer than a box) |
| `S.text(c, str, x, y, w, h, opts)` | text fitted into a box, in the house lettering. `opts`: `color`, `align`, `lines` |
| `S.light(c, x, y, r, color, alpha)` | a glow. Only inside `lights` and effects |
| `S.sky(c, o)` | the sky for the time of day. Only in a `far` layer |
| `S.rand(seed)` | a repeatable random-number function for that seed text |
| `S.headPath(c)` | the head's outline, in head space |

### 7.5 The rules that make many hands look like one

1. **Outline.** One deep-navy outline (`ink`), made only by `S.shape`. Its width is **1.1 units**, held between
   3 and 12 pixels on a full-size frame so that it neither vanishes in a wide shot nor swells in an extreme
   close-up. Round joins, round ends. Never set `strokeStyle` or `lineWidth` yourself. Characters and props get the
   full outline; `mid` layers the soft one; `far` layers none. That difference is what makes faces pop.
2. **Flat fills.** Palette colours only (`S.pal`, `S.tone`). No gradients, no textures, no blur, no
   transparency, no drop shadows, except through `S.shadow`, `S.contact`, `S.light` and `S.sky`.
3. **One soft shadow shape per object**, on its lower right: the light always comes from the upper left.
4. **Rounded.** Build from `S.rr`, `S.blob` and arcs. Corners on anything larger than 8 units have a radius of at
   least 2. Nothing thinner than the outline.
5. **Few shapes.** It must read when the whole thing is 120 pixels tall: 12 shapes at most for a small prop, 40
   for a set layer, no detail smaller than 2 units.
6. **Sets are quiet.** Draw them in ordinary palette colours; the stage washes each layer toward `cream` for you
   (`far` 18%, `mid` 10%), so do not pre-fade. No pure `white`, and no area darker than `grey_dark` wider than 60
   units where a head can be. **Coral and gold are for what the story is about:** at most 15% of a set.
7. **Daylight only.** Never branch on the time of day to change fill colours. The stage grades the finished scene
   (dusk: a warm multiply at 35%; night: a blue multiply at 55%; then the mood tint). Lamps, windows and screens
   that should glow go in `lights` or use `S.light`, which is drawn after the grade.
8. **Text only through `S.text`**, in capitals, `ink` on a light surface or `cream` on a dark one. The box you
   pass is the box it is fitted to; give text room.
9. **Paper grain is the stage's**, one still pattern per shot at 6%. Do not add your own.
10. **Repeatable.** No `Math.random`, no `Date`, nothing remembered between frames, no images, no fonts, no
    network, no DOM. Randomness is `S.rand('a-fixed-seed')`.
11. **Look at it.** After adding anything: `node studio/render/render.js --gallery build/_gallery`, then open the
    sheets with the Read tool, at full size and at phone size, beside a character. If you cannot tell what it is
    at phone size, it is not finished.

The numbers in rules 1, 6, 7 and 9 are starting values. The render core may tune them, **in one place**
(`stage.js` and `vocab.json` through the architect), after looking at real frames, and must say what changed.

---

## 8. Performance targets

| Command | Target on 4 cores, 15 GB, no GPU |
|---|---|
| `build.py <episode>` for a full three-minute episode, nothing cached | **under 25 minutes** |
| `build.py --draft` | **under 8 minutes** |
| `build.py --storyboard` | **under 2 minutes**, no audio needed |
| `build.py --validate` | under 2 seconds |

What these rest on. All of it was measured on this machine on 10 December 2026:

| Step | Measured | For a 180 s episode (5400 frames) |
|---|---|---|
| Kokoro `af_heart` synthesis | 4.2 s for 18.6 s of speech: 0.23 of real time | about 40 s |
| faster-whisper `small.en` with word times | 6.6 s for 18.6 s: 0.36 of real time | about 65 s per pass |
| Validate and plan | 0.08 s for 457 words and 92 shots | under 1 s |
| Draw and capture a 1080x1920 canvas, 4 pages, `toDataURL` JPEG | 49 frames a second in total (`page.screenshot`: 27) | |
| The same, each page feeding its own x264 (`medium`, CRF 20), chunks of 150, then joined | 600 frames in 22 s: **27 frames a second** | about 3.5 minutes |
| Draft: 540x960, `veryfast` | 93 frames a second | about 1 minute at full frame count |
| Repeatability | same frame bytes and same file bytes on two runs, and with 2 workers instead of 4 | |

The test scene was 260 large filled and outlined curves, a caption and a grain layer per frame. A real shot may
cost several times that, which is what the budget allows for:

| Step | Budget, full | Budget, draft |
|---|---|---|
| Voice and word timing | 5 min | 3 min (cached: seconds) |
| Music, sound effects, mix | 2 min | 1.5 min |
| Render and encode | 13 min: at least **7 frames a second overall** | 2 min |
| Mux and checks | 3 min | 1 min |
| Spare | 2 min | 0.5 min |

So the renderer's own target is: **a full-size frame drawn and captured in 150 ms or less on one worker, on
average.** The render report records its seconds; `build_report.json` records every step.

---

## 9. Quality checks

Nobody can hear or watch, so each check is a number, or a picture somebody must open and look at.
`python3 -m studio.qa check` writes `out/<id>.qa.json` (every check: name, value, limit, pass), `out/<id>.qa.txt`
(the same for a human, failures first) and the sheets in `out/<id>.qa/`. Hard checks fail the build. Each track
also runs the checks for its own output before handing over. Limits are starting values: integration may tighten
them; loosening one needs the CEO.

### 9.1 Voice (on `narration.wav`, with `ears.py`)

| Check | Limit | Hard |
|---|---|---|
| Words the recogniser hears differently from the script | 2% at most; every one listed | yes |
| Our word starts against the recogniser's | median 50 ms, 90th percentile 120 ms | yes |
| Speaking rate, while speaking | 160 to 215 words a minute | warning |
| Pitch spread, 5th to 95th percentile | at least 6 semitones (a flat read scores low) | warning |
| Longest silence inside a sentence | 0.6 s at most | warning |
| Level and peak | -20 LUFS within 0.5; peak at or below -3 dBFS; no clipped samples | yes |
| File length | exactly `frames * 1600` samples; `timeline_id` matches the plan | yes |

What this cannot tell us: whether the voice sounds natural or pleasant. Only the shareholder can. The auditions
exist for that.

### 9.2 Music, effects and mix

| Check | Limit | Hard |
|---|---|---|
| Loudness of `mix.wav` and of the final file's audio | -14.0 LUFS within 0.5 (final file: within 0.7) | yes |
| True peak | -1.0 dBTP or lower | yes |
| Music under the voice, while speaking | 16 dB or more below | yes |
| Recogniser on `mix.wav` | no more than 1.5 points worse than on `narration.wav` | yes |
| Music is there | above -45 dBFS for at least 70% of the time outside `none` sections and drop-outs | yes |
| Each cue landed | `lift`, `sting`, `drop_out`, `end` as defined in 6.2, measured on `music.wav` | yes |
| The end is clean | last 0.15 s of the final audio below -60 dBFS; no sample at full scale | yes |
| Loudness range kept | at least 70% of the range before the final gain; `normalization` is "linear" | yes |
| Each sound effect | its hit point within 5 ms of its cue; never louder than 4 dB below the voice | yes |

For people who cannot hear: `--auditions` for music and effects also writes a sheet of pictures, one row per mood
or sound, with the waveform and a spectrogram, so that "the riser rises" and "the lift is brighter" can be seen.
What this cannot tell us: whether the music is any good as music.

### 9.3 Picture (from the final file, the plan and `render_report.json`)

| Check | Limit | Hard |
|---|---|---|
| Container | H.264 + AAC in mp4; 1080x1920; 30 fps; `frames` video frames; audio and video equal within one frame; 179 s at most | yes |
| Shots | 60 to 90 for a full episode; none under 0.4 s; median 1 to 3 s | yes (counts: warning for demos) |
| Every planned cut is visible | the frame after each cut differs from the frame before (mean absolute difference at least 12 of 255) | yes |
| No dead stretch | no run of more than 10 identical frames inside a shot | yes |
| Head size | the `on` face's `head_share` is inside the framing's range (5.7) | yes |
| Faces in the safe area | every face's `features` box in `ecu`, `cu`, `ots` and `medium` lies inside x 5% to 88%, y 10% to 58% | yes |
| Captions | 1 or 2 words; inside x 5% to 88%; inside y 59% to 70% (or 67% to 78% when moved low); never touching a `features` box; 72 px or larger; each on screen at least 3 frames | yes |
| Text in the picture | 48 px or larger at full size; inside the safe area on inserts | yes |
| Framing mix | 35% or more close-ups, 15% or fewer wides | warning |
| The AI tag | present in frames 0 to 89 for `intro`, in all for `always`, in none for `off` | yes |
| Speed | the render met its budget | warning |

### 9.4 Things that must be looked at

Numbers cannot say whether a face reads. Before a clip is called done, someone opens these with the Read tool and
writes down what they saw:

1. **`out/<id>.qa/sheet-NN.png`**: one frame per shot, taken from the **final file** (not from the renderer),
   with the caption words under it. Every shot: is the face readable, is the caption off the face, is the prop text
   readable, is it a different picture from the one before?
2. **`out/<id>.qa/hook.png`**: the frames at 0, 0.5, 1, 1.5, 2 and 2.5 s. Would a thumb stop?
3. **`out/<id>.qa/phone.png`**: twelve frames at 270x480, the size of a phone in the hand. Can each expression
   still be named?
4. **`build/_gallery/`** (from `render.js --gallery`): every expression on a child and on an adult at 120 px and
   at 400 px; every pose; every hair style, accessory and costume; every set at day, dusk and night with a
   character in it; every prop with sample text; every effect. This is also how a pack is reviewed.

The person who built a thing is not the only one who looks at it.

---

## 10. Licence register

Only what is listed here may be used. To add a row, read the licence in the model card or the package itself and
quote it.

| What | Used for | Licence | Where it was read | The line |
|---|---|---|---|---|
| Kokoro-82M v1.0, ONNX export (`onnx-community/Kokoro-82M-v1.0-ONNX`), with its built-in voices | narration (candidate) | Apache-2.0 | `models/kokoro/MODEL_CARD.md`; the base model's card `hexgrad/Kokoro-82M` on huggingface.co, read 10 Dec 2026 | "license: apache-2.0". "This is an Apache-licensed model, and Kokoro has been deployed in numerous projects and commercial APIs." "Kokoro was trained exclusively on **permissive/non-copyrighted audio data** and IPA phoneme labels." "No synthetic audio from open TTS models or "custom voice clones"" |
| `kokoro-onnx` 0.6.1 | runs Kokoro | MIT | the `LICENSE` file inside the installed package | "MIT License / Copyright (c) 2025 github.com/thewh1teagle" |
| `espeakng-loader` 0.2.4 and the espeak-ng it carries | turns text into phonemes for Kokoro | **not read here**: the installed package declares no licence | | The voice track must read it and fill this row. espeak-ng itself is usually GPL-3.0; that would cover the tool, not the audio it helps make |
| faster-whisper `small.en` (`Systran/faster-whisper-small.en`) | checking only; never in a clip | MIT | its model card on huggingface.co, read 10 Dec 2026 | "license: mit" |
| `faster-whisper` 1.2.1, `ctranslate2` 4.9.2 | run the recogniser | MIT | installed package metadata | "License: MIT" |
| Piper voice `en_GB-cori-high` | the rejected first voice; fallback only | dataset: public domain | `models/piper/MODEL_CARD` | "URL: https://librivox.org / License: public domain" |
| `piper-tts` 1.9.0 | runs Piper | **GPL-3.0-or-later** | installed package metadata | "License: GPL-3.0-or-later" (the old README said MIT; that was wrong for this version). We run it as a tool and ship none of it |
| FluidR3 GM soundfont (`/usr/share/sounds/sf2/FluidR3_GM.sf2`) | every instrument in the music | MIT | `/usr/share/doc/fluid-soundfont-gm/copyright` | "I hereby release Fluid under the MIT license, as described in COPYING." |
| fluidsynth 2.3.4 | plays the notes | LGPL-2.1+ | `/usr/share/doc/fluidsynth/copyright` | "License: LGPL-2.1+" |
| Inter and Inter Display | captions, prop text | SIL OFL 1.1 | `/usr/share/doc/fonts-inter/copyright` | "License: OFL-1.1" |
| ffmpeg 6.1.1 with libx264 | encoding, measuring | GPL (this build has `--enable-gpl`) | `ffmpeg -L` | "ffmpeg is free software; you can redistribute it and/or modify it under the terms of the GNU General Public License" |
| Playwright 1.63.0 and its Chromium | drawing frames | Apache-2.0 (Playwright) | its `package.json` | "license": "Apache-2.0" |
| numpy, soundfile, mido, pillow, onnxruntime, jsonschema | libraries | BSD-3-Clause, BSD-3-Clause, MIT, MIT-CMU, MIT, MIT | installed package metadata | |

Rejected earlier (from the old README, not re-read): Piper `en_US-ryan-high` (CC BY-NC-SA) and `en_US-lessac-high`
(no licence stated). ElevenLabs is out (its free plan is not for commercial use).

GPL and LGPL tools are fine here because we run them and publish only their output. If the studio itself is ever
given to someone else, look at this table again.

---

## 11. Inherited code: what was kept and what is wrong with it

The engineer who wrote the sound and voice code was stopped mid-task. Nobody had reviewed it. I read all of it,
ran the parts that could be run, and moved it as follows. "Verified" means I reproduced it on 10 December 2026.

**Moved (only paths and imports changed; each file says so at its top):**

| Was | Now | Keep? |
|---|---|---|
| `voice.py` | `studio/voice.py` | A starting point. The Kokoro and Piper wrappers work (verified after the move: it speaks, and nothing was downloaded again). Split them into `tts_kokoro.py` and `tts_piper.py`. Replace the sentence splitter and the word-time estimate |
| `voicecheck.py` | `studio/ears.py` | Keep most of it: the transcribe-and-compare check, the number normaliser, the pitch-spread measure. Add the command line of 6.1 |
| `music.py` | `studio/music.py` | A good base: four moods, a bar grid that lands on a moment, a build, a lift, a final chord, real instruments. Must grow into sections, cues and 48 kHz |
| `sfx.py` | `studio/sfx.py` | Keep the five sounds (each synthesises in under 0.05 s). Nine more are needed, plus the command line |
| `mixer.py` | `studio/mix.py` | Keep the ducking curve idea. Fix the crashes and the loudness step below |
| `voices/` (Piper model) | `models/piper/` | Not deleted. One folder for all downloads |
| `build.py` | `legacy/build.py` | Retired. Mine it for the sentence stitching and the audition table |
| `render.js`, `render.html`, `fx.js`, `README.md` | `legacy/` | Retired with the island picture |
| `episodes/episode-001.json`, `episodes/demo-sound.json` | `legacy/episodes/` | Old format |
| `out/demo-sound.*` | `legacy/out/` | The only measurements of the old sound code |

Left where they were: `out/episode-001.mp4` and its script (the island's records point there), `out/auditions/`
(five Kokoro voices as `.mp3` with a measured table), `models/kokoro/` and `models/whisper/`, `build/` scratch.

**Problems found. Each owner fixes these in their own file.**

Voice (`studio/voice.py`, `studio/ears.py`):

1. **Word times are guesses.** `estimate_word_times` spreads the words over the sound by syllable count. Verified
   against the recogniser on 66 words: off by 97 ms on average and 246 ms at the 90th percentile, which is up to
   seven frames. Captions "timed exactly to the voice" cannot be built on it.
2. **The same function can hang.** It tries every pairing of commas with pauses. Verified: 10 commas take 0.4 s,
   12 take 6.3 s, and each two more multiply that by about sixteen.
3. **The sentence splitter breaks on abbreviations.** Verified: "Mr. Whiskers ran." becomes "Mr." and "Whiskers
   ran.", with a full stop's pause between them; "Dr." and "St." do the same. The new format gives the voice one
   sentence per entry, so the splitter is no longer needed: do not call it.
4. The syllable counter is rough: "beautiful" 4, "everything" 4, "every" 3, "poem" 1. Left-over dead code: an
   unused `tail` in the splitter, and a line in the old `build.py` that reads `... if False else w`.
5. `ears.py` resamples to 16 kHz by straight-line interpolation with no filter. It still scored 0 errors on clean
   speech, but it is not a fair instrument for a full mix with music. Use a real resampler.
6. Its number normaliser turns "$1" into "one dollars" and does not know "1st" or "$5.50", so the recogniser will
   be blamed for words it heard correctly.
7. Any failed download is reported as "refused", whatever the cause. Report the host and the real error.

Music (`studio/music.py`):

8. **One mood and one turning point per piece.** No sections, no drop-out, no sting, no way back in.
9. **The tempo jumps at the turn.** To land a bar line on the turn it stretches the bars on each side. In the only
   piece it has made (in `legacy/out/demo-sound.audio.json`) the music ran at 73 beats a minute before the turn
   and 98 after, for an asked tempo of 78. Short pieces suffer most. The spec allows 4%.
10. **The last chord lands on the narrator's last word**, not after it, and there is no way to ask for silence
    under the last line.
11. It renders at 44.1 kHz; the contract is 48 kHz. `compose` writes `music.mid` into the current folder when given
    no path.
12. Small things: one note is struck twice in the build bar; a bass-octave test can never be false.

Mix (`studio/mix.py`) and the old `build.py`:

13. **The loudness step did the opposite of what the code asks.** It asks ffmpeg `loudnorm` for a "linear" second
    pass and never reads the answer. Verified on the one soundtrack that exists: ffmpeg reported "Normalization
    Type: Dynamic", and the loudness range fell from 6.7 to 2.7 LU. That is automatic gain riding over the whole
    mix, which is exactly the pumping a listener hears as cheap.
14. **Crash with no speech.** Verified: an empty span list raises `IndexError`.
15. **Crash when a sound falls after the end.** Verified: `ValueError` from mismatched lengths.
16. Levels are set from plain RMS, not loudness units; the voice gets no processing at all; each effect is
    synthesised again for every cue.
17. **0.7 s of silence before the first word** (`LEAD` in the old `build.py`). On a Short that is most of the time
    a viewer gives us. The new default is 0.2 s.
18. Captions were grouped in twos to fours. The format now fixes one or two (5.9).

Old renderer (retired, for the record): it stepped the live island simulation one frame at a time, so frames
could not be rendered in parallel or out of order; it used `page.screenshot`; its README gave "about 6 minutes"
for a clip under a minute.

---

## 12. What is not known yet

- **Whether any free voice is good enough.** Kokoro's five auditioned voices score 0% to 1.7% word errors and 5.8
  to 12 semitones of pitch spread, which says they are clear and not flat. It does not say the shareholder will
  like them. The voice track's bake-off and the shareholder's ears decide.
- **How much an engine can stress a word.** Kokoro takes plain text. `emphasis` is guaranteed in the captions; in
  the voice it is "as far as the engine allows", and the voice track should say what it achieved.
- **Whether the paper-people faces read at 120 px.** Nothing has been drawn. Rule R4 and the gallery exist to find
  out early. The proportions and the outline width in section 7 are a first setting, not a tested one.
- **Real render cost.** The 27 frames a second is for a stand-in scene. If real shots are more than about four
  times heavier, the 13-minute render budget is at risk; the render report will show it on the first real episode.
- **Inter is not a rounded face.** No rounded font is installed. Captions use Inter Display at weight 900 with a
  thick round-joined outline, which softens it. A rounded open-licence font could be added from a package
  registry later; that is a decision for the CEO, and a new row in section 10.
- **The plug-in example has not met a renderer.** `_example.assets.js` runs against a stand-in for the API in
  section 7. The render core should make it draw first, and report any helper that had to change.
- **Estimated timing is an estimate.** On the example it was within 2% for the clip and 0.55 s for the worst
  sentence. Storyboards made with it are for judging pictures, not for judging cuts to the frame.
