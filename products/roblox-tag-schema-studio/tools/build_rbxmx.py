#!/usr/bin/env python3
"""Package SchemaForge Luau sources into a Roblox Studio .rbxmx plugin model."""
import argparse
import pathlib
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "build" / "SchemaForge.rbxmx"


def _prop_str(name, text):
    el = ET.Element("string", name=name)
    el.text = text
    return el


def _prop_protected(name, text):
    el = ET.Element("ProtectedString", name=name)
    el.text = text
    return el


def build_rbxmx(out_path=OUT):
    main_src = (SRC / "PluginMain.server.luau").read_text(encoding="utf-8")
    core_src = (SRC / "SchemaCore.luau").read_text(encoding="utf-8")

    roblox = ET.Element("roblox", version="4")
    folder = ET.SubElement(roblox, "Item", {"class": "Folder", "referent": "RBX0"})
    props_f = ET.SubElement(folder, "Properties")
    props_f.append(_prop_str("Name", "SchemaForge"))

    script_item = ET.SubElement(folder, "Item", {"class": "Script", "referent": "RBX1"})
    props_s = ET.SubElement(script_item, "Properties")
    props_s.append(_prop_str("Name", "SchemaForgeMain"))
    props_s.append(_prop_protected("Source", main_src))

    core_item = ET.SubElement(script_item, "Item", {"class": "ModuleScript", "referent": "RBX2"})
    props_c = ET.SubElement(core_item, "Properties")
    props_c.append(_prop_str("Name", "SchemaCore"))
    props_c.append(_prop_protected("Source", core_src))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(roblox)
    ET.indent(tree, space="  ")
    tree.write(out_path, encoding="utf-8", xml_declaration=True)
    return out_path


def run_studio_test():
    """Run SchemaCore.luau unit assertions inside local RobloxStudioBeta.exe."""
    import os
    versions = pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "Roblox" / "Versions"
    exes = sorted(versions.rglob("RobloxStudioBeta.exe"), key=lambda p: p.stat().st_mtime)
    if not exes:
        raise FileNotFoundError("RobloxStudioBeta.exe not found under %LOCALAPPDATA%\\Roblox\\Versions")
    exe = exes[-1]
    core_src = (SRC / "SchemaCore.luau").read_text(encoding="utf-8")
    assert "return SchemaCore" in core_src
    core_body = core_src.replace("return SchemaCore", "", 1)
    test_body = """
-- Studio unit assertions for SchemaCore
local schema = SchemaCore.inferSchemaFromAttributes("Enemy", { MaxHealth = 100, Speed = 16, IsBoss = false })
assert(schema.tag == "Enemy" and #schema.fields == 3, "inferSchemaFromAttributes failed")
schema.fields[1].minValue = 1 -- IsBoss or MaxHealth check below
for _, f in ipairs(schema.fields) do
    if f.name == "MaxHealth" then f.minValue = 1 end
end

local issues1 = SchemaCore.validateAttributes("p1", "Goblin", schema, { MaxHealth = 0, Speed = "fast" }, { { name = "Drops", className = "IntValue" } })
local kinds = {}
for _, iss in ipairs(issues1) do kinds[iss.kind] = (kinds[iss.kind] or 0) + 1 end
assert(kinds.out_of_range == 1, "expected 1 out_of_range")
assert(kinds.type_mismatch == 1, "expected 1 type_mismatch")
assert(kinds.missing == 1, "expected 1 missing")
assert(kinds.legacy_value == 1, "expected 1 legacy_value")

local typesOut = SchemaCore.generateLuauTypes({ schema })
assert(string.find(typesOut, "export type EnemyAttributes = {", 1, true) ~= nil, "Luau type export failed")
print("SCHEMAFORGE_LUAU_TESTS_PASSED")
"""
    with tempfile.TemporaryDirectory() as tmp:
        td = pathlib.Path(tmp)
        lua = td / "run_tests.lua"
        out_log = td / "run_tests.out.log"
        lua.write_text(core_body + "\n" + test_body, encoding="utf-8")
        subprocess.run(
            [str(exe), "--task", "RunScript", "--runScriptFile", str(lua), "--outputFile", str(out_log), "--quitAfterExecution"],
            check=True,
            timeout=120,
        )
        log_text = out_log.read_text(encoding="utf-8", errors="replace") if out_log.exists() else ""
        if "SCHEMAFORGE_LUAU_TESTS_PASSED" not in log_text:
            raise AssertionError("Studio test did not print SCHEMAFORGE_LUAU_TESTS_PASSED:\n" + log_text[-1500:])
        print("Studio verification PASSED: SCHEMAFORGE_LUAU_TESTS_PASSED")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--studio-test", action="store_true")
    args = ap.parse_args()
    p = build_rbxmx()
    print("built", p)
    if args.studio_test:
        run_studio_test()

