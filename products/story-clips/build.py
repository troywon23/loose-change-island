#!/usr/bin/env python3
"""One command to build an episode. Owner: integration. The contract is STUDIO_SPEC.md section 6.6.

    python3 build.py episodes/<id>.json                 everything -> out/<id>.mp4, then the quality checks
    python3 build.py --validate   episodes/<id>.json    check the episode file only (no audio, no rendering)
    python3 build.py --storyboard episodes/<id>.json    one still per shot on numbered contact sheets, no audio needed
    python3 build.py --draft      episodes/<id>.json    half resolution, fast -> out/<id>.draft.mp4
    options: --force (ignore what is already built)  --workers N  --no-qa

SKELETON written by the studio architect on 2026-12-10. What works today: --validate, and the planning step of
the others. The remaining steps are the exact command lines of the spec; each one stops with the name of its owner
until that module is built. Integration owns this file from here and may rewrite it, as long as the four commands
above keep their meaning. The old one-file pipeline is in legacy/build.py.
"""
import json, os, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from studio import episode as E          # noqa: E402
from studio import FPS, OUT, build_dir   # noqa: E402

BUDGET_S = {"full": 25 * 60, "draft": 8 * 60, "storyboard": 2 * 60}     # STUDIO_SPEC.md section 8


class Stop(Exception):
    pass


def run(step, owner, cmd, must_write=(), quiet=False, tag=""):
    """Run one module exactly as the spec writes its command line; stop with the owner's name if it fails or did not write its files."""
    t = time.time()
    shown = " ".join(os.path.relpath(c, HERE) if c.startswith(HERE + os.sep) else c for c in cmd)
    print("%s== %s: %s" % (tag, step, shown), flush=True)
    r = subprocess.run(cmd, cwd=HERE)
    if r.returncode != 0: raise Stop("step '%s' failed (exit %d). Owner: %s." % (step, r.returncode, owner))
    missing = [os.path.relpath(f, HERE) for f in must_write if not os.path.exists(f)]
    if missing: raise Stop("step '%s' ran but did not write %s. It is probably not built yet. Owner: %s." % (step, ", ".join(missing), owner))
    dt = round(time.time() - t, 1)
    print("%s   %s done in %.1f s" % (tag, step, dt), flush=True)
    return dt


def main(argv):
    flags = [a for a in argv if a.startswith("--")]; args = [a for a in argv if not a.startswith("--")]
    opts = {"--validate", "--storyboard", "--draft", "--force", "--no-qa", "--workers"}
    workers = "4"
    if "--workers" in argv: workers = argv[argv.index("--workers") + 1]; args = [a for a in args if a != workers]
    if len(args) != 1 or any(f not in opts for f in flags):
        print(__doc__); return 2
    path = args[0]; mode = "storyboard" if "--storyboard" in flags else "draft" if "--draft" in flags else "full"
    if "--validate" in flags: return E.main(["validate", path])

    t_start = time.time(); times = {}; qa_failed = False
    try:
        ep = E.load(path)
    except E.EpisodeError:
        return E.main(["validate", path])                       # prints every error with its shot and field
    eid = ep["id"]; B = build_dir(eid); os.makedirs(OUT, exist_ok=True)
    py, node = sys.executable, "node"
    render_js = os.path.join(HERE, "studio", "render", "render.js")
    force = ["--force"] if "--force" in flags else []
    try:
        if mode == "storyboard":
            real = os.path.exists(os.path.join(B, "words.json"))
            try: pl, plan_path = E.make_plan(path, dry=not real)
            except E.EpisodeError as e:
                if not real: raise
                print("the voice timing in build/%s/ is out of date (%s): using estimated timing" % (eid, str(e).split("\n")[0])); pl, plan_path = E.make_plan(path, dry=True)
            sb = os.path.join(B, "storyboard"); stills = os.path.join(sb, "stills")
            if not os.path.exists(render_js): raise Stop("the renderer is not built yet (studio/render/render.js). Owner: render track. The plan is ready: %s" % os.path.relpath(plan_path, HERE))
            times["stills"] = run("stills", "render track", [node, render_js, "--plan", plan_path, "--stills", stills])
            times["sheets"] = run("sheets", "integration", [py, "-m", "studio.qa", "sheets", "--plan", plan_path, "--stills", stills, "--out", sb], [os.path.join(sb, "sheet-01.png")])
            print("storyboard: %s/sheet-NN.png (%d shots, timing: %s). LOOK at every sheet." % (os.path.relpath(sb, HERE), len(pl["shots"]), pl["timing"]))
        else:
            plan_path = os.path.join(B, "plan.json"); final = os.path.join(OUT, eid + (".draft.mp4" if mode == "draft" else ".mp4"))
            video = os.path.join(B, "video.draft.mp4" if mode == "draft" else "video.mp4")
            times["voice"] = run("voice", "voice track", [py, "-m", "studio.voice", path] + force, [os.path.join(B, f) for f in ("narration.wav", "sentences.json", "words.json")])
            t = time.time(); pl, plan_path = E.make_plan(path); times["plan"] = round(time.time() - t, 1)
            for w in pl["warnings"]: print(w)
            # music, sound effects and mix need only plan.json: they run in a thread while the renderer draws (spec 6.0)
            audio = {}
            def audio_chain():
                try:
                    audio["music"] = run("music", "music track", [py, "-m", "studio.music", plan_path] + force, [os.path.join(B, "music.wav")], tag="[audio] ")
                    audio["sfx"] = run("sfx", "music track", [py, "-m", "studio.sfx", plan_path] + force, [os.path.join(B, "sfx.wav")], tag="[audio] ")
                    audio["mix"] = run("mix", "music track", [py, "-m", "studio.mix", plan_path] + force, [os.path.join(B, "mix.wav"), os.path.join(B, "mix.json")], tag="[audio] ")
                except Stop as e: audio["error"] = e
            th = threading.Thread(target=audio_chain); th.start()
            if not os.path.exists(render_js): raise Stop("the renderer is not built yet (studio/render/render.js). Owner: render track.")
            times["render"] = run("render", "render track", [node, render_js, "--plan", plan_path, "--out", video, "--workers", workers] + (["--scale", "0.5", "--step", "2"] if mode == "draft" else []) + force, [video])
            th.join()
            if "error" in audio: raise audio["error"]
            times.update(audio)
            times["mux"] = run("mux", "integration", ["ffmpeg", "-y", "-v", "error", "-i", video, "-i", os.path.join(B, "mix.wav"), "-map", "0:v:0", "-map", "1:a:0",
                                                      "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-t", "%.6f" % (pl["frames"] / FPS), "-movflags", "+faststart", final], [final])
            if "--no-qa" not in flags:
                try: times["qa"] = run("qa", "integration", [py, "-m", "studio.qa", "check", final, "--plan", plan_path] + (["--draft", "--no-asr"] if mode == "draft" else []))
                except Stop as e: print("QUALITY CHECKS FAILED (the file is kept): %s See build/%s/qa/summary.txt" % (e, eid)); qa_failed = True
            print("wrote %s" % os.path.relpath(final, HERE))
    except Stop as e:
        print("STOPPED: %s" % e); return 3
    except E.EpisodeError as e:
        for p in e.problems: print(p)
        return 1
    finally:
        total = round(time.time() - t_start, 1)
        if times:
            with open(os.path.join(B, "build_report.json"), "w") as f:
                json.dump({"episode": eid, "mode": mode, "seconds": times, "total_seconds": total, "budget_seconds": BUDGET_S[mode], "within_budget": total <= BUDGET_S[mode]}, f, indent=1)
            print("time: %s = %.0f s (budget %d s)" % (", ".join("%s %.0f" % kv for kv in times.items()), total, BUDGET_S[mode]))
    return 1 if qa_failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
