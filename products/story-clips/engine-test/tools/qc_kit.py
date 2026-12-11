"""Viewer-check kit for a whole preview: sheets and a sound table for independent checkers. No story text in this file,
but the sheets show the clip, so the output folder is as private as the clip.
Run:  python -I qc_kit.py <clip folder> <plan.json> <out folder> <ffmpeg.exe>
Per quarter of the clip's running time (q1..q4):
  seq-qK-NN.jpg     every 6th frame in order, 6 x 5 tiles
  starts-qK-NN.jpg  the first 12 frames of every SHOT, one shot per row, 6 rows (a shot starts at a cut; a beat's first
                    shot is also where the engine restarts everything)
  cuts-qK-NN.jpg    each cut as two tiles (last frame before, first frame after); two cuts per row, 4 rows
  index-qK.json     which frame is in which tile
For the whole clip:
  phone-NN.jpg      the middle frame of every shot, small, with the phone app's button and title zones shaded red
  sound.json        every audible sound event with its frame and beat, and the visible cause found for it
"""
import json, os, runpy, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

FPS, STEP = 24, 6
HERE = os.path.dirname(os.path.abspath(__file__))


def sheet(ffmpeg, frames, nums, cols, rows, w, h, dest, extra=""):
    lst = dest + ".txt"
    with open(lst, "w", encoding="utf-8") as f:
        for n in nums:
            f.write("file '%s/%04d.png'\n" % (frames.replace("\\", "/"), n))
    vf = "scale=%d:%d%s,tile=%dx%d:padding=4:margin=4:color=white" % (w, h, extra, cols, rows)
    r = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                        "-vf", vf, "-frames:v", "1", "-q:v", "3", dest], capture_output=True, text=True)
    os.remove(lst)
    if r.returncode or not os.path.exists(dest):
        raise SystemExit("ffmpeg failed for %s: %s" % (dest, r.stderr[-300:]))


def chunks(xs, n):
    return [xs[i:i + n] for i in range(0, len(xs), n)]


def edge_db(ffmpeg, video, ss, dur):            # level of a short piece of the sound track, dB below full scale
    r = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", "%.3f" % ss, "-t", "%.3f" % dur, "-i", video,
                        "-vn", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True)
    v = struct.unpack("<%dh" % (len(r.stdout) // 2), r.stdout[:len(r.stdout) // 2 * 2])
    if not v:
        return None
    rms = (sum(x * x for x in v) / len(v)) ** 0.5
    return round(20 * __import__("math").log10(max(rms, 1) / 32768), 1)


def main(clip, plan_path, out, ffmpeg):
    clip, plan_path, out, ffmpeg = (os.path.abspath(x) for x in (clip, plan_path, out, ffmpeg))   # the frame lists need whole paths
    os.makedirs(out, exist_ok=True)
    frames = os.path.join(clip, "frames")
    plan = json.load(open(plan_path, encoding="utf-8"))
    tm = json.load(open(os.path.join(clip, "timings.json"), encoding="utf-8"))
    total = len([f for f in os.listdir(frames) if f.endswith(".png")])
    beats = runpy.run_path(os.path.join(HERE, "shot_lists.py"))["build"](plan, tm["times"])
    for e in beats:
        e["last"] = e["last"] or total
        for s in e["shots"]:
            if s["last"] is None:
                s["last"] = e["last"]; s["mid"] = (s["first"] + s["last"]) // 2
    assert beats[-1]["last"] == total, (beats[-1]["last"], total)
    jobs = []
    shots = [(e["beat"], s) for e in beats for s in e["shots"]]
    cuts = [{"before": shots[k - 1][1]["last"], "after": s["first"], "into_beat": b,
             "kind": "to a new scene" if s["shot"] == 1 else "inside a scene"} for k, (b, s) in enumerate(shots) if k]
    for q in range(4):
        a, z = q * total // 4 + 1, (q + 1) * total // 4
        mine_shots = [(b, s) for b, s in shots if a <= s["first"] <= z]
        idx = {"quarter": q + 1, "frames": [a, z],
               "seconds": [round((a - 1) / FPS, 1), round(z / FPS, 1)], "seq": [], "starts": [], "cuts": []}
        for k, c in enumerate(chunks(list(range(a, z + 1, STEP)), 30)):
            name = "seq-q%d-%02d.jpg" % (q + 1, k + 1)
            jobs.append((c, 6, 5, 180, 320, name, ""))
            idx["seq"].append({"sheet": name, "tiles_left_to_right_top_to_bottom": c})
        for k, c in enumerate(chunks(mine_shots, 6)):
            name = "starts-q%d-%02d.jpg" % (q + 1, k + 1)
            rows = [[min(s["first"] + j, s["last"]) for j in range(12)] for _, s in c]
            jobs.append(([n for r in rows for n in r], 12, 6, 132, 234, name, ""))
            idx["starts"].append({"sheet": name, "rows_top_to_bottom": [{"frames": [s["first"], min(s["first"] + 11, s["last"])],
                                                                         "shot_length_frames": s["last"] - s["first"] + 1,
                                                                         "starts_a_new_scene": s["shot"] == 1} for _, s in c]})
        mine = [c for c in cuts if a <= c["after"] <= z]
        for k, c in enumerate(chunks(mine, 8)):
            name = "cuts-q%d-%02d.jpg" % (q + 1, k + 1)
            jobs.append(([n for x in c for n in (x["before"], x["after"])], 4, 4, 216, 384, name, ""))
            idx["cuts"].append({"sheet": name, "note": "each row holds two cuts: tiles 1-2 are one cut, tiles 3-4 the next",
                                "cuts_in_order": c})
        json.dump(idx, open(os.path.join(out, "index-q%d.json" % (q + 1)), "w", encoding="utf-8"), indent=1)
    zones = (",drawbox=x=0:y=0:w=216:h=31:color=red@0.35:t=fill,drawbox=x=0:y=300:w=216:h=84:color=red@0.35:t=fill"
             ",drawbox=x=184:y=154:w=32:h=146:color=red@0.35:t=fill")
    ph = {"note": "red = roughly where a phone video app puts its top bar (top 8%), title and channel (bottom 22%) and "
                  "buttons (right 15%, 40-78% down); approximate", "sheets": []}
    for k, c in enumerate(chunks(shots, 14)):
        name = "phone-%02d.jpg" % (k + 1)
        jobs.append(([s["mid"] for _, s in c], 7, 2, 216, 384, name, zones))
        ph["sheets"].append({"sheet": name, "tiles_left_to_right_top_to_bottom": [{"beat": b, "shot": s["shot"], "frame": s["mid"]} for b, s in c]})
    json.dump(ph, open(os.path.join(out, "index-phone.json"), "w", encoding="utf-8"), indent=1)
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda j: sheet(ffmpeg, frames, j[0], j[1], j[2], j[3], j[4], os.path.join(out, j[5]), j[6]), jobs))

    # ---- sound: every audible event, where it lands, and what on screen explains it
    starts = [(e["first"] - 1) / FPS for e in beats]
    ev = [e for e in json.load(open(os.path.join(clip, "sfx.json"))) if e[1] != "none"]
    rows, counts = [], {}
    for t, name, gain in [e[:3] for e in ev]:
        i = max(k for k, s in enumerate(starts) if s <= t + 0.06)      # a scene-change sound lands a frame before the cut
        b, pb = plan["beats"][i], plan["beats"][i - 1] if i else None
        kind = "footstep" if name.startswith("step_") else name
        counts[kind] = counts.get(kind, 0) + 1
        if kind == "footstep":
            who = [d["who"] for d in b["do"] if d.get("do") in ("walk", "give", "turn")]
            cause = ("walking or stepping: " + ", ".join(sorted(set(who)))) if who else None
        elif kind == "whoosh":
            cause = ("the place changes: %s -> %s" % (pb["set"], b["set"])) if pb and pb["set"] != b["set"] and abs(t - starts[i]) < 0.3 else None
        elif kind == "ding":
            s = [x["text"] for x in b.get("signs", []) if x.get("sfx", "ding") != "none"]
            cause = ("a number appears: " + ", ".join(s)) if s else None
        else:
            cause = None
        rows.append({"second": round(t, 2), "frame": int(t * FPS) + 1, "beat": i, "sound": name, "gain": gain,
                     "visible_cause": cause or "NONE FOUND"})
    video = os.path.join(clip, "out.mp4")
    secs = total / FPS
    doc = {"audible_events": len(rows), "by_kind": counts, "without_a_visible_cause": sum(1 for r in rows if r["visible_cause"] == "NONE FOUND"),
           "narration": {"first_word_seconds": tm["times"][0], "last_word_seconds": tm["times"][-1], "picture_seconds": round(secs, 3),
                         "level_db_first_30ms": edge_db(ffmpeg, video, 0, 0.03), "level_db_30_to_200ms": edge_db(ffmpeg, video, 0.03, 0.17),
                         "level_db_last_200_to_50ms": edge_db(ffmpeg, video, secs - 0.2, 0.15), "level_db_last_50ms": edge_db(ffmpeg, video, secs - 0.05, 0.05)},
           "events": rows}
    json.dump(doc, open(os.path.join(out, "sound.json"), "w", encoding="utf-8"), indent=1)
    print("sheets:", len(jobs), "| cuts:", len(cuts), "| shots:", len(shots), "| sound:", doc["audible_events"], counts,
          "| without a visible cause:", doc["without_a_visible_cause"])
    print("narration edges:", doc["narration"])


if __name__ == "__main__":
    main(*sys.argv[1:5])
