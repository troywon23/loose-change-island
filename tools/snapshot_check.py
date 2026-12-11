#!/usr/bin/env python3
"""Check island/data/snapshot.json before it is pushed. The snapshot is public.

    python3 tools/snapshot_check.py [--snapshot FILE] [--private FILE ...] [--allow DOC_ID ...]

It fails (exit 1) when the snapshot holds any of these:
  - a `files` collection (private files never leave the database);
  - a long run of base64 (a file pasted into a record);
  - an email address, a Windows path or a home folder that is not the container's;
  - with --private: a run of five words shared with a private text, such as a script the
    shareholder has not released. Pass every private text there is. A record known to be
    fine (an old public post quoting the shareholder's own premise) is passed with --allow.

It prints record ids and counts only, never the shared words, so its own output is safe to paste.
"""
import argparse, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
WORD = re.compile(r"[a-z0-9']+")
RUN = 5


def words(text):
    return WORD.findall(text.lower())


def runs(ws, n=RUN):
    return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


def check(snap, private_texts=(), allow=()):
    """Return a list of problems, each a short string with no private words in it."""
    problems = []
    cols = snap.get("collections", snap)
    if "files" in cols:
        problems.append("the snapshot has a `files` collection")
    private = set()
    for t in private_texts:
        private |= runs(words(t))
    for cname, docs in cols.items():
        if not isinstance(docs, list):
            continue
        for doc in docs:
            did = "%s/%s" % (cname, doc.get("id", "?")) if isinstance(doc, dict) else cname
            text = "\n".join(strings(doc))
            if re.search(r"[A-Za-z0-9+/]{200,}={0,2}", text):
                problems.append("%s: a long run of base64" % did)
            if re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", text):
                problems.append("%s: an email address" % did)
            if re.search(r"\b[A-Za-z]:\\\\?[A-Za-z]", text) or re.search(r"/Users/\w|/home/(?!user/)\w", text):
                problems.append("%s: a folder path from someone's computer" % did)
            if private and doc.get("id") not in allow:
                n = len(runs(words(text)) & private)
                if n:
                    problems.append("%s: %d run(s) of %d words shared with a private text" % (did, n, RUN))
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--snapshot", default=str(HERE.parent / "island" / "data" / "snapshot.json"))
    ap.add_argument("--private", nargs="*", default=[])
    ap.add_argument("--allow", nargs="*", default=[])
    a = ap.parse_args(argv)
    snap = json.loads(pathlib.Path(a.snapshot).read_text(encoding="utf8"))
    texts = [pathlib.Path(p).read_text(encoding="utf8") for p in a.private]
    problems = check(snap, texts, set(a.allow))
    for p in problems:
        print("PROBLEM", p)
    print("%d problem(s); %d private text(s) compared" % (len(problems), len(texts)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
