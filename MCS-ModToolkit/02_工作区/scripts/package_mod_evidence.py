#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Package selected workshop Mods as repair evidence without touching them.

Only regular files inside the selected numeric workshop directories are read.
The ZIP contains relative paths, SHA-256 hashes and an optional sanitized log
excerpt. It never copies saves, credentials or files outside the workshop.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

SKIP_DIRS = {".git", ".svn", "__pycache__", "node_modules", "bin", "obj",
             ".mcs-backups", ".mcs-json-backups", ".arena"}
SKIP_SUFFIXES = {".tmp", ".temp", ".bak"}
SENSITIVE_NAMES = {".env", "credentials.json", "token.json", "secrets.json"}
SENSITIVE_SUFFIXES = {".pfx", ".p12", ".key"}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _sanitize_log(text: str) -> str:
    value = text.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"(?i)([A-Z]:\\Users\\)[^\\/\s]+", r"\1<USER>", value)
    value = re.sub(r"(?i)/home/[^/\s]+", "<HOME>", value)
    value = re.sub(r"\b7656119\d{10}\b", "<STEAMID64>", value)
    return value


def _log_excerpt(log_path: Optional[Path], ids: Sequence[str], context: int = 2) -> str:
    if not log_path or not log_path.is_file():
        return ""
    try:
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    selected: set[int] = set()
    for index, line in enumerate(lines):
        if any(mod_id in line for mod_id in ids):
            selected.update(range(max(0, index - context), min(len(lines), index + context + 1)))
    if not selected:
        return ""
    return "\n".join("L{0}: {1}".format(index + 1, _sanitize_log(lines[index]))
                     for index in sorted(selected)) + "\n"


def _safe_arcname(mod_id: str, relative: Path) -> str:
    parts = relative.parts
    if relative.is_absolute() or not parts or any(part in {"..", ""} for part in parts):
        raise ValueError("unsafe relative path")
    return "mod-evidence/{0}/{1}".format(mod_id, "/".join(parts))


def package_mods(workshop_root: Path, ids: Sequence[str], output: Path,
                 log_path: Optional[Path] = None,
                 max_file_mb: int = 32, max_total_mb: int = 512,
                 context_lines: int = 2, overwrite: bool = False) -> Dict[str, Any]:
    workshop_root = workshop_root.resolve()
    output = output.expanduser().resolve()
    if not workshop_root.is_dir():
        raise ValueError("工坊目录不存在: {0}".format(workshop_root))
    clean_ids: List[str] = []
    for value in ids:
        mod_id = str(value).strip()
        if not mod_id.isdigit() or len(mod_id) < 6 or len(mod_id) > 12:
            raise ValueError("无效工坊 ID: {0}".format(value))
        if mod_id not in clean_ids:
            clean_ids.append(mod_id)
    if not clean_ids:
        raise ValueError("至少指定一个工坊 ID")
    if output.exists() and not overwrite:
        raise ValueError("输出已存在，请使用 --overwrite: {0}".format(output))
    output.parent.mkdir(parents=True, exist_ok=True)

    max_file_bytes = max_file_mb * 1024 * 1024
    max_total_bytes = max_total_mb * 1024 * 1024
    total_bytes = 0
    records: List[Dict[str, Any]] = []
    included: List[Tuple[Path, str]] = []
    skipped_mods: List[Dict[str, str]] = []

    for mod_id in clean_ids:
        mod_root = workshop_root / mod_id
        if not mod_root.is_dir():
            skipped_mods.append({"id": mod_id, "reason": "目录不存在"})
            continue
        try:
            resolved_root = mod_root.resolve()
            resolved_root.relative_to(workshop_root)
        except (OSError, ValueError):
            skipped_mods.append({"id": mod_id, "reason": "目录解析后越界"})
            continue
        for dirpath, dirnames, filenames in os.walk(str(mod_root), followlinks=False):
            dirnames[:] = sorted(name for name in dirnames if name.lower() not in SKIP_DIRS
                                 and not (Path(dirpath) / name).is_symlink())
            for filename in sorted(filenames):
                path = Path(dirpath) / filename
                relative = path.relative_to(mod_root)
                record: Dict[str, Any] = {"id": mod_id, "path": relative.as_posix(),
                                          "included": False}
                try:
                    if path.is_symlink():
                        record["reason"] = "符号链接"
                        records.append(record)
                        continue
                    resolved = path.resolve()
                    resolved.relative_to(resolved_root)
                    if resolved == output:
                        record["reason"] = "输出 ZIP"
                        records.append(record)
                        continue
                    if path.suffix.lower() in SKIP_SUFFIXES:
                        record["reason"] = "临时/备份后缀"
                        records.append(record)
                        continue
                    if filename.lower() in SENSITIVE_NAMES or path.suffix.lower() in SENSITIVE_SUFFIXES:
                        record["reason"] = "潜在凭据/密钥文件"
                        records.append(record)
                        continue
                    size = path.stat().st_size
                    record["size"] = size
                    if size > max_file_bytes:
                        record["reason"] = "单文件超过 {0} MiB".format(max_file_mb)
                        records.append(record)
                        continue
                    if total_bytes + size > max_total_bytes:
                        record["reason"] = "总包超过 {0} MiB".format(max_total_mb)
                        records.append(record)
                        continue
                    digest = _sha256(path)
                    record["sha256"] = digest
                    record["included"] = True
                    included.append((path, _safe_arcname(mod_id, relative)))
                    total_bytes += size
                except (OSError, ValueError) as exc:
                    record["reason"] = str(exc)
                records.append(record)

    manifest = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "workshop_appid": "1189490",
        "requested_ids": clean_ids,
        "skipped_mods": skipped_mods,
        "included_files": sum(1 for record in records if record["included"]),
        "included_bytes": total_bytes,
        "limits": {"max_file_mb": max_file_mb, "max_total_mb": max_total_mb},
        "files": records,
        "privacy": "ZIP 只含相对路径与 SHA-256；日志摘录已替换用户目录和 SteamID64。",
    }
    excerpt = _log_excerpt(log_path, clean_ids, context_lines)
    if excerpt:
        manifest["log_excerpt"] = "log-excerpt.txt"

    temp_output: Optional[Path] = None
    try:
        with tempfile.NamedTemporaryFile(dir=str(output.parent), prefix=output.name + ".",
                                         suffix=".tmp", delete=False) as handle:
            temp_output = Path(handle.name)
        with zipfile.ZipFile(str(temp_output), "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path, arcname in included:
                archive.write(str(path), arcname=arcname)
            archive.writestr("mod-evidence/manifest.json",
                             json.dumps(manifest, ensure_ascii=False, indent=2))
            if excerpt:
                archive.writestr("mod-evidence/log-excerpt.txt", excerpt)
        os.replace(str(temp_output), str(output))
    finally:
        if temp_output and temp_output.exists():
            temp_output.unlink()

    return {
        "output": str(output),
        "requested_ids": clean_ids,
        "skipped_mods": skipped_mods,
        "included_files": manifest["included_files"],
        "included_bytes": total_bytes,
        "log_excerpt": bool(excerpt),
        "sha256": _sha256(output),
    }


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="打包指定工坊 Mod 的修复证据（只读）")
    parser.add_argument("--workshop-path", required=True, type=Path,
                        help="workshop/content/1189490 目录")
    parser.add_argument("--ids", required=True, nargs="+", help="工坊 ID，可多个")
    parser.add_argument("--output", required=True, type=Path, help="输出 ZIP 路径")
    parser.add_argument("--log", type=Path, default=None, help="可选 BepInEx LogOutput.log")
    parser.add_argument("--max-file-mb", type=int, default=32, help="单文件上限，默认 32 MiB")
    parser.add_argument("--max-total-mb", type=int, default=512, help="总包上限，默认 512 MiB")
    parser.add_argument("--context-lines", type=int, default=2, help="日志上下文行数，默认 2")
    parser.add_argument("--overwrite", action="store_true", help="允许覆盖输出 ZIP")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    if args.max_file_mb < 1 or args.max_total_mb < 1 or args.context_lines < 0:
        print("[错误] 大小上限必须为正数，上下文行数不能为负。", file=sys.stderr)
        return 2
    try:
        result = package_mods(args.workshop_path, args.ids, args.output, args.log,
                              args.max_file_mb, args.max_total_mb, args.context_lines,
                              args.overwrite)
    except (OSError, ValueError) as exc:
        print("[错误] {0}".format(exc), file=sys.stderr)
        return 1
    print("[完成] 文件 {0}，字节 {1}，日志摘录 {2}".format(
        result["included_files"], result["included_bytes"], "有" if result["log_excerpt"] else "无"))
    print("[ZIP] {0}".format(result["output"]))
    print("[SHA-256] {0}".format(result["sha256"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
