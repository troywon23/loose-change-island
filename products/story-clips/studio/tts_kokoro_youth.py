"""tts_kokoro_youth.py: Kokoro-82M (kokoro-onnx), tuned for a young, acted narrator.

Licence: Kokoro-82M is Apache-2.0 (models/kokoro/MODEL_CARD.md, front matter line "license: apache-2.0");
kokoro-onnx MIT; praat-parselmouth GPL-3 (used only as a tool at render time, no code is shipped).

Pipeline per segment (a sentence or half sentence): Kokoro synth at its own speed -> trim silence ->
Praat "Change gender" (formant shift ratio = vocal tract shorter/younger, new pitch median, pitch range factor,
so range 0.2 is nearly flat) -> gain in dB -> placed after the previous segment with its own pause.
The whole file is then loudness normalised to -16 LUFS with a peak ceiling.

CLI:  python3 -m studio.tts_kokoro_youth --text "words" | @file  --voice bm_george  --out x.wav
      voice may be a blend "bm_george:0.6,af_heart:0.4".
Acting controls (CLI, defaults for every segment): --speed --pitch-hz --formant --range --gain --pause
  --plan plan.json : a list of segments {"text","speed","pitch"(ratio to --pitch-hz),"range","gain","pause",
                     "formant"} for sentence-by-sentence acting; a "part_gap" key on a segment inserts that many
                     seconds before it. --preset boy|neutral|control sets formant/pitch for a variant.
Python:  from studio.tts_kokoro_youth import render
"""
import argparse, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VENV_PY = os.path.join(ROOT, ".venvs", "tv-kokoro-youth", "bin", "python")
MODEL = os.path.join(ROOT, "models", "kokoro", "model.onnx")
VOICES = os.path.join(ROOT, "models", "kokoro", "voices.npz")
SR = 24000
PRESETS = {  # formant ratio, median pitch Hz (None = leave the voice alone)
    "boy": dict(formant=1.18, pitch_hz=205.0),
    "neutral": dict(formant=1.10, pitch_hz=215.0),
    "control": dict(formant=1.0, pitch_hz=None),
}
_k = None


def _kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(MODEL, VOICES)
    return _k


def make_voice(spec):
    """'bm_george' or 'bm_george:0.6,af_heart:0.4' -> style vector or name."""
    import numpy as np
    if ":" not in spec:
        return spec
    k = _kokoro(); acc = 0; tot = 0
    for part in spec.split(","):
        n, w = part.split(":"); w = float(w)
        acc = acc + w * k.get_voice_style(n); tot += w
    return acc / tot


def _trim(y, thr=0.01, keep=int(0.03 * SR)):
    import numpy as np
    idx = np.where(np.abs(y) > thr * max(1e-9, np.abs(y).max()))[0]
    if len(idx) == 0: return y
    return y[max(0, idx[0] - keep): idx[-1] + keep]


def _change(y, formant, pitch_hz, rng):
    import numpy as np, parselmouth
    from parselmouth.praat import call
    if formant == 1.0 and not pitch_hz and rng == 1.0: return y
    s = parselmouth.Sound(y.astype("float64"), SR)
    for lo, hi in ((75, 500), (60, 600), (100, 450)):  # Praat sometimes cannot track a very short clip: widen, then give up
        try:
            o = call(s, "Change gender", lo, hi, formant, pitch_hz or 0, rng, 1.0)
            return np.asarray(o.values[0], dtype="float32")
        except Exception:
            continue
    print("warning: Change gender failed for a segment; left unprocessed", file=sys.stderr)
    return y


def synth_segment(text, voice, speed=1.0, formant=1.0, pitch_hz=None, rng=1.0, gain=0.0):
    import numpy as np
    lang = "en-gb" if isinstance(voice, str) and voice.startswith("b") else "en-us"
    y, sr = _kokoro().create(text, voice=voice, speed=speed, lang=lang)
    y = _trim(y.astype("float32"))
    y = _change(y, formant, pitch_hz, rng)
    return y * (10 ** (gain / 20.0))


def _limit_norm(y, lufs=-16.0, ceil=0.97):
    import numpy as np, pyloudnorm as pl
    m = pl.Meter(SR)
    for _ in range(6):
        l = m.integrated_loudness(y)
        y = y * (10 ** ((lufs - l) / 20))
        pk = np.abs(y).max()
        if pk <= ceil: break
        y = np.tanh(y / pk * 1.4) / np.tanh(1.4) * ceil  # soft limiter, then re-measure
    return y


def render(segments, voice, formant=1.0, pitch_hz=None, defaults=None, lufs=-16.0):
    """segments: list of dicts (see module doc). Returns float32 mono audio at 24 kHz, and per-segment spans."""
    import numpy as np
    d = dict(speed=1.0, pitch=1.0, range=1.0, gain=0.0, pause=0.25); d.update(defaults or {})
    v = make_voice(voice) if isinstance(voice, str) else voice
    out = []; spans = []; t = 0
    for i, sg in enumerate(segments):
        c = dict(d); c.update(sg)
        f = c.get("formant", formant)
        ph = pitch_hz * c["pitch"] if pitch_hz else None
        y = synth_segment(c["text"], v, c["speed"], f, ph, c["range"], c["gain"])
        pre = c.get("part_gap", 0.0) if i else 0.0
        if out and not pre:
            pre = 0.0
        out.append(np.zeros(int(pre * SR), "float32")); t += pre
        spans.append((t, t + len(y) / SR, c["text"], c.get("part")))
        out.append(y); t += len(y) / SR
        gap = c["pause"] if i < len(segments) - 1 else 0.0
        out.append(np.zeros(int(gap * SR), "float32")); t += gap
    y = np.concatenate(out)
    return _limit_norm(y, lufs), spans


def split_sentences(text):
    return [s for s in re.split(r'(?:(?<=[.!?])|(?<=[.!?]["”]))\s+', text.strip()) if s]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text"); ap.add_argument("--voice", default="bm_george"); ap.add_argument("--out", required=True)
    ap.add_argument("--preset", choices=list(PRESETS)); ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--pitch-hz", type=float); ap.add_argument("--formant", type=float)
    ap.add_argument("--range", type=float, default=1.0); ap.add_argument("--gain", type=float, default=0.0)
    ap.add_argument("--pause", type=float, default=0.25); ap.add_argument("--plan")
    ap.add_argument("--lufs", type=float, default=-16.0)
    a = ap.parse_args(argv)
    try:
        import parselmouth, pyloudnorm, kokoro_onnx  # noqa
    except ImportError:
        if os.path.exists(VENV_PY) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.dirname(os.path.dirname(VENV_PY))):
            os.execv(VENV_PY, [VENV_PY, "-m", "studio.tts_kokoro_youth"] + (argv if argv is not None else sys.argv[1:]))
        raise
    p = PRESETS.get(a.preset, {})
    formant = a.formant if a.formant is not None else p.get("formant", 1.0)
    pitch = a.pitch_hz if a.pitch_hz is not None else p.get("pitch_hz")
    if a.plan: segs = json.load(open(a.plan))
    else:
        txt = a.text or ""
        if txt.startswith("@"): txt = open(txt[1:]).read()
        segs = [{"text": s} for s in split_sentences(txt)]
    import soundfile as sf
    t0 = time.time()
    y, _ = render(segs, a.voice, formant, pitch, dict(speed=a.speed, range=a.range, gain=a.gain, pause=a.pause), a.lufs)
    sf.write(a.out, y, SR)
    print("wrote %s  %.1fs audio in %.1fs" % (a.out, len(y) / SR, time.time() - t0))


if __name__ == "__main__":
    main()
