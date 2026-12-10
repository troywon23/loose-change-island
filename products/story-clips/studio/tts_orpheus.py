"""tts_orpheus.py: Orpheus TTS (Canopy Labs, 3B, English fine-tune) on CPU, via a GGUF quantisation.

Licence: Orpheus card front matter "license: apache-2.0" (models/orpheus/card_orpheus_official.md; the official
repo is gated, so we use QuantFactory/orpheus-3b-0.1-ft-GGUF, whose card also says apache-2.0; see
models/orpheus/card_gguf_QuantFactory.md). SNAC decoder (onnx-community/snac_24khz-ONNX): "license: mit".
Base model is Llama-3.2-3B, so the Llama 3.2 community licence also applies underneath (see out/auditions/teen/orpheus.md).

Pipeline: text -> llama-cpp-python (Q4_K_M) -> audio tokens (7 per frame) -> SNAC 24 kHz ONNX decoder -> 24 kHz audio
-> optional Praat pitch/formant shift (parselmouth) -> gain -> placed with pauses -> -16 LUFS.

CLI:  python3 -m studio.tts_orpheus --text "words" | @file  --voice tara  --out x.wav
Acting controls: --voice (tara leah jess leo dan mia zac zoe), emotion tags written in the text
  (<laugh> <chuckle> <sigh> <cough> <sniffle> <groan> <yawn> <gasp>), punctuation and commas, --temp, --top-p,
  --rep-pen, --seed, and the post shift --formant / --pitch-ratio / --gain / --pause.
  --plan plan.json : list of segments {"text","voice","temp","gain","pause","formant","pitch","stretch","part_gap"}.
It re-launches itself inside .venvs/tv-orpheus when run with another python.
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VENV_PY = os.path.join(ROOT, ".venvs", "tv-orpheus", "bin", "python")
GGUF = os.path.join(ROOT, "models", "orpheus", "orpheus-3b-0.1-ft.Q4_K_M.gguf")
SNAC = os.path.join(ROOT, "models", "orpheus", "snac_decoder.onnx")
SR = 24000
VOICES = ["tara", "leah", "jess", "leo", "dan", "mia", "zac", "zoe"]
START_HUMAN, END_TEXT, END_HUMAN, START_AI, END_AI = 128259, 128009, 128260, 128257, 128258
AUDIO_BASE = 128266

_llm = None
_snac = None


def _load():
    global _llm, _snac
    if _llm is None:
        from llama_cpp import Llama
        import onnxruntime as ort
        _llm = Llama(model_path=GGUF, n_ctx=2048, n_threads=int(os.environ.get("ORPHEUS_THREADS", "2")),
                     n_batch=256, verbose=False)
        so = ort.SessionOptions(); so.intra_op_num_threads = 2
        _snac = ort.InferenceSession(SNAC, so, providers=["CPUExecutionProvider"])
    return _llm, _snac


def tokens_for(text, voice):
    llm, _ = _load()
    ids = llm.tokenize(f"{voice}: {text}".encode(), add_bos=True, special=True)
    return [START_HUMAN] + ids + [END_TEXT, END_HUMAN]


def decode(codes):
    import numpy as np
    _, snac = _load()
    n = len(codes) // 7
    if n < 2:
        return np.zeros(0, dtype=np.float32)
    c = np.array(codes[: n * 7], dtype=np.int64).reshape(n, 7)
    for i in range(7):
        c[:, i] = c[:, i] - AUDIO_BASE - i * 4096
    c = np.clip(c, 0, 4095)
    l0 = c[:, 0]
    l1 = c[:, [1, 4]].reshape(-1)
    l2 = c[:, [2, 3, 5, 6]].reshape(-1)
    out = snac.run(None, {"audio_codes.0": l0[None], "audio_codes.1": l1[None], "audio_codes.2": l2[None]})[0]
    return out.reshape(-1).astype(np.float32)


def synth(text, voice="tara", temp=0.6, top_p=0.95, rep_pen=1.1, seed=1, max_tokens=1800, stats=None):
    """One segment of text -> mono float32 at 24 kHz. Returns audio; stats dict gets token count and seconds."""
    import numpy as np
    llm, _ = _load()
    prompt = tokens_for(text, voice)
    llm.reset(); llm.set_seed(int(seed))
    t0 = time.time(); codes = []
    gen = llm.generate(prompt, temp=temp, top_p=top_p, repeat_penalty=rep_pen, reset=True)
    for tok in gen:
        if tok == END_AI or len(codes) >= max_tokens:
            break
        if tok >= AUDIO_BASE:
            codes.append(tok)
    dt = time.time() - t0
    y = decode(codes)
    if stats is not None:
        stats.update(tokens=len(codes), gen_seconds=dt, audio_seconds=len(y) / SR)
    return y


def shift(y, formant=1.0, pitch=1.0):
    """Praat 'Change gender': formant ratio (>1 = shorter tract, younger), pitch median multiplied by `pitch`."""
    import numpy as np
    if abs(formant - 1.0) < 1e-3 and abs(pitch - 1.0) < 1e-3:
        return y
    import parselmouth
    from parselmouth.praat import call
    s = parselmouth.Sound(y.astype(np.float64), sampling_frequency=SR)
    p = s.to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    med = call(p, "Get quantile", 0, 0, 0.5, "Hertz")
    if not med or med != med:
        med = 200.0
    out = call(s, "Change gender", 75, 600, formant, med * pitch, 1.0, 1.0)
    return out.values[0].astype(np.float32)


def stretch(y, factor=1.0):
    """Praat overlap-add lengthening: factor 1.15 = 15 percent slower, pitch kept."""
    import numpy as np
    if abs(factor - 1.0) < 1e-3:
        return y
    import parselmouth
    from parselmouth.praat import call
    s = parselmouth.Sound(y.astype(np.float64), sampling_frequency=SR)
    return call(s, "Lengthen (overlap-add)", 75, 600, factor).values[0].astype(np.float32)


def trim(y, thr=0.01, keep=int(0.03 * SR)):
    import numpy as np
    if len(y) == 0:
        return y
    idx = np.where(np.abs(y) > thr * max(1e-9, np.abs(y).max()))[0]
    return y if len(idx) == 0 else y[max(0, idx[0] - keep): idx[-1] + keep]


def normalise(y, lufs=-16.0, ceiling=0.89):
    import numpy as np, pyloudnorm as pln
    m = pln.Meter(SR); l = m.integrated_loudness(y)
    y = y * (10 ** ((lufs - l) / 20))
    pk = np.abs(y).max()
    if pk > ceiling:  # peak limit by soft scaling the excess; keep loudness close
        y = np.tanh(y / ceiling) * ceiling if pk > 1.2 * ceiling else y * (ceiling / pk)
    return y.astype(np.float32)


def render(segments, defaults=None, lufs=-16.0, log=print):
    """segments: list of dicts (see header). Returns (audio, per-segment info with start/end samples)."""
    import numpy as np
    d = dict(voice="tara", temp=0.6, top_p=0.95, rep_pen=1.1, seed=1, gain=0.0, pause=0.12, formant=1.0, pitch=1.0)
    d.update(defaults or {})
    chunks, info, pos = [], [], 0
    for i, sg in enumerate(segments):
        p = dict(d); p.update(sg)
        gap = int(p.get("part_gap", 0) * SR)
        if gap:
            chunks.append(np.zeros(gap, np.float32)); pos += gap
        st = {}
        y = synth(p["text"], p["voice"], p["temp"], p["top_p"], p["rep_pen"], p["seed"], stats=st)
        y = trim(y); y = stretch(y, p.get("stretch", 1.0)); y = shift(y, p["formant"], p["pitch"]) * (10 ** (p["gain"] / 20))
        log(f"  seg {i}: {st['audio_seconds']:.1f}s audio in {st['gen_seconds']:.0f}s ({st['tokens']} tok) :: {p['text'][:50]}")
        chunks.append(y); info.append(dict(text=p["text"], start=pos, end=pos + len(y), part=p.get("part"), **st))
        pos += len(y)
        pz = int(p["pause"] * SR); chunks.append(np.zeros(pz, np.float32)); pos += pz
    return normalise(np.concatenate(chunks), lufs), info


def main():
    if os.path.exists(VENV_PY) and os.path.realpath(sys.executable) != os.path.realpath(VENV_PY) \
            and not os.environ.get("ORPHEUS_NO_RELAUNCH"):
        os.environ["PYTHONPATH"] = ROOT + os.pathsep + os.environ.get("PYTHONPATH", "")
        os.execv(VENV_PY, [VENV_PY, "-m", "studio.tts_orpheus"] + sys.argv[1:])
    import soundfile as sf
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text"); ap.add_argument("--plan"); ap.add_argument("--voice", default="tara")
    ap.add_argument("--out", required=True)
    ap.add_argument("--temp", type=float, default=0.6); ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--rep-pen", type=float, default=1.1); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--formant", type=float, default=1.0); ap.add_argument("--pitch-ratio", type=float, default=1.0)
    ap.add_argument("--gain", type=float, default=0.0); ap.add_argument("--pause", type=float, default=0.12)
    ap.add_argument("--lufs", type=float, default=-16.0)
    a = ap.parse_args()
    dflt = dict(voice=a.voice, temp=a.temp, top_p=a.top_p, rep_pen=a.rep_pen, seed=a.seed, formant=a.formant,
                pitch=a.pitch_ratio, gain=a.gain, pause=a.pause)
    if a.plan:
        segs = json.load(open(a.plan))
    else:
        t = a.text or ""
        t = open(t[1:]).read() if t.startswith("@") else t
        import re
        segs = [dict(text=s.strip()) for s in re.split(r"(?<=[.!?])\s+", " ".join(t.split())) if s.strip()]
    t0 = time.time()
    y, info = render(segs, dflt, a.lufs)
    sf.write(a.out, y, SR)
    print(f"wrote {a.out}: {len(y)/SR:.1f}s audio in {time.time()-t0:.0f}s wall")


if __name__ == "__main__":
    main()
