# STARTING POINT, NOT FINISHED WORK. Moved here from mixer.py by the studio architect on 2026-12-10.
# Written by an engineer who was stopped mid-task; unreviewed. Only paths and imports were changed in the move.
# The contract this file must meet is STUDIO_SPEC.md section 6.4; its known problems are listed in section 11.
# Owner: music track.
"""Mix narration + music + sound effects, duck the music under speech, normalise loudness with ffmpeg loudnorm."""
import json, os, re, subprocess
import numpy as np
import soundfile as sf

SPEECH_REL_DB = -20.0     # music level relative to the voice while speaking
PAUSE_REL_DB = -13.0      # ... in a pause between sentences (reached after a longer pause; short pauses rise only a little)
EDGE_REL_DB = -9.0        # ... in the intro and outro where nobody talks
TARGET_I, TARGET_TP = -14.0, -2.0


def db(x): return 20 * np.log10(max(float(x), 1e-9))


def rms_db(x): return db(np.sqrt(np.mean(np.square(x)) + 1e-18))


def duck_curve(n, sr, spans, total):
    """Gain curve (dB, relative to the speaking level) sampled at sr. spans = [(start_s, end_s)] of speech."""
    fs = 200                                                    # control rate
    m = int(total * fs) + 2
    target = np.full(m, PAUSE_REL_DB - SPEECH_REL_DB)
    first, last = (spans[0][0], spans[-1][1]) if spans else (0, 0)
    for i in range(m):
        t = i / fs
        if t < first - 0.05 or t > last + 0.25: target[i] = EDGE_REL_DB - SPEECH_REL_DB
    for a, b in spans:
        target[int(max(0, a - 0.06) * fs):int(b * fs) + 1] = 0.0
    out, cur = np.zeros(m), target[0]
    att, rel = 1 - np.exp(-1 / (0.07 * fs)), 1 - np.exp(-1 / (0.55 * fs))   # duck fast, come back slowly
    for i in range(m):
        k = att if target[i] < cur else rel
        cur += k * (target[i] - cur); out[i] = cur
    x = np.arange(n) / sr * fs
    return np.interp(x, np.arange(m), out)


def mix(narr, sr, spans, music, sfx_events, total, out_wav, seed_gain_db=0.0):
    """narr: mono float at sr; music: (n,2) float at sr; sfx_events: [(t_seconds, name, db_offset)]. Writes a float wav."""
    from . import sfx as S
    n = int(total * sr)
    voice = np.zeros(n, dtype=np.float32); voice[:min(n, len(narr))] = narr[:n]
    mask = np.zeros(n, dtype=bool)
    for a, b in spans: mask[int(a * sr):int(b * sr)] = True
    v_rms = rms_db(voice[mask]) if mask.any() else -20.0
    m = np.zeros((n, 2), dtype=np.float32); m[:min(n, len(music))] = music[:n]
    curve = duck_curve(n, sr, spans, total)                    # dB relative to the speaking level
    m_speech_rms = rms_db(m[mask]) if mask.any() else rms_db(m)
    # make the *unducked* music sit SPEECH_REL_DB under the voice where the voice speaks
    base = (v_rms + SPEECH_REL_DB) - m_speech_rms + seed_gain_db
    m_g = m * (10 ** ((base + curve) / 20))[:, None].astype(np.float32)
    stereo = m_g.copy()
    stereo += (voice * 1.0)[:, None]
    for t, name, off in sfx_events:
        s = S.render(name, sr)
        act = np.abs(s).max(axis=1) > np.abs(s).max() * 0.02
        s_rms = rms_db(s[act]) if act.any() else rms_db(s)
        s = s * 10 ** ((v_rms + S.LEVEL_DB[name] + off - s_rms) / 20)
        i0 = int(t * sr)
        if i0 < 0: s = s[-i0:]; i0 = 0
        j = min(n, i0 + len(s)); stereo[i0:j] += s[:j - i0]
    stats = dict(voice_rms_db=v_rms,
                 music_vs_voice_speaking_db=rms_db(m_g[mask]) - v_rms if mask.any() else None,
                 music_vs_voice_in_pauses_db=None)
    pm = ~mask; pm[:int(0.8 * sr)] = False; pm[int((spans[-1][1] + 0.5) * sr):] = False if spans else False
    if pm.any() and mask.any(): stats["music_vs_voice_in_pauses_db"] = rms_db(m_g[pm]) - v_rms
    sf.write(out_wav, stereo, sr, subtype="FLOAT")
    stats["premix_peak_db"] = db(np.abs(stereo).max())
    return stats


def loudnorm(src, dst, i=TARGET_I, tp=TARGET_TP, lra=11.0):
    """Two-pass ffmpeg loudnorm (linear), output 44.1 kHz 16-bit stereo wav."""
    f = "loudnorm=I=%g:TP=%g:LRA=%g:print_format=json" % (i, tp, lra)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", f, "-f", "null", "-"], capture_output=True, text=True)
    js = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S).group(0))
    f2 = ("loudnorm=I=%g:TP=%g:LRA=%g:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true"
          % (i, tp, lra, js["input_i"], js["input_tp"], js["input_lra"], js["input_thresh"], js["target_offset"]))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af", f2, "-ar", "44100", "-c:a", "pcm_s16le", dst], check=True)
    return js


def measure(path):
    """Integrated loudness (LUFS), loudness range, and true peak (dBTP) of any file with an audio stream."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = r.stderr[r.stderr.rindex("Summary:"):]
    g = lambda pat: float(re.search(pat, tail).group(1))
    return dict(lufs=g(r"I:\s+(-?[\d.]+) LUFS"), lra=g(r"LRA:\s+(-?[\d.]+) LU"), true_peak_db=g(r"Peak:\s+(-?[\d.]+) dBFS"))
