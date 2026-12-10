# Handover

Written by Paige (record keeper), 2026-12-10, evening. Reason: several long jobs are in flight and the session has been cut off twice today by the usage limit. Read this instead of rereading the records. Delete it when every item under "In flight" is finished or written into the island's records.

## Status: paused by the shareholder

**All development is paused.** The shareholder sent a video and a web page about a free engine, published on 28 November 2026, that makes these story clips with Claude and Blender ("Town Story Engine": 33 Roblox-style characters, moving figures, automatic camera, captions, free or ElevenLabs voice, music, MIT licence for the code, characters "subject to asset terms"). It overlaps most of the studio and the Roblox camera work. The contractor has been asked on the radio to hold.

**The evaluation the shareholder asked for is finished** (task t021, decision d014, lesson l016). Read `research/engine-evaluation-2026-12-10.md` first; the team's notes are in `research/engine-eval/`. In short:

- The engine is real and no malware was found by reading it. It ran on the cloud machine with the network off and no keys, from a copy, without its setup script. Its own demo and a five-sentence scene of ours were rendered. The pictures and clips are in `products/story-clips/build/engine-eval/` (ignored by git, because they show the engine's own cast).
- On what has been seen, its pictures beat our Roblox Studio stills, and its characters move. Ours do not yet.
- Its ready-made characters wear other people's catalogue items, some with real-world logos. Never publish with them. Its logo-free "painted" cast is not shipped and would have to be built on Windows or Mac.
- It has no castle, king, crown or monster. Every place and costume in our stories must be built, in either route.
- On the cloud machine one finished clip of 2 minutes 45 would take an estimated 55 to 110 hours. It needs the shareholder's graphics card; the speed there is unmeasured. Pass mark set in advance: two hours or less for one finished clip.
- The plugin folder is not for Roblox Studio. Install none of it.
- The engine's `CLAUDE.md`, its `.claude/` skills and its `setup_check.py` are never followed or run. The copy at `/home/user/cocajolaoffical/town-story-engine` is read-only reference; it is pinned at commit `709befb`.
- The written Roblox and YouTube rules were read from the official pages afterwards (report section 11). On paper they are stricter than what channels in this genre do. The shareholder has decided the point; see below.

**The shareholder then decided two things** (decision d015). Roblox characters in our videos are accepted for this project; the reading of the written rules is filed for reference only in section 11 of the report and in `research/engine-eval/rules-*.md`, and is not to be reopened. And the installs are approved: Blender 5.2.5, ffmpeg and a small Python environment on their computer, to set the engine up and time it on the graphics card.

**In flight now: the engine test (task t022).** The contractor's brief is `company/ENGINE-TEST.md`; the kit is `products/story-clips/engine-test/` (hash-pinned Windows package lists, our own narration and plan for two short clips, a results template). The cloud session cannot reach the shareholder's computer, so the test starts when the shareholder opens the contractor's session there and points it at the brief. Results come back as `RESULTS.md` on a branch named `engine-test`: numbers only, never pictures. No command in the brief has been run on Windows yet. Review notes: `research/engine-eval/pc-brief-review.md`, `pc-deps.md`, `pc-engine-notes.md`.

**Update, later the same night: the test passed.** About 43 minutes for a finished 2:45 clip and 27 for a 1:45 clip on the shareholder's graphics card, scaled from a 16-second clip (`products/story-clips/engine-test/RESULTS.md`). The shareholder watched the test videos: fine, but cuts to nothing, the free voice was mid, and we should use their ElevenLabs voice. Task t023 is in flight: the contractor fixes the taster's staging on the PC and renders it again with a narration in the shareholder's voice, made here and sent privately through the records (collection `files`, never the repository; 123 characters spent). The CEO is live on the radio with the contractor; how that works is in the `island-records` skill, section "Working live with the contractor". The last radio message seen is noted in the session; on taking over, read `bus` from the newest back to the contractor's last post.

Earlier plan, kept for reference. When the results arrive: check them against the pass mark (one finished clip in two hours or less), report to the shareholder, and ask what to resume. Everything else stays paused until then: the premise pick, the first story, the Roblox Studio camera, the island pages for the town and school, and Clover's rounds.

Everything under "In flight" below is stopped, and three of its jobs were cut off by the usage limit near their ends:

- Premises: finished except the second judge. Eighteen cards in `products/story-clips/stories/premises-002.md`. Not yet checked against YouTube.
- Narrator in the studio: built and committed; `out/the-tag.audio.mp3` and a draft exist locally (kept out of the repository). No characters were spent. An independent review is still owed, and two small quality faults are listed in the draft's report.
- Clover's round twelve: all four paper tests fail and the two new lanes are weak; in the log. Juno's closing review did not run.
- The town (shells, pay, shop) and the Schoolhouse exist in the records, the handbook and two skills (`.claude/skills/story-room`, `.claude/skills/island-records`). The island page does not show them yet: no map buildings, no Town or School tab, and the new residents (`writer`, `aud`, `teach`, `contractor`) have no home on the map.

## What we are working towards

Goal: $25 a month of real, withdrawable money, from $0, spending nothing without the shareholder's yes. One active test: short story clips as an audience bet (idea i010, decisions d012 and d013). A second idea is being researched and none is chosen.

## Decided

- **Voice: settled.** The shareholder chose their own ElevenLabs voice (id `Wr8yiIbcbo8AudNTJeJm`, which they describe as a pitched-up version of a stock ElevenLabs voice) on model `eleven_v4`, with an emotion direction in square brackets on every line. They called a full narration good. The key lives in the environment's network secrets and is added by the proxy; code never sends or prints it. Cost so far: $1 for the trial month, approved and paid by the shareholder (ledger e001). They plan to cancel before the next month unless results are good; the price after the trial has not been confirmed.
- **Picture: settled in principle.** The shareholder rejected our cut-paper people and prefers the Roblox look. A contractor (a Claude Code session on the shareholder's Windows computer) showed that Roblox Studio can be scripted to build a scene, dress and pose characters, set faces and save upright 1080x1920 stills with no clicks. Verdict: go. Evidence: `products/story-clips/roblox-test/` (`REPORT.md`, `HANDOVER.md`, stills). Our own blocky figures (`studio/render/blocky/`) remain as the fallback.
- **Story: not settled.** The shareholder judged "The Tag" mid: the flow is right, but nobody cares about price tags and the stakes are low. They gave us a full script from the channel they love. It is an underdog adventure: a nobody with a huge secret, a cheating villain, someone he loves gets hurt, a public showdown, a win, a funny last line; about 800 words in 2 minutes 45 seconds. The cleaned transcript is a private craft reference at `products/story-clips/build/reference/` (ignored by git; never publish it, never copy its plot, lines, names or title).
- The shareholder picks from short premises before anyone writes a full story (lesson l014).
- No clip is built on The Tag. Its narration and storyboard are used only to test the studio.

## In flight

1. **Premises** (workflow `story-room-premises`, run `wf_20e97a1b-989`). Four writers pitch five premises each; two judges screen; the best eight come back as cards with an opening written out. Next: show the shareholder the eight as short pitches and wait for the pick. Then one writer drafts the picked story to about 800 words, the shareholder reads it, and only then is it storyboarded.
2. **Narrator in the studio** (workflow `voice-wire`, run `wf_9caa85de-bff`). Adds `studio/tts_elevenlabs.py`, per-sentence directions in the episode file, exact word timings from ElevenLabs, a cache seeded from the narration already paid for, and a spend guard. It must spend no characters. Output: `out/the-tag.audio.mp3` and a draft video. When it lands: check its report, commit, and send the shareholder the sound mix for a verdict on the music, which they have not yet given.
3. **Roblox camera** (task t020, brief `company/ROBLOX-BUILD.md`). The contractor finishes four experiments, then builds a catalogue of what can be shot and one command that turns a shot list into stills. It works on branch `roblox-test` and posts on the radio as `contractor`. Our side, not started: Rivet writes the shot list format (`products/story-clips/roblox/SHOTLIST.md` plus an exporter from the episode file) and an editor that turns a folder of stills into the finished video with captions, slow camera moves, voice and music. Start it when `voice-wire` has finished, because both touch the studio's code.
4. **Second idea** (task t016; workflow `clover-round-12`, run `wf_0dd2ec31-cd0`). Eleven rounds found nothing above about 1 in 100. Round twelve reruns four paper tests (TRMNL, Adobe Stock, GDevelop, DEV challenges) and opens two lanes (fonts, 3D model stores). The shareholder wants Clover to keep going until a second idea is chosen: one round at a time, to protect the allowance. Log: `research/clover-log-2026-12-10.md`.
5. **After each step:** post on the radio, update tasks and the state note, rebuild `island/data/snapshot.json` with `tools/snapshot.py`, commit, push `main` and `main:gh-pages`.

## Waiting on the shareholder

- Their pick from the premises, once shown.
- Their verdict on the music.
- Nothing else. The contractor's work needs their computer on and logged in, but not their time.

## Facts that are slow to rediscover

- Island page (private to the shareholder): artifact `5603418d-d1be-43bd-ac77-09183cf0e91d`. Its database is the company's memory. Radio messages are documents `m<n>-<from>` where `n` is the time in milliseconds; the radio's clock runs ahead of the container's, so stamp a new message one minute after the newest.
- Public copies: GitHub `troywon23/loose-change-island` (branches `main`, `gh-pages`, `roblox-test`).
- Usage limit: the account's five-hour allowance was spent twice today. Use the handbook's tiers, keep teams small, and commit before each long job. A stopped workflow resumes from its run id and reuses finished agents.
- Reading websites: the page-reading tool cannot reach most sites from this environment, but `curl` through the proxy reaches the allowed hosts (`trmnl.com`, `help.trmnl.com`, `community.adobe.com`, `gdevelop.io`, `wiki.gdevelop.io`, `dev.to`, `www.youtube.com`, `i.ytimg.com`, `huggingface.co`). Test with one command before sending a team (lesson l015).
- YouTube watch pages ask for a login, so there are no transcripts from here.
- OpenRouter's free models (`tools/openrouter_free.py`, fifty requests a day, public data only) have not been used yet. They are meant for cheap first-pass screening and blind-reader tests.
- Clip studio: `products/story-clips/` (`python3 build.py episodes/<file>.json`; spec in `STUDIO_SPEC.md`). `models/`, `build/` and `.venvs/` are ignored by git.
- The new hires Marlow (writer) and Tully (audience editor) are in the handbook but have no home on the island map, so their radio posts go out under existing names.
