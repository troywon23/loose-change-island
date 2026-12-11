"""engine_sound_report.py: says in words what a viewer HEARS in a Town Story Engine clip, for checkers who cannot hear.

    python3 -m studio.engine_sound_report <clip folder> [--sfx F] [--amb F] [--timings F] [--plan F] [--audio F]
                                          [--max-repeats 3] [--justify NAME=REASON ...] [--json]

Why it exists. The owner of a first clip had to find two faults alone: a "ding" under every floating sign (70 dings in
157 seconds) and a person who sat down again at the start of each of eleven beats. Seven checkers had passed 332
still frames, and a still frame has no sound and no motion. This tool turns the sound into numbers and words that a
checker can read, and a planner can run the plan part BEFORE rendering.

A clip folder may hold sfx.json (a list of [seconds, name, gain]), amb.json (ambience beds [from, to, name, db]),
timings.json, plan.json and audio/final_audio.wav (or audio/mix.wav). Every one is optional. The report says which
were found and which parts it had to skip. A file named on the command line that cannot be read stops the run
(exit code 2); a missing file that was only looked for in the folder is just reported as skipped.

The report
  1  totals: sound events, clip length, events a minute
  2  per sound family, most frequent first: count, first and last time, shortest and median gap, gain range.
     Names that differ only by a trailing number (whoosh_1, whoosh) are one family, and every step_<surface> is
     the family "steps". The exact names are listed under each family.
  3  per beat (needs plan and timings): the sounds inside each beat; silent beats in one line of numbers
  4  predicted from the plan alone: every sign plays the default "ding" unless it carries its own "sfx" name
     (the engine's bounce/tools/plan_story.py, signs loop, line 804: name=sg.get("sfx", "ding"), gain 0.5), and
     every explicit "sfx" verb (plan_story.py line 487) and every beat-level "sfx" list (line 848) is listed.
     The engine's automatic foley (steps, whooshes, thuds, impacts) is NOT predicted: it only shows up in
     sfx.json after a render, so a plan-only run cannot see it.
  5  flags. "repeat": a family that plays more than --max-repeats times. "ding-on-every-sign": more than
     --max-repeats predicted dings in the plan (the default ding, or a sign that names "ding" itself).
     "sign-sfx-repeat": more than --max-repeats signs that all name the same other sound. Audio faults are flags
     too: audio-unreadable, audio-cuts-last-word, first-word-before-0 (justify them by those names).
     A family is cleared by its family name, or when every exact name in it has a reason. Each flag means "justify or silence". Give a reason
     with --justify steps="one per visible foot contact" (the name is a family, an exact sound name, or
     ding-on-every-sign); the reason is printed next to the flag. Exit code 1 when any flag has no reason.
  6  ambience beds: name, from, to, level
  7  audio measures (needs ffmpeg and an audio file): length, silence at the head and the tail, integrated loudness
     and true peak, and with timings: is the audio at least 0.2 s longer than the end of the last spoken word
     (otherwise the last word is cut off), and does the first word start at or after 0.

HOW FAR IT CAN BE TRUSTED
  It reads the engine's lists, it does not hear anything. It says WHEN a named sound is placed, not how loud it
  sounds against the voice or whether the sample suits the picture. The per-beat table uses the same word
  timing walk as engine_plan_lint (time_beats). The silence limit is -50 dB, so a very quiet room tone counts as
  silence. Loudness is ffmpeg's loudnorm measure of the whole file. The plan prediction knows only the plan's own
  sign and sfx fields. Exit code: 0 no unjustified flag, 1 an unjustified flag, 2 a file cannot be read or is
  not shaped right (a malformed sfx, plan or timings file stops the run rather than being half-read), or neither
  sfx.json nor plan.json exists (a wrong folder must not pass). Each sound goes into exactly one beat; sounds
  before the first beat go to beat 0.

PRIVACY. Nothing here prints a beat's spoken text, a caption word or a sign's text. Only beat numbers (from 0, like
the engine), times, sound names, character ids and counts are printed.

Only the standard library is used; ffmpeg and ffprobe are called by argument list, and when ffmpeg is not on the
path the audio part prints "skipped: ffmpeg not found". It runs unchanged on Windows and Linux.
"""
import argparse, bisect, json, math, os, re, shutil, statistics, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio.engine_plan_lint import time_beats   # noqa: E402

DEFAULT_SIGN_SFX = "ding"       # plan_story.py line 804
DEFAULT_SIGN_GAIN = 0.5
DING_FLAG = "ding-on-every-sign"
TAIL_MARGIN = 0.2               # the audio must outlast the last spoken word by this many seconds
SILENCE_DB = -50.0
SILENCE_MIN = 0.05


class ReadError(Exception):
    pass


# ------------------------------------------------------------------ reading
def _read_json(path):
    try:
        with open(path, encoding="utf-8-sig") as f:      # a Windows editor may add a byte-order mark
            return json.load(f)
    except (OSError, ValueError) as e:
        raise ReadError("cannot read %s: %s" % (os.path.basename(path), e.__class__.__name__))


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def check_plan(pl):
    """Stops with a clear message when plan.json is not shaped like a plan; non-dict beats become empty beats."""
    if not isinstance(pl, dict) or not isinstance(pl.get("beats"), list):
        raise ReadError("plan.json is not a plan: it needs a list called beats")
    for b in pl["beats"]:
        if isinstance(b, dict) and not isinstance(b.get("text", ""), str):
            b["text"] = ""
    pl["beats"] = [b if isinstance(b, dict) else {} for b in pl["beats"]]
    return pl


def check_timings(t):
    ok = (isinstance(t, dict) and isinstance(t.get("words"), list) and isinstance(t.get("times"), list)
          and _num(t.get("duration")) and len(t["words"]) == len(t["times"])
          and all(isinstance(x, (list, tuple)) and len(x) >= 2 and _num(x[0]) and _num(x[1]) for x in t["times"]))
    if not ok:
        raise ReadError("timings.json is not word timings: it needs words, times (a pair per word) and duration")
    return t


def parse_events(raw):
    """-> (events [dict(t, name, gain)], number of entries that could not be read)."""
    ev, bad = [], 0
    for e in raw if isinstance(raw, list) else []:
        if isinstance(e, dict):
            e = [e.get("t", e.get("time")), e.get("name"), e.get("gain")]
        if isinstance(e, (list, tuple)) and len(e) >= 2 and _num(e[0]) and isinstance(e[1], str) and e[1]:
            g = e[2] if len(e) > 2 and _num(e[2]) else None
            ev.append(dict(t=float(e[0]), name=e[1], gain=g))
        else:
            bad += 1
    if not isinstance(raw, list):
        bad += 1
    ev.sort(key=lambda x: x["t"])
    return ev, bad


def family_of(name):
    if name.startswith("step_") or name == "step":
        return "steps"
    return re.sub(r"[_-]?\d+$", "", name) or name


def _median(xs):
    return statistics.median(xs) if xs else None


def _r(v, n=3):
    return None if v is None else round(v, n)


# ------------------------------------------------------------------ parts of the report
def families(events):
    by = {}
    for e in events:
        by.setdefault(family_of(e["name"]), []).append(e)
    out = []
    for fam, es in by.items():
        ts = [e["t"] for e in es]
        gaps = [b - a for a, b in zip(ts, ts[1:])]
        gains = [e["gain"] for e in es if e["gain"] is not None]
        names = {}
        for e in es:
            names[e["name"]] = names.get(e["name"], 0) + 1
        out.append(dict(family=fam, count=len(es), first=_r(ts[0]), last=_r(ts[-1]),
                        min_gap=_r(min(gaps)) if gaps else None, median_gap=_r(_median(gaps)),
                        gain_min=_r(min(gains)) if gains else None, gain_max=_r(max(gains)) if gains else None,
                        names=sorted(names.items(), key=lambda kv: (-kv[1], kv[0]))))
    out.sort(key=lambda f: (-f["count"], f["family"]))
    return out


def per_beat(events, beats, timings):
    """Each sound goes to exactly one beat: the last beat that has started. A beat without words starts where the
    one before it started, and starts never go backwards. Sounds before the first beat go to beat 0, after the end
    to the last beat."""
    tb, dur, _ = time_beats(beats, timings)
    starts, cur = [], 0.0
    for i, b in enumerate(tb):
        if i and b["wt"]:
            cur = max(cur, b["t0"])
        starts.append(cur)
    inside = [dict() for _ in tb]
    for e in events:
        if tb:
            k = max(0, bisect.bisect_right(starts, e["t"]) - 1)
            while k and starts[k - 1] == starts[k]:     # a beat without words has no time of its own
                k -= 1
            inside[k][e["name"]] = inside[k].get(e["name"], 0) + 1
    rows = []
    for i in range(len(tb)):
        end = starts[i + 1] if i + 1 < len(tb) else max(dur, starts[i])
        rows.append(dict(beat=i, start=_r(starts[i]), end=_r(end), total=sum(inside[i].values()),
                         sounds=sorted(inside[i].items(), key=lambda kv: (-kv[1], kv[0]))))
    return rows


def _list(v):
    return v if isinstance(v, list) else []


def predict(plan):
    """What the plan alone says will sound (signs, explicit sfx verbs, beat-level sfx). No automatic foley."""
    signs, verbs, lists, bad_sfx = [], [], [], []
    beats = _list(plan.get("beats")) if isinstance(plan, dict) else []
    for i, b in enumerate(beats):
        if not isinstance(b, dict):
            continue
        for sg in _list(b.get("signs")):
            if not isinstance(sg, dict):
                continue
            own = "sfx" in sg
            if own and not (isinstance(sg["sfx"], str) and sg["sfx"]):
                bad_sfx.append(i)               # the engine would pass this on as a sound name; unknown what it does
            sound = sg["sfx"] if own and isinstance(sg["sfx"], str) and sg["sfx"] else (None if own else DEFAULT_SIGN_SFX)
            show = sg.get("show", 0.0)
            signs.append(dict(beat=i, over=sg.get("over") if isinstance(sg.get("over"), str) else None,
                              show=show if isinstance(show, (str, int, float)) else None,
                              sound=sound, own_sfx=own))
        for d in _list(b.get("do")):
            if isinstance(d, dict) and d.get("do") == "sfx":
                verbs.append(dict(beat=i, name=str(d.get("name")), gain=d.get("gain", 0.8), at=d.get("at", 0.0)))
        for ent in _list(b.get("sfx")):
            if isinstance(ent, (list, tuple)) and ent:
                lists.append(dict(beat=i, name=str(ent[0]), at=ent[1] if len(ent) > 1 else 0.0,
                                  gain=ent[2] if len(ent) > 2 else None))
    default = [s for s in signs if not s["own_sfx"]]
    own, ding_beats = {}, {}
    for s in signs:
        if s["own_sfx"] and s["sound"]:
            own[s["sound"]] = own.get(s["sound"], 0) + 1
        if s["sound"] == DEFAULT_SIGN_SFX:          # the default, or a sign that names "ding" itself: both ding
            ding_beats[s["beat"]] = ding_beats.get(s["beat"], 0) + 1
    by_sound = {}
    for s in signs:
        if s["sound"]:
            by_sound[s["sound"]] = by_sound.get(s["sound"], 0) + 1
    return dict(beats=len(beats), signs=len(signs), default_dings=len(default), own_sfx_signs=len(signs) - len(default),
                total_dings=sum(ding_beats.values()), sign_sounds=sorted(by_sound.items(), key=lambda kv: (-kv[1], kv[0])),
                own_sfx_names=sorted(own.items(), key=lambda kv: (-kv[1], kv[0])), bad_sign_sfx_beats=sorted(set(bad_sfx)),
                ding_beats=sorted(ding_beats), ding_per_beat=sorted(ding_beats.items()),
                sign_list=signs, sfx_verbs=verbs, beat_sfx=lists,
                note="Automatic foley (steps, whooshes, thuds, impacts) is not predicted: it only appears in "
                     "sfx.json after a render.")


SIGN_REPEAT = "sign-sfx-repeat"
AUDIO_UNREADABLE = "audio-unreadable"
AUDIO_SHORT = "audio-cuts-last-word"
AUDIO_EARLY = "first-word-before-0"


def make_flags(fams, pred, max_repeats, justify, used=None, audio=None):
    flags = []
    used = used if used is not None else set()

    def reason(*keys):
        for k in keys:
            if k in justify:
                used.add(k)
                return justify[k]
        return None
    for f in fams:
        if f["count"] > max_repeats:
            names = [n for n, _ in f["names"]]
            r = reason(f["family"])
            if r is None and all(n in justify for n in names):      # every exact name needs its own reason
                used.update(names)
                r = "; ".join(justify[n] for n in names)
            flags.append(dict(flag="repeat", subject=f["family"], count=f["count"], limit=max_repeats,
                              justified=r is not None, reason=r))
    if pred and pred["total_dings"] > max_repeats:
        r = reason(DING_FLAG, DEFAULT_SIGN_SFX)
        flags.append(dict(flag=DING_FLAG, subject=DEFAULT_SIGN_SFX, count=pred["total_dings"], limit=max_repeats,
                          justified=r is not None, reason=r))
    if pred:
        for name, n in pred["sign_sounds"]:
            if name != DEFAULT_SIGN_SFX and n > max_repeats:      # the same fault with another sound
                r = reason(SIGN_REPEAT + ":" + name, name)
                flags.append(dict(flag=SIGN_REPEAT, subject=name, count=n, limit=max_repeats,
                                  justified=r is not None, reason=r))
    if audio:                      # faults in the sound file itself
        bad = []
        if audio.get("unreadable"):
            bad.append((AUDIO_UNREADABLE, "audio file"))
        if audio.get("covers_last_word") is False:
            bad.append((AUDIO_SHORT, "last word"))
        if audio.get("first_word_at_or_after_0") is False:
            bad.append((AUDIO_EARLY, "first word"))
        for flag, subj in bad:
            r = reason(flag)
            flags.append(dict(flag=flag, subject=subj, count=1, limit=0, justified=r is not None, reason=r))
    return flags


# ------------------------------------------------------------------ audio
def _run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
                          encoding="utf8", errors="replace", timeout=600)


def _fin(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return round(v, 2) if math.isfinite(v) else None


def audio_measures(path, timings):
    ff = shutil.which("ffmpeg")
    if not ff:
        return dict(skipped="skipped: ffmpeg not found")
    out = dict(file=os.path.basename(path))
    path = os.path.abspath(path)          # a name starting with "-" must not be read as an option
    try:
        length = None
        fp = shutil.which("ffprobe")
        if fp:
            p = _run([fp, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path])
            length = _fin(p.stdout.strip().splitlines()[0]) if p.stdout.strip() else None
        s = _run([ff, "-hide_banner", "-nostats", "-i", path, "-af",
                  "silencedetect=noise=%gdB:d=%g" % (SILENCE_DB, SILENCE_MIN), "-f", "null", "-"])
        if s.returncode != 0:
            return dict(file=out["file"], unreadable=True)
        if length is None:
            m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", s.stderr)
            if m:
                length = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.e+-]+)", s.stderr)]
        ends = [float(x) for x in re.findall(r"silence_end:\s*(-?[\d.e+-]+)", s.stderr)]
        head = tail = 0.0
        if starts and starts[0] <= 0.02:
            head = ends[0] if ends else (length or 0.0)
        if starts and length is not None and (len(ends) < len(starts) or ends[-1] >= length - 0.03):
            tail = max(0.0, length - starts[-1])
        l = _run([ff, "-hide_banner", "-nostats", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"])
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", l.stderr, re.S)
        lufs = tp = None
        if m:
            try:
                j = json.loads(m.group(0))
                lufs, tp = _fin(j.get("input_i")), _fin(j.get("input_tp"))
            except ValueError:
                pass
        out.update(length=_r(length, 2), silence_head=_r(head, 2), silence_tail=_r(tail, 2),
                   silence_limit_db=SILENCE_DB, loudness_lufs=lufs, true_peak_dbtp=tp)
    except (OSError, subprocess.SubprocessError) as e:
        return dict(skipped="skipped: ffmpeg failed (%s)" % e.__class__.__name__)
    if timings and out.get("length") is not None:
        ts = timings.get("times") or []
        if ts:
            last_end = max(t[1] for t in ts if isinstance(t, (list, tuple)) and len(t) > 1)
            out["last_word_end"] = _r(last_end, 2)
            out["covers_last_word"] = out["length"] >= last_end + TAIL_MARGIN - 0.005   # 0.005: both are rounded
            out["first_word_start"] = _r(min(t[0] for t in ts if isinstance(t, (list, tuple)) and t), 2)
            out["first_word_at_or_after_0"] = out["first_word_start"] >= 0
    return out


# ------------------------------------------------------------------ the whole report
def _find(folder, explicit, *rel):
    if explicit:
        if not os.path.isfile(explicit):
            raise ReadError("file not found: %s" % os.path.basename(explicit))
        return explicit
    for r in rel:
        p = os.path.join(folder, *r.split("/"))
        if os.path.isfile(p):
            return p
    return None


def build(folder, sfx=None, amb=None, timings=None, plan=None, audio=None, max_repeats=3, justify=None):
    justify = justify or {}
    if folder and not os.path.isdir(folder):
        raise ReadError("clip folder not found: %s" % os.path.basename(folder))
    paths = dict(sfx=_find(folder, sfx, "sfx.json"), amb=_find(folder, amb, "amb.json"),
                 timings=_find(folder, timings, "timings.json"), plan=_find(folder, plan, "plan.json"),
                 audio=_find(folder, audio, "audio/final_audio.wav", "audio/mix.wav"))
    found = {k: (os.path.basename(v) if v else None) for k, v in paths.items()}
    skipped = []
    rep = dict(found=found, skipped=skipped, max_repeats=max_repeats)
    if not paths["sfx"] and not paths["plan"]:
        raise ReadError("nothing to check: neither sfx.json nor plan.json was found")
    tim = check_timings(_read_json(paths["timings"])) if paths["timings"] else None
    pl = check_plan(_read_json(paths["plan"])) if paths["plan"] else None
    events, bad = [], 0
    if paths["sfx"]:
        events, bad = parse_events(_read_json(paths["sfx"]))
        if bad:       # a list with dropped sounds would under-count and could pass a clip it should stop
            raise ReadError("sfx.json: %d entries are not [seconds, name, gain] (or it is not a list)" % bad)
    else:
        skipped.append("sfx.json not found: no per-family or per-beat sound counts")
    length, src = None, None
    if tim is not None:
        length, src = float(tim["duration"]), "timings.json"
    elif events:
        length, src = events[-1]["t"], "last sound time (no timings.json)"
    rep["totals"] = dict(events=len(events), unreadable_entries=bad, clip_seconds=_r(length, 2), length_from=src,
                         events_per_minute=_r(len(events) / (length / 60.0), 1) if length else None)
    fams = families(events)
    rep["families"] = fams
    if pl is not None and tim is not None and paths["sfx"]:
        rep["per_beat"] = per_beat(events, pl.get("beats", []), tim)
    else:
        rep["per_beat"] = None
        if paths["sfx"]:
            skipped.append("per-beat table skipped: needs both plan.json and timings.json")
    pred = None
    if pl:
        pred = predict(pl)
    else:
        skipped.append("plan prediction skipped: plan.json not found")
    rep["plan_prediction"] = pred
    ambs = []
    if paths["amb"]:
        raw_amb = _read_json(paths["amb"])
        for a in raw_amb if isinstance(raw_amb, list) else []:
            if isinstance(a, (list, tuple)) and len(a) >= 3:
                ambs.append(dict(name=str(a[2]), start=a[0], end=a[1], level_db=a[3] if len(a) > 3 else None))
    else:
        skipped.append("amb.json not found: ambience beds not listed")
    rep["ambience"] = ambs
    if paths["audio"]:
        rep["audio"] = audio_measures(paths["audio"], tim)
        if not tim:
            skipped.append("speech coverage checks skipped: timings.json not found")
    else:
        rep["audio"] = None
        skipped.append("audio measures skipped: no audio file found")
    used = set()
    rep["flags"] = make_flags(fams, pred, max_repeats, justify, used, rep["audio"])
    rep["unused_justifications"] = sorted(set(justify) - used)
    rep["checked"] = [k for k, ok in (("sfx list", paths["sfx"]), ("plan signs", pl is not None),
                                      ("audio file", rep["audio"] is not None and "skipped" not in rep["audio"]
                                       and not rep["audio"].get("unreadable"))) if ok]
    return rep


def _gaps(v):
    return "-" if v is None else "%.2fs" % v


def _flag_line(g):
    what = {"repeat": "family %s plays %d times" % (g["subject"], g["count"]),
            DING_FLAG: "%d signs will ding" % g["count"],
            SIGN_REPEAT: "%d signs will play %s" % (g["count"], g["subject"]),
            AUDIO_UNREADABLE: "ffmpeg could not read the audio file",
            AUDIO_SHORT: "the audio ends before the last spoken word plus %.1fs" % TAIL_MARGIN,
            AUDIO_EARLY: "the first word starts before 0"}[g["flag"]]
    return "%s: %s  -> %s" % (g["flag"], what, "justified: " + g["reason"] if g["justified"] else "NOT JUSTIFIED")


def format_text(r):
    L = []
    f = r["found"]
    L.append("SOUND REPORT  (nothing here is heard, only counted from the lists)")
    L.append("found:   " + ", ".join("%s=%s" % (k, v or "-") for k, v in f.items()))
    bad = [g for g in r["flags"] if not g["justified"]]
    L.append("RESULT:  %s   (looked at: %s)" % (
        "%d flag(s) without a reason: justify or silence" % len(bad) if bad else "no unjustified flags",
        ", ".join(r["checked"]) or "nothing"))
    for g in bad:
        L.append("   FLAG " + _flag_line(g))
    for s in r["skipped"]:
        L.append("skipped: " + s)
    t = r["totals"]
    L.append("")
    L.append("1. TOTALS")
    L.append("   sound events: %d   clip length: %s   events a minute: %s" % (
        t["events"], "%.1fs (%s)" % (t["clip_seconds"], t["length_from"]) if t["clip_seconds"] is not None else "unknown",
        t["events_per_minute"] if t["events_per_minute"] is not None else "unknown"))
    if t["unreadable_entries"]:
        L.append("   %d entries in sfx.json could not be read" % t["unreadable_entries"])
    L.append("")
    L.append("2. SOUND FAMILIES (most frequent first)")
    if not r["families"]:
        L.append("   none")
    for x in r["families"]:
        gain = "-" if x["gain_min"] is None else ("%.2f" % x["gain_min"] if x["gain_min"] == x["gain_max"]
                                                   else "%.2f to %.2f" % (x["gain_min"], x["gain_max"]))
        L.append("   %-14s x%-3d first %.2fs  last %.2fs  shortest gap %s  median gap %s  gain %s" % (
            x["family"], x["count"], x["first"], x["last"], _gaps(x["min_gap"]), _gaps(x["median_gap"]), gain))
        L.append("      names: " + ", ".join("%s x%d" % kv for kv in x["names"]))
    L.append("")
    L.append("3. PER BEAT (beats count from 0)")
    if r["per_beat"] is None:
        L.append("   skipped (needs sfx.json, plan.json and timings.json)")
    else:
        quiet = [b["beat"] for b in r["per_beat"] if not b["total"]]
        for b in r["per_beat"]:
            if b["total"]:
                L.append("   beat %d  from %.2fs  %d sounds: %s" % (
                    b["beat"], b["start"], b["total"], ", ".join("%s x%d" % kv for kv in b["sounds"])))
        L.append("   beats with no sound: " + (", ".join(map(str, quiet)) if quiet else "none"))
    L.append("")
    L.append("4. PREDICTED FROM THE PLAN ALONE")
    p = r["plan_prediction"]
    if p is None:
        L.append("   skipped (needs plan.json)")
    else:
        L.append("   signs: %d   will play the default %s: %d   carry their own sfx: %d   dings in all: %d" % (
            p["signs"], DEFAULT_SIGN_SFX, p["default_dings"], p["own_sfx_signs"], p["total_dings"]))
        if p["bad_sign_sfx_beats"]:
            L.append("   a sign's sfx is empty or not a name (what the engine does then is not known), beats: " +
                     ", ".join(map(str, p["bad_sign_sfx_beats"])))
        if p["own_sfx_names"]:
            L.append("   own sign sounds: " + ", ".join("%s x%d" % kv for kv in p["own_sfx_names"]))
        L.append("   beats that will ding: " + (", ".join(
            str(b) if n == 1 else "%d(x%d)" % (b, n) for b, n in p["ding_per_beat"]) or "none"))
        L.append("   explicit sfx verbs: %d" % len(p["sfx_verbs"]))
        for v in p["sfx_verbs"]:
            L.append("      beat %d  %s  gain %s  at %s" % (v["beat"], v["name"], v["gain"], v["at"]))
        L.append("   beat-level sfx entries: %d" % len(p["beat_sfx"]))
        for v in p["beat_sfx"]:
            L.append("      beat %d  %s  gain %s  at %s" % (v["beat"], v["name"], v["gain"], v["at"]))
        L.append("   " + p["note"])
    L.append("")
    L.append("5. FLAGS (each one: justify or silence; limit %d)" % r["max_repeats"])
    if not r["flags"]:
        L.append("   none")
    for g in r["flags"]:
        L.append("   " + _flag_line(g))
    for k in r["unused_justifications"]:
        L.append("   note: --justify %s matches no flag" % k)
    L.append("")
    L.append("6. AMBIENCE BEDS")
    if not r["ambience"]:
        L.append("   none listed")
    for a in r["ambience"]:
        L.append("   %s  from %s  to %s  level %s dB" % (a["name"], a["start"], a["end"], a["level_db"]))
    L.append("")
    L.append("7. AUDIO")
    a = r["audio"]
    if a is None:
        L.append("   skipped (no audio file)")
    elif "skipped" in a:
        L.append("   " + a["skipped"])
    elif a.get("unreadable"):
        L.append("   file: %s   UNREADABLE: ffmpeg could not read it" % a["file"])
    else:
        L.append("   file: %s   length: %ss" % (a["file"], a["length"]))
        L.append("   silence at the head: %ss   at the tail: %ss   (below %g dB)" % (
            a["silence_head"], a["silence_tail"], a["silence_limit_db"]))
        L.append("   integrated loudness: %s LUFS   true peak: %s dBTP" % (a["loudness_lufs"], a["true_peak_dbtp"]))
        if "covers_last_word" in a:
            L.append("   last spoken word ends %ss: audio %s (needs +%.1fs)" % (
                a["last_word_end"], "long enough" if a["covers_last_word"] else "TOO SHORT, last word cut off",
                TAIL_MARGIN))
            L.append("   first word starts %ss: %s" % (a["first_word_start"],
                                                       "ok" if a["first_word_at_or_after_0"] else "BEFORE 0"))
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m studio.engine_sound_report",
                                 description="Say what a viewer hears in an engine clip, in text.")
    ap.add_argument("folder", help="clip folder (sfx.json, amb.json, timings.json, plan.json, audio/)")
    for k in ("sfx", "amb", "timings", "plan", "audio"):
        ap.add_argument("--" + k, default=None, help="path to the %s file (default: found in the folder)" % k)
    ap.add_argument("--max-repeats", type=int, default=3, help="a family may play this many times (default 3)")
    ap.add_argument("--justify", action="append", default=[], metavar="NAME=REASON",
                    help="a reason for a flagged family, sound name or ding-on-every-sign (repeatable)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    a = ap.parse_args(argv)
    just = {}
    for j in a.justify:
        if "=" not in j or not j.split("=", 1)[0].strip() or not j.split("=", 1)[1].strip():
            ap.error("--justify needs NAME=REASON, got a malformed value")
        k, v = j.split("=", 1)
        just[k.strip()] = v.strip()
    try:
        rep = build(a.folder, a.sfx, a.amb, a.timings, a.plan, a.audio, a.max_repeats, just)
    except ReadError as e:
        print("engine_sound_report: %s" % e, file=sys.stderr)
        return 2
    text = json.dumps(rep, indent=1) if a.json else format_text(rep)
    enc = getattr(sys.stdout, "encoding", None) or "utf8"
    sys.stdout.write(text.encode(enc, "replace").decode(enc, "replace") + "\n")   # odd sound names must not crash a Windows console
    return 1 if any(not g["justified"] for g in rep["flags"]) else 0


if __name__ == "__main__":
    sys.exit(main())
