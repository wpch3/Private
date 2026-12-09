# -*- coding: utf-8 -*-
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from nrbf import read_mod_bin  # noqa: E402
from scan_workshop_mods import (  # noqa: E402
    analyse_gaps,
    classify_mod,
    find_next_configs,
    parse_keyvalues,
    scan_json_findings,
    scan_workshop_details,
)


class NrbfTests(unittest.TestCase):
    def test_real_mcs_mod_bin_sample(self):
        sample = Path(__file__).parent / "fixtures" / "mod_bin_sample.bin"
        data = read_mod_bin(str(sample))
        self.assertEqual("Gloss Mod Manager", data["Title"])
        self.assertEqual(2980361613, data["PublishedFileId"]["m_PublishedFileId"])
        self.assertEqual(["插件"], data["Tags"])
        self.assertTrue(data["IsNeedNext"])


class AcfTests(unittest.TestCase):
    def test_quotes_comments_and_nested_objects(self):
        text = r'''
        "AppWorkshop"
        {
            "appid" "1189490"
            // a comment
            "WorkshopItemDetails"
            {
                "123"
                {
                    "title" "含 \"引号\" 的标题"
                    "description" "第一行\n第二行"
                }
            }
        }
        '''
        data = parse_keyvalues(text)
        item = data["AppWorkshop"]["WorkshopItemDetails"]["123"]
        self.assertEqual('含 "引号" 的标题', item["title"])
        self.assertIn("\n", item["description"])


class WorkshopScanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "workshop" / "content" / "1189490"
        self.root.mkdir(parents=True)
        self.sample = Path(__file__).parent / "fixtures" / "mod_bin_sample.bin"

    def tearDown(self):
        self.temp.cleanup()

    def _acf(self):
        acf = Path(self.temp.name) / "workshop" / "appworkshop_1189490.acf"
        acf.write_text('''"AppWorkshop"
        {
            "appid" "1189490"
            "WorkshopItemsInstalled"
            {
                "2980361613" { "size" "100" "timeupdated" "1700000000" }
                "999999999" { "size" "50" "timeupdated" "1700000001" }
            }
            "WorkshopItemDetails"
            {
                "2980361613"
                {
                    "title" "工坊里的标题"
                    "description" "工坊描述"
                    "timeupdated" "1700000000"
                }
                "999999999" { "title" "未下载项" }
            }
        }''', encoding="utf-8")
        return acf

    def test_scan_uses_nrbf_and_next_metadata(self):
        mod = self.root / "2980361613"
        mod.mkdir()
        shutil.copyfile(self.sample, mod / "mod.bin")
        config = mod / "plugins" / "Next" / "modDemo" / "Config" / "modConfig.json"
        config.parent.mkdir(parents=True)
        config.write_text(json.dumps({
            "Name": "组件显示名",
            "Author": "组件作者",
            "Version": "1.2.3",
            "Description": "组件描述",
        }, ensure_ascii=False), encoding="utf-8")

        details = scan_workshop_details(str(self.root), str(self._acf()))
        self.assertEqual(1, len(details["mods"]))
        item = details["mods"][0]
        self.assertEqual("Gloss Mod Manager", item["name"])
        self.assertEqual("mod.bin (NRBF)", item["name_source"])
        self.assertEqual("工坊里的标题", item["workshop_title"])
        self.assertEqual("组件作者", item["author"])
        self.assertEqual("1.2.3", item["version"])
        self.assertNotEqual(item["steam_id"], item["author"])
        self.assertIn("Next", item["form"])
        self.assertIn("Mod.bin", item["form"])
        self.assertEqual(1, len(item["components"]))
        self.assertEqual(["999999999"], [m["id"] for m in details["missing_items"]])

    def test_bad_mod_bin_does_not_invent_json_metadata(self):
        mod = self.root / "123456789"
        mod.mkdir()
        (mod / "mod.bin").write_bytes(b"this is not JSON or NRBF")
        details = scan_workshop_details(str(self.root), str(self._acf()))
        item = details["mods"][0]
        self.assertIn("解析失败", item["mod_bin_error"])
        self.assertIn("未命名", item["name"])
        self.assertEqual("", item["author"])

    def test_gap_matching_is_not_any_keyword(self):
        mods = [{
            "id": "1", "name": "Skip Combat", "workshop_title": "",
            "author": "", "tags": [], "dependencies": [], "components": [],
            "dlls": [],
        }]
        statuses = {item["name"]: item["status"] for item in analyse_gaps(mods)}
        self.assertEqual("已有", statuses["Skip Combat / 跳过战斗"])
        self.assertEqual("缺失", statuses["自动论道 / 自动结算"])
        self.assertEqual("需自制/编译部署", statuses["内存优化 Mod"])

    def test_classification_avoids_single_character_false_positives(self):
        self.assertEqual("丹器炼制", classify_mod("炼丹MOD", "/tmp/123"))
        self.assertEqual("其他", classify_mod("丹器图鉴", "/tmp/123"))

    def test_json_scan_reports_real_parser_errors(self):
        root = Path(self.temp.name) / "jsoncase"
        config = root / "plugins" / "Next" / "modBad" / "Config"
        config.mkdir(parents=True)
        (config / "bad.json").write_text('{"value": ...}', encoding="utf-8")
        (config / "good.json").write_text('{"value": 1}', encoding="utf-8")
        findings = scan_json_findings(str(root))
        self.assertEqual(1, len(findings))
        self.assertTrue(findings[0]["path"].endswith("bad.json"))
        self.assertIn("JSON 解析失败", findings[0]["error"])

    def test_next_config_accepts_valid_gb18030(self):
        root = Path(self.temp.name) / "jsoncase"
        config = root / "plugins" / "Next" / "modGood" / "Config"
        config.mkdir(parents=True)
        (config / "modConfig.json").write_bytes(
            '{"Name": "觅长生", "Version": "1.0"}'.encode("gb18030"))
        records = find_next_configs(str(root))
        self.assertEqual(1, len(records))
        self.assertFalse(records[0]["parse_error"])
        self.assertEqual("觅长生", records[0]["metadata"]["Name"])

    def test_json_scan_accepts_valid_gb18030(self):
        root = Path(self.temp.name) / "jsoncase"
        config = root / "plugins" / "Next" / "modGood" / "Config"
        config.mkdir(parents=True)
        (config / "good.json").write_bytes('{"名称": "觅长生"}'.encode("gb18030"))
        self.assertEqual([], scan_json_findings(str(root)))

    def test_dll_hash_marks_only_plugins_as_active(self):
        mod = self.root / "123456789"
        (mod / "plugins").mkdir(parents=True)
        (mod / "backup").mkdir()
        (mod / "plugins" / "A.dll").write_bytes(b"plugin")
        (mod / "backup" / "A.dll").write_bytes(b"backup")
        details = scan_workshop_details(str(self.root), hash_files=True)
        records = {item["path"].replace("\\", "/"): item
                   for item in details["mods"][0]["dll_details"]}
        self.assertTrue(records["plugins/A.dll"]["active"])
        self.assertFalse(records["backup/A.dll"]["active"])
        self.assertIn("sha256", records["plugins/A.dll"])
        self.assertNotIn("sha256", records["backup/A.dll"])


if __name__ == "__main__":
    unittest.main()
