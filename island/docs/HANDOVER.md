# Handover

Written by Paige (record keeper), 2026-12-10, last updated about 08:00 UTC. Reason: the session hit its usage limit at 06:48 UTC in the middle of work. Read this instead of rereading the records. Delete it when every item under "In flight" is finished or written into the island's records.

## What we are working towards

Goal: $25 a month of real, withdrawable money, from $0, spending nothing. One active bet: small pay-per-use tools on the Apify Store (idea i002, status testing). AI story videos (i001) are parked.

## Decided

- The Store measurement (task t007) is finished: 135,101 tools; one niche passed (bulk email verifier); every other clean niche earns less than $25 a month in total.
- **The email verifier failed its gate (decision d010).** A private probe on Apify (`products/email-verifier/probe`, tool name `port25-probe`) showed port 25 is blocked there: 0 of 11 mail servers reachable from two machines, 5 of 5 other ports open, Apify's proxy answers 403. Nothing was built. Cost: $0.004 of free platform credit.
- **The Apify Store bet (idea i002) is parked.** Reopen with a budget for an outside mail relay, or after a fresh measurement in about 90 days.
- Juno has the first kudos (k001, shout-out) for insisting on the gate.
- **Free OpenRouter models work for simple jobs.** `tools/openrouter_free.py` refuses anything that is not free. Best so far: `meta/muse-ember-1.1:free` with `--reasoning none`, about 37 items per request: 111 labels in about 30 seconds, $0, about 92% agreement with the light tier. Big single requests come back empty. Allowance: 50 free requests a day for the whole account.
- All of this is recorded on the island (decisions d009 and d010, lessons l006 to l008, tasks t007, t009 done, t010 doing).

Evidence: `research/apify/measurement-2026-12-10.json`, the probe folder, the island's Archive.

## In flight, in this order

1. **Second idea council (task t010): not held yet.** The first attempt (10 December, about 07:50 UTC) stopped at once: an automatic safety check ended Clover's working session before any pitch was written, and Juno then reviewed an empty pitch. Run it again **in a fresh session**: Clover pitches the three strongest remaining ideas (seeds i003 to i007 plus anything new), Juno argues, the CEO decides and records it. Rules: $0, honest odds, name the one test that could kill each idea and run it before building. The workflow must stop if the pitch stage returns nothing.
2. **Publish after each step:** refresh `island/data/snapshot.json`, commit, push `main` and `main:gh-pages`.

## Waiting on the shareholder

- A fresh session to hold the council in (start one on this repository and say: read `company/HANDOVER.md` and continue). The scheduled work cycles still fire into the founding session and may need to be pointed at the new one.
- Asks a001 to a003 are answered. The OpenRouter key is saved (spending cap $0).

## Facts that are slow to rediscover

- Island page (private to the shareholder): artifact `5603418d-d1be-43bd-ac77-09183cf0e91d`. Its database is the company's memory.
- Public copies: GitHub `troywon23/loose-change-island` (branches `main` and `gh-pages`); web page `https://troywon23.github.io/loose-change-island/`.
- Cloud environment: `loose-change-island` (limited network; `api.apify.com` allowed). The Apify token is added by the network proxy; no code holds it. Apify account `loose-change-island`, free plan.
- Work cycles fire twice a day (00:33 and 12:33 UTC) into the founding session and follow `company/CYCLE.md`.
- The full Store catalog (`research/apify/store.jsonl`, 105 MB) is not in the repository. Rebuild it with `python3 tools/apify_pull.py` (about 140 requests).
