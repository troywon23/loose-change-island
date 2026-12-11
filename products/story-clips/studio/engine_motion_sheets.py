"""engine_motion_sheets.py: makes MOTION visible to a checker who can only open still pictures. Owner: integration.

    python3 -m studio.engine_motion_sheets <frames folder or video file> --out <folder>
        [--plan plan.json --timings timings.json | --beats-json starts.json] [--fps 24] [--n 12] [--every 1.0] [--json]

Why it exists. A still frame has no motion. Two faults got past seven checkers who looked at 332 stills: a person who sits
down again at the start of every beat (the engine replays the whole sit-down each time), and a pile of hard cuts nobody
looked at side by side. This tool lays the motion out as pictures a person (or an AI that can open images) can read.

What it writes into --out (JPEG; labels use PIL's built-in font and carry only beat number, time in seconds and frame number):
  beat_starts_01.jpg ...  one row per beat: the first --n frames of that beat, left to right, small tiles (135 x 240),
                          eight rows to a sheet. A replayed move shows as the same body movement at the left of every row.
  cuts_01.jpg ...         for every cut: the last frame before it beside the first frame after it. Green label: the cut falls
                          on a beat start (within one frame). Orange: it falls inside a beat. Five pairs to a row.
  phone_01.jpg ...        one frame every --every seconds at phone size, with translucent boxes over the rough places where
                          YouTube Shorts puts its own buttons and text. The sheet says "rough guide".
And it prints (and, with --json, returns) a motion table, one line per beat, ranked by "burst".

How the numbers are made (all on a 135 x 240 grey copy of each frame, caption band masked as engine_frame_qc does):
  change   mean absolute difference between two neighbouring frames, 0..1.
  cut      a change of 0.09 or more. On the demo clip (304 frames) the nine real cuts scored 0.099 to 0.333 and the busiest
           ordinary movement scored 0.073, so 0.09 sits in the gap. The difference across a cut is left out of every
           motion number below.
  start    mean change over the first 8 frames after the beat's first frame.
  rest     median change over the rest of the beat.
  burst    start / max(rest, 0.01). A beat is flagged "busy start: look at this strip first" when burst is 2.5 or more AND
           start is 0.02 or more (the second test stops a still clip from flagging on noise). Beats with fewer than 4 frames
           of "rest" are not scored. The tool also says how many flagged beats come in runs of two or more in a row: a run
           of busy starts is the signature of a replayed move.
  beat starts come from --beats-json (a list of start seconds, or of objects with "t0" or "start"; or {"beats": [...]}),
           or from --plan plus --timings through engine_plan_lint.time_beats. Only the times are used: no spoken text, caption
           word or sign text is ever printed or drawn. With no beat times the tool uses the cuts as segment starts and says so.

HOW FAR THIS CAN BE TRUSTED. It is an aid for a person looking, not a judge. A real action at the start of a beat (a person
walking in, a door opening) also reads as a burst; a camera move reads as motion; a cut that is soft (a fade) is not found.
The cut and burst thresholds were tuned on ONE demo clip (304 frames, one art style) and may need changing on others. Look at
the beat_starts strips of the top-ranked beats and decide for yourself. A quiet strip does not prove nothing replays.
The phone boxes are ROUGH: the bottom fifth, a right-edge column 15 percent wide from 45 to 80 percent of the height, and the
top 8 percent. These numbers are approximate guesses and must be checked against a real Short before anyone relies on them.

Exit code 0 unless the input cannot be read or an option is out of range (then 2). Standard library, numpy and Pillow only; ffmpeg only through
subprocess (an argument list), and a clean "skipped: ffmpeg not found" when it is missing. Runs the same on Windows and Linux.
"""
import argparse, json, os, re, shutil, sys
import numpy as np
from PIL import Image, ImageDraw

try:
    from studio import engine_frame_qc as Q
    from studio import engine_plan_lint as P
except ImportError:                                   # run as a plain script from the studio folder
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from studio import engine_frame_qc as Q
    from studio import engine_plan_lint as P

CUT_MIN = 0.09                  # change that counts as a cut (demo: real cuts 0.099-0.333, busiest movement 0.073)
START_FRAMES = 8
MIN_REST = 4                    # frames of "rest" a beat needs to be scored
REST_FLOOR = 0.01               # burst = start / max(rest, this)   (demo median change 0.012)
BURST_MIN = 2.5                 # flag when burst is at least this ...
START_MIN = 0.02                # ... and start is at least this
BOUNDARY_SLACK = 1              # frames: a cut this close to a beat start counts as "on the boundary"

BG = (28, 34, 52); FG = (255, 248, 234); GOOD = (130, 220, 150); WARN = (255, 190, 90); BAD = (255, 120, 110)
PHONE_BOXES = [("bottom", (0.0, 0.80, 1.0, 1.0)), ("right", (0.85, 0.45, 1.0, 0.80)), ("top", (0.0, 0.0, 1.0, 0.08))]


# ------------------------------------------------------------------ motion
def frame_changes(smalls):
    """-> float array, one value per neighbouring pair: change[i] is between frame i and frame i+1 (0-based)."""
    g = [a.mean(2) for a in smalls]
    if not g: return np.zeros(0)
    h = g[0].shape[0]
    keep = np.ones(g[0].shape, bool)
    keep[int(Q.CAPTION_BAND[0] * h):int(Q.CAPTION_BAND[1] * h)] = False
    return np.array([float(np.abs(g[i + 1] - g[i])[keep].mean()) for i in range(len(g) - 1)])


def find_cuts(changes, threshold=CUT_MIN):
    """-> 0-based index of the first frame after each cut."""
    return [i + 1 for i, c in enumerate(changes) if c >= threshold]


def beat_ranges(starts_s, fps, n_frames):
    """Start seconds -> (ranges, skipped).
    ranges: list of (first, end, number): 0-based frame range, end exclusive, and the beat's own 1-based number in the list
    given (so a skipped beat never renumbers the ones after it). skipped: list of (number, why) for beats that cannot be
    looked at: a start at or before the previous beat's start (a silent beat, or times out of order), or after the last frame."""
    firsts, skipped = [], []
    for i, t in enumerate(starts_s, 1):
        f = max(int(round(t * fps)), 0)
        if f >= n_frames: skipped.append((i, "starts after the last frame")); continue
        if firsts and f <= firsts[-1][1]: skipped.append((i, "starts at or before the previous beat")); continue
        firsts.append((i, f))
    return [(f, firsts[k + 1][1] if k + 1 < len(firsts) else n_frames, no) for k, (no, f) in enumerate(firsts)], skipped


def motion_table(changes, cuts, ranges, fps):
    """One dict per beat range: start, rest, burst (None when not scored), flagged."""
    is_cut = np.zeros(len(changes), bool)
    for c in cuts:
        if 0 <= c - 1 < len(changes): is_cut[c - 1] = True
    rows = []
    for s, e, no in ranges:
        idx = [i for i in range(s, min(e - 1, len(changes))) if not is_cut[i]]      # pairs inside the beat
        st = [i for i in idx if i < s + START_FRAMES]
        rs = [i for i in idx if i >= s + START_FRAMES]
        row = {"beat": no, "first_frame": s + 1, "last_frame": e, "start_s": round(s / fps, 2), "frames": e - s,
               "start": None, "rest": None, "burst": None, "flagged": False}
        if st: row["start"] = round(float(np.mean(changes[st])), 4)
        if len(rs) >= MIN_REST and st:
            row["rest"] = round(float(np.median(changes[rs])), 4)
            row["burst"] = round(row["start"] / max(row["rest"], REST_FLOOR), 2)
            row["flagged"] = row["burst"] >= BURST_MIN and row["start"] >= START_MIN
        rows.append(row)
    return rows


def run_summary(rows):
    """-> (flagged count, flagged beats that sit in runs of 2+ consecutive beats, list of runs as (first, last) beat numbers)."""
    flag = [r["flagged"] for r in rows]; runs = []; i = 0
    while i < len(flag):
        if not flag[i]: i += 1; continue
        j = i
        while j + 1 < len(flag) and flag[j + 1] and rows[j + 1]["beat"] == rows[j]["beat"] + 1: j += 1
        if j > i: runs.append((rows[i]["beat"], rows[j]["beat"]))
        i = j + 1
    return sum(flag), sum(b - a + 1 for a, b in runs), runs


# ------------------------------------------------------------------ beat times
class InputError(Exception):
    """A problem with an input file, worded here so that it can never quote the file's own text."""


def read_beat_starts(path):
    try:
        with open(path, encoding="utf-8") as f: d = json.load(f)
        if isinstance(d, dict): d = d.get("beats", [])
        out = []
        for b in d:
            if isinstance(b, dict): b = b.get("t0", b.get("start"))
            if isinstance(b, bool) or not isinstance(b, (int, float)): raise ValueError
            out.append(float(b))
    except Exception as e:            # never echo e: a wrong file (a plan) would put story text in the message
        raise InputError("beats file is not a list of start seconds (%s)" % type(e).__name__)
    if not out: raise InputError("beats file holds no beat start times")
    return out


def plan_beat_starts(plan_path, timings_path):
    try:
        with open(plan_path, encoding="utf-8") as f: plan = json.load(f)
        beats = plan["beats"] if isinstance(plan, dict) else plan
        timings = None
        if timings_path:
            with open(timings_path, encoding="utf-8") as f: timings = json.load(f)
        bt, _, exact = P.time_beats(beats, timings)
        return [b["t0"] for b in bt], exact
    except Exception as e:            # never echo e: it can quote the plan
        raise InputError("plan or timings file could not be used (%s)" % type(e).__name__)


# ------------------------------------------------------------------ drawing
def _tile(img, size):
    return img.convert("RGB").resize(size, Image.LANCZOS)


def _save(im, out_dir, name):
    p = os.path.join(out_dir, name); im.save(p, quality=88); return p


def beat_start_sheets(smalls, ranges, n, out_dir, word, fps, per_sheet=8):
    tw, th, lab, pad, lw = 135, 240, 14, 3, 92
    paths = []
    for si in range(0, len(ranges), per_sheet):
        chunk = ranges[si:si + per_sheet]
        W = lw + n * (tw + pad) + pad; H = len(chunk) * (th + lab + pad) + pad
        im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
        for r, (s, e, no) in enumerate(chunk):
            y = pad + r * (th + lab + pad)
            d.text((4, y + 4), "%s %d" % (word, no), fill=FG)
            d.text((4, y + 18), "%.2f s" % (s / fps), fill=FG)
            d.text((4, y + 32), "frame %d" % (s + 1), fill=FG)
            for k in range(n):
                f = s + k
                if f >= e: break
                x = lw + k * (tw + pad)
                im.paste(Image.fromarray((smalls[f] * 255).astype(np.uint8)).resize((tw, th)), (x, y))
                d.text((x + 2, y + th + 2), "f%d" % (f + 1), fill=FG)
        paths.append(_save(im, out_dir, "beat_starts_%02d.jpg" % (si // per_sheet + 1)))
    return paths


def cut_sheets(source, paths, cuts, ranges, fps, out_dir, per_row=5, rows_per=4):
    tw, th, lab, pad = 162, 288, 30, 4
    starts = {s: no for s, e, no in ranges}
    owner = lambda f: next((no for s, e, no in ranges if s <= f < e), None)
    out = []; per = per_row * rows_per
    for si in range(0, len(cuts), per):
        chunk = cuts[si:si + per]
        pics = Q.grab_frames(source, paths, {n for c in chunk for n in (c, c + 1)})
        nrows = (len(chunk) + per_row - 1) // per_row
        W = per_row * (2 * tw + pad + 14) + 14; H = nrows * (th + lab + pad) + pad
        im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
        for k, c in enumerate(chunk):                     # c: 0-based first frame after the cut; 1-based numbers: c (before), c+1 (after)
            x = 14 + (k % per_row) * (2 * tw + pad + 14); y = pad + (k // per_row) * (th + lab + pad)
            for j, n in enumerate((c, c + 1)):
                if n in pics: im.paste(_tile(pics[n], (tw, th)), (x + j * (tw + pad), y))
            on = next((b for f, b in starts.items() if abs(f - c) <= BOUNDARY_SLACK), None)
            text = "f%d|f%d %.2fs " % (c, c + 1, c / fps) + ("= beat %d start" % on if on else "inside beat %s" % owner(c) if owner(c) else "before the first beat")
            d.text((x, y + th + 3), text, fill=GOOD if on else WARN)
        out.append(_save(im, out_dir, "cuts_%02d.jpg" % (si // per + 1)))
    return out


def phone_sheets(source, paths, n_frames, fps, every, out_dir, per_row=6, rows_per=3):
    tw, th, lab, pad, head = 216, 384, 14, 4, 22
    step = max(1, int(round(every * fps)))
    nums = list(range(1, n_frames + 1, step)); per = per_row * rows_per; out = []
    for si in range(0, len(nums), per):
        chunk = nums[si:si + per]
        pics = Q.grab_frames(source, paths, set(chunk))
        nrows = (len(chunk) + per_row - 1) // per_row
        W = per_row * (tw + pad) + pad; H = head + nrows * (th + lab + pad) + pad
        im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
        d.text((6, 6), "rough guide: red boxes = where Shorts puts its own buttons and text (bottom 20%, right 15% x 45-80%, top 8%); approximate", fill=BAD)
        for k, n in enumerate(chunk):
            x = pad + (k % per_row) * (tw + pad); y = head + (k // per_row) * (th + lab + pad)
            if n in pics:
                t = _tile(pics[n], (tw, th)).convert("RGBA")
                ov = Image.new("RGBA", t.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
                for _, (a, b, c, e) in PHONE_BOXES:
                    od.rectangle([int(a * tw), int(b * th), int(c * tw) - 1, int(e * th) - 1], fill=(255, 40, 40, 90), outline=(255, 40, 40, 200))
                im.paste(Image.alpha_composite(t, ov).convert("RGB"), (x, y))
            d.text((x + 2, y + th + 2), "%.1f s  f%d" % ((n - 1) / fps, n), fill=FG)
        out.append(_save(im, out_dir, "phone_%02d.jpg" % (si // per + 1)))
    return out


# ------------------------------------------------------------------ run
_OURS = re.compile(r"^(beat_starts|cuts|phone)_\d+\.jpg$")


def clear_old_sheets(out_dir):
    """Remove sheets of ours left by an earlier run, so a checker never opens a stale one."""
    for n in os.listdir(out_dir):
        if _OURS.match(n): os.remove(os.path.join(out_dir, n))


def build(source, out_dir, fps=None, n=12, every=1.0, starts=None, exact=None):
    """-> result dict. starts: beat start seconds or None."""
    smalls, size, paths = Q.read_smalls(source)
    if fps is None:
        fps = (Q.video_fps(source) if os.path.isfile(source) else None) or 24.0
    os.makedirs(out_dir, exist_ok=True)
    clear_old_sheets(out_dir)
    nf = len(smalls); changes = frame_changes(smalls); cuts = find_cuts(changes)
    word = "beat"
    if starts is None:
        word = "segment"; starts = [0.0] + [c / fps for c in cuts]
    ranges, skipped = beat_ranges(starts, fps, nf)
    if not ranges: raise InputError("no beat starts inside the clip")
    rows = motion_table(changes, cuts, ranges, fps)
    bs = beat_start_sheets(smalls, ranges, n, out_dir, word, fps)
    cs = cut_sheets(source, paths, cuts, ranges, fps, out_dir) if cuts else []
    ph = phone_sheets(source, paths, nf, fps, every, out_dir)
    nflag, nrun, runs = run_summary(rows)
    return {"source": source, "frames": nf, "fps": fps, "seconds": round(nf / fps, 2), "unit": word,
            "times_exact": exact, "cut_threshold": CUT_MIN, "burst_threshold": BURST_MIN,
            "cuts": [{"frame_before": c, "frame_after": c + 1, "at_s": round(c / fps, 2), "change": round(float(changes[c - 1]), 3),
                      "on_beat_start": any(abs(r[0] - c) <= BOUNDARY_SLACK for r in ranges)} for c in cuts],
            "beats": rows, "skipped_beats": [{"beat": b, "why": w} for b, w in skipped], "flagged": nflag, "flagged_in_runs": nrun, "runs": [list(r) for r in runs],
            "sheets": {"beat_starts": bs, "cuts": cs, "phone": ph}}


SHOW_MIN = 10          # the text table shows every flagged beat, and enough others to make this many rows


def _nums(nums, cap=15):
    nums = list(nums)
    return ", ".join(str(n) for n in nums[:cap]) + (" ... (%d in all)" % len(nums) if len(nums) > cap else "")


def format_text(res, out_dir=None):
    w = res["unit"]; rows = res["beats"]
    L = ["%s: %d frames, %.1f s at %g fps, %d %ss, %d cuts (change >= %.2f)" % (res["source"], res["frames"], res["seconds"], res["fps"], len(rows), w, len(res["cuts"]), res["cut_threshold"])]
    L.append("flagged: %d of %d %ss; %d of them in runs of consecutive %ss%s" % (res["flagged"], len(rows), w, res["flagged_in_runs"], w,
             (" (runs: " + ", ".join("%d-%d" % tuple(r) for r in res["runs"]) + ")") if res["runs"] else ""))
    if w == "segment": L.append("no beat times given: segments are cut to cut, not beats")
    elif res["times_exact"] is False: L.append("beat times are ESTIMATED (no timings file)")
    if res["skipped_beats"]:
        L.append("NOT LOOKED AT: %d %ss have no usable start (%s): %s" % (len(res["skipped_beats"]), w,
                 "a silent beat, times out of order, or past the end of the clip", _nums(x["beat"] for x in res["skipped_beats"])))
    unscored = [r["beat"] for r in rows if r["burst"] is None]
    if unscored: L.append("not scored (too short, under 13 frames): %s %s" % (w + "s", _nums(unscored)))
    ranked = sorted(rows, key=lambda r: (-1 if r["burst"] is None else r["burst"]), reverse=True)
    shown = [r for r in ranked if r["flagged"]]
    shown += [r for r in ranked if not r["flagged"]][:max(0, SHOW_MIN - len(shown))]
    L.append("%-7s %7s %7s %7s %7s %7s  %s" % (w, "at s", "frame", "start", "rest", "burst", ""))
    for r in shown:
        f = lambda v, p: "-" if v is None else ("%." + str(p) + "f") % v
        L.append("%-7d %7.2f %7d %7s %7s %7s  %s" % (r["beat"], r["start_s"], r["first_frame"], f(r["start"], 3), f(r["rest"], 3), f(r["burst"], 1),
                                                    "busy start: look at this strip first" if r["flagged"] else ""))
    if len(rows) > len(shown): L.append("(%d more %ss not shown; all are in --json)" % (len(rows) - len(shown), w))
    L.append("an aid for looking, not a judge: a real action at a start also reads as a burst. Thresholds come from one demo clip.")
    if out_dir: L.append("sheets are in: %s" % out_dir)
    for k, v in res["sheets"].items(): L.append("%s: %s" % (k, ", ".join(os.path.basename(x) for x in v) if v else "none"))
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m studio.engine_motion_sheets", description="Contact sheets and a table that make motion visible in stills.")
    ap.add_argument("source", help="a folder of frame pictures, or a video file")
    ap.add_argument("--out", required=True, help="folder for the sheets (made if missing)")
    ap.add_argument("--plan"); ap.add_argument("--timings"); ap.add_argument("--beats-json", help="list of beat start seconds")
    ap.add_argument("--fps", type=float, default=None); ap.add_argument("--n", type=int, default=12, help="frames per beat strip")
    ap.add_argument("--every", type=float, default=1.0, help="seconds between phone-size frames")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.n < 1: ap.error("--n must be 1 or more")
    if a.every <= 0: ap.error("--every must be more than 0")
    if a.fps is not None and a.fps <= 0: ap.error("--fps must be more than 0")
    if os.path.isfile(a.source) and not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("skipped: ffmpeg not found (needed to read a video file; a folder of frames works without it)"); return 0
    try:
        starts, exact = None, None
        if a.beats_json: starts, exact = read_beat_starts(a.beats_json), True
        elif a.plan: starts, exact = plan_beat_starts(a.plan, a.timings)
        res = build(a.source, a.out, a.fps, a.n, a.every, starts, exact)
    except (Exception, SystemExit) as e:
        # Only wording written in this file, or a bare folder message from the frame reader, is shown. Never repr(e): it can quote a file.
        why = str(e) if isinstance(e, InputError) else (str(e.code) if isinstance(e, SystemExit) else type(e).__name__)
        print("cannot read input: %s" % why, file=sys.stderr); return 2
    print(json.dumps(res, indent=1) if a.json else format_text(res, os.path.abspath(a.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
