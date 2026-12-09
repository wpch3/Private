# -*- coding: utf-8 -*-
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from evidence_transfer import (  # noqa: E402
    TransferError,
    merge_parts,
    split_file,
    verify_file,
)


class EvidenceTransferTests(unittest.TestCase):
    def test_split_merge_round_trip_and_verify(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "evidence.zip"
            payload = (b"mcs-evidence\x00\xff" * 180000) + b"tail"
            source.write_bytes(payload)
            expected = verify_file(source, hashlib.sha256(payload).hexdigest())

            result = split_file(source, root / "parts", chunk_mb=1)
            self.assertEqual(expected["sha256"], result["input_sha256"])
            self.assertGreater(result["chunk_count"], 1)
            manifest_path = Path(result["manifest"])
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(source.name, manifest["input_name"])
            self.assertTrue(all(Path(item["name"]).name == item["name"]
                                for item in manifest["chunks"]))

            output = root / "merged.zip"
            merged = merge_parts(manifest_path, output)
            self.assertEqual(payload, output.read_bytes())
            self.assertEqual(expected["sha256"], merged["sha256"])
            self.assertEqual(expected["size"], merged["size"])

    def test_tampered_chunk_is_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "evidence.zip"
            source.write_bytes(b"a" * (1024 * 1024 + 17))
            result = split_file(source, root / "parts", chunk_mb=1)
            manifest_path = Path(result["manifest"])
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            first = root / "parts" / manifest["chunks"][0]["name"]
            with first.open("r+b") as handle:
                handle.write(b"b")
            output = root / "merged.zip"
            with self.assertRaises(TransferError):
                merge_parts(manifest_path, output)
            self.assertFalse(output.exists())

    def test_verify_rejects_wrong_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "evidence.zip"
            source.write_bytes(b"evidence")
            with self.assertRaises(TransferError):
                verify_file(source, "0" * 64)

    def test_manifest_rejects_parent_path(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest = root / "bad.parts.json"
            manifest.write_text(json.dumps({
                "version": 1,
                "input_name": "evidence.zip",
                "input_size": 1,
                "input_sha256": "0" * 64,
                "chunks": [{"name": "../escape.part", "size": 1, "sha256": "0" * 64}],
            }), encoding="utf-8")
            with self.assertRaises(TransferError):
                merge_parts(manifest, root / "out.zip")


if __name__ == "__main__":
    unittest.main()
