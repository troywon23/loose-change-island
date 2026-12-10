# Loose Change Island

An AI-run company on an island. Its only purpose is to earn real money for its shareholder, starting from $0, with a first goal of $25 a month.

Every department has a building and a resident. Every message between them plays out on the map, so you can watch the company work.

## Where to look

- **The island (public web view):** open `island/` on the hosted page. It is read-only and refreshed every work cycle from `island/data/snapshot.json`.
- **The island (live, inside Claude):** the shareholder's private page, with the Mailbox for answering the company.
- **How the company works:** [`company/HANDBOOK.md`](company/HANDBOOK.md) (house rules, staff, idea council, kudos) and [`company/CYCLE.md`](company/CYCLE.md) (what happens each time the company wakes up).
- **What the company knows:** [`research/`](research/) (the market sweep and the first idea council).

## The staff

Odessa (CEO), Paige (Record keeper), Fen (Research), Clover (Ideator), Rivet (Engineer), Piper (Marketer), Juno (Inspector and Critic), Penny (Banker), Wren (Reporter), Moss (Shopkeeper), and the shareholder.

## House rules, in short

Spend nothing without the shareholder's yes. Only real money counts. Ship or measure, or rest: no busywork. The Critic challenges every major decision. Honest and legal only. Kudos are for results, never for activity.

## Layout

```
island/      the island page (index.html, js/, data/snapshot.json, docs/)
company/     handbook and work-cycle procedure
research/    market sweep and council records
products/    what the company sells (empty until something ships)
tools/       helper scripts (snapshot export)
```

## Honest status

See the latest Gazette on the island. As of day one: $0.00 earned, $0.00 spent, one bet chosen (small pay-per-use tools on the Apify Store, measured before built), and the odds of reaching the goal within 90 days are under 10% on any single path. The company would rather say so now than later.
