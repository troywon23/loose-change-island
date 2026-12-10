"""Chatterbox (Resemble AI, MIT) adapter. Thin CLI; re-launches itself inside .venvs/tv-chatterbox.

  python3 studio/tts_chatterbox.py --text "Hello." --voice default --out x.wav [--exaggeration 0.5 --cfg 0.5 --temperature 0.8 --seed 1]
  --text takes a string or @file.  --voice: "default" (built-in voice from conds.pt) or a path to a reference wav
  (must be a clip WE synthesised, never a real person). Acting controls: exaggeration (emotion intensity, ~0.25-2.0),
  cfg (cfg_weight: lower = slower, more deliberate; higher = more literal to the reference's pace), temperature, seed.
Output is 24 kHz mono and carries Resemble's Perth watermark (applied inside the package; left on).
Weights: models/chatterbox/base (huggingface.co/ResembleAI/chatterbox, "license: mit").
"""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VENV_PY = os.path.join(ROOT, ".venvs", "tv-chatterbox", "bin", "python")
MODEL_DIR = os.path.join(ROOT, "models", "chatterbox", "base")
NAME, LICENCE = "chatterbox", "MIT (Resemble AI)"
_m = None


def _model():
    global _m
    if _m is None:
        import torch
        torch.set_num_threads(4)
        from chatterbox.tts import ChatterboxTTS
        _m = ChatterboxTTS.from_local(MODEL_DIR, "cpu")
        _m._default_conds = _m.conds
    return _m


_voice = ["default"]


def synth(text, voice="default", exaggeration=0.5, cfg=0.5, temperature=0.8, seed=None, out=None):
    """Returns (float32 numpy mono, sample_rate). Voice conditioning is re-computed only when the voice changes."""
    import torch, numpy as np
    m = _model()
    if seed is not None:
        torch.manual_seed(seed); np.random.seed(seed)
    if voice != _voice[0] and voice not in (None, "default"):
        m.prepare_conditionals(voice, exaggeration=exaggeration); _voice[0] = voice
    elif voice in (None, "default") and _voice[0] != "default":
        m.conds = m._default_conds; _voice[0] = "default"
    wav = m.generate(text, exaggeration=exaggeration, cfg_weight=cfg, temperature=temperature)
    a = wav.squeeze(0).numpy().astype("float32")
    if out:
        import soundfile as sf
        sf.write(out, a, m.sr)
    return a, m.sr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text", required=True); ap.add_argument("--voice", default="default"); ap.add_argument("--out", required=True)
    ap.add_argument("--exaggeration", type=float, default=0.5); ap.add_argument("--cfg", type=float, default=0.5)
    ap.add_argument("--temperature", type=float, default=0.8); ap.add_argument("--seed", type=int, default=None)
    a = ap.parse_args()
    if os.path.abspath(sys.executable) != os.path.abspath(VENV_PY) and not os.environ.get("TVCB_INNER"):
        os.environ["TVCB_INNER"] = "1"; os.execv(VENV_PY, [VENV_PY, os.path.abspath(__file__)] + sys.argv[1:])
    t = open(a.text[1:]).read().strip() if a.text.startswith("@") else a.text
    synth(t, a.voice, a.exaggeration, a.cfg, a.temperature, a.seed, a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
