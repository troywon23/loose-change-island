"""Its OUTPUT holds the narrated lines: keep that private when the story is. Shot lists for independent checkers of a whole preview.
Run:  python -I shot_lists.py <plan.json> <timings.json> <out prefix> <name>=<beat,beat,...> [...]
Writes <out prefix>-<name>.json with only the listed beats: line, set, people, signs, actions, and the first / mid /
last frame number of every shot. Frame numbers are the 1-based NNNN.png names of the clip's frames folder."""
import json, math, sys

FPS = 24
MODE = round


def build(plan, times):
    beats = plan["beats"]
    n = [len(b["text"].split()) for b in beats]
    assert sum(n) == len(times), "the plan's words do not match the timings"
    g0 = [sum(n[:i]) for i in range(len(n))]
    start = [times[g][0] for g in g0]
    first = [1 if i == 0 else round(start[i] * FPS) + 1 for i in range(len(n))]     # checked against 84 beats of v3
    last = [first[i + 1] - 1 for i in range(len(n) - 1)] + [None]

    def rel(i, at):                       # seconds into beat i for 0, 1.5, "w3", "w3+0.2", "w0-0.5"
        if isinstance(at, (int, float)):
            return float(at)
        w, off = at[1:], 0.0
        for sep in "+-":
            if sep in w:
                w, o = w.split(sep, 1)
                off = float(o) * (1 if sep == "+" else -1)
        return max(0.0, times[g0[i] + int(w)][0] - start[i] + off)

    out = []
    for i, b in enumerate(beats):
        end = last[i]
        tabs = lambda at: start[i] + rel(i, at)                               # frames are counted on the clip's clock
        cut = lambda at: first[i] if rel(i, at) == 0 else math.ceil(tabs(at) * FPS - 1e-9) + 1
        ev = lambda at: first[i] if rel(i, at) == 0 else MODE(tabs(at) * FPS) + 1
        shots = []
        for k, s in enumerate(b["shots"]):
            a = cut(s.get("at", 0))
            z = (cut(b["shots"][k + 1].get("at", 0)) - 1) if k + 1 < len(b["shots"]) else end
            shots.append({"shot": k + 1, "on": s["on"], "size": s.get("size", "medium"), "first": a,
                          "mid": None if z is None else (a + z) // 2, "last": z})
        do = b.get("do", [])
        faces = {d["who"]: d["face"] for d in do if d.get("do") == "face" and rel(i, d.get("at", 0)) == 0}
        acts = [dict({k: v for k, v in d.items() if k != "at"}, frame=ev(d.get("at", 0))) for d in do
                if d.get("do") not in ("face", "show") or (d.get("do") == "face" and rel(i, d.get("at", 0)) > 0)]
        out.append({
            "beat": i, "text": b["text"], "set": b.get("set"), "first": first[i], "last": end,
            "people": list(b.get("place", {})),
            "hidden": [{"who": d["who"], "out_of_sight_until_frame": ev(d.get("at", 0))} for d in do if d.get("do") == "show"],
            "signs": [{"text": s["text"], "over": s.get("over"), "shows_at": ev(s.get("show", 0)),
                       "hides_at": ev(s["hide"]) if "hide" in s else None,
                       "sound": "chime" if s.get("sfx", "ding") != "none" else "silent"} for s in b.get("signs", [])],
            "props": [q.get("name") or q.get("prop") for q in b.get("props", [])],
            "not_shown": b.get("not_shown", {}), "actions": acts, "start_faces": faces, "shots": shots})
    return out


def main(plan_path, timings_path, prefix, *slices):
    plan = json.load(open(plan_path, encoding="utf-8"))
    tm = json.load(open(timings_path, encoding="utf-8"))
    allb = build(plan, tm["times"])
    total = round(tm["duration"] * FPS)
    for e in allb:                        # the last beat ends with the clip
        if e["last"] is None:
            e["last"] = max(total, e["first"])
            for s in e["shots"]:
                if s["last"] is None:
                    s["last"] = e["last"]; s["mid"] = (s["first"] + s["last"]) // 2
    for spec in slices:
        name, ids = spec.split("=")
        ids = [int(x) for x in ids.split(",")]
        doc = {"cast": plan.get("cast", {}), "note": "frame numbers are 1-based file names NNNN.png, 24 frames a second",
               "beats": [allb[i] for i in ids]}
        json.dump(doc, open(f"{prefix}-{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(name, "beats", ids, "frames", [(allb[i]["first"], allb[i]["last"]) for i in ids])
    return allb


if __name__ == "__main__":
    main(*sys.argv[1:])
