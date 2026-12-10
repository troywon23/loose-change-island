# STARTING POINT, NOT FINISHED WORK. Moved here from sfx.py by the studio architect on 2026-12-10.
# Written by an engineer who was stopped mid-task; unreviewed. Only paths and imports were changed in the move.
# The contract this file must meet is STUDIO_SPEC.md section 6.3; its known problems are listed in section 11.
# Owner: music track.
"""Sound effects synthesised in code (numpy only, no samples, nothing to license).

    render(name, sr=44100, seed=0) -> float32 array shape (n, 2), peak about -3 dBFS
Names: whoosh (scene change), ding (soft bell), hit (low impact for the twist), knock, sparkle.
"""
import numpy as np


def _env(n, sr, attack, decay):
    t = np.arange(n) / sr
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def _lowpass_sweep(x, sr, f0, f1, q=0.0):
    """One-pole low-pass whose cutoff moves from f0 to f1 (Hz) over the signal; run twice for a steeper slope."""
    n = len(x); f = np.geomspace(f0, f1, n); a = 1 - np.exp(-2 * np.pi * f / sr)
    y = np.zeros(n); s = 0.0
    for i in range(n):
        s += a[i] * (x[i] - s); y[i] = s
    return y


def _reverb(x, sr, size=0.35, mix=0.28, seed=1):
    """Cheap diffuse tail: exponentially decaying noise impulse response, via FFT convolution."""
    rng = np.random.default_rng(seed); n = int(sr * size)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (sr * size / 4.5)); ir /= np.abs(ir).sum() ** 0.5 * 4
    m = len(x) + n; N = 1 << (m - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    return x * (1 - mix) + wet * mix * 3.2


def _stereo(x, pan=None):
    if pan is None: return np.stack([x, x], axis=1)
    p = np.clip(pan, -1, 1); l = np.sqrt((1 - p) / 2); r = np.sqrt((1 + p) / 2)
    if np.ndim(p) == 0: return np.stack([x * l, x * r], axis=1)
    return np.stack([x * l, x * r], axis=1)


def whoosh(sr, seed=0):
    n = int(sr * 0.75); rng = np.random.default_rng(seed + 11)
    noise = rng.standard_normal(n)
    t = np.arange(n) / sr
    rise = np.sin(np.pi * np.clip(t / 0.75, 0, 1)) ** 1.6          # swell up and away
    y = _lowpass_sweep(_lowpass_sweep(noise, sr, 300, 5200), sr, 600, 4200)
    y = y * rise
    hp = y - _lowpass_sweep(y, sr, 400, 400)                         # take the mud out
    pan = np.linspace(-0.8, 0.8, n)                                  # travels left to right
    return _stereo(hp / (np.abs(hp).max() + 1e-9) * 0.7, pan)


def ding(sr, seed=0, f=1318.5):
    n = int(sr * 1.6); t = np.arange(n) / sr
    parts = [(1.0, 1.0, 0.9), (2.76, 0.45, 0.45), (5.40, 0.22, 0.2), (8.93, 0.08, 0.1)]       # bell-like inharmonic partials
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * 0.55 + 0.05)) for r, a, d in parts)
    y *= np.minimum(1, t / 0.002)
    y = _reverb(y, sr, 0.5, 0.2, seed + 3)
    return _stereo(y / np.abs(y).max() * 0.6)


def hit(sr, seed=0):
    """Low impact: pitch-dropping sine, a thump of noise, a dark tail."""
    n = int(sr * 2.4); t = np.arange(n) / sr; rng = np.random.default_rng(seed + 5)
    f = 38 + 90 * np.exp(-t / 0.09)
    ph = 2 * np.pi * np.cumsum(f) / sr
    body = np.sin(ph) * np.exp(-t / 0.55)
    sub = np.sin(2 * np.pi * 31 * t) * np.exp(-t / 0.9) * 0.5
    thump = _lowpass_sweep(rng.standard_normal(n), sr, 1500, 250) * np.exp(-t / 0.05) * 0.8
    y = (body + sub + thump) * np.minimum(1, t / 0.002)
    y = _reverb(y, sr, 0.9, 0.3, seed + 7)
    return _stereo(np.tanh(y * 1.2) / np.abs(np.tanh(y * 1.2)).max() * 0.85)


def knock(sr, seed=0, n_knocks=3):
    n = int(sr * (0.2 * n_knocks + 0.6)); y = np.zeros(n); rng = np.random.default_rng(seed + 9)
    for k in range(n_knocks):
        s = int(sr * (0.0 + 0.22 * k)); m = int(sr * 0.25); t = np.arange(m) / sr
        f = 150 + 30 * (k % 2)
        y[s:s + m] += (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t / 0.035) * (0.9 - 0.1 * k)
        y[s:s + m] += _lowpass_sweep(rng.standard_normal(m), sr, 2500, 400) * np.exp(-t / 0.01) * 0.35
    y = _reverb(y, sr, 0.35, 0.18, seed + 2)
    return _stereo(y / np.abs(y).max() * 0.8)


def sparkle(sr, seed=0):
    rng = np.random.default_rng(seed + 21); n = int(sr * 1.3); y = np.zeros(n)
    notes = [1568.0, 1975.5, 2349.3, 2637.0, 3135.9]
    for i, f in enumerate(notes):
        s = int(sr * 0.07 * i); m = n - s; t = np.arange(m) / sr
        y[s:] += np.sin(2 * np.pi * f * t) * np.exp(-t / 0.22) * (0.6 - 0.07 * i)
    y = _reverb(y, sr, 0.5, 0.22, seed + 4)
    return _stereo(y / np.abs(y).max() * 0.5, np.linspace(-0.5, 0.5, n))


NAMES = {"whoosh": whoosh, "ding": ding, "hit": hit, "knock": knock, "sparkle": sparkle}
# nominal level of each effect relative to the narration's speech level, in dB
LEVEL_DB = {"whoosh": -13.0, "ding": -11.0, "hit": -5.0, "knock": -9.0, "sparkle": -15.0}


def render(name, sr=44100, seed=0):
    if name not in NAMES: raise ValueError("unknown sfx %r (have %s)" % (name, ", ".join(NAMES)))
    return NAMES[name](sr, seed).astype(np.float32)
