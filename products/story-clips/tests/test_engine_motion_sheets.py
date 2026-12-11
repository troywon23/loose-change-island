"""Tests for studio/engine_motion_sheets.py.   Run from products/story-clips:  python3 -m pytest -q tests/test_engine_motion_sheets.py

Only small synthetic pictures (135 x 240, drawn here in a temporary folder) are used. No real frames, video or sound are in the repo.
"""
import json, os, shutil, subprocess, sys
import numpy as np
import pytest
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from studio import engine_motion_sheets as M   # noqa: E402

W, H, FPS = 135, 240, 24


def draw_frame(bg, dy=0, caption=0):
    """A coloured figure on a plain background, a caption band. dy lifts the figure (a 'hop')."""
    im = Image.new("RGB", (W, H), (bg, bg, bg)); d = ImageDraw.Draw(im)
    d.rectangle([45, 80 - dy, 90, 190 - dy], fill=(220, 40, 40))
    d.rectangle([55, 60 - dy, 80, 80 - dy], fill=(250, 200, 160))
    d.rectangle([30, 140, 105, 154], fill=(255, 255, 255))                  # caption band
    d.rectangle([40 + 6 * (caption % 3), 144, 50 + 6 * (caption % 3), 150], fill=(0, 0, 0))
    return im


def make_clip(folder, beats=5, beat_frames=48, hops=(), cuts=()):
    """Writes frames. hops: 0-based beat numbers with a hop in their first 8 frames. cuts: 0-based frame numbers whose
    background changes (a hard cut). Returns the list of beat start seconds."""
    os.makedirs(folder, exist_ok=True)
    bg = 60
    for f in range(beats * beat_frames):
        if f in cuts: bg = 190 if bg == 60 else 60
        b, k = divmod(f, beat_frames)
        dy = [0, 40, 70, 40, 0, 30, 0, 20][k] if (b in hops and k < 8) else 0
        draw_frame(bg, dy, f // 4).save(os.path.join(folder, "%04d.png" % (f + 1)))
    return [b * beat_frames / FPS for b in range(beats)]


def run(tmp_path, source, extra=(), capsys=None):
    out = str(tmp_path / "out")
    rc = M.main([str(source), "--out", out, "--json"] + list(extra))
    text = capsys.readouterr().out if capsys else ""
    return rc, out, text


def test_sheet_counts_and_sizes(tmp_path, capsys):
    starts = make_clip(str(tmp_path / "f"), beats=10, beat_frames=36)
    bj = tmp_path / "b.json"; bj.write_text(json.dumps(starts))
    rc, out, text = run(tmp_path, tmp_path / "f", ["--beats-json", str(bj)], capsys)
    assert rc == 0
    res = json.loads(text)
    names = sorted(os.listdir(out))
    assert [n for n in names if n.startswith("beat_starts")] == ["beat_starts_01.jpg", "beat_starts_02.jpg"]   # 8 rows + 2 rows
    w = 92 + 12 * (135 + 3) + 3
    assert Image.open(os.path.join(out, "beat_starts_01.jpg")).size == (w, 8 * (240 + 14 + 3) + 3)
    assert Image.open(os.path.join(out, "beat_starts_02.jpg")).size == (w, 2 * (240 + 14 + 3) + 3)
    # phone: 360 frames = 15 s, one every second = 15 tiles, 6 to a row, 3 rows to a sheet -> 1 sheet of 3 rows
    assert [n for n in names if n.startswith("phone")] == ["phone_01.jpg"]
    assert Image.open(os.path.join(out, "phone_01.jpg")).size == (6 * (216 + 4) + 4, 22 + 3 * (384 + 14 + 4) + 4)
    assert res["sheets"]["cuts"] == [] and not any(n.startswith("cuts") for n in names)
    assert len(res["beats"]) == 10


def test_n_changes_tiles_per_row(tmp_path, capsys):
    starts = make_clip(str(tmp_path / "f"), beats=3)
    bj = tmp_path / "b.json"; bj.write_text(json.dumps(starts))
    rc, out, _ = run(tmp_path, tmp_path / "f", ["--beats-json", str(bj), "--n", "6"], capsys)
    assert Image.open(os.path.join(out, "beat_starts_01.jpg")).size == (92 + 6 * 138 + 3, 3 * 257 + 3)


def test_cuts_found_exactly(tmp_path, capsys):
    starts = make_clip(str(tmp_path / "f"), cuts=(100, 144))      # inside beat 3; exactly on the start of beat 4
    bj = tmp_path / "b.json"; bj.write_text(json.dumps(starts))
    rc, out, text = run(tmp_path, tmp_path / "f", ["--beats-json", str(bj)], capsys)
    res = json.loads(text)
    assert [(c["frame_before"], c["frame_after"]) for c in res["cuts"]] == [(100, 101), (144, 145)]
    assert [c["on_beat_start"] for c in res["cuts"]] == [False, True]
    im = Image.open(os.path.join(out, "cuts_01.jpg"))
    assert im.size == (5 * (2 * 162 + 4 + 14) + 14, 1 * (288 + 30 + 4) + 4)      # one row of pairs


def test_no_cuts_in_a_smooth_clip(tmp_path, capsys):
    make_clip(str(tmp_path / "f"), hops=(1, 2))                  # hops are movement, not cuts
    rc, out, text = run(tmp_path, tmp_path / "f", [], capsys)
    assert json.loads(text)["cuts"] == []


def test_hop_beats_rank_first_and_are_flagged(tmp_path, capsys):
    starts = make_clip(str(tmp_path / "f"), hops=(1, 2, 4), cuts=(100,))
    bj = tmp_path / "b.json"; bj.write_text(json.dumps(starts))
    rc, out, text = run(tmp_path, tmp_path / "f", ["--beats-json", str(bj)], capsys)
    res = json.loads(text)
    flagged = [r["beat"] for r in res["beats"] if r["flagged"]]
    assert flagged == [2, 3, 5]
    ranked = sorted(res["beats"], key=lambda r: -(r["burst"] or 0))
    assert {r["beat"] for r in ranked[:3]} == {2, 3, 5}
    assert res["flagged"] == 3 and res["flagged_in_runs"] == 2 and res["runs"] == [[2, 3]]
    # the cut inside beat 3 (frame 100) must not make beat 3's "rest" or "start" bigger than the hops explain
    assert all(r["rest"] < 0.01 for r in res["beats"])
    rc2, _, text2 = run(tmp_path, tmp_path / "f", ["--beats-json", str(bj)], None)
    assert rc2 == 0


def test_text_table_names_flagged_beats(tmp_path, capsys):
    starts = make_clip(str(tmp_path / "f"), hops=(1,))
    bj = tmp_path / "b.json"; bj.write_text(json.dumps(starts))
    assert M.main([str(tmp_path / "f"), "--out", str(tmp_path / "o"), "--beats-json", str(bj)]) == 0
    text = capsys.readouterr().out
    assert "busy start: look at this strip first" in text and "flagged: 1 of 5" in text
    assert "not a judge" in text


def test_clip_without_hop_flags_nothing(tmp_path, capsys):
    starts = make_clip(str(tmp_path / "f"), cuts=(96,))
    bj = tmp_path / "b.json"; bj.write_text(json.dumps(starts))
    rc, out, text = run(tmp_path, tmp_path / "f", ["--beats-json", str(bj)], capsys)
    res = json.loads(text)
    assert res["flagged"] == 0 and res["runs"] == []


def test_beats_json_accepts_objects_and_dict(tmp_path):
    p = tmp_path / "b.json"
    p.write_text(json.dumps({"beats": [{"t0": 0}, {"start": 2.5}, 5]}))
    assert M.read_beat_starts(str(p)) == [0.0, 2.5, 5.0]


def test_plan_and_timings_give_beat_starts(tmp_path, capsys):
    make_clip(str(tmp_path / "f"), hops=(1,))
    words = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel", "india", "juliet"]
    plan = {"beats": [{"text": "alpha bravo"}, {"text": "charlie delta"}, {"text": "echo foxtrot"}, {"text": "golf hotel"}, {"text": "india juliet"}]}
    times = [[i * 1.0, i * 1.0 + 0.8] for i in range(10)]         # a beat every 2 s = every 48 frames
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    (tmp_path / "timings.json").write_text(json.dumps({"words": words, "times": times, "duration": 10.0}))
    rc, out, text = run(tmp_path, tmp_path / "f", ["--plan", str(tmp_path / "plan.json"), "--timings", str(tmp_path / "timings.json")], capsys)
    res = json.loads(text)
    assert [r["first_frame"] for r in res["beats"]] == [1, 49, 97, 145, 193]
    assert [r["beat"] for r in res["beats"] if r["flagged"]] == [2]
    assert res["times_exact"] is True and res["unit"] == "beat"


def test_without_beat_times_segments_come_from_cuts(tmp_path, capsys):
    make_clip(str(tmp_path / "f"), cuts=(60, 150))
    rc, out, text = run(tmp_path, tmp_path / "f", [], capsys)
    res = json.loads(text)
    assert res["unit"] == "segment" and [r["first_frame"] for r in res["beats"]] == [1, 61, 151]


def test_labels_and_output_carry_no_story_text(tmp_path, capsys, monkeypatch):
    secret = ["zebraword", "quokkaphrase", "marmalade", "thunderclap"]
    make_clip(str(tmp_path / "f"), hops=(1,), cuts=(100,))
    plan = {"beats": [{"text": "zebraword quokkaphrase", "signs": [{"text": "marmalade"}]}] +
                     [{"text": "thunderclap w%d" % i} for i in range(4)]}
    words = ["zebraword", "quokkaphrase"] + sum([["thunderclap", "w%d" % i] for i in range(4)], [])
    times = [[i * 0.8, i * 0.8 + 0.5] for i in range(len(words))]
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    (tmp_path / "timings.json").write_text(json.dumps({"words": words, "times": times, "duration": 10.0}))
    drawn = []
    real = M.ImageDraw.ImageDraw.text
    def spy(self, xy, text, *a, **k):
        drawn.append(str(text)); return real(self, xy, text, *a, **k)
    monkeypatch.setattr(M.ImageDraw.ImageDraw, "text", spy)
    args = ["--plan", str(tmp_path / "plan.json"), "--timings", str(tmp_path / "timings.json")]
    out = str(tmp_path / "o")
    assert M.main([str(tmp_path / "f"), "--out", out] + args) == 0
    assert M.main([str(tmp_path / "f"), "--out", out, "--json"] + args) == 0
    printed = capsys.readouterr().out.lower()
    assert drawn, "the spy saw no labels"
    for s in secret:
        assert s not in printed
        assert not any(s in t.lower() for t in drawn)


def test_unreadable_input_exits_2(tmp_path, capsys):
    assert M.main([str(tmp_path / "nothing_here"), "--out", str(tmp_path / "o")]) == 2
    empty = tmp_path / "empty"; empty.mkdir()
    assert M.main([str(empty), "--out", str(tmp_path / "o")]) == 2
    assert M.main([str(empty), "--out", str(tmp_path / "o"), "--beats-json", str(tmp_path / "missing.json")]) == 2


def test_video_without_ffmpeg_is_skipped_cleanly(tmp_path, capsys, monkeypatch):
    fake = tmp_path / "clip.mp4"; fake.write_bytes(b"not a video")
    monkeypatch.setattr(M.shutil, "which", lambda name: None)
    assert M.main([str(fake), "--out", str(tmp_path / "o")]) == 0
    assert "skipped: ffmpeg not found" in capsys.readouterr().out


@pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="ffmpeg not installed")
def test_video_input_matches_frames(tmp_path, capsys):
    starts = make_clip(str(tmp_path / "f"), hops=(1,), cuts=(100,))
    vid = str(tmp_path / "clip.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(tmp_path / "f" / "%04d.png"),
                        "-c:v", "libx264", "-qp", "0", "-pix_fmt", "yuv444p", vid], capture_output=True)
    if r.returncode != 0:
        pytest.skip("ffmpeg here cannot encode with libx264")
    bj = tmp_path / "b.json"; bj.write_text(json.dumps(starts))
    rc, out, text = run(tmp_path, vid, ["--beats-json", str(bj)], capsys)
    res = json.loads(text)
    assert rc == 0 and res["frames"] == 240
    assert [(c["frame_before"], c["frame_after"]) for c in res["cuts"]] == [(100, 101)]
    assert [r["beat"] for r in res["beats"] if r["flagged"]] == [2]
    assert os.path.exists(os.path.join(out, "beat_starts_01.jpg")) and os.path.exists(os.path.join(out, "cuts_01.jpg"))


# ---------------------------------------------------------------- review fixes
def _bj(tmp_path, obj, name="b.json"):
    p = tmp_path / name; p.write_text(json.dumps(obj)); return str(p)


def test_skipped_beat_does_not_renumber_the_others(tmp_path, capsys):
    """A silent beat (start 0.0 in the middle of a plan) or a start past the end used to drop out and shift every later number."""
    make_clip(str(tmp_path / "f"), hops=(2,))                       # the hop is at second 4.0 (frame 97)
    rc, out, text = run(tmp_path, tmp_path / "f", ["--beats-json", _bj(tmp_path, [0, 0.0, 4.0, 6.0, 50.0])], capsys)
    res = json.loads(text)
    assert [r["beat"] for r in res["beats"]] == [1, 3, 4]
    assert [r["beat"] for r in res["beats"] if r["flagged"]] == [3]  # the hop is in the third beat of the list
    assert res["skipped_beats"] == [{"beat": 2, "why": "starts at or before the previous beat"}, {"beat": 5, "why": "starts after the last frame"}]
    M.main([str(tmp_path / "f"), "--out", str(tmp_path / "o2"), "--beats-json", _bj(tmp_path, [0, 0.0, 4.0, 6.0, 50.0])])
    assert "NOT LOOKED AT: 2 beats" in capsys.readouterr().out


def test_runs_are_runs_of_beat_numbers_not_of_list_places():
    rows = [{"beat": 1, "flagged": True}, {"beat": 3, "flagged": True}, {"beat": 4, "flagged": True}]
    assert M.run_summary(rows) == (3, 2, [(3, 4)])


def test_old_sheets_are_removed_on_a_new_run(tmp_path, capsys):
    out = str(tmp_path / "o")
    big = make_clip(str(tmp_path / "g"), beats=10, beat_frames=36, cuts=(100,))
    assert M.main([str(tmp_path / "g"), "--out", out, "--beats-json", _bj(tmp_path, big)]) == 0
    assert "beat_starts_02.jpg" in os.listdir(out) and "cuts_01.jpg" in os.listdir(out)
    keep = os.path.join(out, "notes.txt"); open(keep, "w").write("mine")
    small = make_clip(str(tmp_path / "h"), beats=3)
    assert M.main([str(tmp_path / "h"), "--out", out, "--beats-json", _bj(tmp_path, small, "s.json")]) == 0
    assert sorted(os.listdir(out)) == ["beat_starts_01.jpg", "notes.txt", "phone_01.jpg"]   # nothing stale, nothing foreign removed


def test_error_messages_never_quote_a_file(tmp_path, capsys):
    make_clip(str(tmp_path / "f"), beats=2)
    secret = "zebraword quokkaphrase"
    for name, body in (("w.json", [secret]), ("x.json", {"beats": [{"t0": secret}]}), ("y.json", "[" + secret), ("z.json", [])):
        (tmp_path / name).write_text(body if isinstance(body, str) else json.dumps(body))
        assert M.main([str(tmp_path / "f"), "--out", str(tmp_path / "o"), "--beats-json", str(tmp_path / name)]) == 2
        err = capsys.readouterr()
        assert "zebraword" not in err.err + err.out and "quokka" not in err.err + err.out
    (tmp_path / "p.json").write_text(json.dumps({"beats": [secret, {"text": secret}]}))          # beats that are not objects
    assert M.main([str(tmp_path / "f"), "--out", str(tmp_path / "o"), "--plan", str(tmp_path / "p.json")]) == 2
    err = capsys.readouterr(); assert "zebraword" not in err.err + err.out


@pytest.mark.parametrize("opt", [["--n", "0"], ["--n", "-3"], ["--every", "0"], ["--fps", "0"]])
def test_silly_options_are_refused(tmp_path, opt):
    make_clip(str(tmp_path / "f"), beats=1)
    with pytest.raises(SystemExit) as e:
        M.main([str(tmp_path / "f"), "--out", str(tmp_path / "o")] + opt)
    assert e.value.code == 2


def test_text_output_is_short_and_leads_with_the_flag_count(tmp_path, capsys):
    make_clip(str(tmp_path / "f"), beats=30, beat_frames=30, hops=(4,))
    bj = _bj(tmp_path, [b * 30 / FPS for b in range(30)])
    assert M.main([str(tmp_path / "f"), "--out", str(tmp_path / "o"), "--beats-json", bj]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[1].startswith("flagged: 1 of 30 beats")                 # the headline is the second line, before the table
    assert len(lines) < 25 and any("more beats not shown" in x for x in lines)
    assert any(x.startswith("5 ") and "busy start" in x for x in lines)  # the flagged beat is shown
    assert any("sheets are in" in x for x in lines)


def test_short_beats_are_reported_not_scored(tmp_path, capsys):
    make_clip(str(tmp_path / "f"), beats=5)
    rc, out, text = run(tmp_path, tmp_path / "f", ["--beats-json", _bj(tmp_path, [0, 2.0, 2.2, 4.0])], capsys)
    r = {x["beat"]: x for x in json.loads(text)["beats"]}
    assert r[2]["burst"] is None and r[2]["flagged"] is False and r[3]["burst"] is not None
    M.main([str(tmp_path / "f"), "--out", str(tmp_path / "o3"), "--beats-json", _bj(tmp_path, [0, 2.0, 2.2, 4.0])])
    assert "not scored" in capsys.readouterr().out


def test_known_answer_change_value(tmp_path, capsys):
    """A grey 40 x 40 square (value 200 on black) moving 2 pixels down each frame, clear of the caption band, changes
    (2 rows gained + 2 rows lost) x 40 columns x (200/255) over the frame minus the masked rows. start and rest must both equal that, and nothing is flagged."""
    os.makedirs(tmp_path / "f")
    for k in range(40):
        im = Image.new("RGB", (W, H), (0, 0, 0)); ImageDraw.Draw(im).rectangle([20, 10 + 2 * k, 59, 49 + 2 * k], fill=(200, 200, 200))
        im.save(str(tmp_path / "f" / ("%04d.png" % (k + 1))))
    # 10 + 2*39 + 40 = 128 < 132 (first masked row), so the square never touches the band
    smalls, _, _ = M.Q.read_smalls(str(tmp_path / "f"))
    ch = M.frame_changes(smalls)
    expected = 2 * 2 * 40 * (200 / 255) / (W * H - (163 - 132) * W)
    assert np.allclose(ch, expected, rtol=1e-3)
    rc, out, text = run(tmp_path, tmp_path / "f", ["--beats-json", _bj(tmp_path, [0.0])], capsys)
    b = json.loads(text)["beats"][0]
    assert b["flagged"] is False and abs(b["start"] - expected) < 1e-4 and abs(b["rest"] - expected) < 1e-4   # steady motion: start == rest
