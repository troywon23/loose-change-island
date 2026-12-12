"""pipeline.py: Unified single-PC Shorts pipeline for Loose Change Island.

Bridges `products/story-clips/studio/` checks and `engine-test/engine/` on Windows:

    python -m studio.pipeline preflight <clip_or_dir>
    python -m studio.pipeline gate <clip_or_dir> [--out DIR]
    python -m studio.pipeline render <clip> [--mode preview|final] [--jobs 3] [--force]
    python -m studio.pipeline export-pack <clip_or_dir> --title "..." [--hook "..."] [--out DIR]
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
STORY_CLIPS_ROOT = HERE.parent
REPO_ROOT = STORY_CLIPS_ROOT.parent.parent
WORKSPACE_ROOT = REPO_ROOT.parent
ENGINE_DIR = WORKSPACE_ROOT / "engine-test" / "engine"
ENGINE_PY = WORKSPACE_ROOT / "engine-test" / "venv" / "Scripts" / "python.exe"
FFMPEG_BIN_DIR = WORKSPACE_ROOT / "engine-test" / "tools"


def _env_with_ffmpeg():
    env = os.environ.copy()
    if FFMPEG_BIN_DIR.is_dir():
        env["PATH"] = str(FFMPEG_BIN_DIR) + os.pathsep + env.get("PATH", "")
    return env


def resolve_clip_dir(clip_or_dir):
    """Resolve either an explicit directory path or a clip id inside engine-test/engine/bounce/clips."""
    p = pathlib.Path(clip_or_dir)
    if p.is_dir():
        return p.resolve()
    candidate = ENGINE_DIR / "bounce" / "clips" / clip_or_dir
    if candidate.is_dir():
        return candidate.resolve()
    local_clip = STORY_CLIPS_ROOT / "clips" / clip_or_dir
    if local_clip.is_dir():
        return local_clip.resolve()
    raise FileNotFoundError(f"clip directory not found: {clip_or_dir}")


def _run_module(module, args, cwd=STORY_CLIPS_ROOT, env=None):
    cmd = [sys.executable, "-m", module] + list(args)
    return subprocess.run(cmd, cwd=str(cwd), env=env or _env_with_ffmpeg(), capture_output=True, text=True)


def run_preflight(clip_dir, run_engine_check=True):
    """Run plan_lint, plan-only sound_report, idle_audit, and (if engine clip) make_video check."""
    plan = clip_dir / "plan.json"
    timings = clip_dir / "timings.json"
    if not plan.exists():
        return {"ok": False, "error": f"missing plan.json in {clip_dir}"}

    lint_args = [str(plan)]
    if timings.exists():
        lint_args += ["--timings", str(timings)]
    lint_args.append("--json")
    r_lint = _run_module("studio.engine_plan_lint", lint_args)
    lint_data = json.loads(r_lint.stdout) if r_lint.stdout.strip().startswith("{") else {"raw": r_lint.stdout, "stderr": r_lint.stderr}

    snd_args = [str(clip_dir), "--plan", str(plan), "--justify", "none=intentional silent sign marker", "--json"]
    if timings.exists():
        snd_args += ["--timings", str(timings)]
    r_snd = _run_module("studio.engine_sound_report", snd_args)
    snd_data = json.loads(r_snd.stdout) if r_snd.stdout.strip().startswith("{") else {"raw": r_snd.stdout, "stderr": r_snd.stderr}

    idle_args = [str(plan), "--json"]
    if timings.exists():
        idle_args += ["--timings", str(timings)]
    r_idle = _run_module("studio.idle_audit", idle_args)
    idle_data = json.loads(r_idle.stdout) if r_idle.stdout.strip().startswith("{") else {"raw": r_idle.stdout, "stderr": r_idle.stderr}

    engine_check = None
    in_engine = ENGINE_DIR.is_dir() and ENGINE_PY.exists() and (ENGINE_DIR / "bounce" / "clips" / clip_dir.name == clip_dir)
    if run_engine_check and in_engine:
        r_eng = subprocess.run(
            [str(ENGINE_PY), "make_video.py", "check", clip_dir.name],
            cwd=str(ENGINE_DIR),
            env=_env_with_ffmpeg(),
            capture_output=True,
            text=True,
        )
        import re
        m_prob = re.search(r"(\d+)\s+problem\(s\)", r_eng.stdout)
        eng_problems = int(m_prob.group(1)) if m_prob else 0
        engine_check = {"exit_code": r_eng.returncode, "problems": eng_problems, "stdout": r_eng.stdout[-2500:], "stderr": r_eng.stderr[-1000:]}

    lint_ok = r_lint.returncode == 0
    snd_ok = r_snd.returncode in (0, 1)  # 2 is malformed; 1 is repeated sound/ding flag
    eng_ok = True if engine_check is None else (engine_check["exit_code"] == 0 and engine_check["problems"] == 0)
    return {
        "ok": lint_ok and (r_snd.returncode == 0) and eng_ok,
        "clip_dir": str(clip_dir),
        "plan_lint_exit": r_lint.returncode,
        "plan_lint": lint_data,
        "sound_report_exit": r_snd.returncode,
        "sound_report": snd_data,
        "idle_audit": idle_data,
        "engine_check": engine_check,
        "sound_check_valid": snd_ok,
    }


def run_gate(clip_dir, out_dir=None):
    """Run Inspector's Gate checks: frame_qc, motion_sheets, and post-render sound_report."""
    out = pathlib.Path(out_dir).resolve() if out_dir else (clip_dir / "gate_out")
    out.mkdir(parents=True, exist_ok=True)

    frames_dir = clip_dir / "frames"
    video_file = clip_dir / "out.mp4"
    target = frames_dir if frames_dir.is_dir() and any(frames_dir.glob("*.png")) else (video_file if video_file.exists() else None)

    frame_qc = None
    motion = None
    if target is not None:
        if target.is_dir():
            r_qc = _run_module("studio.engine_frame_qc", [str(target), "--sheet", str(out / "frame_qc_sheet.jpg"), "--json"])
            frame_qc = json.loads(r_qc.stdout) if r_qc.stdout.strip().startswith("{") else {"exit": r_qc.returncode, "stderr": r_qc.stderr}
        m_args = [str(target), "--out", str(out), "--json"]
        if (clip_dir / "plan.json").exists() and (clip_dir / "timings.json").exists():
            m_args += ["--plan", str(clip_dir / "plan.json"), "--timings", str(clip_dir / "timings.json")]
        r_mot = _run_module("studio.engine_motion_sheets", m_args)
        motion = json.loads(r_mot.stdout) if r_mot.stdout.strip().startswith("{") else {"exit": r_mot.returncode, "stderr": r_mot.stderr}

    r_snd = _run_module("studio.engine_sound_report", [str(clip_dir), "--json"])
    snd = json.loads(r_snd.stdout) if r_snd.stdout.strip().startswith("{") else {"exit": r_snd.returncode, "stderr": r_snd.stderr}

    summary = {
        "clip_dir": str(clip_dir),
        "out_dir": str(out),
        "frame_qc": frame_qc,
        "motion_sheets": motion,
        "sound_report_exit": r_snd.returncode,
        "sound_report": snd,
    }
    (out / "gate_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def write_export_pack(clip_dir, title, hook="", out_dir=None):
    """Generate cross-post pack (YouTube Shorts, TikTok, Reels) alongside out.mp4 if present."""
    out = pathlib.Path(out_dir).resolve() if out_dir else (STORY_CLIPS_ROOT / "build" / f"export-{clip_dir.name}")
    out.mkdir(parents=True, exist_ok=True)
    mp4 = clip_dir / "out.mp4"
    copied = False
    if mp4.exists():
        shutil.copy2(mp4, out / f"{clip_dir.name}.mp4")
        copied = True

    lead = hook.strip() or title.strip()
    pack_md = f"""# Upload & Cross-Post Pack: {clip_dir.name}

**Video file:** `{clip_dir.name}.mp4` ({'copied' if copied else 'not yet rendered — copy out.mp4 after final render'})

## 1. YouTube Shorts
- **Title (<= 100 chars):** {title}
- **Description:**
  {lead}

  Original story & animation created with AI-assisted tools (Town Story Engine + Blender). Not affiliated with Roblox.
  #shorts #roblox #robloxstory #storytime
- **Checklist:**
  - Altered/synthetic content setting: **Yes**
  - Audience: **Not made for kids** (written for teens/general audience 13+)
  - Safe-zone check: Verify captions & floating signs clear bottom 20% and right edge.

## 2. TikTok
- **Caption:** {lead} #robloxstory #storytime #roblox #fyp
- **Checklist:**
  - AI-generated content toggle: **On**
  - Length check: 2:30–2:45 qualifies for 1-minute+ video formats.

## 3. Instagram / Facebook Reels
- **Caption:** {lead} (Original AI-assisted blocky animation story. Not affiliated with Roblox.) #storytime #animation #robloxstyle

## 4. Post-Publish Tracking (update `engine-test/engine/my-notes/what-works.md`)
- 24h views / stayed-to-watch % / avg % viewed: _fill after 24h_
"""
    (out / "upload_pack.md").write_text(pack_md, encoding="utf-8")
    return {"out_dir": str(out), "video_copied": copied, "pack_file": str(out / "upload_pack.md")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("preflight")
    p1.add_argument("clip")
    p1.add_argument("--no-engine", action="store_true")

    p2 = sub.add_parser("gate")
    p2.add_argument("clip")
    p2.add_argument("--out")

    p3 = sub.add_parser("render")
    p3.add_argument("clip")
    p3.add_argument("--mode", choices=["preview", "final"], default="preview")
    p3.add_argument("--jobs", type=int, default=3)
    p3.add_argument("--force", action="store_true")

    p4 = sub.add_parser("export-pack")
    p4.add_argument("clip")
    p4.add_argument("--title", required=True)
    p4.add_argument("--hook", default="")
    p4.add_argument("--out")

    args = ap.parse_args(argv)
    clip_dir = resolve_clip_dir(args.clip)

    if args.cmd == "preflight":
        res = run_preflight(clip_dir, run_engine_check=not args.no_engine)
        print(json.dumps({k: v for k, v in res.items() if k != "plan_lint"}, indent=2))
        if isinstance(res.get("plan_lint"), dict):
            s = res["plan_lint"].get("summary") or res["plan_lint"].get("counts")
            print("plan_lint summary:", json.dumps(s))
        return 0 if res["ok"] else 1

    if args.cmd == "gate":
        res = run_gate(clip_dir, out_dir=args.out)
        print(json.dumps({"clip_dir": res["clip_dir"], "out_dir": res["out_dir"], "sound_report_exit": res["sound_report_exit"]}, indent=2))
        return 0

    if args.cmd == "render":
        pre = run_preflight(clip_dir, run_engine_check=True)
        if not pre["ok"] and not args.force:
            print("preflight failed; pass --force to render anyway", file=sys.stderr)
            return 1
        if not ENGINE_PY.exists():
            print(f"missing engine python at {ENGINE_PY}", file=sys.stderr)
            return 2
        cmd = [str(ENGINE_PY), "make_video.py", args.mode, clip_dir.name]
        if args.mode == "final":
            cmd += ["--jobs", str(args.jobs)]
        r = subprocess.run(cmd, cwd=str(ENGINE_DIR), env=_env_with_ffmpeg())
        if r.returncode != 0:
            return r.returncode
        run_gate(clip_dir)
        return 0

    if args.cmd == "export-pack":
        res = write_export_pack(clip_dir, args.title, args.hook, args.out)
        print(json.dumps(res, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
