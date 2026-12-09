#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Disable verified duplicate DLL providers with backups and rollback.

The tool is dry-run by default.  A plan must contain numeric workshop IDs,
relative DLL paths and expected SHA-256 hashes.  Applying a plan copies each
file into `.mcs-backups/<timestamp>/`, then renames the active `.dll` to a
non-loadable `.mcs-disabled-<timestamp>` name.  Nothing is deleted.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence


class RepairError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_relative(value: str) -> Path:
    relative = Path(str(value or ""))
    if relative.is_absolute() or not relative.parts or any(part in {"", ".", ".."} for part in relative.parts):
        raise RepairError("不安全的相对路径: {0}".format(value))
    if "\\" in str(value) or "\x00" in str(value):
        raise RepairError("不安全的相对路径: {0}".format(value))
    if relative.suffix.lower() != ".dll":
        raise RepairError("修复目标必须是 .dll: {0}".format(value))
    return relative


def _load_plan(path: Path) -> Dict[str, Any]:
    try:
        plan = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise RepairError("无法读取修复计划: {0}".format(exc)) from exc
    if not isinstance(plan, dict) or plan.get("version") != 1:
        raise RepairError("不支持的修复计划版本")
    actions = plan.get("actions")
    if not isinstance(actions, list) or not actions:
        raise RepairError("修复计划没有 actions")
    seen = set()
    for action in actions:
        if not isinstance(action, dict):
            raise RepairError("action 格式无效")
        mod_id = str(action.get("workshop_id", ""))
        if not mod_id.isdigit() or len(mod_id) < 6 or len(mod_id) > 12:
            raise RepairError("无效工坊 ID: {0}".format(mod_id))
        relative = _safe_relative(action.get("relative_path", ""))
        key = (mod_id, relative.as_posix())
        if key in seen:
            raise RepairError("重复修复目标: {0}/{1}".format(mod_id, relative.as_posix()))
        seen.add(key)
        digest = str(action.get("expected_sha256", "")).lower()
        if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
            raise RepairError("SHA-256 无效: {0}/{1}".format(mod_id, relative.as_posix()))
        action["workshop_id"] = mod_id
        action["relative_path"] = relative.as_posix()
        action["expected_sha256"] = digest
    return plan


def _target(workshop_root: Path, action: Dict[str, Any]) -> Path:
    target = workshop_root / action["workshop_id"] / action["relative_path"]
    try:
        target.resolve().relative_to(workshop_root.resolve())
    except (OSError, ValueError) as exc:
        raise RepairError("目标越界: {0}".format(target)) from exc
    return target


def inspect_plan(workshop_root: Path, plan: Dict[str, Any]) -> List[Dict[str, Any]]:
    workshop_root = workshop_root.expanduser().resolve()
    if not workshop_root.is_dir():
        raise RepairError("工坊目录不存在: {0}".format(workshop_root))
    results = []
    for action in plan["actions"]:
        target = _target(workshop_root, action)
        if target.is_symlink() or not target.is_file():
            raise RepairError("目标不存在或不是普通文件: {0}".format(target))
        actual = sha256_file(target)
        if actual != action["expected_sha256"]:
            raise RepairError("目标 SHA-256 不匹配: {0}；期望 {1}，实际 {2}".format(
                target, action["expected_sha256"], actual))
        results.append({
            "workshop_id": action["workshop_id"],
            "relative_path": action["relative_path"],
            "path": str(target),
            "sha256": actual,
            "reason": str(action.get("reason", "")),
        })
    return results


def apply_plan(workshop_root: Path, plan: Dict[str, Any]) -> Dict[str, Any]:
    workshop_root = workshop_root.expanduser().resolve()
    inspected = inspect_plan(workshop_root, plan)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_root = workshop_root / ".mcs-backups" / stamp / "duplicate-dlls"
    backup_root.mkdir(parents=True, exist_ok=False)

    # Back up and verify every target before changing any active DLL.  If a
    # later backup fails, the workshop is still in its original state.
    prepared: List[Dict[str, Any]] = []
    for item in inspected:
        target = Path(item["path"])
        relative = target.relative_to(workshop_root)
        backup = backup_root / relative
        disabled = target.with_name(target.name + ".mcs-disabled-" + stamp)
        if disabled.exists() or disabled.is_symlink():
            raise RepairError("禁用目标已存在: {0}".format(disabled))
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(target), str(backup))
        if sha256_file(backup) != item["sha256"]:
            raise RepairError("备份 SHA-256 不匹配: {0}".format(backup))
        prepared.append({
            "target": target,
            "disabled": disabled,
            "record": {
                "workshop_id": item["workshop_id"],
                "relative_path": item["relative_path"],
                "original_path": str(target),
                "backup_path": str(backup),
                "disabled_path": str(disabled),
                "sha256": item["sha256"],
                "reason": item["reason"],
            },
        })

    records = [item["record"] for item in prepared]
    record = {
        "version": 1,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "workshop_root": str(workshop_root),
        "backup_root": str(backup_root),
        "actions": records,
        "note": "回滚会从备份恢复原 DLL；.mcs-disabled 副本保留且不会被 BepInEx 加载。",
    }
    record_path = backup_root / "repair-record.json"

    # Rename only after all backups are complete.  If a rename or the record
    # write fails, put already-renamed DLLs back before reporting the error.
    renamed: List[Dict[str, Any]] = []
    try:
        for item in prepared:
            os.replace(str(item["target"]), str(item["disabled"]))
            renamed.append(item)
        record_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as exc:
        rollback_errors = []
        for item in reversed(renamed):
            try:
                os.replace(str(item["disabled"]), str(item["target"]))
            except OSError as rollback_exc:
                rollback_errors.append("{0}: {1}".format(item["target"], rollback_exc))
        if rollback_errors:
            raise RepairError("应用失败且部分文件未能自动恢复: {0}；备份保留在 {1}；原因: {2}".format(
                "; ".join(rollback_errors), backup_root, exc)) from exc
        raise RepairError("应用失败，已恢复所有已改名文件；备份保留在 {0}；原因: {1}".format(
            backup_root, exc)) from exc

    return {"record_path": str(record_path), "backup_root": str(backup_root),
            "actions": records}


def rollback_record(record_path: Path) -> Dict[str, Any]:
    record_path = record_path.expanduser().resolve()
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RepairError("无法读取回滚记录: {0}".format(exc)) from exc
    if not isinstance(record, dict) or record.get("version") != 1:
        raise RepairError("不支持的回滚记录版本")
    actions = record.get("actions")
    if not isinstance(actions, list) or not actions:
        raise RepairError("回滚记录为空")
    try:
        workshop_root = Path(record["workshop_root"]).resolve()
    except (KeyError, TypeError, OSError) as exc:
        raise RepairError("回滚记录缺少有效 workshop_root") from exc

    # Preflight the entire record before restoring the first file.  A missing
    # or changed backup must not leave a partially rolled-back workshop.
    prepared: List[Dict[str, Any]] = []
    for action in actions:
        try:
            original = Path(action["original_path"])
            backup = Path(action["backup_path"])
            disabled = Path(action["disabled_path"])
        except (KeyError, TypeError) as exc:
            raise RepairError("回滚记录 action 缺少路径") from exc
        expected = str(action.get("sha256", "")).lower()
        if len(expected) != 64 or any(char not in "0123456789abcdef" for char in expected):
            raise RepairError("回滚记录 SHA-256 无效: {0}".format(original))
        for path in (original, backup, disabled):
            try:
                path.resolve().relative_to(workshop_root)
            except (OSError, ValueError) as exc:
                raise RepairError("回滚路径越界: {0}".format(path)) from exc
        if backup.is_symlink() or not backup.is_file():
            raise RepairError("备份不存在: {0}".format(backup))
        if sha256_file(backup) != expected:
            raise RepairError("备份 SHA-256 不匹配: {0}".format(backup))
        if disabled.is_symlink() or not disabled.is_file():
            raise RepairError("禁用副本不存在: {0}".format(disabled))
        if sha256_file(disabled) != expected:
            raise RepairError("禁用副本 SHA-256 不匹配: {0}".format(disabled))
        if original.exists() or original.is_symlink():
            raise RepairError("原路径已存在，拒绝覆盖: {0}".format(original))
        prepared.append({
            "original": original,
            "backup": backup,
            "disabled": disabled,
            "sha256": expected,
        })

    restored: List[Dict[str, Any]] = []
    try:
        for item in prepared:
            original = item["original"]
            original.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=str(original.parent), prefix=original.name + ".",
                                             suffix=".tmp", delete=False) as handle:
                temporary = Path(handle.name)
                with item["backup"].open("rb") as source:
                    shutil.copyfileobj(source, handle)
            if sha256_file(temporary) != item["sha256"]:
                temporary.unlink(missing_ok=True)
                raise RepairError("恢复临时文件 SHA-256 不匹配: {0}".format(temporary))
            os.replace(str(temporary), str(original))
            restored.append(item)
    except Exception as exc:
        rollback_errors = []
        for item in reversed(restored):
            try:
                # This file was created by this rollback; removing it returns
                # the workshop to the pre-rollback state without touching the
                # preserved backup or .mcs-disabled copy.
                item["original"].unlink(missing_ok=True)
            except OSError as rollback_exc:
                rollback_errors.append("{0}: {1}".format(item["original"], rollback_exc))
        if rollback_errors:
            raise RepairError("回滚失败且部分新恢复文件未能清理: {0}；原因: {1}".format(
                "; ".join(rollback_errors), exc)) from exc
        raise RepairError("回滚失败，已清理本次恢复的文件；原因: {0}".format(exc)) from exc

    return {"restored": [str(item["original"]) for item in restored],
            "record_path": str(record_path)}


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="按 SHA-256 计划禁用重复 DLL，支持备份与回滚")
    subparsers = parser.add_subparsers(dest="command", required=True)
    apply_parser = subparsers.add_parser("apply", help="检查计划；加 --apply 才写入")
    apply_parser.add_argument("--workshop-path", required=True, type=Path)
    apply_parser.add_argument("--plan", required=True, type=Path)
    apply_parser.add_argument("--apply", action="store_true")
    rollback_parser = subparsers.add_parser("rollback", help="从修复记录恢复原 DLL")
    rollback_parser.add_argument("--record", required=True, type=Path)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    try:
        if args.command == "apply":
            plan = _load_plan(args.plan)
            inspected = inspect_plan(args.workshop_path, plan)
            for item in inspected:
                print("[核对通过] {0} {1} {2}".format(
                    item["workshop_id"], item["relative_path"], item["sha256"][:12]))
            if not args.apply:
                print("[dry-run] 未修改任何文件；确认后加 --apply。")
                return 0
            result = apply_plan(args.workshop_path, plan)
            print("[完成] 已禁用 {0} 个重复 DLL，原文件已备份。".format(len(result["actions"])))
            print("[记录] {0}".format(result["record_path"]))
            print("[回滚] python repair_duplicate_dlls.py rollback --record \"{0}\"".format(
                result["record_path"]))
        else:
            result = rollback_record(args.record)
            print("[完成] 已恢复 {0} 个 DLL。".format(len(result["restored"])))
            for path in result["restored"]:
                print("[恢复] {0}".format(path))
        return 0
    except (OSError, RepairError) as exc:
        print("[错误] {0}".format(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
