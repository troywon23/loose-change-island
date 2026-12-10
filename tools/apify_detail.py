#!/usr/bin/env python3
"""Fetch public detail for candidate Actors: run statistics, age, last build.

  python3 tools/apify_detail.py research/apify/candidates.json research/apify/details.json
The API token is added by the session's network proxy; none is stored here.
"""
import json, sys, time, urllib.request

src, out = sys.argv[1], sys.argv[2]
cands = json.load(open(src))
res = {}
for n, c in enumerate(cands):
    url = "https://api.apify.com/v2/acts/%s" % c["id"]
    for k in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                d = json.load(r)["data"]
            break
        except Exception as e:
            d = None
            time.sleep(2 * (k + 1))
    if not d:
        continue
    s = d.get("stats") or {}
    pi = (d.get("pricingInfos") or [])
    res[c["id"]] = {
        "created": d.get("createdAt"), "modified": d.get("modifiedAt"), "deprecated": d.get("isDeprecated"),
        "notice": d.get("notice"), "runs30": s.get("publicActorRunStats30Days"), "lastRun": s.get("lastRunStartedAt"),
        "build": ((d.get("taggedBuilds") or {}).get("latest") or {}).get("finishedAt"), "bookmarks": s.get("bookmarkCount"),
        "priceChanges": len(pi), "readme": (d.get("readmeSummary") or "")[:700], "standby": bool((d.get("actorStandby") or {}).get("isEnabled")),
    }
    if n % 100 == 0:
        print(n, "/", len(cands), flush=True)
    time.sleep(0.12)
json.dump(res, open(out, "w"))
print("done", len(res))
