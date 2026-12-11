"""Review sheets from per-beat stills (frames numbered from 1 inside each beat folder). PRIVATE output (shows the clip).
  <prefix>-NN.jpg         for every shot its first frame, the 4th, the middle and the last, in story order
  <prefix>-cuts-NN.jpg    every cut inside a beat as a pair: last frame before, first frame after
  <prefix>-starts-NN.jpg  frames 1, 2, 3 and 6 of every beat
Run: python -I review_sheets.py <plan.json> <timings.json> <stills folder pattern with {n}> <out prefix> <ffmpeg> [beat,beat,...]"""
import json, os, runpy, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sheets(ffmpeg, tiles, prefix, name):
    made = []
    for k in range(0, len(tiles), 96):
        stem = "%s%s-%02d" % (prefix, ("-" + name) if name else "", k // 96 + 1)
        with open(stem + ".txt", "w", encoding="utf-8") as f:
            for t in tiles[k:k + 96]:
                f.write("file '%s'\n" % t)
        subprocess.run([os.path.abspath(ffmpeg), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                        "-i", stem + ".txt", "-vf", "scale=135:240,tile=12x8:padding=3:margin=3:color=white",
                        "-frames:v", "1", "-q:v", "3", stem + ".jpg"], check=True)
        os.remove(stem + ".txt")
        made.append(os.path.basename(stem) + ".jpg")
    return made


def main(plan_path, timings_path, pattern, prefix, ffmpeg, only=None):
    only = {int(x) for x in only.split(",")} if only else None
    plan = json.load(open(plan_path, encoding="utf-8"))
    tm = json.load(open(timings_path, encoding="utf-8"))
    beats = runpy.run_path(os.path.join(HERE, "shot_lists.py"))["build"](plan, tm["times"])
    total = round(tm["duration"] * 24)
    tiles, index, cuts, cut_index, starts = [], [], [], [], []
    for e in beats:
        if only and e["beat"] not in only:
            continue
        last = e["last"] or total
        folder = os.path.abspath(pattern.format(n=e["beat"])).replace("\\", "/")
        have = len([f for f in os.listdir(folder) if f.endswith(".png")]) if os.path.isdir(folder) else 0
        if have != last - e["first"] + 1:
            print("beat %d: %d stills, expected %d" % (e["beat"], have, last - e["first"] + 1))
        path = lambda f: "%s/%04d.png" % (folder, min(max(f - e["first"] + 1, 1), have))
        for s in e["shots"]:
            z = s["last"] or last
            a = s["first"]
            tiles += [path(f) for f in (a, min(a + 3, z), (a + z) // 2, z)]
            index.append("E%d.%d" % (e["beat"], s["shot"]))
        for a, b in zip(e["shots"], e["shots"][1:]):
            cuts += [path(b["first"] - 1), path(b["first"])]
            cut_index.append("E%d %d>%d" % (e["beat"], a["shot"], b["shot"]))
        starts += [path(min(e["first"] + j, last)) for j in (0, 1, 2, 5)]
    for n, name in enumerate(sheets(ffmpeg, tiles, prefix, "")):
        print(name, "| 3 shots a row:", "; ".join("row %d: %s" % (r + 1, ", ".join(index[n * 24 + r * 3:n * 24 + r * 3 + 3])) for r in range(8) if index[n * 24 + r * 3:n * 24 + r * 3 + 3]))
    for n, name in enumerate(sheets(ffmpeg, cuts, prefix, "cuts")):
        print(name, "| 6 pairs a row:", "; ".join("row %d: %s" % (r + 1, ", ".join(cut_index[n * 48 + r * 6:n * 48 + r * 6 + 6])) for r in range(8) if cut_index[n * 48 + r * 6:n * 48 + r * 6 + 6]))
    for name in sheets(ffmpeg, starts, prefix, "starts"):
        print(name, "| frames 1, 2, 3, 6 of each beat, 3 beats a row, from E0")


if __name__ == "__main__":
    main(*sys.argv[1:7])
