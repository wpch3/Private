# -*- coding: utf-8 -*-
import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from build_mods import (  # noqa: E402
    deploy_one,
    discover_bepinex,
    discover_game_path,
    discover_managed,
)
from compatibility_audit import audit_plugins  # noqa: E402
from dotnet_metadata import MetadataError, _ClrMetadata, read_assembly_metadata  # noqa: E402
from nrbf import NRBFParser, NRBFError  # noqa: E402


def _align(value, alignment):
    return (value + alignment - 1) & ~(alignment - 1)


def _minimal_plugin_dll():
    """Build a tiny valid PE/CLI file with BepInPlugin/BepInDependency attributes.

    This is test data, not a loadable plugin: the method bodies are absent.
    It exercises the metadata reader without requiring .NET/Mono in CI.
    """
    strings = bytearray(b"\0")

    def s(value):
        index = len(strings)
        strings.extend(value.encode("utf-8") + b"\0")
        return index

    name_module = s("Test.dll")
    name_module_type = s("<Module>")
    namespace_bep = s("BepInEx")
    name_plugin_attr = s("BepInPlugin")
    name_dependency_attr = s("BepInDependency")
    name_ctor = s(".ctor")
    name_assembly = s("TestPlugin")
    name_ref = s("BepInEx")

    blobs = bytearray(b"\0")

    def b(value):
        index = len(blobs)
        blobs.append(len(value))
        blobs.extend(value)
        return index

    signature = b(b"\x20\x03\x01")
    attribute = bytearray(b"\x01\x00")
    for value in ("mcs.test", "Test Plugin", "1.0.0.0"):
        raw = value.encode("utf-8")
        attribute.append(len(raw))
        attribute.extend(raw)
    attribute.extend(b"\x00\x00")  # named argument count
    attribute_blob = b(bytes(attribute))
    dependency_attribute = bytearray(b"\x01\x00")
    dependency_name = b"mcs.dependency"
    dependency_attribute.append(len(dependency_name))
    dependency_attribute.extend(dependency_name)
    dependency_attribute.extend(b"\x00\x00")
    dependency_blob = b(bytes(dependency_attribute))

    def row_module():
        return struct.pack("<HHHHH", 0, name_module, 0, 0, 0)

    def row_typeref(name_index):
        # ResolutionScope: AssemblyRef (tag 2), first row.
        return struct.pack("<HHH", (1 << 2) | 2, name_index, namespace_bep)

    def row_typedef():
        return struct.pack("<IHHHHH", 0, name_module_type, 0, 0, 0, 0)

    def row_memberref(type_row):
        # MemberRefParent: TypeRef (tag 1); coded row indices are one-based.
        return struct.pack("<HHH", (type_row << 3) | 1, name_ctor, signature)

    def row_custom_attribute(member_row, blob_index):
        # Parent TypeDef tag 3, row 1; CustomAttributeType uses three tag
        # bits and MemberRef has tag 3.
        return struct.pack("<HHH", (1 << 5) | 3, (member_row << 3) | 3, blob_index)

    def row_assembly():
        return struct.pack("<IHHHHIHHH", 0x8004, 1, 2, 3, 4, 0, 0,
                           name_assembly, 0)

    def row_assemblyref():
        return struct.pack("<HHHHIHHHH", 5, 0, 0, 0, 0, 0, name_ref, 0, 0)

    table_rows = [
        (0, [row_module()]),
        (1, [row_typeref(name_plugin_attr), row_typeref(name_dependency_attr)]),
        (2, [row_typedef()]),
        (10, [row_memberref(1), row_memberref(2)]),
        (12, [row_custom_attribute(1, attribute_blob),
              row_custom_attribute(2, dependency_blob)]),
        (32, [row_assembly()]),
        (35, [row_assemblyref()]),
    ]
    valid = sum(1 << table for table, _ in table_rows)
    tables = bytearray(struct.pack("<IBBBBQQ", 0, 2, 0, 0, 0, valid, 0))
    tables.extend(b"".join(struct.pack("<I", len(rows)) for _, rows in table_rows))
    for _, rows in table_rows:
        for row in rows:
            tables.extend(row)

    streams = [("#~", bytes(tables)), ("#Strings", bytes(strings)),
               ("#Blob", bytes(blobs))]
    version = b"v4.0.30319\0\0"
    prefix = bytearray(b"BSJB" + struct.pack("<HHII", 1, 1, 0, len(version)))
    prefix.extend(version)
    prefix.extend(b"\0" * (_align(len(prefix), 4) - len(prefix)))
    prefix.extend(struct.pack("<HH", 0, len(streams)))
    headers_size = sum(8 + _align(len(name.encode("ascii")) + 1, 4)
                       for name, _ in streams)
    data_offset = len(prefix) + headers_size
    payload = bytearray()
    for name, content in streams:
        prefix.extend(struct.pack("<II", data_offset + len(payload), len(content)))
        prefix.extend(name.encode("ascii") + b"\0")
        prefix.extend(b"\0" * (_align(len(name) + 1, 4) - len(name) - 1))
        payload.extend(content)
    metadata = bytes(prefix + payload)

    file_size = 0x200
    cli = bytearray(72)
    struct.pack_into("<IHH", cli, 0, 72, 2, 5)
    struct.pack_into("<II", cli, 8, 0x2000 + 72, len(metadata))
    section_data = bytes(cli) + metadata
    raw_size = _align(len(section_data), 0x200)
    file_size += raw_size

    image = bytearray(file_size)
    image[:2] = b"MZ"
    struct.pack_into("<I", image, 0x3C, 0x80)
    image[0x80:0x84] = b"PE\0\0"
    struct.pack_into("<HHIIIHH", image, 0x84, 0x14C, 1, 0, 0, 0, 0xE0, 0x2102)
    optional = 0x98
    struct.pack_into("<H", image, optional, 0x10B)
    struct.pack_into("<III", image, optional + 32, 0x2000, 0x200, 0x2000)
    struct.pack_into("<H", image, optional + 68, 3)
    struct.pack_into("<I", image, optional + 92, 16)
    struct.pack_into("<II", image, optional + 96 + 14 * 8, 0x2000, 72)
    section = optional + 0xE0
    image[section:section + 8] = b".text\0\0\0"
    struct.pack_into("<IIII", image, section + 8, len(section_data), 0x2000,
                     raw_size, 0x200)
    image[0x200:0x200 + len(section_data)] = section_data
    return bytes(image)


class MetadataReaderTests(unittest.TestCase):
    def test_compressed_unsigned_integer_lengths(self):
        self.assertEqual((0x7F, 1), _ClrMetadata._compressed_length(b"\x7f", 0))
        self.assertEqual((0x3FFF, 2), _ClrMetadata._compressed_length(b"\xbf\xff", 0))
        self.assertEqual((0x400000, 4),
                         _ClrMetadata._compressed_length(b"\xc0\x40\x00\x00", 0))
        self.assertEqual((0x1FFFFFFF, 4),
                         _ClrMetadata._compressed_length(b"\xdf\xff\xff\xff", 0))

    def test_metadata_table_row_sizes_follow_ecma335(self):
        metadata = _ClrMetadata.__new__(_ClrMetadata)
        metadata.string_size = 2
        metadata.guid_size = 2
        metadata.blob_size = 2
        metadata.rows = {2: 1, 6: 10000, 10: 1, 35: 1, 42: 1}
        # CustomAttributeType uses three tag bits.  With 10000 MethodDef
        # rows its coded index is four bytes, so the row is 4 + 4 + 2.
        self.assertEqual(10, metadata._row_size(12))
        self.assertEqual(12, metadata._row_size(34))  # AssemblyOS
        self.assertEqual(14, metadata._row_size(37))  # AssemblyRefOS
        self.assertEqual(4, metadata._row_size(41))  # NestedClass
        self.assertEqual(8, metadata._row_size(42))  # GenericParam
        self.assertEqual(4, metadata._row_size(44))  # GenericParamConstraint
        # TypeDefOrRef uses TypeDef/TypeRef/TypeSpec with two tag bits.  A
        # TypeSpec-heavy assembly therefore needs a four-byte coded index;
        # using MethodDef here computes the wrong row size.
        metadata.rows[27] = 16384
        metadata.rows[6] = 1
        self.assertEqual(6, metadata._row_size(44))

    def test_reads_synthetic_bepinex_plugin_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "TestPlugin.dll"
            path.write_bytes(_minimal_plugin_dll())
            metadata = read_assembly_metadata(path)
        self.assertEqual("TestPlugin", metadata.name)
        self.assertEqual("1.2.3.4", metadata.version)
        self.assertEqual(["BepInEx"], metadata.references)
        self.assertEqual([{"guid": "mcs.test", "name": "Test Plugin",
                           "version": "1.0.0.0"}], metadata.plugins)
        self.assertEqual(["mcs.dependency"], metadata.dependencies)

    def test_malformed_dll_is_reported_not_executed(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "broken.dll"
            path.write_bytes(b"not a PE file")
            with self.assertRaises(MetadataError):
                read_assembly_metadata(path)
            result = audit_plugins(Path(temp))
        self.assertEqual(1, len(result["errors"]))
        self.assertIn("无法读取", result["errors"][0])

    def test_audit_detects_duplicate_file_names(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a").mkdir()
            (root / "b").mkdir()
            (root / "a" / "Same.dll").write_bytes(b"bad")
            (root / "b" / "Same.dll").write_bytes(b"bad")
            result = audit_plugins(root)
        self.assertTrue(any("同名 DLL" in message for message in result["errors"]))


class NrbfSafetyTests(unittest.TestCase):
    def test_record_limit_is_enforced(self):
        data = b"\x00" + struct.pack("<iiii", 1, 1, 1, 0) + b"\x0b"
        with self.assertRaises(NRBFError):
            NRBFParser(data + data, max_records=1).parse()

    def test_truncated_stream_is_rejected(self):
        with self.assertRaises(NRBFError):
            NRBFParser(b"\x00\x01").parse()


class BuildToolTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.game = self.root / "Game"
        self.managed = self.game / "Game_Data" / "Managed"
        self.managed.mkdir(parents=True)
        for name in ("Assembly-CSharp.dll", "UnityEngine.dll",
                     "UnityEngine.CoreModule.dll", "UnityEngine.UI.dll",
                     "Newtonsoft.Json.dll"):
            (self.managed / name).write_bytes(b"test reference")
        self.bepinex = self.root / "BepInEx"
        (self.bepinex / "core").mkdir(parents=True)
        for name in ("BepInEx.dll", "0Harmony.dll"):
            (self.bepinex / "core" / name).write_bytes(b"test reference")
        self.compiler = self.root / "dotnet"
        self.compiler.write_text("#!/bin/sh\necho fake\n", encoding="utf-8")
        self.compiler.chmod(0o755)

    def tearDown(self):
        self.temp.cleanup()

    def test_path_discovery_with_explicit_paths(self):
        self.assertEqual(self.game.resolve(), discover_game_path(str(self.game)))
        self.assertEqual(self.bepinex.resolve(), discover_bepinex(self.game, str(self.bepinex)))
        self.assertEqual(self.managed.resolve(), discover_managed(self.game))

    def test_dry_run_build_does_not_require_real_compiler(self):
        import build_mods
        output = self.root / "out"
        code = build_mods.main([
            "build", "--game-path", str(self.game),
            "--bepinex-path", str(self.bepinex),
            "--managed-path", str(self.managed),
            "--compiler", str(self.compiler), "--mod", "memory",
            "--output-dir", str(output), "--dry-run",
        ])
        self.assertEqual(0, code)
        self.assertTrue(output.is_dir())
        self.assertFalse((output / "McsMemoryOptimizer.dll").exists())

    def test_deploy_backs_up_existing_dll(self):
        source = self.root / "McsMemoryOptimizer.dll"
        source.write_bytes(b"new")
        plugins = self.bepinex / "plugins"
        plugins.mkdir()
        (plugins / source.name).write_bytes(b"old")
        target = deploy_one(source, self.bepinex)
        self.assertEqual(b"new", target.read_bytes())
        backups = list((plugins / ".mcs-backups").glob("*/McsMemoryOptimizer.dll"))
        self.assertEqual(1, len(backups))
        self.assertEqual(b"old", backups[0].read_bytes())

    def test_deploy_dry_run_does_not_create_directories(self):
        source = self.root / "McsMemoryOptimizer.dll"
        source.write_bytes(b"new")
        target = deploy_one(source, self.bepinex, dry_run=True)
        self.assertEqual(self.bepinex / "plugins" / source.name, target)
        self.assertFalse((self.bepinex / "plugins").exists())

    @unittest.skipIf(os.name == "nt", "non-Windows rejection test")
    def test_memory_cleaner_rejects_non_windows_cleanly(self):
        import memory_cleaner
        self.assertEqual(2, memory_cleaner.main(["--once"]))


if __name__ == "__main__":
    unittest.main()
