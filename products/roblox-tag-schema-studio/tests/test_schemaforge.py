"""Verification tests for SchemaForge plugin packaging and structure."""
import pathlib
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_rbxmx  # noqa: E402


class SchemaForgeBuildTests(unittest.TestCase):
    def test_builds_valid_rbxmx_with_embedded_luau_modules(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "SchemaForge.rbxmx"
            built = build_rbxmx.build_rbxmx(out)
            self.assertTrue(built.exists())
            tree = ET.parse(built)
            root = tree.getroot()
            self.assertEqual(root.tag, "roblox")
            items = root.findall(".//Item")
            classes = [i.attrib["class"] for i in items]
            self.assertEqual(classes, ["Folder", "Script", "ModuleScript"])
            sources = [s.text for s in root.findall(".//ProtectedString[@name='Source']")]
            self.assertEqual(len(sources), 2)
            self.assertIn("DockWidgetPluginGui", sources[0])
            self.assertIn("validateAttributes", sources[1])


if __name__ == "__main__":
    unittest.main()
