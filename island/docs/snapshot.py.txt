#!/usr/bin/env python3
"""Build island/data/snapshot.json for the public web view.

The island's live records sit in the artifact database, which only works inside Claude.
The public web page reads this snapshot instead. Run once per work cycle:

  1. Save each collection with the artifact tool db_query (as_file: true).
     bus: orderBy "-n", limit 300. Others: limit 1000.
  2. python3 tools/snapshot.py bus=<file> state=<file> tasks=<file> ...

Each saved file has one JSON object per line: {"id", "data", "version", "updatedAt"}.
Email addresses are removed, because this file is public.
"""
import json, re, sys, datetime, pathlib

COLLECTIONS = ["bus", "state", "tasks", "asks", "reports", "ledger", "decisions", "lessons", "ideas", "kudos", "products", "votes"]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
OUT = pathlib.Path(__file__).resolve().parent.parent / "island" / "data" / "snapshot.json"


def clean(v):
    if isinstance(v, str):
        return EMAIL.sub("[email hidden]", v)
    if isinstance(v, list):
        return [clean(x) for x in v]
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items()}
    return v


TIER = {"fable": "top", "opus": "deep", "sonnet": "builder", "haiku": "light"}


def tiers(doc):
    for v in doc.values():
        if isinstance(v, dict) and v.get("model") in TIER:
            v["model"] = TIER[v["model"]]
    return doc


def main(argv):
    prev = {}
    if OUT.exists():
        try:
            prev = json.loads(OUT.read_text()).get("collections", {})
        except Exception:
            prev = {}
    cols = {c: prev.get(c, []) for c in COLLECTIONS}
    for arg in argv:
        name, _, path = arg.partition("=")
        if name not in COLLECTIONS:
            sys.exit("unknown collection: " + name)
        docs = []
        for line in pathlib.Path(path).read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if isinstance(row.get("data"), dict):
                data = clean(row["data"])
                if name == "asks":
                    # What the shareholder answers in the Mailbox is private: never export it.
                    data = {k: v for k, v in data.items() if not k.lower().startswith("answer")}
                if name == "state" and row["id"] == "agents":
                    data = tiers(data)
                docs.append({"id": row["id"], "data": data})
        cols[name] = docs
    snap = {"exportedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "collections": cols}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snap, ensure_ascii=False, separators=(",", ":")))
    print("wrote", OUT, {k: len(v) for k, v in cols.items()})


if __name__ == "__main__":
    main(sys.argv[1:])
