#!/usr/bin/env python3
"""Local-first records store for Loose Change Island (Antigravity port).

Replaces the Claude ArtifactData database with a local JSON database at
`island/data/records.json` (gitignored) and exports sanitized public state to
`island/data/snapshot.json`.

Usage:
  python tools/island_records.py init
  python tools/island_records.py query bus --limit 15 --desc
  python tools/island_records.py get state company
  python tools/island_records.py post-bus --from ceo --to all --kind note --text "..."
  python tools/island_records.py set tasks t034 --json '{"title": "..."}'
  python tools/island_records.py update state company --json '{"phase": "build"}'
  python tools/island_records.py export-snapshot
"""
import argparse
import datetime
import json
import pathlib
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
RECORDS_PATH = ROOT / "island" / "data" / "records.json"
SNAPSHOT_PATH = ROOT / "island" / "data" / "snapshot.json"

COLLECTIONS = [
    "bus", "state", "tasks", "asks", "reports", "ledger",
    "decisions", "lessons", "ideas", "kudos", "products", "votes",
]
PRIVATE_COLLECTIONS = ["files"]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
TIER = {"fable": "top", "opus": "deep", "sonnet": "builder", "haiku": "light"}


def _clean(v):
    if isinstance(v, str):
        return EMAIL.sub("[email hidden]", v)
    if isinstance(v, list):
        return [_clean(x) for x in v]
    if isinstance(v, dict):
        return {k: _clean(x) for k, x in v.items()}
    return v


def _normalize_tiers(doc):
    out = {}
    for k, v in doc.items():
        if isinstance(v, dict) and v.get("model") in TIER:
            v = dict(v, model=TIER[v["model"]])
        out[k] = v
    return out


def _utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_records():
    """Load local records.json, seeding from snapshot.json if absent."""
    if RECORDS_PATH.exists():
        return json.loads(RECORDS_PATH.read_text(encoding="utf-8"))
    cols = {c: [] for c in COLLECTIONS + PRIVATE_COLLECTIONS}
    if SNAPSHOT_PATH.exists():
        snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8")).get("collections", {})
        for c in COLLECTIONS:
            cols[c] = snap.get(c, [])
    db = {"seededAt": _utc_now(), "updatedAt": _utc_now(), "collections": cols}
    save_records(db, export=False)
    return db


def save_records(db, export=True):
    """Persist local records.json and optionally export sanitized snapshot.json."""
    db["updatedAt"] = _utc_now()
    RECORDS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RECORDS_PATH.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    if export:
        export_snapshot(db)


def export_snapshot(db=None):
    """Write sanitized public snapshot.json (emails and private ask answers stripped)."""
    if db is None:
        db = load_records()
    cols = {}
    src = db.get("collections", {})
    for c in COLLECTIONS:
        docs = []
        rows = src.get(c, [])
        if c == "bus":
            rows = sorted(rows, key=lambda r: (r.get("data", {}).get("n", 0), r.get("id", "")), reverse=True)[:300]
        for row in rows:
            data = _clean(row.get("data", {}))
            if c == "asks":
                data = {k: v for k, v in data.items() if not k.lower().startswith("answer")}
            if c == "state" and row.get("id") == "agents":
                data = _normalize_tiers(data)
            docs.append({"id": row["id"], "data": data})
        cols[c] = docs
    snap = {"exportedAt": _utc_now(), "collections": cols}
    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(json.dumps(snap, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return snap


def next_bus_stamp(db):
    """Return a strictly increasing epoch-ms timestamp ahead of the newest bus message."""
    bus = db["collections"].get("bus", [])
    max_n = max((int(r.get("data", {}).get("n", 0) or 0) for r in bus), default=0)
    now_ms = int(time.time() * 1000)
    return max(now_ms, max_n + 60_000)


def post_bus(from_id, to_id, kind, text, amount=0):
    """Append a radio message to the bus collection and export snapshot."""
    db = load_records()
    n = next_bus_stamp(db)
    ts = datetime.datetime.fromtimestamp(n / 1000, tz=datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    doc_id = f"m{n}-{from_id}"
    data = {"n": n, "ts": ts, "from": from_id, "to": to_id, "kind": kind, "text": text}
    if amount:
        data["amount"] = amount
    upsert_doc(db, "bus", doc_id, data)
    save_records(db, export=True)
    return {"id": doc_id, "data": data}


def upsert_doc(db, collection, doc_id, data, merge=False):
    rows = db["collections"].setdefault(collection, [])
    for row in rows:
        if row.get("id") == doc_id:
            if merge and isinstance(row.get("data"), dict) and isinstance(data, dict):
                row["data"] = {**row["data"], **data}
            else:
                row["data"] = data
            return row
    row = {"id": doc_id, "data": data}
    rows.append(row)
    return row


def _parse_json_arg(raw):
    p = pathlib.Path(raw)
    if p.exists() and p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return json.loads(raw)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init")
    sub.add_parser("export-snapshot")

    q = sub.add_parser("query")
    q.add_argument("collection", choices=COLLECTIONS + PRIVATE_COLLECTIONS)
    q.add_argument("--limit", type=int, default=50)
    q.add_argument("--desc", action="store_true")

    g = sub.add_parser("get")
    g.add_argument("collection", choices=COLLECTIONS + PRIVATE_COLLECTIONS)
    g.add_argument("id")

    pb = sub.add_parser("post-bus")
    pb.add_argument("--from", dest="from_id", required=True)
    pb.add_argument("--to", dest="to_id", default="all")
    pb.add_argument("--kind", default="note")
    pb.add_argument("--text", required=True)
    pb.add_argument("--amount", type=float, default=0)

    sd = sub.add_parser("set")
    sd.add_argument("collection", choices=COLLECTIONS + PRIVATE_COLLECTIONS)
    sd.add_argument("id")
    sd.add_argument("--json", required=True)

    ud = sub.add_parser("update")
    ud.add_argument("collection", choices=COLLECTIONS + PRIVATE_COLLECTIONS)
    ud.add_argument("id")
    ud.add_argument("--json", required=True)

    args = ap.parse_args(argv)
    if args.cmd == "init":
        db = load_records()
        print("initialized", RECORDS_PATH, {k: len(v) for k, v in db["collections"].items()})
        return 0
    if args.cmd == "export-snapshot":
        snap = export_snapshot()
        print("exported", SNAPSHOT_PATH, {k: len(v) for k, v in snap["collections"].items()})
        return 0
    if args.cmd == "query":
        db = load_records()
        rows = list(db["collections"].get(args.collection, []))
        def _sort_key(r):
            raw_n = r.get("data", {}).get("n", 0)
            try:
                num = int(raw_n) if raw_n is not None else 0
            except (TypeError, ValueError):
                num = 0
            return (num, str(r.get("id", "")))

        rows.sort(key=_sort_key, reverse=args.desc)
        print(json.dumps(rows[: args.limit], ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "get":
        db = load_records()
        for r in db["collections"].get(args.collection, []):
            if r.get("id") == args.id:
                print(json.dumps(r, ensure_ascii=False, indent=2))
                return 0
        print(f"not found: {args.collection}/{args.id}", file=sys.stderr)
        return 1
    if args.cmd == "post-bus":
        doc = post_bus(args.from_id, args.to_id, args.kind, args.text, args.amount)
        print(json.dumps(doc, ensure_ascii=False, indent=2))
        return 0
    if args.cmd in ("set", "update"):
        db = load_records()
        data = _parse_json_arg(args.json)
        doc = upsert_doc(db, args.collection, args.id, data, merge=(args.cmd == "update"))
        save_records(db, export=True)
        print(json.dumps(doc, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
