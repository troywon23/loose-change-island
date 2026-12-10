"""align.py: when is each written word spoken? (STUDIO_SPEC.md 6.1 item 6)

Three sources, best first. Each returns one (start, end) pair per WRITTEN word of a sentence, seconds from the
start of the sentence audio, in order, never overlapping:

  1. engine_durations   the TTS model's own phoneme durations (Kokoro: the duration tensor of its graph, see
                        voice.py). Exact for the audio the model made. Used when the engine's words can be matched
                        one-to-one with the spoken words; otherwise this returns None.
  2. asr_alignment      faster-whisper word times for the one sentence, aligned to the written words with a proper
                        sequence alignment (Needleman-Wunsch with a graded substitution cost), so a misheard or
                        dropped word does not shift the others. Words the recogniser missed are placed in the gap
                        between their neighbours, spaced by syllable weight. Word edges next to a real silence are
                        snapped to the silence.
  3. weights_only       last resort: the whole sentence's sound spread by syllable weight (what the old code did).

    python3 -m studio.align --verify         build a 450-word text, align it every way, compare, print JSON
    python3 -m studio.align FILE --text ...  align any audio file to a text (recogniser based), print JSON
"""
import json, os, re, sys
import numpy as np

from . import episode as E
from . import build_dir
from . import ears

PUNCT_PH = set(";:,.!?—…\"'()-– ")
MIN_WORD = 0.03


def _has_word(tok):
    return bool(re.search(r"\w", tok))


def _tokens_of(spoken):
    """One written word's spoken form -> its speakable pieces (a lone dash is not one)."""
    return [t for t in spoken.split() if _has_word(t)] or [spoken]


# ------------------------------------------------------------------ 1. engine durations
def engine_groups(timings):
    """Phoneme timings [(phoneme, start, end)] -> one (start, end) per phoneme word (words split at ' ')."""
    groups, cur = [], []
    for ph, a, b in timings:
        if ph == " ":
            if cur: groups.append(cur); cur = []
        elif ph in PUNCT_PH:
            if cur and ph in ";:,.!?—…": groups.append(cur); cur = []
        else:
            cur.append((a, b))
    if cur: groups.append(cur)
    return [(g[0][0], g[-1][1]) for g in groups]


def from_engine(spoken_words, timings):
    """Written word k owns len(tokens) consecutive phoneme words. When the phonemiser has merged or split words
    (espeak writes "on the" as one word, "all at once" as two), a small dynamic programme matches tokens to phoneme
    words and splits a merged one by syllable weight. Returns [(start, end)] or None when nothing sensible fits."""
    if not timings: return None
    groups = engine_groups(timings)
    toks = [(k, t) for k, sp in enumerate(spoken_words) for t in _tokens_of(sp)]
    if not groups or not toks: return None
    tw = [weight(t) for _, t in toks]
    if len(toks) == len(groups):
        spans = list(groups)
    else:
        spans = _map_tokens(toks, tw, groups)
        if spans is None: return None
    out = [None] * len(spoken_words)
    for (k, _), (a, b) in zip(toks, spans):
        out[k] = (a, b) if out[k] is None else (min(out[k][0], a), max(out[k][1], b))
    return _fix(out)


def _map_tokens(toks, tw, groups, maxk=4):
    """Monotone many-to-many matching of tokens to phoneme words. Returns one (start, end) per token, or None."""
    n, g = len(toks), len(groups)
    tot_w = sum(tw); tot_d = groups[-1][1] - groups[0][0]
    cw = np.concatenate([[0], np.cumsum(tw)])
    INF = 1e9
    D = np.full((n + 1, g + 1), INF); D[0, 0] = 0; back = {}
    def fn(t): return E.clean(t) in E.FUNC or len(E.clean(t)) <= 2
    for i in range(n + 1):
        for j in range(g + 1):
            if D[i, j] >= INF: continue
            for di in range(0, maxk + 1):
                for dj in range(0, maxk + 1):
                    if (di == 0) == (dj == 0) and not (di == 1 and dj == 1): 
                        if not (di and dj): continue
                    if di > 1 and dj > 1: continue
                    if di == 0 or dj == 0: continue
                    ni, nj = i + di, j + dj
                    if ni > n or nj > g: continue
                    if di == 1 and dj == 1: c = 0.0
                    elif dj == 1:                                           # di tokens in one phoneme word
                        ts = [toks[q][1] for q in range(i, ni)]
                        c = 0.3 * (di - 1) if sum(not fn(t) for t in ts) <= 1 else 4.0
                    else:                                                  # one token over dj phoneme words
                        t = toks[i][1]
                        c = 0.5 * (dj - 1) if re.search(r"[-\d]", t) or len(E.clean(t)) > 8 else 4.0
                    d0, d1 = groups[j][0], groups[nj - 1][1]
                    c += 40 * ((d1 - d0) / tot_d - (cw[ni] - cw[i]) / tot_w) ** 2
                    if D[i, j] + c < D[ni, nj]: D[ni, nj] = D[i, j] + c; back[(ni, nj)] = (i, j)
    if D[n, g] >= INF: return None
    path, node = [], (n, g)
    while node != (0, 0): path.append((back[node], node)); node = back[node]
    out = [None] * n
    for (i, j), (ni, nj) in path[::-1]:
        d0, d1 = groups[j][0], groups[nj - 1][1]
        if ni - i == 1: out[i] = (d0, d1)
        else:
            seg = np.concatenate([[0], np.cumsum(tw[i:ni])]) / sum(tw[i:ni])
            for q in range(i, ni): out[q] = (d0 + (d1 - d0) * seg[q - i], d0 + (d1 - d0) * seg[q - i + 1])
    return out


# ------------------------------------------------------------------ 2. recogniser + sequence alignment
def _edit(a, b):
    n, m = len(a), len(b)
    if n == 0 or m == 0: return max(n, m)
    d = list(range(m + 1))
    for i in range(1, n + 1):
        prev, d[0] = d[0], i
        for j in range(1, m + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
            prev, d[j] = d[j], cur
    return d[m]


def sub_cost(r, h):
    """0 for the same word, up to 1 for a different one; a near-miss spelling (heard 'Mena' for 'Mina') is cheap."""
    if r == h: return 0.0
    return min(1.0, _edit(r, h) / max(len(r), len(h), 1)) * 1.2


def nw_align(ref, hyp, gap=0.7):
    """Needleman-Wunsch on token lists. Returns list of (i or None, j or None) pairs in order."""
    n, m = len(ref), len(hyp)
    D = np.zeros((n + 1, m + 1)); D[:, 0] = np.arange(n + 1) * gap; D[0, :] = np.arange(m + 1) * gap
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j] + gap, D[i, j - 1] + gap, D[i - 1, j - 1] + sub_cost(ref[i - 1], hyp[j - 1]))
    pairs, i, j = [], n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and abs(D[i, j] - (D[i - 1, j - 1] + sub_cost(ref[i - 1], hyp[j - 1]))) < 1e-9:
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif i > 0 and abs(D[i, j] - (D[i - 1, j] + gap)) < 1e-9:
            pairs.append((i - 1, None)); i -= 1
        else:
            pairs.append((None, j - 1)); j -= 1
    return pairs[::-1]


def weight(word):
    """Relative spoken length of a word: syllables plus a constant, function words lighter."""
    w = E.syllables(word) + 0.55
    return w * (0.5 if E.clean(word) in E.FUNC else 1.0)


def from_asr(audio16, spoken_words, written_words=None, hyp=None):
    """audio16: 16 kHz mono float32 of ONE sentence. hyp: precomputed [(word, start, end)] or None to run the recogniser.
    Returns ([(start, end)] per written word, number of written words the recogniser did not hear)."""
    if hyp is None:
        pad = np.zeros(int(0.25 * ears.SR), dtype=np.float32)          # a little silence helps the first word
        hyp = [(w, a - 0.25, b - 0.25) for w, a, b in ears.transcribe(np.concatenate([pad, audio16, pad]))]
    ref_tok, owner = [], []                                            # one entry per ref token, owner = written word
    for k, sp in enumerate(spoken_words):
        for t in ears.normalize(" ".join(_tokens_of(sp))) or [E.clean(sp) or "x"]:
            ref_tok.append(t); owner.append(k)
    hyp_tok, hsrc = [], []
    for w, a, b in hyp:
        toks = ears.normalize(w) or [E.clean(w) or "x"]
        for q, t in enumerate(toks):                                   # a heard "twenty" "one" pair shares the span
            hyp_tok.append(t); hsrc.append((a + (b - a) * q / len(toks), a + (b - a) * (q + 1) / len(toks)))
    n = len(spoken_words)
    anchors = [None] * n                                               # (start, end) heard, per written word
    for i, j in nw_align(ref_tok, hyp_tok):
        if i is None or j is None: continue
        if sub_cost(ref_tok[i], hyp_tok[j]) > 0.8: continue            # an unrelated word is not an anchor
        k = owner[i]; a, b = hsrc[j]
        anchors[k] = (a, b) if anchors[k] is None else (min(anchors[k][0], a), max(anchors[k][1], b))
    missing = sum(a is None for a in anchors)
    if missing == n: return None, missing
    words = written_words or spoken_words
    return _fill(anchors, words), missing


def _fill(anchors, words):
    """Place unheard words between their heard neighbours by syllable weight."""
    n = len(anchors); out = list(anchors)
    known = [k for k in range(n) if anchors[k] is not None]
    def spread(lo_k, hi_k, t0, t1):                                    # words lo_k..hi_k-1 share [t0, t1]
        ks = list(range(lo_k, hi_k))
        if not ks: return
        w = np.array([weight(words[k]) for k in ks]); c = np.concatenate([[0], np.cumsum(w)]) / w.sum()
        for q, k in enumerate(ks): out[k] = (t0 + (t1 - t0) * c[q], t0 + (t1 - t0) * c[q + 1])
    first, last = known[0], known[-1]
    if first > 0:                                                      # before the first heard word: take 0.18 s per word
        span = min(0.18 * first, max(anchors[first][0], 0.0)) or 0.18 * first
        spread(0, first, anchors[first][0] - span, anchors[first][0])
    for a, b in zip(known, known[1:]):
        if b > a + 1: spread(a + 1, b, anchors[a][1], anchors[b][0])
    if last < n - 1:
        spread(last + 1, n, anchors[last][1], anchors[last][1] + 0.18 * (n - 1 - last))
    return _fix(out)


ENGINE_LAG = 0.050     # Kokoro's phoneme clock runs this much behind the sound (median 45 to 61 ms over about 35 real pauses in each of three voices)


EARLY = 0.040          # further lean toward early: a caption a frame early looks right, a frame late looks wrong


def refine_engine(times, audio, sr):
    """Engine times -> caption times: remove the engine's constant lag (and lean 40 ms early), then put edges on the
    real silences, so a word after a pause starts exactly where the sound resumes."""
    sh = ENGINE_LAG + EARLY
    t = [(max(0.0, a - sh), max(0.0, b - sh)) for a, b in times]
    return snap_to_silence(_fix(t), audio, sr)


def snap_to_silence(times, audio, sr, thr_db=-38, min_gap=0.08, reach=0.3):
    """Where the audio really goes quiet between two words, move the end of the word before and the start of the
    next to the edges of that quiet stretch (the recogniser tends to smear a word across a pause)."""
    hop = int(sr * 0.005); n = len(audio) // hop
    if n < 4: return times
    rms = np.sqrt(np.mean(audio[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-14)
    quiet = rms < rms.max() * 10 ** (thr_db / 20)
    runs, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) * 0.005 >= min_gap and i > 0 and j < n: runs.append((i * 0.005, j * 0.005))
            i = j
        else: i += 1
    out = [list(t) for t in times]
    for a, b in runs:
        for k in range(len(out) - 1):
            e, s = out[k][1], out[k + 1][0]
            if abs(e - a) <= reach and abs(s - b) <= reach and a < b:
                out[k][1] = max(out[k][0] + MIN_WORD, a); out[k + 1][0] = min(out[k + 1][1] - MIN_WORD, b)
    return _fix([tuple(t) for t in out])


# ------------------------------------------------------------------ 3. weights only
def from_weights(words, t0, t1):
    w = np.array([weight(x) for x in words]); c = np.concatenate([[0], np.cumsum(w)]) / w.sum()
    return _fix([(t0 + (t1 - t0) * c[k], t0 + (t1 - t0) * c[k + 1]) for k in range(len(words))])


# ------------------------------------------------------------------ common
def _fix(times):
    """In order, no overlap, each at least MIN_WORD long, no negative times."""
    out, prev = [], 0.0
    for a, b in times:
        a = max(float(a), prev, 0.0); b = max(float(b), a + MIN_WORD)
        out.append((a, b)); prev = b
    return out


def check_words(times, n=None):
    """Problems with a list of word times (empty list = fine)."""
    bad = []
    if n is not None and len(times) != n: bad.append("expected %d word times, got %d" % (n, len(times)))
    prev = -1.0
    for k, t in enumerate(times):
        if t is None or t[0] is None or t[1] is None: bad.append("word %d has no time" % (k + 1)); continue
        if not t[1] > t[0]: bad.append("word %d ends before it starts" % (k + 1))
        if t[0] < prev - 1e-9: bad.append("word %d starts before the word before it ends" % (k + 1))
        prev = t[1]
    return bad


# ------------------------------------------------------------------ verification on a long text
LONG_TEXT = (
    "I found the note on a Tuesday. It was taped to my locker, and it had my name on it. \"Don't open it,\" said Mina. "
    "\"What if it's a prank?\" I opened it anyway. Inside were six words: You have one wish. Choose carefully. I laughed. "
    "Then I stopped laughing, because the note was getting warm in my hand. That night I could not sleep. What would you wish for? "
    "I thought about money. I thought about my grandmother. And then, very quietly, I said it out loud. "
    "By Wednesday the whole school knew about the note, although I had told nobody except Mina. Mr. Whiskers, the janitor's old cat, "
    "followed me from room to room, as if he knew something I did not. In science class my pencil rolled off the desk twice, and both "
    "times it stopped exactly at the toe of my left shoe. \"That's strange,\" whispered Mina. \"Very strange,\" I said. "
    "At lunch I opened my tray and found a second note folded inside my napkin. It said: Be careful what you ask for! "
    "I did not eat anything. Was somebody watching me? Was it a joke, or was it something much bigger? I could not tell. "
    "After school we walked home the long way, past the bakery, past the bridge, past the empty field where my grandfather used to fly his "
    "red kite. The wind was soft and warm, and the sky had turned the color of peaches. Mina stopped suddenly and grabbed my sleeve. "
    "\"Look,\" she said. On the bench by the river sat a small brown box, tied with a blue ribbon, with my name written across the lid. "
    "My hands shook as I lifted it. Inside there was nothing at all, only a single feather and a tiny silver key. "
    "I turned the key over and over. It was cold now, not warm, and strangely heavy. Then the church bells began to ring, one, two, three, "
    "four, five, six times, and with every bell the feather glowed a little brighter. I held my breath. Six words, six bells. "
    "Mina squeezed my arm. \"Whatever you wish for,\" she said, \"please make it a good one.\" I closed my eyes. "
    "I thought about the money, and the bakery, and the red kite, and the long quiet kitchen where my grandmother sat alone every evening, "
    "waiting for the phone to ring. And I knew, all at once, exactly what I wanted. I opened my mouth. The wind stopped. "
    "The river stopped. Even the bells seemed to stop, halfway through a note, to listen. I took a breath, and I said it. "
    "Nobody believed me later, of course. Grown-ups never do. But on that cold evening, with the river quiet and the feather glowing in my hand, "
    "I knew that everything had changed."
)


def verify(engine="kokoro", voice=None, text=None):
    """Make a long narration, align it by engine durations and by the recogniser, and compare with a whole-file
    recogniser run (different audio context, so not just a re-run of the same call). Returns a report dict."""
    from . import voice as V
    text = text or LONG_TEXT
    sents = V.sentences_from_text(text)
    voice_cfg = {"engine": engine, "voice": voice or V.HOUSE["voice"], "speed": 1.0}
    res = V.synthesize(sents, voice_cfg, lead=0.2, tail=1.2, gap=None, want_asr_alignment=True)
    import tempfile, os, soundfile as sf
    tmp = tempfile.mkdtemp(prefix="align_verify_", dir=os.path.join(V.BUILD, "_cache"))
    wav = os.path.join(tmp, "long.wav"); sf.write(wav, res["audio"], 48000, subtype="PCM_16")
    flat = [w for s in res["sentence_words"] for w in s]
    n_written = sum(len(s["words"]) for s in sents)
    rep = {"words": n_written, "seconds": round(len(res["audio"]) / 48000, 2), "voice": voice_cfg["voice"]}
    rep["problems_engine"] = check_words(res["engine_flat"], n_written) if res["engine_flat"] else ["engine times unavailable"]
    rep["problems_asr"] = check_words(res["asr_flat"], n_written)
    rep["sentences_engine_matched"] = "%d of %d" % (res["engine_ok"], len(sents))
    # whole-file recogniser, independent context
    x = ears.load_audio(wav); hw = ears.transcribe(x)
    hyp, hsrc = [], []
    for w, a, b in hw:
        for t in ears.normalize(w): hyp.append(t); hsrc.append((a, b))
    ref_tok, owner = [], []
    for k, sp in enumerate(res["spoken_flat"]):
        for t in ears.normalize(sp): ref_tok.append(t); owner.append(k)
    ok = {}
    for op, r, h, i, j in ears.align_tokens(ref_tok, hyp):
        if op == "ok" and owner[i] not in ok: ok[owner[i]] = hsrc[j]
    def cmp(name, flat):
        d_start = np.array([abs(flat[k][0] - ok[k][0]) for k in ok]) * 1000
        d_end = np.array([abs(flat[k][1] - ok[k][1]) for k in ok]) * 1000
        sg = np.array([flat[k][0] - ok[k][0] for k in ok]) * 1000
        se = silence_ends(res["audio"], 48000)
        far = np.array([bool(len(se) == 0 or np.min(np.abs(se - flat[k][0])) > 0.35) for k in ok])      # not right after a pause
        dm = d_start[far]
        return {"in_continuous_speech": {"words": int(far.sum()), "median_ms": round(float(np.median(dm)), 1), "p90_ms": round(float(np.percentile(dm, 90)), 1)},
                "right_after_a_pause": {"words": int((~far).sum()), "median_ms": round(float(np.median(d_start[~far])), 1), "p90_ms": round(float(np.percentile(d_start[~far], 90)), 1)},
                "words_compared": len(d_start), "start_signed_median_ms": round(float(np.median(sg)), 1), "start_mean_ms": round(float(d_start.mean()), 1),
                "start_median_ms": round(float(np.median(d_start)), 1), "start_p90_ms": round(float(np.percentile(d_start, 90)), 1),
                "start_max_ms": round(float(d_start.max()), 1), "end_mean_ms": round(float(d_end.mean()), 1), "end_max_ms": round(float(d_end.max()), 1),
                "worst_word": res["written_flat"][list(ok)[int(np.argmax(d_start))]]}
    if res["engine_flat"]: rep["engine_vs_whole_file_recogniser"] = cmp("engine", res["engine_flat"])
    rep["asr_alignment_vs_whole_file_recogniser"] = cmp("asr", res["asr_flat"])
    if res["engine_flat"]:
        d = np.array([abs(res["engine_flat"][k][0] - res["asr_flat"][k][0]) for k in range(n_written)]) * 1000
        rep["engine_vs_asr_alignment_start_ms"] = {"mean": round(float(d.mean()), 1), "median": round(float(np.median(d)), 1),
                                                   "p90": round(float(np.percentile(d, 90)), 1), "max": round(float(d.max()), 1)}
    # acoustic check that needs no recogniser: words that follow a silence start where the sound starts
    if res["engine_flat"]: rep["engine_vs_acoustic_onsets"] = acoustic_onset_check(res["audio"], 48000, res["engine_flat"])
    rep["whole_file_wer"] = round(sum(1 for o in ears.align_tokens(ref_tok, hyp) if o[0] != "ok") / len(ref_tok), 4)
    return rep


def silence_ends(audio, sr, min_sil=0.12, thr_db=-38):
    hop = int(sr * 0.005); n = len(audio) // hop
    rms = np.sqrt(np.mean(audio[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-14)
    quiet = rms < rms.max() * 10 ** (thr_db / 20)
    ends, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) * 0.005 >= min_sil and j < n: ends.append(j * 0.005)
            i = j
        else: i += 1
    return np.array(ends)


def acoustic_onset_check(audio, sr, flat, min_sil=0.12, thr_db=-38):
    """For every word whose start follows a real silence (>= min_sil) in the audio, how far is our start from where the
    sound actually resumes? Needs no recogniser."""
    hop = int(sr * 0.005); n = len(audio) // hop
    rms = np.sqrt(np.mean(audio[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-14)
    quiet = rms < rms.max() * 10 ** (thr_db / 20)
    ends, i = [], 0                                                    # where each silence ends (sound resumes)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) * 0.005 >= min_sil and j < n: ends.append(j * 0.005)
            i = j
        else: i += 1
    ends = np.array(ends); d = []
    for a, b in flat:
        if len(ends):
            k = int(np.argmin(np.abs(ends - a)))
            if abs(ends[k] - a) < 0.15: d.append(abs(ends[k] - a) * 1000)
    if not d: return None
    d = np.array(d)
    return {"words_after_silence": len(d), "mean_ms": round(float(d.mean()), 1), "p90_ms": round(float(np.percentile(d, 90)), 1), "max_ms": round(float(d.max()), 1)}


def compare_to_asr(episode_path, folder, margin=0.3):
    """An independent check of words.json: the recogniser hears each sentence on its own (cut from narration.wav with
    `margin` seconds around it) and its word starts are compared with ours. The recogniser smears a word that follows a
    silence back into the silence (it puts the first word of a sentence at the start of the clip), so the numbers are
    given twice: for words inside a phrase (no pause before them: the fair comparison) and for words after a pause.
    -> dict with both, in milliseconds (asr start minus our start; negative = the recogniser is earlier)."""
    import soundfile as sf
    ep = E.load(episode_path)
    x, sr = sf.read(os.path.join(folder, "narration.wav"), dtype="float32")
    words = json.load(open(os.path.join(folder, "words.json"), encoding="utf-8"))["words"]
    k16 = 16000; rows = []
    for s in ep["narration"]:
        mine = [w for w in words if w["sentence"] == s["index"]]
        a = max(0.0, mine[0]["start"] - margin); b = min(len(x) / sr, mine[-1]["end"] + margin)
        seg = x[int(a * sr):int(b * sr)]
        n = int(len(seg) * k16 / sr); x16 = np.interp(np.linspace(0, len(seg) - 1, n), np.arange(len(seg)), seg).astype(np.float32)
        t, _ = from_asr(x16, E.spoken_words(ep, s), s["words"])
        if t is None: continue
        for k, (w, (ta, _)) in enumerate(zip(mine, t)):
            prev_end = words[w["index"] - 1]["end"] if w["index"] else 0.0
            rows.append({"sid": s["id"], "word": w["word"], "ours": w["start"], "diff": ta + a - w["start"],
                         "after_pause": k == 0 or w["start"] - prev_end >= 0.12})
    def stats(sel):
        d = np.array([r["diff"] for r in sel])
        if not len(d): return None
        return {"words": len(d), "signed_median_ms": round(float(np.median(d)) * 1000), "median_ms": round(float(np.median(abs(d))) * 1000),
                "mean_ms": round(float(np.mean(abs(d))) * 1000), "p90_ms": round(float(np.percentile(abs(d), 90)) * 1000),
                "max_ms": round(float(abs(d).max()) * 1000), "over_150_ms": int((abs(d) > 0.15).sum())}
    over = sorted((r for r in rows if not r["after_pause"] and abs(r["diff"]) > 0.15), key=lambda r: -abs(r["diff"]))
    return {"method": "faster-whisper on each sentence alone, then word alignment (align.from_asr)", "all": stats(rows),
            "inside_phrase": stats([r for r in rows if not r["after_pause"]]), "after_pause": stats([r for r in rows if r["after_pause"]]),
            "inside_phrase_over_150_ms": [{"sid": r["sid"], "word": r["word"], "at": round(r["ours"], 2), "diff_ms": round(r["diff"] * 1000)} for r in over]}


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="python3 -m studio.align")
    ap.add_argument("file", nargs="?"); ap.add_argument("--text"); ap.add_argument("--verify", action="store_true")
    ap.add_argument("--voice"); ap.add_argument("--out")
    ap.add_argument("--compare", metavar="EPISODE", help="compare build/<id>/words.json with a per-sentence recogniser pass")
    a = ap.parse_args(argv)
    if a.compare:
        ep = E.load(a.compare); rep = compare_to_asr(a.compare, build_dir(ep["id"]))
    elif a.verify:
        rep = verify(voice=a.voice)
    elif a.file and a.text:
        txt = open(a.text[1:]).read() if a.text.startswith("@") else a.text
        words = E.split_words(txt); x = ears.load_audio(a.file)
        t, miss = from_asr(x, words)
        if t is None: print("no words heard", file=sys.stderr); return 1
        rep = {"words": [{"word": w, "start": round(s, 3), "end": round(e, 3)} for w, (s, e) in zip(words, t)], "not_heard": miss}
    else:
        ap.error("give --verify, or FILE and --text")
    if a.out: json.dump(rep, open(a.out, "w"), indent=1)
    print(json.dumps(rep, indent=1)); return 0


if __name__ == "__main__":
    sys.exit(main())
