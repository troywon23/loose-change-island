"""Tests for tools/snapshot_check.py. Run: python3 -m pytest -q tools/test_snapshot_check.py"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import snapshot_check as S

SECRET = "the lighthouse keeper counted nine grey boats before the storm came in"


def snap(text, cid="bus", did="m1-ceo"):
    return {"collections": {cid: [{"id": did, "data": {"text": text}}]}}


def test_clean_snapshot_passes():
    assert S.check(snap("Paige filed the minutes and went home."), [SECRET]) == []


def test_quoted_private_words_are_caught_without_being_printed():
    problems = S.check(snap("He said the keeper counted nine grey boats before the storm."), [SECRET])
    assert len(problems) == 1 and "bus/m1-ceo" in problems[0]
    assert "grey boats" not in problems[0]


def test_allow_passes_a_known_record():
    s = snap("counted nine grey boats before the storm", did="m2-owner")
    assert S.check(s, [SECRET], allow={"m2-owner"}) == []


def test_files_collection_base64_email_and_paths_fail():
    assert S.check({"collections": {"files": []}})
    assert S.check(snap("A" * 240))
    assert S.check(snap("write to someone@example.com"))
    assert S.check(snap("saved in C:\\Users\\somebody\\clips"))
    assert S.check(snap("the container path /home/user/repo is fine")) == []
