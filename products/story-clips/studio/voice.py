"""Narration voice for the story clips (STUDIO_SPEC.md 6.1).

    python3 -m studio.voice episodes/<id>.json [--force]
        writes build/<id>/narration.wav  sentences.json  words.json  voice.json
    python3 -m studio.voice --auditions [--voices a,b,...] [--text FILE]
        writes out/auditions/NN_kokoro_<voice>.mp3, audition.json, audition.txt (README.md is written by hand)

One engine call per narration entry; word times from the engine's own phoneme durations (align.py); sentences
cached by text; trimmed, level-matched, joined with natural pauses; one fixed gain to -20 LUFS.

Engines are plug-ins: `voice.engine = x` means studio/tts_x.py if it exists (NAME, LICENCE, voices(), synth(),
optionally synth_timed()/word_times()). The Kokoro engine is built in below, in the same shape, because this file
is where the voice track works; it can move to tts_kokoro.py unchanged.

Licence: Kokoro-82M, Apache-2.0 (models/kokoro/MODEL_CARD.md, "license: apache-2.0"); kokoro-onnx, MIT.
"""
import argparse, hashlib, importlib, json, os, re, subprocess, sys, time
import numpy as np
import soundfile as sf

from . import BUILD, MODELS, OUT, ROOT, VENVS, SAMPLE_RATE, FPS, SAMPLES_PER_FRAME, build_dir
from . import episode as E
from . import align as A

# ----------------------------------------------------------------------------- the house narrator
# Chosen after the bake-off of 10 December 2026 (out/auditions/README.md): the one place "house" is defined.
HOUSE = {"engine": "kokoro", "voice": "af_heart"}

TARGET_LUFS = -20.0
PEAK_LIMIT_DB = -3.0
CACHE = os.path.join(BUILD, "_cache", "voice")
NATURAL_PAUSE = {"?": 0.32, "!": 0.22, "...": 0.35, "\u2026": 0.35}
DEFAULT_PAUSE = 0.27
FINAL_BEAT = 0.55                  # the held beat before the last line (when nothing else is asked)
TRIM_MARGIN = 0.020                # at most this much silence is kept on each side of a sentence
FADE = 0.005


def natural_pause(text):
    t = text.rstrip().rstrip("\"'\u201d\u2019)").rstrip()
    if t.endswith("...") or t.endswith("\u2026"): return NATURAL_PAUSE["..."]
    return NATURAL_PAUSE.get(t[-1:], DEFAULT_PAUSE)


# ----------------------------------------------------------------------------- Kokoro engine
class Kokoro:
    NAME = "kokoro"
    LICENCE = "Apache-2.0"
    # per-voice speed multiplier that brings speed 1.0 to a brisk storytelling pace (about 170 words a minute with
    # the studio's pauses). Measured in the bake-off, see out/auditions/README.md. A blend uses the weighted mean.
    PACE = {'af_aoede': 0.833, 'af_bella': 0.799, 'af_heart': 0.816, 'af_kore': 0.803, 'af_nicole': 1.216, 'am_fenrir': 0.826,
            'am_michael': 0.935, 'am_puck': 0.802, 'bf_emma': 0.898, 'bf_isabella': 0.928, 'bm_fable': 1.208, 'bm_george': 1.078}
    MODEL = os.path.join(MODELS, "kokoro", "model.onnx")
    VOICES = os.path.join(MODELS, "kokoro", "voices.npz")
    TIMED = os.path.join(CACHE, "kokoro_timed.onnx")      # the same weights with the duration tensor exposed
    _k = None

    @classmethod
    def version(cls):
        import kokoro_onnx
        try:
            from importlib.metadata import version
            v = version("kokoro-onnx")
        except Exception:
            v = "?"
        return "kokoro-onnx %s model.onnx %d timed1" % (v, os.path.getsize(cls.MODEL))

    @classmethod
    def voices(cls):
        return sorted(np.load(cls.VOICES).files)

    @classmethod
    def _build_timed_model(cls):
        """Copy of model.onnx with one extra graph output, 'duration' (the per-token frame counts the model itself
        used to make the audio). kokoro-onnx then reports when every phoneme is spoken. Needs the `onnx` package, which
        is installed with `pip install --target .venvs/onnxtools onnx` (a build-time tool; never imported otherwise)."""
        if os.path.exists(cls.TIMED): return
        tools = os.path.join(VENVS, "onnxtools")
        if not os.path.isdir(tools):
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target", tools, "onnx"], check=True)
        code = ("import sys; sys.path.insert(0, %r)\nimport onnx\nfrom onnx import helper, TensorProto\n"
                "m = onnx.load(%r)\ng = m.graph\n"
                "g.node.append(helper.make_node('Identity', ['/encoder/Cast_output_0'], ['duration'], name='duration_out'))\n"
                "g.output.append(helper.make_tensor_value_info('duration', TensorProto.INT64, None))\n"
                "onnx.save(m, %r)\n" % (tools, cls.MODEL, cls.TIMED + ".part"))
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run([sys.executable, "-c", code], check=True)
        os.replace(cls.TIMED + ".part", cls.TIMED)

    @classmethod
    def engine(cls):
        if cls._k is None:
            from kokoro_onnx import Kokoro as K
            try:
                cls._build_timed_model()
                cls._k = K(cls.TIMED, cls.VOICES)
                if not cls._k.has_timings: raise RuntimeError("no duration output")
            except Exception as e:                       # no timings: the aligner falls back to the recogniser
                print("note: engine durations unavailable (%s); using the recogniser for word times" % e, file=sys.stderr)
                cls._k = K(cls.MODEL, cls.VOICES)
        return cls._k

    @classmethod
    def style(cls, voice):
        """A voice name, or a blend 'a:0.7+b:0.3' (weights optional, default equal). Returns (style array, lang)."""
        parts = []
        for p in voice.split("+"):
            name, _, w = p.partition(":")
            parts.append((name.strip(), float(w) if w else 1.0))
        tot = sum(w for _, w in parts)
        v = cls.engine().voices
        for n, _ in parts:
            if n not in v: raise ValueError("unknown Kokoro voice %r. Voices: %s" % (n, ", ".join(cls.voices())))
        st = sum(v[n] * (w / tot) for n, w in parts).astype(np.float32)
        return st, ("en-gb" if parts[0][0][0] == "b" else "en-us")

    @classmethod
    def pace(cls, voice):
        parts = [(p.partition(":")[0].strip(), float(p.partition(":")[2] or 1.0)) for p in voice.split("+")]
        tot = sum(w for _, w in parts)
        return sum(cls.PACE.get(n, 1.0) * w / tot for n, w in parts)

    @classmethod
    def synth_timed(cls, text, voice, speed):
        """-> (float32 mono audio, sample rate, [(phoneme, start, end)] or [])."""
        st, lang = cls.style(voice)
        text = re.sub(r"[\u201c\u201d\"]", "", text)               # quote marks only confuse the phonemiser
        sp = min(2.0, max(0.5, speed * cls.pace(voice)))
        k = cls.engine()
        if k.has_timings:
            a, sr, tm = k.create_timed(text, voice=st, speed=sp, lang=lang, trim=True)
            return np.asarray(a, dtype=np.float32), sr, [(t.phoneme, float(t.start), float(t.end)) for t in tm]
        a, sr = k.create(text, voice=st, speed=sp, lang=lang, trim=True)
        return np.asarray(a, dtype=np.float32), sr, []

    @classmethod
    def synth(cls, text, voice, speed):
        a, sr, _ = cls.synth_timed(text, voice, speed)
        return a, sr

    @classmethod
    def word_times(cls, text, voice, speed, audio=None, sr=None):
        a, sr, tm = cls.synth_timed(text, voice, speed)
        g = A.engine_groups(tm)
        return g or None


def get_engine(name):
    try:
        return importlib.import_module("studio.tts_" + name)
    except ImportError:
        pass
    if name == "kokoro": return Kokoro
    raise ValueError("unknown voice engine %r: add studio/tts_%s.py (see STUDIO_SPEC.md 6.1)" % (name, name))


def resolve_voice(cfg):
    """voice block of an episode (engine/voice may be 'house') -> concrete {'engine','voice','speed'}."""
    eng = cfg.get("engine", "house"); vo = cfg.get("voice", "house")
    if eng == "house": eng = HOUSE["engine"]
    if vo == "house": vo = HOUSE["voice"]
    if cfg.get("engine", "house") == "house" and cfg.get("voice", "house") != "house": eng = HOUSE["engine"]
    return {"engine": eng, "voice": vo, "speed": float(cfg.get("speed", 1.0))}


# ----------------------------------------------------------------------------- audio helpers
def ffmpeg_resample(x, sr_from, sr_to):
    if sr_from == sr_to: return x.astype(np.float32)
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr_from), "-ac", "1", "-i", "-",
                        "-af", "aresample=resampler=soxr:precision=28" if _has_soxr() else "aresample", "-ar", str(sr_to),
                        "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    if p.returncode: raise RuntimeError("ffmpeg resample failed: " + p.stderr.decode()[-300:])
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


_soxr = None
def _has_soxr():
    global _soxr
    if _soxr is None:
        _soxr = "soxr" in subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=aresample"], capture_output=True, text=True).stdout
    return _soxr


def active_bounds(x, sr, thr_db=-46):
    """First and last sample that carry sound (2 ms frames, thr_db under the peak)."""
    hop = max(1, int(sr * 0.002)); n = len(x) // hop
    if n == 0: return 0, len(x)
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-14)
    idx = np.where(rms > rms.max() * 10 ** (thr_db / 20))[0]
    if idx.size == 0: return 0, len(x)
    return int(idx[0] * hop), int(min(len(x), (idx[-1] + 1) * hop))


def active_level_db(x, sr):
    """Mean level (dB) of the frames that carry speech: how loud this sentence is when it is speaking."""
    hop = int(sr * 0.02); n = len(x) // hop
    if n == 0: return -60.0
    p = np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)
    act = p > p.max() * 10 ** (-30 / 10)
    return float(10 * np.log10(np.mean(p[act]) + 1e-14))


def lufs(x, sr=SAMPLE_RATE, tmpdir=None):
    """Integrated loudness by ffmpeg's EBU R128 meter."""
    tmpdir = tmpdir or CACHE; os.makedirs(tmpdir, exist_ok=True)
    p = os.path.join(tmpdir, "_lufs_%d.wav" % os.getpid())
    sf.write(p, x, sr, subtype="FLOAT")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    os.remove(p)
    m = re.search(r"I:\s+(-?[\d.]+) LUFS", r.stderr.split("Summary:")[-1])
    return float(m.group(1)) if m else -70.0


def join_steps(x, points):
    """Largest sample-to-sample step at each join point, relative to the 99.9th percentile step of the speech: a
    click shows up as a ratio far above 1."""
    d = np.abs(np.diff(x))
    ref = np.percentile(d[d > 1e-5], 99.9) if np.any(d > 1e-5) else 1e-3
    return [float(d[max(0, p - 2):p + 3].max() / ref) for p in points if 0 < p < len(x) - 3]


# ----------------------------------------------------------------------------- sentences
def sentences_from_text(text, say=None):
    """Plain text -> sentence dicts like an episode's narration (for auditions and tests)."""
    out = []
    for i, s in enumerate(__import__("studio.ears", fromlist=["x"]).sentence_split(text)):
        w = E.split_words(s)
        out.append({"id": "S%d" % (i + 1), "text": s, "words": w, "spoken": list(w), "pause_after": None, "speed": 1.0})
    return out


def sentences_from_episode(ep):
    return [{"id": s["id"], "text": s["text"], "words": s["words"], "spoken": E.spoken_words(ep, s),
             "pause_after": s["pause_after"], "speed": s["speed"]} for s in ep["narration"]]


def spoken_text(s):
    return " ".join(s["spoken"])


# ----------------------------------------------------------------------------- the cache
def cache_key(eng, voice, speed, text):
    speed = speed * (eng.pace(voice) if hasattr(eng, "pace") else 1.0)             # the speed the engine really uses
    return hashlib.sha1("|".join([eng.NAME, eng.version() if hasattr(eng, "version") else "1", voice, "%.4f" % speed, text]).encode()).hexdigest()[:20]


def cached_synth(eng, voice, speed, text):
    """-> (audio, sr, phonemes, hit). Phonemes: [(ph, start, end)] relative to the start of the audio."""
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, cache_key(eng, voice, speed, text) + ".npz")
    if os.path.exists(path):
        try:
            z = np.load(path, allow_pickle=False)
            ph = list(zip(str(z["ph"]).split("\x1f") if z["ph"].size and str(z["ph"]) else [], z["t0"].tolist(), z["t1"].tolist()))
            return z["audio"], int(z["sr"]), ph, True
        except Exception:
            pass
    fn = getattr(eng, "synth_timed", None)
    if fn: audio, sr, ph = fn(text, voice, speed)
    else: (audio, sr), ph = eng.synth(text, voice, speed), []
    if len(audio) < sr * 0.05: raise RuntimeError("the voice made no sound for %r" % text)
    tmp = path + ".part.npz"
    np.savez(tmp, audio=audio.astype(np.float32), sr=sr, ph=np.array("\x1f".join(p[0] for p in ph)),
             t0=np.array([p[1] for p in ph], dtype=np.float64), t1=np.array([p[2] for p in ph], dtype=np.float64))
    os.replace(tmp, path)
    return audio.astype(np.float32), sr, ph, False


def cached_asr_times(key, audio16, spoken, written):
    path = os.path.join(CACHE, key + ".asr1.json")
    if os.path.exists(path):
        try: return [tuple(t) for t in json.load(open(path))]
        except Exception: pass
    t, miss = A.from_asr(audio16, spoken, written)
    if t is None: t = A.from_weights(written, 0.0, len(audio16) / 16000)
    json.dump([list(x) for x in t], open(path, "w"))
    return t


# ----------------------------------------------------------------------------- the core
def normalise(out):
    """One fixed gain to -20 LUFS; peak at or below -3 dBFS (a soft limiter takes what is left, at most 0.4 LU given up).
    -> (audio, gain_db, lufs after, limited)."""
    L = lufs(out)
    gain_db = TARGET_LUFS - L
    peak = float(np.max(np.abs(out)) + 1e-12)
    peak_db_after = 20 * np.log10(peak) + gain_db
    limited = False
    if peak_db_after > PEAK_LIMIT_DB:
        gain_db = max(gain_db - (peak_db_after - PEAK_LIMIT_DB), TARGET_LUFS - L - 0.4)      # give up at most 0.4 LU
        out = out * 10 ** (gain_db / 20)
        if np.max(np.abs(out)) > 10 ** (PEAK_LIMIT_DB / 20):                                    # soft-limit what is left
            ceil = 10 ** (PEAK_LIMIT_DB / 20); knee = ceil * 0.8
            a = np.abs(out); over = a > knee
            out[over] = np.sign(out[over]) * (knee + (ceil - knee) * np.tanh((a[over] - knee) / (ceil - knee)))
            limited = True
    else:
        out = out * 10 ** (gain_db / 20)
    L2 = lufs(out)
    return out, gain_db, L2, limited


def synthesize(sents, vcfg, lead=0.2, tail=1.2, gap=None, want_asr_alignment=False, verbose=False):
    """Speak every sentence and join them. vcfg: {'engine','voice','speed'} (concrete). Returns a dict:
    audio (float32, 48 kHz, exactly frames*1600 samples, at -20 LUFS), sentence_times, word_times (per sentence, clip
    seconds), source, per-sentence report, and flat lists used by align.verify."""
    eng = get_engine(vcfg["engine"]); voice = vcfg["voice"]
    sr_out = SAMPLE_RATE
    pieces, report = [], []
    for k, s in enumerate(sents):
        txt = spoken_text(s)
        speed = vcfg["speed"] * s["speed"]
        t0 = time.time()
        audio, sr, ph, hit = cached_synth(eng, voice, speed, txt)
        a0, a1 = active_bounds(audio, sr)
        m = int(TRIM_MARGIN * sr)
        i0, i1 = max(0, a0 - m), min(len(audio), a1 + m)
        seg = audio[i0:i1].copy()
        head_pad, tail_pad = (a0 - i0) / sr, (i1 - a1) / sr
        off = i0 / sr
        ph = [(p, max(0.0, a - off), max(0.0, b - off)) for p, a, b in ph]
        dur = len(seg) / sr
        n = int(FADE * sr)
        seg[:n] *= np.linspace(0, 1, n, dtype=np.float32); seg[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
        seg48 = ffmpeg_resample(seg, sr, sr_out)
        # word times, sentence-local seconds
        wt_engine = A.from_engine(s["spoken"], ph)
        if wt_engine is not None: wt_engine = A.refine_engine(wt_engine, seg, sr)
        wt_asr = None
        if wt_engine is None or want_asr_alignment:
            key = cache_key(eng, voice, speed, txt)
            x16 = ffmpeg_resample(seg, sr, 16000)
            wt_asr = cached_asr_times(key, x16, s["spoken"], s["words"])
            wt_asr = A.snap_to_silence(wt_asr, seg, sr)
        wt = wt_engine if wt_engine is not None else wt_asr
        src = "engine_durations" if wt_engine is not None else "asr_alignment"
        wt = [(min(a, dur - 0.001), min(b, dur)) for a, b in wt]
        if wt_engine is not None:                                  # first word starts with the sound, last ends with it
            wt[0] = (max(wt[0][0], head_pad), wt[0][1]); wt[-1] = (wt[-1][0], min(wt[-1][1], dur - tail_pad))
            wt[-1] = (min(wt[-1][0], wt[-1][1] - 0.03), wt[-1][1])
        wt = A._fix(wt)
        if wt[-1][1] > dur + 1e-6: wt = [(min(a, dur - 0.03 * (len(wt) - i)), min(b, dur)) for i, (a, b) in enumerate(wt)]
        pieces.append({"audio": seg48, "head_pad": head_pad, "tail_pad": tail_pad, "dur": dur, "wt": wt, "asr": wt_asr, "src": src,
                       "level": active_level_db(seg48, sr_out), "hit": hit})
        report.append({"id": s["id"], "spoken": txt, "seconds": round(dur, 3), "cache_hit": hit,
                       "words_per_min": round(len(s["words"]) / max(dur - head_pad - tail_pad, 0.1) * 60), "timing": src})
        if verbose: print("  %-5s %5.2fs %s %s" % (s["id"], dur, "cached" if hit else "spoken", src), flush=True)
    # level-match each sentence (to the median level, within +-4 dB)
    med = float(np.median([p["level"] for p in pieces]))
    for p, r in zip(pieces, report):
        g = float(np.clip(med - p["level"], -4.0, 4.0)); p["audio"] = p["audio"] * 10 ** (g / 20); r["level_match_db"] = round(g, 2)
    # lay them out
    cursor = int(round((lead - pieces[0]["head_pad"]) * sr_out)); cursor = max(cursor, 0)
    place, sent_times, word_times, join_points, asr_flat, eng_flat = [], [], [], [], [], []
    n = len(pieces)
    for k, p in enumerate(pieces):
        place.append(cursor)
        base = cursor / sr_out
        word_times.append([(base + a, base + b) for a, b in p["wt"]])
        sent_times.append((word_times[-1][0][0], word_times[-1][-1][1]))
        if p["asr"] is not None: asr_flat += [(base + a, base + b) for a, b in p["asr"]]
        if p["src"] == "engine_durations": eng_flat += word_times[-1]
        else: eng_flat = None if eng_flat is None else eng_flat + [(None, None)] * len(p["wt"])
        s = sents[k]
        if s["pause_after"] is not None: pause = s["pause_after"]
        elif gap is not None: pause = gap
        else:
            pause = natural_pause(s["text"])
            if k == n - 2: pause = max(pause, FINAL_BEAT)                  # a held beat before the final line
        end_sound = cursor + len(p["audio"]) - int(round(p["tail_pad"] * sr_out))
        nxt = pieces[k + 1]["head_pad"] if k + 1 < n else 0.0
        cursor = end_sound + int(round((pause - nxt) * sr_out))
        cursor = max(cursor, end_sound)
    last_end = sent_times[-1][1]
    frames = int(np.ceil((last_end + tail) * FPS - 1e-9))
    total = frames * SAMPLES_PER_FRAME
    out = np.zeros(total + 10 * sr_out, dtype=np.float32)
    for pos, p in zip(place, pieces):
        out[pos:pos + len(p["audio"])] += p["audio"]
        join_points += [pos, pos + len(p["audio"])]
    out = out[:total]
    out, gain_db, L2, limited = normalise(out)
    flat_spoken = [sp for s in sents for sp in s["spoken"]]
    flat_written = [w for s in sents for w in s["words"]]
    return {"audio": out.astype(np.float32), "sentence_times": sent_times, "word_times": word_times, "frames": frames,
            "source": "engine_durations" if all(p["src"] == "engine_durations" for p in pieces) else
                      ("mixed: engine_durations + asr_alignment" if any(p["src"] == "engine_durations" for p in pieces) else "asr_alignment"),
            "report": report, "lufs": L2, "gain_db": gain_db, "peak_db": float(20 * np.log10(np.max(np.abs(out)) + 1e-12)),
            "limited": limited, "join_step_ratio_max": max(join_steps(out, join_points) or [0.0]),
            "engine_ok": sum(p["src"] == "engine_durations" for p in pieces), "engine_flat": eng_flat if eng_flat and None not in [t[0] for t in eng_flat] else None,
            "asr_flat": asr_flat if want_asr_alignment else None, "spoken_flat": flat_spoken, "written_flat": flat_written,
            "sentence_words": [s["words"] for s in sents]}


# ----------------------------------------------------------------------------- episodes
def _sources_hash():
    h = hashlib.sha1()
    for f in ("voice.py", "align.py", "episode.py", "tts_elevenlabs.py"):
        if os.path.exists(os.path.join(ROOT, "studio", f)): h.update(open(os.path.join(ROOT, "studio", f), "rb").read())
    return h.hexdigest()


def run_episode(path, force=False, max_chars=None):
    t0 = time.time()
    ep = E.load(path)
    d = build_dir(ep["id"])
    vcfg = resolve_voice(ep["voice"])
    sents = sentences_from_episode(ep)
    eng = get_engine(vcfg["engine"])
    stamp = hashlib.sha1(json.dumps([vcfg, ep["voice"]["lead"], ep["voice"]["tail"], ep["voice"]["gap"], sents,
                                      eng.version() if hasattr(eng, "version") else "", _sources_hash(),
                                      eng.stamp_extra(ep, vcfg) if hasattr(eng, "stamp_extra") else None], sort_keys=True).encode()).hexdigest()
    outs = [os.path.join(d, f) for f in ("narration.wav", "sentences.json", "words.json", "voice.json")]
    sp = os.path.join(d, "voice.stamp")
    if not force and all(os.path.exists(o) for o in outs) and os.path.exists(sp) and open(sp).read() == stamp:
        print("voice: up to date (build/%s/)" % ep["id"]); return 0
    if hasattr(eng, "synthesize_episode"):                  # engines that speak the whole narration in one request
        res = eng.synthesize_episode(ep, vcfg, max_chars=max_chars or eng.DEFAULT_CAP, verbose=True)
    else:
        res = synthesize(sents, vcfg, lead=ep["voice"]["lead"], tail=ep["voice"]["tail"], gap=ep["voice"]["gap"], verbose=True)
    sd, wd = E.write_timeline(ep, res["sentence_times"], res["word_times"], d, timing="real", source=res["source"], voice=vcfg)
    assert sd["samples"] == len(res["audio"]), (sd["samples"], len(res["audio"]))
    sf.write(os.path.join(d, "narration.wav"), res["audio"], SAMPLE_RATE, subtype="PCM_16")
    speech = sum(b - a for a, b in res["sentence_times"])
    rep = {"engine": vcfg["engine"], "voice": vcfg["voice"], "speed": vcfg["speed"], "licence": getattr(eng, "LICENCE", "?"),
           "licence_line": "Kokoro-82M model card: 'license: apache-2.0'" if vcfg["engine"] == "kokoro" else getattr(eng, "LICENCE", ""),
           "timing_source": res["source"], "timeline_id": sd["timeline_id"], "seconds_of_speech": round(speech, 2),
           "duration": sd["duration"], "frames": sd["frames"], "lufs": round(res["lufs"], 2), "peak_db": round(res["peak_db"], 2),
           "soft_limited": res["limited"], "join_step_ratio_max": round(res["join_step_ratio_max"], 2), "sentences": res["report"],
           "emphasis_note": "Kokoro takes plain text: stars and emphasis lists reach the captions only; the voice is not told which word to stress."}
    if "request" in res:
        rep["request"] = res["request"]
        rep["emphasis_note"] = "ElevenLabs: stars and emphasis lists reach the captions only; the delivery comes from the directions in square brackets."
        open(os.path.join(d, "sent_text.txt"), "w", encoding="utf-8", newline="").write(res["sent_text"])
    json.dump(rep, open(os.path.join(d, "voice.json"), "w"), indent=1)
    open(sp, "w").write(stamp)
    nw = len(wd["words"])
    print("voice: %s/%s %.1f s speech, %d words (%.0f wpm), %.1f LUFS, peak %.1f dB, timing %s, %.1f s of work" % (
        vcfg["engine"], vcfg["voice"], speech, nw, nw / speech * 60, res["lufs"], res["peak_db"], res["source"], time.time() - t0))
    return 0


# ----------------------------------------------------------------------------- auditions
STANDARD_PASSAGE = ('I found the note on a Tuesday. It was taped to my locker, and it had my name on it. "Don\'t open it," said Mina. '
                    '"What if it\'s a prank?" I opened it anyway. Inside were six words: You have one wish. Choose carefully. I laughed. '
                    'Then I stopped laughing, because the note was getting warm in my hand. That night I could not sleep. What would you wish for? '
                    'I thought about money. I thought about my grandmother. And then, very quietly, I said it out loud.')


def voice_slug(v):
    return re.sub(r"[^A-Za-z0-9_]+", "-", v.replace(":", "")).strip("-")


def run_auditions(voices, text=None, outdir=None, start_number=1):
    from . import ears
    outdir = outdir or os.path.join(OUT, "auditions")
    os.makedirs(outdir, exist_ok=True)
    text = text or STANDARD_PASSAGE
    sents = sentences_from_text(text)
    rows = []
    for n, v in enumerate(voices, start_number):
        res = synthesize(sents, {"engine": "kokoro", "voice": v, "speed": 1.0}, lead=0.2, tail=0.8)
        wav = os.path.join(CACHE, "audition_%s.wav" % voice_slug(v))
        sf.write(wav, res["audio"], SAMPLE_RATE, subtype="PCM_16")
        mp3 = os.path.join(outdir, "%02d_kokoro_%s.mp3" % (n, voice_slug(v)))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "libmp3lame", "-q:a", "2", mp3], check=True)
        rep = ears.listen(wav, text=text)
        rows.append({"file": os.path.basename(mp3), "voice": v, "seconds": rep["duration_s"], "wpm_total": rep["wpm_total"], "wpm_speaking": rep["wpm_speaking"],
                     "wer": rep["wer"], "misheard": [m["said"] + "->" + m["heard"] for m in rep["misheard"]], "pitch": rep["pitch"],
                     "longest_pause_s": rep["pauses"]["longest_s"], "longest_inside_sentence_s": rep["pauses"]["longest_inside_sentence_s"],
                     "clipped": rep["loudness"]["clipped_samples"], "brightness_hz": rep["brightness_hz"], "join_step_ratio_max": round(res["join_step_ratio_max"], 2), "sentence_pauses_s": None, "lufs": rep["loudness"]["integrated_lufs"], "licence": Kokoro.LICENCE})
        print("%s  %.1fs %d wpm WER %.1f%% spread %.1f st" % (rows[-1]["file"], rep["duration_s"], rep["wpm_total"], rep["wer"] * 100, rep["pitch"]["spread_p5_p95_st"]), flush=True)
    json.dump({"text": text, "note": "Measured by machine. Nobody here heard these files.", "rows": rows}, open(os.path.join(outdir, "audition.json"), "w"), indent=1)
    L = [text, "", "Nobody on staff heard these files; the numbers below are machine measurements."]
    for r in rows:
        L.append("%-34s %5.1f s %3.0f wpm  WER %4.1f%%  pitch spread %4.1f st  longest pause %.2f s  misheard: %s" % (
            r["file"], r["seconds"], r["wpm_total"], r["wer"] * 100, r["pitch"]["spread_p5_p95_st"], r["longest_pause_s"], ", ".join(r["misheard"]) or "none"))
    open(os.path.join(outdir, "audition.txt"), "w").write("\n".join(L) + "\n")
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m studio.voice")
    ap.add_argument("episode", nargs="?"); ap.add_argument("--force", action="store_true")
    ap.add_argument("--auditions", action="store_true"); ap.add_argument("--voices"); ap.add_argument("--engines"); ap.add_argument("--text")
    ap.add_argument("--max-chars", type=int, default=None, help="elevenlabs: raise the per-build cap on characters spent (default 6000)")
    a = ap.parse_args(argv)
    try:
        if a.auditions:
            voices = (a.voices or ",".join(DEFAULT_AUDITION)).split(",")
            txt = open(a.text).read() if a.text else None
            run_auditions(voices, txt); return 0
        if not a.episode: ap.error("give an episode file, or --auditions")
        return run_episode(a.episode, a.force, a.max_chars)
    except E.EpisodeError as e:
        print("voice: %s" % e, file=sys.stderr); return 1
    except Exception as e:
        print("voice: %s: %s" % (type(e).__name__, e), file=sys.stderr); return 1


DEFAULT_AUDITION = ["af_heart", "am_michael", "bm_george", "af_bella", "bf_isabella", "am_puck"]       # default first

if __name__ == "__main__":
    sys.exit(main())
