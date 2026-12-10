"""Original score, composed in code as MIDI and played through FluidR3_GM.sf2 with fluidsynth (STUDIO_SPEC 6.2).

    python3 -m studio.music build/<id>/plan.json [--force]   -> music.wav  music.mid  music.json
    python3 -m studio.music --auditions                      -> out/auditions/music/<mood>.mp3 + sheet
    python3 -m studio.music --selftest                       -> 45 s of every mood + one 170 s cue-mapped score

How it works (everything is seeded; the same plan gives the same music.mid):
  * Bar grid.  The grid is anchored on every `lift` cue so the lift lands exactly on a bar line.  Between
    anchors the beat length is stretched slightly (reported as `max_stretch`); a short bar sits before each anchor.
  * Harmony.  Every chord is built by stacking scale degrees of the mood's mode, so every pitched note is in key
    by construction (and the self-test re-checks it from the MIDI file).  The tonic is shared by the whole piece
    (plan.music.key); each mood chooses its own mode, progressions, instruments and rhythm.
  * Story.  An intensity curve (0 to 1) follows the cues: a light bed at the start, a climb through the
    escalations, a jump at the lift, a reset at resume.  Layers (pad, keys, bass, plucks, percussion, strings,
    melody) enter and leave with it, and the arrangement is re-chosen every 8 bars.
  * Cues.  drop_out silences the score within 0.2 s (notes are not even written inside the silence); end plays a
    dominant chord, then a tonic triad exactly on the cue, and rings out to silence before the file ends.
  * Level: -20 LUFS integrated (before the mix's ducking), peak at or below -3 dBFS, 48 kHz stereo 16 bit.
"""
import hashlib, json, math, os, random, re, shutil, subprocess, sys, tempfile
import numpy as np
import soundfile as sf

try:
    import mido
except ImportError:                                   # pragma: no cover
    mido = None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
SR = 48000
TPB = 480
SPF = 1600                                            # samples per frame at 30 fps, 48 kHz
FONT_LICENCE = ("FluidR3_GM.sf2: 'I hereby release Fluid under the MIT license, as described in COPYING.' "
                "(Frank Wen, /usr/share/doc/fluid-soundfont-gm/copyright)")

KEYS = {"C": 0, "C#": 1, "DB": 1, "D": 2, "D#": 3, "EB": 3, "E": 4, "F": 5, "F#": 6, "GB": 6, "G": 7, "G#": 8,
        "AB": 8, "A": 9, "A#": 10, "BB": 10, "B": 11}
MAJOR = [0, 2, 4, 5, 7, 9, 11]
DORIAN = [0, 2, 3, 5, 7, 9, 10]
AEOLIAN = [0, 2, 3, 5, 7, 8, 10]
PHRYGIAN = [0, 1, 3, 5, 7, 8, 10]

# channels
PAD, BASS, ARP, MEL, EXTRA, KEYS_CH, TIMP, RISER, STING, DRUM = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9
KICK, SIDE, SNARE, HAT, PEDAL, OPEN, CRASH, TAMB, CLAVES, SHAKER = 36, 37, 38, 42, 44, 46, 49, 54, 75, 82
CH_VOL = {PAD: 92, BASS: 100, ARP: 96, MEL: 88, EXTRA: 70, KEYS_CH: 92, TIMP: 90, RISER: 70, STING: 100, DRUM: 80}
CH_PAN = {PAD: 64, BASS: 64, ARP: 48, MEL: 80, EXTRA: 38, KEYS_CH: 72, TIMP: 64, RISER: 64, STING: 64, DRUM: 60}


def P(s):
    """'0 5 3 4:7 1/4' -> bars, each a list of (degree, kind); '/' makes two chords in one bar."""
    bars = []
    for tok in s.split():
        bar = []
        for part in tok.split("/"):
            d, _, k = part.partition(":")
            bar.append((int(d), k or "t"))
        bars.append(bar)
    return bars


# Each mood: mode, default tempo, progressions (degrees of the mode), GM programs, and the textures it may use.
MOODS = {
    "playful": dict(scale=MAJOR, tempo=108, key="C", cad=True,
                    progs=[P("0 5 3 4"), P("0 4 5 3"), P("3 0 4 0/4"), P("0 3 0:7 4")],
                    prog=dict(pad=89, bass=32, arp=12, mel=9, extra=45, keys=24, timp=47),
                    arp=["offbeat", "up8", "fingerpick"], bass=["bounce", "halves", "off"], perc=["shaker", "claves", "tamb"],
                    keys=["stab", "arp"], mel_reg=(74, 93), mel_p=0.55, extra_style="pizz", end_prog=None),
    "mystery": dict(scale=DORIAN, tempo=80, key="D", cad=False,
                    progs=[P("0 3 0 6"), P("0:7 6 3 4"), P("0 6 0 3:9")],
                    prog=dict(pad=88, bass=35, arp=46, mel=8, extra=48, keys=10, timp=47),
                    arp=["slow", "sparse", "fingerpick"], bass=["long", "halves"], perc=["soft", "none"],
                    keys=["sparse", "arp"], mel_reg=(76, 95), mel_p=0.4, extra_style="swell"),
    "eerie": dict(scale=PHRYGIAN, tempo=64, key="E", cad=False,
                  progs=[P("0 1 0 6"), P("0:s 1 0:s 5"), P("0 6 1 0")],
                  prog=dict(pad=91, bass=42, arp=10, mel=98, extra=44, keys=8, timp=47),
                  arp=["sparse", "slow"], bass=["long"], perc=["none", "heart"],
                  keys=["sparse"], mel_reg=(79, 98), mel_p=0.35, extra_style="trem"),
    "tense": dict(scale=AEOLIAN, tempo=92, key="A", cad=False,
                  progs=[P("0 5 6 0"), P("0:p 0:p 5 6/4"), P("0 3 5 6")],
                  prog=dict(pad=49, bass=33, arp=0, mel=42, extra=44, keys=0, timp=47),
                  arp=["pulse8", "sparse", "slow"], bass=["pulse", "long", "walk"], perc=["heart", "tick", "soft"],
                  keys=["sparse", "stab"], mel_reg=(60, 79), mel_p=0.35, extra_style="trem"),
    "sad": dict(scale=AEOLIAN, tempo=66, key="D", cad=False,
                progs=[P("0 5 2 6"), P("0 3 5 4"), P("5 2 6 0")],
                prog=dict(pad=49, bass=32, arp=0, mel=42, extra=48, keys=0, timp=47),
                arp=["slow", "fingerpick", "sparse"], bass=["long", "halves"], perc=["none"],
                keys=["arp", "sparse"], mel_reg=(57, 76), mel_p=0.5, extra_style="swell"),
    "warm": dict(scale=MAJOR, tempo=84, key="G", cad=True,
                 progs=[P("0 4 5 3"), P("3 0 4 5"), P("0:7 2 3 4"), P("0 3 0 4")],
                 prog=dict(pad=89, bass=32, arp=24, mel=11, extra=48, keys=0, timp=47),
                 arp=["fingerpick", "slow", "up8"], bass=["halves", "walk", "bounce"], perc=["shaker", "soft"],
                 keys=["arp", "sparse"], mel_reg=(69, 88), mel_p=0.5, extra_style="swell"),
    "triumph": dict(scale=MAJOR, tempo=100, key="D", cad=True,
                    progs=[P("0 3 4 0"), P("5 3 0 4"), P("0 4 5 3"), P("3 4 0 0:7")],
                    prog=dict(pad=48, bass=33, arp=0, mel=60, extra=61, keys=0, timp=47),
                    arp=["up8", "pulse8", "slow"], bass=["pulse", "halves", "bounce"], perc=["march", "soft", "tamb"],
                    keys=["stab", "arp"], mel_reg=(64, 86), mel_p=0.6, extra_style="brass"),
    "sneaky": dict(scale=DORIAN, tempo=88, key="F", cad=False,
                   progs=[P("0 6 0 6"), P("0 3 6 0"), P("0:7 6 3:7 6")],
                   prog=dict(pad=89, bass=33, arp=45, mel=71, extra=12, keys=0, timp=47),
                   arp=["offbeat", "sparse", "pizz"], bass=["off", "walk", "halves"], perc=["claves", "soft", "none"],
                   keys=["sparse", "stab"], mel_reg=(62, 81), mel_p=0.4, extra_style="pizz"),
    "calm": dict(scale=MAJOR, tempo=68, key="F", cad=False,
                 progs=[P("0:7 3 0:9 4"), P("0 5:7 3:7 0"), P("3:7 0 3 4")],
                 prog=dict(pad=89, bass=32, arp=46, mel=10, extra=91, keys=0, timp=47),
                 arp=["slow", "sparse", "fingerpick"], bass=["long", "halves"], perc=["none"],
                 keys=["arp", "sparse"], mel_reg=(72, 91), mel_p=0.4, extra_style="swell"),
}
ALIASES = {"triumphant": "triumph", "mysterious": "mystery", "scary": "eerie", "happy": "playful",
           "suspense": "tense", "sorrow": "sad", "sorrowful": "sad", "cheerful": "playful"}
MOOD_NAMES = list(MOODS)


def canon(mood):
    m = (mood or "none").lower()
    m = ALIASES.get(m, m)
    return m if m in MOODS or m == "none" else "warm"


def parse_key(k):
    if not k: return None
    k = str(k).strip()
    m = re.match(r"^([A-Ga-g])([#b]?)", k)
    if not m: return None
    return KEYS.get((m.group(1) + m.group(2)).upper())


def tonic_midi(pc): return 48 + pc if pc <= 5 else 36 + pc


def key_name(pc): return ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"][pc]


# ---------------------------------------------------------------------------------------------- measuring
def analyze(path):
    """Loudness and true peak of a file via ffmpeg's ebur128 (the measuring tool the whole studio uses)."""
    r = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    s = r.stderr.split("Summary:")[-1]
    def g(pat):
        m = re.search(pat, s)
        return float(m.group(1)) if m else None
    return {"lufs": g(r"I:\s+(-?[\d.]+|-inf) LUFS"), "lra": g(r"LRA:\s+(-?[\d.]+) LU"), "true_peak": g(r"Peak:\s+(-?[\d.]+) dBFS")}


def analyze_array(x, sr=SR):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "a.wav"); sf.write(p, x.astype(np.float32), sr, subtype="FLOAT"); return analyze(p)


def db(v): return 20 * math.log10(max(float(v), 1e-9))


def mono(x): return x if x.ndim == 1 else x.mean(axis=1)


def longest_silence(x, sr=SR, thresh=-60.0, win=0.05):
    m = mono(x); n = int(sr * win); k = len(m) // n
    if k == 0: return 0.0
    r = 20 * np.log10(np.sqrt(np.mean(m[:k * n].reshape(k, n) ** 2, axis=1)) + 1e-9)
    best = cur = 0
    for v in r < thresh:
        cur = cur + 1 if v else 0; best = max(best, cur)
    return best * win


def band_levels(x, a, b, sr=SR):
    """RMS dB of x between a and b seconds."""
    m = mono(x)[int(a * sr):int(b * sr)]
    return db(np.sqrt(np.mean(m ** 2))) if len(m) else -120.0


def centroid(x, a, b, sr=SR):
    m = mono(x)[int(a * sr):int(b * sr)]
    if len(m) < 1024: return 0.0
    w = np.hanning(len(m)); S = np.abs(np.fft.rfft(m * w)); f = np.fft.rfftfreq(len(m), 1 / sr)
    return float((S * f).sum() / (S.sum() + 1e-12))


def sliding_min(a, w):
    """Minimum over a centred window of odd width w (van Herk), vectorised."""
    n = len(a); pad = w // 2
    ap = np.concatenate([np.full(pad, np.inf), a, np.full(pad + (-(n + 2 * pad) % w), np.inf)])
    B = ap.reshape(-1, w)
    fwd = np.minimum.accumulate(B, axis=1).reshape(-1)
    bwd = np.minimum.accumulate(B[:, ::-1], axis=1)[:, ::-1].reshape(-1)
    return np.minimum(bwd[:len(ap) - w + 1], fwd[w - 1:])[:n]


def limiter(x, ceil_db, look=0.005, sr=SR):
    """Look-ahead peak limiter: gain is the box-smoothed running minimum of what each sample needs, so it never
    exceeds the need and moves over about `look` seconds. x is (n, ch). Returns a new array."""
    c = 10 ** (ceil_db / 20)
    need = np.minimum(1.0, c / np.maximum(np.abs(x).max(axis=1), 1e-9))
    if need.min() >= 1.0: return x.copy()
    w = 2 * int(look * sr) + 1
    m = sliding_min(need, w)
    cs = np.concatenate([[0.0], np.cumsum(np.concatenate([np.full(w // 2, 1.0), m, np.full(w // 2, 1.0)]))])
    g = (cs[w:] - cs[:-w]) / w
    return (x * g[:len(x), None]).astype(x.dtype)


# ---------------------------------------------------------------------------------------------- bar grid
class Grid:
    """Piecewise-linear map between seconds and beats; segments end on anchors (lift cues)."""
    def __init__(self, anchors, total, bl0):
        pts = [0.0] + [a for a in sorted(anchors) if 0.5 < a < total - 0.5] + [total]
        self.segs, tb, self.max_stretch = [], 0, 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            n = max(1, int(round((b - a) / bl0))); bl = (b - a) / n
            self.segs.append((a, b, tb, n, bl)); tb += n
            self.max_stretch = max(self.max_stretch, abs(bl / bl0 - 1))
        self.tb = tb
        self.T = np.array([s[0] for s in self.segs] + [total]); self.B = np.array([s[2] for s in self.segs] + [tb], dtype=float)
        self.bars = []                                  # (start_beat, nbeats, start_s, end_s)
        for a, b, b0, n, bl in self.segs:
            k = 0
            while k < n:
                nb = min(4, n - k); self.bars.append((b0 + k, nb, a + k * bl, a + (k + nb) * bl)); k += nb
        self.bar_starts = [x[2] for x in self.bars]
    def t2b(self, t): return float(np.interp(t, self.T, self.B))
    def b2t(self, b): return float(np.interp(b, self.B, self.T))
    def beat_len(self, t):
        for a, b, b0, n, bl in self.segs:
            if t < b: return bl
        return self.segs[-1][4]
    def next_beat(self, t):
        b = self.t2b(t); k = math.ceil(b - 1e-6); return self.b2t(k)


def plan_music(plan):
    m = plan.get("music")
    if isinstance(m, str): m = {"sections": [{"mood": m, "at": "", "start": 0.0, "end": plan["duration"]}], "cues": []}
    return m


def default_cues(plan, m):
    cues = [dict(c) for c in (m.get("cues") or [])]
    narr = plan.get("narration") or []
    if not any(c["cue"] == "drop_out" for c in cues) and len(narr) > 1:
        cues.append({"cue": "drop_out", "t": narr[-2]["end"], "auto": True})
    if not any(c["cue"] == "end" for c in cues):
        last = narr[-1]["end"] if narr else plan["duration"] - 1.5
        cues.append({"cue": "end", "t": min(plan["duration"] - 0.5, last + 0.1), "auto": True})
    cues.sort(key=lambda c: c["t"])
    return cues


# ---------------------------------------------------------------------------------------------- composer
def chord_degs(deg, kind):
    return {"t": [deg, deg + 2, deg + 4], "7": [deg, deg + 2, deg + 4, deg + 6], "9": [deg, deg + 2, deg + 4, deg + 8],
            "s": [deg, deg + 1, deg + 4], "p": [deg, deg + 4]}.get(kind, [deg, deg + 2, deg + 4])


class Composer:
    def __init__(self, plan, seed=None, duration=None):
        self.plan = plan
        self.dur = duration or plan["duration"]
        m = plan_music(plan) or {}
        self.m = m
        self.seed = int(seed if seed is not None else (m.get("seed") or 1))
        secs = [dict(s) for s in (m.get("sections") or [])] or [{"mood": "warm", "start": 0.0, "end": self.dur}]
        for s in secs: s["mood"] = canon(s["mood"])
        first = next((s["mood"] for s in secs if s["mood"] != "none"), "warm")
        self.tonic_pc = parse_key(m.get("key")) if parse_key(m.get("key")) is not None else KEYS[MOODS[first]["key"].upper()]
        self.T0 = tonic_midi(self.tonic_pc)
        tempo = float(m.get("tempo") or MOODS[first]["tempo"])
        self.tempo = max(50.0, min(180.0, tempo))
        self.level_db = float(m.get("level") or 0.0)
        self.cues = default_cues(plan, m)
        lifts = [c["t"] for c in self.cues if c["cue"] == "lift"]
        self.grid = Grid(lifts, self.dur, 60.0 / self.tempo)
        g = self.grid
        # sections snapped to the bar line nearest their start
        snapped = []
        for i, s in enumerate(secs):
            st = 0.0 if i == 0 else min(g.bar_starts, key=lambda x: abs(x - s["start"]))
            snapped.append({"mood": s["mood"], "start": st})
        merged = []
        for s in snapped:
            if merged and abs(merged[-1]["start"] - s["start"]) < 1e-6: merged[-1] = s
            else: merged.append(s)
        for a, b in zip(merged[:-1], merged[1:]): a["end"] = b["start"]
        merged[-1]["end"] = self.dur
        self.sections = merged
        self.rng = random.Random(self.seed * 7919 + 13)
        self._windows()
        self._intensity()

    # ---- silences
    def _windows(self):
        g = self.grid; self.silent, self.cut = [], []
        cues = self.cues; E = next((c["t"] for c in cues if c["cue"] == "end"), None); self.E = E
        for i, c in enumerate(cues):
            if c["cue"] == "drop_out":
                end = self.dur
                for d in cues[i + 1:]:
                    if d["t"] > c["t"] and d["cue"] in ("resume", "lift", "end"):
                        end = g.next_beat(d["t"]) if d["cue"] == "resume" else d["t"]; break
                self.silent.append((c["t"], end))
        for s in self.sections:
            if s["mood"] == "none": self.silent.append((s["start"], s["end"]))
        if E is not None:
            bl = g.beat_len(E)
            self.cut.append((E - bl, E - 0.001)); self.cut.append((E - 0.001, self.dur + 1))
        self.silent.sort()

    def blocked(self, t):
        for a, b in self.silent + self.cut:
            if a - 1e-6 <= t < b - 1e-6: return True
        return False

    def next_block(self, t):
        nxt = [a for a, b in self.silent + self.cut if a > t]
        return min(nxt) if nxt else self.dur

    def in_silence(self, t): return any(a - 1e-6 <= t < b - 1e-6 for a, b in self.silent)

    # ---- story intensity
    def _intensity(self):
        pts = [(0.0, 0.30)]
        lifts = [c["t"] for c in self.cues if c["cue"] == "lift"]
        end = self.E or self.dur
        if lifts:
            pts += [(lifts[0] - 0.01, 0.74)]
            for k, L in enumerate(lifts):
                pts += [(L, 0.96), (L + 22, 0.82)]
                if k + 1 < len(lifts): pts += [(lifts[k + 1] - 0.01, 0.78)]
            # the bed climbs from the hook toward the first lift
            pts += []
        else:
            pts += [(0.85 * end, 0.82)]
        for c in self.cues:
            if c["cue"] == "resume": pts += [(c["t"], 0.38), (c["t"] + 20, 0.74)]
        self.builds = []
        sorted_cues = sorted(self.cues, key=lambda c: c["t"])
        for i, c in enumerate(sorted_cues):
            if c["cue"] == "build":
                nxt = next((d["t"] for d in sorted_cues[i + 1:] if d["t"] > c["t"]), self.dur)
                self.builds.append((c["t"], nxt)); pts += [(c["t"], 0.55), (nxt - 0.01, 1.0)]
        bl4 = 4 * self.grid.beat_len(0)
        for L in lifts:                                 # automatic one-bar roll into every lift
            if not any(abs(b[1] - L) < 1.0 for b in self.builds): self.builds.append((max(0, L - bl4), L))
        pts.sort(key=lambda p: p[0])
        xs, ys = [], []
        for t, v in pts:
            if xs and t <= xs[-1]: t = xs[-1] + 1e-3
            xs.append(t); ys.append(v)
        self._ix, self._iy = np.array(xs), np.array(ys)

    def inten(self, t): return float(np.interp(t, self._ix, self._iy))

    # ---- note sink
    def add(self, ch, t, dur, pitch, vel, force=False, jitter=True):
        pitch = int(pitch)
        if not 0 <= pitch <= 127: return
        if jitter:
            j = max(-0.014, min(0.014, self.rng.gauss(0, 0.006)))
            if any(abs(b - t) < 0.002 for a, b in self.silent): j = abs(j)
            t += j
        vel = int(max(1, min(118, vel + (self.rng.gauss(0, 3) if jitter else 0))))
        if not force:
            if self.blocked(t): return
            off = min(t + dur, self.next_block(t) - 0.01)
        else:
            off = t + dur
        if off - t < 0.03: return
        self.notes.append((t, off, ch, pitch, vel))

    def cc(self, t, ch, num, val): self.ccs.append((t, ch, num, int(max(0, min(127, val)))))

    # ---- pitch helpers
    def dp(self, scale, d): return self.T0 + scale[d % 7] + 12 * (d // 7)

    def to_range(self, p, lo, hi):
        while p < lo: p += 12
        while p > hi: p -= 12
        return p

    def voice(self, scale, degs, lo, hi, prev):
        pcs = [self.dp(scale, d) % 12 for d in degs]
        center = (sum(prev) / len(prev)) if prev else (lo + hi) / 2
        out = []
        for pc in pcs:
            c = [n for n in range(lo, hi + 1) if n % 12 == pc]
            out.append(min(c, key=lambda n: abs(n - center)) if c else self.to_range(pc + 48, lo, hi))
        return sorted(out)

    # ---- the piece
    def compose(self):
        self.notes, self.ccs, self.programs = [], [], []
        g = self.grid
        prev_voice, prev_key = {}, None
        phrase_cache = {}
        end = self.E
        for bi, (b0, nb, t0, t1) in enumerate(g.bars):
            sec = next((s for s in self.sections if s["start"] - 1e-6 <= t0 < s["end"] - 1e-6), self.sections[-1])
            mood = sec["mood"]
            if mood == "none": continue
            M = MOODS[mood]; scale = M["scale"]
            si = self.sections.index(sec)
            first_bar_of_sec = abs(t0 - sec["start"]) < 1e-6
            if first_bar_of_sec:
                for ch, key in ((PAD, "pad"), (BASS, "bass"), (ARP, "arp"), (MEL, "mel"), (EXTRA, "extra"), (KEYS_CH, "keys"), (TIMP, "timp")):
                    self.programs.append((t0, ch, M["prog"][key]))
            sec_bars = sum(1 for x in g.bars if sec["start"] - 1e-6 <= x[2] < t0 - 1e-6)
            j = sec_bars; block = j // 8
            i = self.inten(t0)
            bl = (t1 - t0) / nb
            vs = 0.40 + 0.80 * i
            r = random.Random(self.seed * 1000003 + si * 9176 + block * 131 + 7)
            pick = lambda lst, off: lst[(block + si * 3 + off + self.seed) % len(lst)]
            prog = M["progs"][(block + si + self.seed) % len(M["progs"])]
            chords = prog[j % len(prog)]
            if M["cad"] and j % 8 == 7: chords = [(4, "t")]
            seglen = nb / len(chords)
            is_lift_bar = any(c["cue"] == "lift" and abs(c["t"] - t0) < 0.002 for c in self.cues)
            in_build = next((b for b in self.builds if t1 > b[0] + 1e-6 and t0 < b[1] - 1e-6 and t0 >= b[1] - 8 * bl), None)
            arp_style = pick(M["arp"], 0) if i >= 0.42 else "sparse"
            if i < 0.25: arp_style = "sparse"
            bass_style = pick(M["bass"], 1)
            perc_style = pick(M["perc"], 2)
            keys_style = pick(M["keys"], 3)
            for ci, (deg, kind) in enumerate(chords):
                s0 = t0 + ci * seglen * bl; L = seglen
                degs = chord_degs(deg, kind)
                pv = self.voice(scale, degs, 48, 71, prev_voice.get("pad"))
                prev_voice["pad"] = pv
                tl = L * bl
                # pad
                for p in pv:
                    self.add(PAD, s0, tl * 1.04, p, 40 * vs + 6)
                # bass
                root = self.to_range(self.dp(scale, deg), 33, 50); fifth = self.to_range(self.dp(scale, deg + 4), 33, 52)
                if i >= 0.34:
                    self.bass(s0, L, bl, root, fifth, bass_style, 74 * vs)
                # keys
                if i >= 0.40:
                    self.keys(s0, L, bl, scale, degs, keys_style, 58 * vs, ci)
                # arpeggio / pluck
                self.arp(s0, L, bl, scale, degs, arp_style, 60 * vs, r)
                # strings / brass / texture
                if i >= 0.62 or (is_lift_bar and ci == 0):
                    ev = [self.to_range(self.dp(scale, d), 45, 66) for d in degs]
                    dv = 30 * vs + 8
                    for p in ev: self.add(EXTRA, s0, tl * 1.02, p, dv)
                    if i >= 0.9:
                        self.add(EXTRA, s0, tl * 1.02, ev[0] + 12, dv - 6)
                        self.add(PAD, s0, tl * 1.04, pv[-1] + 12 if pv[-1] + 12 <= 96 else pv[-1], 34 * vs)
            # percussion
            if i >= 0.5 and not in_build:
                self.perc(t0, nb, bl, perc_style, vs, j)
            # melody: one phrase per 4 bars
            if j % 4 == 0 and r.random() < M["mel_p"] * (0.5 + i) and i >= 0.28:
                self.melody(bi, t0, bl, scale, M, prog, j, r, i, vs, phrase_cache, si, block)
            # lift accents
            if is_lift_bar:
                self.add(DRUM, t0, 1.5, CRASH, 62, jitter=False)
                self.add(TIMP, t0, 1.2, self.to_range(self.dp(scale, 0), 36, 47), 78, jitter=False)
                self.add(KEYS_CH, t0, bl * 3.5, self.to_range(self.dp(scale, 0), 72, 84), 50, jitter=False)
        # automatic / explicit builds: snare roll and a reverse-cymbal swell
        for (a, b) in self.builds:
            if b - a < 0.3: continue
            if self.in_silence(a) and self.in_silence(b - 0.01): continue
            roll_a = max(a, b - 2 * 4 * g.beat_len(b - 0.01))
            n = int((b - roll_a) / (g.beat_len(b - 0.01) / 4))
            for k in range(n):
                f = k / max(1, n - 1)
                self.add(DRUM, roll_a + k * (b - roll_a) / n, 0.1, SNARE, 22 + 52 * f, jitter=False)
            self.add(RISER, roll_a, b - roll_a, 60, 60, jitter=False)
            for q in range(9): self.cc(roll_a + (b - roll_a) * q / 8, RISER, 11, 30 + 97 * (q / 8) ** 1.5)
            self.programs.append((0.0, RISER, 119)) if not any(p[1] == RISER for p in self.programs) else None
        self.stings_and_end()
        return self

    # ---- layers
    def bass(self, s0, L, bl, root, fifth, style, v):
        oct_ = root + 12 if root + 12 <= 52 else root
        pats = {"long": [(0, L * 0.96, root, 0.85)],
                "halves": [(0, 2, root, 1.0), (2, 2, fifth, 0.8)],
                "walk": [(0, 1, root, 1.0), (1.5, 0.5, root, 0.6), (2, 1, fifth, 0.85), (3, 1, oct_, 0.75)],
                "bounce": [(0, 1.2, root, 1.0), (1.5, 0.5, oct_, 0.6), (2, 1, fifth, 0.85), (3, 0.8, root, 0.7)],
                "pulse": [(k * 0.5, 0.4, root, 1.0 if k % 2 == 0 else 0.62) for k in range(8)],
                "off": [(0, 0.8, root, 1.0), (2.5, 0.8, fifth, 0.7)]}[style]
        for off, d, p, f in pats:
            if off < L: self.add(BASS, s0 + off * bl, min(d, L - off) * bl * 0.95, p, v * f)

    def keys(self, s0, L, bl, scale, degs, style, v, ci):
        pcs = [self.to_range(self.dp(scale, d), 55, 79) for d in degs]
        if style == "stab":
            for off in (0, 1.5, 2.5):
                if off < L:
                    for p in pcs: self.add(KEYS_CH, s0 + off * bl, 0.4 * bl, p, v * (0.9 if off else 1.0))
        elif style == "arp":
            for k, off in enumerate((0, 1, 2, 3)):
                if off < L: self.add(KEYS_CH, s0 + off * bl, 1.2 * bl, pcs[k % len(pcs)] + (12 if k == 3 else 0), v * 0.85)
        else:
            if L >= 2:
                for p in pcs[:3]: self.add(KEYS_CH, s0, min(L, 4) * bl * 0.95, p, v * 0.6)

    def arp(self, s0, L, bl, scale, degs, style, v, r):
        base = [self.to_range(self.dp(scale, d), 60, 84) for d in degs]
        base.sort()
        up = base + [base[0] + 12]
        pats = {"sparse": [(0, 3, 0), (2.5 if L > 2.5 else 1, 2, 2)],
                "slow": [(k, 1.6, k % len(up)) for k in range(4)],
                "up8": [(k * 0.5, 0.5, [0, 1, 2, 3, 2, 1, 2, 1][k % 8] % len(up)) for k in range(8)],
                "pulse8": [(k * 0.5, 0.35, [0, 0, 2, 0][k % 4] % len(up)) for k in range(8)],
                "offbeat": [(k + 0.5, 0.4, (k + 1) % len(up)) for k in range(4)],
                "fingerpick": [(0, 1.0, 0), (0.75, 0.8, 1), (1.5, 0.8, 2), (2, 1.0, 3 % len(up)), (2.75, 0.8, 2), (3.5, 0.5, 1)],
                "pizz": [(0, 0.3, 0), (1.5, 0.3, 2), (2.5, 0.3, 1), (3, 0.3, 2)]}[style]
        for off, d, k in pats:
            if off < L:
                self.add(ARP, s0 + off * bl, d * bl, up[k % len(up)], v * (1.0 if off % 1 == 0 else 0.8))

    def perc(self, t0, nb, bl, style, vs, j):
        ev = []
        def row(note, beats, v): ev.extend((b, note, v) for b in beats if b < nb)
        if style == "shaker": row(SHAKER, [x * 0.5 for x in range(8)], 26); row(KICK, [0, 2.5], 46)
        elif style == "claves": row(CLAVES, [0.5, 1.5, 2.5, 3.25], 40); row(SIDE, [1, 3], 30)
        elif style == "tamb": row(TAMB, [1, 3], 40); row(SHAKER, [x * 0.5 for x in range(1, 8, 2)], 22); row(KICK, [0], 44)
        elif style == "soft": row(SHAKER, [0, 1, 2, 3], 20); row(KICK, [0], 38)
        elif style == "heart": row(KICK, [0, 0.5], 42 if j % 2 == 0 else 34)
        elif style == "tick": row(PEDAL, [x * 0.5 for x in range(8)], 24); row(KICK, [0], 44)
        elif style == "march": row(KICK, [0, 2], 52); row(SNARE, [1, 3], 34); row(SHAKER, [x * 0.5 for x in range(8)], 20)
        for b, note, v in ev: self.add(DRUM, t0 + b * bl, 0.2, note, v * (0.55 + 0.6 * vs), jitter=True)

    def melody(self, bi, t0, bl, scale, M, prog, j, r, i, vs, cache, si, block):
        lo, hi = M["mel_reg"]
        if i >= 0.9: lo, hi = lo + 5, min(hi + 5, 100)
        key = (si, block)
        if key not in cache:
            rhy = [[(0, 2), (2.5, 1.5)], [(0.5, 1), (1.5, 0.5), (2, 2)], [(0, 3)], [(1, 1), (2, 1), (3, 1)], [(0, 1.5), (2, 2)], [(2, 1), (3, 1)]]
            cache[key] = [(r.choice(rhy), [r.choice([-2, -1, -1, 0, 1, 1, 2]) for _ in range(4)]) for _ in range(4)]
        motif = cache[key]
        d = 7 * 5 + [0, 2, 4][r.randint(0, 2)] - 1       # start degree near the register's middle
        state = {"d": d}
        for k in range(4):
            bj = bi + k
            if bj >= len(self.grid.bars): break
            b0, nb, s0, s1 = self.grid.bars[bj]
            if self.grid.bars[bj][2] >= self.sections[si]["end"] - 1e-6: break
            bar_bl = (s1 - s0) / nb
            chord = prog[(j + k) % len(prog)][0]; chord_tones = [chord[0] + o for o in (0, 2, 4)]
            rhy, steps = motif[k]
            for n, (off, dur) in enumerate(rhy):
                if off >= nb: continue
                state["d"] += steps[n % 4] if n else steps[0]
                pitch = self.dp(scale, state["d"])
                while pitch > hi: state["d"] -= 7; pitch = self.dp(scale, state["d"])
                while pitch < lo: state["d"] += 7; pitch = self.dp(scale, state["d"])
                if off % 2 == 0:                          # strong beat: lean to a chord tone
                    best = min((self.dp(scale, td + 7 * o) for td in chord_tones for o in range(-2, 8)
                                if lo <= self.dp(scale, td + 7 * o) <= hi), key=lambda p: abs(p - pitch), default=pitch)
                    pitch = best
                    state["d"] = min(range(-14, 70), key=lambda dd: abs(self.dp(scale, dd) - pitch))
                self.add(MEL, s0 + off * bar_bl, dur * bar_bl * 0.95, pitch, 50 * vs + 6)

    def stings_and_end(self):
        g = self.grid
        def mood_at(t):
            s = next((s for s in self.sections if s["start"] - 1e-6 <= t < s["end"] - 1e-6), self.sections[-1])
            return s["mood"] if s["mood"] != "none" else next(x["mood"] for x in self.sections if x["mood"] != "none")
        for c in self.cues:
            if c["cue"] == "sting":
                M = MOODS[mood_at(c["t"])]; sc = M["scale"]; t = c["t"]
                if self.in_silence(t): continue
                self.programs.append((max(0, t - 0.001), STING, 45))
                for d in (0, 4, 7):
                    self.add(STING, t, 0.35, self.to_range(self.dp(sc, d), 55, 79), 92, force=True, jitter=False)
                self.add(TIMP, t, 0.5, self.to_range(self.dp(sc, 0), 36, 47), 84, force=True, jitter=False)
                self.add(DRUM, t, 0.4, CRASH, 38, force=True, jitter=False)
            if c["cue"] == "resume":
                pass
        E = self.E
        if E is None: return
        mood = mood_at(E); M = MOODS[mood]; sc = M["scale"]
        bl = g.beat_len(E)
        silent_before = self.in_silence(E - bl - 0.01) or self.in_silence(E - 0.02)
        if not silent_before:                              # a V chord one beat before the end
            degs = chord_degs(4, "t")
            for p in self.voice(sc, degs, 55, 76, None): self.add(PAD, E - bl, bl * 0.97, p, 44, force=True)
            for p in self.voice(sc, degs, 55, 76, None): self.add(KEYS_CH, E - bl, bl * 0.9, p, 48, force=True)
            self.add(BASS, E - bl, bl * 0.95, self.to_range(self.dp(sc, 4), 33, 50), 62, force=True)
        ring = max(0.5, self.dur - E - 0.1)
        degs = [0, 2, 4]
        self.final_notes = []
        for p in self.voice(sc, degs, 55, 76, None):
            self.add(PAD, E, ring, p, 54, force=True, jitter=False); self.final_notes.append(p)
            self.add(EXTRA, E, ring, p - 12 if p - 12 >= 48 else p, 42, force=True, jitter=False)
        for p in self.voice(sc, degs, 60, 79, None): self.add(KEYS_CH, E, ring, p, 58, force=True, jitter=False)
        root = self.to_range(self.dp(sc, 0), 33, 50)
        self.add(BASS, E, ring, root, 66, force=True, jitter=False); self.final_notes.append(root)
        self.add(KEYS_CH, E, ring, root + 24 if root + 24 < 84 else root + 12, 46, force=True, jitter=False)
        self.final_mood = mood

    # ---- output
    def write_midi(self, path):
        g = self.grid
        mid = mido.MidiFile(type=0, ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
        ev = []
        for a, b, b0, n, bl in g.segs: ev.append((int(round(b0 * TPB)), -3, mido.MetaMessage("set_tempo", tempo=int(round(bl * 1e6)))))
        ev.append((0, -2, mido.MetaMessage("track_name", name="Loose Change Island score")))
        for ch in range(16):
            if ch == DRUM: continue
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=7, value=CH_VOL.get(ch, 90))))
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=10, value=CH_PAN.get(ch, 64))))
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=91, value=48)))
            ev.append((0, -1, mido.Message("control_change", channel=ch, control=93, value=0)))
        ev.append((0, -1, mido.Message("control_change", channel=DRUM, control=7, value=CH_VOL[DRUM])))
        for t, ch, prog in self.programs:
            if ch == DRUM: continue
            ev.append((max(0, int(round(g.t2b(t) * TPB)) - 2), -1, mido.Message("program_change", channel=ch, program=prog)))
        for t, ch, num, val in self.ccs:
            ev.append((int(round(g.t2b(t) * TPB)), -1, mido.Message("control_change", channel=ch, control=num, value=val)))
        for t, off, ch, p, v in self.notes:
            a = int(round(g.t2b(max(0, t)) * TPB)); b = max(a + 6, int(round(g.t2b(off) * TPB)))
            ev.append((a, 2, mido.Message("note_on", channel=ch, note=p, velocity=v)))
            ev.append((b, 1, mido.Message("note_off", channel=ch, note=p, velocity=0)))
        endtick = int(round(g.t2b(self.dur) * TPB))
        ev.append((endtick, 9, mido.MetaMessage("end_of_track")))
        ev.sort(key=lambda e: (e[0], e[1]))
        last = 0
        for tick, _, msg in ev:
            msg.time = tick - last; last = tick; tr.append(msg)
        mid.save(path)


# ---------------------------------------------------------------------------------------------- rendering
def fluid_render(mid_path, wav_path):
    if not shutil.which("fluidsynth"): raise RuntimeError("fluidsynth is not installed")
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.8", "-r", str(SR), "-o", "synth.reverb.room-size=0.45",
                    "-o", "synth.reverb.level=0.5", "-o", "synth.chorus.active=0", "-F", wav_path, SF2, mid_path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)


def envelope(comp, n):
    """Per-sample gain: silence windows, and the ring-out to silence after the end cue."""
    env = np.ones(n, dtype=np.float32)
    for a, b in comp.silent:
        ia, ib = int(a * SR), min(n, int(b * SR))
        fa = min(int(0.18 * SR), max(0, ib - ia))
        ramp = 0.5 * (1 + np.cos(np.linspace(0, np.pi, fa, endpoint=False)))
        seg = np.zeros(ib - ia, dtype=np.float32); seg[:fa] = ramp
        env[ia:ib] *= seg
    if comp.E is not None:
        E = comp.E; stop = comp.dur - 0.2
        start = min(E + 0.45, stop - 0.3)
        i0, i1 = int(start * SR), int(stop * SR)
        if i1 > i0:
            env[i0:i1] *= (0.5 * (1 + np.cos(np.linspace(0, np.pi, i1 - i0)))) ** 2
        env[i1:] = 0
    return env


def make(plan, out_dir, force=False, name="music", quiet=False):
    """Compose, render, post-process. Returns the report dict."""
    frames = plan["frames"]; n = frames * SPF; dur = frames / 30.0
    m = plan_music(plan)
    os.makedirs(out_dir, exist_ok=True)
    wav = os.path.join(out_dir, name + ".wav"); mid = os.path.join(out_dir, name + ".mid"); js = os.path.join(out_dir, name + ".json")
    stamp = hashlib.sha1(json.dumps([m, plan.get("duration"), frames, [x["end"] for x in plan.get("narration", [])][-2:], "v3"], sort_keys=True).encode()).hexdigest()
    if not force and os.path.exists(js) and os.path.exists(wav):
        old = json.load(open(js))
        if old.get("stamp") == stamp: return old
    if isinstance(m, dict) and m.get("sections") and all(canon(x["mood"]) == "none" for x in m["sections"]): m = None
    if m is None:
        sf.write(wav, np.zeros((n, 2), dtype=np.float32), SR, subtype="PCM_16")
        rep = {"stamp": stamp, "silent": True, "samples": n}; json.dump(rep, open(js, "w"), indent=1); return rep
    comp = Composer(dict(plan, duration=dur)).compose()
    comp.write_midi(mid)
    with tempfile.TemporaryDirectory() as d:
        raw = os.path.join(d, "raw.wav"); fluid_render(mid, raw)
        x, sr = sf.read(raw, dtype="float32", always_2d=True)
    assert sr == SR
    x = x[:n] if len(x) >= n else np.vstack([x, np.zeros((n - len(x), 2), dtype=np.float32)])
    x = x * envelope(comp, n)[:, None]
    rep = finish(x, comp, wav, n)
    rep.update(stamp=stamp, mid=os.path.basename(mid))
    json.dump(rep, open(js, "w"), indent=1)
    return rep


def finish(x, comp, wav, n):
    """One fixed gain to -20 LUFS (plus plan level), a look-ahead peak limiter at -3.3 dBFS; writes 16 bit.
    The gain is searched, not ridden: the same number is applied to every sample."""
    a = analyze_array(x)
    gain = (-20.0 - a["lufs"]) if a["lufs"] and a["lufs"] > -70 else 0.0
    target = -20.0 + comp.level_db
    y = x
    for _ in range(4):
        y = limiter(np.clip(x * (10 ** (gain / 20)), -50, 50), -3.3)
        l = analyze_array(y)["lufs"]
        if l is None or abs(l - target) < 0.15: break
        gain += target - l
    y = np.clip(y, -1, 1); peak_cut = 0.0
    sf.write(wav, y, SR, subtype="PCM_16")
    z, _ = sf.read(wav, dtype="float32", always_2d=True)
    m = analyze(wav)
    g = comp.grid
    cues = []
    for c in comp.cues:
        t = c["t"]
        if c["cue"] == "resume": t = g.next_beat(t)
        cues.append({"cue": c["cue"], "asked": c["t"], "landed": round(t, 4), "on_bar_line": any(abs(s - t) < 0.002 for s in g.bar_starts)})
    return {"tempo": round(comp.tempo, 2), "key": key_name(comp.tonic_pc), "seed": comp.seed, "bars": len(g.bars),
            "max_stretch_pct": round(100 * g.max_stretch, 2),
            "sections": [{"mood": s["mood"], "start": round(s["start"], 3), "end": round(s["end"], 3)} for s in comp.sections],
            "cues": cues, "lufs": m["lufs"], "true_peak": m["true_peak"], "peak_db": round(db(np.abs(z).max()), 2),
            "gain_db": round(gain + peak_cut, 2), "samples": int(len(z)), "licence": FONT_LICENCE}


# ---------------------------------------------------------------------------------------------- self-test
def midi_stats(mid_path, sections, tonic_pc, n_bars, dur):
    """Independent check from the .mid: share of pitched notes in key, notes per bar, resolution of the ending."""
    m = mido.MidiFile(mid_path)
    tempo, tick, t = 500000, 0, 0.0
    # build tempo map
    tm = [(0, 0.0, 500000)]
    cur_t = 0.0; cur_tick = 0; cur_tempo = 500000
    notes = []
    for msg in m.tracks[0]:
        tick += msg.time; cur_t += mido.tick2second(msg.time, TPB, cur_tempo)
        if msg.type == "set_tempo": cur_tempo = msg.tempo
        if msg.type == "note_on" and msg.velocity > 0: notes.append((cur_t, msg.channel, msg.note, tick))
    pitched = [x for x in notes if x[1] not in (DRUM, RISER)]
    ok = 0
    for t, ch, p, _ in pitched:
        s = next((s for s in reversed(sections) if t >= s["start"] - 0.03), sections[0])   # a note may be humanised up to 14 ms early
        sc = MOODS[s["mood"]]["scale"] if s["mood"] in MOODS else MAJOR
        if (p - tonic_pc) % 12 in sc: ok += 1
    share = ok / max(1, len(pitched))
    lastt = max(x[0] for x in pitched)
    final = [x for x in pitched if abs(x[0] - lastt) < 0.03]
    last_mood = next((s["mood"] for s in sections if s["start"] - 0.05 <= lastt < s["end"] + 0.05), sections[-1]["mood"])
    sc = MOODS[last_mood]["scale"]
    triad = {(tonic_pc + sc[0]) % 12, (tonic_pc + sc[2]) % 12, (tonic_pc + sc[4]) % 12}
    pcs = {x[2] % 12 for x in final}
    low = min(x[2] for x in final) % 12
    return {"final_t": lastt, "in_key": share, "notes": len(notes), "pitched": len(pitched), "notes_per_bar": len(notes) / max(1, n_bars),
            "resolves_on_tonic": bool(pcs <= triad and low == tonic_pc % 12 and pcs == triad), "final_pcs": sorted(pcs)}


def synthetic_plan(mood, dur, cues=None, sections=None, tempo=None, key=None, seed=1):
    frames = int(round(dur * 30))
    secs = sections or [{"mood": mood, "start": 0.0, "end": dur}]
    cs = cues or [{"cue": "lift", "t": round(dur * 0.5, 3)}, {"cue": "end", "t": round(dur - 1.6, 3)}]
    return {"id": "selftest", "frames": frames, "duration": frames / 30.0,
            "music": {"tempo": tempo, "key": key, "seed": seed, "level": 0.0, "sections": secs, "cues": cs},
            "narration": [{"end": dur - 1.7}]}


def cue_tests(plan, rep, wav):
    x, _ = sf.read(wav, dtype="float32", always_2d=True)
    res = {}
    for c in rep["cues"]:
        t = c["landed"]
        if c["cue"] == "lift":
            b = band_levels(x, max(0, t - 4), t); a = band_levels(x, t, t + 4)
            res["lift"] = {"t": t, "rms_before": round(b, 1), "rms_after": round(a, 1), "gain_db": round(a - b, 1),
                           "centroid_before": round(centroid(x, max(0, t - 4), t)), "centroid_after": round(centroid(x, t, t + 4)),
                           "on_bar_line": c["on_bar_line"]}
        if c["cue"] == "drop_out":
            seg = mono(x)[int((t + 0.25) * SR):int((t + 0.5) * SR)]
            res["drop_out"] = {"t": t, "max_dbfs_0.25_to_0.5s_after": round(db(np.abs(seg).max()), 1)}
        if c["cue"] == "end":
            tail = mono(x)[-int(0.15 * SR):]
            res["end"] = {"t": t, "last_0.15s_max_dbfs": round(db(np.abs(tail).max()), 1)}
            # audio attack: highpass at 1.5 kHz, 2 ms windows, biggest jump against the 10 ms before, within 80 ms of the cue
            m = mono(x); a0 = int((t - 0.08) * SR); seg = m[a0:a0 + int(0.16 * SR)].astype(np.float64)
            F = np.fft.rfft(seg); F[np.fft.rfftfreq(len(seg), 1 / SR) < 1500] = 0; h = np.fft.irfft(F, len(seg))
            w = int(0.002 * SR); k = len(h) // w; e = np.sqrt((h[:k * w].reshape(k, w) ** 2).mean(axis=1)) + 1e-7
            r = [e[q] / e[q - 5:q].mean() for q in range(5, k)]; j = 5 + int(np.argmax(r))
            res["end"]["attack_offset_ms"] = round(((a0 + j * w) / SR - t) * 1000, 1)
    return res


def selftest(out=None):
    out = out or os.path.join(ROOT, "out", "selftest", "music"); os.makedirs(out, exist_ok=True)
    rows = []
    jobs = [(m, synthetic_plan(m, 45.0, seed=3)) for m in MOOD_NAMES]
    dur = 170.0
    sec = [{"mood": "playful", "start": 0.0}, {"mood": "mystery", "start": 28.0}, {"mood": "tense", "start": 55.0},
           {"mood": "triumph", "start": 98.0}, {"mood": "sad", "start": 130.0}]
    for a, b in zip(sec[:-1], sec[1:]): a["end"] = b["start"]
    sec[-1]["end"] = dur
    cues = [{"cue": "sting", "t": 55.0}, {"cue": "build", "t": 88.0}, {"cue": "lift", "t": 98.37}, {"cue": "drop_out", "t": 148.2},
            {"cue": "end", "t": 168.2}]
    jobs.append(("cue-mapped 170 s", synthetic_plan("playful", dur, cues=cues, sections=sec, seed=5)))
    for name, plan in jobs:
        d = os.path.join(out, name.replace(" ", "_")); rep = make(plan, d, force=True)
        wav = os.path.join(d, "music.wav"); x, _ = sf.read(wav, dtype="float32", always_2d=True)
        comp_secs = rep["sections"]
        st = midi_stats(os.path.join(d, "music.mid"), comp_secs, parse_key(plan["music"]["key"]) if parse_key(plan["music"]["key"]) is not None else KEYS[MOODS[canon(comp_secs[0]["mood"])]["key"].upper()], rep["bars"], plan["duration"])
        ct = cue_tests(plan, rep, wav)
        endc = next((c for c in rep["cues"] if c["cue"] == "end"), None)
        if endc: ct["end"]["midi_final_chord_error_ms"] = round((st["final_t"] - endc["landed"]) * 1000, 1)
        rows.append({"name": name, "lufs": rep["lufs"], "true_peak": rep["true_peak"], "in_key": round(st["in_key"], 4),
                     "notes_per_bar": round(st["notes_per_bar"], 1), "longest_silence_s": round(longest_silence(x), 2),
                     "resolves": st["resolves_on_tonic"], "tempo": rep["tempo"], "key": rep["key"], "stretch_pct": rep["max_stretch_pct"],
                     "cues": ct})
    print("%-18s %7s %7s %7s %9s %8s %9s %7s %7s" % ("render", "LUFS", "TP dBFS", "in key", "notes/bar", "silence", "resolves", "tempo", "stretch"))
    for r in rows:
        print("%-18s %7.1f %7.1f %6.1f%% %9.1f %7.2fs %9s %7.1f %6.2f%%" % (r["name"], r["lufs"], r["true_peak"], 100 * r["in_key"], r["notes_per_bar"],
              r["longest_silence_s"], "yes" if r["resolves"] else "NO", r["tempo"], r["stretch_pct"]))
    print("\ncue checks:")
    for r in rows:
        c = r["cues"]; bits = []
        if "lift" in c: bits.append("lift %+.1f dB (%.0f -> %.0f Hz centroid, bar line %s)" % (c["lift"]["gain_db"], c["lift"]["centroid_before"], c["lift"]["centroid_after"], c["lift"]["on_bar_line"]))
        if "drop_out" in c: bits.append("drop_out max %.0f dBFS at +0.25..0.5 s" % c["drop_out"]["max_dbfs_0.25_to_0.5s_after"])
        if "end" in c: bits.append("end: midi chord %+.1f ms, audio attack %+.0f ms, last 0.15 s max %.0f dBFS" % (c["end"]["midi_final_chord_error_ms"], c["end"]["attack_offset_ms"], c["end"]["last_0.15s_max_dbfs"]))
        print("  %-18s %s" % (r["name"], "; ".join(bits)))
    json.dump(rows, open(os.path.join(out, "selftest.json"), "w"), indent=1)
    return rows


# ---------------------------------------------------------------------------------------------- pictures
def spec_rows(rows, path, width=1400, row_h=150):
    """rows = [(label, mono array)]; writes one PNG with a waveform strip and a spectrogram per row (numpy + PIL)."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (width, row_h * len(rows)), (20, 24, 36)); dr = ImageDraw.Draw(img)
    for k, (label, x) in enumerate(rows):
        y0 = k * row_h; x = mono(x); n = len(x)
        step = max(1, n // width); env = np.abs(x[:step * width].reshape(-1, step)).max(axis=1)[:width]
        for i, v in enumerate(env): dr.line([(i, y0 + 30 - int(28 * v)), (i, y0 + 30 + int(28 * v))], fill=(120, 200, 190))
        nfft = 2048; hop = max(nfft // 2, n // width); fr = []
        win = np.hanning(nfft)
        for i in range(width):
            a = min(i * hop, max(0, n - nfft)); seg = x[a:a + nfft]
            if len(seg) < nfft: seg = np.pad(seg, (0, nfft - len(seg)))
            fr.append(np.abs(np.fft.rfft(seg * win)))
        S = 20 * np.log10(np.array(fr).T + 1e-6)
        fbin = np.fft.rfftfreq(nfft, 1 / SR); rows_f = np.geomspace(60, 12000, row_h - 70)
        idx = np.searchsorted(fbin, rows_f)[::-1]
        pic = S[idx]; pic = np.clip((pic - (S.max() - 80)) / 80, 0, 1)
        rgb = np.stack([pic * 255, (pic ** 1.6) * 220, 90 + pic * 120 - (pic ** 2) * 90], axis=2).astype(np.uint8)
        img.paste(Image.fromarray(rgb), (0, y0 + 64))
        dr.text((6, y0 + 2), label, fill=(255, 255, 255))
        for f in (100, 300, 1000, 3000, 10000):
            yy = y0 + 64 + (row_h - 70) - int((math.log(f / 60) / math.log(12000 / 60)) * (row_h - 70))
            dr.line([(0, yy), (14, yy)], fill=(255, 255, 255)); dr.text((16, yy - 5), "%dHz" % f, fill=(255, 255, 255))
    img.save(path)


def auditions():
    out = os.path.join(ROOT, "out", "auditions", "music"); os.makedirs(out, exist_ok=True)
    rows = []
    for m in MOOD_NAMES:
        plan = synthetic_plan(m, 30.0, seed=2); d = os.path.join(ROOT, "build", "_music_auditions", m)
        make(plan, d, force=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(d, "music.wav"), "-b:a", "128k", os.path.join(out, m + ".mp3")], check=True)
        x, _ = sf.read(os.path.join(d, "music.wav"), dtype="float32", always_2d=True); rows.append((m, mono(x)))
    spec_rows(rows, os.path.join(out, "sheet.png"), row_h=140)
    print("wrote", out)


def main(argv):
    if "--selftest" in argv: selftest(); return 0
    if "--auditions" in argv: auditions(); return 0
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__); return 2
    plan_path = args[0]; plan = json.load(open(plan_path))
    folder = os.path.dirname(os.path.abspath(plan_path))
    rep = make(plan, folder, force="--force" in argv)
    print("music: key %s, %s bpm, %.1f LUFS, peak %.1f dBFS, %d bars" % (rep.get("key"), rep.get("tempo"), rep.get("lufs") or 0, rep.get("peak_db") or 0, rep.get("bars") or 0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
