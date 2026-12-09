# -*- coding: utf-8 -*-
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from compare_diagnostics import compare_bundles  # noqa: E402


def _write_bundle(root: Path, messages, audit_count=1, json_findings=None, dll_details=None):
    root.mkdir(parents=True)
    diagnostics = {"counts": {"log_errors": len(messages)}, "versions": {}}
    log_diagnosis = {"by_rule": {"TEST": [[index + 1, message]
                                          for index, message in enumerate(messages)]},
                     "unclassified": []}
    inventory = {"mods": [{"id": "123456789", "dll_details": dll_details or []}],
                 "json_findings": json_findings or []}
    audit = {"assembly_count": audit_count, "errors": [], "warnings": []}
    for name, payload in (("diagnostics.json", diagnostics),
                          ("log-diagnosis.json", log_diagnosis),
                          ("inventory.json", inventory),
                          ("compatibility.json", audit)):
        (root / name).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


class CompareDiagnosticsTests(unittest.TestCase):
    def test_resolved_error_is_static_pass_but_never_verified(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_bundle(root / "before", ["[Error] Bad", "[Error] Bad"])
            _write_bundle(root / "after", ["[Error] Bad"])
            report = compare_bundles(root / "before", root / "after")
            self.assertEqual("static_pass", report["status"])
            self.assertFalse(report["verified"])
            self.assertEqual(1, report["log_errors"]["resolved_signatures"])

    def test_new_signature_with_same_total_is_regression(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_bundle(root / "before", ["[Error] Old"])
            _write_bundle(root / "after", ["[Error] New"])
            report = compare_bundles(root / "before", root / "after")
            self.assertEqual("static_regression", report["status"])
            self.assertEqual(1, report["log_errors"]["increased_signatures"])

    def test_zero_assembly_baseline_is_incomplete(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_bundle(root / "before", [], audit_count=0)
            _write_bundle(root / "after", [], audit_count=2)
            report = compare_bundles(root / "before", root / "after")
            self.assertEqual("static_incomplete", report["status"])

    def test_json_paths_are_compared_by_workshop_id(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            before_path = "D:/Steam/steamapps/workshop/content/1189490/123456789/plugins/Next/a.json"
            after_path = "<WORKSHOP>/123456789/plugins/Next/a.json"
            _write_bundle(root / "before", [], json_findings=[{"path": before_path, "error": "bad"}])
            _write_bundle(root / "after", [], json_findings=[{"path": after_path, "error": "bad"}])
            report = compare_bundles(root / "before", root / "after")
            self.assertEqual([], report["json"]["increased"])
            self.assertEqual([], report["json"]["resolved"])

    def test_target_dll_hash_change_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            _write_bundle(root / "before", [], dll_details=[
                {"path": "plugins/A.dll", "sha256": "a" * 64}])
            _write_bundle(root / "after", [], dll_details=[
                {"path": "plugins/A.dll", "sha256": "b" * 64}])
            report = compare_bundles(root / "before", root / "after", ["123456789"])
            self.assertEqual(["plugins/A.dll"], report["dll_hashes"]["changed"]["123456789"])


if __name__ == "__main__":
    unittest.main()
