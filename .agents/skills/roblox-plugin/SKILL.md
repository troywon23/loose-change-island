---
name: roblox-plugin
description: How Loose Change Island researches, builds, tests in local Roblox Studio, and ships paid USD Studio plugins for the Roblox Creator Store.
---

# Roblox Creator Store USD Plugin Playbook

## Monetization & Policy Rules

- **USD via Stripe:** Creator Store plugins are priced in USD ($4.99 minimum, $249.99 maximum). Roblox administers seller payouts via Stripe (30-day escrow, paid monthly on the 1st to the shareholder's bank). No Robux or 30,000-Robux DevEx floor.
- **No spam or bloat:** Only ship plugins solving a real, recurring Studio workflow pain point where buyers already pay ($4.99–$19.99) and free alternatives fall short.
- **Honest disclosure:** Disclose AI assistance accurately where applicable; never fake reviews or inflate stats.

## Two-Gate Validation Rule

1. **Gate 1 — Niche Demand Check (staff, $0):** Before writing shipping code, verify Creator Store / DevForum demand: real builder pain, existing paid plugins or clear willingness to pay, and no dominant free plugin with 100k+ installs solving the exact workflow cleanly.
2. **Gate 2 — Seller Onboarding (shareholder, $0, ~15 min):** Shareholder completes Stripe Seller Onboarding on Roblox Creator Hub (`create.roblox.com`) and confirms `Success` status before publishing paid listings.

## Local Build & Test on Windows

- `RobloxStudioBeta.exe` is available locally under `%LOCALAPPDATA%\Roblox\Versions\`.
- Pure Luau logic (parsers, validators, math, state machines) must be modularized and tested independently so bugs are caught outside Studio.
- Studio UI & API integration (`DockWidgetPluginGui`, `ChangeHistoryService`, `Selection`, `StudioService`) can be smoke-tested via Studio CLI (`--task RunScript`) or local `.rbxmx` / `.lua` plugin installation in `%LOCALAPPDATA%\Roblox\Plugins\`.
- Publishing & USD pricing are done by the shareholder via Studio ("Save/Publish as Plugin") and Creator Dashboard, using prepared listing copy, icon/thumbnail assets, and documentation from `products/<plugin-name>/`.
