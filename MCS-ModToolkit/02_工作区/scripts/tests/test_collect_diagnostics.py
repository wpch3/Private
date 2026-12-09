# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from build_repair_queue import build_repair_queue  # noqa: E402
from collect_diagnostics import collect_diagnostics  # noqa: E402
from compatibility_audit import audit_plugins  # noqa: E402
from diagnose_log import diagnose, extract_mod_ids  # noqa: E402
from fetch_references import _verify_manifest  # noqa: E402
from repair_next_json import repair_json_file, scan_and_repair  # noqa: E402
from test_tools import _minimal_plugin_dll  # noqa: E402


class CollectDiagnosticsTests(unittest.TestCase):
    def test_json_repair_is_dry_run_then_backed_up(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            config = root / "plugins" / "Next" / "modDemo" / "Config"
            config.mkdir(parents=True)
            path = config / "modConfig.json"
            path.write_text('{"Name": "Demo", "Settings": [1,],}', encoding="utf-8")
            preview = scan_and_repair(root, apply=False)
            self.assertEqual(1, preview["counts"].get("repair"))
            self.assertFalse(preview["records"][0]["applied"])
            self.assertIn("[1,]", path.read_text(encoding="utf-8"))
            applied = scan_and_repair(root, apply=True)
            self.assertTrue(applied["records"][0]["applied"])
            self.assertEqual({"Name": "Demo", "Settings": [1]},
                             json.loads(path.read_text(encoding="utf-8")))
            self.assertTrue(Path(applied["records"][0]["backup"]).is_file())

    def test_json_repair_reencodes_gbk_and_leaves_placeholders(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            good = root / "gbk.json"
            good.write_bytes('{"名称": "觅长生"}'.encode("gb18030"))
            self.assertEqual("repair", repair_json_file(good)["action"])
            placeholder = root / "placeholder.json"
            placeholder.write_text('{"Value": "..."}', encoding="utf-8")
            self.assertEqual("manual", repair_json_file(placeholder)["action"])
            placeholder.write_text('{"Values": ["..."]}', encoding="utf-8")
            self.assertEqual("manual", repair_json_file(placeholder)["action"])

    def test_workshop_audit_includes_active_mod_dlls(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            workshop = root / "workshop"
            plugins = root / "empty_plugins"
            plugins.mkdir()
            for mod_id in ["111111111", "222222222"]:
                path = workshop / mod_id / "plugins" / "Same.dll"
                path.parent.mkdir(parents=True)
                path.write_bytes(_minimal_plugin_dll())
            result = audit_plugins(plugins, workshop_root=workshop)
            self.assertEqual(2, result["assembly_count"])
            self.assertEqual({"111111111", "222222222"},
                             {item["workshop_id"] for item in result["assemblies"]})
            self.assertTrue(any("Same.dll" in error and "副本" in error
                                for error in result["errors"]))

    def test_plugin_failure_count_excludes_type_resolution_lines(self):
        with tempfile.TemporaryDirectory() as temp:
            log = Path(temp) / "LogOutput.log"
            log.write_text("[Error] Could not load [Bad 1.0]\n"
                           "[Error] Could not load type of field 'X'\n", encoding="utf-8")
            result = diagnose(str(log))
            self.assertEqual(1, result["could_not_load"])

    def test_reference_manifest_detects_changed_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "reference.md").write_text("pinned", encoding="utf-8")
            (root / "manifest.json").write_text(json.dumps({"records": [{
                "relative_path": "reference.md",
                "sha256": "3fab5c181bd28a09b64397df76ae2bfaf1eac182979b5fdb7a342858004f36af",
            }]}), encoding="utf-8")
            self.assertEqual(0, _verify_manifest(root))
            (root / "reference.md").write_text("changed", encoding="utf-8")
            self.assertEqual(1, _verify_manifest(root))

    def test_extract_mod_ids_accepts_windows_and_posix_paths(self):
        text = (r'C:\Steam\steamapps\workshop\content\1189490\2824845357\Next.dll '
                r'/home/user/Steam/steamapps/workshop/content/1189490/123456789/plugin.dll')
        self.assertEqual(["123456789", "2824845357"], extract_mod_ids(text))

    def test_bundle_sanitizes_paths_and_contains_only_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            game = root / "Game"
            bepinex = game / "BepInEx"
            managed = game / "Game_Data" / "Managed"
            workshop = root / "steamapps" / "workshop" / "content" / "1189490"
            for path in [bepinex / "plugins", managed, workshop / "2824845357"]:
                path.mkdir(parents=True)
            (bepinex / "plugins" / "TestPlugin.dll").write_bytes(_minimal_plugin_dll())
            (workshop / "2824845357" / "plugins").mkdir(parents=True)
            (workshop / "2824845357" / "plugins" / "Next.dll").write_bytes(_minimal_plugin_dll())
            (managed / "Assembly-CSharp.dll").write_bytes(_minimal_plugin_dll())
            log = bepinex / "LogOutput.log"
            log.write_text("Loading [Next 0.9.1]\n[Error] Failed " +
                           str(bepinex / "plugins") + " 76561198000000000\n", encoding="utf-8")
            output = root / "out"
            result = collect_diagnostics(game, bepinex, workshop, managed, output,
                                         check_references=False)
            self.assertEqual(1, result["counts"]["workshop_mods"])
            self.assertEqual(2, result["counts"]["audited_assemblies"])
            self.assertEqual("0.9.1", result["versions"]["Next"]["runtime_version"])
            self.assertNotIn("error", result["versions"]["Next"])
            self.assertGreaterEqual(result["counts"]["log_errors"], 1)
            inventory = (output / "inventory.json").read_text(encoding="utf-8")
            self.assertIn("<BEPINEX>", (output / "LogOutput.sanitized.log").read_text(encoding="utf-8"))
            self.assertNotIn(str(bepinex), inventory)
            self.assertNotIn(str(output), (output / "log-diagnosis.md").read_text(encoding="utf-8"))
            self.assertNotIn("76561198000000000", (output / "LogOutput.sanitized.log").read_text(encoding="utf-8"))
            names = {path.name for path in output.iterdir()}
            self.assertIn("summary.md", names)
            self.assertIn("manifest.json", names)
            self.assertFalse(any(name.lower().endswith(".dll") for name in names))
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(manifest["files"])
            queue = build_repair_queue(output)
            self.assertEqual(1, queue["summary"]["total_mods"])
            self.assertEqual(1, queue["summary"]["unverified_mods"] +
                             queue["summary"]["affected_mods"])
            self.assertGreaterEqual(queue["summary"]["issue_count"], 1)
            self.assertIn("repair-queue.md", names)

    def test_queue_keeps_every_mod_and_marks_missing_items(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "diagnostics.json").write_text(json.dumps({"versions": {}}), encoding="utf-8")
            (root / "inventory.json").write_text(json.dumps({
                "root": "C:/Users/Alice/workshop/1189490",
                "mods": [{"id": "111111111", "name": "A", "form": "Next", "is_next": True,
                          "dependencies": ["333333333", "999999999"],
                          "dll_details": [{"path": "plugins/HH_MaiJiu.dll", "active": True,
                                           "sha256": "a" * 64}]},
                         {"id": "222222222", "name": "B", "form": "DLL", "dlls": ["B.dll"],
                          "dll_details": [{"path": "plugins/HH_MaiJiu.dll", "active": True,
                                           "sha256": "b" * 64}]}],
                "missing_items": [{"id": "333333333", "title": "C"}],
                "json_findings": [{"path": "C:/Users/Alice/workshop/1189490/111111111/Config/bad.json",
                                   "error": "JSON 解析失败"}],
            }), encoding="utf-8")
            queue = build_repair_queue(root)
            self.assertEqual(3, queue["summary"]["total_mods"])
            self.assertEqual(1, queue["summary"]["missing_mods"])
            statuses = {mod["id"]: mod["status"] for mod in queue["mods"]}
            self.assertEqual("affected", statuses["111111111"])
            self.assertEqual("affected", statuses["222222222"])
            self.assertEqual("missing", statuses["333333333"])
            self.assertTrue(any(issue["category"] == "数据/JSON（严格校验）" and
                                issue["workshop_id"] == "111111111" for issue in queue["issues"]))
            self.assertNotIn("Alice", json.dumps(queue, ensure_ascii=False))
            dependency_evidence = [issue["evidence"][0] for issue in queue["issues"]
                                   if issue["category"] == "前置/依赖"]
            self.assertTrue(any("333333333" in evidence for evidence in dependency_evidence))
            self.assertTrue(any("999999999" in evidence for evidence in dependency_evidence))
            self.assertTrue(any(issue["category"] == "冲突/重复 DLL" and
                                issue["priority"] == "P0" for issue in queue["issues"]))


if __name__ == "__main__":
    unittest.main()
