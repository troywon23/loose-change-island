"""Tests for studio/engine_frame_qc.py.   Run from products/story-clips:  python3 -m pytest tests/test_engine_frame_qc.py

Only tiny synthetic pictures (135 x 240, drawn here) are used. The real engine frames are not in the repo.
"""
import os, sys
import numpy as np
import pytest
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from studio import engine_frame_qc as Q   # noqa: E402

W, H = 135, 240


def room():
    """A smooth warm wall over a smooth orange floor, a thin strip of bunting at 40 percent down. Nothing else."""
    a = np.zeros((H, W, 3), np.float32)
    for y in range(H):
        t = y / H
        a[y] = (1.0, 0.93 - 0.1 * t, 0.75 - 0.3 * t) if t < 0.55 else (0.95 - 0.15 * (t - 0.55), 0.5, 0.2)
    for x in range(0, W, 12):
        a[int(0.40 * H):int(0.42 * H), x:x + 7] = (0.8, 0.15 + 0.01 * (x % 5), 0.1)
    return a


def person(top=0.12, height=0.7, cx=0.5):
    """A blocky person: head with dark eyes, striped shirt, dark trousers. top and height are fractions of the frame."""
    a = room()
    y0, y1 = int(top * H), int((top + height) * H)
    hh = max(6, (y1 - y0) // 4)
    bw = max(10, min(int(0.5 * W), int(0.8 * (y1 - y0))))
    x0 = int(cx * W) - bw // 2
    a[y0:y0 + hh, x0 + bw // 4:x0 + 3 * bw // 4] = (0.95, 0.75, 0.6)                       # head
    e = max(1, hh // 5)
    a[y0 + hh // 2:y0 + hh // 2 + e, x0 + bw // 3:x0 + bw // 3 + e] = (0.05, 0.05, 0.05)    # eyes
    a[y0 + hh // 2:y0 + hh // 2 + e, x0 + 2 * bw // 3:x0 + 2 * bw // 3 + e] = (0.05, 0.05, 0.05)
    ty1 = y0 + hh + (y1 - y0 - hh) // 2
    for y in range(y0 + hh, ty1):                                                           # checked shirt
        for x in range(x0, x0 + bw):
            a[y, x] = (0.9, 0.2, 0.2) if ((y // 2) + (x // 2)) % 2 else (0.05, 0.1, 0.05)
    a[ty1:y1, x0 + bw // 6:x0 + 5 * bw // 6] = (0.1, 0.1, 0.25)                             # trousers
    return a


def with_caption(a):
    a = a.copy()
    a[int(0.58 * H):int(0.64 * H), 30:105] = (1.0, 1.0, 1.0)
    a[int(0.60 * H):int(0.62 * H), 40:95:6] = (0.0, 0.0, 0.0)          # "letters"
    return a


def shot(kind, n):
    return [person() if kind == "person" else room() for _ in range(n)]


def jitter(frames):
    """Tiny change from frame to frame so the clip is not a still."""
    return [np.clip(f + 0.002 * (i % 3), 0, 1) for i, f in enumerate(frames)]


# ------------------------------------------------------------------ measures
def test_empty_room_has_almost_no_detail():
    m = Q.frame_metrics(room())
    assert m["detail"] < Q.EMPTY_DETAIL_MAX
    assert m["edges"] < Q.EMPTY_EDGES_MAX


def test_person_has_detail():
    m = Q.frame_metrics(person())
    assert m["detail"] > 2 * Q.EMPTY_DETAIL_MAX
    assert m["edges"] > Q.EMPTY_EDGES_MAX


def test_caption_band_is_ignored():
    plain, capt = Q.frame_metrics(room()), Q.frame_metrics(with_caption(room()))
    for k in ("detail", "edges", "bottom"):
        assert capt[k] == pytest.approx(plain[k], abs=1e-9)


def test_top_flat_when_head_is_low():
    high = Q.frame_metrics(person(top=0.05, height=0.7))
    low = Q.frame_metrics(person(top=0.5, height=0.45))
    assert high["top"] > Q.WEAK_TOP_FLAT_MAX
    assert low["top"] < high["top"]


# ------------------------------------------------------------------ runs
def test_find_runs_min_length_and_gap():
    f = [False] * 3 + [True] * 5 + [False] * 3 + [True] * 4 + [False] * 5 + [True] * 2
    assert Q.find_runs(f, min_len=6, max_gap=0) == []
    assert Q.find_runs(f, min_len=6, max_gap=3) == [(3, 14)]
    assert Q.find_runs([True] * 6, min_len=6, max_gap=0) == [(0, 5)]
    assert Q.find_runs([True] * 5, min_len=6, max_gap=2) == []


def test_find_runs_does_not_bridge_gap_at_the_ends():
    assert Q.find_runs([False, False] + [True] * 6 + [False, False], min_len=6, max_gap=2) == [(2, 7)]


# ------------------------------------------------------------------ whole clips
def kinds(res):
    return [(r["kind"], r["start"], r["end"]) for r in res["runs"]]


def test_empty_run_between_people_is_an_error():
    clip = jitter(shot("person", 20) + shot("empty", 10) + shot("person", 20))
    res = Q.analyse(clip, 24)
    assert ("empty", 21, 30) in kinds(res)
    r = [x for x in res["runs"] if x["kind"] == "empty"][0]
    assert r["severity"] == "error" and r["frames"] == 10 and r["seconds"] == pytest.approx(10 / 24, abs=0.01)
    assert "no subject" in r["reason"]


def test_ordinary_people_are_never_empty():
    res = Q.analyse(jitter(shot("person", 40)), 24)
    assert all(r["kind"] != "empty" for r in res["runs"])


def test_short_empty_run_is_not_reported():
    clip = jitter(shot("person", 20) + shot("empty", 5) + shot("person", 20))
    assert Q.analyse(clip, 24)["runs"] == []


def test_caption_does_not_hide_an_empty_shot():
    clip = jitter(shot("person", 15) + [with_caption(room()) for _ in range(10)] + shot("person", 15))
    assert ("empty", 16, 25) in kinds(Q.analyse(clip, 24))


def test_all_empty_clip_is_empty_even_without_neighbours():
    res = Q.analyse(jitter(shot("empty", 12)), 24)
    assert kinds(res) == [("empty", 1, 12)]


def test_low_person_is_weak_not_empty():
    low = [person(top=0.55, height=0.4) for _ in range(12)]
    res = Q.analyse(jitter(shot("person", 10) + low + shot("person", 10)), 24)
    ks = kinds(res)
    assert all(k[0] != "empty" for k in ks)
    weak = [r for r in res["runs"] if r["kind"] == "weak"]
    assert weak and weak[0]["severity"] == "warning" and "top 35%" in weak[0]["reason"]
    assert weak[0]["start"] <= 11 and weak[0]["end"] >= 22


def test_bare_floor_bottom_is_weak():
    crop = [person(top=0.05, height=0.45) for _ in range(12)]
    res = Q.analyse(jitter(crop), 24)
    assert any(r["kind"] == "weak" and "bottom 40%" in r["reason"] for r in res["runs"])


# ------------------------------------------------------------------ files, folder, command line
def write_folder(path, frames):
    os.makedirs(path, exist_ok=True)
    for i, f in enumerate(frames, 1):
        Image.fromarray((f * 255).astype(np.uint8)).save(os.path.join(path, "%04d.png" % i))


def test_folder_json_sheet_and_exit_code(tmp_path, capsys):
    d = str(tmp_path / "frames")
    write_folder(d, jitter(shot("person", 15) + shot("empty", 8) + shot("person", 15)))
    sheet = str(tmp_path / "sheet.jpg")
    rc = Q.main([d, "--fps", "24", "--json", "--sheet", sheet])
    import json
    out = json.loads(capsys.readouterr().out)
    assert rc == 1
    assert out["frames"] == 38 and out["counts"]["empty"] == 1
    r = [x for x in out["runs"] if x["kind"] == "empty"][0]
    assert (r["start"], r["end"]) == (16, 23)
    assert os.path.getsize(sheet) > 1000
    Image.open(sheet).verify()


def test_clean_folder_exits_zero(tmp_path, capsys):
    d = str(tmp_path / "frames")
    write_folder(d, jitter(shot("person", 30)))
    assert Q.main([d]) == 0
    assert "empty runs (error): 0" in capsys.readouterr().out


def test_landscape_pictures_do_not_crash(tmp_path):
    d = str(tmp_path / "frames")
    os.makedirs(d)
    for i in range(8):
        Image.new("RGB", (240, 135), (200, 180, 120)).save(os.path.join(d, "%04d.png" % i))
    out = Q.check(d)
    assert out["frames"] == 8


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
