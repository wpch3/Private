#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Small, read-only PE/CLI metadata reader used by compatibility_audit.py.

It reads assembly identity, assembly references and BepInEx attribute constructor
strings. It does not load the assembly, execute code, or require .NET/Mono.
Only the ECMA-335 tables needed for this audit are decoded; unsupported or
malformed files raise MetadataError instead of being partially trusted.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple


class MetadataError(ValueError):
    pass


def _u16(data: bytes, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def _u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def _u64(data: bytes, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]


def _align(value: int, alignment: int) -> int:
    return (value + alignment - 1) & ~(alignment - 1)


@dataclass
class AssemblyMetadata:
    path: str
    name: str = ""
    version: str = ""
    references: List[str] = field(default_factory=list)
    plugins: List[Dict[str, str]] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    incompatibilities: List[str] = field(default_factory=list)


class _ClrMetadata:
    def __init__(self, data: bytes):
        self.data = data
        self.streams: Dict[str, Tuple[int, int]] = {}
        self.heap_sizes: Dict[str, int] = {}
        self.rows: Dict[int, int] = {}
        self.tables_offset = 0
        self.table_offsets: Dict[int, int] = {}
        self._parse_headers()

    def _rva_to_offset(self, rva: int, size: int = 1) -> int:
        pe = _u32(self.data, 0x3C)
        if self.data[pe:pe + 4] != b"PE\0\0":
            raise MetadataError("不是有效的 PE 文件")
        section_count = _u16(self.data, pe + 6)
        optional_size = _u16(self.data, pe + 20)
        optional = pe + 24
        magic = _u16(self.data, optional)
        directory_offset = optional + (96 if magic == 0x10B else 112)
        if directory_offset + 15 * 8 > optional + optional_size:
            raise MetadataError("PE 数据目录不完整")
        cli_rva = _u32(self.data, directory_offset + 14 * 8)
        cli_size = _u32(self.data, directory_offset + 14 * 8 + 4)
        if not cli_rva or cli_size < 16:
            raise MetadataError("不是 .NET 程序集（缺少 CLI 头）")
        section_table = optional + optional_size
        for index in range(section_count):
            section = section_table + index * 40
            virtual_size = _u32(self.data, section + 8)
            virtual_address = _u32(self.data, section + 12)
            raw_size = _u32(self.data, section + 16)
            raw_offset = _u32(self.data, section + 20)
            span = max(virtual_size, raw_size)
            if virtual_address <= rva and rva + size <= virtual_address + span:
                delta = rva - virtual_address
                if delta + size > raw_size:
                    raise MetadataError("CLI 数据位于未写入磁盘的 PE 区段")
                return raw_offset + delta
        raise MetadataError("无法把 CLI RVA 映射到文件偏移")

    def _parse_headers(self) -> None:
        if len(self.data) < 64 or self.data[:2] != b"MZ":
            raise MetadataError("不是有效的 PE/DOS 文件")
        pe = _u32(self.data, 0x3C)
        cli = self._rva_to_offset(_u32(self.data, self._directory_offset() + 14 * 8), 16)
        metadata_rva = _u32(self.data, cli + 8)
        metadata_size = _u32(self.data, cli + 12)
        if metadata_size < 16:
            raise MetadataError("CLI 元数据长度无效")
        root = self._rva_to_offset(metadata_rva, metadata_size)
        if self.data[root:root + 4] != b"BSJB":
            raise MetadataError("CLI 元数据签名无效")
        version_length = _u32(self.data, root + 12)
        position = _align(root + 16 + version_length, 4)
        flags = _u16(self.data, position)
        stream_count = _u16(self.data, position + 2)
        position += 4
        if flags & ~1:
            raise MetadataError("元数据标志含不支持的扩展")
        for _ in range(stream_count):
            offset = _u32(self.data, position)
            size = _u32(self.data, position + 4)
            name_start = position + 8
            name_end = self.data.index(b"\0", name_start)
            name = self.data[name_start:name_end].decode("ascii")
            position = _align(name_end + 1, 4)
            if offset + size > metadata_size:
                raise MetadataError("元数据流超出根范围")
            self.streams[name] = (root + offset, size)

        if "#~" not in self.streams and "#-" not in self.streams:
            raise MetadataError("缺少元数据表流")
        self.tables_offset, _ = self.streams.get("#~", self.streams.get("#-"))
        tables = self.tables_offset
        heap_sizes = self.data[tables + 6]
        valid = _u64(self.data, tables + 8)
        sorted_mask = _u64(self.data, tables + 16)
        del sorted_mask
        position = tables + 24
        for table in range(64):
            if valid & (1 << table):
                self.rows[table] = _u32(self.data, position)
                position += 4
        self.string_size = 4 if heap_sizes & 1 else 2
        self.guid_size = 4 if heap_sizes & 2 else 2
        self.blob_size = 4 if heap_sizes & 4 else 2
        self.heap_sizes = {"#Strings": self.string_size,
                           "#GUID": self.guid_size, "#Blob": self.blob_size}

        for table in range(64):
            if table in self.rows:
                self.table_offsets[table] = position
                position += self.rows[table] * self._row_size(table)

    def _directory_offset(self) -> int:
        pe = _u32(self.data, 0x3C)
        optional = pe + 24
        magic = _u16(self.data, optional)
        return optional + (96 if magic == 0x10B else 112)

    def _index_size(self, table: int) -> int:
        return 4 if self.rows.get(table, 0) >= 65536 else 2

    def _coded_size(self, tables: Sequence[int], bits: int) -> int:
        maximum = max(self.rows.get(table, 0) for table in tables)
        return 4 if maximum >= (1 << (16 - bits)) else 2

    def _row_size(self, table: int) -> int:
        s, g, b = self.string_size, self.guid_size, self.blob_size
        idx = self._index_size
        coded = self._coded_size
        if table == 0: return 2 + s + 3 * g                                    # Module
        if table == 1: return coded((0, 26, 35, 1), 2) + 2 * s                 # TypeRef
        if table == 2: return 4 + 2 * s + coded((2, 1, 27), 2) + idx(4) + idx(6)
        if table == 3: return idx(4)                                           # FieldPtr
        if table == 4: return 2 + s + b                                        # Field
        if table == 5: return idx(6)                                           # MethodPtr
        if table == 6: return 8 + s + b + idx(8)                               # MethodDef
        if table == 7: return idx(8)                                           # ParamPtr
        if table == 8: return 4 + s                                            # Param
        if table == 9: return idx(2) + coded((2, 1, 27), 2)                    # InterfaceImpl
        if table == 10: return coded((2, 1, 26, 6, 27), 3) + s + b             # MemberRef
        if table == 11: return 2 + coded((4, 8, 23), 2) + b                    # Constant
        # CustomAttributeType is a three-bit coded index (MethodDef/MemberRef).
        if table == 12: return coded((6, 4, 1, 2, 8, 9, 10, 0, 14, 23, 20, 17, 26, 27, 32, 35, 38, 39, 40, 42, 44, 43), 5) + coded((6, 10), 3) + b
        if table == 13: return coded((4, 8), 1) + b                            # FieldMarshal
        if table == 14: return 2 + coded((2, 6, 32), 2) + b                    # DeclSecurity
        if table == 15: return 6 + idx(2)                                      # ClassLayout
        if table == 16: return 4 + idx(4)                                      # FieldLayout
        if table == 17: return b                                               # StandAloneSig
        if table == 18: return idx(2) + idx(20)                                # EventMap
        if table == 19: return idx(20)                                         # EventPtr
        if table == 20: return 2 + s + coded((2, 1, 27), 2)                    # Event
        if table == 21: return idx(2) + idx(23)                                # PropertyMap
        if table == 22: return idx(23)                                         # PropertyPtr
        if table == 23: return 2 + s + b                                       # Property
        if table == 24: return 2 + idx(6) + coded((20, 23), 1)                 # MethodSemantics
        if table == 25: return idx(2) + 2 * coded((6, 10), 1)                  # MethodImpl
        if table == 26: return s                                               # ModuleRef
        if table == 27: return b                                               # TypeSpec
        if table == 28: return 2 + coded((4, 6), 1) + s + idx(26)               # ImplMap
        if table == 29: return 4 + idx(4)                                      # FieldRVA
        if table == 30: return 8                                               # ENCLog
        if table == 31: return 4                                               # ENCMap
        if table == 32: return 16 + b + 2 * s                                  # Assembly
        if table == 33: return 4                                               # AssemblyProcessor
        if table == 34: return 12                                              # AssemblyOS
        if table == 35: return 12 + 2 * b + 2 * s                              # AssemblyRef
        if table == 36: return 4 + idx(35)                                     # AssemblyRefProcessor
        if table == 37: return 12 + idx(35)                                    # AssemblyRefOS
        if table == 38: return 4 + s + b                                       # File
        if table == 39: return 8 + 2 * s + coded((38, 35, 39), 2)              # ExportedType
        if table == 40: return 8 + s + coded((38, 35, 39), 2)                  # ManifestResource
        if table == 41: return idx(2) + idx(2)                                 # NestedClass
        if table == 42: return 2 + 2 + coded((2, 6), 1) + s                    # GenericParam
        if table == 43: return coded((6, 10), 1) + b                          # MethodSpec
        if table == 44: return idx(42) + coded((2, 1, 27), 2)                   # GenericParamConstraint
        raise MetadataError("不支持的元数据表编号: " + str(table))

    def _stream_offset(self, name: str) -> int:
        if name not in self.streams:
            raise MetadataError("缺少元数据堆: " + name)
        return self.streams[name][0]

    def _heap_string(self, index: int) -> str:
        if index == 0:
            return ""
        start = self._stream_offset("#Strings") + index
        end = self.data.index(b"\0", start)
        try:
            return self.data[start:end].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise MetadataError("字符串堆不是有效 UTF-8") from exc

    @staticmethod
    def _compressed_length(data: bytes, offset: int) -> Tuple[int, int]:
        first = data[offset]
        if first & 0x80 == 0:
            return first, offset + 1
        if first & 0xC0 == 0x80:
            return ((first & 0x3F) << 8) | data[offset + 1], offset + 2
        if first & 0xE0 == 0xC0:
            value = ((first & 0x1F) << 24) | (data[offset + 1] << 16) | \
                    (data[offset + 2] << 8) | data[offset + 3]
            return value, offset + 4
        raise MetadataError("无效的压缩长度前缀")

    def _blob(self, index: int) -> bytes:
        if index == 0:
            return b""
        heap = self._stream_offset("#Blob")
        length, start = self._compressed_length(self.data, heap + index)
        end = start + length
        if end > len(self.data):
            raise MetadataError("Blob 堆越界")
        return self.data[start:end]

    @staticmethod
    def _ser_string(blob: bytes, offset: int) -> Tuple[Optional[str], int]:
        if offset >= len(blob):
            raise MetadataError("自定义特性字符串不完整")
        length, start = _ClrMetadata._compressed_length(blob, offset)
        if length == 0xFF:
            return None, start
        end = start + length
        if end > len(blob):
            raise MetadataError("自定义特性字符串越界")
        try:
            return blob[start:end].decode("utf-8"), end
        except UnicodeDecodeError as exc:
            raise MetadataError("自定义特性字符串编码无效") from exc

    def _read_row(self, table: int, index: int) -> bytes:
        if table not in self.rows or index < 0 or index >= self.rows[table]:
            raise MetadataError("元数据行索引越界")
        size = self._row_size(table)
        start = self.table_offsets[table] + index * size
        return self.data[start:start + size]

    def assembly(self) -> Tuple[str, str]:
        if 32 not in self.rows or self.rows[32] == 0:
            raise MetadataError("缺少 Assembly 表")
        row = self._read_row(32, 0)
        version = "{}.{}.{}.{}".format(_u16(row, 4), _u16(row, 6),
                                       _u16(row, 8), _u16(row, 10))
        position = 16
        public_key = _u32(row, position) if self.blob_size == 4 else _u16(row, position)
        position += self.blob_size
        name_index = _u32(row, position) if self.string_size == 4 else _u16(row, position)
        position += self.string_size
        del public_key
        return self._heap_string(name_index), version

    def assembly_references(self) -> List[str]:
        names: List[str] = []
        for index in range(self.rows.get(35, 0)):
            row = self._read_row(35, index)
            position = 12
            position += self.blob_size  # public key/token
            name_index = _u32(row, position) if self.string_size == 4 else _u16(row, position)
            position += self.string_size
            names.append(self._heap_string(name_index))
            position += self.string_size  # culture
            position += self.blob_size     # hash
            del position
        return names

    def _type_ref_name(self, row_index: int) -> str:
        row = self._read_row(1, row_index)
        scope_size = self._coded_size((0, 26, 35, 1), 2)
        name_index = _u32(row, scope_size) if self.string_size == 4 else _u16(row, scope_size)
        namespace_index = _u32(row, scope_size + self.string_size) \
            if self.string_size == 4 else _u16(row, scope_size + self.string_size)
        namespace = self._heap_string(namespace_index)
        name = self._heap_string(name_index)
        return name if not namespace else namespace + "." + name

    def _member_ref_class(self, member_index: int) -> str:
        row = self._read_row(10, member_index)
        class_size = self._coded_size((2, 1, 26, 6, 27), 3)
        coded = _u32(row, 0) if class_size == 4 else _u16(row, 0)
        tag = coded & 7
        if tag == 1:
            return self._type_ref_name((coded >> 3) - 1)
        if tag == 0:
            type_row = self._read_row(2, (coded >> 3) - 1)
            name_index = _u32(type_row, 4) if self.string_size == 4 else _u16(type_row, 4)
            namespace_index = _u32(type_row, 4 + self.string_size) \
                if self.string_size == 4 else _u16(type_row, 4 + self.string_size)
            namespace = self._heap_string(namespace_index)
            name = self._heap_string(name_index)
            return name if not namespace else namespace + "." + name
        return ""

    def custom_attributes(self) -> List[Tuple[str, List[Optional[str]]]]:
        attributes: List[Tuple[str, List[Optional[str]]]] = []
        parent_size = self._coded_size((6, 4, 1, 2, 8, 9, 10, 0, 14, 23, 20,
                                        17, 26, 27, 32, 35, 38, 39, 40, 42, 44, 43), 5)
        type_size = self._coded_size((6, 10), 3)
        for index in range(self.rows.get(12, 0)):
            row = self._read_row(12, index)
            position = parent_size
            coded_type = _u32(row, position) if type_size == 4 else _u16(row, position)
            position += type_size
            blob_index = _u32(row, position) if self.blob_size == 4 else _u16(row, position)
            blob = self._blob(blob_index)
            if len(blob) < 2 or blob[:2] != b"\x01\x00":
                continue
            tag = coded_type & 7
            if tag == 3:
                type_name = self._member_ref_class((coded_type >> 3) - 1)
            elif tag == 2:
                type_name = ""  # MethodDef constructor; not used by BepInEx attributes.
            else:
                type_name = ""
            if type_name not in ("BepInEx.BepInPlugin", "BepInEx.BepInDependency",
                                 "BepInEx.BepInIncompatibility"):
                continue
            offset = 2
            arguments: List[Optional[str]] = []
            count = 1 if type_name != "BepInEx.BepInPlugin" else 3
            for _ in range(count):
                value, offset = self._ser_string(blob, offset)
                arguments.append(value)
            attributes.append((type_name, arguments))
        return attributes


def read_assembly_metadata(path: Path) -> AssemblyMetadata:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise MetadataError(str(exc)) from exc
    try:
        metadata = _ClrMetadata(data)
        name, version = metadata.assembly()
        result = AssemblyMetadata(path=str(path), name=name, version=version,
                                  references=metadata.assembly_references())
        for attribute, arguments in metadata.custom_attributes():
            guid = arguments[0] if arguments else None
            if attribute == "BepInEx.BepInPlugin":
                result.plugins.append({
                    "guid": guid or "",
                    "name": arguments[1] if len(arguments) > 1 and arguments[1] else name,
                    "version": arguments[2] if len(arguments) > 2 and arguments[2] else version,
                })
            elif attribute == "BepInEx.BepInDependency" and guid:
                result.dependencies.append(guid)
            elif attribute == "BepInEx.BepInIncompatibility" and guid:
                result.incompatibilities.append(guid)
        return result
    except MetadataError:
        raise
    except (IndexError, ValueError, OverflowError, struct.error, UnicodeError) as exc:
        raise MetadataError("畸形的 .NET 元数据: {0}".format(exc)) from exc
