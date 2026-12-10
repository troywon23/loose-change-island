#!/usr/bin/env python3
"""Build island/data/snapshot.json from a folder of exported records.

The artifact database tool can save each collection as one JSON file per document:
    <dir>/<collection>/<doc_id>.json
(read each collection with out_dir=<dir>; bus: order by n descending, limit 300; the rest: limit 1000).
This turns that folder into the one-line-per-document files tools/snapshot.py expects and runs it.

    python3 tools/snapshot_from_dir.py <dir>

Delete the folder before exporting, so that documents removed from the database do not linger.
"""
import json, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
COLLECTIONS = ["bus", "state", "tasks", "asks", "reports", "ledger", "decisions", "lessons", "ideas", "kudos", "products", "votes"]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = pathlib.Path(sys.argv[1])
    out = pathlib.Path(tempfile.mkdtemp(prefix="snapshot-"))
    args = []
    for c in COLLECTIONS:
        rows = []
        for f in sorted((src / c).glob("*.json")) if (src / c).is_dir() else []:
            d = json.loads(f.read_text())
            if isinstance(d, dict) and "id" in d and "data" in d:
                rows.append(d)
            else:
                rows.append({"id": f.stem, "data": d})
        p = out / (c + ".jsonl")
        p.write_text("".join(json.dumps(r) + "\n" for r in rows))
        args.append("%s=%s" % (c, p))
        print("%-10s %d" % (c, len(rows)))
    subprocess.run([sys.executable, str(HERE / "snapshot.py")] + args, check=True)


if __name__ == "__main__":
    main()
