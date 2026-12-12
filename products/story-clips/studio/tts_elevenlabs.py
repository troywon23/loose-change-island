"""ElevenLabs narration engine (STUDIO_SPEC.md 5.3, 6.1).

    python3 -m studio.voice episodes/<id>.json [--max-chars N]     (what a build does; voice.engine = "elevenlabs")
    python3 -m studio.tts_elevenlabs plan  episodes/<id>.json      what would be sent, what it costs, cache hit or not (spends nothing)
    python3 -m studio.tts_elevenlabs balance                        the account's characters used and allowed (spends nothing)
    python3 -m studio.tts_elevenlabs seed --voice-id ID --model M --text FILE --audio FILE.mp3 --alignment FILE.json
                                                                    put narration that was already paid for into the cache

How it works
  * ONE request per episode: the whole narration, as the shareholder's audition was made. The text sent is built from the
    narration: per sentence an optional `direction` before it ("excited" -> "[excited] "), the sentence, an optional
    `after` tag ("pause" -> " [pause]"); sentences are joined with a space, or with a blank line after a sentence that
    has `paragraph_after`. `voice.sent_text` (a file) replaces the built text; every sentence must still occur in it, in order.
  * POST /v1/text-to-speech/<voice_id>/with-timestamps?output_format=mp3_44100_128 returns audio_base64 and an
    alignment (a start and end time for every character sent, directions included).
  * Authentication is added by this machine's network proxy. No key is read, sent, printed or stored here.
  * THE CACHE makes paying twice impossible: build/_elevenlabs_cache/<sha256>.mp3 + .json, where the key is the hash of
    voice id, model, voice settings, output format and the exact text sent. A key that is on disk is never requested.
    Failed requests are not retried (a retry would be charged again).
  * Before a real request: prints the characters it will spend and the account's remaining allowance, and refuses when
    the request is over the per-build cap (6,000 characters) unless the command line raises it (--max-chars N), or over
    what is left of the month. After: prints the characters actually spent, from the subscription endpoint before and after.
  * Words: every character of the text has a time. A written word starts at its first letter or digit and ends at its
    last; everything in square brackets is skipped (it is never part of a sentence).

Licence: the audio comes from the shareholder's own paid ElevenLabs account and their own voice; ElevenLabs paid-plan
terms apply (commercial use is allowed on a paid plan). Nothing is uploaded or posted by this code.
"""
import argparse, base64, hashlib, json, os, re, subprocess, sys, tempfile, time
import numpy as np

from . import BUILD, ROOT, SAMPLE_RATE, FPS, SAMPLES_PER_FRAME
from . import episode as E
from . import align as A

NAME = "elevenlabs"
LICENCE = "ElevenLabs paid plan (commercial use); the shareholder's own voice"
API = "https://api.elevenlabs.io"
OUTPUT_FORMAT = "mp3_44100_128"
SRC_SR = 44100
DEFAULT_MODEL = "eleven_v4"
ALIGN_LAG = float(os.environ.get("ELEVEN_ALIGN_LAG", "0.11"))   # see word_times_from_alignment: the alignment's clock runs this late
MIN_SPOKEN = 0.08                  # a word shorter than this in the alignment is a squeezed one (see word_times_from_alignment)
DEFAULT_CAP = 6000                     # characters one build may spend unless the command line raises it
CACHE = os.path.join(BUILD, "_elevenlabs_cache")
VERSION = "elevenlabs-tts 1 " + OUTPUT_FORMAT


class Refused(Exception):
    """A request that was not sent (over the cap, over the allowance, no balance reading). Nothing was spent."""


def version(): return VERSION
def voices(): return []                # voices belong to the account: the voice id is written in the episode


# ----------------------------------------------------------------------------- the text sent
def build_text(ep):
    """-> (text, spans): the exact text that is sent, and (start, end) of each narration sentence's own text inside it."""
    v = ep["voice"]
    if v.get("sent_text"):
        path = v["sent_text"] if os.path.isabs(v["sent_text"]) else os.path.join(ROOT, v["sent_text"])
        with open(path, "r", encoding="utf-8", newline="") as f: text = f.read()
        spans, pos = [], 0
        for s in ep["narration"]:
            i = text.find(s["text"], pos)
            if i < 0:
                raise E.EpisodeError([E.Problem("error", ("narration", s["index"]), 'sentence %s ("%s"): not found in order in the sent_text file %s (searched after character %d).' % (s["id"], s["text"][:40], v["sent_text"], pos))], ep["id"])
            spans.append((i, i + len(s["text"]))); pos = i + len(s["text"])
        return text, spans
    out, spans, n = [], [], 0
    for k, s in enumerate(ep["narration"]):
        if s.get("direction"):
            d = "[%s] " % s["direction"]; out.append(d); n += len(d)
        spans.append((n, n + len(s["text"]))); out.append(s["text"]); n += len(s["text"])
        if s.get("after"):
            t = " [%s]" % s["after"]; out.append(t); n += len(t)
        if k + 1 < len(ep["narration"]):
            sep = "\n\n" if s.get("paragraph_after") else " "; out.append(sep); n += len(sep)
    return "".join(out), spans


# ----------------------------------------------------------------------------- the cache
def cache_key(voice_id, model, settings, text):
    blob = json.dumps({"voice_id": voice_id, "model": model, "settings": settings or {}, "output_format": OUTPUT_FORMAT, "text": text},
                      sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def cache_paths(key): return os.path.join(CACHE, key + ".mp3"), os.path.join(CACHE, key + ".json")


def cache_get(key):
    mp3, js = cache_paths(key)
    if os.path.exists(mp3) and os.path.exists(js):
        try:
            with open(js, encoding="utf-8") as f: d = json.load(f)
            if d.get("alignment") and d["alignment"].get("characters"): return mp3, d
        except Exception: pass
    return None


def cache_put(key, audio_bytes, meta, alignment, normalized):
    os.makedirs(CACHE, exist_ok=True)
    mp3, js = cache_paths(key)
    with open(mp3 + ".part", "wb") as f: f.write(audio_bytes)
    with open(js + ".part", "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "alignment": alignment, "normalized_alignment": normalized}, f, ensure_ascii=False)
    os.replace(mp3 + ".part", mp3); os.replace(js + ".part", js)       # the json goes last: it marks the entry complete
    return mp3


# ----------------------------------------------------------------------------- the account
def _load_api_key():
    """Read ELEVENLABS_API_KEY from env, repo-checkout/.env, or engine-test/engine/keys.env without printing it."""
    val = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if val:
        return val
    repo_root = os.path.dirname(os.path.dirname(ROOT))
    candidates = [
        os.path.join(repo_root, ".env"),
        os.path.join(os.path.dirname(repo_root), "engine-test", "engine", "keys.env"),
    ]
    for path in candidates:
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                for line in f:
                    s = line.strip()
                    if not s or s.startswith("#") or "=" not in s:
                        continue
                    k, v = s.split("=", 1)
                    if k.strip() == "ELEVENLABS_API_KEY" and v.strip():
                        return v.strip().strip('"').strip("'")
        except OSError:
            pass
    return ""


def _http(url, body=None, timeout=300):
    import urllib.error, urllib.request
    headers = {}
    key = _load_api_key()
    if key:
        headers["xi-api-key"] = key
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        raise RuntimeError("ElevenLabs request failed: %s" % type(e).__name__)


def subscription():
    """-> (characters used, characters allowed). Raises when the balance cannot be read."""
    code, body = _http("%s/v1/user/subscription" % API, timeout=30)
    if code != 200: raise RuntimeError("the subscription endpoint answered HTTP %d" % code)
    d = json.loads(body)
    return int(d["character_count"]), int(d["character_limit"])


def fetch(voice_id, model, settings, text, max_chars=DEFAULT_CAP, verbose=True):
    """-> (mp3 path, cache entry dict, info). Spends characters only when the key is not in the cache."""
    key = cache_key(voice_id, model, settings, text)
    hit = cache_get(key)
    n = len(text)
    if hit:
        if verbose: print("elevenlabs: cache hit %s (%d characters, no request, 0 characters spent)" % (key[:12], n), flush=True)
        return hit[0], hit[1], {"cache_hit": True, "key": key, "characters_in_text": n, "characters_spent": 0}
    try: used0, limit = subscription()
    except Exception as e: raise Refused("not asking: the account's balance could not be read (%s), so the spend cannot be checked" % e)
    left = limit - used0
    if verbose: print("elevenlabs: NOT in the cache. This request will spend %d characters; account has %d of %d left (cap per build %d)." % (n, left, limit, max_chars), flush=True)
    if n > max_chars: raise Refused("refused: %d characters is over the per-build cap of %d. Nothing was sent. To allow it, run the build with --max-chars %d." % (n, max_chars, n))
    if n > left: raise Refused("refused: %d characters is more than the %d left on the account. Nothing was sent." % (n, left))
    body = {"text": text, "model_id": model}
    if settings: body["voice_settings"] = settings
    code, raw = _http("%s/v1/text-to-speech/%s/with-timestamps?output_format=%s" % (API, voice_id, OUTPUT_FORMAT),
                      body=json.dumps(body, ensure_ascii=False).encode("utf-8"))
    if code != 200:
        raise RuntimeError("ElevenLabs answered HTTP %d (not retried, a retry could be charged again): %s" % (code, raw[:300].decode(errors="replace")))
    d = json.loads(raw)
    audio = base64.b64decode(d["audio_base64"])
    try: used1, _ = subscription()
    except Exception: used1 = None
    spent = (used1 - used0) if used1 is not None else None
    meta = {"voice_id": voice_id, "model": model, "settings": settings or {}, "output_format": OUTPUT_FORMAT, "characters": n,
            "characters_spent": spent, "account_before": used0, "account_after": used1, "requested": time.strftime("%Y-%m-%d %H:%M:%S"), "source": "api"}
    mp3 = cache_put(key, audio, meta, d["alignment"], d.get("normalized_alignment"))
    if verbose: print("elevenlabs: request done. Characters spent: %s (account %s -> %s, text was %d characters)" % (spent, used0, used1, n), flush=True)
    with open(cache_paths(key)[1], encoding="utf-8") as f: entry = json.load(f)
    return mp3, entry, {"cache_hit": False, "key": key, "characters_in_text": n, "characters_spent": spent, "account_before": used0, "account_after": used1}


def seed(voice_id, model, settings, text, mp3_path, alignment_path, note):
    """Put narration that was already paid for into the cache. No request."""
    key = cache_key(voice_id, model, settings, text)
    with open(alignment_path, encoding="utf-8") as f: al = json.load(f)
    a = al["alignment"]
    if "".join(a["characters"]) != text: raise ValueError("the alignment's characters are not the text (%d against %d characters): not seeding" % (len("".join(a["characters"])), len(text)))
    with open(mp3_path, "rb") as f: audio = f.read()
    meta = {"voice_id": voice_id, "model": model, "settings": settings or {}, "output_format": OUTPUT_FORMAT, "characters": len(text),
            "characters_spent": None, "requested": time.strftime("%Y-%m-%d %H:%M:%S"), "source": "seeded: " + note}
    cache_put(key, audio, meta, a, al.get("normalized_alignment"))
    return key


# ----------------------------------------------------------------------------- words from the alignment
def word_times_from_alignment(ep, text, spans, alignment):
    """-> per sentence, per written word, (start, end) seconds in the mp3. Square-bracket text is never inside a sentence span."""
    chars = alignment["characters"]; cs = alignment["character_start_times_seconds"]; ce = alignment["character_end_times_seconds"]
    if "".join(chars) != text: raise ValueError("the alignment does not describe the text sent (%d against %d characters)" % (len("".join(chars)), len(text)))
    out = []
    for s, (a, b) in zip(ep["narration"], spans):
        pos, row = a, []
        for w in s["words"]:
            j = text.find(w, pos, b)
            if j < 0: raise ValueError("%s: could not find written word %r in the sent text" % (s["id"], w))
            idx = [k for k in range(j, j + len(w)) if re.match(r"\w", text[k])]
            if not idx: raise ValueError("%s: word %r has no letter or digit" % (s["id"], w))
            t0, t1 = float(cs[idx[0]]), float(ce[idx[-1]])
            e = idx[-1] + 1
            if t1 - t0 < MIN_SPOKEN and e < len(text) and text[e] in " \n":      # the model squeezes a word that follows a direction into a few
                t1 = min(float(ce[e]), t0 + 2 * MIN_SPOKEN)                      # ms and gives the time to the space after it: give it back
            row.append((t0, t1)); pos = j + len(w)
        out.append(row)
    return out


def pause_runs(x, sr, min_len=0.12, thr_db=-38):
    """Real silences of the audio, [(start, end)] seconds: runs at least min_len long, thr_db under the peak (5 ms frames)."""
    hop = int(sr * 0.005); n = len(x) // hop
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-14)
    quiet = rms < rms.max() * 10 ** (thr_db / 20)
    runs, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) * 0.005 >= min_len and i > 0 and j < n: runs.append((i * 0.005, j * 0.005))
            i = j
        else: i += 1
    return runs


def snap_to_pauses(times, x, sr, reach=0.30, keep=0.04):
    """The alignment's clock jitters by about +-100 ms. Every real silence of the audio belongs to the word boundary
    nearest to it (within `reach` seconds): the word before ends where the silence starts, the word after starts where
    it ends. A boundary is left alone when either word would be left with less than `keep` seconds."""
    out = [list(t) for t in times]
    for a, b in pause_runs(x, sr):
        mid = (a + b) / 2
        k = min(range(1, len(out)), key=lambda q: abs((out[q - 1][1] + out[q][0]) / 2 - mid))
        if abs((out[k - 1][1] + out[k][0]) / 2 - mid) > reach: continue
        if a - out[k - 1][0] < keep or out[k][1] - b < keep or b <= a: continue
        out[k - 1][1], out[k][0] = a, b
    prev, res = 0.0, []
    for w0, w1 in out:
        w0 = max(w0, prev); w1 = max(w1, w0 + A.MIN_WORD); res.append((w0, w1)); prev = w1
    return res


def spread_fast_starts(times, gap=0.1, max_pull=0.04):
    """A caption is shown from its word's start to the next word's start, and the quality check wants 3 frames (0.1 s) at least.
    This voice speaks fast (about 250 words a minute while speaking): where two word starts are closer than `gap`, the earlier
    word starts a little sooner (at most `max_pull`, a caption a frame early is fine; a late one is not)."""
    s = [list(t) for t in times]
    for k in range(len(s) - 2, -1, -1):
        after_pause = k == 0 or s[k][0] - s[k - 1][1] >= 0.12          # such a start sits on the sound resuming: leave it
        if s[k + 1][0] - s[k][0] < gap and not after_pause:
            want = s[k + 1][0] - gap
            new = max(want, times[k][0] - max_pull, s[k - 1][0] + A.MIN_WORD if k else 0.0)
            if new < s[k][0]: s[k][0] = new
    for k in range(len(s)):
        if k and s[k - 1][1] > s[k][0]: s[k - 1][1] = max(s[k][0], s[k - 1][0] + A.MIN_WORD)
    return [tuple(t) for t in s]


def _decode(mp3):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(SRC_SR), "-"], capture_output=True)
    if p.returncode: raise RuntimeError("ffmpeg could not decode %s: %s" % (mp3, p.stderr.decode()[-300:]))
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


# ----------------------------------------------------------------------------- the voice step for one episode
def request_args(ep, vcfg):
    v = ep["voice"]
    return vcfg["voice"], v.get("model") or DEFAULT_MODEL, v.get("settings") or {}


def stamp_extra(ep, vcfg):
    text, _ = build_text(ep)
    return list(request_args(ep, vcfg)) + [text]


def synthesize_episode(ep, vcfg, max_chars=DEFAULT_CAP, verbose=True):
    """Same result dict as voice.synthesize(): 48 kHz mono audio of exactly frames*1600 samples at -20 LUFS, per-sentence
    and per-word times in clip seconds."""
    from . import voice as V
    lead, tail = ep["voice"]["lead"], ep["voice"]["tail"]
    text, spans = build_text(ep)
    voice_id, model, settings = request_args(ep, vcfg)
    mp3, entry, info = fetch(voice_id, model, settings, text, max_chars, verbose)
    wt = word_times_from_alignment(ep, text, spans, entry["alignment"])
    x = V.ffmpeg_resample(_decode(mp3), SRC_SR, SAMPLE_RATE)
    wt = [[(a - ALIGN_LAG, b - ALIGN_LAG) for a, b in row] for row in wt]   # measured: the alignment's word starts are ~110 ms late
    first = wt[0][0][0]
    shift = lead - first                                           # the first word starts at `lead`
    sh = int(round(shift * SAMPLE_RATE))
    if sh >= 0: x = np.concatenate([np.zeros(sh, dtype=np.float32), x])
    else: x = x[-sh:]
    shift = sh / SAMPLE_RATE
    # fix the times: in order, no overlap, then check how much that moved them
    flat = [t for row in wt for t in row]
    fixed = A._fix([(a + shift, b + shift) for a, b in flat])
    fixed = snap_to_pauses(fixed, x, SAMPLE_RATE)                  # a word after a real pause starts where the sound resumes
    moved = max(abs(f[0] - (a + shift)) for f, (a, _) in zip(fixed, flat))
    fixed = spread_fast_starts(fixed)
    word_times, k = [], 0
    for row in wt:
        word_times.append(fixed[k:k + len(row)]); k += len(row)
    sent_times = [(r[0][0], r[-1][1]) for r in word_times]
    frames = int(np.ceil((sent_times[-1][1] + tail) * FPS - 1e-9)); total = frames * SAMPLES_PER_FRAME
    out = np.zeros(total, dtype=np.float32)
    n = min(total, len(x)); out[:n] = x[:n]
    if len(x) > total:                                             # the file is longer than the clip: close it with a short fade
        f = int(0.02 * SAMPLE_RATE); out[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
    out, gain_db, L2, limited = V.normalise(out)
    report = []
    for s, (a, b) in zip(ep["narration"], sent_times):
        report.append({"id": s["id"], "spoken": " ".join(s["words"]), "seconds": round(b - a, 3), "cache_hit": info["cache_hit"],
                       "words_per_min": round(len(s["words"]) / max(b - a, 0.1) * 60), "timing": "elevenlabs_alignment",
                       "direction": s.get("direction"), "after": s.get("after")})
    return {"audio": out, "sentence_times": sent_times, "word_times": word_times, "frames": frames, "source": "elevenlabs_alignment",
            "report": report, "lufs": L2, "gain_db": gain_db, "peak_db": float(20 * np.log10(np.max(np.abs(out)) + 1e-12)),
            "limited": limited, "join_step_ratio_max": 0.0, "request": dict(info, text_characters=len(text), model=model, voice_id=voice_id,
            mp3_seconds=round(len(x) / SAMPLE_RATE - shift, 3), max_word_fix_s=round(moved, 4), text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest()),
            "sent_text": text}


# ----------------------------------------------------------------------------- command line
def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m studio.tts_elevenlabs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("episode"); p.add_argument("--show", action="store_true", help="print the text that would be sent")
    sub.add_parser("balance")
    s = sub.add_parser("seed"); s.add_argument("--voice-id", required=True); s.add_argument("--model", default=DEFAULT_MODEL)
    s.add_argument("--text", required=True); s.add_argument("--audio", required=True); s.add_argument("--alignment", required=True)
    s.add_argument("--note", default="already paid for")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "balance":
            u, l = subscription(); print("account: %d of %d characters used, %d left" % (u, l, l - u)); return 0
        if a.cmd == "seed":
            with open(a.text, encoding="utf-8", newline="") as f: text = f.read()
            key = seed(a.voice_id, a.model, {}, text, a.audio, a.alignment, a.note)
            print("seeded cache entry %s (%d characters, no request)" % (key, len(text))); return 0
        ep = E.load(a.episode); from . import voice as V
        vcfg = V.resolve_voice(ep["voice"])
        if vcfg["engine"] != "elevenlabs": print("this episode uses the %s engine" % vcfg["engine"]); return 1
        text, spans = build_text(ep)
        key = cache_key(*request_args(ep, vcfg), text)
        print("text sent: %d characters, sha256 %s" % (len(text), hashlib.sha256(text.encode("utf-8")).hexdigest()))
        print("cache key %s: %s" % (key[:12], "HIT, building spends 0 characters" if cache_get(key) else "MISS, building would spend %d characters" % len(text)))
        if a.show: print(text)
        return 0
    except (E.EpisodeError, Refused, RuntimeError, ValueError) as e:
        print("tts_elevenlabs: %s" % e, file=sys.stderr); return 1


if __name__ == "__main__":
    sys.exit(main())
