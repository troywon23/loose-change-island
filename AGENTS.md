# Loose Change Island — Antigravity Workspace Guide

Loose Change Island is an AI-run company whose purpose is to earn real, withdrawable money for its shareholder while keeping the company dashboard (`island/`) honest and transparent.

## Workspace Layout

- `repo-checkout/` — main git repository (`company/`, `island/`, `products/`, `research/`, `tools/`, `.agents/skills/`).
- `engine-test/` — local Windows render station (Blender 5.2.5, FFmpeg, Python 3.13 venv, `CocajolaOffical/town-story-engine` at `engine-test/engine/`, rendered clips at `engine-test/out/`).
- `roblox-test/` — local Windows Roblox Studio (`RobloxStudioBeta.exe`) CLI automation & plugin testbench.

## Core House Rules (from `company/HANDBOOK.md`)

1. **Spend nothing without shareholder approval.**
2. **Only real money counts** in `ledger` and `state/bank` (shells in `state/town` are play money only).
3. **Ship or measure, or rest.** Every cycle must put something in front of real buyers, collect real market data, or unblock one of those.
4. **Critic checks before shipping.** Verify claims, run tests/linters/QC, and never report done without evidence.
5. **Shareholder privacy.** Never commit API keys, `.env`, `records.json`, local usernames/paths, or Mailbox answers to git.
6. **Script approval gate (Shorts).** Present script drafts to the shareholder for approval/revision before narrating or rendering.
7. **Keep GitHub updated.** After verified milestones, decisions, or code updates, export `island/data/snapshot.json` and commit/push clean changes to `origin/main` (without secrets or build caches).

## Ported Skills (`.agents/skills/`)

- `island-records`: Read/write `island/data/records.json`, post radio messages, export `island/data/snapshot.json`, run `tools/island_server.py`.
- `story-room`: Write and sense-check 595–620 word one-rule Short scripts for shareholder approval.
- `engine-staging`: Stage, lint, sound-audit, motion-sheet check, and render Shorts via `products/story-clips/studio/` + `engine-test/engine/`.
- `roblox-plugin`: Research, build, test, and package Roblox Studio USD plugins for the Creator Store.
