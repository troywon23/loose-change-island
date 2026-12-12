"""idle_audit.py: flags shots >= floor seconds where the on-screen subject(s) have no visible action.

    python3 -m studio.idle_audit <plan.json> [--timings <timings.json>] [--floor 2.0] [--json]

Reuses `engine_plan_lint.time_beats` and `resolve_at`. Prints only beat, shot, actor ID, and word numbers (no story text).
"""
import argparse
import json
import os
import sys

try:
    from studio import engine_plan_lint as L
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from studio import engine_plan_lint as L

ACTIVE_VERBS = {"face", "pose", "look", "nod", "give", "walk", "run", "scurry", "turn", "jump", "hop", "wave", "point", "shock", "hug", "high_five"}


def audit_plan(plan, timings=None, floor=2.0):
    """Return list of idle-shot findings dict(beat, shot, on, seconds, words)."""
    beats = plan.get("beats") or []
    bt, _, _ = L.time_beats(beats, timings)
    findings = []
    for i, b in enumerate(beats):
        shots = b.get("shots") or []
        if not shots or not bt[i]["wt"]:
            continue
        dur = max(0.0, bt[i]["t1"] - bt[i]["t0"])
        nwords = len(L.words_of(b.get("text", "")))
        shot_starts = []
        for s in shots:
            t, err = L.resolve_at(s.get("at", 0), bt[i], nwords)
            shot_starts.append(0.0 if err or t is None else t)
        shot_starts.append(dur)

        acts = []
        for d in b.get("do") or []:
            if not isinstance(d, dict) or d.get("do") not in ACTIVE_VERBS:
                continue
            t, err = L.resolve_at(d.get("at", 0), bt[i], nwords)
            if not err and t is not None:
                acts.append((t, d.get("who"), d.get("do")))

        for k, s in enumerate(shots):
            a, z = shot_starts[k], shot_starts[k + 1]
            if z - a < floor:
                continue
            raw_on = s.get("on")
            on = [raw_on] if isinstance(raw_on, str) else list(raw_on) if isinstance(raw_on, list) else []
            inside = [
                (round(t - a, 2), who, verb)
                for t, who, verb in acts
                if who in on and (a + 0.2 if verb == "face" else a - 0.05) <= t <= z - 0.3
            ]
            if not inside:
                words = [j for j, wt in enumerate(bt[i]["wt"]) if a <= wt - bt[i]["t0"] < z]
                w_range = f"w{words[0]}-w{words[-1]}" if words else ""
                findings.append({
                    "beat": i,
                    "shot": k + 1,
                    "on": L.safe_on(raw_on),
                    "seconds": round(z - a, 2),
                    "words": w_range,
                })
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan")
    ap.add_argument("--timings")
    ap.add_argument("--floor", type=float, default=2.0)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        plan = json.load(open(args.plan, encoding="utf-8-sig"))
        timings = json.load(open(args.timings, encoding="utf-8-sig")) if args.timings else None
    except (OSError, ValueError) as e:
        print(f"idle_audit: cannot read input ({e})", file=sys.stderr)
        return 2

    findings = audit_plan(plan, timings, floor=args.floor)
    if args.json:
        print(json.dumps({"floor": args.floor, "count": len(findings), "idle_shots": findings}, indent=2))
    else:
        print(f"shots >= {args.floor:.1f} s with no active beat/face/pose inside: {len(findings)}")
        for f in findings:
            print(f"  E{f['beat']} shot {f['shot']} on {f['on']}, {f['seconds']:.1f} s, words {f['words']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
