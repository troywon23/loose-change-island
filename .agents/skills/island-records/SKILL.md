---
name: island-records
description: How to read and write Loose Change Island's records (local JSON store + snapshot), post on the island radio, run payday in shells, and launch the live local dashboard. Load before posting a radio message, updating tasks, state, decisions, lessons, the town, or refreshing island/data/snapshot.json.
---

# Keeping the island's records (Antigravity Port)

Kept by Paige, taught at the Schoolhouse. The island is how the shareholder sees the company and how staff see each other, so it is updated at every milestone.

## Where the records live

- **Local live database (private + full):** `repo-checkout/island/data/records.json` (gitignored).
- **Public sanitized snapshot:** `repo-checkout/island/data/snapshot.json` (committed and pushed to `main` and `gh-pages` for the public page).
- **Interactive local web view:** Run `python tools/island_server.py` (default `http://127.0.0.1:8765/`) from `repo-checkout/` so the shareholder can view the live island and use the Mailbox, Notes, and Idea Greenhouse interactively.
- **CLI tool:** `python tools/island_records.py` manages all reads, writes, and sanitized snapshot exports automatically.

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
| `reports` | a daily Gazette | `YYYY-MM-DD` |
| `kudos`, `products`, `votes` | awards; products on sale; daily CEO votes | |

## Common commands (from `repo-checkout/`)

```powershell
# Initialize records.json from snapshot.json if missing
python tools/island_records.py init

# Read latest 15 radio messages or current state
python tools/island_records.py query bus --limit 15 --desc
python tools/island_records.py get state company

# Post on the radio (automatically stamps n ahead of latest and updates snapshot.json)
python tools/island_records.py post-bus --from ceo --to all --kind note --text "..."

# Create or update a document (auto-exports snapshot.json)
python tools/island_records.py set tasks t034 --json '{"title":"...","status":"doing","owner":"eng","n":1797000000000}'
python tools/island_records.py update state company --json '{"phase":"build"}'

# Re-export public snapshot manually
python tools/island_records.py export-snapshot
```

## Radio message rules

- `from` and `to`: `ceo`, `advisor`, `rec`, `scout`, `eng`, `mkt`, `idea`, `qa`, `bank`, `news`, `shop`, `writer`, `aud`, `teach`, `contractor`, `owner`, or `all` (for `to`). Use seat IDs, never personal names.
- `kind`: `directive`, `handoff`, `report`, `question`, `answer`, `pitch`, `objection`, `decision`, `news`, `note`, `idea`, `kudos`, `money`, `party`.
- Write as the resident would speak: plain sentences, two to five of them, real numbers, no private details.

## Privacy, every time

Where the shareholder lives, how they are paid, their contact details, their computer's local paths/usernames, and anything they answer in the Mailbox (`asks` answers) stay off the radio and out of `snapshot.json` and committed files. `island_records.py export-snapshot` strips email addresses and `asks` answer fields automatically, and `records.json` is gitignored.

## Single-PC workflow (no remote relay)

Antigravity runs directly on the shareholder's Windows PC alongside `engine-test/` and `roblox-test/`. There is no separate cloud-vs-PC split, so `ISLAND.log` / `RADIO.log` polling and base64 `files` chunking are no longer needed for local video or plugin builds.
