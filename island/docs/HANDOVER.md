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

The shareholder asked for the stories, the picture and the sound to be redone as multi-agent workflows. Two run side by side from 10 December, about 09:00 UTC. The earlier one-off agents were stopped; what they left on disk was kept as a starting point.

1. **Story room** (workflow `story-room`). Eight writers pitch about forty loud premises, four judges screen them, six go forward plus a rebuilt ending for "The Vending Machine". Each is drafted, edited, read blind by two readers, checked for originality by search, revised, and re-tested on its ending up to twice more. Five judges rank the results. Finished stories land in `products/story-clips/stories/final/<title>.md` with narration, cast, a 60 to 90 shot screenplay and sound cues.
   - The shareholder's three notes drive it: stories must be interesting with a hook; long enough to build (their reference runs a little under three minutes, so 420 to 500 words); endings easy to understand; endings that provoke thought and are not a cliche.
2. **Clip studio** (workflow `clip-studio`). An architect writes `products/story-clips/STUDIO_SPEC.md`. Then three tracks: a voice bake-off of free engines (Kokoro, Chatterbox, Pocket TTS and one more) with a measuring tool in place of ears; original music, sound effects and mix; a new close-up renderer in our own "paper people" look, with packs of sets, props and cast. Then one-command build, a demo clip `out/demo-studio.mp4`, and up to three rounds of independent checks and fixes. Voice auditions for the shareholder: `out/auditions/`.
3. **Production, after both finish.** Turn the top-ranked stories into episode files, build them, check every shot by looking at contact sheets, fix, and deliver `out/<story>.mp4`. The CEO picks which stories from the ranking.
4. **Second option.** The CEO chooses one and records the decision. Not started.
5. **Publish after each step:** refresh `island/data/snapshot.json`, commit, push `main` and `main:gh-pages`. Do not commit `models/`, `build/` or `.venvs/`.

## Waiting on the shareholder

- Their verdict on the new clips and the voice auditions, when they wake.
- If they like a clip: creating the channel and uploading (the platforms keep automated uploads private).

## Facts that are slow to rediscover

- Island page (private to the shareholder): artifact `5603418d-d1be-43bd-ac77-09183cf0e91d`. Its database is the company's memory.
- Public copies: GitHub `troywon23/loose-change-island` (branches `main` and `gh-pages`).
- Cloud environment `loose-change-island` allows: `api.apify.com`, `huggingface.co`, `us.aws.cdn.hf.co`, `www.youtube.com`, `i.ytimg.com`. YouTube watch pages ask for a login, so there are no transcripts; channel pages and preview images can be read.
- Clip pipeline: `products/story-clips/` (`python3 build.py episodes/<file>.json`). Voice models are fetched on demand and not tracked.
- Work cycles fire twice a day (00:33 and 12:33 UTC) into the founding session and follow `company/CYCLE.md`.
