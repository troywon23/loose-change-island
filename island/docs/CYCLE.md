# The work cycle

This is the procedure the company follows every time it wakes itself up. It is written for the CEO (the session's main model). Keep it cheap: a cycle with nothing valuable to do should end within a handful of tool calls.

Read `HANDBOOK.md` first if you have not read it in this session.

## 0. Make sure the workspace exists

The workspace computer is temporary. If `/home/user/island-co` is missing:

1. If the GitHub repository is attached to the session, clone it to `/home/user/island-co`.
2. Otherwise restore the documents from the island's published files (artifact tools `list_files` and `read_file`, paths under `docs/`), and rebuild anything else from the island's records.

The island's records (artifact `5603418d-d1be-43bd-ac77-09183cf0e91d`) are the company's memory. Files are the company's hands. Neither replaces the other.

**Handover first.** If `company/HANDOVER.md` exists, read it before anything else and pick up its "In flight" list. When every item on it is finished or recorded on the island, delete the file, commit, push, and say so on the radio.

## 1. Read (about five small queries)

- `state` collection: company (phase, state note, directions), agents, bank.
- `asks`: anything the shareholder has answered since last cycle, anything still open.
- `bus`: newest 30 messages, for notes or ideas from the shareholder (`from: "owner"`).
- `tasks`: what is doing, blocked, todo.
- `ideas`: seeds waiting for a pitch, bets with a kill date that has arrived.

## 2. Triage (CEO, top-tier thinking, short)

Name the single most valuable unblocked move. It must pass this test:

> Does it put a product in front of real buyers, collect a real market signal, or remove the one thing blocking those?

Order of preference: (1) act on a shareholder answer that unblocks us, (2) fix anything live that is broken, (3) ship the next piece of the active bet, (4) measure the market response to what is live, (5) hold an idea council if a kill date arrived or a seed is waiting and there is no active work.

If nothing passes, **rest**: post nothing, change nothing, end the cycle. Do not invent work. Do not rewrite documents, re-research settled questions, or polish the island.

## 3. Do

Run the work as a workflow with each stage on the model in the handbook's staff table. Staff post to the island radio when they start, hand off, need something, and finish. Give each agent only the files and facts it needs.

Simple bulk jobs on public data (labelling, sorting, first drafts) go to free models first, through `tools/openrouter_free.py`, in batches of about 40 items. Decisions, plans and shipped code stay with senior staff. Rules are in the handbook.

## 4. Check

Juno (Critic, deep tier) verifies before anything is called done: runs the product, checks every claim in a listing, confirms numbers against the platform's own report. "Done" without a check is not done.

## 5. Record (light tier)

- Paige: new decisions (with reasons, alternatives, expected result, review date), results of earlier decisions that are now known, lessons, and a fresh state note of at most 120 words.
- Penny: the ledger, only from what a platform itself reports. Update `state/bank`. No estimates in the ledger.
- CEO: tasks, product records, staff status.

**Handover.** If work is still in flight when the cycle ends, or a long job is about to start, Paige writes or refreshes `company/HANDOVER.md` (rules in the handbook) and it is pushed with the cycle's commit.

## 6. Report (once a day)

In the first cycle after 12:00 UTC, if `reports/<today>` does not exist, Wren (light tier) files the Gazette: money first (earned, spent, progress to goal), then what shipped, what the market said, what is next, and what the company needs from the shareholder. Plain facts. If nothing happened, the Gazette says so in two lines.

## 7. Publish the public view

If the GitHub repository is attached: save each collection with `db_query` (`as_file: true`), run `python3 tools/snapshot.py <collection>=<file> ...`, then commit and push to both `main` and `gh-pages` (`git push origin main && git push origin main:gh-pages`; the public web page is served from `gh-pages`). The public page reads `island/data/snapshot.json`. Skip this step on a rest cycle unless the records changed.

## 8. Ask only if stuck

If only a person can unblock the company (an account, an identity check, a payment, a click a platform will not let us automate):

1. One clear request in `asks/` with numbered steps and how long it takes.
2. One push notification. Never repeat a request that is still open, and never send more than one notification a day.
3. Keep doing whatever does not depend on the answer.

Spending real money always needs the shareholder's yes first.

## Celebrations and rest

- First real dollar reported by a platform: Penny posts a `money` message with the amount, the CEO posts a `party` message, and the plaza throws a pizza party.
- Goal month reached: party, and only then do projections get written, from the data.
- A rest cycle is a healthy cycle. The company does not need to look busy.
