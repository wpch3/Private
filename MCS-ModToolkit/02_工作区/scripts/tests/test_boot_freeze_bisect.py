# -*- coding: utf-8 -*-
"""boot_freeze_bisect.py 的回归测试（不启动游戏、不联网）。"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import boot_freeze_bisect as bfb  # noqa: E402


class ClassifyLogTextTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(bfb.classify_log_text(""), "boot_empty")
        self.assertEqual(bfb.classify_log_text("   \n  "), "boot_empty")

    def test_frozen_boot_is_stalled(self):
        text = (
            "[Message:   BepInEx] Chainloader startup complete\n"
            "[Info   :   Console] 找到了动画资源包\n"
            "[Info   :   Console] 加载ab\n"
        )
        self.assertEqual(bfb.classify_log_text(text, grew_recently=False), "boot_stalled")

    def test_same_tail_but_still_growing_is_loading(self):
        text = (
            "[Message:   BepInEx] Chainloader startup complete\n"
            "[Info   :   Console] 加载ab\n"
        )
        self.assertEqual(bfb.classify_log_text(text, grew_recently=True), "boot_loading")

    def test_menu_marker_is_ok(self):
        text = (
            "[Message:   BepInEx] Chainloader startup complete\n"
            "[Info   :   Console] 加载ab\n"
            "[Info   :   Console] 读取新主界面->bufan.ogg成功\n"
        )
        self.assertEqual(bfb.classify_log_text(text, grew_recently=False), "boot_ok")

    def test_done_marker_is_ok(self):
        text = "[Info   :   Console] 初始化任务5 ResManager初始化 完成 2026/12/6 22:24:56\n"
        self.assertEqual(bfb.classify_log_text(text, grew_recently=False), "boot_ok")

    def test_previous_session_markers_do_not_count(self):
        # 上一次会话成功过、本次会话停在卡点 ⇒ 仍然是 stalled。
        text = (
            "[Info   :   Console] 读取新主界面->bufan.ogg成功\n"
            "[Message:   BepInEx] Chainloader started\n"
            "[Message:   BepInEx] Chainloader startup complete\n"
            "[Info   :   Console] 加载ab\n"
        )
        self.assertEqual(bfb.classify_log_text(text, grew_recently=False), "boot_stalled")

    def test_chainloader_not_finished_is_loading(self):
        text = "[Info   :   BepInEx] Loading [Next 0.9.1]\n"
        self.assertEqual(bfb.classify_log_text(text, grew_recently=False), "boot_loading")


class _FakeDll:
    """最小化的假 DLL：写入非法 PE 头，让元数据解析失败但文件存在。"""

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"MZ" + b"\x00" * 64)


class StateAndDisableTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.item = self.root / "3828802048" / "plugins"
        self.dll = self.item / "MCSPlus.dll"
        _FakeDll(self.dll)
        self.entry = {
            "workshop_id": "3828802048",
            "path": str(self.dll),
            "relative_path": "plugins/MCSPlus.dll",
            "is_framework": False,
            "plugins": [{"guid": "mcsplus.core", "name": "符仙拓展", "version": "0.36.2"}],
            "error": "",
        }

    def tearDown(self):
        self._tmp.cleanup()

    def test_disable_then_enable_roundtrip(self):
        result = bfb.disable_entries(self.root, [self.entry], reason="test")
        self.assertEqual(len(result["disabled"]), 1)
        self.assertFalse(self.dll.exists())
        off = self.dll.with_name(self.dll.name + bfb.OFF_SUFFIX)
        self.assertTrue(off.exists())
        state = bfb.load_state(self.root)
        self.assertEqual(len(state["disabled"]), 1)
        self.assertEqual(state["disabled"][0]["sha256"],
                         bfb.sha256_file(off))
        restored = bfb.enable_entries(self.root, enable_all=True)
        self.assertEqual(len(restored["restored"]), 1)
        self.assertTrue(self.dll.exists())
        self.assertFalse(off.exists())
        self.assertEqual(bfb.load_state(self.root)["disabled"], [])

    def test_disable_is_idempotent_and_safe(self):
        bfb.disable_entries(self.root, [self.entry])
        result = bfb.disable_entries(self.root, [self.entry])
        self.assertEqual(result["disabled"], [])

    def test_enable_preflight_blocks_partial_restore(self):
        bfb.disable_entries(self.root, [self.entry])
        off = self.dll.with_name(self.dll.name + bfb.OFF_SUFFIX)
        # 原路径被占用 ⇒ 预检失败，不发生部分还原。
        _FakeDll(self.dll)
        with self.assertRaises(bfb.BisectError):
            bfb.enable_entries(self.root, enable_all=True)
        self.assertTrue(off.exists())

    def test_framework_entries_are_never_resolved(self):
        entries = [dict(self.entry, is_framework=True, workshop_id="2824349934")]
        hits = bfb.resolve_targets(entries, guids=["mcsplus.core"])
        self.assertEqual(hits, [])
        hits = bfb.resolve_targets(entries, guids=["mcsplus.core"], allow_framework=True)
        self.assertEqual(len(hits), 1)

    def test_scan_plugins_skips_off_and_backup_dirs(self):
        bfb.disable_entries(self.root, [self.entry])
        backup_dir = self.root / "3828802048" / "plugins" / ".mcs-boot-bisect"
        backup_dir.mkdir(parents=True, exist_ok=True)
        _FakeDll(backup_dir / "hidden.dll")
        entries = bfb.scan_plugins(self.root)
        self.assertEqual(entries, [])

    def test_suspect_preset_targets_exist_in_preset(self):
        guids = {item["guid"] for item in bfb.SUSPECT_PRESET}
        self.assertIn("mcsplus.core", guids)
        self.assertIn("chuangxiang.xinjingmood", guids)
        self.assertIn("com.dove.mcs.shentongeditor", guids)


class BisectRoundsTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_bisect_finds_single_culprit(self):
        candidates = []
        for i in range(4):
            item = self.root / str(4000000000 + i) / "plugins" / ("P%d.dll" % i)
            _FakeDll(item)
            candidates.append({
                "workshop_id": str(4000000000 + i),
                "path": str(item),
                "relative_path": "plugins/P%d.dll" % i,
                "is_framework": False,
                "plugins": [{"guid": "g%d" % i, "name": "P%d" % i, "version": "1"}],
                "error": "",
            })
        culprit = candidates[2]["path"]

        def tester():
            # 只要肇事者仍处于启用状态（文件存在）就判 stalled，否则 ok。
            verdict = "boot_stalled" if Path(culprit).exists() else "boot_ok"
            return {"verdict": verdict}

        result = bfb.bisect_rounds(self.root, candidates, True, tester)
        self.assertEqual(result["suspect"]["path"], culprit)
        # 二分结束后现场应全部还原。
        for cand in candidates:
            self.assertTrue(Path(cand["path"]).exists())
        self.assertEqual(bfb.load_state(self.root)["disabled"], [])

    def test_bisect_refuses_ambiguous_verdict(self):
        candidates = []
        for i in range(2):
            item = self.root / str(4100000000 + i) / "plugins" / ("Q%d.dll" % i)
            _FakeDll(item)
            candidates.append({
                "workshop_id": str(4100000000 + i),
                "path": str(item),
                "relative_path": "plugins/Q%d.dll" % i,
                "is_framework": False,
                "plugins": [{"guid": "q%d" % i, "name": "Q%d" % i, "version": "1"}],
                "error": "",
            })

        def tester():
            return {"verdict": "timeout"}

        with self.assertRaises(bfb.BisectError):
            bfb.bisect_rounds(self.root, candidates, True, tester)


class PlanFileTest(unittest.TestCase):
    def test_suspect_plan_json_is_valid(self):
        plan_path = Path(__file__).resolve().parents[2] / "05_资料库" / "启动卡死嫌疑修复计划.json"
        if not plan_path.exists():  # 布局变化时跳过而不是误报
            self.skipTest("plan file missing: {0}".format(plan_path))
        plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
        self.assertEqual(plan["version"], 1)
        self.assertGreaterEqual(len(plan["suspects"]), 3)
        guids = {item["guid"] for item in plan["suspects"]}
        self.assertEqual(guids, {item["guid"] for item in bfb.SUSPECT_PRESET})


if __name__ == "__main__":
    unittest.main()
