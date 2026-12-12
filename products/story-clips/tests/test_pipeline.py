"""Tests for studio.idle_audit and studio.pipeline."""
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studio import idle_audit, pipeline  # noqa: E402

DATA = ROOT / "tests" / "data"


class IdleAuditTests(unittest.TestCase):
    def test_detects_idle_long_shot_and_clears_active_shot(self):
        plan = {
            "cast": {"hero": "alex"},
            "beats": [
                {
                    "text": "one two three four five six seven eight",
                    "set": "park",
                    "place": {"hero": [0, 0, 0]},
                    "do": [{"who": "hero", "do": "face", "face": "happy", "at": "w0-0.5"}],
                    "shots": [{"at": 0, "on": "hero", "size": "medium", "move": "hold"}],
                },
                {
                    "text": "one two three four five six seven eight",
                    "set": "park",
                    "place": {"hero": [0, 0, 0]},
                    "do": [
                        {"who": "hero", "do": "face", "face": "happy", "at": "w0-0.5"},
                        {"who": "hero", "do": "wave", "at": "w3"},
                    ],
                    "shots": [{"at": 0, "on": "hero", "size": "medium", "move": "hold"}],
                },
            ],
        }
        findings = idle_audit.audit_plan(plan, timings=None, floor=2.0)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["beat"], 0)
        self.assertEqual(findings[0]["shot"], 1)


class PipelineTests(unittest.TestCase):
    def test_preflight_on_taster_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = pathlib.Path(tmp)
            (td / "plan.json").write_text((DATA / "taster_plan.json").read_text(encoding="utf-8"), encoding="utf-8")
            (td / "timings.json").write_text((DATA / "taster_timings.json").read_text(encoding="utf-8"), encoding="utf-8")
            res = pipeline.run_preflight(td, run_engine_check=False)
            self.assertIn("plan_lint", res)
            self.assertIn("idle_audit", res)
            self.assertTrue(res["sound_check_valid"])

    def test_export_pack_writes_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = pathlib.Path(tmp)
            clip = td / "ep2"
            out = td / "out"
            clip.mkdir()
            (clip / "out.mp4").write_bytes(b"fake-mp4")
            res = pipeline.write_export_pack(clip, "The Gold Badge", "In this school, the smartest kid disappears.", out_dir=out)
            self.assertTrue(res["video_copied"])
            self.assertTrue((out / "ep2.mp4").exists())
            text = (out / "upload_pack.md").read_text(encoding="utf-8")
            self.assertIn("The Gold Badge", text)
            self.assertIn("Not made for kids", text)


if __name__ == "__main__":
    unittest.main()
