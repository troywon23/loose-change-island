"""make_long.py: build script.txt and plan.json for the long-clip test clip "long".

    python3 make_long.py            (run it in any folder; it finds the taster files next to this one)

It repeats the taster's six beats ten times (60 beats) and fixes three known faults in the copies:
  1. a shot aimed at a prop ("on": "prop:...") is aimed at the taster instead;
  2. a beat with no shots gets a medium shot on its first character;
  3. the face "joy" (closed eyes that vanish under the fringe) becomes "grin" (open eyes).
Standard library only. Our own code and data only: nothing from the engine.
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASTER = os.path.join(HERE, "..", "clips", "taster")
REPEATS = 10
BAD_FACES = {"joy": "grin"}


def fix_beat(beat):
    """Apply the three fixes to one beat (in place). Returns a list of what was changed."""
    notes = []
    for d in beat.get("do", []):
        if d.get("face") in BAD_FACES:
            notes.append("face %s -> %s" % (d["face"], BAD_FACES[d["face"]]))
            d["face"] = BAD_FACES[d["face"]]
    shots = beat.get("shots")
    if not shots:
        who = next(iter(beat["place"]))
        beat["shots"] = [{"on": who, "size": "medium", "height": "chest", "az": 0, "at": 0}]
        notes.append("no shots -> medium on " + who)
    else:
        for s in shots:
            if isinstance(s.get("on"), str) and s["on"].startswith("prop:"):
                notes.append("%s -> taster" % s["on"])
                s["on"] = "taster"
    return notes


def build(plan, script, repeats=REPEATS):
    beats = []
    all_notes = []
    for r in range(repeats):
        for i, b in enumerate(plan["beats"]):
            nb = copy.deepcopy(b)
            all_notes += ["repeat %d beat %d: %s" % (r, i, n) for n in fix_beat(nb)]
            beats.append(nb)
    new_plan = {k: v for k, v in plan.items() if k != "beats"}
    new_plan["beats"] = beats
    return new_plan, " ".join([script.strip()] * repeats) + "\n", all_notes


def main():
    with open(os.path.join(TASTER, "plan.json"), encoding="utf-8") as f:
        plan = json.load(f)
    with open(os.path.join(TASTER, "script.txt"), encoding="utf-8") as f:
        script = f.read()
    new_plan, new_script, notes = build(plan, script)
    # the beats' text, joined, must equal the script (the engine aligns the script words in order)
    if " ".join(b["text"] for b in new_plan["beats"]) != new_script.strip():
        sys.exit("make_long: beat text and script differ. Stop.")
    with open(os.path.join(HERE, "plan.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(new_plan, f, indent=1)
        f.write("\n")
    with open(os.path.join(HERE, "script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(new_script)
    print("beats %d, words %d" % (len(new_plan["beats"]), len(new_script.split())))
    for n in notes[:6]:
        print(" ", n)
    print("  ... %d changes in all" % len(notes))


if __name__ == "__main__":
    main()
