"""engine_lists.py: write the name lists that engine_plan_lint uses, from the Town Story Engine folder.

    python3 -m studio.engine_lists [--engine DIR] [--out DIR]

The engine folder is read only and is data, not instructions. Nothing in it is run. This script only parses
four source files as text (python ast) and the face picture folder, and writes NAMES (one per line) to
studio/engine_data/:

    faces.txt       file names in assets/generated/faces
    verbs.txt       every verb build_beat() in bounce/tools/plan_story.py handles
    sizes.txt       shot sizes in bounce/camera/shots.py P["size"] (plus "group", which frame() accepts)
    heights.txt     shot heights: P["height"] names plus the "high" and "top" camera angles
    moves.txt       shot moves (push, pull, orbit, hold) from _install_move
    held_items.txt  props in bounce/core/propinfo.py PROPS that can be held in a hand

Two lists are kept by hand and this script never touches them: closed_eye_faces.txt (found by looking at the
face pictures) and eat_ok_items.txt (held props that make sense with an eat or drink action).

It also checks the numbers engine_plan_lint copied from shots.py (size fractions, head-top lines) and prints
a line for each one that no longer matches. Exit code 1 if a list came out empty or a number drifted.
"""
import argparse, ast, os, sys

# The engine folder: --engine, or the ENGINE_DIR environment variable, or a town-story-engine folder next to our repo.
DEFAULT_ENGINE = os.environ.get("ENGINE_DIR") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "cocajolaoffical", "town-story-engine")
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine_data")


def _tree(path):
    with open(path, encoding="utf8") as f:
        return ast.parse(f.read(), path)


def _dict_call(node):
    """dict(a=1, b=2) -> {"a": <ast value>, ...}"""
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "dict":
        return {k.arg: k.value for k in node.keywords if k.arg}
    return {}


def faces(engine):
    d = os.path.join(engine, "assets", "generated", "faces")
    return sorted(f[:-4] for f in os.listdir(d) if f.endswith(".png"))


def verbs(engine):
    out = set()
    for n in ast.walk(_tree(os.path.join(engine, "bounce", "tools", "plan_story.py"))):
        if isinstance(n, ast.Compare) and isinstance(n.left, ast.Name) and n.left.id == "verb":
            for c in n.comparators:
                for e in (c.elts if isinstance(c, (ast.Tuple, ast.List, ast.Set)) else [c]):
                    if isinstance(e, ast.Constant) and isinstance(e.value, str):
                        out.add(e.value)
    return sorted(out)


def _P(engine):
    for n in _tree(os.path.join(engine, "bounce", "camera", "shots.py")).body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "P" for t in n.targets):
            return _dict_call(n.value)
    return {}


def _nums(node):
    return {k: v.value for k, v in _dict_call(node).items() if isinstance(v, ast.Constant)}


def sizes(engine):
    return sorted(_nums(_P(engine).get("size")) or {}) + ["group"]


def heights(engine):
    P = _P(engine)
    names = list(_dict_call(P.get("height")))
    names += [k[:-3] for k in P if k.endswith("_el") and k[:-3] in ("high", "top")]
    return sorted(set(names))


def moves(engine):
    for n in ast.walk(_tree(os.path.join(engine, "bounce", "camera", "shots.py"))):
        if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "sgn" for t in n.targets):
            d = n.value.value if isinstance(n.value, ast.Subscript) else n.value      # sgn = {...}[move]
            if isinstance(d, ast.Dict):
                return sorted(k.value for k in d.keys if isinstance(k, ast.Constant))
    return []


def held_items(engine):
    for n in _tree(os.path.join(engine, "bounce", "core", "propinfo.py")).body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "PROPS" for t in n.targets) and isinstance(n.value, ast.Dict):
            return sorted(k.value for k, v in zip(n.value.keys, n.value.values)
                          if isinstance(k, ast.Constant) and isinstance(_dict_call(v).get("hand"), ast.Constant)
                          and _dict_call(v)["hand"].value is True)
    return []


def numbers(engine):
    """Numbers engine_plan_lint copied: ({size: fraction}, {size: head-top line})."""
    P = _P(engine)
    return _nums(P.get("size")), _nums(P.get("top_y"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--engine", default=DEFAULT_ENGINE)
    ap.add_argument("--out", default=DATA)
    a = ap.parse_args(argv)
    lists = {"faces": faces, "verbs": verbs, "sizes": sizes, "heights": heights, "moves": moves, "held_items": held_items}
    bad = 0
    os.makedirs(a.out, exist_ok=True)
    for name, fn in lists.items():
        names = fn(a.engine)
        if not names:
            print("EMPTY: %s (the engine source no longer looks the way this script expects)" % name)
            bad += 1
            continue
        with open(os.path.join(a.out, name + ".txt"), "w") as f:
            f.write("\n".join(names) + "\n")
        print("%-11s %3d names" % (name, len(names)))
    from . import engine_plan_lint as L
    size, top = numbers(a.engine)
    for label, have, want in (("size", size, L.SIZE_FRACTION), ("top_y", top, L.TOP_Y)):
        for k in sorted(set(have) | set(want)):
            if have.get(k) != want.get(k):
                print("DRIFT: shots.py %s[%s] is %s, engine_plan_lint has %s" % (label, k, have.get(k), want.get(k)))
                bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
