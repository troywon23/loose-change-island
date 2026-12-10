"""engine_frame_qc.py: finds "a cut to nothing" in rendered engine frames, from the pictures alone. Owner: integration.

    python3 -m studio.engine_frame_qc <frames folder or video file> [--fps 24] [--json] [--sheet out.jpg]

Why it exists. The Town Story Engine's own check passed a clip whose shot, aimed at a prop, showed an empty wall for 16
frames. A viewer calls that "a cut to nothing". The engine cannot see it. This tool looks at the frames.

What it reports (runs of frames, never single frames):
    empty   (error)    6 or more frames in a row with nothing a viewer could call a subject: a smooth wall, a bare floor.
    weak    (warning)  6 or more frames where the picture is sparse, or the top 35 percent, or the bottom 40 percent, is flat.
                       That is how "head not in the top third", "person tiny on a bare floor" and "close shot with
                       the top of the frame empty" look from outside.
Exit code 1 when there is at least one "empty" run, else 0.

How it measures (all on a 135x240 copy of each frame):
  * The caption band (the engine burns one-word captions at about 61 percent down) is masked out of every measure.
  * "detail": the share of the central region with strong colour edges, after the thin full-width rows made by room
    decoration (bunting, shelf lines) are removed.  Smooth walls and floors have almost none, people have plenty.
  * "edges": the share of the central region with ordinary grey edges.
  * "top" and "bottom": the share of edges in the top 35 percent and in the bottom 40 percent of the frame.
  * Context: a run is only called empty when its detail is clearly lower than in the shots around it, if there are shots
    around it.  This keeps a far-away person on a bare floor out of the error class.

HOW FAR THIS CAN BE TRUSTED.  The thresholds were tuned on two clips (380 and 304 frames, one set of rooms, one art
style). They separate those clips with a small margin. See the numbers in the module constants below and in
research/engine-eval. It is a smoke alarm, not a judge. It does NOT find a person; it finds the absence of detail.
It cannot measure how big the person is, whether the right person is shown, or whether the face is open-eyed.
It will miss an "empty" shot that has busy wallpaper or a textured prop in it, and it can call a plain-but-fine shot
(a clean sky, a dark fade, a single flat-coloured wall behind a big flat-shaded character) empty or weak.
Look at the contact sheet before trusting a verdict.
"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

AN_W, AN_H = 135, 240                 # analysis size for portrait pictures (landscape is turned round to 240 x 135)
CAPTION_BAND = (0.55, 0.68)           # fraction of height masked: the one-word caption sits near 0.61
CENTRE_Y = (0.25, 0.92)               # the "central region" rows
SIDE_MARGIN = 0.07                    # columns ignored at each side
TOP_FRACTION, BOTTOM_START = 0.35, 0.60   # top 35 percent, bottom 40 percent

# Per-frame thresholds. Tuned on the engine's "taster" (empty wall at frames 57-72) and "demo" clips.
EDGE_STRONG = 0.12                    # colour edge step that counts as "strong"
EDGE_GREY = 0.06                      # grey gradient that counts as an edge
EMPTY_DETAIL_MAX = 0.030              # empty frame: detail below this ... (taster empty run: 0.023-0.029; demo lowest 0.032)
EMPTY_EDGES_MAX = 0.073               # ... and grey edges below this (taster empty run: 0.056-0.071; the nearest ordinary frames 0.075+)
WEAK_DETAIL_MAX = 0.040               # sparse picture
WEAK_TOP_FLAT_MAX = 0.004             # top 35 percent has (almost) no edges
WEAK_BOTTOM_FLAT_MAX = 0.004          # bottom 40 percent has (almost) no edges
EMPTY_CONTEXT_RATIO = 0.70            # an empty run's detail must be below this share of the shots around it
MIN_RUN = 6                           # frames
MAX_GAP = 2                           # frames: a one or two frame dropout inside a run does not split it
CONTEXT_FRAMES = 12


# ------------------------------------------------------------------ reading frames
IMG_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".webp")


def list_frames(folder):
    return sorted(os.path.join(folder, n) for n in os.listdir(folder) if n.lower().endswith(IMG_EXT))


def analysis_size(w, h):
    return (AN_W, AN_H) if h >= w else (AN_H, AN_W)


def small(im, size):
    return np.asarray(im.convert("RGB").resize(size, Image.BILINEAR), dtype=np.float32) / 255.0


def video_size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    w, h = (int(x) for x in out.split(",")[:2])
    return w, h


def video_fps(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                              "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
        a, b = out.split("/")
        return float(a) / float(b)
    except Exception:
        return None


def read_smalls(source):
    """-> (list of float32 arrays H x W x 3 in 0..1, picture_size (w, h), frame_paths or None)."""
    if os.path.isdir(source):
        paths = list_frames(source)
        if not paths: raise SystemExit("no pictures in " + source)
        w, h = Image.open(paths[0]).size
        size = analysis_size(w, h)
        return [small(Image.open(p), size) for p in paths], (w, h), paths
    if not os.path.isfile(source): raise SystemExit("not a folder or a file: " + source)
    w, h = video_size(source)
    size = analysis_size(w, h)
    cmd = ["ffmpeg", "-v", "error", "-i", source, "-vf", "scale=%d:%d:flags=bilinear" % size, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (size[0] * size[1] * 3)
    arr = np.frombuffer(raw[: n * size[0] * size[1] * 3], np.uint8).reshape(n, size[1], size[0], 3)
    return [a.astype(np.float32) / 255.0 for a in arr], (w, h), None


# ------------------------------------------------------------------ measures
def _masks(h, w):
    """Region masks on the (h-1) x (w-1) gradient grid."""
    gh, gw = h - 1, w - 1
    cap = np.ones((gh, gw), bool)
    cap[int(CAPTION_BAND[0] * gh):int(CAPTION_BAND[1] * gh)] = False
    cols = np.zeros((gh, gw), bool)
    cols[:, int(SIDE_MARGIN * gw):int((1 - SIDE_MARGIN) * gw)] = True
    def rows(y0, y1):
        r = np.zeros((gh, gw), bool); r[int(y0 * gh):int(y1 * gh)] = True
        return r
    return cap, cols, rows


def frame_metrics(a):
    """a: float32 H x W x 3 in 0..1  ->  dict(detail, edges, top, bottom). All are shares of pixels, 0..1."""
    h, w = a.shape[:2]
    dy = np.abs(np.diff(a, axis=0)).max(2)[:, :-1]
    dx = np.abs(np.diff(a, axis=1)).max(2)[:-1, :]
    colour_edge = np.hypot(dx, dy)
    g = a.mean(2)
    gy, gx = np.gradient(g)
    grey_edge = np.hypot(gx, gy)[:-1, :-1]
    cap, cols, rows = _masks(h, w)
    gh, gw = colour_edge.shape

    # detail: strong colour edges in the central region, thin full-width rows (decoration) removed
    s = (colour_edge > EDGE_STRONG) & cap & cols & rows(0.20, CENTRE_Y[1])
    nb = 12
    bins = max(1, gw // nb)
    per_row = s[:, :nb * bins].reshape(gh, nb, bins).any(2).sum(1)
    wide = per_row >= int(0.65 * nb)
    y = 0
    while y < gh:
        if wide[y]:
            y2 = y
            while y2 < gh and wide[y2]: y2 += 1
            if y2 - y <= int(0.08 * gh): s[y:y2] = False
            y = y2
        else: y += 1
    centre = cap & cols & rows(0.20, CENTRE_Y[1])
    detail = float(s.sum()) / max(1, int(centre.sum()))

    ge = grey_edge > EDGE_GREY
    cen2 = cap & cols & rows(*CENTRE_Y)
    top_m = cols & rows(0.0, TOP_FRACTION)
    bot_m = cap & cols & rows(BOTTOM_START, 1.0)
    return {"detail": detail,
            "edges": float(ge[cen2].mean()),
            "top": float(ge[top_m].mean()),
            "bottom": float(ge[bot_m].mean())}


# ------------------------------------------------------------------ runs
def find_runs(flags, min_len=MIN_RUN, max_gap=MAX_GAP):
    """flags: bool list -> [(start, end)] zero-based, inclusive. Gaps of up to max_gap False frames are bridged.
    A run needs at least min_len flagged frames."""
    n = len(flags); filled = list(flags); i = 0
    while i < n:                                   # bridge short gaps between two flagged frames
        if flags[i]: i += 1; continue
        j = i
        while j < n and not flags[j]: j += 1
        if i > 0 and j < n and j - i <= max_gap:
            for k in range(i, j): filled[k] = True
        i = j
    out = []; i = 0
    while i < n:
        if not filled[i]: i += 1; continue
        j = i
        while j + 1 < n and filled[j + 1]: j += 1
        if sum(flags[i:j + 1]) >= min_len: out.append((i, j))
        i = j + 1
    return out


def context_detail(detail, s, e, n_ctx=CONTEXT_FRAMES):
    """Median detail of the frames just before and just after the run -> list of the sides that exist."""
    sides = []
    if s > 0: sides.append(float(np.median(detail[max(0, s - n_ctx):s])))
    if e < len(detail) - 1: sides.append(float(np.median(detail[e + 1:e + 1 + n_ctx])))
    return sides


def analyse(smalls, fps=24.0):
    """-> dict with 'metrics' (per-frame list) and 'runs'."""
    m = [frame_metrics(a) for a in smalls]
    detail = np.array([x["detail"] for x in m]); edges = np.array([x["edges"] for x in m])
    top = np.array([x["top"] for x in m]); bottom = np.array([x["bottom"] for x in m])

    is_empty = (detail < EMPTY_DETAIL_MAX) & (edges < EMPTY_EDGES_MAX)
    runs = []
    empty_frames = np.zeros(len(m), bool)
    for s, e in find_runs(list(is_empty)):
        sides = context_detail(detail, s, e)
        rd = float(np.median(detail[s:e + 1]))
        ratio = rd / max(1e-9, float(np.mean(sides))) if sides else None
        if ratio is not None and ratio > EMPTY_CONTEXT_RATIO:
            continue        # not different from the shots around it: a weak shot, handled below
        empty_frames[s:e + 1] = True
        runs.append(_run("empty", s, e, fps, detail, edges, top, bottom,
                         ["no subject: almost no detail (%.3f, limit %.4f) and few edges (%.3f)" % (rd, EMPTY_DETAIL_MAX, float(np.median(edges[s:e + 1]))) ]
                         + (["far less detail than the shots around it (%.0f%% of them)" % (100 * ratio)] if ratio is not None else [])))

    weak_flags = [False] * len(m); why = [[] for _ in m]
    for i in range(len(m)):
        if empty_frames[i]: continue
        r = []
        if detail[i] < WEAK_DETAIL_MAX: r.append("sparse")
        if top[i] < WEAK_TOP_FLAT_MAX: r.append("top flat")
        if bottom[i] < WEAK_BOTTOM_FLAT_MAX: r.append("bottom flat")
        if r: weak_flags[i] = True; why[i] = r
    for s, e in find_runs(weak_flags):
        spans = {}
        for i in range(s, e + 1):
            for r in why[i]:
                lo, hi, n = spans.get(r, (i, i, 0)); spans[r] = (min(lo, i), max(hi, i), n + 1)
        names = {"top flat": "top 35%% of the frame is flat (head not in the top third)",
                 "bottom flat": "bottom 40%% of the frame is flat",
                 "sparse": "sparse picture, the subject is probably small"}
        text = ["%s, frames %d-%d (%d of them)" % (names[k] % (), lo + 1, hi + 1, n) for k, (lo, hi, n) in sorted(spans.items(), key=lambda kv: kv[1][0])]
        runs.append(_run("weak", s, e, fps, detail, edges, top, bottom, text))
    runs.sort(key=lambda r: (r["start"], r["kind"]))
    return {"metrics": m, "runs": runs}


def _run(kind, s, e, fps, detail, edges, top, bottom, reasons):
    return {"kind": kind, "severity": "error" if kind == "empty" else "warning",
            "start": s + 1, "end": e + 1, "frames": e - s + 1,
            "start_s": round(s / fps, 2), "end_s": round((e + 1) / fps, 2), "seconds": round((e - s + 1) / fps, 2),
            "reason": "; ".join(reasons),
            "median": {"detail": round(float(np.median(detail[s:e + 1])), 4), "edges": round(float(np.median(edges[s:e + 1])), 4),
                       "top": round(float(np.median(top[s:e + 1])), 4), "bottom": round(float(np.median(bottom[s:e + 1])), 4)}}


# ------------------------------------------------------------------ contact sheet
def grab_frames(source, paths, numbers):
    """Full-size pictures for 1-based frame numbers -> {n: PIL image}."""
    out = {}
    if paths is not None:
        for n in numbers: out[n] = Image.open(paths[n - 1]).convert("RGB")
        return out
    import tempfile
    sel = "+".join("eq(n\\,%d)" % (n - 1) for n in sorted(numbers))
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-v", "error", "-i", source, "-vf", "select='%s'" % sel, "-vsync", "0", os.path.join(td, "f%05d.png")], check=True)
        for k, n in enumerate(sorted(numbers), 1):
            p = os.path.join(td, "f%05d.png" % k)
            if os.path.exists(p): out[n] = Image.open(p).convert("RGB").copy()
    return out


def write_sheet(runs, source, paths, out_path, cw=180, ch=320):
    if not runs:
        return None
    need = set()
    for r in runs: need.update((r["start"], (r["start"] + r["end"]) // 2, r["end"]))
    pics = grab_frames(source, paths, need)
    pad, lab = 6, 52
    W = 3 * (cw + pad) + pad; H = len(runs) * (ch + lab + pad) + pad
    im = Image.new("RGB", (W, H), (28, 34, 52)); d = ImageDraw.Draw(im)
    for row, r in enumerate(runs):
        y = pad + row * (ch + lab + pad)
        for col, n in enumerate((r["start"], (r["start"] + r["end"]) // 2, r["end"])):
            x = pad + col * (cw + pad)
            if n in pics: im.paste(pics[n].resize((cw, ch), Image.LANCZOS), (x, y))
            d.text((x + 2, y + ch + 2), "frame %d" % n, fill=(255, 248, 234))
        colr = (255, 120, 110) if r["kind"] == "empty" else (255, 205, 90)
        head = "%s  %d-%d  %.2fs" % (r["kind"].upper(), r["start"], r["end"], r["seconds"])
        d.text((pad + 2, y + ch + 16), head + "  " + r["reason"][:60], fill=colr)
        d.text((pad + 2, y + ch + 32), r["reason"][60:130], fill=colr)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    im.save(out_path, quality=88)
    return out_path


# ------------------------------------------------------------------ main
def check(source, fps=None, sheet=None):
    smalls, size, paths = read_smalls(source)
    if fps is None:
        fps = (video_fps(source) if os.path.isfile(source) else None) or 24.0
    res = analyse(smalls, fps)
    runs = res["runs"]
    out = {"source": source, "frames": len(smalls), "fps": fps, "seconds": round(len(smalls) / fps, 2),
           "counts": {"empty": sum(r["kind"] == "empty" for r in runs), "weak": sum(r["kind"] == "weak" for r in runs)},
           "runs": runs}
    if sheet:
        out["sheet"] = write_sheet(runs, source, paths, sheet)
    return out


def format_text(out):
    L = ["%s: %d frames, %.1f s at %g fps" % (out["source"], out["frames"], out["seconds"], out["fps"]),
         "empty runs (error): %d     weak runs (warning): %d" % (out["counts"]["empty"], out["counts"]["weak"])]
    for r in out["runs"]:
        L.append("  %-5s frames %d-%d  (%.2f s, %.2f-%.2f s)  %s" % (r["kind"], r["start"], r["end"], r["seconds"], r["start_s"], r["end_s"], r["reason"]))
    if out.get("sheet"): L.append("contact sheet: " + out["sheet"])
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m studio.engine_frame_qc", description="Find 'cuts to nothing' in rendered engine frames.")
    ap.add_argument("source", help="a folder of frame pictures, or a video file")
    ap.add_argument("--fps", type=float, default=None, help="frames a second (default: 24 for folders, read from a video)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    ap.add_argument("--sheet", default=None, help="write a contact sheet (first, middle, last frame of each run) to this .jpg")
    a = ap.parse_args(argv)
    out = check(a.source, a.fps, a.sheet)
    print(json.dumps(out, indent=1) if a.json else format_text(out))
    return 1 if out["counts"]["empty"] else 0


if __name__ == "__main__":
    sys.exit(main())
