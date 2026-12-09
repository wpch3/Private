# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from package_mod_evidence import package_mods  # noqa: E402


class PackageModEvidenceTests(unittest.TestCase):
    def test_package_uses_relative_paths_and_hashes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            workshop = root / "workshop"
            mod = workshop / "123456789"
            (mod / "plugins").mkdir(parents=True)
            (mod / "plugins" / "A.dll").write_bytes(b"plugin")
            (mod / "mod.bin").write_bytes(b"nrbf")
            (mod / ".mcs-backups").mkdir()
            (mod / ".mcs-backups" / "old.dll").write_bytes(b"old")
            outside = root / "secret.txt"
            outside.write_text("secret", encoding="utf-8")
            try:
                (mod / "plugins" / "link.dll").symlink_to(outside)
            except OSError:
                pass
            output = root / "evidence.zip"
            result = package_mods(workshop, ["123456789"], output)
            self.assertEqual(2, result["included_files"])
            self.assertEqual(64, len(result["sha256"]))
            with zipfile.ZipFile(output) as archive:
                names = archive.namelist()
                self.assertIn("mod-evidence/123456789/plugins/A.dll", names)
                self.assertIn("mod-evidence/123456789/mod.bin", names)
                self.assertFalse(any("secret.txt" in name or "old.dll" in name for name in names))
                manifest = json.loads(archive.read("mod-evidence/manifest.json"))
                self.assertEqual(2, manifest["included_files"])
                self.assertTrue(all(not record["path"].startswith("/") for record in manifest["files"]))

    def test_large_file_is_skipped_with_reason(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            mod = root / "workshop" / "123456789"
            mod.mkdir(parents=True)
            (mod / "big.bin").write_bytes(b"x" * 2048)
            result = package_mods(root / "workshop", ["123456789"], root / "evidence.zip",
                                  max_file_mb=0.001, max_total_mb=1)
            self.assertEqual(0, result["included_files"])
            with zipfile.ZipFile(root / "evidence.zip") as archive:
                manifest = json.loads(archive.read("mod-evidence/manifest.json"))
                self.assertIn("超过", manifest["files"][0]["reason"])

    def test_log_excerpt_is_sanitized(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            mod = root / "workshop" / "123456789"
            mod.mkdir(parents=True)
            (mod / "mod.bin").write_bytes(b"nrbf")
            log = root / "LogOutput.log"
            log.write_text("noise\nLoading 123456789 C:\\Users\\Alice\\Mod 76561198000000000\n",
                           encoding="utf-8")
            package_mods(root / "workshop", ["123456789"], root / "evidence.zip", log)
            with zipfile.ZipFile(root / "evidence.zip") as archive:
                excerpt = archive.read("mod-evidence/log-excerpt.txt").decode("utf-8")
                self.assertIn("123456789", excerpt)
                self.assertIn("<USER>", excerpt)
                self.assertIn("<STEAMID64>", excerpt)
                self.assertNotIn("Alice", excerpt)

    def test_invalid_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "workshop").mkdir()
            with self.assertRaises(ValueError):
                package_mods(root / "workshop", ["../escape"], root / "evidence.zip")


if __name__ == "__main__":
    unittest.main()
