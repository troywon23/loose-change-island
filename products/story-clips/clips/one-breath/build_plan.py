#!/usr/bin/env python3
"""Build a clean, House-Rule-compliant plan.json for One Breath from timings.json."""
import json
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
WORKSPACE = REPO_ROOT.parent
ENGINE_CLIP = WORKSPACE / "engine-test" / "engine" / "bounce" / "clips" / "one-breath"


def load_sentences():
    md = REPO_ROOT / "products" / "story-clips" / "stories" / "one-breath-draft-2.md"
    txt = md.read_text(encoding="utf-8")
    sec = txt.split("## Spoken Script")[1].split("---")[0].strip()
    return [l.strip() for l in sec.splitlines() if l.strip()]


def build_beats_meta(lines):
    """Group the 29 spoken sentences into 10 continuous scene beats."""
    groups = [
        ("baseplate", (0, 2)),     # Beat 0: Hook & rule
        ("school_front", (2, 3)),  # Beat 1: Top heroes soar
        ("school_hall", (3, 6)),   # Beat 2: Academy lockers + Maya
        ("park", (6, 9)),          # Beat 3: Sparring failure at 12s
        ("bedroom", (9, 11)),      # Beat 4: Lung training at night
        ("park", (11, 12)),        # Beat 5: Morning laps
        ("school_hall", (12, 13)), # Beat 6: Quietly counting in hallway
        ("school_front", (13, 16)),# Beat 7: Kane attacks outside school, Maya trapped
        ("school_front", (16, 26)),# Beat 8: Sky showdown & knockout
        ("school_front", (26, 29)),# Beat 9: 58 seconds & finale
    ]
    beats = []
    w_offset = 0
    for set_name, (a, b) in groups:
        chunk = lines[a:b]
        text = " ".join(chunk)
        nw = len(text.split())
        sent_word_starts = []
        cur = 0
        for s in chunk:
            sent_word_starts.append(cur)
            cur += len(s.split())
        beats.append({
            "set": set_name,
            "text": text,
            "n_words": nw,
            "g_start": w_offset,
            "sent_starts": sent_word_starts,
        })
        w_offset += nw
    return beats


def main():
    lines = load_sentences()
    timings_path = ENGINE_CLIP / "timings.json"
    timings = json.loads(timings_path.read_text(encoding="utf-8"))
    times = timings["times"]
    meta = build_beats_meta(lines)

    def word_time(beat_idx, w_local):
        g = meta[beat_idx]["g_start"] + min(w_local, meta[beat_idx]["n_words"] - 1)
        t0 = times[meta[beat_idx]["g_start"]][0]
        return times[g][0] - t0

    def beat_dur(beat_idx):
        g0 = meta[beat_idx]["g_start"]
        g1 = meta[beat_idx + 1]["g_start"] if beat_idx + 1 < len(meta) else len(times)
        end_t = times[g1][0] if beat_idx + 1 < len(meta) else timings["duration"]
        return end_t - times[g0][0]

    def split_shots(beat_idx, specs):
        """Ensure every shot stays <= 2.65s by subdividing long spans cleanly on word boundaries."""
        dur = beat_dur(beat_idx)
        nw = meta[beat_idx]["n_words"]

        def w_at_time(target_t):
            best_w, best_d = 0, 999.0
            for w in range(nw):
                dt = abs(word_time(beat_idx, w) - target_t)
                if dt < best_d:
                    best_d, best_w = dt, w
            return best_w

        raw = []
        for sp in specs:
            at_val = sp["at"]
            t_start = 0.0 if at_val == 0 else word_time(beat_idx, int(str(at_val)[1:]))
            raw.append((t_start, sp))

        out = []
        for idx, (t0, sp) in enumerate(raw):
            t1 = raw[idx + 1][0] if idx + 1 < len(raw) else dur
            span = t1 - t0
            out.append(sp)
            if span > 2.65:
                n_sub = int(span // 2.35) + 1
                step = span / n_sub
                prev_w = 0 if sp["at"] == 0 else int(str(sp["at"])[1:])
                alt_size = 0.85 if sp.get("size") in ("medium", 0.7, 0.75) else 0.72
                alt_az = 18 if (sp.get("az", 0) == 0) else 0
                for k in range(1, n_sub):
                    sub_t = t0 + step * k
                    w_idx = w_at_time(sub_t)
                    if w_idx <= prev_w or word_time(beat_idx, w_idx) - word_time(beat_idx, prev_w) < 0.8:
                        continue
                    if t1 - word_time(beat_idx, w_idx) < 0.8:
                        continue
                    prev_w = w_idx
                    sub_sp = dict(sp)
                    sub_sp["at"] = f"w{w_idx}"
                    sub_sp["size"] = alt_size if (k % 2 == 1) else sp.get("size", "medium")
                    sub_sp["az"] = alt_az if (k % 2 == 1) else sp.get("az", 0)
                    out.append(sub_sp)
        return out

    # Helper kept as a no-op so choreography in story.py stays crisp without fidget bobbing.
    def keep_active(beat_idx, shots, do_list, primary_actor):
        return

    # Beat 0 (baseplate, L00-L01, 44w): Hook & rule
    b0_s = meta[0]["sent_starts"]
    b0_do = [
        {"who": "leo", "do": "face", "face": "grin", "at": "w0-0.5"},
        {"who": "leo", "do": "walk", "to": [0, 1.5], "at": 0},
        {"who": "leo", "do": "pose", "pose": "flex_r", "face": "grin", "keep": True, "at": "w8"},
        {"who": "leo", "do": "look", "turn": -10, "nod": 0, "at": "w16"},
        {"who": "leo", "do": "face", "face": "shock", "at": f"w{b0_s[1]}"},
        {"who": "leo", "do": "pose", "pose": "shrug", "face": "teary", "keep": True, "at": f"w{b0_s[1]+7}"},
        {"who": "leo", "do": "look", "turn": 0, "nod": -12, "at": f"w{b0_s[1]+13}"},
    ]
    b0_shots = split_shots(0, [
        {"at": 0, "on": "leo", "size": 0.8, "height": "chest", "az": 0, "move": "hold", "pose_at": "w5"},
        {"at": "w8", "on": "leo", "size": 0.95, "height": "chest", "az": 15, "move": "hold"},
        {"at": f"w{b0_s[1]}", "on": "leo", "size": 0.8, "height": "chest", "az": 0, "move": "hold"},
        {"at": f"w{b0_s[1]+7}", "on": "leo", "size": 1.05, "height": "chest", "az": -15, "move": "hold"},
    ])
    keep_active(0, b0_shots, b0_do, "leo")

    # Beat 1 (school_front, L02, 22w): Pro hero soars, Leo watches
    b1_do = [
        {"who": "hero", "do": "turn", "yaw": 0, "at": 0},
        {"who": "hero2", "do": "turn", "yaw": 0, "at": 0},
        {"who": "hero", "do": "face", "face": "grin", "at": "w0-0.5"},
        {"who": "hero2", "do": "face", "face": "furious", "at": "w0-0.5"},
        {"who": "leo", "do": "face", "face": "worried", "at": "w0-0.5"},
        {"who": "hero", "do": "pose", "pose": "both_arms_up", "face": "grin", "keep": True, "at": "w4"},
        {"who": "leo", "do": "look", "turn": 0, "nod": 18, "at": "w11"},
        {"who": "leo", "do": "pose", "pose": "arms_crossed", "face": "sus", "keep": True, "at": "w15"},
    ]
    b1_shots = split_shots(1, [
        {"at": 0, "on": "hero", "size": 0.66, "height": 7.3, "az": 10, "move": "hold", "pose_at": "w5"},
        {"at": "w10", "on": "leo", "size": 0.85, "height": "chest", "az": 0, "move": "hold"},
    ])
    keep_active(1, b1_shots, b1_do, "leo")

    # Beat 2 (school_hall, L03-L05, 63w): Hero Academy, bullies, sticky note "12s", Maya behind Leo
    b2_s = meta[2]["sent_starts"]
    b2_do = [
        {"who": "bully", "do": "face", "face": "smug", "at": "w0-0.5"},
        {"who": "leo", "do": "face", "face": "worried", "at": "w0-0.5"},
        {"who": "maya", "do": "face", "face": "worried", "at": "w0-0.5"},
        {"who": "bully", "do": "pose", "pose": "flex_r", "face": "grin", "keep": True, "at": "w2"},
        {"who": "bully", "do": "nod", "at": "w9"},
        {"who": "leo", "do": "shock", "at": f"w{b2_s[1]+2}"},
        {"who": "leo", "do": "face", "face": "teary", "at": f"w{b2_s[1]+5}"},
        {"who": "leo", "do": "pose", "pose": "arms_crossed", "face": "teary", "keep": True, "at": f"w{b2_s[1]+10}"},
        {"who": "maya", "do": "walk", "to": [-7.5, 0.5], "at": f"w{b2_s[2]}"},
        {"who": "maya", "do": "turn", "yaw": 0, "at": f"w{b2_s[2]+6}"},
        {"who": "maya", "do": "pose", "pose": "hips", "face": "furious", "keep": True, "at": f"w{b2_s[2]+8}"},
        {"who": "leo", "do": "look", "turn": -12, "nod": -6, "at": f"w{b2_s[2]+16}"},
    ]
    b2_shots = split_shots(2, [
        {"at": 0, "on": "bully", "size": 0.8, "height": "chest", "az": 15, "move": "hold"},
        {"at": f"w{b2_s[1]}", "on": "leo", "size": 0.8, "height": "chest", "az": 0, "move": "hold"},
        {"at": f"w{b2_s[1]+11}", "on": "leo", "size": 0.95, "height": "chest", "az": -12, "move": "hold"},
        {"at": f"w{b2_s[2]}", "on": "maya", "size": 0.8, "height": "chest", "az": 0, "move": "hold", "pose_at": f"w{b2_s[2]+7}"},
        {"at": f"w{b2_s[2]+14}", "on": "leo", "size": 0.85, "height": "chest", "az": 10, "move": "hold"},
    ])
    b2_signs = [
        {"text": "12s", "over": "leo", "show": f"w{b2_s[1]+13}", "hide": f"w{b2_s[2]-1}", "color": "#facc15", "size": 0.8, "sfx": "none"},
    ]
    keep_active(2, b2_shots, b2_do, "leo")

    # Beat 3 (park, L06-L08, 67w): Sparring practice -> hits strong -> gasps out -> knocked down
    b3_s = meta[3]["sent_starts"]
    b3_do = [
        {"who": "leo", "do": "face", "face": "furious", "at": "w0-0.5"},
        {"who": "rival", "do": "face", "face": "smug", "at": "w0-0.5"},
        {"who": "coach", "do": "face", "face": "neutral", "at": "w0-0.5"},
        {"who": "leo", "do": "pose", "pose": "flex_r", "face": "grin", "keep": True, "at": "w4"},
        {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "furious", "keep": True, "at": "w13"},
        {"who": "leo", "do": "face", "face": "shock", "at": f"w{b3_s[1]}"},
        {"who": "leo", "do": "fall_back", "at": f"w{b3_s[1]+7}"},
        {"who": "rival", "do": "pose", "pose": "point", "face": "grin", "keep": True, "at": f"w{b3_s[1]+13}"},
        {"who": "coach", "do": "pose", "pose": "arms_crossed", "face": "worried", "keep": True, "at": f"w{b3_s[2]}"},
        {"who": "coach", "do": "look", "turn": 15, "nod": -10, "at": f"w{b3_s[2]+9}"},
        {"who": "coach", "do": "look", "turn": -15, "nod": -10, "at": f"w{b3_s[2]+15}"},
    ]
    b3_shots = split_shots(3, [
        {"at": 0, "on": "leo", "size": 0.8, "height": "chest", "az": 0, "world_az": True, "move": "hold"},
        {"at": f"w{b3_s[1]}", "on": "leo", "size": 0.65, "height": "chest", "az": 10, "world_az": True, "move": "hold"},
        {"at": f"w{b3_s[1]+12}", "on": "rival", "size": 0.82, "height": "chest", "az": -10, "world_az": True, "move": "hold"},
        {"at": f"w{b3_s[2]}", "on": "coach", "size": 0.82, "height": "chest", "az": 0, "world_az": True, "move": "hold"},
    ])
    keep_active(3, b3_shots, b3_do, "leo")

    # Beat 4 (bedroom, L09-L10, 42w): Night breath training
    b4_s = meta[4]["sent_starts"]
    b4_do = [
        {"who": "leo", "do": "face", "face": "furious", "at": "w0-0.5"},
        {"who": "leo", "do": "walk", "to": [0.5, 1.5], "at": 0},
        {"who": "leo", "do": "pose", "pose": "arms_crossed", "face": "sus", "keep": True, "at": "w11"},
        {"who": "leo", "do": "look", "turn": 0, "nod": -12, "at": f"w{b4_s[1]+4}"},
        {"who": "leo", "do": "pose", "pose": "hips", "face": "furious", "keep": True, "at": f"w{b4_s[1]+11}"},
        {"who": "leo", "do": "nod", "at": f"w{b4_s[1]+18}"},
    ]
    b4_shots = split_shots(4, [
        {"at": 0, "on": "leo", "size": 0.8, "height": "chest", "az": 0, "move": "hold"},
        {"at": f"w{b4_s[1]}", "on": "leo", "size": 0.80, "height": "chest", "az": 12, "move": "hold"},
    ])
    b4_signs = [
        {"text": "60s", "over": "leo", "show": f"w{b4_s[1]+14}", "z": 6.0, "color": "#38bdf8", "size": 0.72, "sfx": "none"},
    ]
    keep_active(4, b4_shots, b4_do, "leo")

    # Beat 5 (park, L11, 26w): Morning laps running toward waiting camera
    b5_do = [
        {"who": "leo", "do": "face", "face": "furious", "at": "w0-0.5"},
        {"who": "leo", "do": "run", "to": [1.5, 2.5], "at": 0},
        {"who": "leo", "do": "turn", "yaw": 0, "at": "w11"},
        {"who": "leo", "do": "look", "turn": 0, "nod": 0, "at": "w13"},
        {"who": "leo", "do": "pose", "pose": "flex_r", "face": "grin", "keep": True, "at": "w18"},
    ]
    b5_shots = split_shots(5, [
        {"at": 0, "on": "leo", "size": 0.78, "height": "chest", "az": 0, "move": "hold", "pose_at": "w10"},
        {"at": "w12", "on": "leo", "size": 0.95, "height": "chest", "az": 0, "move": "hold"},
    ])
    keep_active(5, b5_shots, b5_do, "leo")

    # Beat 6 (school_hall, L12, 14w): Skinny kid counting silently
    b6_do = [
        {"who": "leo", "do": "face", "face": "sus", "at": "w0-0.5"},
        {"who": "leo", "do": "pose", "pose": "arms_crossed", "face": "sus", "keep": True, "at": "w2"},
        {"who": "leo", "do": "nod", "at": "w9"},
    ]
    b6_shots = split_shots(6, [
        {"at": 0, "on": "leo", "size": 0.9, "height": "chest", "az": 0, "move": "hold"},
    ])
    keep_active(6, b6_shots, b6_do, "leo")

    # Beat 7 (school_front, L13-L15, 73w): Kane attacks, knocks heroes down, Maya trapped behind gate
    b7_s = meta[7]["sent_starts"]
    b7_do = [
        {"who": "hero", "do": "turn", "yaw": 0, "at": 0},
        {"who": "hero2", "do": "turn", "yaw": 0, "at": 0},
        {"who": "hero3", "do": "turn", "yaw": 0, "at": 0},
        {"who": "kane", "do": "face", "face": "evil", "at": "w0-0.5"},
        {"who": "hero", "do": "face", "face": "furious", "at": "w0-0.5"},
        {"who": "hero2", "do": "face", "face": "furious", "at": "w0-0.5"},
        {"who": "hero3", "do": "face", "face": "furious", "at": "w0-0.5"},
        {"who": "maya", "do": "face", "face": "terror", "at": "w0-0.5"},
        {"who": "kane", "do": "pose", "pose": "both_arms_up", "face": "evil", "keep": True, "at": "w4"},
        {"who": "hero", "do": "fly", "h": 5.0, "dur": 0.4, "at": f"w{b7_s[1]}"},
        {"who": "kane", "do": "wave", "side": "r", "face": "evil", "at": f"w{b7_s[1]+3}"},
        {"who": "hero", "do": "fall_back", "at": f"w{b7_s[1]+10}"},
        {"who": "hero2", "do": "fall_back", "at": f"w{b7_s[1]+11}"},
        {"who": "hero3", "do": "fall_back", "at": f"w{b7_s[1]+12}"},
        {"who": "kane", "do": "pose", "pose": "arms_crossed", "face": "smug", "keep": True, "at": f"w{b7_s[2]}"},
        {"who": "maya", "do": "pose", "pose": "shrug", "face": "terror", "keep": True, "at": f"w{b7_s[2]+10}"},
    ]
    b7_shots = split_shots(7, [
        {"at": 0, "on": "kane", "size": 0.72, "height": 7.5, "az": 8, "world_az": True, "move": "hold"},
        {"at": f"w{b7_s[1]}", "on": "hero", "size": 0.68, "height": 2.4, "az": 8, "world_az": True, "move": "hold"},
        {"at": f"w{b7_s[1]+14}", "on": "kane", "size": 0.72, "height": 7.5, "az": -8, "world_az": True, "move": "hold"},
        {"at": f"w{b7_s[2]}", "on": "kane", "size": 0.78, "height": 7.5, "az": 0, "world_az": True, "move": "hold"},
        {"at": f"w{b7_s[2]+10}", "on": "maya", "size": 0.85, "height": "chest", "az": 0, "world_az": True, "move": "hold"},
    ])
    keep_active(7, b7_shots, b7_do, "kane")

    # Beat 8 (school_front, L16-L25, 224w): Leo steps out, sky showdown, 13s fake fall, KO!
    b8_s = meta[8]["sent_starts"]
    b8_do = [
        {"who": "leo", "do": "face", "face": "furious", "at": "w0-0.5"},
        {"who": "kane", "do": "face", "face": "smug", "at": "w0-0.5"},
        # L16: Leo walks forward toward camera (+y), always facing forward
        {"who": "leo", "do": "walk", "to": [-1.0, 0.5], "at": 0},
        {"who": "leo", "do": "turn", "yaw": 0, "at": "w5"},
        # L17-L18: Kane laughs
        {"who": "kane", "do": "pose", "pose": "hips", "face": "grin", "keep": True, "at": f"w{b8_s[1]}"},
        {"who": "kane", "do": "point", "xy": [-1.0, 2.5], "face": "grin", "at": f"w{b8_s[2]}"},
        {"who": "kane", "do": "turn", "yaw": 0, "at": f"w{b8_s[2]+10}"},
        # L19: Kane floats to 5.0 studs, crosses arms
        {"who": "kane", "do": "fly", "h": 5.0, "dur": 0.6, "at": f"w{b8_s[3]}"},
        {"who": "kane", "do": "pose", "pose": "arms_crossed", "face": "evil", "keep": True, "at": f"w{b8_s[3]+8}"},
        {"who": "leo", "do": "look", "turn": 0, "nod": 18, "at": f"w{b8_s[3]+20}"},
        # L20: Leo fills lungs and rockets up to 5.0 studs
        {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "furious", "keep": True, "at": f"w{b8_s[4]}"},
        {"who": "leo", "do": "fly", "h": 5.0, "dur": 0.5, "at": f"w{b8_s[4]+10}"},
        # L21: Kane shocked -> glides backwards facing camera counting 10, 11, 12
        {"who": "kane", "do": "shock", "at": f"w{b8_s[5]}"},
        {"who": "kane", "do": "backwards", "dist": 3.0, "dur": 1.0, "at": f"w{b8_s[5]+6}"},
        {"who": "kane", "do": "pose", "pose": "arms_crossed", "face": "smug", "keep": True, "at": f"w{b8_s[5]+13}"},
        # L22: At 13s Leo fakes gasping out & plummets to 1.5 studs
        {"who": "leo", "do": "pose", "pose": "shrug", "face": "terror", "keep": True, "at": f"w{b8_s[6]}"},
        {"who": "leo", "do": "fly", "h": 1.5, "dur": 0.65, "at": f"w{b8_s[6]+8}"},
        # L23: Kane dives straight down grinning
        {"who": "kane", "do": "fly", "h": 1.8, "dur": 0.55, "at": f"w{b8_s[7]}"},
        {"who": "kane", "do": "pose", "pose": "hips", "face": "grin", "keep": True, "at": f"w{b8_s[7]+12}"},
        # L24: Leo opens eyes mid-air (h=1.5->1.8), surges with super-strength strike (face stays furious!)
        {"who": "leo", "do": "face", "face": "furious", "at": f"w{b8_s[8]}"},
        {"who": "leo", "do": "pose", "pose": "hips", "face": "furious", "keep": True, "at": f"w{b8_s[8]+2}"},
        {"who": "leo", "do": "fly", "h": 1.8, "dur": 0.35, "at": f"w{b8_s[8]+6}"},
        {"who": "leo", "do": "pose", "pose": "both_arms_up", "face": "furious", "keep": True, "at": f"w{b8_s[8]+10}"},
        {"who": "leo", "do": "face", "face": "furious", "at": f"w{b8_s[8]+15}"},
        # L25: Kane shocked -> crashes to concrete out cold
        {"who": "kane", "do": "face", "face": "shock", "at": f"w{b8_s[9]}"},
        {"who": "kane", "do": "land", "dur": 0.25, "at": f"w{b8_s[9]}"},
        {"who": "kane", "do": "fall_back", "at": f"w{b8_s[9]+2}"},
    ]
    b8_shots = split_shots(8, [
        {"at": 0, "on": "leo", "size": 0.78, "height": "chest", "az": 0, "move": "hold", "pose_at": "w5"},
        {"at": f"w{b8_s[1]}", "on": "kane", "size": 0.82, "height": "chest", "az": 0, "move": "hold"},
        {"at": f"w{b8_s[3]}", "on": "kane", "size": 0.68, "height": 7.8, "az": 10, "move": "hold", "pose_at": f"w{b8_s[3]+12}"},
        {"at": f"w{b8_s[3]+18}", "on": "leo", "size": 0.85, "height": "chest", "az": 0, "move": "hold"},
        {"at": f"w{b8_s[4]}", "on": "leo", "size": 0.72, "height": "chest", "az": -10, "move": "hold"},
        {"at": f"w{b8_s[4]+10}", "on": "leo", "size": 0.66, "height": 7.8, "az": -8, "move": "hold", "pose_at": f"w{b8_s[4]+16}"},
        {"at": f"w{b8_s[5]}", "on": "kane", "size": 0.66, "height": 7.8, "az": 8, "move": "hold", "pose_at": f"w{b8_s[5]+14}"},
        {"at": f"w{b8_s[6]}", "on": "leo", "size": 0.68, "height": 7.5, "az": 0, "move": "hold"},
        {"at": f"w{b8_s[6]+8}", "on": "leo", "size": 0.72, "height": 4.5, "az": 0, "move": "hold", "pose_at": f"w{b8_s[6]+16}"},
        {"at": f"w{b8_s[7]}", "on": "kane", "size": 0.72, "height": 4.5, "az": 10, "move": "hold", "pose_at": f"w{b8_s[7]+12}"},
        {"at": f"w{b8_s[8]}", "on": "leo", "size": 0.74, "height": 4.8, "az": 0, "move": "hold", "pose_at": f"w{b8_s[8]+15}"},
        {"at": f"w{b8_s[9]}", "on": "kane", "size": 0.56, "height": 2.8, "az": 8, "move": "hold"},
        {"at": f"w{b8_s[9]+8}", "on": "leo", "size": 0.82, "height": "chest", "az": -10, "move": "hold"},
    ])
    keep_active(8, b8_shots, b8_do, "leo")

    # Beat 9 (school_front, L26-L28, 52w): Touch down beside Maya, check watch, 58s ding!, finale
    b9_s = meta[9]["sent_starts"]
    b9_do = [
        {"who": "leo", "do": "face", "face": "happy", "at": "w0-0.5"},
        {"who": "maya", "do": "face", "face": "happy", "at": "w0-0.5"},
        {"who": "leo", "do": "land", "dur": 0.4, "at": "w2"},
        {"who": "leo", "do": "walk", "to": [4.0, 1.5], "at": "w5"},
        {"who": "leo", "do": "turn", "yaw": 0, "at": "w8"},
        {"who": "leo", "do": "look", "turn": 0, "nod": -12, "at": "w14"},
        {"who": "maya", "do": "pose", "pose": "both_arms_up", "face": "grin", "keep": True, "at": "w10"},
        {"who": "leo", "do": "pose", "pose": "flex_r", "face": "grin", "keep": True, "at": f"w{b9_s[1]}"},
        {"who": "leo", "do": "nod", "at": f"w{b9_s[2]+6}"},
        {"who": "leo", "do": "face", "face": "grin", "at": f"w{b9_s[2]+15}"},
    ]
    b9_shots = split_shots(9, [
        {"at": 0, "on": "leo", "size": 0.76, "height": "chest", "az": 0, "move": "hold", "pose_at": "w9"},
        {"at": "w10", "on": "maya", "size": 0.82, "height": "chest", "az": 0, "move": "hold"},
        {"at": f"w{b9_s[1]}", "on": "leo", "size": 0.80, "height": "chest", "az": 0, "move": "hold"},
        {"at": f"w{b9_s[2]+10}", "on": "leo", "size": 0.92, "height": "chest", "az": 0, "move": "hold"},
    ])
    b9_signs = [
        {"text": "58s", "over": "leo", "show": f"w{b9_s[1]+1}", "z": 6.0, "color": "#22c55e", "size": 0.78},
    ]
    keep_active(9, b9_shots, b9_do, "leo")

    plan = {
        "cast": {
            "leo": "jax",
            "maya": "nora",
            "kane": "kane",
            "hero": "kai",
            "hero2": "ben",
            "hero3": "remy",
            "rival": "milo",
            "coach": "teacher",
            "bully": "red",
        },
        "beats": [
            {"text": meta[0]["text"], "set": "baseplate", "place": {"leo": [0, -2.5, 0]}, "do": b0_do, "shots": b0_shots, "life": [0, 0]},
            {"text": meta[1]["text"], "set": "school_front", "place": {"hero": [-12.0, -20.0, -40], "hero2": [12.0, -20.0, 38], "leo": [-3.0, 0.5, 0]}, "do": b1_do, "shots": b1_shots, "life": [0, 0]},
            {"text": meta[2]["text"], "set": "school_hall", "place": {"bully": [3.5, -2.5, 0], "leo": [-1.5, 0.0, 0], "maya": [-8.0, -4.5, -28]}, "do": b2_do, "shots": b2_shots, "signs": b2_signs, "life": [0, 0], "not_shown": {"hands": "shown via backpack-blocking posture instead of give"}},
            {"text": meta[3]["text"], "set": "park", "place": {"leo": [-1.5, 11.0, -35], "rival": [2.2, 8.6, 32], "coach": [4.2, 13.5, 15]}, "do": b3_do, "shots": b3_shots, "life": [0, 0], "not_shown": {"bleachers": "park grass sparring area stands in"}},
            {"text": meta[4]["text"], "set": "bedroom", "place": {"leo": [0.5, -2.0, 0]}, "do": b4_do, "shots": b4_shots, "signs": b4_signs, "life": [0, 0]},
            {"text": meta[5]["text"], "set": "park", "place": {"leo": [-3.0, -4.0, -28]}, "do": b5_do, "shots": b5_shots, "life": [0, 0]},
            {"text": meta[6]["text"], "set": "school_hall", "place": {"leo": [-3.3, 0, 0]}, "do": b6_do, "shots": b6_shots, "life": [0, 0]},
            {"text": meta[7]["text"], "set": "school_front", "place": {"kane": [4.5, -2.0, 0], "hero": [-5.5, -2.5, -32], "hero2": [-0.5, -2.5, -12], "hero3": [10.5, -2.5, 32], "maya": [17.0, 2.5, 0]}, "do": b7_do, "shots": b7_shots, "life": [0, 0], "not_shown": {"bus": "Maya hides at the school_front edge", "gate": "school_front entrance serves as gate"}},
            {"text": meta[8]["text"], "set": "school_front", "place": {"leo": [-1.5, -3.5, 0], "kane": [4.5, -4.5, 38]}, "do": b8_do, "shots": b8_shots, "life": [0, 0], "not_shown": {"camera": "dialogue action, no held camera prop", "hands": "combat strike, not a give", "crowd": "focus kept on Leo and Kane"}},
            {"text": meta[9]["text"], "set": "school_front", "place": {"leo": [4.0, 0.0, 0], "maya": [-1.0, 1.0, 0]}, "do": b9_do, "shots": b9_shots, "signs": b9_signs, "life": [0, 0]},
        ],
    }

    for dst in (HERE, ENGINE_CLIP):
        dst.mkdir(parents=True, exist_ok=True)
        (dst / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    if (HERE / "story.py").exists():
        shutil.copy2(HERE / "story.py", ENGINE_CLIP / "story.py")
    shutil.copy2(ENGINE_CLIP / "script.txt", HERE / "script.txt")
    shutil.copy2(ENGINE_CLIP / "timings.json", HERE / "timings.json")
    print("WROTE plan.json with", len(plan["beats"]), "beats")


if __name__ == "__main__":
    main()
