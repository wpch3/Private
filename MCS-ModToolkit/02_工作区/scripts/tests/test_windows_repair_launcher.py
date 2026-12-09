# -*- coding: utf-8 -*-
"""Regression tests for the PowerShell launcher, using a disposable workshop."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
LAUNCHER = SCRIPTS / "run_duplicate_repair.ps1"
POWERSHELL = shutil.which("powershell") or shutil.which("pwsh")


class LauncherSourceTests(unittest.TestCase):
    def test_python_invocation_includes_script_before_subcommand(self):
        source = LAUNCHER.read_text(encoding="utf-8-sig")
        self.assertTrue(LAUNCHER.read_bytes().startswith(b"\xef\xbb\xbf"))
        self.assertIn("& $script:PythonExe @script:PythonPrefixArgs $repairScript @PythonArgs", source)


@unittest.skipUnless(POWERSHELL, "PowerShell is not installed")
class LauncherIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="launcher test ")
        self.root = Path(self.temp.name) / "toolkit 中文"
        self.scripts = self.root / "02_工作区" / "scripts"
        self.scripts.mkdir(parents=True)
        shutil.copy2(LAUNCHER, self.scripts)
        shutil.copy2(SCRIPTS / "repair_duplicate_dlls.py", self.scripts)
        plans = self.root / "05_资料库"
        plans.mkdir()
        self.workshop = Path(self.temp.name) / "workshop 中文"
        self.target = self.workshop / "1234567890" / "plugins" / "test.dll"
        self.target.parent.mkdir(parents=True)
        self.payload = b"test DLL, not a real mod"
        self.target.write_bytes(self.payload)
        plan = {"version": 1, "actions": [{
            "workshop_id": "1234567890", "relative_path": "plugins/test.dll",
            "expected_sha256": hashlib.sha256(self.payload).hexdigest(),
        }]}
        (plans / "首批重复DLL修复计划.json").write_text(json.dumps(plan), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_launcher(self, *args, input_text=""):
        command = [POWERSHELL, "-NoProfile"]
        if os.name == "nt":
            command += ["-ExecutionPolicy", "Bypass"]
        command += ["-File", str(self.scripts / LAUNCHER.name), "-Python", sys.executable]
        command += list(args)
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(command, input=input_text, text=True, errors="replace",
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              env=env, timeout=60)

    def test_dry_run_cancel_apply_and_rollback(self):
        common = ["-WorkshopPath", str(self.workshop)]
        dry = self.run_launcher(*common)
        self.assertEqual(0, dry.returncode, dry.stdout)
        self.assertEqual(self.payload, self.target.read_bytes())
        self.assertFalse((self.workshop / ".mcs-backups").exists())

        cancelled = self.run_launcher(*common, "-Apply", input_text="NO\n")
        self.assertEqual(0, cancelled.returncode, cancelled.stdout)
        self.assertEqual(self.payload, self.target.read_bytes())
        self.assertFalse((self.workshop / ".mcs-backups").exists())

        applied = self.run_launcher(*common, "-Apply", input_text="YES\n")
        self.assertEqual(0, applied.returncode, applied.stdout)
        self.assertFalse(self.target.exists())
        records = list((self.workshop / ".mcs-backups").rglob("repair-record.json"))
        self.assertEqual(1, len(records), applied.stdout)

        rolled_back = self.run_launcher("-Rollback", "-RecordPath", str(records[0]))
        self.assertEqual(0, rolled_back.returncode, rolled_back.stdout)
        self.assertEqual(self.payload, self.target.read_bytes())

    def test_hash_mismatch_stops_before_backup_or_rename(self):
        self.target.write_bytes(b"changed")
        result = self.run_launcher("-WorkshopPath", str(self.workshop), "-Apply", input_text="YES\n")
        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertEqual(b"changed", self.target.read_bytes())
        self.assertFalse((self.workshop / ".mcs-backups").exists())


if __name__ == "__main__":
    unittest.main()
