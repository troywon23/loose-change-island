# STARTING POINT, NOT FINISHED WORK. Moved here from voice.py by the studio architect on 2026-12-10.
# Written by an engineer who was stopped mid-task; unreviewed. Only paths and imports were changed in the move.
# The contract this file must meet is STUDIO_SPEC.md section 6.1; its known problems are listed in section 11.
# Owner: voice track.
"""Narration voice for the story clips.

Primary engine: Kokoro-82M (Apache-2.0) through kokoro-onnx. Files come from huggingface.co
(onnx-community/Kokoro-82M-v1.0-ONNX) into models/kokoro/ (git-ignored) the first time they are needed.
Fallback engine: Piper (en_GB-cori-high), used when the episode names a Piper voice such as "en_GB-cori-high".

Public pieces
  load(voice)                      -> engine object
  speak_phrase(eng, text, speed)   -> list of sentences, each {"text", "audio" (float32), "sr", "words": [(w, t0, t1)]}
  split_sentences(text), syllables(word), sentence_pause(sentence)
"""
import os, re, subprocess, sys, urllib.request, urllib.error
import numpy as np

from . import MODELS
HF_KOKORO = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/"
KDIR = os.path.join(MODELS, "kokoro")
HF_PIPER = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"
PIPER_DIR = {"en_GB-cori-high": "en/en_GB/cori/high"}


class DownloadRefused(RuntimeError):
    pass


def download(url, dest):
    """Fetch url to dest (atomic). A refusal names the host so it can be reported."""
    if os.path.exists(dest):
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    print("downloading", url.split("/resolve/main/")[-1], flush=True)
    try:
        urllib.request.urlretrieve(url, dest + ".part")
    except (urllib.error.URLError, OSError) as e:
        host = re.sub(r"^https?://([^/]+)/.*$", r"\1", url)
        raise DownloadRefused("download refused or failed for host %s: %s" % (host, e))
    os.replace(dest + ".part", dest)
    return dest


# ---------------------------------------------------------------- text helpers
def split_sentences(text):
    """Sentence-level pieces. Closing quotes stay attached to the sentence they close; a question or
    exclamation inside a quote that is followed by a lower-case speech tag stays in one piece."""
    t = re.sub(r"\s+", " ", text.strip())
    pat = r'.+?[.!?\u2026]+["\'\u201d\u2019)]*(?=\s+["\u201c\u2018(]?[A-Z0-9]|$)'
    out = [m.group(0).strip() for m in re.finditer(pat, t)]
    tail = t[sum(len(m.group(0)) for m in re.finditer(pat, t)):].strip() if out else t
    rest = t
    for o in out: rest = rest.replace(o, "", 1)
    rest = rest.strip()
    return out + ([rest] if rest else [])


def sentence_pause(s):
    """Natural gap after a sentence, seconds (0.15 to 0.35)."""
    s = s.rstrip('"\'”’) ')
    if s.endswith("?"): return 0.32
    if s.endswith("!"): return 0.22
    if s.endswith(("…", "...")): return 0.35
    if s.endswith(":"): return 0.30
    return 0.27


def syllables(word):
    """Orthographic syllable estimate for an English word (good enough for timing)."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w: return 1 if re.search(r"\d", word) else 0
    if len(w) <= 3: return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    n = len(re.findall(r"[aeiouy]{1,2}", w))
    if re.search(r"(?:tion|sion|cian)s?$", word.lower()): n = max(1, n)   # 'tion' is one vowel group already
    return max(1, n)


FUNC = set("a an the of to and in on at for from is it its he she we i you they was were be been as by with but or so that this his her their my our your if then than into onto up out off".split())
W_CONST, W_FUNC = 0.55, 0.5          # tuned against recogniser word times (see README)


def word_weight(w):
    base = syllables(w) + W_CONST + 0.04 * max(0, len(re.sub(r"\W", "", w)) - 6)
    return base * (W_FUNC if re.sub(r"\W", "", w).lower() in FUNC else 1.0)


def _breaks(word):   # may the model pause after this word?
    return bool(re.search(r"[,;:\u2014\u2013]$|\u2026$", word))


def estimate_word_times(words, audio, sr):
    """Spread words over the voiced part of the sentence audio, weighted by syllable count.
    Kokoro-onnx exposes no phoneme durations, so internal pauses are found in the audio itself:
    each silent gap (>= 60 ms) is attached to the comma-type break nearest to it in the text, and the
    words between two anchors share that stretch by weight."""
    n = len(audio)
    hop = int(sr * 0.01)
    env = np.array([np.sqrt(np.mean(audio[i:i + hop] ** 2) + 1e-12) for i in range(0, max(hop, n - hop), hop)])
    if env.size == 0 or not words: return [(w, 0.0, 0.0) for w in words]
    thr = max(env.max() * 0.025, 1e-4)
    voiced = np.where(env > thr)[0]
    if not voiced.size: return [(w, 0.0, n / sr) for w in words]
    v0, v1 = voiced[0] * 0.01, (voiced[-1] + 1) * 0.01
    gaps, i, last = [], voiced[0], voiced[-1]
    while i < last:
        if env[i] <= thr:
            j = i
            while j < last and env[j] <= thr: j += 1
            if (j - i) >= 6: gaps.append((i * 0.01, j * 0.01))
            i = j
        else: i += 1
    wts = [word_weight(w) for w in words]
    cum = np.cumsum(wts); tot = cum[-1]
    br = [k for k, w in enumerate(words[:-1]) if _breaks(w)]
    # which detected gaps belong to which comma-type breaks? try every order-preserving pairing and keep the one
    # whose clause durations best follow the syllable weights
    from itertools import combinations
    rate = (v1 - v0 - sum(g[1] - g[0] for g in gaps)) / tot
    best, best_cost = [], None
    for m in range(0, min(len(br), len(gaps)) + 1):
        for bs in combinations(br, m):
            for gs in combinations(range(len(gaps)), m):
                cost, a0, t0 = 0.0, 0, v0
                for k, gi in zip(bs, gs):
                    cost += ((gaps[gi][0] - t0) - rate * sum(wts[a0:k + 1])) ** 2; a0, t0 = k + 1, gaps[gi][1]
                cost += ((v1 - t0) - rate * sum(wts[a0:])) ** 2
                cost += 0.004 * (len(gaps) - m)           # a gap with no break to explain it costs a little
                if best_cost is None or cost < best_cost: best, best_cost = list(zip(bs, gs)), cost
    anchors = [(k, gaps[gi][0], gaps[gi][1]) for k, gi in best]
    out, a, lo = [], 0, v0
    for k, g0, g1 in anchors + [(len(words) - 1, v1, v1)]:
        seg = sum(wts[a:k + 1]); acc = 0.0
        for m in range(a, k + 1):
            out.append((words[m], lo + (g0 - lo) * acc / seg, lo + (g0 - lo) * (acc + wts[m]) / seg)); acc += wts[m]
        a, lo = k + 1, g1
    return out


# ---------------------------------------------------------------- engines
class Kokoro:
    name = "kokoro"

    def __init__(self, voice):
        for f in ("onnx/model.onnx",):
            download(HF_KOKORO + f, os.path.join(KDIR, "model.onnx"))
        download(HF_KOKORO + "README.md", os.path.join(KDIR, "MODEL_CARD.md"))
        self.voice = voice
        self.k = None
        self.ensure_voices([voice])

    def ensure_voices(self, names):
        bins = os.path.join(KDIR, "voices"); os.makedirs(bins, exist_ok=True)
        for v in names:
            download(HF_KOKORO + "voices/%s.bin" % v, os.path.join(bins, v + ".bin"))
        npz = os.path.join(KDIR, "voices.npz")
        have = set(np.load(npz).files) if os.path.exists(npz) else set()
        if not set(names) <= have:
            allv = sorted(have | set(names) | {f[:-4] for f in os.listdir(bins) if f.endswith(".bin")})
            arrs = {v: np.fromfile(os.path.join(bins, v + ".bin"), dtype=np.float32).reshape(-1, 1, 256)
                    for v in allv if os.path.exists(os.path.join(bins, v + ".bin"))}
            np.savez(npz, **arrs); self.k = None
        if self.k is None:
            from kokoro_onnx import Kokoro as K
            self.k = K(os.path.join(KDIR, "model.onnx"), npz)

    def lang(self, voice):
        return "en-gb" if voice[:1] == "b" else "en-us"

    def say(self, text, speed=1.0, voice=None):
        voice = voice or self.voice
        self.ensure_voices([voice])
        text = re.sub(r'[\u201c\u201d"]', "", text)      # quote marks only confuse the phonemiser
        audio, sr = self.k.create(text, voice=voice, speed=speed, lang=self.lang(voice), trim=True)
        return fade(np.asarray(audio, dtype=np.float32), sr), sr


class Piper:
    name = "piper"

    def __init__(self, voice):
        vdir = os.path.join(MODELS, "piper"); os.makedirs(vdir, exist_ok=True)
        for f in (voice + ".onnx", voice + ".onnx.json", "MODEL_CARD"):
            download(HF_PIPER + PIPER_DIR[voice] + "/" + f, os.path.join(vdir, f))
        self.model, self.voice = os.path.join(vdir, voice + ".onnx"), voice

    def say(self, text, speed=1.0, voice=None):
        import tempfile, wave
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.wav")
            subprocess.run([sys.executable, "-m", "piper", "-m", self.model, "-f", p, "--length-scale", "%.3f" % (0.94 / speed)],
                           input=text.encode(), check=True, stderr=subprocess.DEVNULL)
            with wave.open(p) as w:
                sr, raw = w.getframerate(), w.readframes(w.getnframes())
        return fade(np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768, sr), sr


def fade(a, sr, ms=6):
    n = int(sr * ms / 1000)
    if len(a) > 2 * n:
        a = a.copy(); a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    return a


def load(voice):
    return Piper(voice) if voice in PIPER_DIR else Kokoro(voice)


def speak_phrase(eng, text, speed=1.0, voice=None):
    """One synthesis call per sentence, so each sentence keeps its own natural intonation."""
    out = []
    for s in split_sentences(text):
        audio, sr = eng.say(s, speed, voice)
        words = estimate_word_times(s.split(), audio, sr)
        out.append({"text": s, "audio": audio, "sr": sr, "words": words})
    return out
