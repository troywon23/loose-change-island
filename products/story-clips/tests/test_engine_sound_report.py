"""Tests for studio/engine_sound_report.py.   Run from products/story-clips:  python3 -m pytest -q tests/test_engine_sound_report.py

Every sound list, plan and audio file is made here in a temporary folder. No picture, video or sound file is kept.
"""
import json, os, shutil, struct, subprocess, sys, wave
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from studio import engine_sound_report as R   # noqa: E402

SECRET_BEAT = ["zorptext quillfang", "mumblegrid hexwhistle sneeve", "plonkravel dotwisp"]
SECRET_SIGN = "GLIMMERSIGN"


def make_plan(signs_per_beat=(0, 0, 0), own=None, extra=None):
    """3 beats; beat i has signs_per_beat[i] signs; own = set of (beat, index) that carry their own sfx."""
    own = own or set()
    beats = []
    for i, txt in enumerate(SECRET_BEAT):
        b = dict(text=txt, set="baseplate", signs=[])
        for k in range(signs_per_beat[i]):
            sg = dict(text=SECRET_SIGN + str(k), over="leo", show="w0")
            if (i, k) in own:
                sg["sfx"] = "sparkle"
            b["signs"].append(sg)
        beats.append(b)
    if extra:
        extra(beats)
    return dict(cast={"leo": "tess"}, beats=beats)


def make_timings():
    words = [w for t in SECRET_BEAT for w in t.split()]
    times = [[i * 0.5, i * 0.5 + 0.4] for i in range(len(words))]
    return dict(words=words, times=times, duration=round(len(words) * 0.5 + 0.5, 3))   # 7 words: 4.0 s


def write(folder, name, data):
    p = os.path.join(str(folder), *name.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf8") as f:
        json.dump(data, f)
    return p


def write_wav(path, seconds, lead_silence=0.0, tail_silence=0.0, rate=8000):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n = int(rate * seconds)
    frames = bytearray()
    for i in range(n):
        t = i / rate
        loud = lead_silence <= t < seconds - tail_silence
        v = int(12000 * ((i // 20) % 2 * 2 - 1)) if loud else 0
        frames += struct.pack("<h", v)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(frames))


def run(args, capsys):
    code = R.main(args)
    return code, capsys.readouterr().out


# ------------------------------------------------------------------ families
def test_family_names():
    assert R.family_of("step_concrete") == "steps"
    assert R.family_of("step_grass") == "steps"
    assert R.family_of("whoosh_1") == "whoosh"
    assert R.family_of("whoosh") == "whoosh"
    assert R.family_of("whoosh_12") == "whoosh"
    assert R.family_of("hit_soft_light") == "hit_soft_light"


def test_families_stats_and_order():
    raw = [[1.0, "step_concrete", 0.2], [1.5, "step_grass", 0.3], [2.5, "step_concrete", 0.25],
           [3.0, "whoosh_1", 0.5], [4.0, "whoosh", 0.4], [9.0, "ding", 0.5, None]]
    ev, bad = R.parse_events(raw)
    assert bad == 0
    fams = R.families(ev)
    assert [f["family"] for f in fams] == ["steps", "whoosh", "ding"]
    s = fams[0]
    assert s["count"] == 3 and s["first"] == 1.0 and s["last"] == 2.5
    assert s["min_gap"] == 0.5 and s["median_gap"] == 0.75
    assert (s["gain_min"], s["gain_max"]) == (0.2, 0.3)
    assert dict(s["names"]) == {"step_concrete": 2, "step_grass": 1}
    assert fams[1]["names"] and {n for n, _ in fams[1]["names"]} == {"whoosh_1", "whoosh"}


def test_unreadable_entries_counted():
    ev, bad = R.parse_events([[1, "a", 0.5], "nope", [None, "b"], [2]])
    assert len(ev) == 1 and bad == 3


# ------------------------------------------------------------------ per beat
def test_per_beat_boundaries(tmp_path):
    plan, tim = make_plan(), make_timings()
    # beat starts: beat 0 at 0.0, beat 1 at 1.0 (word 2), beat 2 at 2.5 (word 5); end 4.0
    sfx = [[0.0, "a", 0.5], [0.99, "b", 0.5], [1.0, "c", 0.5], [2.49, "c", 0.5], [2.5, "d", 0.5], [4.5, "e", 0.5]]
    ev, _ = R.parse_events(sfx)
    rows = R.per_beat(ev, plan["beats"], tim)
    got = {r["beat"]: dict(r["sounds"]) for r in rows}
    assert rows[1]["start"] == 1.0 and rows[2]["start"] == 2.5
    assert got[0] == {"a": 1, "b": 1}
    assert got[1] == {"c": 2}
    assert got[2] == {"d": 1, "e": 1}     # a sound after the end belongs to the last beat


def test_silent_beats_in_one_line(tmp_path, capsys):
    write(tmp_path, "plan.json", make_plan())
    write(tmp_path, "timings.json", make_timings())
    write(tmp_path, "sfx.json", [[0.2, "ding", 0.5]])
    code, out = run([str(tmp_path)], capsys)
    assert "beats with no sound: 1, 2" in out
    assert "beat 0  from 0.00s  1 sounds: ding x1" in out


# ------------------------------------------------------------------ plan prediction
def test_prediction_default_and_own_sfx():
    plan = make_plan((2, 1, 0), own={(0, 1)})
    p = R.predict(plan)
    assert p["signs"] == 3 and p["default_dings"] == 2 and p["own_sfx_signs"] == 1
    assert p["ding_beats"] == [0, 1]
    assert p["own_sfx_names"] == [("sparkle", 1)]
    assert [s["sound"] for s in p["sign_list"]] == ["ding", "sparkle", "ding"]


def test_prediction_lists_explicit_sfx():
    def extra(beats):
        beats[1]["do"] = [dict(who="leo", do="sfx", name="boing", gain=0.4, at="w1"), dict(who="leo", do="walk", to=[1, 1])]
        beats[2]["sfx"] = [["sparkle", "w1", 0.5]]
    p = R.predict(make_plan(extra=extra))
    assert [(v["beat"], v["name"]) for v in p["sfx_verbs"]] == [(1, "boing")]
    assert [(v["beat"], v["name"], v["at"]) for v in p["beat_sfx"]] == [(2, "sparkle", "w1")]
    assert "not predicted" in p["note"]


def test_prediction_works_with_plan_only(tmp_path, capsys):
    write(tmp_path, "plan.json", make_plan((1, 1, 0)))
    code, out = run([str(tmp_path)], capsys)
    assert code == 0
    assert "default ding: 2" in out and "beats that will ding: 0, 1" in out
    assert "skipped: sfx.json not found" in out
    assert "audio measures skipped" in out


def test_taster_plan_has_no_signs_prediction():
    with open(os.path.join(HERE, "data", "taster_plan.json"), encoding="utf8") as f:
        p = R.predict(json.load(f))
    assert p["beats"] == 6 and p["default_dings"] + p["own_sfx_signs"] == p["signs"]


# ------------------------------------------------------------------ flags
def many(name, n, t0=0.0, step=0.5):
    return [[t0 + i * step, name, 0.2] for i in range(n)]


def test_repeat_flag_and_exit_code(tmp_path, capsys):
    write(tmp_path, "sfx.json", many("step_concrete", 5) + many("whoosh", 3, 10))
    code, out = run([str(tmp_path)], capsys)
    assert code == 1
    assert "repeat: family steps plays 5 times  -> NOT JUSTIFIED" in out
    assert "whoosh plays" not in out        # 3 is within the limit of 3


def test_justify_clears_flag(tmp_path, capsys):
    write(tmp_path, "sfx.json", many("step_concrete", 5))
    code, out = run([str(tmp_path), "--justify", "steps=one per visible foot contact"], capsys)
    assert code == 0
    assert "justified: one per visible foot contact" in out
    assert "RESULT:  no unjustified flags" in out


def test_justify_exact_name_and_unused_note(tmp_path, capsys):
    write(tmp_path, "sfx.json", many("step_concrete", 5))
    code, out = run([str(tmp_path), "--justify", "step_concrete=foot contacts", "--justify", "whoosh=x"], capsys)
    assert code == 0
    assert "--justify whoosh matches no flag" in out


def test_max_repeats_option(tmp_path, capsys):
    write(tmp_path, "sfx.json", many("whoosh", 3))
    assert run([str(tmp_path), "--max-repeats", "2"], capsys)[0] == 1
    assert run([str(tmp_path), "--max-repeats", "3"], capsys)[0] == 0


def test_ding_on_every_sign_flag(tmp_path, capsys):
    write(tmp_path, "plan.json", make_plan((2, 2, 2)))
    code, out = run([str(tmp_path)], capsys)
    assert code == 1 and "ding-on-every-sign: 6 signs will ding  -> NOT JUSTIFIED" in out
    code, out = run([str(tmp_path), "--justify", "ding-on-every-sign=each score is the plot point"], capsys)
    assert code == 0
    # a few signs with their own sound: nothing to flag
    write(tmp_path, "plan.json", make_plan((2, 2, 2), own={(0, 0), (1, 0), (2, 0), (0, 1)}))
    assert run([str(tmp_path), "--max-repeats", "4"], capsys)[0] == 0


def test_malformed_justify_is_a_usage_error(tmp_path):
    with pytest.raises(SystemExit):
        R.main([str(tmp_path), "--justify", "steps"])


# ------------------------------------------------------------------ json, missing files
def test_json_parses_and_matches_text(tmp_path, capsys):
    write(tmp_path, "sfx.json", many("whoosh_1", 4) + [[9.0, "ding", 0.5]])
    write(tmp_path, "amb.json", [[0, 5, "room_tone", -30]])
    write(tmp_path, "plan.json", make_plan((1, 0, 0)))
    write(tmp_path, "timings.json", make_timings())
    code, out = run([str(tmp_path), "--json"], capsys)
    j = json.loads(out)
    assert code == 1 and j["totals"]["events"] == 5
    assert j["families"][0]["family"] == "whoosh" and j["flags"][0]["flag"] == "repeat"
    assert j["ambience"] == [dict(name="room_tone", start=0, end=5, level_db=-30)]
    assert j["per_beat"][0]["beat"] == 0 and j["plan_prediction"]["default_dings"] == 1


def test_empty_folder_reports_everything_skipped(tmp_path, capsys):
    write(tmp_path, "amb.json", [])
    code, out = run([str(tmp_path)], capsys)       # only an ambience list: nothing that can be checked
    assert code == 2
    write(tmp_path, "sfx.json", [])
    code, out = run([str(tmp_path)], capsys)
    assert code == 0
    for part in ("plan prediction skipped", "audio measures skipped", "per-beat table skipped"):
        assert part in out


def test_empty_folder_is_not_a_pass(tmp_path, capsys):
    assert R.main([str(tmp_path)]) == 2
    assert "nothing to check" in capsys.readouterr().err


def test_named_missing_file_exits_2(tmp_path, capsys):
    code = R.main([str(tmp_path), "--sfx", str(tmp_path / "nope.json")])
    assert code == 2 and "file not found" in capsys.readouterr().err


def test_broken_json_exits_2(tmp_path, capsys):
    with open(tmp_path / "sfx.json", "w") as f:
        f.write("{not json")
    assert R.main([str(tmp_path)]) == 2
    assert "cannot read sfx.json" in capsys.readouterr().err


def test_missing_folder_exits_2(tmp_path, capsys):
    assert R.main([str(tmp_path / "gone")]) == 2


def test_explicit_paths_override_folder(tmp_path, capsys):
    other = write(tmp_path, "elsewhere/mine.json", [[1, "ding", 0.5]])
    code, out = run([str(tmp_path), "--sfx", other], capsys)
    assert "sound events: 1" in out


# ------------------------------------------------------------------ privacy
def test_no_story_text_in_output(tmp_path, capsys):
    def extra(beats):
        beats[1]["do"] = [dict(who="leo", do="sfx", name="boing", at="w1")]
    write(tmp_path, "plan.json", make_plan((2, 1, 1), own={(0, 0)}, extra=extra))
    write(tmp_path, "timings.json", make_timings())
    write(tmp_path, "sfx.json", many("step_concrete", 5) + [[1.2, "boing", 0.4]])
    write_wav(os.path.join(str(tmp_path), "audio", "final_audio.wav"), 5.0)
    for args in ([str(tmp_path)], [str(tmp_path), "--json"]):
        code, out = run(args, capsys)
        low = out.lower()
        for w in SECRET_BEAT + [SECRET_SIGN]:
            for token in w.split():
                assert token.lower() not in low, token
        assert "beat 1" in low or '"beat": 1' in low      # numbers are printed


# ------------------------------------------------------------------ audio
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not found")


def test_audio_skipped_line_without_ffmpeg(tmp_path, monkeypatch, capsys):
    write_wav(os.path.join(str(tmp_path), "audio", "mix.wav"), 1.0)
    write(tmp_path, "sfx.json", [])
    monkeypatch.setattr(R.shutil, "which", lambda n: None)
    code, out = run([str(tmp_path)], capsys)
    assert "skipped: ffmpeg not found" in out and code == 0


@needs_ffmpeg
def test_audio_measures(tmp_path):
    wav = os.path.join(str(tmp_path), "a.wav")
    write_wav(wav, 4.0, lead_silence=0.5, tail_silence=0.6)
    tim = dict(words=["a", "b"], times=[[0.5, 0.9], [3.0, 3.3]], duration=4.0)
    a = R.audio_measures(wav, tim)
    assert abs(a["length"] - 4.0) < 0.05
    assert abs(a["silence_head"] - 0.5) < 0.1
    assert abs(a["silence_tail"] - 0.6) < 0.1
    assert a["loudness_lufs"] is not None and a["true_peak_dbtp"] is not None and a["true_peak_dbtp"] < 0
    assert a["covers_last_word"] is True and a["first_word_at_or_after_0"] is True


@needs_ffmpeg
def test_audio_shorter_than_last_word(tmp_path, capsys):
    write_wav(os.path.join(str(tmp_path), "audio", "final_audio.wav"), 4.0)
    write(tmp_path, "sfx.json", [])
    write(tmp_path, "timings.json", dict(words=["a"], times=[[0.5, 3.9]], duration=4.0))
    code, out = run([str(tmp_path)], capsys)
    assert "TOO SHORT, last word cut off" in out        # 4.0 < 3.9 + 0.2
    assert code == 1 and "audio-cuts-last-word" in out and "NOT JUSTIFIED" in out     # a fault, not only a note
    assert "first word starts 0.5s: ok" in out


@needs_ffmpeg
def test_negative_first_word_flagged(tmp_path):
    wav = os.path.join(str(tmp_path), "a.wav")
    write_wav(wav, 3.0)
    a = R.audio_measures(wav, dict(words=["a"], times=[[-0.1, 1.0]], duration=3.0))
    assert a["first_word_at_or_after_0"] is False and a["covers_last_word"] is True


@needs_ffmpeg
def test_runs_as_module(tmp_path):
    write(tmp_path, "sfx.json", [[1, "ding", 0.5]])
    p = subprocess.run([sys.executable, "-m", "studio.engine_sound_report", str(tmp_path)], cwd=ROOT,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    assert p.returncode == 0 and "SOUND REPORT" in p.stdout


# ------------------------------------------------------------------ regressions found in review
def test_wordless_beat_does_not_double_count():
    beats = [dict(text="a b"), dict(text=""), dict(text="c d")]
    tim = dict(words=["a", "b", "c", "d"], times=[[0, .4], [.5, .9], [1, 1.4], [1.5, 1.9]], duration=2.0)
    ev, _ = R.parse_events([[0.2, "x", .5], [1.2, "y", .5]])
    rows = R.per_beat(ev, beats, tim)
    assert sum(r["total"] for r in rows) == 2                    # every sound lands in exactly one beat
    assert [r["total"] for r in rows] == [1, 0, 1]


def test_sound_before_first_beat_is_kept():
    beats = [dict(text="a b"), dict(text="c d")]
    tim = dict(words=["a", "b", "c", "d"], times=[[0, .4], [.5, .9], [1, 1.4], [1.5, 1.9]], duration=2.0)
    ev, _ = R.parse_events([[-1.0, "x", .5]])
    assert R.per_beat(ev, beats, tim)[0]["total"] == 1


def test_explicit_ding_counts_as_a_ding():
    plan = make_plan((2, 2, 2), own={(i, k) for i in range(3) for k in range(2)})
    for b in plan["beats"]:
        for sg in b["signs"]:
            sg["sfx"] = "ding"
    p = R.predict(plan)
    assert p["default_dings"] == 0 and p["total_dings"] == 6
    assert any(g["flag"] == "ding-on-every-sign" for g in R.make_flags([], p, 3, {}))


def test_same_fault_with_another_sign_sound_is_flagged(tmp_path, capsys):
    plan = make_plan((2, 2, 2), own={(i, k) for i in range(3) for k in range(2)})
    write(tmp_path, "plan.json", plan)
    code, out = run([str(tmp_path)], capsys)
    assert code == 1 and "sign-sfx-repeat: 6 signs will play sparkle" in out
    assert run([str(tmp_path), "--justify", "sparkle=the point of the story"], capsys)[0] == 0


def test_one_name_does_not_justify_a_whole_family(tmp_path, capsys):
    write(tmp_path, "sfx.json", many("step_concrete", 3) + many("step_grass", 3, 10))
    assert run([str(tmp_path), "--justify", "step_concrete=x"], capsys)[0] == 1
    assert run([str(tmp_path), "--justify", "step_concrete=x", "--justify", "step_grass=y"], capsys)[0] == 0


def test_bad_sign_sfx_value_is_noted_not_called_a_sound():
    plan = make_plan((1, 0, 0))
    plan["beats"][0]["signs"][0]["sfx"] = None
    p = R.predict(plan)
    assert p["bad_sign_sfx_beats"] == [0] and p["own_sfx_names"] == [] and p["total_dings"] == 0


@pytest.mark.parametrize("plan,tim", [
    ({"beats": None}, None), ([], None), ({"beats": "x"}, None),
    (None, {"words": [], "duration": 2}), (None, {"words": ["a"], "times": [None], "duration": 2}),
    (None, []), (None, {"words": ["a"], "times": [[0, 1]], "duration": "x"})])
def test_malformed_plan_or_timings_exit_2_not_a_traceback(tmp_path, capsys, plan, tim):
    write(tmp_path, "sfx.json", [[1, "x", .5]])
    if plan is not None:
        write(tmp_path, "plan.json", plan)
    if tim is not None:
        write(tmp_path, "timings.json", tim)
    assert R.main([str(tmp_path)]) == 2
    assert "engine_sound_report:" in capsys.readouterr().err


def test_odd_shapes_inside_a_plan_do_not_crash(tmp_path, capsys):
    write(tmp_path, "plan.json", {"beats": [1, "x", {"do": "x", "signs": "y", "sfx": 5},
                                            {"signs": [None, 1, {"sfx": ["a"]}], "do": [None, {"do": "sfx"}]}]})
    assert R.main([str(tmp_path)]) == 0


def test_byte_order_mark_is_accepted(tmp_path, capsys):
    with open(tmp_path / "sfx.json", "wb") as f:
        f.write(b"\xef\xbb\xbf" + json.dumps([[1, "ding", .5]]).encode())
    assert run([str(tmp_path)], capsys)[0] == 0


def test_odd_sound_names_print_on_a_narrow_console(tmp_path, monkeypatch, capsys):
    import io
    write(tmp_path, "sfx.json", [[1, "caf\u00e9_\U0001f600", .5]])
    buf = io.TextIOWrapper(io.BytesIO(), encoding="ascii", errors="strict")
    monkeypatch.setattr(sys, "stdout", buf)
    assert R.main([str(tmp_path)]) == 0


def test_result_is_on_the_first_screen(tmp_path, capsys):
    write(tmp_path, "sfx.json", many("step_concrete", 5))
    out = run([str(tmp_path)], capsys)[1].splitlines()
    assert out[2].startswith("RESULT:") and any(l.strip().startswith("FLAG repeat") for l in out[:6])


@needs_ffmpeg
def test_unreadable_audio_is_a_flag(tmp_path, capsys):
    p = os.path.join(str(tmp_path), "audio", "final_audio.wav")
    os.makedirs(os.path.dirname(p))
    with open(p, "w") as f:
        f.write("junk")
    write(tmp_path, "sfx.json", [])
    code, out = run([str(tmp_path)], capsys)
    assert code == 1 and "audio-unreadable" in out


@needs_ffmpeg
def test_last_word_exactly_at_margin_is_ok(tmp_path):
    wav = os.path.join(str(tmp_path), "a.wav")
    write_wav(wav, 4.1)
    a = R.audio_measures(wav, dict(words=["a"], times=[[0.0, 3.9]], duration=4.1))
    assert a["covers_last_word"] is True


@needs_ffmpeg
def test_loudness_of_a_known_sine(tmp_path):
    import math
    wav = os.path.join(str(tmp_path), "sine.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
        w.writeframes(b"".join(struct.pack("<h", int(16383 * math.sin(2 * math.pi * 1000 * i / 48000)))
                               for i in range(48000 * 4)))
    a = R.audio_measures(wav, None)            # half scale: peak -6.02 dBFS, loudness about -9 LUFS
    assert abs(a["true_peak_dbtp"] + 6.02) < 0.1 and abs(a["loudness_lufs"] + 9.0) < 0.3


@pytest.mark.parametrize("raw", [{"a": 1}, None, [[1, "a", .5], "junk"], [[None, "a"]]])
def test_unreadable_sound_entries_stop_the_run(tmp_path, capsys, raw):
    write(tmp_path, "sfx.json", raw)
    assert R.main([str(tmp_path)]) == 2
    assert "sfx.json" in capsys.readouterr().err
