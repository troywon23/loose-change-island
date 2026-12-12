# SchemaForge — Tag & Attribute Studio (Roblox Studio Plugin)

**Target Price:** $4.99 USD (Creator Store via Stripe)
**Status:** Prototype built; Gate 1 (niche gap verified via DevForum search) passed; awaiting Gate 2 (shareholder Stripe Seller Onboarding on `create.roblox.com`) and live Studio QA.

## Why Builders Pay for This

Modern Roblox games rely on `CollectionService` tags + native `Instance` Attributes, yet Studio lacks built-in schema checks and bulk tooling:
1. **No schema validation:** Studio won't tell you which 3 of your 60 `Enemy` models are missing `MaxHealth` or have `Speed` stored as a `string` instead of a `number`.
2. **Painful legacy migration:** Old kits and models store stats in `IntValue` / `StringValue` / `BoolValue` / `Color3Value` children instead of native Attributes.
3. **Manual Luau typing:** Writing `--!strict` attribute types by hand drifts out of sync with placed instances.

## Features

- **Infer Schema from Selection:** Select one finished model/part and auto-generate a typed attribute schema for its tag.
- **Place-Wide Audit:** Scans `Workspace`, `ReplicatedStorage`, `ServerStorage`, `StarterGui`, and `StarterPack` for missing attributes, type mismatches, numeric out-of-range values, and legacy `ValueBase` objects. Click any finding to select the instance in Studio.
- **One-Click Batch Auto-Fix & Migrate (Undoable):** Stamps missing default attributes or migrates `ValueBase` children into native Attributes in a single `ChangeHistoryService` undo step.
- **Luau `--!strict` Type Exporter:** Writes `ReplicatedStorage.SchemaForgeTypes` `ModuleScript` with exact attribute types for autocomplete.

## Local Build & Studio Install

```powershell
# Build build/SchemaForge.rbxmx
python tools/build_rbxmx.py

# Run verification tests
python -m pytest -q
```

To test in Roblox Studio on Windows:
1. Copy `build/SchemaForge.rbxmx` into `%LOCALAPPDATA%\Roblox\Plugins\SchemaForge.rbxmx` (or right-click the built model in Studio → **Save / Publish as Plugin**).
2. Open any place in Roblox Studio → **Plugins** tab → **SchemaForge**.

## Gate 2 (Shareholder Action Before Publishing)
1. Open [create.roblox.com](https://create.roblox.com) → **Creator Dashboard** → **Seller Onboarding** and complete the Stripe seller application (~15 min, $0).
2. Once status reaches **Success**, publish `SchemaForge.rbxmx` from Roblox Studio and set the USD price ($4.99 recommended launch tier).
