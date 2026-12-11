"""engine_plan_lint.py: checks a Town Story Engine plan.json for faults the engine's own check misses.

    python3 -m studio.engine_plan_lint <plan.json> [--timings <timings.json>] [--json]

Run it from the product folder (the one that holds build.py). It reads the plan, and the word timings when given
(the narration is recorded first, so the timings are the clock), and prints one line per beat (words, seconds,
shots) and then every problem. Exit code 1 when any rule of level "error" fires, 2 when a file cannot be read.

The rules follow what the engine really does (bounce/tools/plan_story.py build_beat and _time_beats, and
bounce/camera/shots.py frame; bounce/moves/sit.py for the sit-down). Beats are numbered from 0, like the engine. Shot numbers in messages count from 1.

ERRORS
  no-shots            a beat with no shots (the engine then picks its own, often a camera on the floor)
  first-shot-late     the first shot starts after the beat starts (until then the engine's fixed default camera
                      looks at the middle of the set, not at anyone)
  shot-on-prop        a shot aimed at a prop ("on": "prop:food"). Never do this: the camera looks at a wall
  shot-on-unplaced    a shot aimed at someone who is not in the beat (the engine stops with a KeyError)
  shots-out-of-order  shot times not strictly rising (the engine sorts them, so the order you wrote is a lie)
  at-missing-word     "at", "until", "pose_at", "kick", "punch", "show", "hide" names a word the beat does not have
                      (the engine silently uses the last word)
  at-bad-format       an "at" the engine cannot read (it silently uses the start of the beat)
  unknown-face / unknown-verb / unknown-size / unknown-height / unknown-move
  bad-action          an action with no "do", or no "who"
  action-unknown-actor  give / hug / high_five / help_up / scoop aimed at someone who is not in the beat
  eat-with-item       eat or drink with an item (its own, or one held at that time). The item is drawn beside the hand and
                      never reaches the mouth, so it floats. House ruling, 10 Dec 2026: nobody eats or drinks on camera
                      with a thing in the hand
  sign-sfx-bad        a sign whose "sfx" is not a name in quotes (a number, null, a list): the mixer cannot read it and stops
  sign-ding-many      more than 3 signs in the whole plan will play the engine's default "ding" (a sign with no "sfx" of its
                      own). The shareholder called a ding on every number distracting. Give a sign an "sfx" name the mixer
                      does not know and it is silent; keep the default on the one or two the story turns on
  sit-replay          the same person has a "sit" in two beats in a row. The whole sit-down (lean, drop, head whip, arms
                      flung out) plays again at the second one, because every beat starts with the person standing
  pose-during-sit     a "pose" for someone less than 0.4 s after their "sit" in the same beat. The sit hop is still playing
                      and, on the PC, the person dropped through the floor

WARNINGS
  closed-eyes-face    a face that draws closed eyes (joy, pain, sob, sleep), crosses (dizzy) or hearts (love)
  wide-one-person     a wide shot on one person (the person is a quarter of the frame height)
  small-subject       a single-person shot with a number size under 0.5 (less than half the frame height)
  group-small         a shot on two or more people: the width limit makes each person under half the frame height
                      (an estimate from where they stand at the start of the beat)
  head-low            the engine puts the head top 34 to 35 percent down in medium and close shots on one person (it
                      cannot be changed from the plan): not in the top third. Wides and groups are reported by their own rules
  shot-too-long / shot-too-short   a shot held longer than 3.05 s (the engine's own limit) or shorter than 0.5 s (needs timings)
  long-beat-one-shot  a beat longer than 2.2 s with one shot (needs timings)
  eat-wrong-prop      eat or drink while holding something that is not food or a drink the engine has
                      (cookie, pizza_slice, mug, soda; spoon, fork and cup are listed but the engine has none)
  eat-bare-hand       eat or drink with nothing in the hand: a bare hand rises beside the head (stage the plate or cup
                      on the table, the face, and the narration instead)
  no-start-face       someone who is the subject of a shot has no face set at the start of the beat (faces do not carry
                      over from an earlier beat, and the default face of some characters, tess for one, hides the eyes)
  follow-crowded      a shot with "follow" in a beat where other people are placed or move: one of them may block the
                      lens and the engine then turns the shot (to the back of the head). A look-in-the-preview flag
  fall-angle          a shot on someone who falls in the beat with an "az" over 25 degrees either way: the body goes to
                      the frame edge and the table prop is lost. 0 to 25 keeps both
  named-not-on-screen a cast member named in the beat's text who is in no shot of that beat
  timing-mismatch     a word of the plan text that the timings do not have (the engine falls back silently)
  at-after-beat-end   a number "at" later than the beat's end (needs timings)
  acts-not-placed     someone acts in a beat but has no "place" (the engine picks a spot)
  not-in-cast         someone not listed in "cast" (the engine then uses the name as an avatar name)
  never-shown         someone who is placed or acts in the clip but is in no shot of any beat
  sign-ding           a beat with a sign that has no "sfx" of its own: that sign will play a ding (one line per beat; the
                      whole-plan count is printed as the "signs:" line and kept in the JSON as "signs")
  sit-unspoken        a "sit" in a beat whose spoken text has no word of sitting (sat, sit, sits, sitting, seated)
  sit-on-camera       any other "sit": the engine's sit-down reads as awkward even once (house rule 14). Stand the person
                      beside the seat, chest-up, with a not_shown note on the word
  pose-on-seated      a "pose" for someone later in the same beat than their "sit" (and not stood up in between). On the PC
                      this stood the person up again. Within 0.4 s of the sit it is the error pose-during-sit
  face-at-w0          a "face" action set at exactly word 0 or time 0 (or with no "at"): the default face shows for one
                      frame. Write "w0-0.5". (no-start-face accepts "w0-0.5": both read it as the start of the beat)
  sign-sfx-audible    a sign whose own "sfx" is a name the mixer knows (see KNOWN_SOUNDS): it still makes a sound, as a ding would
  sign-on-cut         a sign that shows on the same word or time as a later shot's cut in its beat: it appears one frame
                      before the cut. Show it a word later or hide it on the cut

Not checked, because the plan has no data for it: whether a subject faces the open side of the room (needs set geometry).
Only "pose" is checked for standing a seated person up: the engine source does not say that wave, point, shock or the
others do (they key arms, head and a small sink, not the legs; moves/act.py pose() is the one that keys the body).

Which heights put the head mid-frame? None of them. In shots.py frame() the head top is pinned by the SIZE
(medium 34 %, close 35 %, xclose 33 % from the top) whatever the height; height only changes the camera angle
(chest 2.5 studs, shoulder 4.0, ground 0.6 and looking up 8 to 22 degrees, high 30 degrees down, top 78 down,
or a number of studs). Wide and group shots and number sizes under 0.4 put the body centre at 60 % down, so the
head top is about 45 % down.
The plan cannot set the head line (plan_story.py does not pass top_y on), so head-low can only be cured by a
size above 1.0 (33 %), xclose, or a change to the engine.

Name lists are in studio/engine_data/ (made by studio/engine_lists.py; closed_eye_faces.txt and eat_ok_items.txt
are kept by hand).
"""
import argparse, json, math, os, re, sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine_data")

# Copied from bounce/camera/shots.py P (read 10 Dec 2026). studio/engine_lists.py reports it if they drift.
SIZE_FRACTION = {"wide": 0.25, "medium": 0.52, "close": 0.85, "xclose": 1.45}   # body span / frame height
TOP_Y = {"medium": 0.34, "close": 0.35, "xclose": 0.33}                        # head top, from the frame top
TOP_THIRD = 1 / 3 + 0.004
PERSON_STUDS, BODY_WIDTH = 5.2, 3.0   # head top incl. hair; body with arms out a little
GROUP_WIDTH = 0.9 * 9 / 16            # a group spans 90 % of the frame width (shots.py group_width, ASPECT)

PLACEHOLDER_WPS = 2.6         # plan_story._time_beats uses 2.6 words a second when there are no timings
MAX_SHOT, MIN_SHOT, MAX_BEAT_ONE_SHOT = 3.05, 0.5, 2.2
ACTOR_REF = {"give": "to", "hug": "to", "high_five": "to", "help_up": "target", "scoop": "target"}
AT_KEYS = ("at", "until", "pose_at", "kick", "punch", "show", "hide", "leave", "appear")
EAT_DRINK = ("eat", "drink")
FALL_DEFAULT_LOVE = ("fall", "drop")
FALL_VERBS = ("fall", "fall_back")
FACE_AT_START = 0.06          # a face keyed at or before this many seconds counts as set at the start of the beat
FALL_FACE_LEAD = 0.2          # plan_story fall_now() keys the face 6 frames before the fall
MAX_DEFAULT_DINGS = 3         # plan_story.py signs loop: a sign with no "sfx" plays "ding" (house rule 13)
SIT_WORDS = {"sat", "sit", "sits", "sitting", "seated"}
# audio_tools/mix.py:47-70: a sound name is played when assets/sfx has a sample of that name, or the mixer's own synth has it
# (mix.py:19-31); any other name is silently skipped. A sign with one of these names is not silent. (Read 11 Dec 2026.)
KNOWN_SOUNDS = set("""whoosh pop sparkle ding boing thud sad rise fall tick amb_house amb_night amb_park amb_school_hall amb_street
    amb_suburb bird bodyfall bus_pass cloth door_close door_open fire_alarm hit_soft hit_soft_light metal metal_heavy plate punch
    punch_light step_carpet step_concrete step_grass step_tile step_wood ui_confirm ui_drop ui_error ui_glitch ui_maximize ui_pop
    ui_question ui_scratch ui_toggle wood_knock""".split())
_SAFE_NAME = re.compile(r"[A-Za-z0-9_.:\-]{1,24}$")
_SAFE_AT = re.compile(r"w\d{0,3}\s*([+-]\s*[\d.]{0,6})?$")
SIT_HOP = 0.4                 # a pose this soon after a sit drops the person through the floor (lesson of 10 Dec 2026)
FPS = 24
DEFAULT_FACE_VERBS = {"wave": "happy", "selfie": "smug", "photo": "happy", "sleep": "sleep"}   # default faces, plan_story
MAX_FALL_AZ = 25

ERROR, WARNING = "error", "warning"


def names(fname):
    p = os.path.join(DATA, fname)
    if not os.path.exists(p):
        raise SystemExit("engine_plan_lint: %s is missing. Run: python3 -m studio.engine_lists" % p)
    with open(p, encoding="utf8") as f:
        return [l.strip() for l in f if l.strip()]


def at_start(v):
    """True for an "at" that is exactly the beat start: 0, no "at" at all, "w0" or "w0+0". "w0-0.5" is not (it is the cure)."""
    if v is None:
        return True
    if _is_num(v):
        return abs(v) < 1e-9
    m = _AT.match(str(v).strip())
    if not m or int(m.group(1)) != 0:
        return False
    try:
        return not m.group(2) or abs(float(m.group(2).replace(" ", ""))) < 1e-9
    except ValueError:
        return False


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def safe(v):
    """A plan value that is printed in a message. Only short plain names and numbers are echoed: anything else may be story text."""
    if _is_num(v):
        return repr(v)
    if isinstance(v, str) and (_SAFE_NAME.match(v) or _SAFE_AT.match(v.strip())):
        return "'%s'" % v
    return "<%s of %d characters>" % (type(v).__name__, len(str(v)))


def safe_on(on):
    if on is None:
        return "everyone"
    if isinstance(on, list):
        return "[" + ", ".join(safe(o) for o in on) + "]"
    if isinstance(on, dict):
        return "a spot"
    return safe(on)


def words_of(text):
    return [w for w in str(text).split() if w.strip()]


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


# ------------------------------------------------------------------ timing (the same walk as plan_story._time_beats)
def time_beats(beats, timings):
    """-> (list of dict(t0, t1, wt, miss), total, exact). wt: start time of each word; miss: words not found."""
    if timings:
        words, times, dur = timings["words"], timings["times"], timings["duration"]
    else:
        words = [w for b in beats for w in words_of(b.get("text", ""))]
        times = [[i / PLACEHOLDER_WPS, (i + 1) / PLACEHOLDER_WPS] for i in range(len(words))]
        dur = len(words) / PLACEHOLDER_WPS + 0.5
    out, k = [], 0
    for b in beats:
        wt, miss, miss_at = [], [], []
        for n_, w in enumerate(words_of(b.get("text", ""))):
            j = k
            while j < min(len(words), k + 4) and norm(words[j]) != norm(w):
                j += 1
            if j >= len(words) or norm(words[j]) != norm(w):
                miss.append(w)
                miss_at.append(n_)
                j = min(k, len(words) - 1)
            wt.append(times[j][0] if words else 0.0)
            k = j + 1
        out.append(dict(wt=wt, miss=miss, miss_at=miss_at))
    for i, o in enumerate(out):
        o["t0"] = 0.0 if i == 0 or not o["wt"] else o["wt"][0]
        o["t1"] = out[i + 1]["wt"][0] if i + 1 < len(out) and out[i + 1]["wt"] else dur
    return out, dur, bool(timings)


_AT = re.compile(r"w(\d+)\s*([+-]\s*[\d.]+)?$")


def resolve_at(v, bt, nwords):
    """-> (seconds from the beat start, problem). problem: None, "format", "word" (the beat lacks that word)."""
    if _is_num(v):
        return float(v), None
    m = _AT.match(str(v).strip())
    if not m:
        return None, "format"
    i = int(m.group(1))
    if i >= nwords:
        return None, "word"
    try:
        off = float(m.group(2).replace(" ", "")) if m.group(2) else 0.0
    except ValueError:
        return None, "format"
    return max(0.0, bt["wt"][i] - bt["t0"] + off), None


# ------------------------------------------------------------------ the checker
class Lint:
    def __init__(self, plan, timings=None):
        self.plan, self.timings = plan, timings
        self.faces, self.verbs = set(names("faces.txt")), set(names("verbs.txt"))
        self.sizes, self.heights, self.moves = set(names("sizes.txt")), set(names("heights.txt")), set(names("moves.txt"))
        self.closed, self.eat_ok = set(names("closed_eye_faces.txt")), set(names("eat_ok_items.txt"))
        self.issues, self.summary = [], []
        self.sign_beats = []      # (beat, signs that play the default ding, signs with their own sfx)
        self.seat_log = {}        # beat -> {who: (time of the last sit, stood up after it)}

    def add(self, level, rule, beat, msg, shot=None):
        self.issues.append(dict(level=level, rule=rule, beat=beat, shot=shot, message=msg))

    def run(self):
        check_shape(self.plan, self.timings)
        beats = self.plan.get("beats") or []
        cast = self.plan.get("cast") or {}
        bts, total, exact = time_beats(beats, self.timings)
        self.total, self.exact = total, exact
        self.present, self.shown = {}, set()
        for i, b in enumerate(beats):
            self.beat(i, b, bts[i], cast, exact)
        self.plan_checks()
        for n in sorted(set(self.present) - self.shown):
            self.add(WARNING, "never-shown", self.present[n], "'%s' is in the clip (first in beat %d) but no shot in any beat is on "
                     "them. Give them a shot, or take them out." % (n, self.present[n]))
        self.issues.sort(key=lambda x: (x["beat"], 0 if x["level"] == ERROR else 1, x["shot"] or 0))
        return self

    # ---- one beat
    def beat(self, i, b, bt, cast, exact):
        A = self.add
        text = b.get("text", "")
        nw = len(bt["wt"])
        secs = bt["t1"] - bt["t0"]
        shots = b.get("shots") or []
        self.summary.append(dict(beat=i, words=nw, seconds=round(secs, 2), exact=exact, shots=len(shots)))
        if not nw:
            A(ERROR, "no-text", i, "beat %d has no text." % i)
            return
        place = b.get("place") or {}
        acts = [d for d in (b.get("do") or []) if isinstance(d, dict)]
        actors = set(place) | {d["who"] for d in acts if isinstance(d.get("who"), str) and d["who"]}
        for n in actors:
            self.present.setdefault(n, i)
        for n in sorted(actors):
            if n not in cast:
                A(WARNING, "not-in-cast", i, "beat %d: '%s' is not in \"cast\", so the engine uses it as an avatar name." % (i, n))
        for n in sorted({d["who"] for d in acts if isinstance(d.get("who"), str) and d["who"]} - set(place)):
            A(WARNING, "acts-not-placed", i, "beat %d: '%s' acts but has no \"place\", so the engine picks a spot." % (i, n))
        if exact and bt["miss"]:
            A(WARNING, "timing-mismatch", i, "beat %d: %d word(s) of the text are not in the timings (word numbers %s of the beat, counting from 0). The engine then falls back "
              "to the wrong time. The plan text and the narration must be the same words." % (i, len(bt["miss"]), ", ".join(str(n) for n in bt["miss_at"][:6])))

        def at(v, where, shot=None):
            t, prob = resolve_at(v, bt, nw)
            if prob == "format":
                A(ERROR, "at-bad-format", i, "beat %d, %s: \"at\" value %s is not a number or \"wN\" or \"wN+0.3\"; the engine would use the start of the beat." % (i, where, safe(v)), shot)
            elif prob == "word":
                A(ERROR, "at-missing-word", i, "beat %d, %s: %s names a word the beat does not have (the beat has %d words, w0 to w%d); the engine would use the last word." % (i, where, safe(v), nw, nw - 1), shot)
            elif exact and t is not None and t > secs + 0.05:
                A(WARNING, "at-after-beat-end", i, "beat %d, %s: %s is %.2f s after the start, but the beat lasts %.2f s." % (i, where, safe(v), t, secs), shot)
            return t

        # actions
        sits, stands, poses = [], [], []     # (who, seconds, index) for the sit / stand / pose verbs
        held = []        # (who, item, from, until)
        eats = []        # (who, time, item, index)
        faced = {}       # who -> earliest second a face is keyed (faces do not carry over between beats)
        for j, d in enumerate(acts):
            verb, who = d.get("do"), d.get("who")
            tag = "action %d (%s%s)" % (j + 1, verb, " by " + str(who) if who else "")
            if not verb or (verb != "sfx" and not who):
                A(ERROR, "bad-action", i, "beat %d, action %d has no %s." % (i, j + 1, "\"do\"" if not verb else "\"who\""))
                continue
            if verb not in self.verbs:
                A(ERROR, "unknown-verb", i, "beat %d, %s: the engine has no verb %s." % (i, tag, safe(verb)))
            t0 = at(d.get("at", 0.0), tag)
            t1 = None
            for k in AT_KEYS[1:]:
                if k in d:
                    tk = at(d[k], tag + " " + k)
                    if k == "until":
                        t1 = tk
            if verb in ACTOR_REF and d.get(ACTOR_REF[verb]) not in actors:
                A(ERROR, "action-unknown-actor", i, "beat %d, %s: aimed at %s, who is not in the beat." % (i, tag, safe(d.get(ACTOR_REF[verb]))))
            f = d.get("face")
            if f is None and verb in FALL_DEFAULT_LOVE:
                f = "love"                       # plan_story fall_now(): a fall or drop with no face shows "love" (hearts)
                tag += " with no face, so the engine uses 'love'"
            if f is not None:
                self.face(i, tag, f)
            fwho = [who] + ([d.get("to")] if verb in ("hug", "high_five") else [])
            if f is not None or verb in DEFAULT_FACE_VERBS or verb in ("hug", "high_five"):
                ft = (t0 if t0 is not None else 0.0) - (FALL_FACE_LEAD if verb in FALL_DEFAULT_LOVE else 0.0)
                for w_ in fwho:
                    if w_ is not None:
                        faced[w_] = min(faced.get(w_, ft), ft)
            if verb == "sit":
                sits.append((who, t0, j))
            elif verb == "stand":
                stands.append((who, t0, j))
            elif verb == "pose":
                poses.append((who, t0, j))
            # plan_story.py:552-553 (verb "face": a.face(t, ...), t from at(d.get("at", 0.0))). Beat 10 Dec 2026, plan version 4:
            # a face keyed at the beat start shows the default face for one frame; "w0-0.5" is clamped to the first frame.
            if verb == "face" and at_start(d.get("at", 0.0)):
                A(WARNING, "face-at-w0", i, "beat %d, %s: a face set at exactly word 0 (or time 0) shows the character's default face for one frame at the "
                  "start of the beat. Write \"at\": \"w0-0.5\" and it is on from the first frame." % (i, tag))
            if verb == "hold":
                held.append((who, d.get("item", "phone"), t0, t1))
            if verb in EAT_DRINK:
                eats.append((who, t0, d.get("item"), tag, t1, verb))
        for (who, t, item, tag, t1, verb) in eats:
            cands = [h for h in held if h[0] == who and (t is None or h[2] is None or (h[2] <= t + 0.01 and (h[3] is None or t <= h[3] + 0.01)))]
            items = ([item] if item else []) + [h[1] for h in cands]
            for it in items:
                if it not in self.eat_ok:
                    A(WARNING, "eat-wrong-prop", i, "beat %d, %s: '%s' holds a %s while eating or drinking. The engine draws the item beside the hand, "
                      "not at the mouth. Better still, hold nothing: show the plate or cup on the table." % (i, tag, who, it))
            if items:
                A(ERROR, "eat-with-item", i, "beat %d, %s: '%s' %ss with %s in the hand. The engine draws the item beside the hand and it never reaches "
                  "the mouth, so it floats. Show the plate or cup on the table, the face, and let the narration do the eating." % (i, tag, who, verb, " and ".join("a " + x for x in items)))
            else:
                A(WARNING, "eat-bare-hand", i, "beat %d, %s: '%s' %ss with nothing in the hand, so a bare hand rises beside the head. Show the plate or cup "
                  "on the table, the face, and let the narration do the eating." % (i, tag, who, verb))

        self.seats(i, bt, nw, text, sits, stands, poses)
        # shots
        if not shots:
            A(ERROR, "no-shots", i, "beat %d has no shots. The engine would pick its own, with a wide shot at floor level on every fall. Write at least one shot." % i)
        subj_all = sorted(actors)
        fallers = {d["who"] for d in acts if d.get("do") in FALL_VERBS and isinstance(d.get("who"), str) and d["who"]}
        times, infos = [], []
        for j, s in enumerate(shots):
            n = j + 1
            on = s.get("on") if isinstance(s, dict) else None
            tag = "shot %d of %d (on %s, at %s)" % (n, len(shots), safe_on(on), safe(s.get("at", 0)))
            ts = at(s.get("at", 0.0), tag, j)
            for k in ("pose_at", "kick", "punch"):
                if k in s:
                    at(s[k], tag + " " + k, j)
            ts = None if ts is None else (0.0 if ts < 0.06 else ts)
            times.append(ts)
            size, height, move = s.get("size", "medium"), s.get("height", "chest"), s.get("move", "push")
            if isinstance(size, str) and size not in self.sizes:
                A(ERROR, "unknown-size", i, "beat %d, %s: size %s is not one of %s or a number." % (i, tag, safe(size), ", ".join(sorted(self.sizes))), j)
            elif not isinstance(size, str) and not (_is_num(size) and 0.05 < size < 3):
                A(ERROR, "unknown-size", i, "beat %d, %s: size %s must be a name or a number between 0.05 and 3." % (i, tag, safe(size)), j)
            if isinstance(height, str) and height not in self.heights:
                A(ERROR, "unknown-height", i, "beat %d, %s: height %s is not one of %s or a number of studs." % (i, tag, safe(height), ", ".join(sorted(self.heights))), j)
            elif not isinstance(height, str) and not _is_num(height):
                A(ERROR, "unknown-height", i, "beat %d, %s: height %s must be a name or a number of studs." % (i, tag, safe(height)), j)
            if move not in self.moves:
                A(ERROR, "unknown-move", i, "beat %d, %s: move %s is not one of %s." % (i, tag, safe(move), ", ".join(sorted(self.moves))), j)
            # who is it about
            ons = on if isinstance(on, list) else ([] if on is None else [on])
            subs, spot = [], isinstance(on, dict)
            for o in ons:
                if isinstance(o, str) and o.startswith("prop:"):
                    A(ERROR, "shot-on-prop", i, "beat %d, %s is aimed at a prop. The camera then looks at a wall or the floor. Aim at a person instead." % (i, tag), j)
                elif isinstance(o, str):
                    if o in actors:
                        subs.append(o)
                    else:
                        A(ERROR, "shot-on-unplaced", i, "beat %d, %s is aimed at %s, who is not in this beat (in the beat: %s)." % (i, tag, safe(o), ", ".join(subj_all) or "nobody"), j)
                elif not isinstance(o, dict):
                    A(ERROR, "shot-on-unplaced", i, "beat %d, %s: \"on\" %s is not a name, a list of names or a spot." % (i, tag, safe(o)), j)
            if on is None:
                subs = subj_all
            self.shown |= set(subs)
            others = set(actors) - set(subs)
            if s.get("follow") and subs and others:
                A(WARNING, "follow-crowded", i, "beat %d, %s follows someone while %s %s also in the beat. Another body can block the lens, and the engine then turns "
                  "the shot, often to the back of the head. Look at this in the preview." % (i, tag, ", ".join("'%s'" % o for o in sorted(others)), "is" if len(others) == 1 else "are"), j)
            az = s.get("az", 0)
            if _is_num(az) and not s.get("world_az") and set(subs) & fallers:
                a_ = (az + 180) % 360 - 180
                if abs(a_) > MAX_FALL_AZ:
                    A(WARNING, "fall-angle", i, "beat %d, %s is on someone who falls, turned %g degrees. Past %d degrees the body goes to the frame edge and the "
                      "table prop is lost. 0 to %d keeps both in frame." % (i, tag, az, MAX_FALL_AZ, MAX_FALL_AZ), j)
            infos.append(dict(subs=subs, spot=spot, size=size, height=height, tag=tag, on=on))
            self.framing(i, j, tag, s, size, subs, spot, place)
        # a shot's subject with no face at the start of the beat
        for n in sorted({n for inf in infos for n in inf["subs"]}):
            if faced.get(n, 99.0) > FACE_AT_START:
                A(WARNING, "no-start-face", i, "beat %d: '%s' is in a shot but has no face set at the start of the beat (word 0). Faces do not carry over from an "
                  "earlier beat, and the default face of some characters (tess is the known one) hides the eyes. Set an open-eyed face at \"at\": \"w0-0.5\" "
                  "(not \"w0\" or 0: see face-at-w0)." % (i, n))
        # time order and lengths
        known = [t for t in times if t is not None]
        for j in range(1, len(times)):
            if times[j] is not None and times[j - 1] is not None and times[j] <= times[j - 1] + 1e-6:
                A(ERROR, "shots-out-of-order", i, "beat %d, shot %d (at %s) starts at %.2f s, not after shot %d (%.2f s). Write the shots in time order, each later than the last." % (i, j + 1, safe(shots[j].get("at", 0)), times[j], j, times[j - 1]), j)
        if shots and known and min(known) > 0.06 and times[0] is not None:
            A(ERROR, "first-shot-late", i, "beat %d: the first shot starts at %.2f s. Until then the engine's fixed default camera looks at the middle of the set, not at anyone. Start the first shot at 0." % (i, min(known)), 0)
        if exact and known:
            srt = sorted(set(known))
            for j, t in enumerate(times):
                if t is None:
                    continue
                later = [u for u in srt if u > t + 1e-6]
                length = (later[0] if later else secs) - t
                if length > MAX_SHOT + 1e-6:
                    A(WARNING, "shot-too-long", i, "beat %d, %s lasts %.1f s (over %.1f s). Cut to another shot in the middle." % (i, infos[j]["tag"], length, MAX_SHOT), j)
                elif length < MIN_SHOT - 1e-6 and length >= 0:
                    A(WARNING, "shot-too-short", i, "beat %d, %s lasts only %.2f s (under %.1f s)." % (i, infos[j]["tag"], length, MIN_SHOT), j)
            if secs > MAX_BEAT_ONE_SHOT and len(shots) == 1:
                A(WARNING, "long-beat-one-shot", i, "beat %d lasts %.1f s with one shot. Add a cut." % (i, secs))
        self.signs(i, b, bt, nw, times)
        # who is named but never on screen
        if shots:
            seen = set()
            for inf in infos:
                seen |= set(inf["subs"])
            for role in sorted(cast):
                if re.search(r"\b%s(?:'s|s)?\b" % re.escape(role.lower()), text.lower()) and role not in seen:
                    where = "is not in the beat at all" if role not in actors else "is in the beat but in no shot"
                    A(WARNING, "named-not-on-screen", i, "beat %d: the text names '%s', who %s." % (i, role, where))

    # ---- sit, pose (plan_story.py:620-631 verb "sit" -> moves/sit.py sit(); plan_story.py:538-540 verb "pose" -> moves/act.py pose())
    def seats(self, i, bt, nw, text, sits, stands, poses):
        A = self.add
        spoken = set(re.findall(r"[a-z]+", text.lower()))     # "sit-down" counts as two words
        log = {}
        for who, t, j in sits:
            # plan_story.py:620-631 and moves/sit.py: the sit verb plays the whole sit-down (lean, drop, head whip, arms
            # flung out) at its time, with nobody having to be told of it in the narration. House rule 14.
            if not (spoken & SIT_WORDS):
                A(WARNING, "sit-unspoken", i, "beat %d, action %d: '%s' sits down, but the spoken text has no word of sitting (sat, sit, sits, sitting, "
                  "seated). The viewer sees a sit-down nobody mentioned. Say it in the narration, or stand them behind the table or beside the bed." % (i, j + 1, who))
            else:
                # House rule 14, 11 December 2026: three judges with no notes called even one spoken-of sit awkward.
                A(WARNING, "sit-on-camera", i, "beat %d, action %d: '%s' sits down on camera. The engine's sit is a hop with the legs kicked up, a head whip "
                  "and the arms flung out, and it reads as awkward even once. Stand them beside the seat, framed from the chest up, with a "
                  "not_shown note on the word." % (i, j + 1, who))
            stood = any(w == who and (ts is not None and t is not None and (ts > t or (ts == t and k > j))) for w, ts, k in stands)
            log[who] = (t, stood)
            for w, tp, k in poses:
                if w != who or tp is None or t is None:
                    continue
                if tp < t or (tp == t and k < j):
                    continue
                if any(w2 == who and ts is not None and (ts > t or (ts == t and k2 > j)) and (ts < tp or (ts == tp and k2 < k)) for w2, ts, k2 in stands):
                    continue          # stood up in between, so the pose is not on a seated person
                if tp - t < SIT_HOP:
                    A(ERROR, "pose-during-sit", i, "beat %d, action %d: '%s' gets a pose %.2f s after sitting. The sit hop is still playing (it lasts about "
                      "0.4 s), and on the PC this dropped the person through the floor. Give the pose later than 0.4 s after the sit, or leave it out." % (i, k + 1, who, tp - t))
                else:
                    A(WARNING, "pose-on-seated", i, "beat %d, action %d: '%s' gets a pose after sitting down in the same beat. On the PC this stood the person up "
                      "again. Leave the pose out, or stand them on purpose with a stand." % (i, k + 1, who))
        self.seat_log[i] = log

    # ---- signs (plan_story.py:792-804: "show" default 0.0, sfx name = sg.get("sfx", "ding"), gain 0.5)
    def signs(self, i, b, bt, nw, shot_times):
        signs = [s for s in (b.get("signs") or []) if isinstance(s, dict)]
        dings = [s for s in signs if s.get("sfx", "ding") == "ding"]
        # audio_tools/mix.py:62-75 (read 11 Dec 2026): a name the mixer has (a sample in assets/sfx or its own synth) plays; any other
        # name is skipped without a sound. A name that is not text goes into a file pattern there and stops the mixer.
        badname = [n for n, s in enumerate(signs) if "sfx" in s and not isinstance(s["sfx"], str)]
        audible = [s for s in signs if isinstance(s.get("sfx"), str) and s["sfx"] != "ding" and s["sfx"] in KNOWN_SOUNDS]
        self.sign_beats.append((i, len(dings), len(signs) - len(dings), len(audible)))
        for n in badname:
            self.add(ERROR, "sign-sfx-bad", i, "beat %d, sign %d: \"sfx\" is not a name in quotes. The mixer cannot read it and stops. Write a name it does not "
                     "know (silent), or leave \"sfx\" out." % (i, n + 1))
        if audible:
            self.add(WARNING, "sign-sfx-audible", i, "beat %d: %d sign%s an \"sfx\" name the mixer knows (%s), so %s a sound when %s shows, as "
                     "a ding would. Use a name it does not know to keep the sign silent." % (
                         i, len(audible), "has" if len(audible) == 1 else "s have", ", ".join(sorted({s["sfx"] for s in audible})),
                         "it plays" if len(audible) == 1 else "each plays", "it" if len(audible) == 1 else "each"))
        if dings:
            self.add(WARNING, "sign-ding", i, "beat %d: %d sign%s with no \"sfx\" of its own will play a ding when %s shows. Give %s an \"sfx\" name the mixer "
                     "does not know to keep it silent; keep the ding only where the story turns on the number." % (
                         i, len(dings), "" if len(dings) == 1 else "s", "it" if len(dings) == 1 else "each", "it" if len(dings) == 1 else "each"))
        # plan_story.py:792-804 a sign shows at its "show" time; the shot cut at the same time lands one frame after it
        # (lesson of plan version 6, 10 Dec 2026). The first shot is the beat start, not a cut.
        known = [t for t in shot_times if t is not None]
        cuts = sorted(set(known))[1:] if known else []
        for n, s in enumerate(signs):
            t, prob = resolve_at(s.get("show", 0.0), bt, nw)
            if t is None:
                continue
            hit = [c for c in cuts if abs(c - t) < 0.5 / FPS]
            if hit:
                self.add(WARNING, "sign-on-cut", i, "beat %d, sign %d shows at %.2f s, the same moment as a shot cut. It appears one frame before the cut. "
                         "Show it a word later (\"show\": \"w5+0.2\"), or hide it on the cut." % (i, n + 1, t))

    def plan_checks(self):
        total = sum(x[1] for x in self.sign_beats)
        own = sum(x[2] for x in self.sign_beats)
        self.signs_summary = dict(default_ding=total, own_sfx=own, own_audible=sum(x[3] for x in self.sign_beats))
        if total > MAX_DEFAULT_DINGS:
            run, where = 0, 0
            for bi, d, _, _ in self.sign_beats:
                run += d
                if run > MAX_DEFAULT_DINGS:
                    where = bi
                    break
            self.add(ERROR, "sign-ding-many", where, "%d signs in the plan will play the default ding (more than %d). A ding on every number is distracting, "
                     "and the shareholder said so. Give each sign an \"sfx\" name the mixer does not know to silence it, and keep the default on the one or two "
                     "the story turns on." % (total, MAX_DEFAULT_DINGS))
        # a person who sits in one beat and again in the next: every beat starts with them standing, so the whole sit-down plays again
        for i in sorted(self.seat_log):
            for who, (t, stood) in sorted(self.seat_log[i].items()):
                if not stood and who in self.seat_log.get(i + 1, {}):
                    self.add(ERROR, "sit-replay", i + 1, "beat %d: '%s' sits again, having sat in beat %d. The whole sit-down (lean, drop, head whip, arms flung "
                             "out) plays again at the start of this beat. Stand them in this beat (behind the table, beside the bed) or keep them out of its "
                             "first frames." % (i + 1, who, i))

    def face(self, i, tag, f):
        if f not in self.faces:
            self.add(ERROR, "unknown-face", i, "beat %d, %s: the engine has no face %s (it has: %s)." % (i, tag, safe(f), ", ".join(sorted(self.faces))))
        elif f in self.closed:
            self.add(WARNING, "closed-eyes-face", i, "beat %d, %s: face '%s' draws no open eyes (closed eyes, crosses or hearts). Under a fringe or glasses they vanish. Use an open-eyed face such as grin or happy." % (i, tag, f))

    def framing(self, i, j, tag, s, size, subs, spot, place):
        A = self.add
        if spot or not subs or not (isinstance(size, str) and size in self.sizes or _is_num(size)):
            return
        frac = None if size == "group" else (SIZE_FRACTION.get(size) if isinstance(size, str) else float(size))
        single = len(set(subs)) == 1 and size != "group"
        if single:
            wide = frac is not None and frac < 0.4
            if size == "wide" or (wide and not isinstance(size, str)):
                A(WARNING, "wide-one-person", i, "beat %d, %s is a wide shot on one person: they fill only %d%% of the frame height. Use medium or closer." % (i, tag, round(frac * 100)), j)
            elif frac is not None and frac < 0.5:
                A(WARNING, "small-subject", i, "beat %d, %s: size %s makes the person %d%% of the frame height. The rule is at least half." % (i, tag, size, round(frac * 100)), j)
            head = None if wide else self.top_y(size, frac)      # wides are already reported above
        else:
            est = self.group_fraction(s, subs, place, frac)
            if est is not None and est < 0.5:
                A(WARNING, "group-small", i, "beat %d, %s: with %s in the frame each person is only about %d%% of the frame height (estimate from where they stand at the start). Use a shot on one person, or move them closer together." % (i, tag, " and ".join(sorted(set(subs))), round(est * 100)), j)
            head = None
        if head is not None and head > TOP_THIRD:
            A(WARNING, "head-low", i, "beat %d, %s: the engine puts the head top about %d%% down the frame, not in the top third. Height does not change it, only size "
              "(xclose or a size over 1.0 gives 33%%); the plan cannot set it." % (i, tag, round(head * 100)), j)

    @staticmethod
    def top_y(size, frac):
        if isinstance(size, str) and size in TOP_Y:
            return TOP_Y[size]
        if frac <= 0.6:
            return TOP_Y["medium"]
        if frac <= 1.0:
            return TOP_Y["medium"] + (TOP_Y["close"] - TOP_Y["medium"]) * (frac - 0.6) / 0.4
        return TOP_Y["xclose"]

    @staticmethod
    def group_fraction(s, subs, place, frac):
        """Height of one person as a share of the frame when a shot must fit several people across 90 % of the width."""
        names_ = sorted(set(subs))
        allp = sorted(place)
        pts = []
        for n in names_:
            p = place.get(n)
            if not (isinstance(p, list) and len(p) >= 2 and all(_is_num(v) for v in p[:2])):
                k = allp.index(n) if n in allp else names_.index(n)
                p = [-3.5 * (len(names_) - 1) / 2 + 3.5 * k, 0.0, 0.0]
            pts.append(p)
        yaw = pts[0][2] if len(pts[0]) > 2 and _is_num(pts[0][2]) else 0.0
        a = math.radians(yaw + (s.get("az", 0) if _is_num(s.get("az", 0)) else 0))
        r = (math.cos(a), math.sin(a))
        xs = [p[0] * r[0] + p[1] * r[1] for p in pts]
        est = PERSON_STUDS * GROUP_WIDTH / (max(xs) - min(xs) + BODY_WIDTH)
        return min(est, frac) if frac else est


def check_shape(plan, timings):
    """Stop with a plain message (exit code 2 from main) when the files are not the shape the engine reads, rather than a traceback."""
    def bad(m):
        raise ValueError(m)
    if not isinstance(plan, dict):
        bad("the plan is not a JSON object")
    beats = plan.get("beats") or []
    if not beats:
        bad('the plan has no "beats", so there is nothing to check')
    if not isinstance(beats, list) or not all(isinstance(b, dict) for b in beats):
        bad('"beats" must be a list of objects')
    if not isinstance(plan.get("cast") or {}, dict):
        bad('"cast" must be an object')
    for n, b in enumerate(beats):
        for k in ("do", "shots", "signs"):
            v = b.get(k)
            if v is not None and (not isinstance(v, list) or not all(isinstance(x, dict) for x in v)):
                bad('beat %d: "%s" must be a list of objects' % (n, k))
        for x in b.get("do") or []:
            if x.get("who") is not None and not isinstance(x["who"], str):
                bad('beat %d: "who" must be a name in quotes' % n)
            if x.get("do") is not None and not isinstance(x["do"], str):
                bad('beat %d: "do" must be a word in quotes' % n)
        if b.get("place") is not None and not isinstance(b["place"], dict):
            bad('beat %d: "place" must be an object' % n)
        if not isinstance(b.get("text", ""), str):
            bad('beat %d: "text" must be a string' % n)
    if timings is not None:
        ok = isinstance(timings, dict) and isinstance(timings.get("words"), list) and isinstance(timings.get("times"), list) \
            and len(timings["words"]) == len(timings["times"]) and _is_num(timings.get("duration")) \
            and all(isinstance(t, list) and len(t) >= 2 and _is_num(t[0]) for t in timings["times"])
        if not ok:
            bad('the timings must have "words", "times" (one [start, end] for each word) and "duration"')


def lint(plan, timings=None):
    return Lint(plan, timings).run()


# ------------------------------------------------------------------ output
def render_text(L, path):
    out = ["plan: %s  (%d beats, %s)" % (path, len(L.summary), "timings given" if L.exact else "no timings: seconds are estimates, length rules skipped")]
    for s in L.summary:
        out.append("beat %d: %d words, %s%.1f s, %d shots" % (s["beat"], s["words"], "" if s["exact"] else "~", s["seconds"], s["shots"]))
    out.append("")
    sg = L.signs_summary
    out.append("signs: %d play the default ding, %d carry their own sfx%s" % (sg["default_ding"], sg["own_sfx"],
               " (%d of those still make a sound the mixer knows)" % sg["own_audible"] if sg["own_audible"] else ""))
    out.append("")
    for x in L.issues:
        out.append("%-7s [%s] %s" % (x["level"].upper(), x["rule"], x["message"]))
    ne = sum(1 for x in L.issues if x["level"] == ERROR)
    nw = len(L.issues) - ne
    out.append("")
    out.append("%d errors, %d warnings" % (ne, nw))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check an engine plan.json for faults the engine's own check misses.")
    ap.add_argument("plan")
    ap.add_argument("--timings", help="timings.json next to the plan (words, times, duration)")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    a = ap.parse_args(argv)
    try:
        with open(a.plan, encoding="utf-8-sig") as f:
            plan = json.load(f)
        timings = None
        if a.timings:
            with open(a.timings, encoding="utf-8-sig") as f:
                timings = json.load(f)
    except (OSError, ValueError) as e:
        print("engine_plan_lint: cannot read input: %s" % e, file=sys.stderr)
        return 2
    try:
        L = lint(plan, timings)
    except ValueError as e:
        print("engine_plan_lint: cannot check this plan: %s" % e, file=sys.stderr)
        return 2
    ne = sum(1 for x in L.issues if x["level"] == ERROR)
    if a.json:
        print(json.dumps(dict(plan=a.plan, timings=bool(timings), beats=L.summary, signs=L.signs_summary, issues=L.issues, errors=ne,
                              warnings=len(L.issues) - ne), indent=2))
    else:
        print(render_text(L, a.plan))
    return 1 if ne else 0


if __name__ == "__main__":
    sys.exit(main())
