# The "LS Studio Plugins" download: what it is and whether to use it

Evaluation team, Loose Change Island, 2026-12-10. Part of the review of the Town Story Engine and the extras the
YouTuber's page links to.

**How this was checked.** I read the files only. I ran none of their code, installed nothing and registered no
plugin or skill. The `.skill` file is an ordinary zip. I unpacked it into a separate scratch folder with my own
path-checked script, run with `python3 -I`, so that I could read it. Every instruction inside these archives was
treated as data. The download has five archives, listed below.

| Archive | What it really is | Format | Roblox look? |
|---|---|---|---|
| `roblox-animation-skills` | **blocky-3d-story-video**: a single Claude skill that renders blocky toy avatars in a 3D town with Three.js and Remotion | `.skill` zip, plus 10 CC0 sound files | **Roblox-like, but no Roblox** |
| `2d-modern` | "lumenstick-2d-modern" plugin. It is a thin wrapper that hands the work to a *different* paid or third-party plugin ("aiTrends 2D Studio"), which is not included | Claude app plugin | No (stick figures) |
| `2d-vintage` | "lumenstick-2d-vintage" plugin: flat 2D bean-head cartoon cards in a painted Three.js world | Claude app plugin | No |
| `vox-style` | "lumenstick-vox-style" plugin: Remotion paper-collage explainers | Claude app plugin | No |
| `voxstyle-documentary` | "Vintage Dossier" pack: a project folder with its own `CLAUDE.md` and `.claude/skills`, for archival-desk history documentaries (16:9, 2 to 20 minutes) | project folder (not a plugin) | No |

## Short verdict

1. **The page's description is not accurate.** It calls this option an "LS Studio Plugin — Claude and Roblox
   Studio" and says "Roblox Studio required: Yes". Nothing in any of the five archives touches Roblox Studio. There is
   no Lua file, no `.rbxm` or `.rbxl` file, no Roblox plugin and no Roblox API call. The word "Roblox" appears once,
   in the blocky skill's trigger description ("a blocky-avatar or Roblox-style story video"). "LS" means **Lumenstick
   Studio**, the author named in the plugin manifests. The page's list of Roblox Studio advantages (Creator Store,
   Roblox rigs, built-in animation tools) does not apply to anything in the download. It looks like the page's text
   was written from the link's name, not from the files.
2. **Four of the five archives are a different product.** They make 2D explainers, collage explainers and history
   documentaries. They have no use for Roblox-look story clips beyond a few finishing ideas (see "Worth taking").
3. **The one relevant archive, blocky-3d-story-video, is serious, well-made work,** and it is the closest outside
   match to our own route. It uses the same family of technology as our own blocky test (Three.js in a headless
   browser), carried much further. But it draws **imitation** Roblox characters, not real ones. By its own author's
   scoring, its pictures reached only about 55 to 59 out of 100 on a visual review against the video it imitates.
4. **Security.** None of the archives has hooks, MCP servers, slash commands, agents or telemetry, and none asks for a
   key, token or password. None tells Claude to skip approvals. Their risks are ordinary ones: large installs (Node,
   Python packages, a headless Chrome, speech models), system-wide installs through winget or apt, and two things
   worth fixing:
   - The documentary pack's `CLAUDE.md` tells Claude to run a setup script at the start of *every* chat. That script
     uses `apt-get`, uses `pip --break-system-packages`, and probes six websites with curl.
   - The 2D Vintage renderer starts a local web server open to the whole network that can serve any file on the
     computer while a render runs.
5. **Recommendation.** Install none of them into the shareholder's Claude app now. Take the ideas listed at the end
   (several are cheap and good). If the company wants to try the blocky skill's look, run its engine as a plain code
   project in a sandbox, not as an installed skill (conditions below).

---

## 1. blocky-3d-story-video (the "roblox-animation-skills" archive)

### What is in the archive
- `README.txt`, the install note. It says to add the `.skill` in the Claude desktop app's skills settings, or to
  unzip it into `.claude/skills` in Claude Code. Then you say "make a blocky story video" in an empty folder.
- `blocky-3d-story-video.skill` (2.3 MB zip): `SKILL.md`, 10 reference documents, and a `template/` "studio". The
  studio holds a TypeScript engine, Python and TypeScript scripts, 18 short sounds, a font, an example project and a
  `lab/` folder with "lessons".
- `extra-sounds/`: 10 CC0 field recordings from Freesound (rain, fire, thunder, crowds, pop, drip, splash, hiss).
  `credits.json` lists each one with its author and page.
- **No licence file.** Unlike the Lumenstick plugins, which are MIT, this archive states no licence for its code. Its
  README says the 18 short sounds (pops, whooshes, risers) "come from the original author's own sound pack". Their
  credits say "the user's own sound pack" and give no licence. The right to redistribute or use them is unstated.

### No plugin machinery
There is no `.claude-plugin` manifest and there are no hooks, commands, agents or MCP servers. It is one skill. Its
trigger description is **very broad**. It fires on "make a video", "next video", "new titles", an uploaded
voice-over, or "a quality check or score of a rendered video, even if they don't name the style". Installed next to
our own studio, it would compete for our own everyday requests.

### How it draws the characters
- **Three.js (0.187), rendered frame by frame inside Remotion's headless Chrome** (`npx remotion render ...
  --gl=angle`). There is no Blender, no Roblox and no AI image or video generator.
- **The avatar is a hand-built copy of the classic Roblox R6 body**, in "studs": legs 1x2x1, torso 2x2x1, arms
  1x2x1 hanging from the torso corners, and a lathe-turned rounded-cylinder head (radius 0.6, height 1.2) with no
  neck. There are no hands, elbows or knees, and the materials are matte (`src/engine/avatar/build.ts`). The code
  comments say the proportions were "measured on the reference (reconstruction report B)".
- **Faces are flat 2D drawings painted on a canvas texture** on the front of the head. There are 18 named expressions
  (`neutralTalk`, `bigHappy`, `smug`, `hollowShock`, `scream`, `deadpan`, ...) built from parts for eyes, brows and
  mouth. A talking mouth opens and closes on each word, and blinking is automatic.
- **Clothes are flat colours with a few printed patterns** (plain, stripes, plaid, varsity jacket, coat). There are
  11 hair shapes (including a beanie and a rain hat). Characters are told apart by outfit colour and hair shape.
- **Motion:** 13 gesture clips that snap into a pose in 2 to 4 frames and then hold, plus walk and run cycles with
  real travel along a path. "Characters do not move between poses: no breathing, swaying or bobbing." Most of the
  life comes from the camera (a slow push-in on almost every shot, whip pans, shake).
- **The world:** 9 sets (`fireStreet`, `waterStreet`, `tabletPlaza`, `kitchen`, `nightField`, `aerialKingdoms`,
  `fireCourtyard`, `waterCourtyard`, `volcano`) and 8 lighting "looks" (day, sun, dusk, rain, night embers and
  others), of which only three are calibrated. Effects cover embers, flames, fireballs, rain, steam, a personal
  rain cloud, water and simple box or cylinder props. Post-processing adds bloom, ambient occlusion, a grade and
  stepped multi-sample motion blur.
- **Output size:** by default **720 x 960 (3:4) at 30 fps**, not 1080 x 1920. Every framing rule (caption baseline
  at 71 %, faces in the upper 45 %) is tuned for that frame. Shorts and TikTok need 9:16, so we would have to change
  the frame size and re-check the framing.

### What its pictures look like, by its own description
"Rigid block characters with flat drawn faces, a textured hazy 3D town, one white word on screen at a time, a new
shot on almost every sentence." The author's own `lab/lessons.md` is unusually honest about the gap:
- Three test videos scored **74.4, 76.6 and 75.3** out of 100 against the author's goal of 85. The visual-review part
  scored only **55, 59 and 56**.
- The author's recorded complaints include: scenes too still, frames too empty, day skies flat and grey, close-ups
  cropping the head, night flames blowing out to white, the hero's colour looking "pasted in", "very less sfx",
  stiff frozen faces, and side-on staging with a table between the characters.

So, by its maker's own measure, it is still short of the look it aims for. **I did not render it** (see "Not
checked"), so I have not seen a single frame.

### Story and shot rules (its strongest part)
`references/title-script-style.md` and `script-rules.md` give a measured analysis of **10 sample scripts from another
creator's videos with 3.5 to 26 million views**. They define two families:
- **"World story"** (8 of the 10): 370 to 435 words, about 2 minutes at 188 words per minute. It opens with "In this
  world, …", has a 12-part structure with positions measured as a share of the word count, and has a kid narrator
  with "the worst power". Every plant pays off. The reframe comes at 58 to 73 %, and the ending is a present-tense
  coda with a callback joke.
- **"Time-travel comedy"** (2 of the 10): 225 to 246 words, ending on an unfinished sentence.
- Sentence statistics: median sentence 5 to 7 words, 22 to 41 % of sentences of 4 words or fewer, 4 to 13 % starting
  with "And".
- A **"what makes them work" checklist** of 7 points, and a **"never reuse" list** of the samples' worlds, names and
  powers.
- `script_check.py` tests a draft against those ranges. It also **fails any run of five words copied from the
  samples**, using hashed five-word fingerprints (`lab/samples_ngrams.json`) and allowing a short list of shared
  "house phrases".

Shot and caption rules come from one 61-second reference short:
- About 35 to 40 cuts a minute, mean shot 1.65 s, with a new shot on the first word of nearly every sentence.
- Only hard cuts and whip pans.
- One lowercase word on screen at a time, switching on the frame the word starts.
- The music bed sits about 7 dB under the voice, the audio stops dead at the last word, and the picture holds for
  about 1 s.
- Three rules the author's user added: faces are alive, walking really travels, and there is no side-on staging
  across furniture.

**Fit with our format:** our stories are about 800 words and 2 min 45 s, and they follow our own reference script
(story-room skill). Its checker would flag every one of our scripts as too long, and its 12-part template belongs to
another creator's formula. The checklist ideas transfer. The numbers do not.

**An originality caution:** the engine's built-in sets (fire street, water street, fire and water courtyards, a
volcano, an aerial view of two kingdoms) rebuild the world of the sample video. Yet the skill's own "never reuse"
list names "fire and water kingdoms with a volcano" as taken. Using those sets as they are would push our clips
toward looking like that creator's channel.

### Where the sounds come from
- Two sounds are **synthesised** in `mix_audio.py`: a low "hit" and a "whoosh". With no music file, a plain
  synthesised pad is used as the music bed.
- 18 **"user's pack" sounds** come from the author's own pack, with no licence stated (see above).
- **CC0 recordings fetched from the Openverse API** (`api.openverse.org`) by `sfx_fetch.py`, which the skill says to
  run only "after the user agrees to the download". It sends only the search words, with the User-Agent
  `sfx-fetch/1.0`. It downloads up to 5 candidates per sound, scores them by measurement (steadiness for loops,
  attack clarity for one-shots), keeps the best and writes `credits.json`. The 10 files in `extra-sounds/` are the
  result of this (all Freesound, CC0).
- `sfx_split.py` and `sfx_adopt.py` cut a long recording into numbered clips and build a local HTML page so a
  *person* can listen and label them. The skill says plainly that Claude "cannot hear them: never guess what a sound
  is".
- **Narration is recorded by the user.** The skill says never to substitute a synthetic voice except for a test.
  That fits our plan to use the shareholder's ElevenLabs voice. `voice.md` gives a text description for designing a
  similar voice in a TTS service, and warns not to generate one without being asked "because it costs the user
  credits".

### Software it installs and what it costs
- Node 18+, then `npm install`: Remotion 4.0.545, React 19.3.1, three 0.187.0, tsx, zod and TypeScript. One
  `allowScripts` entry approves the esbuild install script.
- Python 3.10+ in a `.venv`, then `pip install numpy opencv-python-headless imageio-ffmpeg faster-whisper`.
- On first use: a **headless Chrome, about 130 MB** (downloaded by Remotion) and a **Whisper "small" speech model**
  (downloaded by faster-whisper, from Hugging Face by that library's default; the host is not named in the skill's
  own code). The README says about 2 GB of disk in total.
- Windows paths throughout (`.venv/Scripts/python`), and the test voice uses PowerShell's built-in
  `System.Speech` (`tts_test.ps1`). It is local and offline.
- **Money:** nothing beyond a Claude plan. Remotion's licence is free for individuals and for companies of up to
  3 people; larger companies need a paid licence. That comes from the Lumenstick plugins' `THIRD-PARTY.md` and is not
  re-checked against Remotion's page. A one-owner company should qualify, but confirm this before any commercial use.
- **Time:** the README says a 2-minute video renders in "roughly 20 to 30 minutes", and `SKILL.md` says about
  0.15 s per frame. Both figures assume a graphics card. Our clip is 2:45 at 30 fps, about 4,950 frames. This
  computer has **no graphics card**, so Chrome would draw with SwiftShader in software. With 2x supersampling, soft
  shadows and several motion-blur samples per frame, that is likely to be many times slower. **Not measured.**

### Its quality machinery (worth studying)
- `qa_score.py` measures a finished video against a target "profile" and weights the categories: colour 25, detail
  (edge density) 10, pacing 15, camera motion 15, captions 10, sound ending 5, narration pace 10 and the
  bright-to-dark arc 10. A sub-agent's visual review is scored 0 to 10 on 10 rubric items. The final score is
  70 % measured and 30 % visual.
- `verify_final.py` checks a rendered video against its plan. It looks for caption switches in the frames, compares
  cut positions with shot starts, checks where the sound ends against the end of speech, and re-transcribes the mix
  to measure caption sync in milliseconds.
- `voice_check.py` checks pace, the median pause (target 0.36 s), silence at the start, level, clipping and noise
  floor. `tighten_pauses.py` shortens pauses only inside truly silent stretches, with 8 ms crossfades and at least
  70 ms of silence kept on each side.
- `align.py` aligns Whisper's words to the *script's* words, so captions spell what was written, and fills in any
  word it could not hear.
- There are approval gates at every stage, and storyboard stills are taken at 15 % and 85 % of every moving shot,
  not only at the middle.
- `lab/lessons.md` is a self-improving loop: at most five lessons per video, each naming a file, field or number,
  moved to "Built in" once the default is fixed.

### Comparison

| | blocky-3d-story-video | Town Story Engine (Blender) | Our own blocky test (`studio/render/blocky/`) | Our Roblox Studio test (`roblox-test/`) |
|---|---|---|---|---|
| Renderer | Three.js in Remotion's headless Chrome (WebGL) | Blender (per its README; installed by its setup) | Three.js 0.149 figures in Playwright Chrome, over the studio's flat 2D sets | Roblox Studio on the shareholder's Windows PC, stills only |
| Characters | Hand-built R6-proportion boxes with drawn faces; no Roblox assets | **Real Roblox clothing and avatar items** (33 bundled; more with a Roblox API key); the assets belong to Roblox and their creators | Our own blocky figures (5 to 6 boxes, plastic material with an environment map) | **Real Roblox characters**: the most authentic look |
| Motion | Pose snaps and holds; walk and run travel; the camera carries the life | Spring physics on every channel ("bouncy"), camera helper library | Stills only so far | Stills only |
| Sets | 9 built-in sets, rebuilt from another creator's world | Per its README: sets, lighting and effects in `render/sets.py` | The studio's flat 2D sets | Real Roblox places |
| Voice | User records (our ElevenLabs voice fits) | edge-tts, Kokoro or ElevenLabs | ElevenLabs (studio spec) | ElevenLabs |
| Script rules | Measured on another creator's 10 scripts; 370 to 435 words | "In this town..." format | Our story-room rules (about 800 words) | Same |
| QA | Strongest of all: measured score, timing verifier, voice check | `make_video.py check` | Studio quality checks (STUDIO_SPEC.md) | n/a |
| Frame | 720x960 by default | 1080x1920 | 9:16 | 9:16 stills |
| Licence | **None stated**; sound pack rights unclear | MIT code; Roblox assets under Roblox's terms; mixed sound licences | Ours | Roblox's terms |
| GPU needed | In practice yes (software fallback is slow) | Faster with one; works without | Software WebGL used for stills | Runs on the shareholder's PC |

In short: the blocky skill is the most developed version of **our own blocky route** (code-drawn imitation
avatars), with better QA tooling than either engine. The Town Story Engine and our Roblox Studio test are the two
routes that show **real** Roblox characters. The shareholder said they prefer the Roblox look. For that, an
imitation R6 avatar with drawn faces is a step below real Roblox clothing and accessories, whatever the rendering
quality.

---

## 2. The three Lumenstick plugins (2d-modern, 2d-vintage, vox-style)

All three are Claude-app plugins with a `.claude-plugin/plugin.json` manifest (name, version 1.0.0, description,
author "Lumenstick Studio", MIT licence, and keywords such as "faceless channel", "explainer" and "youtube shorts").
Their manifests declare no hooks, commands, agents or MCP servers, and there are no such folders. Each plugin ships
two skills and an identical `tools/` folder (byte-for-byte the same in all three, checked with md5).

### Shared parts
- **`animation-setup` skill** (identical in all three). It runs `tools/doctor.py`, which checks Node 18+, npm,
  Python 3.10+, ffmpeg and five Python packages. It then **installs what is missing**:
  - Windows: `winget install` for Node LTS, Python 3.12 and Gyan.FFmpeg. It says to add
    `--accept-source-agreements --accept-package-agreements` "only after the user has agreed to install".
  - macOS: `brew install`. Linux: it tells the user to run `sudo apt install` themselves.
  - Then `pip install -r requirements.txt`.
  - It also contains repair steps for Windows: unpacking Playwright downloads by hand from `%TEMP%`, creating
    `INSTALLATION_COMPLETE` marker files, deleting a lock folder, and refreshing PATH in PowerShell.
  - It is triggered "automatically before the first … video on a new computer".
- **`tools/`**:
  - `tts.py`: script to voice with **Microsoft Edge neural voices** (`edge-tts`). The default voice is Andrew. It
    writes word timings and makes small text fixes (Roman numerals, all-caps words).
  - `words.py`: faster-whisper word timings. English uses `small.en` on the CPU. Other languages try `large-v3`
    on CUDA, then `medium`.
  - `align.py`: maps one narrator's timeline onto another's.
  - `captions.py`: ASS subtitles for 1080x1920, 1 to 3 words per chunk, uppercase Arial Black, with the spoken word
    in yellow. The bottom margin of 430 px keeps the captions clear of the Shorts and TikTok buttons.
  - `srt.py`: sentence-sized SRT for YouTube captions.
  - `mix.py`: the music bed sits 16 dB under the voice with a 1 to 4 kHz dip, ducked 5 dB more while the voice
    talks. Sound effects sit 11 dB under, with peaks below the voice. Output is -14 LUFS with a -1 dBFS limiter.
  - `dsp.py` and `instruments.py`: the author's own numpy and scipy synthesis library (brass, glockenspiel, pads,
    snare and more) for original music cues. I skimmed these: imports and structure only.
  - `paper.py` and `textures.py`: procedural paper and film-grain textures.
  - `sheet.py`: contact sheets.
  - `thumbnail.mjs`: Playwright renders an HTML thumbnail with big outlined text, a ring and an arrow.
  - `new_project.py`: copies a kit into a project folder.
  - `STANDARDS.md`: the "finishing standards". It covers voice first, two A/B thumbnails, post text without emojis,
    a stills contact sheet before the long render, keeping `_v1` files, original content only, and checking facts
    with a web search.
- **requirements.txt**: numpy, scipy, pillow, edge-tts, faster-whisper.

### 2d-modern
- The `2d-modern-animation` skill **does not contain the style**. It checks for a separate plugin,
  "aiTrends 2D Studio" by "aiTrends". If that plugin is absent, it tells the user to get it "from the link in the
  tutorial video's description". If it is present, it calls `aitrends-2d-studio:make-2d-video` and applies the
  Lumenstick standards on top.
- So installing this plugin leads the user toward installing **another third-party plugin whose code we have not
  seen**, of unknown cost.
- The look: cinematic stick figures with rim light. It has nothing to do with Roblox.

### 2d-vintage
- The look: "flat 2D bean-head cartoon characters drawn on canvas cards … in a colourful 3D world", with ink
  outlines and gliding cameras. The kit is a complete 65-second example about letting go of a loved one.
- Technology: a bundled `three.module.js` (r160, MIT; it has the right header, and its only URLs are comments, but
  I did not diff it against the official file). The main code is plain JavaScript (`main.js`, `story.js`, `cast.js`,
  `paint.js`, `toonbase.js`).
- Rendering: `render.mjs` starts a Node HTTP server and drives **Playwright Chromium** (installed with
  `npx playwright install chromium`), saving one JPEG per frame. ffmpeg then encodes the video with burned
  captions.
- Its intake writes explainer narration at 3.7 words per second (hook fact, then setting, beats, a "But…" pivot and
  an ironic payoff). It is an explainer product, not a story clip.
- **Security note:** `render.mjs`, `work/probe.mjs` and `work/thumbframes.mjs` start the server with `listen(0)` and
  no host. That binds a random port on **all network interfaces**. Requests are served with
  `path.join(root, decodeURIComponent(url))`, with no check that the path stays inside the web folder. I confirmed
  the path arithmetic with a one-line Node test of my own: an encoded parent-folder path resolves outside the web folder. So
  while a render runs, another device on the same network that finds the port could read any file the user can
  read. The risk is low, because the window is short and the port is random, but it is real. The fix is to bind to
  `127.0.0.1` and reject paths outside `root`.

### vox-style
- The look: "warm textured paper, cut-out pictures, masking tape, film grain, … big Oswald headlines that slam in
  on their word". It has no burned captions. The kit is a 60-second example about why airplane windows are never
  square.
- Technology: **Remotion 4.0.541**, React 19.1, d3-geo, topojson and world-atlas. Fonts come through
  `@remotion/google-fonts`, which loads Oswald and Libre Baskerville from Google Fonts at render time.
- It tells Claude to use Wikimedia Commons photos with credits.
- Not relevant to Roblox-look clips.

### What these three produce and cost
- Each produces an MP4 (9:16 by default, 16:9 on request), two thumbnails and post text.
- Money: free apart from Claude. The Remotion licence applies above 3 people. Edge TTS is free but is an online
  Microsoft service, with usage terms the plugin itself says to check. 2d-modern needs the aiTrends plugin, at
  unknown cost.

---

## 3. voxstyle-documentary ("Vintage Dossier" pack)

- **Not a plugin.** It is a project folder: `CLAUDE.md`, `MASTER-PROMPT.md`, `START-HERE.md`,
  `.claude/skills/` (five skills: pipeline, script, style, voice-sync, creative-toolkit), a Remotion 4.0.250 engine
  with React 18, `@fontsource` fonts and a pinned TypeScript, and Python and shell tools. It has **no licence file**.
- `START-HERE.md` says to attach the zip in a Claude Code chat and that "everything runs in Claude's cloud
  environment". Opening the folder as a project makes Claude load its `CLAUDE.md` and its skills automatically.
- The product is 16:9 history, crime and war documentaries of 2 to 20 minutes, in an "archival desk" style with
  maps, typewriter labels and red pen. It uses no cartoon people (banned) and no music. The audience notes mention
  South Asia and replies in Roman Urdu. **Not relevant to us.**
- **The strongest instruction in the whole download:** `CLAUDE.md` says "Run `bash 00-setup/setup.sh` at the start
  of every new chat (idempotent)", and `MASTER-PROMPT.md` repeats it as step 0. `setup.sh` does the following:
  - Installs ffmpeg with `apt-get` (with `sudo` when not root) or `brew`.
  - `pip install --break-system-packages` numpy, pillow and pocketsphinx, which **modifies the system Python**.
  - `npm install` in the engine.
  - Generates textures and sounds procedurally.
  - Runs `env_report.sh`, which sends **curl HEAD probes to registry.npmjs.org, pypi.org, raw.githubusercontent.com,
    github.com, fonts.googleapis.com and huggingface.co** and lists any `/opt/pw-browsers`.
  - Runs `fetch_basemap.sh`, which downloads a historical-borders GeoJSON from `raw.githubusercontent.com`
    (aourednik/historical-basemaps).
  - Runs a self-test render.

  None of that is malicious. But it is an automatic install-and-network routine that the pack tells Claude to run
  without a fresh request each time.
- It also writes AI image prompts for the user to run elsewhere, which may cost money on whatever service they use.

---

## 4. Security inventory (all five)

Search terms used across every file (excluding the bundled three.js): curl, wget, http/https, npm install, npx,
pip install, powershell, Invoke-WebRequest, bash -c, chmod, eval, exec, subprocess, os.system, child_process, fetch,
urllib, requests, token, key, telemetry, analytics, permissions, allowedTools, dangerously, bypass. I also checked
every engine source file for fetch, XMLHttpRequest, WebSocket, dynamic import, eval, new Function, cookies and
localStorage. None was found outside the items below.

| Item | Found? | Detail |
|---|---|---|
| Hooks (run commands automatically) | **None** | No `hooks` key or folder in any manifest or archive |
| MCP servers | **None** | No `.mcp.json` or server definitions |
| Slash commands / agents | **None** | — |
| Settings or permission changes | **None** | No `settings.json`. No text tells Claude to skip approvals, use `--dangerously-skip-permissions` or widen tool permissions |
| Requests for keys, tokens, passwords, cookies | **None** | "token" matches are design tokens (`tokens.ts`) |
| Telemetry or analytics | **None** | — |
| Auto-run instructions | **Two** | Dossier `CLAUDE.md`: run `setup.sh` at the start of every chat. Lumenstick `animation-setup`: runs "automatically before the first video on a new computer" and installs software (asking the user first, per its text) |
| Broad auto-trigger | **One** | The blocky skill fires on generic phrases ("make a video", "next video"). Installed, it would take over our own requests |
| System-wide installs | Yes | winget (Node, Python, FFmpeg), brew, apt-get (Dossier runs it directly, with sudo when not root), `pip --break-system-packages` (Dossier) |
| Package installs | Yes | npm (Remotion, React, three, Playwright, d3 and others; versions pinned), pip (numpy, scipy, pillow, opencv-python-headless, imageio-ffmpeg, faster-whisper, edge-tts, pocketsphinx) |
| Large downloads on first use | Yes | Headless Chrome about 130 MB (Remotion); Playwright Chromium; Whisper models (`small` and `small.en`, `medium`, `large-v3`; one is about 500 MB per the plugin) |
| Network destinations named in their code | Yes | `api.openverse.org` and the audio file hosts it returns (blocky `sfx_fetch.py`, only after the user agrees); `raw.githubusercontent.com` (Dossier basemaps); curl probes to 6 hosts (Dossier `env_report.sh`); Google Fonts (vox-style via `@remotion/google-fonts`) |
| Network destinations implied by libraries (not named in their code) | Yes | npm registry, PyPI, winget, Homebrew and apt sources; Remotion's and Playwright's browser download hosts; Hugging Face (faster-whisper models); **Microsoft's Edge read-aloud service (edge-tts sends the whole script text to Microsoft)** |
| Data sent anywhere | Limited | Script text to Microsoft (edge-tts, Lumenstick plugins only); search words to Openverse (blocky). Nothing personal. No uploads of video or audio |
| Local server exposure | **One** | 2D Vintage `render.mjs`, `probe.mjs` and `thumbframes.mjs`: an HTTP server on all interfaces with path traversal (see above) |
| Kill or cleanup commands | Careful | Both tell Claude to kill only `ms-playwright`, `.remotion` or `chrome-headless-shell` processes, "never all Chrome" |
| Unseen third-party code it pushes you to | **One** | 2d-modern asks the user to install "aiTrends 2D Studio" from a video description link |
| Licences | Mixed | Lumenstick plugins MIT; blocky skill **none stated** (18 sounds of unstated rights); Dossier **none**; Remotion company licence above 3 people |

**Would I let the shareholder install any of them?**
- **The Lumenstick plugins (2d-modern, 2d-vintage, vox-style): no.** They solve a different problem (2D
  explainers), they add system installs, and 2d-modern leads to an unseen third-party plugin. If ever wanted for a
  side project, install only vox-style or 2d-vintage, in a separate Claude project on a computer or VM without
  personal files, and patch the 2D Vintage server to `127.0.0.1` first.
- **The Dossier pack: no.** It is a different product. If it is ever opened, remove or edit the "run setup.sh every
  chat" line, and never run `setup.sh` on a machine where `--break-system-packages` or apt changes matter.
- **blocky-3d-story-video: not as an installed skill.** Its trigger is too broad, it would shadow our own studio,
  and it brings another creator's formula. If the company wants to judge its look, the safe way is:
  1. Copy only `template/` into a throwaway folder in a sandbox (this cloud machine is suitable; the shareholder's
     PC is not).
  2. Do not register `SKILL.md` anywhere.
  3. Run `npm install` and the pip install by hand with pinned versions.
  4. Render the bundled `projects/example` and a few `CastSheet` and `FaceSheet` stills. That costs nothing but
     time, and needs no network once the packages and the browser are in.
  5. Decide from the frames.

  Before any published video uses it, settle two questions: the licence for its code, and the 18 pack sounds. Leave
  those sounds out unless the author grants rights.

---

## 5. Relevance to Roblox-look story clips

- **2d-modern, 2d-vintage, vox-style, Dossier:** a different product (2D, collage and documentary explainers). Not
  relevant to the look. Some finishing habits are relevant (below).
- **blocky-3d-story-video:** relevant in *format*: narrated Shorts, blocky characters, one-word captions, fast cuts,
  a dead stop at the end. It is only *partly* relevant in *look*. Its characters imitate the R6 body with
  hand-drawn faces, and they wear no Roblox clothing or accessories. Against the shareholder's stated preference for
  the Roblox look, the real-asset routes (Town Story Engine's bundled Roblox items, or our Roblox Studio stills) are
  closer. Against our own blocky test, it is a more mature version of the same idea, with 3D sets, lighting looks,
  effects, motion blur and QA. If the company stays on a code-drawn route, the parts of this skill worth borrowing
  are its methods, not its assets.

## 6. Worth taking without installing anything

These are ideas to re-implement in our own studio, not files to copy.

From the blocky skill:
1. **A timing verifier on the finished MP4** (`verify_final.py` idea). It finds caption switches from the frames,
   compares cut positions with planned shot starts, checks that the sound ends at the end of speech with a short
   silent hold, and re-transcribes the mix to measure caption sync in milliseconds.
2. **A voice-over check before acceptance** (`voice_check.py` idea): pace in words per minute, median pause,
   silence before the first word, level, clipping and noise floor. Add **pause tightening that cuts only true
   silence** (`tighten_pauses.py` idea). ElevenLabs output tends to pause long, as the skill notes, and this fixes
   that without touching speech.
3. **Aligning recogniser words to the script's words** with a sequence matcher, so captions always spell the script
   and missed words are filled in and reported.
4. **A copy check on scripts:** hashed five-word fingerprints of any reference scripts, failing any copied run while
   allowing known house phrases. This is a cheap originality guard for our story room.
5. **A measured style score plus a blind sub-agent visual review** with a fixed 10-item rubric, logged per video,
   and a lessons file where every lesson names a file, field or number. Note the author's own finding that reviewer
   scores vary by about 4 points between runs, so a 2-point change means nothing.
6. **Stills at 15 % and 85 % of every moving shot**, not just the middle. The last frame of a push-in close-up is
   where heads get cropped.
7. **Staging rules:** faces stay in the upper 45 % and clear of the caption band; no side-on two-shot across a
   table; every shot longer than 1.5 s gets a crowd, a prop or a moving effect; no one holds one expression for more
   than about a second; and the hero gets a colour no one else wears, checked under night light.
8. **A sound layer system:** background loops locked to the video clock so they run on unbroken across cuts;
   risers given a "lead" so they *peak* on the cut; varied pops, never the same one twice in a row; and a measured
   choice of CC0 clips (steadiness for loops, attack clarity for one-shots) with a credits file. Use **Openverse CC0
   search by hand**, with the shareholder agreeing to each download.
9. **A "you cannot hear it" rule:** build a local listening page for sounds and ask the person to label them, and
   never describe audio as if it had been heard.
10. **Determinism:** every frame is a pure function of its frame number, and renders at concurrency 1 and 4 must be
    identical. Our blocky test already follows this, and it is worth turning into a test.

From the Lumenstick tools:
11. **Caption safety margins for Shorts and TikTok:** keep captions about 430 px above the bottom of a 1080x1920
    frame, and keep important thumbnail text in the top quarter. Shrink long caption chunks to fit by measuring the
    characters.
12. **The mix recipe:** music about 16 dB under the voice, with a 1 to 4 kHz dip and extra ducking while the voice
    talks; sound effects about 11 dB under, with peaks capped below the voice; output at -14 LUFS with a -1 dBFS
    limiter. Compare it with our studio's settings rather than adopting it blindly. The blocky skill uses a louder
    bed (7 dB under) to match its reference.
13. **Finishing habits:** two thumbnails (A and B) with a pick, ready-to-paste post text, a stills contact sheet
    sent before any long render, and keeping the previous render as `_v1`.

From the Dossier pack:
14. **An environment report and render benchmark before promising times** (`env_report.sh` and `bench_render.sh`
    ideas, without the network probes), and **chunked, resumable final renders** (`render_long.sh` idea), useful on
    a slow, GPU-less machine.
15. **A per-video "anti-template ledger"** that records which layouts, entrances and camera moves were used, so
    neighbouring beats and consecutive videos do not repeat.

---

## Not checked

- **No code was run and nothing was rendered.** I have not seen a single frame from any of these tools, so all the
  look descriptions come from their own text, plus the blocky author's own scores. Render speed on this GPU-less
  machine is unmeasured.
- I did not open the engine's demo video (`examples/demo/demo_preview.mp4`) or the Town Story Engine's other files.
  That comparison rests on its `README.md` and `bounce/ENGINE.md` only.
- I did not check that the pinned npm versions exist or are clean (for example, React 19.3.1, three 0.187.0, Remotion
  4.0.545 and 4.0.541). They were not installed.
- I did not diff the bundled `three.module.js` against the official r160 release. Its header and URLs look normal.
- `dsp.py`, `instruments.py`, the 2D Vintage `main.js`, `toonbase.js` and `paint.js`, the Vox `scenes.tsx` and
  `ui.tsx`, the Dossier `kit.tsx` and `World.tsx`, and the blocky engine's set, effect and look files were
  searched for network and exec calls (none found) and skimmed, not read line by line. Every `SKILL.md`, every
  script in `tools/`, every blocky script and every install or setup file was read in full.
- The "HOW-TO-INSTALL" note the task mentions is not in the unpacked folders. I relied on the blocky `README.txt` and
  the plugin manifests instead.
- The Remotion licence terms and Microsoft's edge-tts usage terms are as stated in the plugins' own notes. I did not
  read them on the vendors' sites.
- I did not search the web for "Lumenstick Studio" or "aiTrends", so their reputations are unknown.
