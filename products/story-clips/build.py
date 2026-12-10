#!/usr/bin/env python3
"""Rebuild a story clip:  python3 build.py episodes/episode-001.json
Steps: fetch voice if missing -> synthesise phrase by phrase -> timings -> render frames
(Chromium via render.js) -> encode 1080x1920 30fps H.264/AAC mp4 in out/."""
import json, os, re, subprocess, sys, urllib.request, wave, array

HERE = os.path.dirname(os.path.abspath(__file__))
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"
# voice name -> path in the rhasspy/piper-voices repo
VOICE_DIR = {"en_GB-cori-high": "en/en_GB/cori/high"}
FPS, TAIL, LEAD = 30, 1.0, 0.2


def fetch_voice(name):
    vdir = os.path.join(HERE, "voices"); os.makedirs(vdir, exist_ok=True)
    for f in (name + ".onnx", name + ".onnx.json", "MODEL_CARD"):
        dest = os.path.join(vdir, f)
        if not os.path.exists(dest):
            print("downloading", f)
            urllib.request.urlretrieve(HF + VOICE_DIR[name] + "/" + f, dest)
    return os.path.join(vdir, name + ".onnx")


def synth(model, text, path):
    subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", path, "--length-scale", "0.94"],
                   input=text.encode(), check=True, stderr=subprocess.DEVNULL)


def read_wav(path):
    with wave.open(path) as w:
        return w.getframerate(), w.readframes(w.getnframes())


def chunks(words):
    """Caption groups of 2-4 words: break at punctuation, then split long runs evenly."""
    segs, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.:?!,]$", w): segs.append(cur); cur = []
    if cur: segs.append(cur)
    out = []
    for seg in segs:   # merge 1-word segments into a neighbour
        if out and (len(seg) == 1 or len(out[-1]) == 1) and len(out[-1]) + len(seg) <= 4: out[-1] += seg
        else: out.append(seg)
    res = []
    for seg in out:
        k = -(-len(seg) // 4); base, extra, i = len(seg) // k, len(seg) % k, 0
        for j in range(k):
            n = base + (1 if j < extra else 0); res.append(seg[i:i + n]); i += n
    return res


def main(ep_path):
    ep = json.load(open(ep_path))
    work = os.path.join(HERE, "build", ep["id"]); os.makedirs(work, exist_ok=True)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    model = fetch_voice(ep["voice"])
    rate, pcm, t, phrases = None, bytearray(), LEAD, []
    def silence(sec): return b"\0\0" * int(rate * sec)
    for i, p in enumerate(ep["phrases"]):
        wav = os.path.join(work, "p%02d.wav" % i)
        synth(model, p["text"], wav)
        r, data = read_wav(wav)
        if rate is None:
            rate = r; pcm += silence(LEAD)
        dur = len(data) / 2 / rate
        # caption chunks: time shared out by character weight within the phrase's exact audio span
        words = p.get("caption", p["text"]).split()
        groups = chunks(words)
        wts = [sum(len(w) + 2 for w in g) for g in groups]
        tot, acc, caps = float(sum(wts)), 0.0, []
        for g, wt in zip(groups, wts):
            caps.append({"text": " ".join(g), "start": t + dur * acc / tot, "end": t + dur * (acc + wt) / tot})
            acc += wt
        phrases.append({**p, "start": t, "end": t + dur, "caps": caps})
        pcm += data
        gap = ep.get("gap", 0.28) * (1.6 if re.search(r"[.?!]$", p["text"]) else 1)
        pcm += silence(gap); t += dur + gap
    total = t + TAIL
    pcm += silence(TAIL)
    wavout = os.path.join(work, "narration.wav")
    with wave.open(wavout, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(pcm))
    words = sum(len(p["text"].split()) for p in phrases)
    print("spoken words: %d, narration+tail: %.2fs" % (words, total))
    tl = {"series": ep["series"], "episode": ep["episode"], "total": total, "fps": FPS, "phrases": phrases}
    json.dump(tl, open(os.path.join(work, "timeline.json"), "w"), indent=1)
    with open(os.path.join(HERE, "out", ep["id"] + ".script.txt"), "w") as f:
        f.write("\n".join(p["text"] for p in ep["phrases"]) + "\n")
    out = os.path.join(HERE, "out", ep["id"] + ".mp4")
    subprocess.run(["node", os.path.join(HERE, "render.js"), os.path.join(work, "timeline.json"), wavout, out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "episodes", "episode-001.json"))
