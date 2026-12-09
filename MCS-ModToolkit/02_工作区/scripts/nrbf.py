#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Safe, read-only parser for the subset of MS-NRBF used by MCS mod.bin.

``mod.bin`` is a .NET ``BinaryFormatter`` stream, not JSON.  This module only
parses records into Python values; it never loads .NET types, instantiates
objects, or executes serialized content.

The record handling is adapted from Kassy2048/net-nrbf (MIT):
https://github.com/Kassy2048/net-nrbf
See THIRD_PARTY_NOTICES.md for the license.
"""

from __future__ import annotations

import datetime
import struct
from typing import Any, Dict, List, Optional, Tuple


class NRBFError(ValueError):
    """Raised when a stream is malformed or uses an unsupported record."""


class _NullMultiple:
    __slots__ = ("count",)

    def __init__(self, count: int) -> None:
        self.count = count


class _Reader:
    __slots__ = ("data", "pos", "max_string", "max_array")

    def __init__(self, data: bytes, max_string: int = 4 * 1024 * 1024,
                 max_array: int = 1_000_000) -> None:
        self.data = data
        self.pos = 0
        self.max_string = max_string
        self.max_array = max_array

    @property
    def remaining(self) -> int:
        return len(self.data) - self.pos

    def read(self, size: int) -> bytes:
        if size < 0 or size > self.remaining:
            raise NRBFError("unexpected end of NRBF stream")
        start = self.pos
        self.pos += size
        return self.data[start:self.pos]

    def u8(self) -> int:
        return self.read(1)[0]

    def i32(self) -> int:
        return struct.unpack("<i", self.read(4))[0]

    def u32(self) -> int:
        return struct.unpack("<I", self.read(4))[0]

    def i64(self) -> int:
        return struct.unpack("<q", self.read(8))[0]

    def u64(self) -> int:
        return struct.unpack("<Q", self.read(8))[0]

    def string(self) -> str:
        length = 0
        shift = 0
        for _ in range(5):
            value = self.u8()
            length |= (value & 0x7F) << shift
            if not value & 0x80:
                if length > self.max_string:
                    raise NRBFError("NRBF string exceeds safety limit")
                raw = self.read(length)
                try:
                    return raw.decode("utf-8")
                except UnicodeDecodeError as exc:
                    raise NRBFError("invalid UTF-8 in NRBF string") from exc
            shift += 7
        raise NRBFError("invalid NRBF string length")


class _ClassInfo:
    __slots__ = ("object_id", "name", "member_names")

    def __init__(self, object_id: int, name: str, member_names: List[str]) -> None:
        self.object_id = object_id
        self.name = name
        self.member_names = member_names


class _MemberTypeInfo:
    __slots__ = ("types", "additional")

    def __init__(self, types: List[int], additional: List[Any]) -> None:
        self.types = types
        self.additional = additional


class _ClassRecord:
    __slots__ = ("class_info", "member_info", "library_id", "members", "kind")

    def __init__(self, class_info: _ClassInfo, member_info: Optional[_MemberTypeInfo],
                 library_id: Optional[int], kind: str) -> None:
        self.class_info = class_info
        self.member_info = member_info
        self.library_id = library_id
        self.members: List[Any] = []
        self.kind = kind


class _ClassRefRecord:
    __slots__ = ("object_id", "metadata_id", "class_ref", "members")

    def __init__(self, object_id: int, metadata_id: int) -> None:
        self.object_id = object_id
        self.metadata_id = metadata_id
        self.class_ref: Optional[_ClassRecord] = None
        self.members: List[Any] = []


class _StringRecord:
    __slots__ = ("object_id", "value")

    def __init__(self, object_id: int, value: str) -> None:
        self.object_id = object_id
        self.value = value


class _PrimitiveRecord:
    __slots__ = ("primitive_type", "value")

    def __init__(self, primitive_type: int, value: Any) -> None:
        self.primitive_type = primitive_type
        self.value = value


class _ReferenceRecord:
    __slots__ = ("id_ref",)

    def __init__(self, id_ref: int) -> None:
        self.id_ref = id_ref


class _NullRecord:
    __slots__ = ()


class _ArrayRecord:
    __slots__ = ("object_id", "array_type", "rank", "lengths", "lower_bounds",
                 "element_type", "additional", "values", "primitive_type")

    def __init__(self, object_id: int, array_type: int, rank: int,
                 lengths: Tuple[int, ...], lower_bounds: Optional[Tuple[int, ...]],
                 element_type: int, additional: Any) -> None:
        self.object_id = object_id
        self.array_type = array_type
        self.rank = rank
        self.lengths = lengths
        self.lower_bounds = lower_bounds
        self.element_type = element_type
        self.additional = additional
        self.values: List[Any] = []
        self.primitive_type: Optional[int] = None


class _LibraryRecord:
    __slots__ = ("library_id", "name")

    def __init__(self, library_id: int, name: str) -> None:
        self.library_id = library_id
        self.name = name


class _HeaderRecord:
    __slots__ = ("root_id", "header_id", "major", "minor")

    def __init__(self, root_id: int, header_id: int, major: int, minor: int) -> None:
        self.root_id = root_id
        self.header_id = header_id
        self.major = major
        self.minor = minor


class _EndRecord:
    __slots__ = ()


# BinaryType enumeration from MS-NRBF.
_BINARY_PRIMITIVE = 0
_BINARY_STRING = 1
_BINARY_OBJECT = 2
_BINARY_SYSTEM_CLASS = 3
_BINARY_CLASS = 4
_BINARY_OBJECT_ARRAY = 5
_BINARY_STRING_ARRAY = 6
_BINARY_PRIMITIVE_ARRAY = 7

# PrimitiveType enumeration from MS-NRBF.
_PRIM_BOOLEAN = 1
_PRIM_BYTE = 2
_PRIM_CHAR = 3
_PRIM_DECIMAL = 5
_PRIM_DOUBLE = 6
_PRIM_INT16 = 7
_PRIM_INT32 = 8
_PRIM_INT64 = 9
_PRIM_SBYTE = 10
_PRIM_SINGLE = 11
_PRIM_TIMESPAN = 12
_PRIM_DATETIME = 13
_PRIM_UINT16 = 14
_PRIM_UINT32 = 15
_PRIM_UINT64 = 16
_PRIM_NULL = 17
_PRIM_STRING = 18


class NRBFParser:
    """Parse an MS-NRBF byte stream into ordinary Python values."""

    def __init__(self, data: bytes, max_records: int = 100_000,
                 max_string: int = 4 * 1024 * 1024,
                 max_array: int = 1_000_000) -> None:
        self.reader = _Reader(data, max_string=max_string, max_array=max_array)
        self.max_records = max_records
        self.objects: Dict[int, Any] = {}
        self.libraries: Dict[int, _LibraryRecord] = {}
        self.root_id: Optional[int] = None
        self._record_count = 0
        self._cache: Dict[int, Any] = {}

    def parse(self) -> Any:
        while self.reader.remaining:
            record = self._read_record()
            if isinstance(record, _HeaderRecord):
                if self.root_id is not None:
                    raise NRBFError("multiple NRBF headers")
                self.root_id = record.root_id
            elif isinstance(record, _EndRecord):
                break
        if self.root_id is None:
            raise NRBFError("missing NRBF header")
        if self.root_id not in self.objects:
            raise NRBFError(f"root object {self.root_id} is missing")
        return self._convert(self.objects[self.root_id])

    def _read_record(self) -> Any:
        self._record_count += 1
        if self._record_count > self.max_records:
            raise NRBFError("NRBF record count exceeds safety limit")
        record_type = self.reader.u8()
        if record_type == 0:
            return _HeaderRecord(self.reader.i32(), self.reader.i32(),
                                 self.reader.i32(), self.reader.i32())
        if record_type == 1:
            return self._read_class_with_id()
        if record_type == 2:
            return self._read_system_class(False)
        if record_type == 3:
            return self._read_class(False)
        if record_type == 4:
            return self._read_system_class(True)
        if record_type == 5:
            return self._read_class(True)
        if record_type == 6:
            object_id = self.reader.i32()
            value = self.reader.string()
            record = _StringRecord(object_id, value)
            self.objects[object_id] = record
            return record
        if record_type == 7:
            return self._read_binary_array()
        if record_type == 8:
            primitive_type = self.reader.u8()
            return _PrimitiveRecord(primitive_type,
                                    self._read_primitive(primitive_type))
        if record_type == 9:
            return _ReferenceRecord(self.reader.i32())
        if record_type == 10:
            return _NullRecord()
        if record_type == 11:
            return _EndRecord()
        if record_type == 12:
            library_id = self.reader.i32()
            record = _LibraryRecord(library_id, self.reader.string())
            self.libraries[library_id] = record
            return record
        if record_type == 13:
            return _NullMultiple(self.reader.u8())
        if record_type == 14:
            return _NullMultiple(self.reader.i32())
        if record_type == 15:
            return self._read_array_single_primitive()
        if record_type in (16, 17):
            return self._read_array_single_object()
        raise NRBFError(f"unsupported NRBF record type {record_type}")

    def _read_class_info(self) -> _ClassInfo:
        object_id = self.reader.i32()
        name = self.reader.string()
        count = self.reader.i32()
        if count < 0 or count > 10_000:
            raise NRBFError("invalid NRBF member count")
        names = [self.reader.string() for _ in range(count)]
        return _ClassInfo(object_id, name, names)

    def _read_member_type_info(self, count: int) -> _MemberTypeInfo:
        types = [self.reader.u8() for _ in range(count)]
        additional: List[Any] = []
        for binary_type in types:
            if binary_type in (_BINARY_PRIMITIVE, _BINARY_PRIMITIVE_ARRAY):
                additional.append(self.reader.u8())
            elif binary_type == _BINARY_SYSTEM_CLASS:
                additional.append(self.reader.string())
            elif binary_type == _BINARY_CLASS:
                type_name = self.reader.string()
                library_id = self.reader.i32()
                additional.append((type_name, library_id))
            else:
                additional.append(None)
        return _MemberTypeInfo(types, additional)

    def _read_class(self, typed: bool) -> _ClassRecord:
        class_info = self._read_class_info()
        member_info = self._read_member_type_info(len(class_info.member_names)) if typed else None
        library_id = self.reader.i32()
        record = _ClassRecord(class_info, member_info, library_id,
                              "ClassWithMembersAndTypes" if typed else "ClassWithMembers")
        self.objects[class_info.object_id] = record
        record.members = self._read_class_members(record)
        return record

    def _read_system_class(self, typed: bool) -> _ClassRecord:
        class_info = self._read_class_info()
        member_info = self._read_member_type_info(len(class_info.member_names)) if typed else None
        record = _ClassRecord(class_info, member_info, None,
                              "SystemClassWithMembersAndTypes" if typed
                              else "SystemClassWithMembers")
        self.objects[class_info.object_id] = record
        record.members = self._read_class_members(record)
        return record

    def _read_class_with_id(self) -> _ClassRefRecord:
        object_id = self.reader.i32()
        metadata_id = self.reader.i32()
        record = _ClassRefRecord(object_id, metadata_id)
        metadata = self.objects.get(metadata_id)
        if not isinstance(metadata, _ClassRecord):
            raise NRBFError(f"missing class metadata {metadata_id}")
        record.class_ref = metadata
        self.objects[object_id] = record
        record.members = self._read_class_members(metadata)
        return record

    def _read_class_members(self, record: _ClassRecord) -> List[Any]:
        result: List[Any] = []
        if record.member_info is not None:
            for binary_type, additional in zip(record.member_info.types,
                                                record.member_info.additional):
                result.extend(self._read_typed_values(binary_type, additional))
            return result

        # Untyped system classes are rare in MCS mod.bin, but these layouts are
        # enough for List<T>, Version and Guid produced by older Mono versions.
        name = record.class_info.name
        if name == "System.Guid":
            return [self.reader.read(16)]
        if name == "System.Version":
            return [self.reader.i32() for _ in range(4)]
        if name.startswith("System.Collections.Generic.List`"):
            values: List[Any] = [self._read_record()]
            values.extend([self.reader.i32(), self.reader.i32()])
            return values
        for _ in record.class_info.member_names:
            result.extend(self._read_record_values(self._read_record()))
        return result

    def _read_typed_values(self, binary_type: int, additional: Any) -> List[Any]:
        if binary_type == _BINARY_PRIMITIVE:
            return [self._read_primitive(additional)]
        record = self._read_record()
        return self._read_record_values(record)

    def _read_record_values(self, record: Any) -> List[Any]:
        if isinstance(record, _NullMultiple):
            if record.count < 0 or record.count > self.reader.max_array:
                raise NRBFError("invalid null run")
            return [None] * record.count
        return [record]

    def _read_primitive(self, primitive_type: int) -> Any:
        if primitive_type == _PRIM_BOOLEAN:
            return bool(self.reader.u8())
        if primitive_type == _PRIM_BYTE:
            return self.reader.u8()
        if primitive_type == _PRIM_CHAR:
            return chr(self.reader.u16())
        if primitive_type == _PRIM_SBYTE:
            return struct.unpack("<b", self.reader.read(1))[0]
        if primitive_type == _PRIM_INT16:
            return struct.unpack("<h", self.reader.read(2))[0]
        if primitive_type == _PRIM_UINT16:
            return struct.unpack("<H", self.reader.read(2))[0]
        if primitive_type == _PRIM_INT32:
            return self.reader.i32()
        if primitive_type == _PRIM_UINT32:
            return self.reader.u32()
        if primitive_type == _PRIM_INT64:
            return self.reader.i64()
        if primitive_type == _PRIM_UINT64:
            return self.reader.u64()
        if primitive_type == _PRIM_SINGLE:
            return struct.unpack("<f", self.reader.read(4))[0]
        if primitive_type == _PRIM_DOUBLE:
            return struct.unpack("<d", self.reader.read(8))[0]
        if primitive_type == _PRIM_DECIMAL:
            return self.reader.read(16)
        if primitive_type == _PRIM_TIMESPAN:
            return datetime.timedelta(microseconds=self.reader.i64() / 10.0)
        if primitive_type == _PRIM_DATETIME:
            raw = self.reader.u64()
            ticks = raw & ~(3 << 62)
            if ticks & (1 << 61):
                ticks -= 1 << 62
            return datetime.datetime(1, 1, 1) + datetime.timedelta(microseconds=ticks / 10.0)
        if primitive_type == _PRIM_STRING:
            return self.reader.string()
        if primitive_type == _PRIM_NULL:
            return None
        raise NRBFError(f"unsupported primitive type {primitive_type}")

    def _read_binary_array(self) -> _ArrayRecord:
        object_id = self.reader.i32()
        array_type = self.reader.i32()
        rank = self.reader.i32()
        if rank < 0 or rank > 32:
            raise NRBFError("invalid NRBF array rank")
        lengths = tuple(self.reader.i32() for _ in range(rank))
        total = 1
        for length in lengths:
            if length < 0:
                raise NRBFError("negative NRBF array length")
            total *= length
            if total > self.reader.max_array:
                raise NRBFError("NRBF array exceeds safety limit")
        lower_bounds = None
        if array_type in (3, 4, 5):
            lower_bounds = tuple(self.reader.i32() for _ in range(rank))
        element_type = self.reader.u8()
        additional = self._read_additional_type_info(element_type)
        record = _ArrayRecord(object_id, array_type, rank, lengths, lower_bounds,
                              element_type, additional)
        self.objects[object_id] = record
        while len(record.values) < total:
            record.values.extend(self._read_typed_values(element_type, additional))
        if len(record.values) != total:
            raise NRBFError("NRBF array length mismatch")
        return record

    def _read_additional_type_info(self, binary_type: int) -> Any:
        if binary_type in (_BINARY_PRIMITIVE, _BINARY_PRIMITIVE_ARRAY):
            return self.reader.u8()
        if binary_type == _BINARY_SYSTEM_CLASS:
            return self.reader.string()
        if binary_type == _BINARY_CLASS:
            return (self.reader.string(), self.reader.i32())
        return None

    def _read_array_single_primitive(self) -> _ArrayRecord:
        object_id = self.reader.i32()
        length = self.reader.i32()
        if length < 0 or length > self.reader.max_array:
            raise NRBFError("NRBF array exceeds safety limit")
        primitive_type = self.reader.u8()
        record = _ArrayRecord(object_id, 0, 1, (length,), None,
                              _BINARY_PRIMITIVE, primitive_type)
        record.primitive_type = primitive_type
        self.objects[object_id] = record
        if primitive_type == _PRIM_BYTE:
            record.values = [self.reader.read(length)]
        else:
            record.values = [self._read_primitive(primitive_type)
                             for _ in range(length)]
        return record

    def _read_array_single_object(self) -> _ArrayRecord:
        object_id = self.reader.i32()
        length = self.reader.i32()
        if length < 0 or length > self.reader.max_array:
            raise NRBFError("NRBF array exceeds safety limit")
        record = _ArrayRecord(object_id, 0, 1, (length,), None,
                              _BINARY_OBJECT, None)
        self.objects[object_id] = record
        while len(record.values) < length:
            item = self._read_record()
            if isinstance(item, _LibraryRecord):
                continue
            record.values.extend(self._read_record_values(item))
        if len(record.values) != length:
            raise NRBFError("NRBF array length mismatch")
        return record

    def _convert(self, value: Any) -> Any:
        if value is None or isinstance(value, (bool, int, float, str, bytes,
                                               datetime.datetime,
                                               datetime.timedelta)):
            return value
        if isinstance(value, _NullMultiple):
            return [None] * value.count
        if isinstance(value, _NullRecord):
            return None
        if isinstance(value, _ReferenceRecord):
            if value.id_ref not in self.objects:
                raise NRBFError(f"missing referenced object {value.id_ref}")
            return self._convert(self.objects[value.id_ref])
        if isinstance(value, (_StringRecord, _PrimitiveRecord)):
            return value.value
        if isinstance(value, _ArrayRecord):
            object_id = value.object_id
            if object_id in self._cache:
                return self._cache[object_id]
            result: List[Any] = []
            self._cache[object_id] = result
            result.extend(self._convert(item) for item in value.values)
            return result
        if isinstance(value, (_ClassRecord, _ClassRefRecord)):
            class_info = value.class_info if isinstance(value, _ClassRecord) \
                else value.class_ref.class_info
            object_id = value.class_info.object_id if isinstance(value, _ClassRecord) \
                else value.object_id
            if object_id in self._cache:
                return self._cache[object_id]
            result_dict: Dict[str, Any] = {}
            self._cache[object_id] = result_dict
            for name, item in zip(class_info.member_names, value.members):
                result_dict[name] = self._convert(item)
            if class_info.name.startswith("System.Collections.Generic.List`"):
                items = result_dict.get("_items", [])
                size = int(result_dict.get("_size", len(items)))
                return items[:size]
            return result_dict
        raise NRBFError(f"cannot convert record {type(value).__name__}")


def parse_nrbf(data: bytes) -> Any:
    """Parse NRBF bytes into Python data structures."""
    return NRBFParser(data).parse()


def read_mod_bin(path: str) -> Dict[str, Any]:
    """Read an MCS ``mod.bin`` safely.

    JSON is accepted as a compatibility fallback for repackaged/local mods.
    BinaryFormatter streams are parsed as data only and are never deserialized
    by .NET.
    """
    with open(path, "rb") as handle:
        data = handle.read(16 * 1024 * 1024 + 1)
    if len(data) > 16 * 1024 * 1024:
        raise NRBFError("mod.bin exceeds 16 MiB safety limit")
    stripped = data.lstrip(b"\xef\xbb\xbf \t\r\n")
    if stripped.startswith(b"{"):
        import json
        value = json.loads(stripped.decode("utf-8-sig"))
    else:
        value = parse_nrbf(data)
    if not isinstance(value, dict):
        raise NRBFError("mod.bin root is not an object")
    return value
