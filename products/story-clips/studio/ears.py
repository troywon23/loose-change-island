"""ears.py: the studio's measuring instrument, standing in for ears (STUDIO_SPEC.md 6.1 and 9.1).

    python3 -m studio.ears FILE (--text "what was said" | --text @file.txt | --episode episodes/<id>.json)
                         [--words build/<id>/words.json] [--out report.json]
    python3 -m studio.ears --compare a.wav b.mp3 ... (--text ...)       ranked table, best first

FILE may be anything ffmpeg reads (wav, mp3 ...). The report is JSON on stdout:

  duration, words_ref, wpm_total (first word start to last word end, pauses included), wpm_speaking (pauses over
  0.15 s taken out), wer + every misheard word + the words heard + the recogniser's own word times, pauses
  (count, mean, longest, number over 0.8 s, longest inside a sentence), pitch (median Hz, sd and 5-95 spread in
  semitones, how much the pitch contour differs between sentences), loudness (integrated LUFS, LRA, true peak,
  clipped samples), and, with --words, how far our word starts are from the recogniser's.

What is trustworthy (see the hand-back for the sanity tests): wer and the misheard list; duration, wpm, pauses,
loudness, clipping; pitch sd/spread as a *relative* proxy (a flatter read scores lower). NOT trustworthy: any
claim that a voice sounds pleasant, and absolute word times (the recogniser is itself about +-60 ms).
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

from . import MODELS

SR = 16000                       # analysis rate; ffmpeg's resampler does the conversion
_model = None

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}
ABBREV = {"mr", "mrs", "ms", "dr", "st", "vs", "jr", "sr", "prof", "mt"}


def num_words(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + num_words(n % 100))
    if n < 1000000: return num_words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + num_words(n % 1000))
    return str(n)


def ordinal_words(n):
    w = num_words(n).split(" ")
    last = w[-1]
    if last in ORD: w[-1] = ORD[last]
    elif last.endswith("y"): w[-1] = last[:-1] + "ieth"
    else: w[-1] = last + "th"
    return " ".join(w)


def _money(m):
    d, c = int(m.group(1).replace(",", "")), m.group(2)
    s = num_words(d) + (" dollar" if d == 1 else " dollars")
    if c and int(c): s += " " + num_words(int(c)) + (" cent" if int(c) == 1 else " cents")
    return " " + s + " "


def normalize(text):
    """Written or spoken text -> list of lower-case word tokens, numbers spelled out, so a recogniser that writes
    "$20" or "twenty dollars" is not blamed for either."""
    t = text.lower().replace("\u2019", "'").replace("&", " and ").replace("%", " percent ")
    t = re.sub(r"\$(\d[\d,]*)(?:\.(\d\d))?", _money, t)
    t = re.sub(r"(\d+)(st|nd|rd|th)\b", lambda m: " " + ordinal_words(int(m.group(1))) + " ", t)
    t = re.sub(r"(\d),(\d\d\d)", r"\1\2", t)
    t = re.sub(r"(\d+)\.(\d+)", lambda m: m.group(1) + " point " + " ".join(m.group(2)), t)
    t = re.sub(r"\d+", lambda m: " " + num_words(int(m.group(0))) + " ", t)
    t = re.sub(r"[-\u2013\u2014_/]", " ", t)
    t = re.sub(r"[^a-z' ]", " ", t)
    t = re.sub(r"\bokay\b", "ok", t)
    return [w.strip("'") for w in t.split() if w.strip("'")]


def align_tokens(ref, hyp):
    """Levenshtein alignment: list of (op, ref_word, hyp_word, ref_idx, hyp_idx), op in ok sub del ins."""
    n, m = len(ref), len(hyp)
    d = np.zeros((n + 1, m + 1), dtype=np.int32)
    d[:, 0] = np.arange(n + 1); d[0, :] = np.arange(m + 1)
    for i in range(1, n + 1):
        ri = ref[i - 1]
        row, prev = d[i], d[i - 1]
        for j in range(1, m + 1):
            row[j] = min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + (ri != hyp[j - 1]))
    ops, i, j = [], n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i, j] == d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]):
            ops.append(("ok" if ref[i - 1] == hyp[j - 1] else "sub", ref[i - 1], hyp[j - 1], i - 1, j - 1)); i -= 1; j -= 1
        elif i > 0 and d[i, j] == d[i - 1, j] + 1:
            ops.append(("del", ref[i - 1], "", i - 1, -1)); i -= 1
        else:
            ops.append(("ins", "", hyp[j - 1], -1, j - 1)); j -= 1
    return ops[::-1]


# ------------------------------------------------------------------ audio in
def load_audio(path, sr=SR):
    """Mono float32 at sr, resampled by ffmpeg (a proper polyphase/sinc resampler, not linear interpolation)."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    if p.returncode: raise RuntimeError("ffmpeg could not read %s: %s" % (path, p.stderr.decode()[-300:]))
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=os.path.join(MODELS, "whisper"),
                              local_files_only=True, cpu_threads=4)
    return _model


def transcribe(audio, sr=SR, prompt=None):
    """[(word, start, end)] from the recogniser. audio must already be 16 kHz (use load_audio)."""
    assert sr == SR, "transcribe wants 16 kHz audio from load_audio"
    segs, _ = model().transcribe(audio, language="en", word_timestamps=True, beam_size=5, vad_filter=False,
                                 condition_on_previous_text=False, temperature=0.0, initial_prompt=prompt)
    out = []
    for s in segs:
        for w in s.words or []:
            if w.word.strip(): out.append((w.word.strip(), float(w.start), float(w.end)))
    return out


# ------------------------------------------------------------------ reference text
def sentence_split(text):
    """Analysis-only sentence splitter for plain text: a sentence ends at . ! ? (closing quotes allowed) unless the
    word is an abbreviation or the next word starts in lower case. Returns a list of sentence strings."""
    toks = text.replace("*", "").split()
    out, cur = [], []
    for k, tok in enumerate(toks):
        cur.append(tok)
        core = tok.rstrip("\"'\u201d\u2019)")
        if core and core[-1] in ".!?\u2026":
            if re.sub(r"[^a-z]", "", core.lower()) in ABBREV and core.endswith("."): continue
            nxt = toks[k + 1].lstrip("\"'\u201c\u2018(") if k + 1 < len(toks) else "A"
            if not nxt or nxt[0].isupper() or nxt[0].isdigit():
                out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    return out


def reference(text=None, episode=None, words_json=None):
    """-> list of ref entries {tok, written (index of written word), sent}. Spoken forms are used for an episode."""
    sents = []                                    # list of list of (written_word, spoken_word)
    if episode:
        from . import episode as E
        ep = E.load(episode)
        for s in ep["narration"]:
            sp = E.spoken_words(ep, s)
            sents.append(list(zip(s["words"], sp)))
    else:
        try:
            from .episode import split_words
        except Exception:
            split_words = str.split
        for s in sentence_split(text):
            sents.append([(w, w) for w in split_words(s)])
    ref, k = [], 0
    for si, s in enumerate(sents):
        for w, spoken in s:
            for tok in normalize(spoken):
                ref.append({"tok": tok, "written": k, "sent": si})
            k += 1
    return ref, k, sents


# ------------------------------------------------------------------ measurements
def frame_rms(x, sr, hop_s=0.01):
    hop = int(sr * hop_s); n = len(x) // hop
    return np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-14), hop_s


def silence_runs(x, sr, min_len=0.15):
    """Runs of silence strictly inside the speech, [(start, end)] seconds. Threshold: 30 dB under the loud part."""
    rms, h = frame_rms(x, sr)
    thr = max(np.percentile(rms, 95) * 10 ** (-30 / 20), 1e-4)
    sil = rms < thr
    idx = np.where(~sil)[0]
    if idx.size == 0: return [], 0.0, 0.0
    a, b = idx[0], idx[-1]
    runs, i = [], a
    while i <= b:
        if sil[i]:
            j = i
            while j <= b and sil[j]: j += 1
            if (j - i) * h >= min_len: runs.append((i * h, j * h))
            i = j
        else: i += 1
    return runs, a * h, (b + 1) * h


def pitch_track(x, sr=SR, lo_hz=70, hi_hz=400):
    """Autocorrelation pitch tracker (FFT based). Returns (times, f0) for voiced 40 ms frames at a 10 ms hop;
    f0 is NaN where unvoiced. Octave jumps are cleaned with a 5-frame median and a 7-semitone neighbour check."""
    fr, hop = int(sr * 0.04), int(sr * 0.01)
    n = (len(x) - fr) // hop
    if n < 10: return np.array([]), np.array([])
    idx = np.arange(fr)[None, :] + hop * np.arange(n)[:, None]
    w = x[idx]; w = w - w.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean(w ** 2, axis=1))
    F = np.fft.rfft(w, 2 * fr, axis=1)
    ac = np.fft.irfft(F * np.conj(F), axis=1)[:, :fr]
    lo, hi = int(sr / hi_hz), int(sr / lo_hz)
    seg = ac[:, lo:hi]
    k = np.argmax(seg, axis=1) + lo
    peak = ac[np.arange(n), k] / (ac[:, 0] + 1e-12)
    loud = rms > np.percentile(rms, 90) * 0.1
    f0 = np.where(loud & (peak > 0.5), sr / k, np.nan)
    st = 12 * np.log2(f0)
    clean = st.copy()
    for i in range(n):                              # median of the voiced neighbours; drop frames that jump
        nb = st[max(0, i - 2):i + 3]; nb = nb[~np.isnan(nb)]
        if np.isnan(st[i]): continue
        if len(nb) >= 3 and abs(st[i] - np.median(nb)) > 7: clean[i] = np.nan
    if np.any(~np.isnan(clean)):                      # nobody speaks more than an octave either side of their own median
        med = np.nanmedian(clean); clean[np.abs(clean - med) > 12] = np.nan
    f0 = 2 ** (clean / 12)
    return (np.arange(n) * hop + fr / 2) / sr, f0


def contour(t, st, a, b, npts=16):
    """Pitch contour of one sentence in semitones relative to its own median, resampled to npts points."""
    m = (t >= a) & (t < b) & ~np.isnan(st)
    if m.sum() < 15: return None
    tt, ss = t[m], st[m]
    ss = ss - np.median(ss)
    return np.interp(np.linspace(a, b, npts), tt, ss)


def pitch_report(x, sr, sent_ranges):
    t, f0 = pitch_track(x, sr)
    ok = ~np.isnan(f0)
    if ok.sum() < 30:
        return {"voiced_fraction": 0.0, "median_hz": None, "sd_st": 0.0, "spread_p5_p95_st": 0.0,
                "sentence_median_sd_st": 0.0, "contour_diff_st": 0.0}
    st = 12 * np.log2(f0)
    v = st[ok]
    rep = {"voiced_fraction": round(float(ok.mean()), 3), "median_hz": round(float(np.median(f0[ok])), 1),
           "sd_st": round(float(np.std(v)), 2), "spread_p5_p95_st": round(float(np.percentile(v, 95) - np.percentile(v, 5)), 2)}
    meds, cons = [], []
    for a, b in sent_ranges:
        m = (t >= a) & (t < b) & ok
        if m.sum() >= 15: meds.append(float(np.median(st[m])))
        c = contour(t, st, a, b)
        if c is not None: cons.append(c)
    rep["sentence_median_sd_st"] = round(float(np.std(meds)), 2) if len(meds) > 1 else 0.0
    if len(cons) > 1:
        C = np.array(cons)
        d = [float(np.sqrt(np.mean((C[i] - C[j]) ** 2))) for i in range(len(C)) for j in range(i + 1, len(C))]
        rep["contour_diff_st"] = round(float(np.mean(d)), 2)
        rep["within_sentence_range_st"] = round(float(np.mean(C.max(axis=1) - C.min(axis=1))), 2)
    else:
        rep["contour_diff_st"] = 0.0
    rep["sentences_measured"] = len(cons)
    return rep


def brightness(x, sr=SR):
    """Spectral centroid (Hz) of the loud frames: higher = brighter, thinner sound. A proxy, not a judgement."""
    fr = int(sr * 0.032); n = len(x) // fr
    if n < 4: return None
    w = x[:n * fr].reshape(n, fr) * np.hanning(fr)
    rms = np.sqrt(np.mean(w ** 2, axis=1)); keep = rms > np.percentile(rms, 90) * 0.1
    S = np.abs(np.fft.rfft(w[keep], axis=1)); f = np.fft.rfftfreq(fr, 1 / sr)
    return round(float(np.mean((S * f).sum(axis=1) / (S.sum(axis=1) + 1e-12))), 0)


def loudness(path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    s = p.stderr.split("Summary:")[-1]
    g = lambda pat: (lambda m: float(m.group(1)) if m else None)(re.search(pat, s))
    return {"integrated_lufs": g(r"I:\s+(-?[\d.]+) LUFS"), "lra": g(r"LRA:\s+([\d.]+) LU"), "true_peak_db": g(r"Peak:\s+(-?[\d.]+) dBFS")}


def clipping(path):
    x = load_audio(path, 48000)
    return int(np.sum(np.abs(x) >= 0.999)), float(20 * np.log10(max(np.max(np.abs(x)), 1e-9)))


# ------------------------------------------------------------------ the report
def listen(path, text=None, episode=None, words_json=None, prompt=None):
    x = load_audio(path)
    dur = len(x) / SR
    ref, nw, sents = reference(text, episode, words_json)
    hw = transcribe(x, SR, prompt)
    hyp, hsrc = [], []
    for w, a, b in hw:
        for tok in normalize(w): hyp.append(tok); hsrc.append((a, b))
    ops = align_tokens([r["tok"] for r in ref], hyp)
    sub = sum(o[0] == "sub" for o in ops); dele = sum(o[0] == "del" for o in ops); ins = sum(o[0] == "ins" for o in ops)
    wrong = []
    for op, r, h, i, j in ops:
        if op == "ok": continue
        s = sents[ref[i]["sent"]] if i >= 0 else None
        ctx = " ".join(w for w, _ in s)[:70] if s else ""
        wrong.append({"said": r or "(extra)", "heard": h or "(missing)", "in": ctx})
    # per-sentence time ranges from the recogniser (used when no words.json is given)
    rng = {}
    for op, r, h, i, j in ops:
        if i >= 0 and j >= 0:
            a, b = hsrc[j]; s = ref[i]["sent"]
            lo, hi = rng.get(s, (a, b)); rng[s] = (min(lo, a), max(hi, b))
    sent_ranges = [rng[k] for k in sorted(rng)]
    if words_json:
        wd = json.load(open(words_json, encoding="utf-8"))
        by = {}
        for w in wd["words"]: by.setdefault(w["sentence"], []).append(w)
        sent_ranges = [(v[0]["start"], v[-1]["end"]) for k, v in sorted(by.items())]
    runs, s0, s1 = silence_runs(x, SR, 0.15)
    inside = []
    for a, b in runs:                                  # a silence is "inside a sentence" if no sentence boundary lies in it
        # the recogniser smears a word over the pause before it, but where a sentence's last word ENDS is reliable (it is early
        # by about 0.1 s): a silence that starts just after that is the gap between sentences
        if any(sent_ranges[i][1] - 0.15 <= a <= sent_ranges[i][1] + 0.9 for i in range(len(sent_ranges) - 1)): continue
        inside.append(b - a)
    first = hsrc[0][0] if hsrc else s0; last = hsrc[-1][1] if hsrc else s1
    span = max(last - first, 1e-6)
    paused = sum(b - a for a, b in runs if first <= a <= last)
    pauses = {"count": len(runs), "mean_s": round(float(np.mean([b - a for a, b in runs])), 3) if runs else 0.0,
              "longest_s": round(max([b - a for a, b in runs], default=0.0), 3),
              "over_0_8s": int(sum(b - a > 0.8 for a, b in runs)),
              "longest_inside_sentence_s": round(max(inside, default=0.0), 3), "min_counted_s": 0.15}
    rep = {"file": path, "duration_s": round(dur, 3), "words_ref": nw,
           "wpm_total": round(len(hyp) / span * 60, 1) if hyp else 0,
           "wpm_speaking": round(len(hyp) / max(span - paused, 1e-6) * 60, 1) if hyp else 0,
           "wer": round((sub + dele + ins) / max(1, len(ref)), 4), "errors": sub + dele + ins, "sub": sub, "missing": dele, "extra": ins,
           "misheard": wrong, "heard": " ".join(w for w, _, _ in hw),
           "pauses": pauses, "pitch": pitch_report(x, SR, sent_ranges), "brightness_hz": brightness(x)}
    rep["loudness"] = loudness(path)
    clips, peak = clipping(path)
    rep["loudness"].update({"clipped_samples": clips, "sample_peak_db": round(peak, 2)})
    if words_json:
        tdev = []
        wd_words = wd["words"]
        first_tok = {}
        for q, r in enumerate(ref): first_tok.setdefault(r["written"], q)
        okmap = {i: j for op, r, h, i, j in ops if op == "ok"}
        if len(wd_words) == nw:
            for k, w in enumerate(wd_words):
                q = first_tok.get(k)
                if q in okmap: tdev.append(abs(w["start"] - hsrc[okmap[q]][0]))
        if tdev:
            rep["timing_vs_recogniser"] = {"words_compared": len(tdev), "median_ms": round(float(np.median(tdev)) * 1000, 1),
                                           "mean_ms": round(float(np.mean(tdev)) * 1000, 1),
                                           "p90_ms": round(float(np.percentile(tdev, 90)) * 1000, 1),
                                           "max_ms": round(float(np.max(tdev)) * 1000, 1)}
    rep["word_times"] = [{"word": w, "start": round(a, 3), "end": round(b, 3)} for w, a, b in hw]
    return rep


def score(r):
    """One number for ranking (0-100). Intelligibility first (50), then pitch variation (25 + 10), pace (10), tidiness (5)."""
    p = r["pitch"]
    s = 50 * (1 - min(1.0, r["wer"] / 0.05))
    s += 25 * min(1.0, p["spread_p5_p95_st"] / 10.0)
    s += 10 * min(1.0, p.get("contour_diff_st", 0) / 3.0)
    s += 10 * (1.0 if 160 <= r["wpm_speaking"] <= 215 else max(0.0, 1 - abs(r["wpm_speaking"] - 187) / 60))
    s += 5 * (1.0 if r["pauses"]["longest_inside_sentence_s"] <= 0.6 and r["loudness"]["clipped_samples"] == 0 else 0.0)
    return round(s, 1)


def table(reports):
    rows = sorted(reports, key=lambda r: -score(r))
    L = ["%-3s %-34s %6s %5s %5s %6s %7s %7s %7s %6s %5s %s" % ("#", "file", "secs", "wpmT", "wpmS", "WER%", "spread", "ctrDif", "sentSD", "maxPau", "clip", "score")]
    for k, r in enumerate(rows, 1):
        p = r["pitch"]
        L.append("%-3d %-34s %6.1f %5.0f %5.0f %6.1f %7.1f %7.1f %7.1f %6.2f %5d %5.1f" % (
            k, os.path.basename(r["file"])[:34], r["duration_s"], r["wpm_total"], r["wpm_speaking"], r["wer"] * 100,
            p["spread_p5_p95_st"], p.get("contour_diff_st", 0), p["sentence_median_sd_st"],
            r["pauses"]["longest_inside_sentence_s"], r["loudness"]["clipped_samples"], score(r)))
    L.append("columns: wpmT = words/min first to last word incl. pauses; wpmS = excluding silences over 0.15 s; spread = pitch 5th-95th "
             "percentile (semitones); ctrDif = how much pitch contours differ between sentences (st); sentSD = sd of sentence median pitch (st); "
             "maxPau = longest silence inside a sentence (s); score = 50 intelligibility + 35 pitch variation + 10 pace + 5 tidiness")
    return "\n".join(L)


def _jsonable(o):
    if isinstance(o, np.generic): return o.item()
    raise TypeError(type(o))


def _text_arg(t):
    if t and t.startswith("@"):
        return open(t[1:], encoding="utf-8").read()
    return t


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m studio.ears", description=__doc__.split("\n")[0])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--text"); ap.add_argument("--episode"); ap.add_argument("--words"); ap.add_argument("--out")
    ap.add_argument("--compare", nargs="+", metavar="FILE")
    ap.add_argument("--no-detail", action="store_true", help="leave word_times and heard out of the printed JSON")
    a = ap.parse_args(argv)
    if not (a.text or a.episode): ap.error("give --text or --episode")
    text = _text_arg(a.text)
    try:
        if a.compare:
            reps = [listen(f, text, a.episode) for f in a.compare]
            print(table(reps))
            if a.out: json.dump(reps, open(a.out, "w"), indent=1, default=_jsonable)
            return 0
        if not a.file: ap.error("give a FILE or --compare")
        rep = listen(a.file, text, a.episode, a.words)
    except Exception as e:
        print("ears: %s: %s" % (type(e).__name__, e), file=sys.stderr); return 1
    if a.out: json.dump(rep, open(a.out, "w"), indent=1, default=_jsonable)
    show = {k: v for k, v in rep.items() if not (a.no_detail and k in ("word_times", "heard"))}
    print(json.dumps(show, indent=1, default=_jsonable))
    return 0


if __name__ == "__main__":
    sys.exit(main())
