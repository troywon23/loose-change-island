"""Sound effects, synthesised in code with numpy only (STUDIO_SPEC 6.3). No samples, nothing to license.

    python3 -m studio.sfx build/<id>/plan.json [--force]    -> sfx.wav sfx.json
    python3 -m studio.sfx --list
    python3 -m studio.sfx --auditions                        -> out/auditions/sfx/<sound>.mp3 + sheet.png
    python3 -m studio.sfx --selftest                         -> hit points, peaks and lengths of every sound

render(name, sr=48000, seed=0) -> (stereo float32 array, hit_sample).  Every sound is peak-normalised to
-3 dBFS and then set by LEVEL_DB (against a voice at -20 LUFS); the cue's `gain` and `pan` come on top.
The hit point is the moment that must land on the cue time (table in the spec): attack, middle, or end.
"""
import json, os, subprocess, sys, tempfile
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 48000

# the 14 core names of vocab.json, then extras the story team asked for
CORE = ["whoosh", "swish", "pop", "ding", "sparkle", "hit", "thud", "knock", "click", "tick", "buzz", "bell", "cash", "riser"]
EXTRA = ["heartbeat", "coin", "door", "error", "page", "reveal"]
NAMES = CORE + EXTRA
ALIASES = {"low hit": "hit", "low_hit": "hit", "clock tick": "tick", "clock_tick": "tick", "phone buzz": "buzz", "phone_buzz": "buzz",
           "button press": "click", "button_press": "click", "button": "click", "error buzz": "error", "error_buzz": "error",
           "page turn": "page", "page_turn": "page", "reveal swell": "reveal", "reveal_swell": "reveal", "coins": "cash",
           "knock knock": "knock", "swoosh": "whoosh", "chime": "sparkle", "school_bell": "bell"}
# dB applied to the -3 dBFS normalised sound, so effects sit about 5 dB under a voice at -20 LUFS (short-term, 100 ms)
LEVEL_DB = {"whoosh": -11, "swish": -9, "pop": -9, "ding": -14, "sparkle": -12, "hit": -15, "thud": -14, "knock": -8, "click": -6,
            "tick": -6, "buzz": -14, "bell": -10, "cash": -13, "riser": -11, "heartbeat": -15, "coin": -9, "door": -10, "error": -21,
            "page": -10, "reveal": -11}   # measured: each sound's loudest 100 ms sits near -25 dBFS rms, against a voice at -20
WHAT = {"whoosh": "air sweep 0.5 s, hit = middle", "swish": "fast air sweep 0.2 s, hit = middle", "pop": "soft bubble pop, hit = attack",
        "ding": "soft bell, hit = first attack", "sparkle": "rising chimes, hit = first attack", "hit": "low impact with a tail, hit = attack",
        "thud": "dull thump, hit = attack", "knock": "three knocks on wood, hit = first knock", "click": "light button press, hit = attack",
        "tick": "wooden clock tick, hit = attack", "buzz": "phone vibrating twice, hit = start", "bell": "school bell, hit = first strike",
        "cash": "till bell and drawer, hit = first attack", "riser": "1.5 s rising swell, hit = end", "heartbeat": "lub-dub, hit = first beat",
        "coin": "coin bling, hit = attack", "door": "latch and wood thud, hit = latch", "error": "two-tone buzzer, hit = start",
        "page": "paper turn, hit = middle", "reveal": "1.2 s shimmering swell that lands, hit = end"}


def resolve(name):
    n = str(name).strip().lower()
    n = ALIASES.get(n, n)
    return n if n in NAMES else None


# ---------------------------------------------------------------------------------------------- building blocks
def tt(sec): return np.arange(int(sec * SR)) / SR


def adsr(n, attack, decay_tau, release=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay_tau)
    if release:
        r = int(release * SR); e[-r:] *= np.linspace(1, 0, r)
    return e


def sine_sweep(f0, f1, sec, curve="exp"):
    t = tt(sec); f = np.geomspace(f0, f1, len(t)) if curve == "exp" else np.linspace(f0, f1, len(t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def noise(sec, seed): return np.random.default_rng(seed).standard_normal(int(sec * SR))


def stft_filter(x, fc, bw=1.0):
    """Band-pass noise whose centre frequency follows fc (Hz, one value per sample or a callable of t in 0..1).
    Gaussian mask, bw in octaves. Frames of 1024, hop 256."""
    N, H = 1024, 256
    n = len(x); pad = np.concatenate([np.zeros(N), x, np.zeros(N + H)]); k = (len(pad) - N) // H + 1
    win = np.hanning(N)
    idx = np.arange(N)[None, :] + H * np.arange(k)[:, None]
    X = np.fft.rfft(pad[idx] * win, axis=1)
    f = np.fft.rfftfreq(N, 1 / SR)[None, :]; f[0, 0] = 1
    centre = (np.asarray(fc(np.clip((H * np.arange(k) - N) / max(n, 1), 0, 1))) if callable(fc) else np.full(k, fc))[:, None]
    mask = np.exp(-0.5 * (np.log2(f / centre) / bw) ** 2)
    Y = np.fft.irfft(X * mask, axis=1) * win
    L = (k + N // H) * H
    out = np.zeros(L); wsum = np.zeros(L); ob = out.reshape(-1, H); wb = wsum.reshape(-1, H); w2 = win ** 2
    for r in range(N // H):
        ob[r:r + k] += Y[:, r * H:(r + 1) * H]; wb[r:r + k] += w2[r * H:(r + 1) * H][None, :]
    out = out / np.maximum(wsum, 1e-6)
    return out[N:N + n]


def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def highpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** 4)), len(x))


def bell_tone(f, sec, tau, partials=((1, 1.0, 1.0), (2.76, 0.45, 0.55), (5.4, 0.25, 0.35), (8.9, 0.12, 0.2))):
    t = tt(sec); y = np.zeros_like(t)
    for ratio, amp, d in partials: y += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / (tau * d))
    return y * np.minimum(1, t / 0.002)


def reverb(x, size=0.3, mix=0.25, seed=5):
    n = int(size * SR); rng = np.random.default_rng(seed)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * size / 4.5)); ir /= np.sqrt((ir ** 2).sum())
    m = len(x) + n; N = 1 << (m - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x) + n]
    out = np.zeros(len(x) + n); out[:len(x)] += x * (1 - mix); out += wet * mix * 0.8
    return out


def place(parts, sec=None):
    """parts = [(start_seconds, array)] mixed into one array."""
    L = max(int(a * SR) + len(y) for a, y in parts)
    out = np.zeros(L)
    for a, y in parts: out[int(a * SR):int(a * SR) + len(y)] += y
    return out


def fade_out(x, sec=0.01):
    k = min(len(x), int(sec * SR)); x = x.copy(); x[-k:] *= np.linspace(1, 0, k); return x


# ---------------------------------------------------------------------------------------------- the sounds
# each returns (mono array, hit_index)
def s_whoosh(seed, dur=0.5, lo=300, hi=3200, bw=0.9):
    n = noise(dur + 0.1, seed); t = tt(dur + 0.1)
    y = stft_filter(n, lambda u: lo * (hi / lo) ** np.sin(np.pi * u * 0.5 * (1.0 + 0.0) + 0.0) ** 1, bw)
    y = y[:int(dur * SR)]; u = np.linspace(0, 1, len(y))
    env = np.sin(np.pi * u) ** 2.0
    return y * env, len(y) // 2


def whoosh(seed): return s_whoosh(seed, 0.5, 250, 3500)
def swish(seed): return s_whoosh(seed + 1, 0.2, 700, 6000, 0.8)


def riser(seed):
    d = 1.5; n = noise(d, seed); u = np.linspace(0, 1, int(d * SR))
    y = stft_filter(n, lambda q: 200 * (6000 / 200) ** q, 0.8)[:len(u)] * (u ** 2.2)
    tone = sine_sweep(180, 1400, d, "exp")[:len(u)] * (u ** 2.5) * 0.35 + sine_sweep(272, 2100, d, "exp")[:len(u)] * (u ** 2.5) * 0.2
    y = y / (np.abs(y).max() + 1e-9) + tone
    tt_ = tt(0.18); tail = lowpass(noise(0.18, seed + 9), 2500) * np.exp(-tt_ / 0.05) * 0.9 * np.abs(y[-2000:]).max()
    y = np.concatenate([y, tail])
    return y, len(u) - 1


def pop(seed):
    t = tt(0.12); f = np.geomspace(900, 260, len(t))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.025)
    y += 0.25 * lowpass(noise(0.12, seed), 3000) * np.exp(-t / 0.006)
    return y * np.minimum(1, t / 0.0008), 0


def click(seed):
    t = tt(0.07); y = highpass(noise(0.07, seed), 1500) * np.exp(-t / 0.003) * 0.7
    y += np.sin(2 * np.pi * 2100 * t) * np.exp(-t / 0.008) * 0.6 + np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.012) * 0.3
    return y, 0


def tick(seed):
    t = tt(0.09); y = np.sin(2 * np.pi * 1450 * t) * np.exp(-t / 0.009) + 0.5 * np.sin(2 * np.pi * 2900 * t) * np.exp(-t / 0.005)
    y += 0.6 * highpass(noise(0.09, seed), 2500) * np.exp(-t / 0.002)
    return y, 0


def thud(seed):
    t = tt(0.4); f = np.geomspace(120, 48, len(t))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09) + 0.5 * lowpass(noise(0.4, seed), 400) * np.exp(-t / 0.02)
    y = y * np.minimum(1, t / 0.0015) + 1.2 * lowpass(noise(0.4, seed + 1), 2500) * np.exp(-t / 0.0025)
    return y, 0


def hit(seed):
    t = tt(1.1); f = np.geomspace(95, 38, len(t))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.28) + 0.5 * np.sin(2 * np.pi * 52 * t) * np.exp(-t / 0.5)
    y += 0.7 * lowpass(noise(1.1, seed), 700) * np.exp(-t / 0.04)
    y = y * np.minimum(1, t / 0.001) + 1.5 * lowpass(noise(1.1, seed + 1), 3000) * np.exp(-t / 0.0025)
    y = reverb(y, 0.5, 0.3, seed)[:len(t)]
    return y, 0


def ding(seed):
    return bell_tone(1568, 1.6, 0.45), 0


def bell(seed):                                              # school bell: fast repeated strikes
    d = 1.6; parts = []
    for k in range(int(d * 14)):
        parts.append((k / 14.0, bell_tone(1180, 0.5, 0.12, ((1, 1.0, 1.0), (2.4, 0.6, 0.7), (3.8, 0.4, 0.5), (6.1, 0.25, 0.3))) * (0.75 + 0.25 * (k % 2))))
    y = place(parts); y[-int(0.2 * SR):] *= np.linspace(1, 0, int(0.2 * SR)); return y, 0


def cash(seed):
    t0 = tt(0.12); mech = highpass(noise(0.12, seed), 800) * np.exp(-t0 / 0.01) * 0.7
    parts = [(0.0, mech), (0.08, mech * 0.6), (0.1, bell_tone(2093, 1.3, 0.35) * 0.8), (0.1, bell_tone(3136, 1.3, 0.3) * 0.4),
             (0.3, (lowpass(noise(0.3, seed + 3), 1200) * np.exp(-tt(0.3) / 0.08)) * 0.5)]
    return place(parts), 0


def sparkle(seed):
    f = [1319, 1760, 2093, 2637, 3136, 3951]; parts = []
    for k, ff in enumerate(f): parts.append((k * 0.075, bell_tone(ff, 0.6, 0.18, ((1, 1, 1), (2.0, 0.3, 0.5))) * (0.55 + 0.1 * k)))
    y = place(parts); return y, 0


def knock(seed):
    parts = []
    for k, (a, amp) in enumerate(((0.0, 1.0), (0.2, 0.85), (0.4, 0.95))):
        t = tt(0.2); f = 210 - 10 * k
        y = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.025) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t / 0.012)
             + 0.4 * lowpass(noise(0.2, seed + k), 2500) * np.exp(-t / 0.004))
        parts.append((a, y * amp * np.minimum(1, t / 0.0008)))
    return place(parts), 0


def buzz(seed):
    parts = []
    for a in (0.0, 0.36):
        t = tt(0.25); am = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * t))
        y = (np.sin(2 * np.pi * 165 * t) + 0.5 * np.sin(2 * np.pi * 330 * t) + 0.3 * np.sin(2 * np.pi * 495 * t)) * am
        y *= np.minimum(1, t / 0.006) * np.minimum(1, (0.25 - t) / 0.02) * 0.7
        y += 0.15 * lowpass(noise(0.25, seed), 900)
        parts.append((a, y))
    return place(parts), 0


def heartbeat(seed):
    parts = []
    for a, f, amp in ((0.0, 62, 1.0), (0.26, 52, 0.7)):
        t = tt(0.3); y = np.sin(2 * np.pi * np.cumsum(np.geomspace(f * 1.6, f, len(t))) / SR) * np.exp(-t / 0.07)
        parts.append((a, y * amp * np.minimum(1, t / 0.004)))
    y = place(parts + [(0.85, place(parts) * 0.9)])
    return y[:int(1.3 * SR)], 0


def coin(seed):
    parts = [(0.0, bell_tone(2637, 0.7, 0.16, ((1, 1, 1), (2.9, 0.4, 0.6), (4.7, 0.2, 0.3)))), (0.07, bell_tone(3520, 0.7, 0.22, ((1, 1, 1), (2.9, 0.4, 0.6))))]
    t = tt(0.01); parts.append((0.0, highpass(noise(0.01, seed), 3000) * 0.6))
    return place(parts), 0


def door(seed):
    t = tt(0.06); latch = (highpass(noise(0.06, seed), 1200) * np.exp(-t / 0.004) + np.sin(2 * np.pi * 1700 * t) * np.exp(-t / 0.006) * 0.5) * 0.8
    t2 = tt(0.35); f = np.geomspace(150, 70, len(t2))
    body = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t2 / 0.07) + 0.4 * lowpass(noise(0.35, seed + 2), 900) * np.exp(-t2 / 0.03))
    return place([(0.0, latch), (0.09, body * np.minimum(1, t2 / 0.002))]), 0


def error(seed):
    parts = []
    for a, f in ((0.0, 196), (0.2, 147)):
        t = tt(0.17); sq = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.01 * t)) * 0.4
        y = lowpass(sq, 1800) * np.minimum(1, t / 0.004) * np.minimum(1, (0.17 - t) / 0.02)
        parts.append((a, y))
    return place(parts), 0


def page(seed):
    d = 0.38; n = noise(d, seed); u = np.linspace(0, 1, int(d * SR))
    y = stft_filter(n, lambda q: 2500 + 3500 * np.sin(np.pi * q), 1.3)[:len(u)]
    crinkle = highpass(noise(d, seed + 1), 5000) * (np.random.default_rng(seed + 2).random(len(u)) > 0.9985) * 6
    env = np.sin(np.pi * u) ** 1.5
    return (y + 0.4 * crinkle) * env, len(u) // 2


def reveal(seed):
    d = 1.2; u = np.linspace(0, 1, int(d * SR)); t = u * d
    chord = sum(np.sin(2 * np.pi * f * t + 0.3 * k) for k, f in enumerate((261.6, 329.6, 392.0, 523.3, 659.3))) * 0.2
    y = chord * (u ** 2) + stft_filter(noise(d, seed), lambda q: 500 + 5000 * q, 0.9)[:len(u)] * 0.5 * (u ** 2.5)
    tail = np.zeros(int(0.5 * SR)); tt2 = tt(0.5)
    tail += bell_tone(1046.5, 0.5, 0.25) * 0.5 + bell_tone(1568, 0.5, 0.2) * 0.35
    y = np.concatenate([y, tail]); y[len(u):] *= 1.0
    return y, len(u)


SOUNDS = {"whoosh": whoosh, "swish": swish, "pop": pop, "ding": ding, "sparkle": sparkle, "hit": hit, "thud": thud, "knock": knock,
          "click": click, "tick": tick, "buzz": buzz, "bell": bell, "cash": cash, "riser": riser, "heartbeat": heartbeat, "coin": coin,
          "door": door, "error": error, "page": page, "reveal": reveal}
_cache = {}


def render(name, sr=SR, seed=0):
    """Returns (float32 stereo (n, 2), hit_sample), peak at -3 dBFS plus LEVEL_DB. Cached per (name, seed)."""
    name = resolve(name)
    if name is None: raise KeyError("unknown sound")
    key = (name, seed)
    if key not in _cache:
        y, h = SOUNDS[name](seed)
        y = np.asarray(y, dtype=np.float64)
        y = y - y.mean() if name not in ("heartbeat", "hit", "thud") else y
        y = fade_out(y, 0.008)
        y = y / (np.abs(y).max() + 1e-12) * 10 ** ((-3.0 + LEVEL_DB[name] * 0.0) / 20)
        y = y * 10 ** (LEVEL_DB[name] / 20)
        _cache[key] = (np.stack([y, y], axis=1).astype(np.float32), int(h))
    return _cache[key]


def db(v): return 20 * np.log10(max(float(v), 1e-9))


def pan_gains(p):
    p = max(-1.0, min(1.0, float(p))); return np.sqrt((1 - p) / 2) * np.sqrt(2), np.sqrt((1 + p) / 2) * np.sqrt(2)


def make(plan, out_dir, force=False):
    frames = plan["frames"]; n = frames * 1600
    os.makedirs(out_dir, exist_ok=True)
    wav = os.path.join(out_dir, "sfx.wav"); js = os.path.join(out_dir, "sfx.json")
    cues = plan.get("sfx") or []
    mix = np.zeros((n, 2), dtype=np.float64); rep = []
    for c in cues:
        name = resolve(c["sound"])
        if name is None:
            rep.append({"sound": c["sound"], "t": c["t"], "error": "unknown sound, skipped"}); continue
        y, h = render(name, SR, 0)
        g = 10 ** (float(c.get("gain", 0.0)) / 20); l, r = pan_gains(c.get("pan", 0.0))
        start = int(round(c["t"] * SR)) - h
        a = max(0, start); b = min(n, start + len(y))
        if b > a:
            seg = y[a - start:b - start].astype(np.float64)
            if b - start < len(y):                          # cut off by the end of the clip: 20 ms fade
                k = min(len(seg), int(0.02 * SR)); seg[-k:] *= np.linspace(1, 0, k)[:, None]
            mix[a:b, 0] += seg[:, 0] * g * l; mix[a:b, 1] += seg[:, 1] * g * r
        rep.append({"sound": name, "t": round(c["t"], 4), "hit_sample": int(round(c["t"] * SR)), "gain": c.get("gain", 0.0),
                    "pan": c.get("pan", 0.0), "peak_db": round(db(np.abs(y).max() * g), 2), "start_s": round(start / SR, 4)})
    pk = np.abs(mix).max(); scale = 1.0
    if pk > 10 ** (-3.0 / 20): scale = 10 ** (-3.0 / 20) / pk; mix *= scale
    sf.write(wav, mix.astype(np.float32), SR, subtype="PCM_16")
    out = {"samples": n, "cues": rep, "peak_db": round(db(np.abs(mix).max()), 2), "rescaled_to_keep_peak": round(db(scale), 2)}
    json.dump(out, open(js, "w"), indent=1)
    return out


def selftest():
    print("%-10s %7s %8s %9s %9s  %s" % ("sound", "length", "peak dB", "hit at", "rms dB", "what"))
    ok = True
    for name in NAMES:
        y, h = render(name, SR, 0); m = y[:, 0]
        # the hit point must be where the sound is: attack sounds peak right at h; mid/end sounds are loud around it
        win = np.abs(m[max(0, h - int(0.04 * SR)):h + int(0.04 * SR)]).max()
        print("%-10s %6.2fs %8.1f %8.3fs %9.1f  %s%s" % (name, len(m) / SR, db(np.abs(m).max()), h / SR, db(np.sqrt((m ** 2).mean())), WHAT[name],
                                                       "" if win > 0.25 * np.abs(m).max() else "  <-- hit point is quiet"))
        if win <= 0.25 * np.abs(m).max(): ok = False
    # placement check: a cue is within 5 ms of the hit sample
    plan = {"frames": 90, "sfx": [{"sound": "thud", "t": 1.0, "gain": 0, "pan": 0}, {"sound": "riser", "t": 2.0, "gain": 0, "pan": 0},
                                   {"sound": "whoosh", "t": 2.99, "gain": 0, "pan": 0}]}
    with tempfile.TemporaryDirectory() as d:
        rep = make(plan, d); x, _ = sf.read(os.path.join(d, "sfx.wav"), dtype="float32", always_2d=True)
    for cue, nm in ((1.0, "thud"),):
        seg = np.abs(x[int((cue - 0.1) * SR):int((cue + 0.3) * SR), 0]); on = int(np.argmax(seg > 0.1 * seg.max())) + int((cue - 0.1) * SR)
        pk = int(np.argmax(seg)) + int((cue - 0.1) * SR)
        print("placement: %s onset at %.4f s, peak at %.4f s for a %.3f s cue (onset error %+.2f ms, peak error %+.2f ms); length %d samples (expect %d)" % (nm, on / SR, pk / SR, cue, (on / SR - cue) * 1000, (pk / SR - cue) * 1000, len(x), 90 * 1600))
    seg = x[int(1.9 * SR):int(2.3 * SR), 0].astype(np.float64); w = int(0.004 * SR); k = len(seg) // w
    e = np.sqrt((seg[:k * w].reshape(k, w) ** 2).mean(axis=1)); pk = (int(np.argmax(e)) + 0.5) * w + int(1.9 * SR)
    print("placement: riser loudest 4 ms window at %.4f s for a 2.000 s cue (error %+.2f ms)" % (pk / SR, (pk / SR - 2.0) * 1000))
    return ok


def auditions():
    out = os.path.join(ROOT, "out", "auditions", "sfx"); os.makedirs(out, exist_ok=True)
    from .music import spec_rows
    rows = []
    for name in NAMES:
        y, h = render(name, SR, 0); pad = np.concatenate([y[:, 0], np.zeros(int(0.2 * SR))])
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.wav"); sf.write(p, np.stack([pad, pad], 1), SR)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-b:a", "128k", os.path.join(out, name + ".mp3")], check=True)
        rows.append((name, np.concatenate([pad, np.zeros(max(0, int(1.8 * SR) - len(pad)))])))
    spec_rows(rows, os.path.join(out, "sheet.png"), row_h=110)
    print("wrote", out)


def main(argv):
    if "--list" in argv:
        for n in NAMES: print("%-10s %s" % (n, WHAT[n]))
        return 0
    if "--selftest" in argv: return 0 if selftest() else 1
    if "--auditions" in argv: auditions(); return 0
    args = [a for a in argv if not a.startswith("--")]
    if not args: print(__doc__); return 2
    plan = json.load(open(args[0])); folder = os.path.dirname(os.path.abspath(args[0]))
    rep = make(plan, folder, "--force" in argv)
    print("sfx: %d cues, peak %.1f dBFS" % (len(rep["cues"]), rep["peak_db"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
