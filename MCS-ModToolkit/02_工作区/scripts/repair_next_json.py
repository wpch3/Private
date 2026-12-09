#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Conservatively repair common Next JSON encoding/syntax issues.

Default is dry-run. --apply creates a timestamped backup before every write.
The tool never replaces placeholder values such as "..." and never executes
Mod code. Comments and other ambiguous constructs are left for manual review.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from scan_workshop_mods import _decode_json_text, _reject_json_constant, _walk_files


def _escape_controls_in_strings(text: str) -> Tuple[str, bool]:
    out: List[str] = []
    in_string = False
    escaped = False
    changed = False
    for char in text:
        if in_string:
            if escaped:
                out.append(char)
                escaped = False
            elif char == "\\":
                out.append(char)
                escaped = True
            elif char == '"':
                out.append(char)
                in_string = False
            elif ord(char) < 0x20:
                out.append("\\u{0:04x}".format(ord(char)))
                changed = True
            else:
                out.append(char)
        else:
            out.append(char)
            if char == '"':
                in_string = True
    return "".join(out), changed


def _remove_trailing_commas(text: str) -> Tuple[str, bool]:
    out: List[str] = []
    in_string = False
    escaped = False
    changed = False
    for index, char in enumerate(text):
        if in_string:
            out.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
            out.append(char)
            continue
        if char == ",":
            next_index = index + 1
            while next_index < len(text) and text[next_index].isspace():
                next_index += 1
            if next_index < len(text) and text[next_index] in "]}":
                changed = True
                continue
        out.append(char)
    return "".join(out), changed


def _parse(text: str) -> None:
    json.loads(text, parse_constant=_reject_json_constant)


def repair_json_file(path: Path) -> Dict[str, Any]:
    result: Dict[str, Any] = {"path": str(path), "action": "none", "changes": []}
    data = path.read_bytes()
    try:
        text, encoding = _decode_json_text(data)
    except UnicodeError as exc:
        result.update({"action": "manual", "error": "无法识别文本编码: {0}".format(exc)})
        return result

    original_valid = True
    try:
        _parse(text)
    except (json.JSONDecodeError, ValueError):
        original_valid = False

    placeholder = re.search(r":\s*\[?\s*[\"']\.\.\.[\"']\s*[,}\]]", text)
    if placeholder:
        result.update({"action": "manual", "encoding": encoding,
                       "error": "数值位置出现字符串 \"...\"，需要人工确定正确数值"})
        return result

    repaired = text
    if not original_valid:
        repaired, escaped = _escape_controls_in_strings(repaired)
        if escaped:
            result["changes"].append("escape_control_characters")
        repaired, trailing = _remove_trailing_commas(repaired)
        if trailing:
            result["changes"].append("remove_trailing_commas")
        try:
            _parse(repaired)
        except (json.JSONDecodeError, ValueError) as exc:
            result.update({"action": "manual", "encoding": encoding,
                           "error": "保守修复后仍无法解析: {0}".format(exc)})
            return result

    needs_reencode = encoding in {"gb18030", "utf-16"}
    if original_valid and not needs_reencode:
        return result
    if needs_reencode:
        result["changes"].append("reencode_utf8")
    result["action"] = "repair"
    result["encoding"] = encoding
    result["new_bytes"] = repaired.encode("utf-8")
    return result


def scan_and_repair(root: Path, apply: bool = False,
                    backup_dir: Optional[Path] = None) -> Dict[str, Any]:
    root = root.resolve()
    records: List[Dict[str, Any]] = []
    run_backup_root = backup_dir or root / ".mcs-json-backups" / datetime.now().strftime("%Y%m%d-%H%M%S")
    for dirpath, filenames in _walk_files(str(root), limit=50_000):
        rel_parts = [part.lower() for part in os.path.relpath(dirpath, root).split(os.sep)]
        if ".mcs-json-backups" in rel_parts:
            continue
        if "next" not in rel_parts and "config" not in rel_parts:
            continue
        for filename in filenames:
            if not filename.lower().endswith(".json"):
                continue
            path = Path(dirpath) / filename
            try:
                if path.stat().st_size > 32 * 1024 * 1024:
                    records.append({"path": str(path), "action": "manual",
                                    "error": "文件超过 32 MiB，跳过"})
                    continue
                record = repair_json_file(path)
            except OSError as exc:
                record = {"path": str(path), "action": "manual", "error": str(exc)}
            if apply and record["action"] == "repair":
                relative = path.relative_to(root)
                backup = run_backup_root / relative
                backup.parent.mkdir(parents=True, exist_ok=True)
                try:
                    shutil.copy2(path, backup)
                    temp_path: Optional[Path] = None
                    try:
                        with tempfile.NamedTemporaryFile(dir=str(path.parent),
                                                         prefix=path.name + ".mcs-",
                                                         suffix=".tmp", delete=False) as handle:
                            temp_path = Path(handle.name)
                            handle.write(record.pop("new_bytes"))
                        shutil.copymode(path, temp_path)
                        os.replace(str(temp_path), str(path))
                    finally:
                        if temp_path and temp_path.exists():
                            temp_path.unlink()
                    record["backup"] = str(backup)
                    record["applied"] = True
                except OSError as exc:
                    record.pop("new_bytes", None)
                    record.update({"action": "manual", "applied": False,
                                   "backup": str(backup) if backup.is_file() else "",
                                   "error": "写入失败: {0}".format(exc)})
            elif record["action"] == "repair":
                record.pop("new_bytes", None)
                record["applied"] = False
            records.append(record)

    counts: Dict[str, int] = {}
    for record in records:
        counts[record["action"]] = counts.get(record["action"], 0) + 1
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "root": str(root),
        "apply": apply,
        "counts": counts,
        "records": records,
    }


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="保守修复 Next JSON 编码、字符串控制字符和尾逗号")
    parser.add_argument("root", help="工坊目录或游戏根目录")
    parser.add_argument("--apply", action="store_true", help="实际写入；默认只预演")
    parser.add_argument("--backup-dir", type=Path, default=None,
                        help="备份根目录；默认在扫描根目录下创建 .mcs-json-backups")
    parser.add_argument("--json", dest="json_output", type=Path, default=None,
                        help="输出 JSON 修复报告")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    root = Path(args.root).expanduser()
    if not root.is_dir():
        print("[错误] 目录不存在: {0}".format(root), file=sys.stderr)
        return 1
    report = scan_and_repair(root, apply=args.apply, backup_dir=args.backup_dir)
    print("[完成] {0}".format(report["counts"]))
    for record in report["records"]:
        if record["action"] != "none":
            print("[{0}] {1}: {2}".format(record["action"], record["path"],
                                           ", ".join(record.get("changes", [])) or record.get("error", "")))
    if args.json_output:
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print("[报告] {0}".format(args.json_output))
    return 1 if report["counts"].get("manual") else 0


if __name__ == "__main__":
    sys.exit(main())
