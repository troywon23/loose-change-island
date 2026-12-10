#!/usr/bin/env python3
# RETIRED 2026-12-10. This is the old one-file pipeline, kept for reference only. It does not run from here:
# it imports voice, mixer, music and voicecheck from its own folder (they now live in ../studio/ as voice.py, mix.py,
# music.py and ears.py) and it drives the old island renderer (render.js, render.html, fx.js beside this file).
# Worth mining: build_audio() (sentence stitching and pauses), auditions() (the audition table), sfx_events().
# Its known problems are listed in ../STUDIO_SPEC.md section 11. The new entry point is ../build.py.
"""Build a story clip.

    python3 build.py episodes/<id>.json                 narration + music + sfx + video -> out/<id>.mp4
    python3 build.py episodes/<id>.json --audio-only    stop after the mixed soundtrack (build/<id>/final.wav)
    python3 build.py episodes/<id>.json --check-voice   synthesise, transcribe back with faster-whisper, report WER
    python3 build.py --auditions [voice,voice,...]      same 60-word paragraph in several voices -> out/auditions/

Steps: fetch models if missing -> synthesise sentence by sentence (Kokoro) -> exact timings, captions ->
compose music (moods, twist lift) and effects -> mix, duck, loudnorm to -14 LUFS -> render frames in Chromium
(render.js) -> encode 1080x1920 30 fps H.264 + AAC."""
import hashlib, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import voice as V

FPS, LEAD, TAIL, OUT_SR = 30, 0.7, 2.2, 44100
CAP_LEAD = 0.04          # captions appear this much before the estimated word start (late captions feel worse than early)
AUDITION_TEXT = ('The lantern flickered twice, then went out. "Who\'s there?" whispered Mara, gripping the old brass key. '
                 'Nothing answered but the wind. Then, from the cellar, came a knock: slow, patient, three times. '
                 '"Open the door," said a small voice. Mara laughed, shaky and bright. '
                 '"Oh! You\'re only a cat! Come in, you silly thing, before the whole island hears us!"')
AUDITION_VOICES = ["af_heart", "am_michael", "bf_emma", "af_bella", "bm_george"]


# ------------------------------------------------------------------ narration
def synth_phrase(eng, ep, p, cache_dir):
    speed = p.get("speed", ep.get("speed", 1.0)); vname = p.get("voice", ep.get("voice"))
    key = hashlib.sha1(("%s|%s|%s|%s" % (eng.name, vname, speed, p["text"])).encode()).hexdigest()[:16]
    f = os.path.join(cache_dir, key + ".npz")
    if os.path.exists(f):
        z = np.load(f, allow_pickle=False); meta = json.loads(str(z["meta"]))
        return [{"text": m["text"], "audio": z["a%d" % i], "sr": int(z["sr"]), "words": [tuple(w) for w in m["words"]]} for i, m in enumerate(meta)]
    sents = V.speak_phrase(eng, p["text"], speed, vname)
    np.savez(f, sr=sents[0]["sr"], meta=json.dumps([{"text": s["text"], "words": s["words"]} for s in sents]),
             **{"a%d" % i: s["audio"] for i, s in enumerate(sents)})
    return sents


def chunks(words):
    """Caption groups of 2-4 words: break at punctuation, then split long runs evenly."""
    segs, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.:?!,;]$", w): segs.append(cur); cur = []
    if cur: segs.append(cur)
    out = []
    for seg in segs:   # merge 1-word segments into a neighbour
        if out and (len(seg) == 1 or len(out[-1]) == 1) and len(out[-1]) + len(seg) <= 4 and not re.search(r"[.?!]$", out[-1][-1]): out[-1] += seg
        else: out.append(seg)
    res = []
    for seg in out:
        k = -(-len(seg) // 4); base, extra, i = len(seg) // k, len(seg) % k, 0
        for j in range(k):
            n = base + (1 if j < extra else 0); res.append(seg[i:i + n]); i += n
    return res


def caption_times(cap_words, spoken):
    """Start time of each caption word. spoken = [(word, t0, t1)] for the phrase (absolute seconds).
    Same word count -> the word times are used directly; otherwise the caption (digits, symbols) is stretched
    over the spoken words by syllable weight."""
    if len(cap_words) == len(spoken): return [s[1] for s in spoken], spoken[-1][2]
    sw = np.array([V.word_weight(w) for w, _, _ in spoken]); sc = np.concatenate([[0], np.cumsum(sw)]) / sw.sum()
    st = [s[1] for s in spoken] + [spoken[-1][2]]
    cw = np.array([V.word_weight(re.sub(r"[$€£]|\d", "x", w) if False else w) for w in cap_words]); cc = np.concatenate([[0], np.cumsum(cw)]) / cw.sum()
    return [float(np.interp(f, sc, st)) for f in cc[:-1]], spoken[-1][2]


def build_audio(ep, work):
    """Returns (pcm float32 mono at sr, sr, phrases with timing + captions, sentence list for checks, total seconds)."""
    eng = V.load(ep["voice"])
    cache = os.path.join(work, "cache"); os.makedirs(cache, exist_ok=True)
    base_gap = ep.get("gap")
    parts, phrases, sentences = [], [], []
    sr = None; t = LEAD
    def silence(sec): return np.zeros(int(round(sec * sr)), dtype=np.float32)
    for i, p in enumerate(ep["phrases"]):
        sents = synth_phrase(eng, ep, p, cache)
        if sr is None: sr = sents[0]["sr"]; parts.append(silence(LEAD))
        spoken = []; start = t
        for k, s in enumerate(sents):
            a = s["audio"]
            spoken += [(w, t + w0, t + w1) for w, w0, w1 in s["words"]]
            sentences.append({**s, "phrase": i, "start": t, "end": t + len(a) / sr})
            parts.append(a); t += len(a) / sr
            if k < len(sents) - 1:
                g = V.sentence_pause(s["text"]); parts.append(silence(g)); t += g
        end = t
        words = (p.get("caption") or p["text"]).split()
        starts, last_end = caption_times(words, spoken)
        groups = chunks(words); caps, wi = [], 0
        for g in groups:
            s0 = max(start - 0.02, starts[wi] - CAP_LEAD); w_last = starts[wi + len(g) - 1]; wi += len(g)
            if wi < len(starts):
                e0 = starts[wi] - CAP_LEAD
                if re.search(r"[.?!]$", g[-1]): e0 = min(e0, w_last + 0.9)     # do not carry a sentence across the pause
            else: e0 = end + 0.12
            caps.append({"text": " ".join(g), "start": s0, "end": max(e0, s0 + 0.2)})
        phrases.append({**p, "start": start, "end": end, "caps": caps})
        # gap before the next phrase
        last = sents[-1]["text"]; g = V.sentence_pause(last) if base_gap is None else base_gap
        nxt_p = ep["phrases"][i + 1] if i + 1 < len(ep["phrases"]) else None
        if nxt_p is not None:
            if nxt_p.get("twist"): g = max(g, nxt_p.get("pause_before", ep.get("twist_pause", 0.85)))
            elif "pause_before" in nxt_p: g = nxt_p["pause_before"]
            g = max(g, 0.12)
            parts.append(silence(g)); t += g
    total = t + TAIL
    parts.append(silence(TAIL))
    return np.concatenate(parts), sr, phrases, sentences, total


def write_wav(path, x, sr):
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def read_wav_f32(path):
    import soundfile as sf
    a, sr = sf.read(path, dtype="float32", always_2d=True); return a, sr


# ------------------------------------------------------------------ sound design
def sfx_events(ep, phrases, twist_t):
    ev, last_whoosh = [], -9
    prev_place = None
    for p in phrases:
        names = []
        for s in p.get("sfx", []):
            names.append(tuple(s) if isinstance(s, list) else (s, 0.0))
        sc = p.get("scene") or {}
        place = sc.get("place")
        if place is not None and place != prev_place and prev_place is not None and not any(n[0] == "whoosh" for n in names) and "none" not in [n[0] for n in names]:
            names.append(("whoosh", 0.0))
        if place is not None: prev_place = place
        for name, off in names:
            if name == "none": continue
            t = p["start"] - (0.18 if name == "whoosh" else 0.0) + off
            if name == "whoosh":
                if t - last_whoosh < 1.0: continue
                last_whoosh = t
            ev.append((t, name, 0.0))
    if twist_t is not None and not any(e[1] == "hit" and abs(e[0] - twist_t) < 0.6 for e in ev):
        ev.append((twist_t, "hit", 0.0))
    return sorted(ev)


def build_soundtrack(ep, work, narr, sr, phrases, total, spans):
    import mixer, music, subprocess
    twist = next((p for p in phrases if p.get("twist")), None)
    twist_t = (twist["start"] - 0.14) if twist else None
    narr24 = os.path.join(work, "narration.wav"); write_wav(narr24, narr, sr)
    narr44 = os.path.join(work, "narration44.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", narr24, "-ar", str(OUT_SR), narr44], check=True)
    v, _ = read_wav_f32(narr44); v = v[:, 0]
    m_info, mus = None, np.zeros((int(total * OUT_SR), 2), dtype=np.float32)
    mc = ep.get("music")
    if mc:
        mus, msr, m_info = music.make(mc["mood"], total, os.path.join(work, "music.wav"), twist=twist_t, tempo=mc.get("tempo"),
                                      key=mc.get("key"), seed=mc.get("seed", 1))
        assert msr == OUT_SR
    ev = sfx_events(ep, phrases, twist_t)
    raw = os.path.join(work, "premix.wav"); final = os.path.join(work, "final.wav")
    stats = mixer.mix(v, OUT_SR, spans, mus, ev, total, raw, ep.get("music", {}).get("level_db", 0.0) if mc else 0.0)
    ln = mixer.loudnorm(raw, final)
    stats.update(loudnorm_pass1=ln, final=mixer.measure(final), music=m_info, sfx=[(round(t, 2), n) for t, n, _ in ev])
    return final, stats


# ------------------------------------------------------------------ commands
def load_episode(path):
    ep = json.load(open(path))
    return ep


def main(argv):
    flags = [a for a in argv if a.startswith("--")]; args = [a for a in argv if not a.startswith("--")]
    if "--auditions" in flags:
        return auditions(args[0].split(",") if args else AUDITION_VOICES)
    ep_path = args[0] if args else os.path.join(HERE, "episodes", "episode-001.json")
    ep = load_episode(ep_path)
    work = os.path.join(HERE, "build", ep["id"]); os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    if "--check-voice" in flags: return check_voice(ep, work)
    narr, sr, phrases, sentences, total = build_audio(ep, work)
    spans = [(x["start"], x["end"]) for x in sentences]       # exact speech spans, for ducking
    nwords = sum(len(p["text"].split()) for p in phrases)
    print("spoken words: %d, narration+tails: %.2fs (%.0f words per minute while speaking)" % (
        nwords, total, nwords / max(1e-6, sum(p["end"] - p["start"] for p in phrases)) * 60))
    final, stats = build_soundtrack(ep, work, narr, sr, phrases, total, spans)
    print("music: %s" % json.dumps(stats["music"])); print("sfx: %s" % stats["sfx"])
    print("music under voice: %.1f dB while speaking, %s dB in pauses" % (
        stats["music_vs_voice_speaking_db"], "%.1f" % stats["music_vs_voice_in_pauses_db"] if stats["music_vs_voice_in_pauses_db"] is not None else "n/a"))
    print("soundtrack loudness: %.1f LUFS, true peak %.1f dBTP, LRA %.1f" % (stats["final"]["lufs"], stats["final"]["true_peak_db"], stats["final"]["lra"]))
    tl = {"series": ep["series"], "episode": ep["episode"], "total": total, "fps": FPS, "phrases": phrases,
          "twist": next((p["start"] for p in phrases if p.get("twist")), None), "palette": ep.get("palette")}
    json.dump(tl, open(os.path.join(work, "timeline.json"), "w"), indent=1)
    with open(os.path.join(HERE, "out", ep["id"] + ".script.txt"), "w") as f:
        f.write("\n".join(p["text"] for p in ep["phrases"]) + "\n")
    json.dump({k: v for k, v in stats.items()}, open(os.path.join(HERE, "out", ep["id"] + ".audio.json"), "w"), indent=1, default=str)
    if "--audio-only" in flags: return
    out = os.path.join(HERE, "out", ep["id"] + ".mp4")
    subprocess.run(["node", os.path.join(HERE, "render.js"), os.path.join(work, "timeline.json"), final, out], check=True)
    import mixer
    m = mixer.measure(out)
    print("wrote %s: video audio track measures %.1f LUFS, true peak %.1f dBTP" % (out, m["lufs"], m["true_peak_db"]))


def check_voice(ep, work):
    import voicecheck
    eng = V.load(ep["voice"]); cache = os.path.join(work, "cache"); os.makedirs(cache, exist_ok=True)
    items = []
    for i, p in enumerate(ep["phrases"]):
        for s in synth_phrase(eng, ep, p, cache): items.append(s)
    rep = voicecheck.check(items)
    txt = voicecheck.format_report("%s / %s" % (ep["id"], ep["voice"]), rep)
    print(txt)
    open(os.path.join(HERE, "out", ep["id"] + ".voicecheck.txt"), "w").write(txt + "\n")
    return rep


def auditions(voices):
    import voicecheck, mixer
    out = os.path.join(HERE, "out", "auditions"); os.makedirs(out, exist_ok=True)
    nwords = len(AUDITION_TEXT.split()); rows = []
    eng = V.load(voices[0]); eng.ensure_voices(voices)
    for v in voices:
        sents = V.speak_phrase(eng, AUDITION_TEXT, 0.95, v)
        sr = sents[0]["sr"]; parts = []
        for k, s in enumerate(sents):
            parts.append(s["audio"])
            if k < len(sents) - 1: parts.append(np.zeros(int(sr * V.sentence_pause(s["text"])), dtype=np.float32))
        x = np.concatenate([np.zeros(int(sr * 0.15), dtype=np.float32)] + parts + [np.zeros(int(sr * 0.3), dtype=np.float32)])
        wav = os.path.join(out, v + ".wav"); write_wav(wav, x * (0.5 / max(0.5, np.abs(x).max())) if np.abs(x).max() > 0.5 else x, sr)
        mp3 = os.path.join(out, v + ".mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-codec:a", "libmp3lame", "-b:a", "128k", mp3], check=True)
        os.remove(wav)
        dur = len(x) / sr; rep = voicecheck.check(sents)
        pitch = voicecheck.pitch_spread(np.concatenate(parts), sr)
        rows.append(dict(voice=v, seconds=dur, wpm=nwords / (dur - 0.45) * 60, words=nwords, wer=rep["wer"], wrong=rep["wrong"], pitch_st=pitch,
                         timing_ms=(rep["timing_mean_abs_err_s"] or 0) * 1000))
        print("%-12s %5.1fs  %3.0f wpm  WER %4.1f%%  pitch spread %.1f semitones  %s" % (v, dur, rows[-1]["wpm"], rep["wer"] * 100, pitch,
              "; ".join("%s->%s" % (r, h) for r, h, _ in rep["wrong"]) or "no misheard words"))
    json.dump(rows, open(os.path.join(out, "audition.json"), "w"), indent=1)
    with open(os.path.join(out, "audition.txt"), "w") as f:
        f.write(AUDITION_TEXT + "\n\n")
        for r in rows:
            f.write("%-12s %5.1f s  %3.0f wpm  WER %4.1f%%  pitch spread %.1f st  misheard: %s\n" % (r["voice"], r["seconds"], r["wpm"], r["wer"] * 100, r["pitch_st"],
                    "; ".join("%s->%s" % (a, b) for a, b, _ in r["wrong"]) or "none"))
    return rows


if __name__ == "__main__":
    main(sys.argv[1:])
