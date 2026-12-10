# STARTING POINT, NOT FINISHED WORK. Moved here from voicecheck.py by the studio architect on 2026-12-10.
# Written by an engineer who was stopped mid-task; unreviewed. Only paths and imports were changed in the move.
# The contract this file must meet is STUDIO_SPEC.md section 6.1 and 9; its known problems are listed in section 11.
# Owner: voice track.
"""Objective voice check: transcribe synthesised sentences back with faster-whisper (small.en, MIT licence,
model files from huggingface.co) and report word error rate, the words the recogniser got wrong, and how far
the estimated word times are from the recogniser's word times."""
import os, re
import numpy as np

from . import MODELS
_model = None

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + num_words(n % 100))
    if n < 1000000: return num_words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + num_words(n % 1000))
    return str(n)


def normalize(text):
    t = text.lower().replace("&", " and ").replace("’", "'").replace("%", " percent")
    t = re.sub(r"\$(\d+)", lambda m: m.group(1) + " dollars", t)
    t = re.sub(r"(\d+)\.(\d+)", lambda m: m.group(1) + " point " + " ".join(m.group(2)), t)
    t = re.sub(r"\d+", lambda m: num_words(int(m.group(0))), t.replace(",", "") if re.search(r"\d,\d", t) else t)
    t = re.sub(r"[-–—_/]", " ", t)
    t = re.sub(r"[^a-z' ]", " ", t)
    t = re.sub(r"\b(okay)\b", "ok", t)
    return [w.strip("'") for w in t.split() if w.strip("'")]


def align(ref, hyp):
    """Levenshtein alignment. Returns list of (op, ref_word, hyp_word, ref_idx, hyp_idx)."""
    n, m = len(ref), len(hyp)
    d = np.zeros((n + 1, m + 1), dtype=int)
    d[:, 0] = np.arange(n + 1); d[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]))
    ops, i, j = [], n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i, j] == d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]):
            ops.append(("ok" if ref[i - 1] == hyp[j - 1] else "sub", ref[i - 1], hyp[j - 1], i - 1, j - 1)); i -= 1; j -= 1
        elif i > 0 and d[i, j] == d[i - 1, j] + 1:
            ops.append(("del", ref[i - 1], "", i - 1, -1)); i -= 1
        else:
            ops.append(("ins", "", hyp[j - 1], -1, j - 1)); j -= 1
    return ops[::-1]


def model():
    global _model
    if _model is None:
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")      # plain https download from huggingface.co
        from faster_whisper import WhisperModel
        _model = WhisperModel("small.en", device="cpu", compute_type="int8",
                              download_root=os.path.join(MODELS, "whisper"))
    return _model


def resample16(audio, sr):
    if sr == 16000: return audio.astype(np.float32)
    n = int(len(audio) * 16000 / sr)
    return np.interp(np.linspace(0, len(audio) - 1, n), np.arange(len(audio)), audio).astype(np.float32)


def transcribe(audio, sr):
    segs, _ = model().transcribe(resample16(audio, sr), language="en", word_timestamps=True, beam_size=5,
                                 vad_filter=False, condition_on_previous_text=False)
    words = []
    for s in segs:
        for w in s.words or []:
            words.append((w.word.strip(), w.start, w.end))
    return words


def check(items):
    """items: list of dicts {text, audio, sr, words(est)}. Returns report dict."""
    errs = dict(sub=0, ins=0, dele=0); total = 0; wrong = []; tdev = []; per = []
    for it in items:
        hw = transcribe(it["audio"], it["sr"])
        hyp_tokens, hyp_src = [], []          # normalised hypothesis words with their source timing
        for w, a, b in hw:
            for tok in normalize(w):
                hyp_tokens.append(tok); hyp_src.append((a, b))
        # reference words: tokenise each spoken word separately so timing maps back to it
        ref_tokens, ref_src = [], []
        for k, (w, a, b) in enumerate(it["words"]):
            for tok in normalize(w):
                ref_tokens.append(tok); ref_src.append((k, a, b))
        ops = align(ref_tokens, hyp_tokens)
        e = 0
        for op, r, h, i, j in ops:
            if op == "sub": errs["sub"] += 1; e += 1; wrong.append((r, h, it["text"]))
            elif op == "del": errs["dele"] += 1; e += 1; wrong.append((r, "(missing)", it["text"]))
            elif op == "ins": errs["ins"] += 1; e += 1; wrong.append(("(extra)", h, it["text"]))
            elif op == "ok":
                tdev.append(abs(ref_src[i][1] - hyp_src[j][0]))
        total += len(ref_tokens)
        per.append({"text": it["text"], "heard": " ".join(w for w, _, _ in hw), "errors": e, "words": len(ref_tokens)})
    n_err = errs["sub"] + errs["ins"] + errs["dele"]
    return {"words": total, "errors": n_err, **errs, "wer": n_err / max(1, total), "wrong": wrong, "per_sentence": per,
            "timing_mean_abs_err_s": float(np.mean(tdev)) if tdev else None,
            "timing_p90_abs_err_s": float(np.percentile(tdev, 90)) if tdev else None}


def format_report(name, rep):
    L = ["%s: %d words, %d errors (sub %d, missing %d, extra %d), WER %.1f%%" % (
        name, rep["words"], rep["errors"], rep["sub"], rep["dele"], rep["ins"], rep["wer"] * 100)]
    if rep["timing_mean_abs_err_s"] is not None:
        L.append("  word-start timing vs recogniser: mean %.0f ms, 90th percentile %.0f ms (recogniser itself is about +-60 ms)" % (
            rep["timing_mean_abs_err_s"] * 1000, rep["timing_p90_abs_err_s"] * 1000))
    if rep["wrong"]:
        L.append("  words the recogniser got wrong (spoken -> heard):")
        for r, h, s in rep["wrong"]: L.append("    %-14s -> %-14s in: %s" % (r, h, s[:70]))
    else:
        L.append("  every word recognised")
    return "\n".join(L)


def pitch_spread(x, sr):
    """Spread of the voice's pitch in semitones (5th to 95th percentile of voiced frames): a rough measure of how
    animated the reading is. Plain autocorrelation tracker, 70 to 400 Hz."""
    fr, hop = int(sr * 0.04), int(sr * 0.01); f0 = []
    lo, hi = int(sr / 400), int(sr / 70)
    thr = np.sqrt(np.mean(x ** 2)) * 0.5
    for i in range(0, len(x) - fr, hop):
        w = x[i:i + fr] - x[i:i + fr].mean()
        if np.sqrt(np.mean(w ** 2)) < thr: continue
        ac = np.correlate(w, w, "full")[fr - 1:]
        if ac[0] <= 0: continue
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / ac[0] > 0.5: f0.append(sr / k)
    if len(f0) < 20: return 0.0
    st = 12 * np.log2(np.array(f0))
    return float(np.percentile(st, 95) - np.percentile(st, 5))
