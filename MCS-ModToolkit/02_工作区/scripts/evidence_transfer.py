#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Split, merge and verify large evidence archives without external tools.

The split manifest contains only chunk basenames, sizes and SHA-256 hashes.
Merging verifies every chunk and the reconstructed archive before atomically
replacing the output.  Parts are never deleted or modified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

MANIFEST_VERSION = 1
DEFAULT_CHUNK_MB = 64
MAX_CHUNK_MB = 1024


class TransferError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_part_name(value: str) -> str:
    name = str(value or "")
    if not name or name in {".", ".."} or Path(name).name != name:
        raise TransferError("清单中的分卷名不安全: {0}".format(value))
    if "/" in name or "\\" in name or "\x00" in name:
        raise TransferError("清单中的分卷名不安全: {0}".format(value))
    return name


def _atomic_output(output: Path, overwrite: bool) -> None:
    if output.exists() and not overwrite:
        raise TransferError("输出已存在，请使用 --overwrite: {0}".format(output))
    output.parent.mkdir(parents=True, exist_ok=True)


def split_file(input_path: Path, output_dir: Path, chunk_mb: int = DEFAULT_CHUNK_MB,
               overwrite: bool = False) -> Dict[str, Any]:
    input_path = input_path.expanduser().resolve()
    output_dir = output_dir.expanduser().resolve()
    if not input_path.is_file():
        raise TransferError("输入文件不存在: {0}".format(input_path))
    if chunk_mb < 1 or chunk_mb > MAX_CHUNK_MB:
        raise TransferError("分卷大小必须在 1–{0} MiB 之间".format(MAX_CHUNK_MB))
    chunk_bytes = chunk_mb * 1024 * 1024
    input_size = input_path.stat().st_size
    chunk_count = max(1, (input_size + chunk_bytes - 1) // chunk_bytes)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = output_dir / (input_path.name + ".parts.json")
    if manifest_path.exists() and not overwrite:
        raise TransferError("清单已存在，请使用 --overwrite: {0}".format(manifest_path))

    input_hash = sha256_file(input_path)
    chunks: List[Dict[str, Any]] = []
    temporary: Optional[Path] = None
    try:
        with input_path.open("rb") as source:
            for index in range(chunk_count):
                name = "{0}.part-{1:04d}".format(input_path.name, index + 1)
                target = output_dir / name
                if target.exists() and not overwrite:
                    raise TransferError("分卷已存在，请使用 --overwrite: {0}".format(target))
                with tempfile.NamedTemporaryFile(dir=str(output_dir), prefix=name + ".",
                                                 suffix=".tmp", delete=False) as handle:
                    temporary = Path(handle.name)
                    digest = hashlib.sha256()
                    size = 0
                    while size < chunk_bytes:
                        data = source.read(min(1024 * 1024, chunk_bytes - size))
                        if not data:
                            break
                        handle.write(data)
                        digest.update(data)
                        size += len(data)
                os.replace(str(temporary), str(target))
                temporary = None
                if size == 0:
                    raise TransferError("输入文件在分卷过程中被截断")
                chunks.append({"name": name, "size": size, "sha256": digest.hexdigest()})
    finally:
        if temporary and temporary.exists():
            temporary.unlink()

    manifest = {
        "version": MANIFEST_VERSION,
        "input_name": input_path.name,
        "input_size": input_size,
        "input_sha256": input_hash,
        "chunk_size_bytes": chunk_bytes,
        "chunks": chunks,
    }
    with tempfile.NamedTemporaryFile(dir=str(output_dir), prefix=manifest_path.name + ".",
                                     suffix=".tmp", delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"))
    os.replace(str(temporary), str(manifest_path))
    temporary = None
    return {
        "input": str(input_path),
        "input_size": input_size,
        "input_sha256": input_hash,
        "chunk_count": len(chunks),
        "chunk_size_mb": chunk_mb,
        "manifest": str(manifest_path),
        "output_dir": str(output_dir),
    }


def _load_manifest(manifest_path: Path) -> Dict[str, Any]:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise TransferError("无法读取分卷清单: {0}".format(exc)) from exc
    if not isinstance(manifest, dict) or manifest.get("version") != MANIFEST_VERSION:
        raise TransferError("不支持的分卷清单版本")
    if not isinstance(manifest.get("chunks"), list) or not manifest["chunks"]:
        raise TransferError("分卷清单为空")
    input_name = _safe_part_name(manifest.get("input_name", ""))
    expected_hash = str(manifest.get("input_sha256", "")).lower()
    if len(expected_hash) != 64 or any(char not in "0123456789abcdef" for char in expected_hash):
        raise TransferError("清单中的原文件 SHA-256 无效")
    expected_size = manifest.get("input_size")
    if not isinstance(expected_size, int) or expected_size < 0:
        raise TransferError("清单中的原文件大小无效")
    seen = set()
    total = 0
    for chunk in manifest["chunks"]:
        if not isinstance(chunk, dict):
            raise TransferError("分卷记录格式无效")
        name = _safe_part_name(chunk.get("name", ""))
        if name in seen:
            raise TransferError("分卷名重复: {0}".format(name))
        seen.add(name)
        size = chunk.get("size")
        digest = str(chunk.get("sha256", "")).lower()
        if not isinstance(size, int) or size <= 0:
            raise TransferError("分卷大小无效: {0}".format(name))
        if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
            raise TransferError("分卷 SHA-256 无效: {0}".format(name))
        total += size
    if total != expected_size:
        raise TransferError("分卷大小之和与原文件大小不一致")
    manifest["input_name"] = input_name
    return manifest


def merge_parts(manifest_path: Path, output_path: Path, overwrite: bool = False) -> Dict[str, Any]:
    manifest_path = manifest_path.expanduser().resolve()
    output_path = output_path.expanduser().resolve()
    manifest = _load_manifest(manifest_path)
    _atomic_output(output_path, overwrite)
    parts_dir = manifest_path.parent
    verified: List[Path] = []
    for chunk in manifest["chunks"]:
        part = parts_dir / chunk["name"]
        if part.is_symlink() or not part.is_file():
            raise TransferError("分卷不存在或不是普通文件: {0}".format(part))
        if part.stat().st_size != chunk["size"]:
            raise TransferError("分卷大小不一致: {0}".format(part))
        if sha256_file(part) != chunk["sha256"]:
            raise TransferError("分卷 SHA-256 不一致: {0}".format(part))
        verified.append(part)

    temporary: Optional[Path] = None
    digest = hashlib.sha256()
    written = 0
    try:
        with tempfile.NamedTemporaryFile(dir=str(output_path.parent), prefix=output_path.name + ".",
                                         suffix=".tmp", delete=False) as target:
            temporary = Path(target.name)
            for part in verified:
                with part.open("rb") as source:
                    for data in iter(lambda: source.read(1024 * 1024), b""):
                        target.write(data)
                        digest.update(data)
                        written += len(data)
        if written != manifest["input_size"]:
            raise TransferError("合并后文件大小不一致")
        actual_hash = digest.hexdigest()
        if actual_hash != manifest["input_sha256"]:
            raise TransferError("合并后文件 SHA-256 不一致")
        os.replace(str(temporary), str(output_path))
        temporary = None
    finally:
        if temporary and temporary.exists():
            temporary.unlink()
    return {
        "output": str(output_path),
        "size": written,
        "sha256": actual_hash,
        "chunks": len(verified),
        "manifest": str(manifest_path),
    }


def verify_file(path: Path, expected_sha256: str) -> Dict[str, Any]:
    path = path.expanduser().resolve()
    if not path.is_file():
        raise TransferError("待校验文件不存在: {0}".format(path))
    expected = str(expected_sha256 or "").strip().lower()
    if len(expected) != 64 or any(char not in "0123456789abcdef" for char in expected):
        raise TransferError("SHA-256 格式无效")
    actual = sha256_file(path)
    if actual != expected:
        raise TransferError("SHA-256 不一致: 期望 {0}，实际 {1}".format(expected, actual))
    return {"file": str(path), "size": path.stat().st_size, "sha256": actual}


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="拆分、合并并校验大型证据 ZIP")
    subparsers = parser.add_subparsers(dest="command", required=True)

    split_parser = subparsers.add_parser("split", help="拆分文件并生成 SHA-256 清单")
    split_parser.add_argument("--input", required=True, type=Path)
    split_parser.add_argument("--output-dir", required=True, type=Path)
    split_parser.add_argument("--chunk-mb", type=int, default=DEFAULT_CHUNK_MB,
                              help="每卷 MiB，默认 {0}".format(DEFAULT_CHUNK_MB))
    split_parser.add_argument("--overwrite", action="store_true")

    merge_parser = subparsers.add_parser("merge", help="校验分卷并原子合并")
    merge_parser.add_argument("--manifest", required=True, type=Path)
    merge_parser.add_argument("--output", required=True, type=Path)
    merge_parser.add_argument("--overwrite", action="store_true")

    verify_parser = subparsers.add_parser("verify", help="校验单个文件 SHA-256")
    verify_parser.add_argument("--input", required=True, type=Path)
    verify_parser.add_argument("--sha256", required=True)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    try:
        if args.command == "split":
            result = split_file(args.input, args.output_dir, args.chunk_mb, args.overwrite)
            print("[完成] 分卷 {0} 个，每卷上限 {1} MiB".format(
                result["chunk_count"], result["chunk_size_mb"]))
            print("[原文件 SHA-256] {0}".format(result["input_sha256"]))
            print("[清单] {0}".format(result["manifest"]))
        elif args.command == "merge":
            result = merge_parts(args.manifest, args.output, args.overwrite)
            print("[完成] 合并 {0} 个分卷，字节 {1}".format(result["chunks"], result["size"]))
            print("[SHA-256] {0}".format(result["sha256"]))
            print("[输出] {0}".format(result["output"]))
        else:
            result = verify_file(args.input, args.sha256)
            print("[通过] 字节 {0}，SHA-256 {1}".format(result["size"], result["sha256"]))
        return 0
    except (OSError, TransferError) as exc:
        print("[错误] {0}".format(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
