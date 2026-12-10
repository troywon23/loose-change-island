# Handover

Written by Paige (record keeper), 2026-12-10, night. Reason: long work is in flight overnight while the shareholder sleeps. Read this instead of rereading the records. Delete it when every item under "In flight" is finished or written into the island's records.

## What we are working towards

Goal: $25 a month of real, withdrawable money, from $0, spending nothing. One active test: short story clips as an audience bet (idea i010, decision d012). Everything else is parked.

## Decided

- Second council (d011): no $0 idea clears 10%. Etsy parked, Microsoft Store declined, open-source work parked (the shareholder declined to ask).
- Third council (d012): Roblox games parked. Story videos tested as an audience bet, our own stories for ages 13 and up, labelled as AI-made, never built to be addictive.
- The shareholder watched sample one and rejected it: boring story, bad voice, no music. They like the concept. Their reference is the channel butter blox (`@butterbloxe`): "The [Thing]" titles, one strange premise told in the first person, close-up characters with readable faces. Study: `research/story-shorts-study-2026-12-10.md`.
- ElevenLabs is out (its free plan is not for commercial use). Free voices only.
- Hires: Marlow (Writer), Tully (Audience editor). Juno reviews every story. They are in the handbook but have no home on the island map yet.
- The shareholder's standing instruction for tonight: the CEO decides; keep producing stories and clips; explore one more option and act on it. Nothing is uploaded or posted without the shareholder, and nothing is spent.

## In flight, in this order

**Usage limit.** The first pair of workflows was cut off at 09:47 UTC by the account's 5-hour usage limit, about 50 minutes in, because every agent ran on the top model tier. The limit reset at 12:10 UTC. What had finished was saved and pushed (commit 007a49c): the studio spec, the episode format and validator, five Kokoro auditions, and thirty story premises. The relaunch at about 12:45 UTC is leaner and uses the staff tiers from the handbook (judges and the hardest drawing on deep, building on builder, blind readers on light). If it is cut off again, resume each workflow from its run id so finished agents are reused, and commit what is on disk first.

1. **Story room** (workflow `story-room-lean`, run `wf_210659bf-4ee`). Two judges score the thirty premises in `products/story-clips/stories/premises-001.md`. The best three go forward, plus a rebuilt ending for "The Vending Machine". Each is drafted at 420 to 500 words, read blind by two readers, checked for a guessable or cliche ending and for originality, revised, and re-tested; a failing ending is rebuilt once. Two judges rank them. Finished stories: `products/story-clips/stories/final/<id>-<title>.md` (narration plus notes for the storyboard).
   - The shareholder's notes drive it: interesting, with a hook; long enough to build (their reference runs a little under three minutes); endings easy to understand; endings that provoke thought and are not a cliche.
2. **Clip studio** (workflow `clip-studio-lean`, run `wf_c6be287d-453`), built against `products/story-clips/STUDIO_SPEC.md`: a close-up renderer in our own "paper people" look, then a pack of sets and props; Kokoro narration with exact word timings and six auditions in `out/auditions/`; original music, effects and mix; one-command `build.py`, quality checks, a demo clip `out/demo-studio.mp4`; one independent review and fix. Last, only if the allowance holds: two more free voice engines (Chatterbox, Pocket TTS) as extra auditions.
3. **Production, after both finish.** Storyboard the top-ranked story as `episodes/<id>.json`, build it, check every shot on the contact sheets, fix, and deliver `out/<id>.mp4`. Then the next story.
4. **Second option.** The CEO chooses one and records the decision. Not started; it waits until a clip exists.
5. **Publish after each step:** refresh `island/data/snapshot.json`, commit, push `main` and `main:gh-pages`. `models/`, `build/` and `.venvs/` are ignored by git.

## Waiting on the shareholder

- Their verdict on the new clips and the voice auditions, when they wake.
- If they like a clip: creating the channel and uploading (the platforms keep automated uploads private).

## Facts that are slow to rediscover

- Island page (private to the shareholder): artifact `5603418d-d1be-43bd-ac77-09183cf0e91d`. Its database is the company's memory.
- Public copies: GitHub `troywon23/loose-change-island` (branches `main` and `gh-pages`).
- Cloud environment `loose-change-island` allows: `api.apify.com`, `huggingface.co`, `us.aws.cdn.hf.co`, `www.youtube.com`, `i.ytimg.com`. YouTube watch pages ask for a login, so there are no transcripts; channel pages and preview images can be read.
- Clip pipeline: `products/story-clips/` (`python3 build.py episodes/<file>.json`). Voice models are fetched on demand and not tracked.
- Work cycles fire twice a day (00:33 and 12:33 UTC) into the founding session and follow `company/CYCLE.md`.
