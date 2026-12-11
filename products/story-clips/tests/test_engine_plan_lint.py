"""Tests for studio/engine_plan_lint.py.   Run from products/story-clips:  python3 -m pytest tests/test_engine_plan_lint.py
(or plain: python3 tests/test_engine_plan_lint.py).

The taster plan and timings in tests/data are ours. The demo plan is the engine's own example, so it is not in
the repo: the demo tests read it from ENGINE_DEMO_DIR (a folder holding plan.json and timings.json), or from
$ENGINE_DIR/examples/demo, and are skipped when it is not there.
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from studio import engine_plan_lint as L   # noqa: E402

DATA = os.path.join(HERE, "data")
DEMO_DIRS = [os.environ.get("ENGINE_DEMO_DIR", ""),
             os.path.join(os.environ["ENGINE_DIR"], "examples", "demo") if os.environ.get("ENGINE_DIR") else ""]


def load(*parts):
    with open(os.path.join(*parts), encoding="utf8") as f:
        return json.load(f)


def rules(res, level=None):
    return [(x["rule"], x["beat"]) for x in res.issues if level in (None, x["level"])]


def has(res, rule, beat=None, level=None):
    return any(r == rule and (beat is None or b == beat) for r, b in rules(res, level))


def count(res, rule):
    return sum(1 for r, _ in rules(res) if r == rule)


def one(text="Leo walks to the door.", shots=None, do=None, place=None, cast=None, **extra):
    """A one-beat plan with sensible defaults (leo and mia placed, one medium shot on leo)."""
    b = dict(text=text, set="school_hall", place=place or {"leo": [-2, 0.5, 0], "mia": [2, 0.5, 0]},
             do=do if do is not None else [], shots=shots if shots is not None else [dict(on="leo", size="medium", at=0)])
    b.update(extra)
    return dict(cast=cast or {"leo": "red", "mia": "mia"}, beats=[b])


def timings(words, step=0.5):
    return dict(words=words, times=[[i * step, i * step + step] for i in range(len(words))], duration=len(words) * step + 0.5)


# ------------------------------------------------------------------ the two real plans
def test_taster_gives_the_two_errors():
    res = L.lint(load(DATA, "taster_plan.json"), load(DATA, "taster_timings.json"))
    errs = rules(res, L.ERROR)
    assert ("shot-on-prop", 0) in errs, errs
    assert ("no-shots", 3) in errs, errs
    # the knife held while eating is an error since 10 Dec 2026 (eat-with-item), so three errors now
    assert ("eat-with-item", 0) in errs and len(errs) == 3, errs
    shot = [x for x in res.issues if x["rule"] == "shot-on-prop"][0]
    assert shot["shot"] == 2 and "shot 3 of 5" in shot["message"] and "prop:food" in shot["message"]
    # the shareholder's other faults are found too
    assert has(res, "closed-eyes-face", 0) and has(res, "eat-wrong-prop", 0)
    assert has(res, "wide-one-person", 4) and has(res, "group-small", 2)


def test_taster_summary_lines():
    res = L.lint(load(DATA, "taster_plan.json"), load(DATA, "taster_timings.json"))
    s = res.summary
    assert [x["shots"] for x in s] == [5, 1, 1, 0, 1, 2]
    assert s[0]["words"] == 21 and s[3]["words"] == 6 and all(x["exact"] for x in s)
    assert abs(sum(x["seconds"] for x in s) - 15.843) < 0.05
    text = L.render_text(res, "taster")
    assert "beat 3: 6 words, 1.7 s, 0 shots" in text


def _demo():
    for d in DEMO_DIRS:
        if d and os.path.exists(os.path.join(d, "plan.json")):
            return load(d, "plan.json"), (load(d, "timings.json") if os.path.exists(os.path.join(d, "timings.json")) else None)
    return None, None


def test_demo_has_no_prop_shot_and_reports_the_bad_face():
    plan, tm = _demo()
    if plan is None:
        print("skipped: no demo plan on this machine")
        return
    res = L.lint(plan, tm)
    assert not has(res, "shot-on-prop")
    # beats 0 to 2 of the demo really have no shots (the engine picks them): the new rule reports exactly those
    assert [b for r, b in rules(res, L.ERROR) if r == "no-shots"] == [0, 1, 2]
    bad = [x for x in res.issues if x["rule"] == "unknown-face"]
    assert len(bad) == 1 and "confused" in bad[0]["message"] and bad[0]["beat"] == 4


# ------------------------------------------------------------------ errors
def test_clean_plan_has_no_errors():
    res = L.lint(one(do=[dict(who="leo", do="face", face="grin", at=0)]))
    assert not rules(res, L.ERROR), rules(res)


def test_beat_with_no_shots_and_empty_list():
    assert has(L.lint(one(shots=[])), "no-shots", 0, L.ERROR)
    p = one()
    del p["beats"][0]["shots"]
    assert has(L.lint(p), "no-shots", 0, L.ERROR)


def test_shot_on_prop_alone_and_in_a_list():
    assert has(L.lint(one(shots=[dict(on="prop:food", at=0)])), "shot-on-prop", 0, L.ERROR)
    assert has(L.lint(one(shots=[dict(on=["leo", "prop:food"], at=0)])), "shot-on-prop", 0, L.ERROR)


def test_shot_on_someone_not_in_the_beat():
    res = L.lint(one(shots=[dict(on="king", at=0)], cast={"leo": "red", "mia": "mia", "king": "mayor"}))
    assert has(res, "shot-on-unplaced", 0, L.ERROR)
    assert "'king'" in [x for x in res.issues if x["rule"] == "shot-on-unplaced"][0]["message"]
    # someone who only acts is in the beat for the engine: no error
    res = L.lint(one(shots=[dict(on="king", at=0)], do=[dict(who="king", do="nod", at=0)],
                     cast={"leo": "red", "mia": "mia", "king": "mayor"}))
    assert not has(res, "shot-on-unplaced")
    assert has(res, "acts-not-placed", 0)


def test_at_word_the_beat_does_not_have():
    # the text has 5 words: w0 to w4
    res = L.lint(one(do=[dict(who="leo", do="nod", at="w5")]))
    assert has(res, "at-missing-word", 0, L.ERROR)
    assert not has(L.lint(one(do=[dict(who="leo", do="nod", at="w4")])), "at-missing-word")
    res = L.lint(one(shots=[dict(on="leo", at="w0"), dict(on="mia", at="w9")]))
    assert has(res, "at-missing-word", 0, L.ERROR)
    assert [x["shot"] for x in res.issues if x["rule"] == "at-missing-word"] == [1]
    # "until" and offsets are checked too
    assert has(L.lint(one(do=[dict(who="leo", do="hold", item="mug", at=0, until="w12")])), "at-missing-word", 0)
    assert not has(L.lint(one(do=[dict(who="leo", do="nod", at="w3+0.4")])), "at-missing-word")
    assert has(L.lint(one(do=[dict(who="leo", do="nod", at="soon")])), "at-bad-format", 0, L.ERROR)


def test_shots_not_in_time_order():
    res = L.lint(one(shots=[dict(on="leo", at="w3"), dict(on="mia", at="w1")]))
    assert has(res, "shots-out-of-order", 0, L.ERROR)
    assert has(L.lint(one(shots=[dict(on="leo", at="w2"), dict(on="mia", at="w2")])), "shots-out-of-order", 0)
    ok = L.lint(one(shots=[dict(on="leo", at=0), dict(on="mia", at="w2")]))
    assert not has(ok, "shots-out-of-order")
    # mixed seconds and words are compared as times
    tm = timings("Leo walks to the door.".split())
    assert has(L.lint(one(shots=[dict(on="leo", at=0), dict(on="mia", at=2.0), dict(on="leo", at="w2")]), tm), "shots-out-of-order", 0)


def test_first_shot_must_start_with_the_beat():
    assert has(L.lint(one(shots=[dict(on="leo", at="w2")])), "first-shot-late", 0, L.ERROR)


def test_unknown_names():
    assert has(L.lint(one(do=[dict(who="leo", do="face", face="confused", at=0)])), "unknown-face", 0, L.ERROR)
    assert has(L.lint(one(do=[dict(who="leo", do="swordfight", at=0)])), "unknown-verb", 0, L.ERROR)
    assert has(L.lint(one(shots=[dict(on="leo", size="huge", at=0)])), "unknown-size", 0, L.ERROR)
    assert has(L.lint(one(shots=[dict(on="leo", size=7, at=0)])), "unknown-size", 0, L.ERROR)
    assert has(L.lint(one(shots=[dict(on="leo", height="knee", at=0)])), "unknown-height", 0, L.ERROR)
    assert has(L.lint(one(shots=[dict(on="leo", move="spin", at=0)])), "unknown-move", 0, L.ERROR)
    for good in (dict(size="xclose", height="shoulder"), dict(size=0.7, height=3.0), dict(size="group", height="top")):
        assert not rules(L.lint(one(shots=[dict(on="leo", at=0, **good)])), L.ERROR), good
    # a face on another verb is checked as well
    assert has(L.lint(one(do=[dict(who="leo", do="wave", face="confused", at=0)])), "unknown-face", 0)


def test_action_aimed_at_missing_person_and_bad_action():
    assert has(L.lint(one(do=[dict(who="leo", do="hug", to="king", at=0)])), "action-unknown-actor", 0, L.ERROR)
    assert not has(L.lint(one(do=[dict(who="leo", do="hug", to="mia", at=0)])), "action-unknown-actor")
    assert has(L.lint(one(do=[dict(who="leo", at=0)])), "bad-action", 0, L.ERROR)


# ------------------------------------------------------------------ warnings
def test_closed_eye_faces():
    for f in ("joy", "sleep", "pain", "sob", "dizzy", "love"):
        assert has(L.lint(one(do=[dict(who="leo", do="face", face=f, at=0)])), "closed-eyes-face", 0, L.WARNING), f
    for f in ("grin", "happy", "smug", "shock"):
        assert not has(L.lint(one(do=[dict(who="leo", do="face", face=f, at=0)])), "closed-eyes-face"), f

    assert has(L.lint(one(do=[dict(who="leo", do="fall", at=0)])), "closed-eyes-face", 0)          # default face love
    assert not has(L.lint(one(do=[dict(who="leo", do="fall", face="shock", at=0)])), "closed-eyes-face")


def test_wide_shot_on_one_person():
    assert has(L.lint(one(shots=[dict(on="leo", size="wide", at=0)])), "wide-one-person", 0, L.WARNING)
    assert has(L.lint(one(shots=[dict(on="leo", size=0.3, at=0)])), "wide-one-person", 0)
    assert has(L.lint(one(shots=[dict(on="leo", size=0.45, at=0)])), "small-subject", 0)
    assert not has(L.lint(one(shots=[dict(on="leo", size="medium", at=0)])), "wide-one-person")
    # wide on a group is not "one person"
    assert not has(L.lint(one(shots=[dict(on=["leo", "mia"], size="wide", at=0)])), "wide-one-person")
    # a beat with one actor and no "on" is a shot on one person
    p = one(shots=[dict(size="wide", at=0)], place={"leo": [0, 0, 0]})
    assert has(L.lint(p), "wide-one-person", 0)


def test_group_shot_makes_people_small():
    far = {"leo": [-6, 0.5, 0], "mia": [6, 0.5, 0]}
    assert has(L.lint(one(place=far, shots=[dict(on=["leo", "mia"], size="medium", at=0)])), "group-small", 0, L.WARNING)
    near = {"leo": [-0.6, 0.5, 0], "mia": [0.6, 0.5, 0]}
    assert not has(L.lint(one(place=near, shots=[dict(on=["leo", "mia"], size="medium", at=0)])), "group-small")


def test_head_line():
    assert has(L.lint(one(shots=[dict(on="leo", size="close", at=0)])), "head-low", 0, L.WARNING)
    assert has(L.lint(one(shots=[dict(on="leo", size="medium", at=0)])), "head-low", 0)
    assert not has(L.lint(one(shots=[dict(on="leo", size="xclose", at=0)])), "head-low")
    assert not has(L.lint(one(shots=[dict(on="leo", size=1.2, at=0)])), "head-low")
    # no height name moves the head
    for h in ("chest", "ground", "high", "top", "shoulder", 3.0):
        assert has(L.lint(one(shots=[dict(on="leo", size="close", height=h, at=0)])), "head-low", 0), h


WORDS = "Leo walks to the door.".split()


def test_shot_lengths_need_timings():
    long_ = one(shots=[dict(on="leo", at=0)])
    tm = timings(WORDS, 1.0)        # a 5.5 s beat, one shot
    res = L.lint(long_, tm)
    assert has(res, "shot-too-long", 0, L.WARNING) and has(res, "long-beat-one-shot", 0, L.WARNING)
    assert not has(L.lint(long_), "shot-too-long") and not has(L.lint(long_), "long-beat-one-shot")      # no timings
    short = one(shots=[dict(on="leo", at=0), dict(on="mia", at="w1"), dict(on="leo", at="w2")])
    res = L.lint(short, timings(WORDS, 0.2))
    assert has(res, "shot-too-short", 0, L.WARNING)
    fine = one(shots=[dict(on="leo", at=0), dict(on="mia", at="w2"), dict(on="leo", at="w4")])
    res = L.lint(fine, timings(WORDS, 0.5))
    assert not has(res, "shot-too-long") and not has(res, "shot-too-short") and not has(res, "long-beat-one-shot")
    # exactly 3.05 s is allowed, a beat of exactly 2.2 s with one shot is allowed
    edge = dict(words=WORDS, times=[[i * 0.61, i * 0.61 + 0.61] for i in range(5)], duration=3.05)
    res = L.lint(one(shots=[dict(on="leo", at=0)]), edge)
    assert not has(res, "shot-too-long")
    edge["duration"] = 2.2
    assert not has(L.lint(one(shots=[dict(on="leo", at=0)]), edge), "long-beat-one-shot")


def test_eat_with_the_wrong_prop():
    do = [dict(who="leo", do="hold", item="knife", at=0, until="w4"), dict(who="leo", do="eat", at="w2")]
    assert has(L.lint(one(do=do)), "eat-wrong-prop", 0, L.WARNING)
    for ok in ("spoon", "fork", "cup", "mug"):
        do = [dict(who="leo", do="hold", item=ok, at=0), dict(who="leo", do="eat", at="w2")]
        assert not has(L.lint(one(do=do)), "eat-wrong-prop"), ok
    # eating with nothing held is fine; a knife held by someone else or after the eating is fine too
    assert not has(L.lint(one(do=[dict(who="leo", do="eat", at="w2")])), "eat-wrong-prop")
    other = [dict(who="mia", do="hold", item="knife", at=0), dict(who="leo", do="eat", at="w2")]
    assert not has(L.lint(one(do=other)), "eat-wrong-prop")
    later = [dict(who="leo", do="hold", item="knife", at="w3"), dict(who="leo", do="eat", at="w1")]
    assert not has(L.lint(one(do=later)), "eat-wrong-prop")
    assert has(L.lint(one(do=[dict(who="leo", do="eat", item="knife", at="w2")])), "eat-wrong-prop", 0)


def _eat(**kw):
    return dict(dict(who="leo", do="eat", at="w2"), **kw)


def test_eat_with_an_item_is_an_error():
    for verb in ("eat", "drink"):
        res = L.lint(one(do=[dict(who="leo", do=verb, item="mug", at="w2")]))
        assert has(res, "eat-with-item", 0, L.ERROR) and not has(res, "eat-bare-hand"), verb
    msg = [x for x in L.lint(one(do=[_eat(item="cookie")])).issues if x["rule"] == "eat-with-item"][0]["message"]
    assert "plate or cup on the table" in msg and "narration" in msg and "a cookie" in msg
    # an item held at that moment counts too
    held = [dict(who="leo", do="hold", item="mug", at=0, until="w4"), _eat()]
    assert has(L.lint(one(do=held)), "eat-with-item", 0, L.ERROR)
    # a hold that ends before the eating, or someone else's hold, does not
    assert not has(L.lint(one(do=[dict(who="leo", do="hold", item="mug", at="w3"), _eat(at="w1")])), "eat-with-item")
    assert not has(L.lint(one(do=[dict(who="mia", do="hold", item="mug", at=0), _eat()])), "eat-with-item")


def test_eat_with_nothing_in_the_hand_is_a_warning():
    for verb in ("eat", "drink"):
        res = L.lint(one(do=[dict(who="leo", do=verb, at="w2")]))
        assert has(res, "eat-bare-hand", 0, L.WARNING) and not has(res, "eat-with-item"), verb
    assert not rules(L.lint(one(do=[_eat()])), L.ERROR)
    # no eating, no finding
    res = L.lint(one(do=[dict(who="leo", do="nod", at="w2")]))
    assert not has(res, "eat-bare-hand") and not has(res, "eat-with-item")


def test_subject_with_no_face_at_the_start():
    assert has(L.lint(one()), "no-start-face", 0, L.WARNING)
    # a face at word 0, or at 0 seconds, is enough
    for at in (0, "w0", "w0-0.5"):
        assert not has(L.lint(one(do=[dict(who="leo", do="face", face="grin", at=at)])), "no-start-face"), at
    # a face set later in the beat is not "at the start"
    assert has(L.lint(one(do=[dict(who="leo", do="face", face="grin", at="w3")])), "no-start-face", 0)
    # another verb with a face counts; so does a fall (its face is keyed just before the fall)
    assert not has(L.lint(one(do=[dict(who="leo", do="pose", pose="shrug", face="smug", at=0)])), "no-start-face")
    assert not has(L.lint(one(do=[dict(who="leo", do="fall", face="shock", at=0.2)])), "no-start-face")
    # only someone a shot is about: mia is placed but not shown
    res = L.lint(one(do=[dict(who="leo", do="face", face="grin", at=0)]))
    assert not has(res, "no-start-face")
    # a face set in an earlier beat does not carry over: each beat is a fresh scene
    p = one(do=[dict(who="leo", do="face", face="grin", at=0)])
    p["beats"].append(dict(p["beats"][0], do=[]))
    res = L.lint(p)
    assert not has(res, "no-start-face", 0) and has(res, "no-start-face", 1)
    assert "tess" in [x for x in res.issues if x["rule"] == "no-start-face"][0]["message"]


def test_follow_with_other_people_in_the_beat():
    fol = [dict(on="leo", at=0, follow=True)]
    res = L.lint(one(shots=fol))
    assert has(res, "follow-crowded", 0, L.WARNING) and "preview" in [x for x in res.issues if x["rule"] == "follow-crowded"][0]["message"]
    # nobody else in the beat, or no follow: silent
    assert not has(L.lint(one(shots=fol, place={"leo": [0, 0, 0]})), "follow-crowded")
    assert not has(L.lint(one(shots=[dict(on="leo", at=0)])), "follow-crowded")
    assert not has(L.lint(one(shots=[dict(on="leo", at=0, follow=False)])), "follow-crowded")
    # a shot on both of them has no one else to block the lens
    assert not has(L.lint(one(shots=[dict(on=["leo", "mia"], at=0, follow=True)])), "follow-crowded")


def test_fall_shot_turned_too_far():
    fall = [dict(who="leo", do="fall", face="shock", at="w2")]
    for az in (50, -50, 26, 330, -26):
        res = L.lint(one(do=fall, shots=[dict(on="leo", at=0, az=az)]))
        assert has(res, "fall-angle", 0, L.WARNING), az
    for az in (0, 25, -25, 15, 345):
        assert not has(L.lint(one(do=fall, shots=[dict(on="leo", at=0, az=az)])), "fall-angle"), az
    assert not has(L.lint(one(do=fall, shots=[dict(on="leo", at=0)])), "fall-angle")                 # no az
    assert not has(L.lint(one(do=fall, shots=[dict(on="leo", at=0, az=50, world_az=True)])), "fall-angle")
    assert not has(L.lint(one(do=fall, shots=[dict(on="mia", at=0, az=50)])), "fall-angle")         # shot not on the faller
    assert not has(L.lint(one(do=[dict(who="leo", do="nod", at=0)], shots=[dict(on="leo", at=0, az=50)])), "fall-angle")
    assert has(L.lint(one(do=[dict(who="leo", do="fall_back", face="shock", at=0)], shots=[dict(on="leo", at=0, az=50)])), "fall-angle")


def test_character_named_but_not_on_screen():
    p = one(text="Leo hands Mia the cup.", shots=[dict(on="leo", at=0)])
    res = L.lint(p)
    assert has(res, "named-not-on-screen", 0, L.WARNING)
    assert [x["message"] for x in res.issues if x["rule"] == "named-not-on-screen"][0].count("'mia'") == 1
    assert not has(L.lint(one(text="Leo hands Mia the cup.", shots=[dict(on="leo", at=0), dict(on="mia", at="w3")])), "named-not-on-screen")
    # a two-shot or a shot with no "on" shows everyone placed
    assert not has(L.lint(one(text="Leo hands Mia the cup.", shots=[dict(on=["leo", "mia"], at=0)])), "named-not-on-screen")
    assert not has(L.lint(one(text="Leo hands Mia the cup.", shots=[dict(at=0)])), "named-not-on-screen")
    # named in the text but not even placed
    p = one(text="The king frowns.", shots=[dict(on="leo", at=0)], cast={"leo": "red", "mia": "mia", "king": "mayor"})
    assert "not in the beat at all" in [x["message"] for x in L.lint(p).issues if x["rule"] == "named-not-on-screen"][0]
    # possessive and plural forms count; part of another word does not
    assert has(L.lint(one(text="Mia's cup.", shots=[dict(on="leo", at=0)])), "named-not-on-screen", 0)
    assert not has(L.lint(one(text="Miami is far.", shots=[dict(on="leo", at=0)])), "named-not-on-screen")


def test_timing_mismatch():
    p = one(text="Leo walks to the door.")
    res = L.lint(p, timings("Leo runs from the garden".split()))
    assert has(res, "timing-mismatch", 0, L.WARNING)
    assert not has(L.lint(p, timings(WORDS)), "timing-mismatch")


# ------------------------------------------------------------------ the command line
def run_cli(*args):
    return subprocess.run([sys.executable, "-m", "studio.engine_plan_lint", *args], cwd=ROOT, capture_output=True, text=True)


def test_cli_exit_codes_and_json():
    plan, tm = os.path.join(DATA, "taster_plan.json"), os.path.join(DATA, "taster_timings.json")
    r = run_cli(plan, "--timings", tm)
    assert r.returncode == 1 and "[shot-on-prop]" in r.stdout and "beat 0: 21 words" in r.stdout, r.stdout + r.stderr
    r = run_cli(plan, "--timings", tm, "--json")
    out = json.loads(r.stdout)
    assert r.returncode == 1 and out["errors"] == 3 and len(out["beats"]) == 6
    assert {"level", "rule", "beat", "shot", "message"} <= set(out["issues"][0])
    clean = os.path.join(HERE, "data", "_clean_plan.json")
    with open(clean, "w") as f:
        json.dump(one(do=[dict(who="leo", do="face", face="grin", at=0)]), f)
    try:
        assert run_cli(clean).returncode == 0
    finally:
        os.remove(clean)
    assert run_cli(os.path.join(DATA, "missing.json")).returncode == 2


def test_name_lists_match_the_engine_data():
    names = L.names("faces.txt")
    assert "grin" in names and "confused" not in names and len(names) == 24
    assert {"eat", "face", "fall", "hold"} <= set(L.names("verbs.txt"))
    assert set(L.names("closed_eye_faces.txt")) <= set(names)
    assert {"wide", "medium", "close", "xclose"} <= set(L.names("sizes.txt"))
    assert {"chest", "ground", "high", "top", "shoulder"} == set(L.names("heights.txt"))
    assert {"push", "pull", "orbit", "hold"} == set(L.names("moves.txt"))
    for fn in os.listdir(L.DATA):       # names only: one word per line
        for line in open(os.path.join(L.DATA, fn)):
            assert line.strip() and " " not in line.strip(), (fn, line)


def test_someone_never_shown():
    res = L.lint(one())                       # mia is placed, but the only shot is on leo
    assert has(res, "never-shown", 0, L.WARNING) and "'mia'" in [x for x in res.issues if x["rule"] == "never-shown"][0]["message"]
    assert not has(L.lint(one(shots=[dict(on="leo", at=0), dict(on="mia", at="w2")])), "never-shown")
    assert not has(L.lint(one(shots=[dict(at=0)])), "never-shown")     # no "on": the shot is on everyone


def test_first_shot_late_names_the_default_camera_correctly():
    msg = [x for x in L.lint(one(shots=[dict(on="leo", at="w2")])).issues if x["rule"] == "first-shot-late"][0]["message"]
    assert "middle of the set" in msg and "floor" not in msg


# ------------------------------------------------------------------ signs, sits, poses, faces at word 0 (the 11 Dec 2026 gate)
def with_signs(signs, **kw):
    return one(text="Seven days left on the clock now.", signs=signs, do=[dict(who="leo", do="face", face="grin", at="w0-0.5")], **kw)


def test_sign_ding_one_line_per_beat_and_the_counts():
    res = L.lint(with_signs([dict(text="A", over="leo"), dict(text="B", over="leo", sfx="ding"), dict(text="C", over="leo", sfx="quiet")]))
    dings = [x for x in res.issues if x["rule"] == "sign-ding"]
    assert len(dings) == 1 and dings[0]["level"] == L.WARNING and dings[0]["beat"] == 0 and "2 signs" in dings[0]["message"]
    assert res.signs_summary == dict(default_ding=2, own_sfx=1, own_audible=0)
    assert not has(res, "sign-ding-many")
    quiet = L.lint(with_signs([dict(text="A", over="leo", sfx="quiet")]))
    assert not has(quiet, "sign-ding") and quiet.signs_summary == dict(default_ding=0, own_sfx=1, own_audible=0)
    assert L.lint(one()).signs_summary == dict(default_ding=0, own_sfx=0, own_audible=0)


def test_sign_ding_many_is_an_error_past_three():
    three = [dict(text="n%d" % k, over="leo") for k in range(3)]
    assert not has(L.lint(with_signs(three)), "sign-ding-many")
    res = L.lint(with_signs(three + [dict(text="n9", over="leo")]))
    assert has(res, "sign-ding-many", 0, L.ERROR) and res.signs_summary["default_ding"] == 4
    # four signs that carry their own sfx are fine
    assert not has(L.lint(with_signs([dict(text="x", over="leo", sfx="none") for _ in range(4)])), "sign-ding-many")
    # counted across beats: the error is on the beat where the count passes three
    p = with_signs(three[:2])
    p["beats"].append(dict(p["beats"][0], signs=three[:2]))
    res = L.lint(p)
    assert has(res, "sign-ding-many", 1, L.ERROR) and res.signs_summary["default_ding"] == 4


def two(do0, do1, text0="Leo sat on the bed.", text1="Then he sat still."):
    face = dict(who="leo", do="face", face="grin", at="w0-0.5")
    p = one(text=text0, do=[face] + do0)
    p["beats"].append(dict(p["beats"][0], text=text1, do=[face] + do1))
    return p


def test_sit_replay_in_two_beats_in_a_row():
    sit = dict(who="leo", do="sit", on="bed", at="w1")
    res = L.lint(two([sit], [sit]))
    bad = [x for x in res.issues if x["rule"] == "sit-replay"]
    assert len(bad) == 1 and bad[0]["level"] == L.ERROR and bad[0]["beat"] == 1 and "beat 0" in bad[0]["message"]
    assert not has(L.lint(two([sit], [])), "sit-replay")                                   # sits once
    assert not has(L.lint(two([sit], [dict(who="leo", do="stand", at="w3")], )), "sit-replay")   # (second beat has no sit)
    # stood up at the end of the first beat: the second sit is a new one
    assert not has(L.lint(two([sit, dict(who="leo", do="stand", at="w3")], [sit])), "sit-replay")
    # another person sits in the second beat: no replay for leo
    assert not has(L.lint(two([sit], [dict(who="mia", do="sit", on="bed", at="w1")])), "sit-replay")
    # not in a row: a beat between
    p = two([sit], [])
    p["beats"].append(dict(p["beats"][0], do=[sit]))
    assert not has(L.lint(p), "sit-replay")


def test_sit_unspoken():
    sit = dict(who="leo", do="sit", on="bed", at="w1")
    res = L.lint(one(text="Leo walks to the door.", do=[sit]))
    assert has(res, "sit-unspoken", 0, L.WARNING)
    for word in ("sat", "sit", "sits", "sitting", "seated", "Sat."):
        assert not has(L.lint(one(text="Leo %s there now." % word, do=[sit])), "sit-unspoken"), word
    assert not has(L.lint(one(do=[])), "sit-unspoken")


def test_sit_on_camera_warns_for_a_spoken_sit_and_never_twice_for_one_sit():
    sit = dict(who="leo", do="sit", on="bed", at="w1")
    spoken = L.lint(one(text="Leo sat on the bed now.", do=[sit]))
    assert has(spoken, "sit-on-camera", 0, L.WARNING) and not has(spoken, "sit-unspoken")
    unspoken = L.lint(one(text="Leo walks to the door.", do=[sit]))
    assert has(unspoken, "sit-unspoken", 0, L.WARNING) and not has(unspoken, "sit-on-camera")
    assert not has(L.lint(one(do=[])), "sit-on-camera")


def test_pose_after_a_sit_and_during_it():
    sit = dict(who="leo", do="sit", on="bed", at="w1")
    late = dict(who="leo", do="pose", pose="neutral", at="w4")
    res = L.lint(one(text="Leo sat on the bed now.", do=[sit, late]))
    assert has(res, "pose-on-seated", 0, L.WARNING) and not has(res, "pose-during-sit")
    # a pose 0.2 s after the sit (placeholder timing 2.6 words a second): an error, and not also the warning
    soon = dict(who="leo", do="pose", pose="neutral", at="w1+0.2")
    res = L.lint(one(text="Leo sat on the bed now.", do=[sit, soon]))
    assert has(res, "pose-during-sit", 0, L.ERROR) and not has(res, "pose-on-seated")
    # a pose before the sit, another person's pose, and a pose after a stand are all fine
    ok = [dict(who="leo", do="pose", pose="neutral", at=0), sit, dict(who="mia", do="pose", pose="neutral", at="w4")]
    res = L.lint(one(text="Leo sat on the bed now.", do=ok))
    assert not has(res, "pose-on-seated") and not has(res, "pose-during-sit")
    res = L.lint(one(text="Leo sat on the bed now.", do=[sit, dict(who="leo", do="stand", at="w3"), late]))
    assert not has(res, "pose-on-seated") and not has(res, "pose-during-sit")
    # other verbs are not checked (the engine source does not show that they stand a person up)
    res = L.lint(one(text="Leo sat on the bed now.", do=[sit, dict(who="leo", do="wave", at="w4")]))
    assert not has(res, "pose-on-seated") and not has(res, "pose-during-sit")


def test_face_at_word_zero():
    def faces(at):
        d = dict(who="leo", do="face", face="grin")
        if at is not None:
            d["at"] = at
        return L.lint(one(do=[d]))
    for at in (0, 0.0, "w0", "w0+0", None):
        assert has(faces(at), "face-at-w0", 0, L.WARNING), at
    for at in ("w0-0.5", "w2", 0.3, "w0+0.3"):
        assert not has(faces(at), "face-at-w0"), at
    # "w0-0.5" is also the start of the beat for no-start-face: the two rules agree
    assert not has(faces("w0-0.5"), "no-start-face")
    # only a face action: a pose with a face at 0 is not flagged
    assert not has(L.lint(one(do=[dict(who="leo", do="pose", pose="shrug", face="smug", at=0)])), "face-at-w0")
    msg = [x for x in L.lint(one()).issues if x["rule"] == "no-start-face"][0]["message"]
    assert "w0-0.5" in msg


def test_sign_on_a_cut():
    shots = [dict(on="leo", at=0), dict(on="leo", at="w3")]
    def plan(show, **kw):
        return with_signs([dict(text="A", over="leo", show=show, sfx="quiet")], shots=shots, **kw)
    res = L.lint(plan("w3"))
    assert has(res, "sign-on-cut", 0, L.WARNING)
    assert not has(L.lint(plan("w4")), "sign-on-cut")
    assert not has(L.lint(plan("w0")), "sign-on-cut")          # the first shot is the beat start, not a cut
    assert not has(L.lint(plan(0.0)), "sign-on-cut")
    # a number of seconds equal to the cut time (placeholder timing: word 3 is at 3 / 2.6 s)
    assert has(L.lint(plan(3 / 2.6)), "sign-on-cut")
    # no "show" at all and no cut at 0: nothing
    assert not has(L.lint(with_signs([dict(text="A", over="leo", sfx="quiet")], shots=shots)), "sign-on-cut")


def test_nothing_of_the_story_is_printed():
    secret = ["zebra", "quokka", "marmalade"]
    p = with_signs([dict(text="QUOKKA-SIGN", over="leo"), dict(text="marmalade-sign", over="leo")] * 2,
                   shots=[dict(on="leo", at=0), dict(on="leo", at="w3")])
    p["beats"][0]["text"] = "Zebra marmalade quokka walks and sits in the quokka hall."
    p["beats"][0]["signs"][0]["show"] = "w3"
    p["beats"][0]["do"] += [dict(who="leo", do="sit", on="bed", at="w1"), dict(who="leo", do="pose", pose="neutral", at="w1+0.1"),
                            dict(who="leo", do="face", face="grin", at=0)]
    p["beats"].append(dict(p["beats"][0], text="Zebra quokka marmalade stood."))
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, "secret_plan.json")
    with open(path, "w") as f:
        json.dump(p, f)
    try:
        for extra in ([], ["--json"]):
            r = run_cli(path, *extra)
            out = (r.stdout + r.stderr).lower()
            for rule in ("sign-ding", "sign-ding-many", "sit-replay", "sit-unspoken", "pose-during-sit", "face-at-w0", "sign-on-cut"):
                assert "[%s]" % rule in out or '"%s"' % rule in out, (rule, out)
            for w in secret:
                assert w not in out, w
            assert "signs: 8 play the default ding, 0 carry" in out or '"default_ding": 8' in out, out
    finally:
        shutil.rmtree(tmp)


def test_summary_line_in_text_and_json():
    plan = os.path.join(HERE, "data", "_signs_plan.json")
    with open(plan, "w") as f:
        json.dump(with_signs([dict(text="A", over="leo"), dict(text="B", over="leo", sfx="quiet")]), f)
    try:
        r = run_cli(plan)
        assert "signs: 1 play the default ding, 1 carry their own sfx" in r.stdout, r.stdout
        assert json.loads(run_cli(plan, "--json").stdout)["signs"] == dict(default_ding=1, own_sfx=1, own_audible=0)
    finally:
        os.remove(plan)


def test_the_two_data_files_gain_only_explained_findings():
    new = {"sign-ding", "sign-ding-many", "sit-replay", "sit-unspoken", "pose-on-seated", "pose-during-sit", "face-at-w0", "sign-on-cut"}
    res = L.lint(load(DATA, "taster_plan.json"), load(DATA, "taster_timings.json"))
    got = sorted((x["rule"], x["beat"]) for x in res.issues if x["rule"] in new)
    # beats 1 to 4 each set a face at "at": 0 (numeric time 0): the default face shows for one frame
    assert got == [("face-at-w0", b) for b in (1, 2, 3, 4)], got
    assert res.signs_summary == dict(default_ding=0, own_sfx=0, own_audible=0)
    plan, tm = _demo()
    if plan is not None:
        res = L.lint(plan, tm)
        got = sorted((x["rule"], x["beat"]) for x in res.issues if x["rule"] in new)
        assert got == [("face-at-w0", 2), ("face-at-w0", 3)], got      # two face actions written at "at": 0


if __name__ == "__main__":
    n = 0
    for k, v in sorted(globals().items()):
        if k.startswith("test_") and callable(v):
            v()
            n += 1
            print("ok", k)
    print("%d tests passed" % n)


# ---- review fixes, 11 Dec 2026
def story_beat(**kw):
    b = dict(text="The zebra quokka sat down", place={"leo": [0, 0, 0]}, shots=[dict(on="leo", at=0)])
    b.update(kw)
    return dict(cast={"leo": "leo"}, beats=[b])


def test_timing_mismatch_and_odd_values_print_no_story_words():
    tm = {"words": ["the", "dog"], "times": [[0, 1], [1, 2]], "duration": 3}
    p = story_beat(do=[dict(do="face", who="leo", face="marmalade pie", at="quokka walks home", size="zebra")],
                   shots=[dict(on="leo", at="marmalade is nice", size="quokka sandwich", height="zebra stripes", move="yak yak")])
    res = L.lint(p, tm)
    text = " ".join(x["message"] for x in res.issues).lower()
    assert has(res, "timing-mismatch") and has(res, "at-bad-format") and has(res, "unknown-face")
    for w in ("zebra", "quokka", "marmalade", "yak", "sandwich", "stripes"):
        assert w not in text, (w, text)


def test_malformed_files_stop_with_exit_2_not_a_traceback():
    tmp = tempfile.mkdtemp()
    try:
        cases = [[1, 2], {"beats": [5]}, {"beats": []}, {}, {"beats": [dict(text="a b", signs=5)]},
                 {"beats": [dict(text="a b", do=[dict(do="sit", who=["x"])])]}, {"beats": [dict(text=7)]}]
        for n, c in enumerate(cases):
            path = os.path.join(tmp, "p%d.json" % n)
            with open(path, "w") as f:
                json.dump(c, f)
            r = run_cli(path)
            assert r.returncode == 2 and "Traceback" not in r.stderr and "engine_plan_lint:" in r.stderr, (c, r.stdout, r.stderr)
        good = os.path.join(tmp, "good.json")
        with open(good, "w") as f:
            json.dump(story_beat(), f)
        bad_tm = os.path.join(tmp, "tm.json")
        with open(bad_tm, "w") as f:
            json.dump({"words": ["a"]}, f)
        r = run_cli(good, "--timings", bad_tm)
        assert r.returncode == 2 and "Traceback" not in r.stderr
    finally:
        shutil.rmtree(tmp)


def test_a_file_saved_with_a_byte_order_mark_is_read():
    tmp = tempfile.mkdtemp()
    try:
        path = os.path.join(tmp, "bom.json")
        with open(path, "wb") as f:
            f.write(b"\xef\xbb\xbf" + json.dumps(story_beat()).encode("utf8"))
        assert run_cli(path).returncode in (0, 1)
    finally:
        shutil.rmtree(tmp)


def test_a_missing_who_does_not_crash():
    res = L.lint(story_beat(do=[dict(do="sit", who=None), dict(do="sit")]))
    assert has(res, "bad-action", 0, L.ERROR)


def test_sign_with_a_sound_the_mixer_knows_is_not_silent():
    res = L.lint(with_signs([dict(text="A", over="leo", sfx="sparkle"), dict(text="B", over="leo", sfx="quiet")]))
    assert has(res, "sign-sfx-audible", 0, L.WARNING) and "sparkle" in [x for x in res.issues if x["rule"] == "sign-sfx-audible"][0]["message"]
    assert res.signs_summary == dict(default_ding=0, own_sfx=2, own_audible=1)
    assert not has(L.lint(with_signs([dict(text="B", over="leo", sfx="quiet")])), "sign-sfx-audible")
    r = L.lint(with_signs([dict(text="A", over="leo", sfx=None), dict(text="B", over="leo", sfx=5)]))
    assert count(r, "sign-sfx-bad") == 2 and has(r, "sign-sfx-bad", 0, L.ERROR)
    assert not has(L.lint(with_signs([dict(text="B", over="leo", sfx="quiet")])), "sign-sfx-bad")


def test_sit_down_written_with_a_hyphen_counts_as_spoken():
    p = one(text="Leo made a sit-down on the bed.", do=[dict(who="leo", do="sit", on="bed", at="w1")])
    assert not has(L.lint(p), "sit-unspoken")
    assert has(L.lint(one(text="Leo made a stand on the bed.", do=[dict(who="leo", do="sit", on="bed", at="w1")])), "sit-unspoken")


def test_two_shots_at_zero_do_not_make_a_sign_at_zero_a_cut():
    p = with_signs([dict(text="A", over="leo", sfx="quiet")], shots=[dict(on="leo", at=0), dict(on="leo", at=0)])
    assert not has(L.lint(p), "sign-on-cut")
