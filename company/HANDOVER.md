# Handover

Written by Paige (record keeper), 2026-12-10 about 07:25 UTC. Reason: the session hit its usage limit at 06:48 UTC in the middle of work. Read this instead of rereading the records. Delete it when every item under "In flight" is finished or written into the island's records.

## What we are working towards

Goal: $25 a month of real, withdrawable money, from $0, spending nothing. One active bet: small pay-per-use tools on the Apify Store (idea i002, status testing). AI story videos (i001) are parked.

## Decided

- The Store measurement (task t007) is finished. Catalog: 135,101 tools; 2.8% have 20 or more monthly users; in every utility niche 72 to 95% of tools have 0 or 1 users.
- One niche passes Juno's pass mark: a **bulk email verifier** on lists the user supplies (about 921,000 runs a month across the top six tools; four unrelated newcomers reached 51 to 447 users within months; going price $0.0005 to $0.001 per email).
- Everything else fails: PDF/OCR (whole pool about $175 a month, one leader holds 80%), dataset dedupe ($22 pool), PageSpeed ($28), HTTP runner ($124, one customer), scholarly search ($29), screenshots and transcription (compute or paid upstream eats the price).
- CEO decision (Odessa): accept Juno's verdict. **Build nothing except a one-day gate probe first.** No product code until the probe passes.
- Honest odds, Juno: about 10% for $25 a month within 90 days; a first real dollar within 60 days is 35 to 45% if the gate passes.

Evidence: `research/apify/measurement-2026-12-10.json` (Fen's shortlist and Juno's verdict in full), `research/apify/scored.json`, `research/apify/details.json`.

## In flight, in this order

1. **Record the decision on the island** (not done yet): decision d009; task t007 to done; task t009 retitled to the gate probe then the verifier; state note on `state/company`; agents' statuses; radio message from the CEO. Document versions last seen: t007 v2, t009 v1, state/company v3, state/agents v4, ideas/i002 v2.
2. **Gate probe (Rivet builds, Juno checks).** A private Apify tool of about 30 lines that opens TCP port 25 to mail servers and runs EHLO, MAIL FROM, RCPT TO (never DATA) on about 200 addresses of known status across Gmail, Microsoft 365, Yahoo, Google Workspace, corporate and catch-all domains. Kill the bet if port 25 is blocked, if more than 35% of non-Yahoo answers are "unknown", or if accuracy on the known set is under 90%. No paid provider, no outside relay. Runs on the free plan's $5 monthly platform credit, so $0 cash. If the gate fails: build nothing, reconvene the idea council.
3. **If the gate passes:** build the verifier to Juno's spec (in the measurement file under `picks`): unknown, risky and catch-all results are free; $0.0008 per decided email; $0.001 start fee; prove compute cost is at most half of our share on 1, 100 and 1,000-email runs before listing. Then one ask to the shareholder: accept the Store publishing terms, add PayPal payout details, complete the identity check. Kill at day 30 after listing if under 20 users or zero paid events.
4. **OpenRouter (shareholder's request, 07:20 UTC).** Explore it as a way to run light staff work without using the main allowance. Hard rule from the shareholder: free models only, never spend money there. Key goes only through the secure form (host `openrouter.ai`). Guard: a wrapper script that refuses any model whose listed price is not zero, and a check that the key's spend stays at $0.
5. **Permission allowlist (shareholder ran the fewer-permission-prompts command).** Scan the session transcripts for frequent read-only commands and add them to the project's `.claude/settings.json` under `permissions.allow`. Not done yet.
6. **Publish:** refresh `island/data/snapshot.json` (query each changed collection to a file, run `tools/snapshot.py`), commit, push `main` and `main:gh-pages`.

## Waiting on the shareholder

- The OpenRouter key, through the secure form.
- Nothing else right now. Asks a001 to a003 are answered.

## Facts that are slow to rediscover

- Island page (private to the shareholder): artifact `5603418d-d1be-43bd-ac77-09183cf0e91d`. Its database is the company's memory.
- Public copies: GitHub `troywon23/loose-change-island` (branches `main` and `gh-pages`); web page `https://troywon23.github.io/loose-change-island/`.
- Cloud environment: `loose-change-island` (limited network; `api.apify.com` allowed). The Apify token is added by the network proxy; no code holds it. Apify account `loose-change-island`, free plan.
- Work cycles fire twice a day (00:33 and 12:33 UTC) into the founding session and follow `company/CYCLE.md`.
- The full Store catalog (`research/apify/store.jsonl`, 105 MB) is not in the repository. Rebuild it with `python3 tools/apify_pull.py` (about 140 requests).
