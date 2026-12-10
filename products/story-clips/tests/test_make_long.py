"""Checks the generated long-clip plan: 60 beats, no prop shot, every beat has a shot, no 'joy'. Run: python3 tests/test_make_long.py"""
import json, os, sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine-test", "long")
sys.path.insert(0, H)
import make_long

plan = json.load(open(os.path.join(H, "plan.json"), encoding="utf-8"))
script = open(os.path.join(H, "script.txt"), encoding="utf-8").read()
beats = plan["beats"]
assert len(beats) == 60 and len(script.split()) == 480
assert " ".join(b["text"] for b in beats) == script.strip()
for b in beats:
    assert b.get("shots"), "beat without a shot"
    assert all(not str(s["on"]).startswith("prop:") for s in b["shots"])
    assert all(d.get("face") != "joy" for d in b["do"])
# the committed files are what the script makes today
t = json.load(open(os.path.join(H, "..", "clips", "taster", "plan.json"), encoding="utf-8"))
s = open(os.path.join(H, "..", "clips", "taster", "script.txt"), encoding="utf-8").read()
p2, s2, _ = make_long.build(t, s)
assert p2 == plan and s2 == script
print("ok")
