"""Mix: narration + music + sound effects -> mix.wav (STUDIO_SPEC 6.4).

    python3 -m studio.mix build/<id>/plan.json [--force]    reads narration.wav music.wav sfx.wav words.json plan.json
    python3 -m studio.mix --selftest                        real speech (an audition mp3), real word times from the recogniser

What it does, in order:
  1. Speech spans from words.json (words closer than 0.35 s are one span).
  2. Music: a zero-phase EQ that leaves room for the voice (high-pass 60 Hz, a 6 dB dip at 1.2 kHz and a 3 dB dip at 2.4 kHz, low-pass 10 kHz),
     then a smooth duck.  In speech the music sits ABOUT 20 dB below the voice (hard floor 18.5 dB, measured on 0.5 s
     windows); in pauses it rises (up to +10 dB for a pause of 0.6 s or more), and it swells 3 dB at a lift and at the end.
     The duck gets out of the way within 80 ms (look-ahead) and returns over about 0.5 s.
  3. Effects: each cue is checked against the voice.  Short-term level may be at most 4 dB below the voice's speaking
     level (8 dB below when it overlaps a word); louder cues are turned down for that cue only.
  4. One fixed gain plus a look-ahead peak limiter bring the sum to -14 LUFS integrated, true peak at or below -1 dBTP.
     No loudnorm, no gain riding.  The gain is found by measuring and re-trying with ffmpeg's ebur128 meter.
The voice is in the centre and is never moved in time or processed.
"""
import json, os, subprocess, sys, tempfile
import numpy as np
import soundfile as sf

from .music import analyze, analyze_array, limiter, mono, db, SR, ROOT

CTRL = 200                      # control rate of the duck curve, Hz
MERGE_GAP = 0.35
SPEECH_REL_DB = -20.0           # music below the voice while speaking
SPEECH_FLOOR_DB = -18.5         # no 0.5 s window of music may be louder than this under speech
PAUSE_BOOST_DB = 10.0
TARGET_LUFS = -14.0
TP_CEIL = -1.0


def spans_from_words(words, gap=MERGE_GAP):
    spans = []
    for w in words:
        a, b = float(w["start"]), float(w["end"])
        if spans and a - spans[-1][1] < gap: spans[-1][1] = max(spans[-1][1], b)
        else: spans.append([a, b])
    return [tuple(s) for s in spans]


def fix_len(x, n):
    if len(x) >= n: return x[:n]
    pad = np.zeros((n - len(x),) + x.shape[1:], dtype=x.dtype); return np.concatenate([x, pad])


def rms_db_mask(x, mask):
    v = x[mask]
    return db(np.sqrt(np.mean(v.astype(np.float64) ** 2))) if len(v) else -120.0


def music_eq(x):
    """Zero-phase spectral EQ on (n, 2): HP 60 Hz, -6 dB bell at 1.2 kHz, -3 dB bell at 2.4 kHz, LP 10 kHz."""
    n = len(x); N = 1 << (n - 1).bit_length(); f = np.fft.rfftfreq(N, 1 / SR); f[0] = 1e-3
    g = 1 / np.sqrt(1 + (60 / f) ** 4) / np.sqrt(1 + (f / 10000) ** 4)
    g *= 10 ** ((-6.0 * np.exp(-0.5 * (np.log2(f / 1200) / 0.7) ** 2) - 3.0 * np.exp(-0.5 * (np.log2(f / 2400) / 0.9) ** 2)) / 20)
    out = np.empty_like(x)
    for c in range(x.shape[1]): out[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], N) * g, N)[:n]
    return out


def windowed_db(x, centre_s, win=0.5):
    """RMS dB of mono x in a window of `win` seconds centred on each time in centre_s."""
    e = np.concatenate([[0.0], np.cumsum(mono(x).astype(np.float64) ** 2)]); h = int(win * SR / 2)
    i = np.clip((np.asarray(centre_s) * SR).astype(int), 0, len(x))
    a = np.clip(i - h, 0, len(x)); b = np.clip(i + h, 0, len(x))
    return 10 * np.log10((e[b] - e[a]) / np.maximum(b - a, 1) + 1e-12)


def duck_curve(n, spans, music, voice_db, cues, total):
    """Gain in dB for every sample of the music, plus what it did. See the module docstring."""
    m = int(total * CTRL) + 2; tc = np.arange(m) / CTRL
    in_speech = np.zeros(m, bool)
    for a, b in spans: in_speech[int(a * CTRL):int(b * CTRL) + 1] = True
    loc = windowed_db(music, tc)                                       # music level in each 0.5 s window
    sp_mask = np.zeros(n, bool)
    for a, b in spans: sp_mask[int(a * SR):int(b * SR)] = True
    Ms = rms_db_mask(mono(music), sp_mask) if sp_mask.any() else -40.0
    Gs = (voice_db + SPEECH_REL_DB) - Ms                                # one global speaking gain ...
    allowed = (voice_db + SPEECH_FLOOR_DB) - loc                        # ... capped locally where the music is louder than average
    sg = np.minimum(Gs, allowed)
    sg = np.minimum(sg, 0.0 + max(Gs, -60) + 0)                         # never above the global speaking gain
    boost = np.zeros(m)
    gaps = [(0.0, spans[0][0])] + [(spans[k][1], spans[k + 1][0]) for k in range(len(spans) - 1)] + [(spans[-1][1], total)] if spans else [(0.0, total)]
    for a, b in gaps:
        g = b - a
        c = 1.0 if (a == 0.0 or b >= total - 1e-6) else float(np.clip((g - MERGE_GAP) / 0.25, 0, 1))
        i0, i1 = int(a * CTRL), int(b * CTRL) + 1
        boost[i0:i1] = PAUSE_BOOST_DB * c
    for c in cues:                                                      # a 3 dB swell on a lift and on the end
        if c["cue"] in ("lift", "end"):
            i0 = int(c["t"] * CTRL); L = int(3.0 * CTRL)
            boost[i0:i0 + L] = np.maximum(boost[i0:i0 + L], 3.0 * np.linspace(1, 0.4, len(boost[i0:i0 + L])))
    tgt = sg + boost
    shift = int(0.06 * CTRL)                                            # look ahead 60 ms before a duck begins
    ahead = np.minimum(tgt, np.concatenate([tgt[shift:], np.full(shift, tgt[-1])]))
    out = np.zeros(m); cur = ahead[0]
    att, rel = 1 - np.exp(-1 / (0.012 * CTRL)), 1 - np.exp(-1 / (0.18 * CTRL))
    for k in range(m):
        d = ahead[k] - cur
        cur += (att if d < 0 else rel) * d; out[k] = cur
    g = np.interp(np.arange(n) / SR * CTRL, np.arange(m), out)
    return g, {"speech_gain_db": round(float(Gs), 2), "local_cap_active_pct": round(100 * float(np.mean((allowed < Gs)[in_speech])), 1) if in_speech.any() else 0.0}


def sfx_caps(sfx, sfx_json, spans, voice_db, n):
    """Turn down any effect cue that is too loud against the voice. Returns (array, report)."""
    out = sfx.copy(); rep = []
    from . import sfx as S
    for c in (sfx_json or {}).get("cues", []):
        if "error" in c: continue
        a = int(max(0, c["start_s"]) * SR); y, _ = S.render(c["sound"], SR, 0); b = min(n, a + len(y))
        if b <= a: continue
        seg = out[a:b]; w = int(0.1 * SR); m = mono(seg)
        k = max(1, len(m) // w)
        short = 10 * np.log10(np.array([np.mean(m[q * w:(q + 1) * w] ** 2) for q in range(k)]) + 1e-12)
        loud = float(short.max())
        t0, t1 = a / SR, b / SR
        overlap = any(s < t1 and e > t0 for s, e in spans)
        allowed = voice_db - (8.0 if overlap else 4.0)
        red = min(0.0, allowed - loud)
        if red < -0.05:
            ramp = int(0.01 * SR); gcur = np.full(b - a, 10 ** (red / 20))
            gcur[:ramp] = np.linspace(1, gcur[0], ramp); gcur[-ramp:] = np.linspace(gcur[-1], 1, ramp)
            out[a:b] = out[a:b] * gcur[:, None]
        rep.append({"sound": c["sound"], "t": c["t"], "level_db": round(loud, 1), "allowed_db": round(allowed, 1), "overlaps_speech": overlap, "turned_down_db": round(red, 1)})
    return out, rep


def finish_loudness(mixf, gain0):
    """Fixed gain + limiter until the file measures -14 LUFS and true peak <= -1.0. Returns (int16-ready array, gain, report)."""
    gain = gain0; ceil = -1.5
    for it in range(8):
        y = limiter(np.clip(mixf * (10 ** (gain / 20)), -50, 50), ceil, look=0.006)
        m = analyze_array(y)
        d = TARGET_LUFS - m["lufs"]
        if m["true_peak"] > TP_CEIL - 0.05:
            ceil -= (m["true_peak"] - (TP_CEIL - 0.15)); continue
        if abs(d) < 0.12: return y, gain, m
        gain += d
    return y, gain, m


def make(plan_path, force=False, out_dir=None, narration=None, words=None, music=None, sfx_wav=None):
    folder = out_dir or os.path.dirname(os.path.abspath(plan_path))
    plan = json.load(open(plan_path)); n = plan["frames"] * 1600
    nar_p = narration or os.path.join(folder, "narration.wav"); mus_p = music or os.path.join(folder, "music.wav")
    sfx_p = sfx_wav or os.path.join(folder, "sfx.wav")
    words_p = words or os.path.join(folder, "words.json")
    out_wav = os.path.join(folder, "mix.wav"); out_js = os.path.join(folder, "mix.json")
    nar, sr = sf.read(nar_p, dtype="float32", always_2d=True); assert sr == SR
    voice = fix_len(nar.mean(axis=1), n).astype(np.float64)
    mus = fix_len(sf.read(mus_p, dtype="float32", always_2d=True)[0], n).astype(np.float64) if os.path.exists(mus_p) else np.zeros((n, 2))
    sfx = fix_len(sf.read(sfx_p, dtype="float32", always_2d=True)[0], n).astype(np.float64) if os.path.exists(sfx_p) else np.zeros((n, 2))
    sfx_json = json.load(open(os.path.join(os.path.dirname(sfx_p), "sfx.json"))) if os.path.exists(os.path.join(os.path.dirname(sfx_p), "sfx.json")) else {}
    words_list = json.load(open(words_p))["words"] if os.path.exists(words_p) else []
    spans = spans_from_words(words_list)
    total = n / SR
    # voice level while speaking
    sp_mask = np.zeros(n, bool)
    for a, b in spans: sp_mask[int(a * SR):int(b * SR)] = True
    voice_db = rms_db_mask(voice, sp_mask) if sp_mask.any() else rms_db_mask(voice, np.ones(n, bool))
    # music
    eq_before = band_share(mus)
    mus_eq = music_eq(mus) if np.abs(mus).max() > 0 else mus
    eq_after = band_share(mus_eq)
    cues = (plan.get("music") or {}).get("cues", []) if isinstance(plan.get("music"), dict) else []
    if np.abs(mus).max() > 0:
        g_db, dinfo = duck_curve(n, spans, mus_eq, voice_db, cues, total)
        mus_post = mus_eq * (10 ** (g_db / 20))[:, None]
    else:
        mus_post, dinfo = mus, {}
    sfx_post, sfx_rep = sfx_caps(sfx, sfx_json, spans, voice_db, n)
    a, b = int((total - 0.40) * SR), int((total - 0.15) * SR)                # music and effects leave the last 0.15 s silent
    tailg = np.ones(n); tailg[a:b] = 0.5 * (1 + np.cos(np.linspace(0, np.pi, b - a))); tailg[b:] = 0.0
    mus_post = mus_post * tailg[:, None]; sfx_post = sfx_post * tailg[:, None]
    mixf = np.stack([voice, voice], axis=1) + mus_post + sfx_post
    # loudness before the final gain (for the range check) and the fixed gain
    pre = analyze_array(mixf)
    gain0 = TARGET_LUFS - pre["lufs"]
    y, gain, m = finish_loudness(mixf, gain0)
    y16 = np.clip(np.round(y * 32767), -32767, 32767).astype(np.int16)
    sf.write(out_wav, y16, SR, subtype="PCM_16")
    final = analyze(out_wav)
    # stem measurements (post-duck, in the mix domain, so they are what the listener gets, minus the common gain)
    pause_db, n_p = pauses_level(mus_post, spans, voice_db, total)
    under = under_voice(mus_post, voice, spans)
    tail = float(db(np.abs(y[-int(0.15 * SR):]).max()))
    rep = {"lufs": final["lufs"], "true_peak_db": final["true_peak"], "lra": final["lra"], "lra_before_gain": pre["lra"],
           "lra_kept_pct": round(100 * final["lra"] / pre["lra"], 1) if pre["lra"] else None,
           "voice_rms_db": round(voice_db, 2), "music_under_voice_db": under["median"], "music_under_voice_worst_db": under["worst"],
           "music_under_voice_spans": under["n"], "music_in_pauses_db": pause_db, "pauses_measured": n_p, "gain_db": round(gain, 2),
           "normalization": "linear", "samples": int(len(y16)), "last_0.15s_max_dbfs": round(tail, 1),
           "peak_sample": int(np.abs(y16).max()), "speech_spans": len(spans), "duck": dinfo, "music_speech_band_change_db": round(eq_after - eq_before, 1),
           "sfx": sfx_rep}
    json.dump(rep, open(out_js, "w"), indent=1)
    return rep


def band_share(x):
    """Energy (dB, arbitrary reference) of the music between 300 Hz and 3.4 kHz, where the voice lives."""
    m = mono(x)[:SR * 60]
    if np.abs(m).max() == 0: return 0.0
    S = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR)
    return float(10 * np.log10(S[(f >= 300) & (f <= 3400)].sum() + 1e-12))


def under_voice(mus_post, voice, spans):
    """Per speech span: voice rms minus music rms (dB). Median and worst (smallest) over spans."""
    vals = []
    for a, b in spans:
        i, j = int(a * SR), int(b * SR)
        if j - i < SR * 0.25: continue
        vm = mus_post[i:j]
        if np.abs(vm).max() < 1e-7: continue
        vals.append(db(np.sqrt(np.mean(voice[i:j] ** 2))) - db(np.sqrt(np.mean(mono(vm) ** 2))))
    if not vals: return {"median": None, "worst": None, "n": 0}
    return {"median": round(float(np.median(vals)), 1), "worst": round(float(np.min(vals)), 1), "n": len(vals)}


def pauses_level(mus_post, spans, voice_db, total):
    """Music level in each pause of 0.6 s or more, relative to the voice's speaking level (negative = below)."""
    vals = []
    for (a0, b0), (a1, b1) in zip(spans[:-1], spans[1:]):
        if a1 - b0 >= 0.6:
            i, j = int((b0 + 0.25) * SR), int((a1 - 0.1) * SR)
            seg = mus_post[i:j]
            if len(seg) > 0 and np.abs(seg).max() > 1e-6: vals.append(db(np.sqrt(np.mean(mono(seg) ** 2))) - voice_db)
    return (round(float(np.median(vals)), 1) if vals else None), len(vals)


# ---------------------------------------------------------------------------------------------- self-test
def _words_via_whisper(wav16):
    from faster_whisper import WhisperModel
    mdl = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=os.path.join(ROOT, "models", "whisper"), local_files_only=True, cpu_threads=4)
    segs, _ = mdl.transcribe(sf.read(wav16, dtype='float32')[0], word_timestamps=True, language="en", beam_size=1)
    ws, ends = [], []
    for s in segs:
        ends.append(float(s.end))
        for w in s.words: ws.append({"word": w.word.strip(), "start": float(w.start), "end": float(w.end)})
    return ws, ends


def _wer(ref, hyp):
    import re
    r = re.sub(r"[^a-z0-9' ]", " ", " ".join(ref).lower()).split(); h = re.sub(r"[^a-z0-9' ]", " ", " ".join(hyp).lower()).split()
    d = np.zeros((len(r) + 1, len(h) + 1), int); d[:, 0] = range(len(r) + 1); d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return 100.0 * d[-1, -1] / max(1, len(r)), len(r)


def selftest(mp3=None):
    from . import music as M, sfx as S
    mp3 = mp3 or os.path.join(ROOT, "out", "auditions", "01_kokoro_af_heart.mp3")
    out = os.path.join(ROOT, "out", "selftest", "mix"); os.makedirs(out, exist_ok=True)
    nar = os.path.join(out, "narration.wav")
    # lead 0.2 s of silence, tail 1.2 s, 48 kHz mono 16 bit: the voice step's format
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", "adelay=200:all=1,apad=pad_dur=1.2", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", nar], check=True)
    x, _ = sf.read(nar, dtype="float32"); frames = int(np.ceil(len(x) / 1600)); x = fix_len(x, frames * 1600); sf.write(nar, x, SR, subtype="PCM_16")
    w16 = os.path.join(out, "narration16k.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", nar, "-ar", "16000", "-ac", "1", w16], check=True)
    words, ends = _words_via_whisper(w16)
    json.dump({"words": [dict(w, index=i) for i, w in enumerate(words)]}, open(os.path.join(out, "words.json"), "w"))
    dur = frames / 30.0; last = words[-1]["end"]
    t1, t2 = dur * 0.4, dur * 0.65
    sections = [{"mood": "playful", "start": 0.0, "end": t1}, {"mood": "tense", "start": t1, "end": t2}, {"mood": "warm", "start": t2, "end": dur}]
    cues = [{"cue": "lift", "t": round(t2, 3)}, {"cue": "drop_out", "t": round(ends[-2] if len(ends) > 1 else last - 3, 3)}, {"cue": "end", "t": round(last + 0.1, 3)}]
    plan = M.synthetic_plan("warm", dur, cues=cues, sections=sections, seed=11)
    plan["narration"] = [{"end": e} for e in ends]
    mid = words[len(words) // 2]
    plan["sfx"] = [{"sound": "whoosh", "t": round(t1, 3), "gain": 0, "pan": 0}, {"sound": "hit", "t": round(t1 + 0.4, 3), "gain": 0, "pan": 0},
                   {"sound": "coin", "t": round(mid["start"], 3), "gain": 6, "pan": 0.3}, {"sound": "riser", "t": round(t2 - 0.02, 3), "gain": 0, "pan": 0},
                   {"sound": "ding", "t": round(last + 0.1, 3), "gain": -6, "pan": 0}]
    plan["frames"] = frames; plan["duration"] = dur
    pp = os.path.join(out, "plan.json"); json.dump(plan, open(pp, "w"))
    M.make(plan, out, force=True); S.make(plan, out)
    rep = make(pp, out_dir=out)
    # recogniser on narration vs mix (the mix decoded to 16 kHz with a real resampler)
    mix16 = os.path.join(out, "mix16k.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(out, "mix.wav"), "-ac", "1", "-ar", "16000", mix16], check=True)
    hw, _ = _words_via_whisper(mix16)
    ref = [w["word"] for w in words]
    wer_mix, nref = _wer(ref, [w["word"] for w in hw])
    print("mix self-test on %s (%.1f s, %d words, %d speech spans)" % (os.path.basename(mp3), dur, len(words), rep["speech_spans"]))
    print("  voice level while speaking : %.1f dBFS rms" % rep["voice_rms_db"])
    print("  music under voice (speech) : median %.1f dB, worst span %.1f dB below the voice (%d spans; target 18..22, floor 16)" % (rep["music_under_voice_db"], rep["music_under_voice_worst_db"], rep["music_under_voice_spans"]))
    print("  music in pauses >= 0.6 s   : %s dB relative to the voice (%d pauses; limit 10 dB below)" % (rep["music_in_pauses_db"], rep["pauses_measured"]))
    print("  duck                       : %s" % rep["duck"])
    print("  music EQ effect 300-3400 Hz: %+.1f dB on the music's energy in the speech band" % rep["music_speech_band_change_db"])
    print("  loudness                   : %.1f LUFS integrated, true peak %.1f dBTP, %d samples (%d expected), gain %+.2f dB, %s" % (rep["lufs"], rep["true_peak_db"], rep["samples"], frames * 1600, rep["gain_db"], rep["normalization"]))
    print("  loudness range             : %.1f LU, before final gain %.1f LU (%.0f%% kept)" % (rep["lra"], rep["lra_before_gain"], rep["lra_kept_pct"]))
    print("  last 0.15 s               : max %.1f dBFS; highest sample %d of 32767" % (rep["last_0.15s_max_dbfs"], rep["peak_sample"]))
    print("  recogniser words changed   : %.1f%% of %d words from the mix vs the same recogniser on the clean voice (its own reference)" % (wer_mix, nref))
    for c in rep["sfx"]: print("  sfx %-8s at %6.2fs  level %6.1f dB (limit %5.1f, %s)  turned down %.1f dB" % (c["sound"], c["t"], c["level_db"], c["allowed_db"], "over speech" if c["overlaps_speech"] else "in a gap", -c["turned_down_db"]))
    return rep


def main(argv):
    if "--selftest" in argv: selftest(); return 0
    args = [a for a in argv if not a.startswith("--")]
    if not args: print(__doc__); return 2
    rep = make(args[0], force="--force" in argv)
    print("mix: %.1f LUFS, true peak %.1f dBTP, music %.1f dB under the voice" % (rep["lufs"], rep["true_peak_db"], rep["music_under_voice_db"] or 0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
