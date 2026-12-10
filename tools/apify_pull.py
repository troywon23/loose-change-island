#!/usr/bin/env python3
"""Pull the public Apify Store catalog into a slim JSONL file (one Actor per line).

Uses only the public listing endpoint, no token. Polite: one request at a time.
  python3 tools/apify_pull.py research/apify/store.jsonl
"""
import json, sys, time, urllib.request

OUT = sys.argv[1]
URL = "https://api.apify.com/v2/store?limit=1000&offset=%d"


def fetch(offset, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(URL % offset, timeout=120) as r:
                return json.load(r)["data"]
        except Exception as e:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def slim(a):
    p = a.get("currentPricingInfo") or {}
    events = ((p.get("pricingPerEvent") or {}).get("actorChargeEvents")) or {}
    ev = {}
    for name, e in events.items():
        tiers = e.get("eventTieredPricingUsd") or {}
        price = e.get("eventPriceUsd")
        if price is None and tiers:
            price = (tiers.get("BRONZE") or tiers.get("FREE") or {}).get("tieredEventPriceUsd")
        ev[name] = price
    s = a.get("stats") or {}
    return {
        "id": a.get("id"), "user": a.get("username"), "name": a.get("name"), "title": a.get("title"),
        "desc": (a.get("description") or "")[:400], "cats": a.get("categories") or [], "notice": a.get("notice"),
        "verified": a.get("isVerified"), "model": p.get("pricingModel"), "events": ev,
        "ppr": p.get("pricePerUnitUsd"), "rent": p.get("pricePerUnitUsd") if p.get("pricingModel") == "FLAT_PRICE_PER_MONTH" else None,
        "u": s.get("totalUsers", 0), "u7": s.get("totalUsers7Days", 0), "u30": s.get("totalUsers30Days", 0), "u90": s.get("totalUsers90Days", 0),
        "runs": s.get("totalRuns", 0), "rating": s.get("actorReviewRating"), "reviews": s.get("actorReviewCount", 0),
    }


def main():
    seen, offset, total = set(), 0, None
    with open(OUT, "w") as f:
        while True:
            d = fetch(offset)
            total = d.get("total", total)
            items = d.get("items") or []
            if not items:
                break
            for a in items:
                if a.get("id") in seen:
                    continue
                seen.add(a.get("id"))
                f.write(json.dumps(slim(a), ensure_ascii=False) + "\n")
            offset += len(items)
            if offset % 10000 == 0:
                print(offset, "/", total, flush=True)
            time.sleep(0.25)
    print("done", len(seen), "of", total)


if __name__ == "__main__":
    main()
