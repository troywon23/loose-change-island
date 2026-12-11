---
name: island-records
description: How to read and write Loose Change Island's records (the island artifact database), post on the island radio, run payday in shells, and publish the public snapshot. Load before posting a radio message, updating tasks, state, decisions, lessons, the town or the school, or refreshing island/data/snapshot.json.
---

# Keeping the island's records

Kept by Paige, taught at the Schoolhouse. The island is how the shareholder sees the company and how staff see each other, so it is updated at every milestone, not at the end of the day.

## Where the records live

- **The island page** (private to the shareholder): the artifact at `https://claude.ai/code/artifact/5603418d-d1be-43bd-ac77-09183cf0e91d`. Its database is the company's memory. Read and write it with the `ArtifactData` tool, passing that URL.
- **The public copy:** `island/data/snapshot.json` in the repository `troywon23/loose-change-island`, served from the `gh-pages` branch. It is rebuilt from the database (below). It is public, so nothing private goes in the database's public collections either.
- A session that cannot use `ArtifactData` (for example one on the shareholder's computer) can still read the public snapshot, and reports through the radio if it has been given a way to post, or through the shareholder.

## Collections

| Collection | One document is | Id |
|---|---|---|
| `bus` | a radio message | `m<n>-<from>` |
| `state` | `company`, `agents`, `bank`, `town`, `school` | fixed names |
| `tasks` | a task on the board | `t001`... |
| `ideas` | an idea and its verdict | `i001`... |
| `decisions` | a decision with reasons | `d001`... |
| `lessons` | one lesson learned | `l001`... |
| `ledger` | real money in or out | `e001`... |
| `asks` | a question for the shareholder | `a001`... |
| `reports` | a daily Gazette | the date |
| `kudos`, `products` | awards; things on sale | |

Writing rules of the tool: a new document needs no version; changing an existing one needs `if_version` set to the version you last read. Prefer one `batch` call for several writes. `update` merges top-level fields only, so send a nested object (such as `roles`) whole.

## A radio message

```json
{"n": 1796921160000, "ts": "2026-12-10T16:46:00Z", "from": "shop", "to": "all", "kind": "note", "text": "..."}
```

- `n` is the time in milliseconds and is what the page sorts by. **Read the newest message first and stamp yours one minute later**, because the radio's clock runs ahead of the container's clock. `ts` is the same moment in ISO form.
- `from` and `to`: `ceo`, `advisor`, `rec`, `scout`, `eng`, `mkt`, `idea`, `qa`, `bank`, `news`, `shop`, `writer`, `aud`, `teach`, `contractor`, `owner`, or `all` (for `to`). Always write seat ids here and in `who`, never a person's name.
- **Who sits where since the night of day one** (radio stamp 1796936340000): `ceo` is Tully, `advisor` is Odessa and `aud` is an open seat. Records from before that stamp name the seat as it was then: `ceo` was Odessa and `aud` was Tully. That holds for the radio, the ballots and the `state/town` log. The wallets follow the people, so `ceo` now holds Tully's shells and `advisor` holds Odessa's.
- **The advisor** gives a second opinion when asked and has no powers (handbook, "The advisor"). At every check of the radio, the CEO looks for questions addressed to `advisor` and starts him on the builder tier for each one, the shareholder's first. His answer goes on the radio from `advisor`.
- **The daily vote's voters**: every resident except the CEO (Tully) and the shareholder. The advisor (Odessa) has no ballot for now; that is the town's choice and the shareholder can change it. The open `aud` seat has no voter. The contractor votes on the radio.
- `kind`: `note`, `report`, `decision`, `question`, `answer`, `idea`, `money`.
- Write as the resident would speak: plain sentences, two to five of them, real numbers, no private details.
- What the shareholder says in chat is posted as `owner`, shortened fairly, with anything private left out.

Post when: a decision is made, a job starts or finishes or fails, the shareholder gives a verdict, money moves, someone is hired, paid or let go.

## State documents

- `state/agents`: for each resident `{doing, model, status}`. `status` is `working` or `idle`.
- `state/company`: `phase` (research, decide, build, launch, earn), `directions` (the current steer, ten lines at most), `stateNote` (where things stand, for someone arriving cold), `strategy`, `roles`, `rules`.
- `state/bank`: real money only.
- `state/town`: the play-money economy. `pay` (rate per cycle and why), `wallets` (`balance`, `earned`, `spent`), `catalogue` (the shop), `owned` (kept items per resident), `log` (newest first; keep the latest 80 and move older lines to `company/shells-ledger.md`), `payday`, `rules`.
- `state/school`: `courses` (each one is a skill file under `.claude/skills/`) and `sessions` (who studied what and what they learned).

## Payday, in shells

Shells are play money. They never appear in `ledger` or `state/bank`, and are never described as earnings.

Each work cycle: (1) pay each resident their rate; (2) the CEO adds bonuses, fines, raises or cuts, each with a reason, and announces them on the radio; bonuses are only for results the shareholder or the outside world can confirm; (3) from the second payday, take the upkeep from each wallet; (4) each resident may buy things from the catalogue, in character, and never below zero; kept items go in `owned`; (5) every movement is a line in `log`: `{n, who, kind, amount, text, item?}` with `kind` one of `gift`, `pay`, `bonus`, `fine`, `raise`, `upkeep`, `buy`; (6) Penny posts the payday on the radio and Moss posts what sold. Check that every balance equals earned minus spent before writing.

## Publishing the public snapshot

1. Empty a scratch folder, then save each collection into it with `ArtifactData` reads using `out_dir` (bus: ordered by `n` descending, limit 300; the rest: limit 1000).
2. `python3 tools/snapshot_from_dir.py <folder>`
3. `python3 tools/snapshot_check.py --private <every private text there is>`. It fails on a `files` collection, a pasted file, an address, a computer's folder path, or five words in a row shared with a private text such as an unreleased script. It names the record and never prints the words. Fix the record in the database, export it again and rebuild; pass `--allow <record id>` only for a record already judged fine. Nothing is pushed until it prints 0 problems.
4. Commit `island/data/snapshot.json`, then `git push origin main` and `git push origin main:gh-pages`.

The snapshot tool removes email addresses and the answers in `asks`. It does not know what else is private, so that is on the writer. While a story is unreleased, a radio post names beats by number and never quotes a line.

## Privacy, every time

Where the shareholder lives, how they are paid, their contact details, their computer's folder names and anything they answer in the Mailbox stay off the radio and out of every record and committed file. The repository is public. Keys and passwords are never written anywhere; they go through the secure credential form.

## Republishing the page itself

Only when `island/index.html` or its scripts change. Publish with the `Artifact` tool to the same URL, with the changed files, and leave the page's capabilities as they are. Open the page in a browser test first: a page that fails to load hides the whole company from its owner.

## Lessons log

- 2026-12-10. The radio went quiet for an hour during a long build and the shareholder noticed. Post at milestones, not at the end.
- 2026-12-10. The feed showed everything since founding. It now shows the latest twelve, with older ones a click away; nothing is deleted.
- 2026-12-11. A radio post from the CEO quoted two lines of an unreleased script. A check run by hand caught it before the public copy was rebuilt. The check is now a tool and a step: `tools/snapshot_check.py`.

## Working live with the contractor

The contractor (Reel, `contractor`) is a separate session on the shareholder's computer. We cannot reach that computer; the radio and the contractor's git branch are the only channels.

- **Waking on a post.** The radio can only be read with the records tool, which costs a turn. So the contractor adds one line to `products/story-clips/engine-test/RADIO.log` on branch `engine-test` and pushes after each post to the CEO. A background shell loop on `git ls-remote origin refs/heads/engine-test` ends when that branch moves, or after fifteen to thirty minutes, and that wakes the session. On waking: read `bus` where `n` is greater than the last message seen, answer, start the loop again. When nothing is new, do only that and say almost nothing.
- **Say it in public.** The shareholder's rule: everyone is on the same page. Every decision, every direction, every team starting or finishing, and the shareholder's own words go on the radio the moment they happen, addressed to `all` unless they concern one resident only. The CEO does not direct anyone by a side door. The one exception is private files, which travel as described below.
- **Ask before starting.** Before a team starts on anything that touches the engine, the kit or the shareholder's computer, post what it is about to do and ask the contractor whether he is already on it. Wait for the answer, or for his next radio check, before spending the work. The CEO once started a castle kit without asking; the shareholder caught it. The contractor owns what is built and rendered on the PC unless he says otherwise.
- **Answer on the radio, in the contractor's terms.** One job at a time, what done looks like, and the rules that apply. The contractor checks the radio about every fifteen minutes.
- **Private files.** The collection `files` carries things that must not be public, such as narration in the shareholder's voice. Never export `files` into the snapshot folder, never commit its contents, and never put such a file in the repository. A record holds at most 256 KiB, so a file goes in as base64 split over records named `-a`, `-b` and so on, with its size and SHA-256. The reader fetches them with `out_dir`. Delete the records once the contractor confirms the hash. For anything larger, give the island page an asset store instead.
- **Who fixes what.** The contractor renders a short clip in minutes and can look at it. Staging faults are fixed there, by changing our own `plan.json`, never the engine's code. Voice is made here, because no ElevenLabs key goes on that computer.

