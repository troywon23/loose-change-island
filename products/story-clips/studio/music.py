# STARTING POINT, NOT FINISHED WORK. Moved here from music.py by the studio architect on 2026-12-10.
# Written by an engineer who was stopped mid-task; unreviewed. Only paths and imports were changed in the move.
# The contract this file must meet is STUDIO_SPEC.md section 6.2; its known problems are listed in section 11.
# Owner: music track.
"""Original background music, composed in code and rendered with a real General MIDI soundfont.

    compose(mood, length, twist=None, tempo=None, key=None, seed=1) -> (midi_path, info)
    render(midi_path, wav_path)         # fluidsynth + FluidR3_GM.sf2
    make(mood, length, out_wav, ...)    # both, then trims to `length` and returns info

Form: simple 4-chord loop, a soft bass, light percussion, a sparse melody. If `twist` (seconds) is given the
bar grid is stretched slightly so that the twist lands exactly on a bar line; the bar before it builds
(drum roll, swell, thinner texture), and from the twist on the music lifts: key change or brighter chords,
melody an octave higher and busier, strings and fuller percussion. The piece ends on a held chord on a bar
line (the "final beat"), not a cut-off: `length` is the total file length, the last chord lands `ring` seconds before it.
"""
import math, os, random, subprocess, shutil
import numpy as np
import mido

SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
TPB = 480            # ticks per quarter
BAR = TPB * 4
STEP = TPB // 4      # 16th note
KEYS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
QUAL = {"maj": [0, 4, 7], "min": [0, 3, 7], "sus2": [0, 2, 7], "maj7": [0, 4, 7, 11], "min7": [0, 3, 7, 10],
        "dom7": [0, 4, 7, 10], "add9": [0, 4, 7, 14], "min9": [0, 3, 7, 10, 14], "dim": [0, 3, 6], "pow": [0, 7, 12]}
SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10], "phrygian": [0, 1, 3, 5, 7, 8, 10],
          "majpent": [0, 2, 4, 7, 9], "minpent": [0, 3, 5, 7, 10], "dorian": [0, 2, 3, 5, 7, 9, 10]}
# drum notes (GM channel 10)
KICK, SIDE, SNARE, HAT, PEDAL, OPEN, CRASH, RIDE, TAMB, CLAP, CLAVES, SHAKER, TRI, TOM = 36, 37, 38, 42, 44, 46, 49, 51, 54, 39, 75, 82, 81, 45

# channels
PAD, BASS, ARP, MEL, EXTRA, TIMP, DRUM = 0, 1, 2, 3, 4, 5, 9

MOODS = {
    "mystery": dict(
        key="D", tempo=76, scale="minor", mel_scale="minor", lift=0,
        prog_a=[(0, "min9"), (8, "maj7"), (3, "maj"), (10, "maj")],
        prog_b=[(8, "maj7"), (3, "add9"), (10, "maj"), (0, "min")],
        prog=dict(pad=88, bass=35, arp=46, mel=8, extra=48),
        vol=dict(pad=70, bass=84, arp=60, mel=70, extra=62, timp=90),
        bass_a="half", bass_b="pulse", arp_a="slow", arp_b="eighth", mel_a=0.5, mel_b=0.85, mel_reg=(72, 91),
        perc_a={SIDE: {8: 34}, SHAKER: {0: 22, 6: 18, 10: 20}},
        perc_b={KICK: {0: 62, 10: 50}, SIDE: {4: 46, 12: 52}, SHAKER: {i: 28 for i in range(0, 16, 2)}, HAT: {2: 30, 6: 30, 10: 30, 14: 36}},
        end="min"),
    "playful": dict(
        key="C", tempo=112, scale="major", mel_scale="majpent", lift=2,
        prog_a=[(0, "maj"), (9, "min"), (5, "maj"), (7, "maj")],
        prog_b=[(0, "maj"), (9, "min"), (5, "maj"), (7, "dom7")],
        prog=dict(pad=45, bass=32, arp=45, mel=12, extra=9),
        vol=dict(pad=72, bass=88, arp=62, mel=84, extra=60, timp=90),
        bass_a="bounce", bass_b="bounce", arp_a="offbeat", arp_b="offbeat", mel_a=0.7, mel_b=0.95, mel_reg=(72, 93),
        perc_a={KICK: {0: 58, 8: 50}, SIDE: {4: 46, 12: 48}, SHAKER: {i: (30 if i % 4 == 0 else 20) for i in range(0, 16, 2)}},
        perc_b={KICK: {0: 66, 6: 46, 8: 60}, SIDE: {4: 54, 12: 56}, TAMB: {4: 44, 12: 48}, HAT: {i: 34 for i in range(0, 16, 2)}, SHAKER: {i: 22 for i in range(1, 16, 2)}},
        end="maj"),
    "tense": dict(
        key="A", tempo=96, scale="phrygian", mel_scale="phrygian", lift=1,
        prog_a=[(0, "pow"), (1, "maj"), (0, "pow"), (7, "min")],
        prog_b=[(0, "min"), (8, "maj"), (5, "min"), (7, "maj")],
        prog=dict(pad=44, bass=38, arp=0, mel=11, extra=48),
        vol=dict(pad=76, bass=78, arp=50, mel=66, extra=70, timp=96),
        bass_a="pedal", bass_b="pulse", arp_a="sparse_piano", arp_b="eighth", mel_a=0.35, mel_b=0.8, mel_reg=(69, 88),
        perc_a={KICK: {0: 70, 3: 46}, CLAVES: {4: 38, 8: 30, 12: 38}},
        perc_b={KICK: {0: 74, 3: 50, 8: 66, 11: 48}, SNARE: {12: 40}, HAT: {i: (44 if i % 4 == 0 else 28) for i in range(16)}},
        end="pow"),
    "warm": dict(
        key="G", tempo=84, scale="major", mel_scale="majpent", lift=2,
        prog_a=[(0, "maj7"), (7, "maj"), (9, "min7"), (5, "add9")],
        prog_b=[(0, "maj"), (7, "maj"), (9, "min7"), (5, "maj7")],
        prog=dict(pad=89, bass=32, arp=24, mel=73, extra=48),
        vol=dict(pad=66, bass=80, arp=70, mel=76, extra=62, timp=90),
        bass_a="half", bass_b="bounce", arp_a="fingerpick", arp_b="fingerpick", mel_a=0.55, mel_b=0.85, mel_reg=(69, 88),
        perc_a={KICK: {0: 40, 10: 34}, SHAKER: {i: 22 for i in range(0, 16, 2)}},
        perc_b={KICK: {0: 56, 10: 46}, SIDE: {4: 40, 12: 44}, TAMB: {2: 28, 6: 28, 10: 28, 14: 34}, SHAKER: {i: 26 for i in range(0, 16, 2)}},
        end="maj"),
}

BASS_PATTERNS = {   # (step, which, length in steps, velocity)
    "half": [(0, "r", 8, 78), (8, "f", 8, 66)],
    "pulse": [(0, "r", 2, 84), (2, "r", 2, 62), (4, "r", 2, 70), (6, "r", 2, 58), (8, "r", 2, 78), (10, "r", 2, 60), (12, "f", 2, 68), (14, "r", 2, 60)],
    "bounce": [(0, "r", 3, 84), (6, "o", 2, 60), (8, "f", 3, 72), (12, "r", 3, 66)],
    "pedal": [(0, "r", 14, 76)],
}
ARP_PATTERNS = {    # (step, chord index, length, velocity)
    "slow": [(0, 0, 6, 52), (4, 1, 6, 44), (8, 2, 6, 50), (12, 3, 6, 42)],
    "eighth": [(i * 2, [0, 1, 2, 1, 3, 2, 1, 2][i], 2, 46 + (8 if i % 4 == 0 else 0)) for i in range(8)],
    "offbeat": [(2, "c", 2, 54), (6, "c", 2, 50), (10, "c", 2, 54), (14, "c", 2, 50)],
    "sparse_piano": [(0, 0, 8, 40), (7, 2, 6, 34)],
    "fingerpick": [(0, 0, 4, 58), (3, 1, 3, 46), (6, 2, 3, 50), (8, 3, 4, 54), (11, 2, 3, 44), (14, 1, 2, 44)],
}
MEL_RHYTHMS = [   # (step, length in steps)
    [(0, 4), (6, 2), (8, 6)], [(2, 2), (4, 4), (10, 2), (12, 4)], [(0, 2), (2, 2), (4, 8)],
    [(4, 4), (8, 2), (10, 2), (12, 4)], [(0, 8), (10, 2), (12, 2), (14, 2)], [(6, 2), (8, 8)], [(2, 4), (8, 4), (14, 2)],
]


def _chord(key_pc, root_off, qual, transpose):
    pcs = [(key_pc + transpose + root_off + i) for i in QUAL[qual]]
    return pcs   # absolute semitone values (not reduced) relative to C, ascending from root


class Track:
    def __init__(self): self.ev = []
    def note(self, ch, tick, dur, pitch, vel):
        pitch = int(pitch)
        if not 0 <= pitch <= 127: return
        vel = max(1, min(127, int(vel)))
        tick = max(0, tick)
        self.ev.append((tick, 2, mido.Message("note_on", channel=ch, note=pitch, velocity=vel)))
        self.ev.append((tick + max(10, dur - 8), 1, mido.Message("note_off", channel=ch, note=pitch, velocity=0)))
    def cc(self, ch, tick, num, val): self.ev.append((max(0, tick), 0, mido.Message("control_change", channel=ch, control=num, value=int(max(0, min(127, val))))))
    def prog(self, ch, p): self.ev.append((0, -1, mido.Message("program_change", channel=ch, program=p)))


def _voice_lead(prev, pcs, lo=55, hi=74):
    """Pick octave placements for chord tones (mod 12) staying near the previous voicing."""
    out = []
    for i, pc in enumerate(sorted(set(p % 12 for p in pcs))):
        cands = [n for n in range(lo, hi + 1) if n % 12 == pc]
        ref = prev[min(i, len(prev) - 1)] if prev else (lo + hi) // 2
        out.append(min(cands, key=lambda n: abs(n - ref)))
    return sorted(out)


def compose(mood, length, twist=None, tempo=None, key=None, seed=1, ring=2.2, out_mid=None):
    if mood not in MOODS: raise ValueError("mood must be one of %s" % ", ".join(MOODS))
    M = MOODS[mood]; rnd = random.Random(seed * 7919 + len(mood))
    key_pc = KEYS[key or M["key"]]; nominal = 240.0 / (tempo or M["tempo"])     # seconds per bar
    end_t = max(length - ring, nominal * 2)          # time of the final chord
    segs = []   # (name, start_s, bars, bar_len_s)
    if twist and nominal * 1.5 < twist < end_t - nominal:
        ka = max(1, round(twist / nominal)); kb = max(1, math.ceil((end_t - twist) / nominal - 0.25))   # after the twist never slower than nominal
        segs = [("a", 0.0, ka, twist / ka), ("b", twist, kb, (end_t - twist) / kb)]
    else:
        k = max(2, round(end_t / nominal)); segs = [("a", 0.0, k, end_t / k)]
    tr = Track(); mid = mido.MidiFile(ticks_per_beat=TPB); trk = mido.MidiTrack(); mid.tracks.append(trk)
    for ch, name in ((PAD, "pad"), (BASS, "bass"), (ARP, "arp"), (MEL, "mel"), (EXTRA, "extra")):
        tr.prog(ch, M["prog"][name]); tr.cc(ch, 0, 7, M["vol"][name]); tr.cc(ch, 0, 91, 70 if name in ("pad", "mel", "extra") else 40); tr.cc(ch, 0, 10, {"pad": 54, "bass": 64, "arp": 76, "mel": 50, "extra": 80}[name])
    tr.prog(TIMP, 47); tr.cc(TIMP, 0, 7, M["vol"]["timp"]); tr.cc(TIMP, 0, 91, 80)
    tr.cc(DRUM, 0, 7, 92); tr.cc(DRUM, 0, 91, 30)

    tempo_events, bar_idx, prev_voic, mel_state = [], 0, None, {"pitch": None}
    bar_starts = []
    for si, (name, start_s, bars, blen) in enumerate(segs):
        tempo_events.append((bar_idx * BAR, int(round(blen / 4 * 1e6))))
        for _ in range(bars): bar_starts.append((bar_idx * BAR, name, _, bars, si)); bar_idx += 1
    final_bar_tick = bar_idx * BAR
    tempo_events.append((final_bar_tick, tempo_events[-1][1]))

    for (t0, sec, bi, nb, si) in bar_starts:
        b = sec == "b"
        trans = M["lift"] if b else 0
        prog = M["prog_b"] if (b and M["prog_b"]) else M["prog_a"]
        root_off, qual = prog[bi % 4]
        absbar = t0 // BAR
        pcs = _chord(key_pc, root_off, qual, trans)
        last_a = (not b) and bi == nb - 1 and len(segs) > 1       # the bar before the twist
        first_b = b and bi == 0
        # --- pad
        voic = _voice_lead(prev_voic, pcs); prev_voic = voic
        pad_vel = (44 if not b else 56) + rnd.randint(-3, 3)
        for n in voic: tr.note(PAD, t0 + rnd.randint(0, 6), BAR - 20 if not last_a else BAR, n, pad_vel)
        if last_a: tr.cc(PAD, t0, 11, 70); [tr.cc(PAD, t0 + int(BAR * k / 8), 11, 70 + int(57 * k / 8)) for k in range(1, 9)]
        if first_b: tr.cc(PAD, t0, 11, 127)
        # --- bass
        root = (key_pc + trans + root_off) % 12
        bn = 36 + ((root - 36) % 12)
        if bn < 38 and mood != "tense": bn += 12 if root < 4 else 0
        fifth = bn + 7
        bpat = BASS_PATTERNS[M["bass_b"] if b else M["bass_a"]]
        for st, which, ln, vel in bpat:
            if last_a and st >= 8: continue
            pitch = {"r": bn, "f": fifth, "o": bn + 12}[which]
            tr.note(BASS, t0 + st * STEP + rnd.randint(-3, 3), ln * STEP, pitch, vel + rnd.randint(-4, 4))
        # --- arp / comp
        apat = ARP_PATTERNS[M["arp_b"] if b else M["arp_a"]]
        tones = [n + 12 for n in voic] if mood != "playful" else voic
        tones = sorted(tones)
        for st, ix, ln, vel in apat:
            if last_a and st >= 8: continue
            if ix == "c":
                for n in voic[:3]: tr.note(ARP, t0 + st * STEP, ln * STEP, n, vel + rnd.randint(-4, 4))
            else:
                tr.note(ARP, t0 + st * STEP + rnd.randint(0, 4), ln * STEP, tones[ix % len(tones)] + (12 if b and mood in ("mystery", "warm") else 0), vel + rnd.randint(-5, 5))
        # --- melody (sparse; busier and higher after the lift)
        dens = M["mel_b"] if b else M["mel_a"]
        lo, hi = M["mel_reg"]; lo += 12 if b and mood in ("mystery", "tense") else 0; hi += 12 if b and mood in ("mystery", "tense") else 0
        hi = min(hi, 105)
        if not last_a and rnd.random() < dens and not (bi % 4 == 3 and rnd.random() < 0.6 and not b):
            pool = sorted(set(n for n in range(lo, hi + 1) if (n - key_pc - trans) % 12 in SCALES[M["mel_scale"]]))
            cpcs = set(p % 12 for p in pcs)
            cur = mel_state["pitch"] if mel_state["pitch"] in pool else pool[len(pool) // 2]
            rh = MEL_RHYTHMS[(bi * 3 + (5 if b else 0) + rnd.randint(0, 2)) % len(MEL_RHYTHMS)]
            if b and rnd.random() < 0.6: rh = rh + [((rh[-1][0] + rh[-1][1]) % 16, 2)] if (rh[-1][0] + rh[-1][1]) < 14 else rh
            for ni, (st, ln) in enumerate(rh):
                idx = pool.index(cur)
                idx = max(0, min(len(pool) - 1, idx + rnd.choice([-2, -1, -1, 0, 1, 1, 2])))
                cand = pool[idx]
                if st % 8 == 0 or ni == 0:      # strong beat: land on a chord tone
                    near = [n for n in pool if n % 12 in cpcs]
                    if near: cand = min(near, key=lambda n: abs(n - cand))
                cur = cand
                tr.note(MEL, t0 + st * STEP + rnd.randint(0, 5), ln * STEP, cur, (60 if not b else 72) + rnd.randint(-5, 5))
            mel_state["pitch"] = cur
        # --- percussion
        pat = M["perc_b"] if b else M["perc_a"]
        for note, steps in pat.items():
            for st, vel in steps.items():
                if last_a and (st >= 8 or note in (KICK,)): continue
                tr.note(DRUM, t0 + st * STEP + rnd.randint(-2, 2), STEP, note, vel + rnd.randint(-5, 5))
        # --- strings layer on the lift
        if b:
            for n in voic: tr.note(EXTRA, t0 + 6, BAR - 30, n + (12 if n < 62 else 0), 46 + rnd.randint(-3, 3))
        # --- the build before the twist: roll + swell, then a hit on the downbeat
        if last_a:
            for st in range(8, 16):
                tr.note(DRUM, t0 + st * STEP, STEP, SNARE, 26 + (st - 8) * 11)
            for st in range(8, 16): tr.note(TIMP, t0 + st * STEP, STEP, 38 + key_pc % 12, 40 + (st - 8) * 8)
            tr.note(EXTRA, t0 + 2 * TPB, 2 * TPB, voic[0], 30); [tr.note(EXTRA, t0 + 2 * TPB, 2 * TPB, n, 40) for n in voic]
            tr.cc(EXTRA, t0 + 2 * TPB, 11, 40); [tr.cc(EXTRA, t0 + 2 * TPB + int(2 * TPB * k / 8), 11, 40 + int(87 * k / 8)) for k in range(1, 9)]
        if first_b:
            tr.note(DRUM, t0, BAR // 2, CRASH, 108); tr.note(TIMP, t0, TPB * 2, 38 + key_pc % 12, 118)
            tr.note(MEL, t0, TPB * 2, pcs[0] % 12 + 72, 86)
    # --- final chord on the last bar line
    t0 = final_bar_tick
    ring_ticks = int(ring * 0.8 / (tempo_events[-1][1] / 1e6) * TPB)
    end_pcs = _chord(key_pc, 0, {"min": "min", "maj": "maj", "pow": "pow"}.get(M["end"], "maj"), M["lift"] if len(segs) > 1 else 0)
    if mood == "playful": end_pcs = _chord(key_pc, 0, "add9", M["lift"] if len(segs) > 1 else 0)
    if mood == "warm": end_pcs = _chord(key_pc, 0, "maj7", M["lift"] if len(segs) > 1 else 0)
    voic = _voice_lead(prev_voic, end_pcs)
    for n in voic: tr.note(PAD, t0, ring_ticks, n, 58)
    for n in voic: tr.note(EXTRA, t0, ring_ticks, n + 12 if n < 62 else n, 44)
    tr.note(BASS, t0, ring_ticks, 36 + ((end_pcs[0] - 36) % 12) + (12 if end_pcs[0] % 12 < 4 else 0), 80)
    tr.note(MEL, t0 + 2, ring_ticks, 72 + (end_pcs[0] % 12) % 12 + (0 if end_pcs[0] % 12 < 6 else -12), 74)
    tr.note(ARP, t0 + 2 * STEP, ring_ticks, voic[-1] + 12, 50)
    tr.note(DRUM, t0, STEP, KICK, 66); tr.note(DRUM, t0, TPB, CRASH if mood == "tense" else TRI, 60 if mood != "tense" else 70)
    # --- write the track
    ev = tr.ev + [(t, -2, mido.MetaMessage("set_tempo", tempo=us)) for t, us in tempo_events]
    end_tick = t0 + ring_ticks + int(3 * TPB * 2)
    ev.append((end_tick, 9, mido.Message("control_change", channel=15, control=7, value=100)))
    ev.sort(key=lambda e: (e[0], e[1]))
    last = 0
    for t, _, m in ev:
        trk.append(m.copy(time=t - last)); last = t
    out_mid = out_mid or "music.mid"; mid.save(out_mid)
    info = dict(mood=mood, key=key or M["key"], seed=seed, bars=[s[2] for s in segs], twist=twist, final_chord_at=end_t,
                bpm=[round(240.0 / s[3], 1) for s in segs], length=length, notes=sum(1 for e in tr.ev if e[1] == 2))
    return out_mid, info


def render(mid, wav, rate=44100, gain=0.55):
    if not shutil.which("fluidsynth"): raise RuntimeError("fluidsynth is not installed (apt-get install fluidsynth fluid-soundfont-gm)")
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", str(gain), "-r", str(rate), "-F", wav, SF2, mid], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return wav


def read_wav(path):
    import wave
    with wave.open(path) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return a.reshape(-1, ch), sr


def make(mood, length, out_wav, twist=None, tempo=None, key=None, seed=1, ring=2.2):
    """Compose, render and trim to exactly `length` seconds (stereo float array returned too)."""
    mid, info = compose(mood, length, twist, tempo, key, seed, ring, out_mid=os.path.splitext(out_wav)[0] + ".mid")
    raw = os.path.splitext(out_wav)[0] + ".raw.wav"
    render(mid, raw)
    a, sr = read_wav(raw)
    if a.shape[1] == 1: a = np.repeat(a, 2, axis=1)
    n = int(length * sr)
    a = a[:n] if len(a) >= n else np.vstack([a, np.zeros((n - len(a), 2), dtype=np.float32)])
    fade = int(0.35 * sr); a[-fade:] *= np.linspace(1, 0, fade)[:, None]      # the chord has rung out; this only removes the last whisper
    import wave
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    os.remove(raw)
    return a, sr, info
