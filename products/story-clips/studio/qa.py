"""qa.py: contact sheets and the quality checks on a finished clip. Owner: integration. STUDIO_SPEC.md 6.7 and section 9.

    python3 -m studio.qa out/<id>.mp4 --episode episodes/<id>.json [--draft] [--no-asr]
    python3 -m studio.qa check out/<id>.mp4 --plan build/<id>/plan.json [--draft] [--no-asr]      (the spec's form; same thing)
    python3 -m studio.qa sheets --plan PLAN --stills DIR --out DIR                                 contact sheets from stills (build.py --storyboard)

`check` writes build/<id>/qa/ (and copies the result to out/<id>.qa.json, out/<id>.qa.txt, out/<id>.qa/):
    summary.json, summary.txt     every check: name, value, limit, pass, hard. Exit code 0 when every HARD check passes
    sheet-NN.png                  one frame per shot (taken from the FINAL file at 60% of the shot), caption words under it
    every2s-NN.png                one frame every two seconds
    hook.png                      the frames at 0, 0.5 ... 2.5 s       phone.png: twelve frames at 270x480
    captions.json                 caption change times against word timings, planned and seen in the video
    shots.json                    shot-length statistics

What these checks cannot tell: whether the voice is pleasant, the music good, a face funny. Look at the sheets.
Everything is measured on the file given, never on the renderer's own pictures, except the render report (head sizes, text sizes),
which says where the renderer drew things.
"""
import json, os, re, shutil, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import ROOT, BUILD, OUT, FPS, WIDTH, HEIGHT, SAMPLE_RATE, SAMPLES_PER_FRAME

FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_R = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
HEAD_RANGE = {"ecu": (0.50, 0.62), "cu": (0.33, 0.50), "medium": (0.17, 0.26), "wide": (0.07, 0.13), "ots": (0.26, 0.36)}
GW, GH = 270, 480                                   # analysis size (grey): a quarter of 1080x1920


def font(size, bold=True):
    try: return ImageFont.truetype(FONT_B if bold else FONT_R, size)
    except Exception: return ImageFont.load_default()


# ------------------------------------------------------------------ contact sheets
def fit_text(d, text, f, width):
    """Wrap text to a pixel width -> list of lines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def contact_sheet(cells, header, path, cols=5, rows=2, cw=300, ch=533, label_h=96):
    """cells: list of (image_path_or_None, [label lines]). One PNG. Cells are cw x ch pictures with a label under each."""
    pad, head = 8, 44
    W = cols * (cw + pad) + pad; H = head + rows * (ch + label_h + pad) + pad
    im = Image.new("RGB", (W, H), (28, 34, 52)); d = ImageDraw.Draw(im)
    d.text((pad + 4, 10), header, fill=(255, 248, 234), font=font(22))
    f1, f2 = font(15), font(14, False)
    for i, (src, lab) in enumerate(cells):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad); y = head + r * (ch + label_h + pad)
        if src and os.path.exists(src):
            p = Image.open(src).convert("RGB")
            if p.size != (cw, ch): p = p.resize((cw, ch), Image.LANCZOS)
            im.paste(p, (x, y))
        else: d.rectangle([x, y, x + cw, y + ch], outline=(120, 120, 120))
        ty = y + ch + 4
        for k, line in enumerate(lab):
            for ln in fit_text(d, line, f1 if k == 0 else f2, cw - 4)[:2 if k else 1]:
                d.text((x + 2, ty), ln, fill=(255, 248, 234) if k == 0 else (232, 215, 169), font=f1 if k == 0 else f2); ty += 18
    im.save(path)


def shot_label(sh, caps_by_shot):
    cam = sh["cam"]; mv = cam.get("move") or ""
    words = " / ".join(caps_by_shot.get(sh["index"], []))
    return ["#%d  %s  %.1fs" % (sh["n"], sh["at"], sh["end"] - sh["start"]),
            "%s %s" % (cam["frame"], mv) + ("  [%s]" % sh["set"]["name"] if sh["index"] == 0 or True else ""),
            words]


def caps_by_shot(plan):
    out = {}
    for c in plan["captions"]:
        for sh in plan["shots"]:
            if sh["f0"] <= c["f0"] < sh["f1"]: out.setdefault(sh["index"], []).append(c["text"]); break
    return out


def sheets_from_stills(plan, stills, outdir, per=10):
    os.makedirs(outdir, exist_ok=True)
    for old in os.listdir(outdir):
        if re.match(r"sheet-\d+\.png$", old): os.remove(os.path.join(outdir, old))
    cb = caps_by_shot(plan); shots = plan["shots"]; n_sheets = (len(shots) + per - 1) // per; made = []
    for s in range(n_sheets):
        cells = []
        for sh in shots[s * per:(s + 1) * per]:
            cells.append((os.path.join(stills, "shot-%03d.jpg" % sh["n"]), shot_label(sh, cb)))
        p = os.path.join(outdir, "sheet-%02d.png" % (s + 1))
        contact_sheet(cells, "%s   sheet %d of %d   timing: %s   (stills from the renderer)" % (plan["id"], s + 1, n_sheets, plan.get("timing", "?")), p)
        made.append(p)
    return made


# ------------------------------------------------------------------ measurements
def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(path):
    p = sh(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", path])
    d = json.loads(p.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s["codec_type"] == "video"), {})
    a = next((s for s in d.get("streams", []) if s["codec_type"] == "audio"), {})
    return {"v": v, "a": a, "format": d.get("format", {})}


def grey_frames(path):
    """Every frame of the video as a (n, 480, 270) uint8 array."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", "scale=%d:%d:flags=area,format=gray" % (GW, GH), "-f", "rawvideo", "-"],
                       capture_output=True)
    if p.returncode != 0: raise RuntimeError("ffmpeg could not read %s: %s" % (path, p.stderr.decode()[-300:]))
    a = np.frombuffer(p.stdout, np.uint8)
    return a[: a.size // (GW * GH) * GW * GH].reshape(-1, GH, GW)


def extract_frames(path, frames, outdir, size=(360, 640)):
    """Pull the given frame numbers out of the final file in one pass -> {frame: jpg path}."""
    os.makedirs(outdir, exist_ok=True)
    fr = sorted(set(int(f) for f in frames))
    for old in os.listdir(outdir):
        if old.startswith("f-"): os.remove(os.path.join(outdir, old))
    got = {}
    for i in range(0, len(fr), 120):                      # keeps the filter expression short
        part = fr[i:i + 120]
        expr = "+".join("eq(n\\,%d)" % f for f in part)
        tmp = os.path.join(outdir, "t%03d-%%04d.jpg" % (i // 120))
        r = sh(["ffmpeg", "-v", "error", "-y", "-i", path, "-an", "-vf", "select='%s',scale=%d:%d:flags=lanczos" % (expr, *size), "-vsync", "0", "-q:v", "2", tmp])
        for k, f in enumerate(part):
            q = os.path.join(outdir, "t%03d-%04d.jpg" % (i // 120, k + 1))
            if os.path.exists(q):
                dst = os.path.join(outdir, "f-%05d.jpg" % f); os.replace(q, dst); got[f] = dst
    return got


def loudness_of(path):
    p = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = p.stderr.split("Summary:")[-1]
    g = lambda pat: (lambda m: float(m.group(1)) if m else None)(re.search(pat, s))
    return {"lufs": g(r"I:\s+(-?[\d.]+) LUFS"), "lra": g(r"LRA:\s+([\d.]+) LU"), "true_peak_db": g(r"Peak:\s+(-?[\d.]+) dBFS")}


def tail_level_db(path, seconds=0.15):
    """Highest sample level (dBFS) in the last `seconds` of the audio, and the highest sample of either channel (decoded as float,
    so an AAC overshoot above full scale shows). Decoded as stereo: a mono downmix adds a centred voice up by 3 dB."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SAMPLE_RATE), "-"], capture_output=True)
    x = np.frombuffer(p.stdout, np.float32)
    n = int(seconds * SAMPLE_RATE) * 2
    tail = float(np.max(np.abs(x[-n:]))) if len(x) else 0.0
    return 20 * np.log10(max(tail, 1e-9)), float(np.max(np.abs(x))) if len(x) else 0.0, len(x) // 2


# ------------------------------------------------------------------ the checks
class Report:
    def __init__(self): self.checks = []

    def add(self, name, value, limit, ok, hard=True, note=None):
        c = {"name": name, "value": value, "limit": limit, "pass": bool(ok), "hard": hard}
        if note: c["note"] = note
        self.checks.append(c)
        return ok


def check(final, plan_path, draft=False, asr=True):
    t0 = time.time()
    plan = json.load(open(plan_path, encoding="utf-8")); eid = plan["id"]
    B = os.path.join(BUILD, eid); Q = os.path.join(B, "qa"); os.makedirs(Q, exist_ok=True)
    words = json.load(open(os.path.join(B, "words.json"), encoding="utf-8"))["words"] if os.path.exists(os.path.join(B, "words.json")) else []
    R = Report(); frames_n = plan["frames"]; shots = plan["shots"]
    stage = {}

    # ---- container
    pr = probe(final); v, a = pr["v"], pr["a"]
    exp_w, exp_h = (WIDTH // 2, HEIGHT // 2) if draft else (WIDTH, HEIGHT)
    vdur = float(v.get("duration", 0) or 0); adur = float(a.get("duration", 0) or 0)
    fps = v.get("avg_frame_rate", "")
    nfr = int(v.get("nb_read_frames") or v.get("nb_frames") or 0)
    cont = {"video": v.get("codec_name"), "profile": v.get("profile"), "pix_fmt": v.get("pix_fmt"), "size": "%sx%s" % (v.get("width"), v.get("height")), "fps": fps,
            "frames": nfr, "audio": a.get("codec_name"), "audio_rate": a.get("sample_rate"), "audio_channels": a.get("channels"),
            "video_s": round(vdur, 3), "audio_s": round(adur, 3)}
    ok = (v.get("codec_name") == "h264" and a.get("codec_name") == "aac" and v.get("width") == exp_w and v.get("height") == exp_h and fps == "30/1"
          and nfr == frames_n and abs(vdur - adur) <= 1 / FPS + 1e-3 and vdur <= 179 and v.get("pix_fmt") == "yuv420p")
    R.add("container", cont, "h264+aac, %dx%d, 30 fps, %d frames, audio = video within 1 frame, 179 s at most" % (exp_w, exp_h, frames_n), ok)

    # ---- shots
    lens = [s["end"] - s["start"] for s in shots]
    st = {"count": len(shots), "shortest_s": round(min(lens), 2), "longest_s": round(max(lens), 2), "mean_s": round(float(np.mean(lens)), 2),
          "median_s": round(float(np.median(lens)), 2), "over_3_5s": sum(1 for x in lens if x > 3.5),
          "over_3_5s_list": ["#%d %.1fs" % (s["n"], s["end"] - s["start"]) for s in shots if s["end"] - s["start"] > 3.5]}
    json.dump(st, open(os.path.join(Q, "shots.json"), "w"), indent=1)
    R.add("shot count", st["count"], "60 to 90 for a full episode (demos are shorter)", 60 <= len(shots) <= 90, hard=False)
    R.add("no shot under 0.4 s", st["shortest_s"], ">= 0.4", min(lens) >= 0.4 - 1e-6)
    R.add("median shot length", st["median_s"], "1 to 3 s", 1.0 <= st["median_s"] <= 3.0)
    R.add("shots over 3.5 s", st["over_3_5s"], "0 (warning)", st["over_3_5s"] == 0, hard=False, note=", ".join(st["over_3_5s_list"]) or None)
    fr = plan["stats"]["framing"]; close = (fr.get("ecu", 0) + fr.get("cu", 0)) / len(shots); wide = fr.get("wide", 0) / len(shots)
    R.add("framing mix", {"close_ups": round(close, 2), "wides": round(wide, 2), "counts": fr}, "close-ups >= 35%, wides <= 15%", close >= 0.35 and wide <= 0.15, hard=False)

    # ---- picture, from the final file
    t = time.time(); G = grey_frames(final).astype(np.int16); stage["decode_grey_s"] = round(time.time() - t, 1)
    n = len(G)
    d = np.abs(G[1:] - G[:-1]).reshape(n - 1, -1).mean(axis=1) if n > 1 else np.zeros(0)     # d[i] = difference between frame i and i+1
    mad = lambda i, j: float(np.abs(G[i] - G[j]).mean())
    bad_cuts, cut_vals = [], []
    for s in shots[1:]:
        f0 = s["f0"]
        if f0 >= n: continue
        grad = s["transition"] != "cut"
        val = max(mad(f0 - 1, min(n - 1, f0 + k)) for k in range(0, 11)) if grad else mad(f0 - 1, min(n - 1, f0 + (1 if draft else 0)))      # a draft shows every picture twice: look one frame later
        cut_vals.append(round(val, 1))
        if val < 12: bad_cuts.append("#%d at frame %d: %.1f%s" % (s["n"], f0, val, " (transition " + s["transition"] + ", best of 10 frames)" if grad else ""))
    R.add("every cut is visible", {"cuts": len(cut_vals), "weakest": min(cut_vals) if cut_vals else None, "failing": bad_cuts},
          "mean abs difference >= 12 of 255 between the frame before and after (grey, 270x480)", not bad_cuts)

    run_limit = 21 if draft else 10
    dead = []
    for s in shots:
        f0, f1 = s["f0"], min(s["f1"], n); run = 0; best = 0
        for i in range(f0, f1 - 1):
            if d[i] < 0.02: run += 1; best = max(best, run)
            else: run = 0
        if best > run_limit: dead.append("#%d: %d identical frames in a row" % (s["n"], best + 1))
    R.add("no dead stretch", dead or "none", "no run of more than %d identical frames inside a shot" % (run_limit + 1 if not draft else 20), not dead)
    run = best_all = 0
    for x in d:
        run = run + 1 if x < 0.02 else 0; best_all = max(best_all, run)
    R.add("no frozen video", best_all + 1, "longest identical run under 31 frames (1 s)", best_all + 1 < 31)
    dip = set()
    for s in shots:
        if s["transition"] == "dip_black":
            for k in range(s["f0"] - 6, s["f0"] + 7): dip.add(k)
    luma = G.reshape(n, -1).mean(axis=1)
    dark = [i for i in range(n) if luma[i] < 12 and i not in dip]
    R.add("no black frames", {"count": len(dark), "frames": dark[:12]}, "none outside a dip_black transition (mean luma 12 or more)", not dark)

    # ---- captions: planned against the words, and seen in the video
    band = G[:, int(0.59 * GH):int(0.70 * GH) + 1, :]
    bd = np.abs(band[1:] - band[:-1]).reshape(n - 1, -1).mean(axis=1) if n > 1 else np.zeros(0)
    rows, early_late, seen, offsets = [], [], 0, []
    for c in plan["captions"]:
        w0 = words[c["words"][0]]["start"] if words and c["words"] else c["start"]
        want = int(w0 * FPS + 1e-9)
        diff = c["f0"] - want
        early_late.append(diff)
        f0 = c["f0"]; lo, hi = max(1, f0 - 3), min(n - 1, f0 + 3)
        base = float(np.median(bd[max(0, f0 - 12):f0 + 12])) if f0 < len(bd) else 0.0
        win = [(bd[i - 1], i) for i in range(lo, hi + 1) if i - 1 < len(bd)]
        peak, at = max(win) if win else (0.0, f0)
        ok_seen = peak > max(1.5, 2.0 * base)
        if ok_seen: seen += 1; offsets.append(at - f0)
        rows.append({"text": c["text"], "word_start_s": round(w0, 3), "caption_start_s": round(f0 / FPS, 3), "planned_minus_word_frames": diff,
                     "seen_in_video": bool(ok_seen), "seen_frame_minus_planned": (at - f0) if ok_seen else None, "frames_on_screen": c["f1"] - c["f0"]})
    json.dump({"captions": rows}, open(os.path.join(Q, "captions.json"), "w"), indent=1)
    late = [r for r in rows if r["planned_minus_word_frames"] > 0]; early2 = [r for r in rows if r["planned_minus_word_frames"] < -1]
    R.add("captions never late, at most 1 frame early", {"late": len(late), "more_than_1_early": len(early2), "of": len(rows)}, "0 late, 0 more than one frame early", not late and not early2)
    R.add("captions are 1 or 2 words", max((len(c["text"].split()) for c in plan["captions"]), default=0), "<= 2", all(len(c["text"].split()) <= 2 for c in plan["captions"]))
    short = [c["text"] for c in plan["captions"] if c["f1"] - c["f0"] < 3]
    R.add("each caption on screen 3 frames or more", len(short), "0", not short, note=", ".join(short[:6]) or None)
    frac = seen / max(1, len(rows))
    R.add("captions seen changing in the video", {"seen": seen, "of": len(rows), "median_offset_frames": float(np.median(offsets)) if offsets else None},
          "at least 85% of planned caption changes show up in the caption band within 3 frames", frac >= 0.85, hard=False)

    # ---- the render report: head sizes, safe areas, text sizes
    rr_path = os.path.join(B, "render_report.json")
    if os.path.exists(rr_path) and not draft:
        rr = json.load(open(rr_path, encoding="utf-8")); rs = {s["n"]: s for s in rr["shots"]}
        head_bad, face_bad, cap_bad, text_bad, text_small, all_texts = [], [], [], [], [], 0
        for s in shots:
            r = rs.get(s["n"]);
            if not r: continue
            fr_ = s["cam"]["frame"]; on = s["cam"].get("on")
            for f in r.get("faces", []):
                if f["id"] == on and fr_ in HEAD_RANGE:
                    lo, hi = HEAD_RANGE[fr_]
                    if not (lo - 1e-6 <= f["head_share"] <= hi + 1e-6): head_bad.append("#%d %s %.3f (%s %.2f-%.2f)" % (s["n"], f["id"], f["head_share"], fr_, lo, hi))
                if fr_ in ("ecu", "cu", "ots", "medium"):
                    x, y, w, h = f["features"]
                    if x < 0.05 * WIDTH or x + w > 0.88 * WIDTH or y < 0.10 * HEIGHT or y + h > 0.58 * HEIGHT: face_bad.append("#%d %s box %s" % (s["n"], f["id"], f["features"]))
            for c in r.get("captions", []):
                x, y, w, h = c["box"]; low = c.get("moved")
                lo_y, hi_y = (0.67, 0.78) if low else (0.59, 0.70)
                touching = any(not (x + w < f["features"][0] or x > f["features"][0] + f["features"][2] or y + h < f["features"][1] or y > f["features"][1] + f["features"][3]) for f in r.get("faces", []))
                if x < 0.05 * WIDTH or x + w > 0.88 * WIDTH or y < lo_y * HEIGHT - 1 or y + h > hi_y * HEIGHT + 1 or c.get("font_px", 999) < 72 or touching:
                    cap_bad.append("#%d '%s' box %s font %s%s" % (s["n"], c["text"], c["box"], c.get("font_px"), " touches a face" if touching else ""))
            for tx in r.get("texts", []):
                all_texts += 1
                if tx.get("font_px", 999) < 48: text_small.append("#%d %s '%s' %dpx" % (s["n"], tx["what"], tx["text"].replace("\n", " ")[:24], tx["font_px"]))
                x, y, w, h = tx["box"]
                if fr_ == "insert" and str(tx.get("what", "")).startswith("prop") and (x < 0.05 * WIDTH or x + w > 0.88 * WIDTH or y < 0.10 * HEIGHT): text_bad.append("#%d %s '%s' box %s" % (s["n"], tx["what"], tx["text"][:20], tx["box"]))
        R.add("head size inside the framing's range", head_bad or "all inside", "head_share of the 'on' face within the table in spec 5.7", not head_bad)
        R.add("faces in the safe area", face_bad or "all inside", "features box inside x 5-88%, y 10-58%", not face_bad)
        R.add("captions placed", cap_bad or "all fine", "inside x 5-88%, y 59-70% (67-78% moved), 72 px or more, off every face", not cap_bad)
        R.add("text in the picture 48 px or larger", {"under_48px": text_small, "texts": all_texts}, "none under 48 px at full size", not text_small)
        R.add("insert prop text inside the safe area", text_bad or "all inside", "x 5-88%, below the top 10% (prop text only: overlay boxes in the render report are not in frame pixels)", not text_bad)
        R.add("render speed", {"seconds": rr.get("seconds"), "frames": rr.get("frames")}, "report only (budget in build_report.json)", True, hard=False)
        stage["render_report_warnings"] = rr.get("warnings", [])[:20]
    else:
        R.add("render report checks", "skipped", "need build/<id>/render_report.json from a full render", True, hard=False, note="draft or no report")

    # ---- the AI tag: cream text in the pill's box, present in frames 0-89 for intro, absent after
    tag = plan.get("ai_tag", "intro")
    if tag in ("intro", "always") and not draft:
        probe_frames = [30, min(frames_n - 1, 200)]
        pics = extract_frames(final, probe_frames, os.path.join(Q, "tmp"), size=(WIDTH, HEIGHT))
        cnt = []
        for f in probe_frames:
            im = np.asarray(Image.open(pics[f]).convert("RGB")).astype(int)[204:250, 48:260]
            cnt.append(int(((im[..., 0] > 235) & (im[..., 1] > 228) & (im[..., 2] > 205)).sum()))
        ok = cnt[0] > 80 and (tag == "always" and cnt[1] > 80 or tag == "intro" and cnt[1] < cnt[0] * 0.5)
        R.add("the AI tag", {"cream_pixels_frame_30": cnt[0], "cream_pixels_frame_%d" % probe_frames[1]: cnt[1]}, "present at 1 s; for 'intro' mostly gone later (a pixel count, weak)", ok, hard=False)
        shutil.rmtree(os.path.join(Q, "tmp"), ignore_errors=True)

    # ---- sound
    ld = loudness_of(final); tail_db, peak_lin, nsamp = tail_level_db(final)
    R.add("loudness of the final file", ld["lufs"], "-14.0 within 0.7 LUFS", ld["lufs"] is not None and abs(ld["lufs"] + 14.0) <= 0.7)
    R.add("true peak of the final file", ld["true_peak_db"], "-1.0 dBTP or lower (measured after AAC)", ld["true_peak_db"] is not None and ld["true_peak_db"] <= -1.0)
    R.add("the end is clean", {"last_0.15s_peak_db": round(tail_db, 1), "highest_sample": round(peak_lin, 3)}, "last 0.15 s below -60 dBFS, no sample at full scale", tail_db < -60 and peak_lin < 0.999)
    mixj = os.path.join(B, "mix.json")
    if os.path.exists(mixj):
        mj = json.load(open(mixj, encoding="utf-8"))
        flat = {}
        def walk(o, p=""):
            if isinstance(o, dict):
                for k, x in o.items(): walk(x, p + k + ".")
            elif isinstance(o, (int, float, str)): flat[p[:-1]] = o
        walk(mj)
        pick = {k: v_ for k, v_ in flat.items() if any(w in k for w in ("music_under", "under_voice", "pause", "lufs", "true_peak", "normalization", "lra"))}
        stage["mix_json"] = pick
        under = [v_ for k, v_ in pick.items() if "worst" in k and "under" in k and isinstance(v_, (int, float))]
        if under: R.add("music under the voice, worst span (mix.json)", min(under), ">= 16 dB below", min(under) >= 16)
    # words heard in the final mix, against the clean narration read with the same recogniser
    if asr:
        t = time.time()
        from . import ears
        ep_file = plan.get("file")
        epj = ep_file if ep_file and os.path.isabs(ep_file) else os.path.join(ROOT, ep_file or "episodes/%s.json" % eid)
        cache = os.path.join(Q, "ears_narration.json"); key = plan.get("timeline_id")
        nar = None
        if os.path.exists(cache):
            c_ = json.load(open(cache)); nar = c_ if c_.get("key") == key else None
        if nar is None:
            r_ = ears.listen(os.path.join(B, "narration.wav"), episode=epj); nar = {"key": key, "wer": r_["wer"], "errors": r_["errors"], "misheard": r_["misheard"]}
            json.dump(nar, open(cache, "w"), indent=1)
        mixr = ears.listen(final, episode=epj)
        delta = (mixr["wer"] - nar["wer"]) * 100
        R.add("words the recogniser hears differently, final mix", {"wer_pct": round(mixr["wer"] * 100, 2), "narration_alone_pct": round(nar["wer"] * 100, 2), "errors": mixr["errors"], "misheard": mixr["misheard"][:12]},
              "2%% at most; no more than 1.5 points worse than the narration alone (%.1f points here)" % delta, mixr["wer"] <= 0.02 and delta <= 1.5)
        stage["asr_s"] = round(time.time() - t, 1)

    # ---- sheets from the final file
    t = time.time()
    tmp = os.path.join(Q, "frames"); picks = {}
    shot_f = {s["n"]: min(n - 1, int(s["f0"] + 0.6 * (s["f1"] - s["f0"]))) for s in shots}
    every2 = list(range(0, n, 2 * FPS))
    hookf = [0, 15, 30, 45, 60, 75]
    phonef = [shot_f[s["n"]] for s in shots[::max(1, len(shots) // 12)]][:12]
    pics = extract_frames(final, list(shot_f.values()) + every2 + hookf + phonef, tmp)
    cb = caps_by_shot(plan)
    for old in os.listdir(Q):
        if re.match(r"(sheet|every2s)-\d+\.png$", old): os.remove(os.path.join(Q, old))
    ns = (len(shots) + 9) // 10
    for k in range(ns):
        cells = [(pics.get(shot_f[s["n"]]), shot_label(s, cb)) for s in shots[k * 10:(k + 1) * 10]]
        contact_sheet(cells, "%s   FINAL FILE   sheet %d of %d   (frame at 60%% of each shot)" % (eid, k + 1, ns), os.path.join(Q, "sheet-%02d.png" % (k + 1)))
    per = 20; ne = (len(every2) + per - 1) // per
    for k in range(ne):
        part = every2[k * per:(k + 1) * per]
        contact_sheet([(pics.get(f), ["%.0f s" % (f / FPS)]) for f in part], "%s   one frame every 2 s   %d of %d" % (eid, k + 1, ne), os.path.join(Q, "every2s-%02d.png" % (k + 1)),
                      cols=5, rows=4, cw=240, ch=427, label_h=26)
    contact_sheet([(pics.get(f), ["%.1f s" % (f / FPS)]) for f in hookf], "%s   the hook: first 2.5 seconds" % eid, os.path.join(Q, "hook.png"), cols=6, rows=1, cw=240, ch=427, label_h=26)
    contact_sheet([(pics.get(f), []) for f in phonef], "%s   phone size (270x480)" % eid, os.path.join(Q, "phone.png"), cols=6, rows=2, cw=270, ch=480, label_h=0)
    shutil.rmtree(tmp, ignore_errors=True); stage["sheets_s"] = round(time.time() - t, 1)

    # ---- write
    hard_fail = [c for c in R.checks if c["hard"] and not c["pass"]]; warn_fail = [c for c in R.checks if not c["hard"] and not c["pass"]]
    summary = {"episode": eid, "file": os.path.relpath(final, ROOT), "pass": not hard_fail, "hard_failures": len(hard_fail), "warnings": len(warn_fail),
               "seconds": round(time.time() - t0, 1), "stage_seconds": stage, "checks": R.checks}
    json.dump(summary, open(os.path.join(Q, "summary.json"), "w"), indent=1, default=str)
    lines = ["%s: %s  (%d hard failures, %d warnings, %.0f s)" % (eid, "PASS" if not hard_fail else "FAIL", len(hard_fail), len(warn_fail), summary["seconds"]), ""]
    for c in sorted(R.checks, key=lambda c: (c["pass"], not c["hard"])):
        mark = "ok  " if c["pass"] else ("FAIL" if c["hard"] else "warn")
        lines.append("%s  %s: %s   [%s]%s" % (mark, c["name"], json.dumps(c["value"], default=str)[:300], c["limit"], "  note: " + c["note"] if c.get("note") else ""))
    open(os.path.join(Q, "summary.txt"), "w").write("\n".join(lines) + "\n")
    os.makedirs(OUT, exist_ok=True)
    stem = os.path.join(OUT, eid + (".draft" if draft else ""))
    shutil.copy(os.path.join(Q, "summary.json"), stem + ".qa.json"); shutil.copy(os.path.join(Q, "summary.txt"), stem + ".qa.txt")
    shutil.rmtree(stem + ".qa", ignore_errors=True); os.makedirs(stem + ".qa")
    for f in os.listdir(Q):
        if f.endswith(".png"): shutil.copy(os.path.join(Q, f), os.path.join(stem + ".qa", f))
    print("\n".join(lines))
    print("qa: %s (%d hard failures, %d warnings) in %.0f s. LOOK at %s/*.png" % ("PASS" if not hard_fail else "FAIL", len(hard_fail), len(warn_fail), summary["seconds"], os.path.relpath(Q, ROOT)))
    return 0 if not hard_fail else 1


def main(argv):
    flags = {a for a in argv if a.startswith("--") and a not in ("--plan", "--episode", "--stills", "--out")}
    def opt(name):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else None
    values = {opt(n) for n in ("--plan", "--episode", "--stills", "--out")}
    args = [a for a in argv if not a.startswith("--") and a not in values]
    cmd = args[0] if args else ""
    if cmd == "sheets":
        plan, stills, out = opt("--plan"), opt("--stills"), opt("--out")
        if not (plan and stills and out): print(__doc__); return 2
        made = sheets_from_stills(json.load(open(plan, encoding="utf-8")), stills, out)
        print("sheets: %d written to %s" % (len(made), out)); return 0
    if cmd == "check": args = args[1:]
    if len(args) != 1: print(__doc__); return 2
    final = args[0]; plan = opt("--plan")
    if not plan:
        ep = opt("--episode")
        eid = os.path.basename(ep)[:-5] if ep else os.path.basename(final).split(".")[0]
        plan = os.path.join(BUILD, eid, "plan.json")
    if not os.path.exists(final) or not os.path.exists(plan): print("qa: need %s and %s" % (final, plan)); return 2
    return check(final, plan, draft="--draft" in flags or ".draft." in final, asr="--no-asr" not in flags)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
