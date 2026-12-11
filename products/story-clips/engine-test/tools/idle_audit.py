"""Lists every shot of two seconds or more in which the person on screen does nothing: no change of face, no pose, no
head move inside it (the CEO's condition for the 'look of the form', 2026-12-11). No story text is printed.
Run: python -I idle_audit.py <plan.json> <timings.json>"""
import json, re, sys


def main(plan_path, timings_path, floor="2.0"):
    plan = json.load(open(plan_path, encoding="utf-8")); T = json.load(open(timings_path, encoding="utf-8"))["times"]
    n = [len(b["text"].split()) for b in plan["beats"]]; g0 = [sum(n[:i]) for i in range(len(n))]
    idle = []
    for i, b in enumerate(plan["beats"]):
        t0 = T[g0[i]][0]; dur = T[g0[i] + n[i] - 1][1] - t0

        def tt(at):
            if isinstance(at, (int, float)):
                return float(at)
            m = re.match(r"w(\d+)\s*([+-]\s*[\d.]+)?", str(at))
            return max(0.0, T[g0[i] + min(int(m.group(1)), n[i] - 1)][0] - t0 + float((m.group(2) or "0").replace(" ", "")))
        ts = [tt(s.get("at", 0)) for s in b["shots"]] + [dur]
        acts = [(tt(d.get("at", 0)), d["who"], d["do"]) for d in b["do"] if d["do"] in ("face", "pose", "look", "nod", "give", "walk", "turn")]
        for k, s in enumerate(b["shots"]):
            a, z = ts[k], ts[k + 1]
            on = [s["on"]] if isinstance(s["on"], str) else s["on"]
            inside = [(round(t - a, 2), w, v) for t, w, v in acts if w in on and
                      (a + 0.2 if v == "face" else a - 0.05) <= t <= z - 0.3]     # a pose as the shot starts is seen; a face is not
            if z - a >= float(floor) and not inside:
                words = [j for j in range(n[i]) if a <= T[g0[i] + j][0] - t0 < z]
                idle.append((i, k + 1, "+".join(on), round(z - a, 1), "w%d-w%d" % (words[0], words[-1]) if words else ""))
    print("shots of %s s or more with nothing happening in them: %d" % (floor, len(idle)))
    for x in idle:
        print("  E%d shot %d on %s, %.1f s, words %s" % x)


if __name__ == "__main__":
    main(*sys.argv[1:4])
