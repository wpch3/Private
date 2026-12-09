# -*- coding: utf-8 -*-
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import repair_duplicate_dlls as repair  # noqa: E402
from repair_duplicate_dlls import (  # noqa: E402
    RepairError,
    _load_plan,
    apply_plan,
    inspect_plan,
    rollback_record,
)


class RepairDuplicateDllTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.workshop = self.root / "workshop"
        self.target = self.workshop / "2989270221" / "plugins" / "HH_MaiJiu.dll"
        self.target.parent.mkdir(parents=True)
        self.payload = b"fake-dup-dll"
        self.target.write_bytes(self.payload)
        self.digest = hashlib.sha256(self.payload).hexdigest()
        self.plan_path = self.root / "plan.json"
        self.plan_path.write_text(json.dumps({
            "version": 1,
            "actions": [{
                "workshop_id": "2989270221",
                "relative_path": "plugins/HH_MaiJiu.dll",
                "expected_sha256": self.digest,
                "reason": "test",
            }],
        }), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_dry_run_and_apply_rollback(self):
        plan = _load_plan(self.plan_path)
        inspected = inspect_plan(self.workshop, plan)
        self.assertEqual(self.digest, inspected[0]["sha256"])
        self.assertTrue(self.target.exists())

        result = apply_plan(self.workshop, plan)
        self.assertFalse(self.target.exists())
        disabled = Path(result["actions"][0]["disabled_path"])
        backup = Path(result["actions"][0]["backup_path"])
        self.assertEqual(self.payload, disabled.read_bytes())
        self.assertEqual(self.payload, backup.read_bytes())

        restored = rollback_record(Path(result["record_path"]))
        self.assertEqual([str(self.target)], restored["restored"])
        self.assertEqual(self.payload, self.target.read_bytes())
        self.assertTrue(disabled.exists())

    def test_hash_mismatch_aborts_without_backup(self):
        self.target.write_bytes(b"changed")
        plan = _load_plan(self.plan_path)
        with self.assertRaises(RepairError):
            apply_plan(self.workshop, plan)
        self.assertFalse((self.workshop / ".mcs-backups").exists())

    def test_plan_rejects_parent_path(self):
        self.plan_path.write_text(json.dumps({
            "version": 1,
            "actions": [{
                "workshop_id": "2989270221",
                "relative_path": "../outside.dll",
                "expected_sha256": self.digest,
            }],
        }), encoding="utf-8")
        with self.assertRaises(RepairError):
            _load_plan(self.plan_path)

    def _add_second_action(self, plan):
        second = self.workshop / "3022469099" / "plugins" / "Second.dll"
        second.parent.mkdir(parents=True)
        second.write_bytes(b"second-dup-dll")
        plan["actions"].append({
            "workshop_id": "3022469099",
            "relative_path": "plugins/Second.dll",
            "expected_sha256": hashlib.sha256(b"second-dup-dll").hexdigest(),
            "reason": "test second",
        })
        return second

    def test_backup_failure_does_not_rename_any_target(self):
        plan = _load_plan(self.plan_path)
        second = self._add_second_action(plan)
        original_copy2 = repair.shutil.copy2

        def fail_second_copy(source, destination, *args, **kwargs):
            if str(destination).endswith("Second.dll"):
                raise OSError("simulated backup failure")
            return original_copy2(source, destination, *args, **kwargs)

        with mock.patch.object(repair.shutil, "copy2", side_effect=fail_second_copy):
            with self.assertRaises(OSError):
                apply_plan(self.workshop, plan)

        self.assertTrue(self.target.exists())
        self.assertTrue(second.exists())
        self.assertEqual([], list(self.workshop.rglob("*.mcs-disabled-*")))

    def test_rename_failure_restores_already_renamed_target(self):
        plan = _load_plan(self.plan_path)
        second = self._add_second_action(plan)
        original_replace = repair.os.replace

        def fail_second_rename(source, destination):
            if str(source).endswith("Second.dll"):
                raise OSError("simulated rename failure")
            return original_replace(source, destination)

        with mock.patch.object(repair.os, "replace", side_effect=fail_second_rename):
            with self.assertRaises(RepairError):
                apply_plan(self.workshop, plan)

        self.assertTrue(self.target.exists())
        self.assertTrue(second.exists())
        self.assertEqual([], list(self.workshop.rglob("*.mcs-disabled-*")))

    def test_rollback_preflight_does_not_partially_restore(self):
        plan = _load_plan(self.plan_path)
        second = self._add_second_action(plan)
        result = apply_plan(self.workshop, plan)
        second_record = result["actions"][1]
        Path(second_record["backup_path"]).unlink()

        with self.assertRaises(RepairError):
            rollback_record(Path(result["record_path"]))

        self.assertFalse(self.target.exists())
        self.assertFalse(second.exists())
        self.assertEqual(2, len(list(self.workshop.rglob("*.mcs-disabled-*"))))


if __name__ == "__main__":
    unittest.main()
