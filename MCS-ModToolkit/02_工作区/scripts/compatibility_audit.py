#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline BepInEx plugin compatibility audit (pure Python, no .NET required).

Reads PE/CLI metadata only. It never loads plugin assemblies or executes code.
Checks duplicate DLLs/GUIDs, BepInDependency GUIDs, incompatibility declarations,
non-ASCII paths, and optionally missing assembly references.

Examples:
  python compatibility_audit.py --bepinex-path "D:/Steam/.../2824349934/BepInEx"
  python compatibility_audit.py "D:/Steam/.../BepInEx/plugins" --check-references \
      --game-path "D:/Steam/steamapps/common/觅长生" --json audit.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from build_mods import discover_bepinex, discover_game_path, discover_managed
from dotnet_metadata import MetadataError, read_assembly_metadata

STANDARD_REFERENCES = {
    "mscorlib", "netstandard", "System", "System.Core", "System.Data",
    "System.Drawing", "System.IO.Compression", "System.Net.Http",
    "System.Numerics", "System.Runtime.Serialization", "System.Xml",
    "System.Xml.Linq", "Microsoft.CSharp", "WindowsBase", "Facades",
}


def _is_standard_reference(name: str) -> bool:
    lowered = name.lower()
    if lowered in {item.lower() for item in STANDARD_REFERENCES}:
        return True
    return lowered.startswith("system.") or lowered.startswith("microsoft.")


def _plugin_files(root: Path, workshop_root: Optional[Path] = None) -> List[Path]:
    files: List[Path] = []
    seen: Set[Path] = set()

    def add_tree(tree: Path, relative_to: Path) -> None:
        if not tree.is_dir():
            return
        for path in tree.rglob("*.dll"):
            if any(part.lower() in {".mcs-backups", ".git", "obj", "bin"}
                   for part in path.relative_to(relative_to).parts):
                continue
            try:
                key = path.resolve()
            except OSError:
                key = path.absolute()
            if key not in seen:
                seen.add(key)
                files.append(path)

    if root.is_dir():
        add_tree(root, root)
    if workshop_root and workshop_root.is_dir():
        for mod_dir in workshop_root.iterdir():
            if not mod_dir.is_dir() or not mod_dir.name.isdigit():
                continue
            # WorkshopLoader loads each item's plugins directory. DLLs in map
            # editor backups or at the item root are not active plugins.
            add_tree(mod_dir / "plugins", mod_dir)
    return sorted(files, key=lambda item: str(item).lower())


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _workshop_id(path: Path, workshop_root: Optional[Path]) -> Optional[str]:
    if not workshop_root:
        return None
    try:
        parts = path.relative_to(workshop_root).parts
    except ValueError:
        return None
    return parts[0] if parts and parts[0].isdigit() else None


def _reference_files(bepinex: Optional[Path], managed: Optional[Path]) -> Iterable[Path]:
    if bepinex:
        core = bepinex / "core"
        if core.is_dir():
            yield from core.glob("*.dll")
    if managed and managed.is_dir():
        yield from managed.glob("*.dll")


def audit_plugins(plugin_root: Path, bepinex: Optional[Path] = None,
                  managed: Optional[Path] = None,
                  check_references: bool = False,
                  workshop_root: Optional[Path] = None) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    assemblies: List[Dict[str, Any]] = []
    plugin_guids: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    filenames: Dict[str, List[Path]] = defaultdict(list)
    available_references: Dict[str, List[str]] = defaultdict(list)

    if check_references:
        for path in _reference_files(bepinex, managed):
            try:
                metadata = read_assembly_metadata(path)
                available_references[metadata.name.lower()].append(str(path))
            except MetadataError:
                continue

    for path in _plugin_files(plugin_root, workshop_root):
        filenames[path.name.lower()].append(path)
        if any(ord(character) > 127 for character in str(path)):
            warnings.append("插件路径含非 ASCII 字符，可能触发 BepInEx/Harmony 路径问题：" + str(path))
        try:
            metadata = read_assembly_metadata(path)
            digest = _sha256(path)
        except (MetadataError, OSError) as exc:
            errors.append("无法读取 .NET 元数据：{0} ({1})".format(path, exc))
            continue
        record = {
            "path": str(path),
            "workshop_id": _workshop_id(path, workshop_root),
            "sha256": digest,
            "assembly": metadata.name,
            "version": metadata.version,
            "plugins": metadata.plugins,
            "dependencies": metadata.dependencies,
            "incompatibilities": metadata.incompatibilities,
            "references": metadata.references,
        }
        assemblies.append(record)
        available_references[metadata.name.lower()].append(str(path))
        for plugin in metadata.plugins:
            guid = plugin.get("guid", "")
            if not guid:
                errors.append("{0} 的 BepInPlugin 缺少 GUID".format(path))
            else:
                plugin_guids[guid.lower()].append({**plugin, "path": str(path)})

    hash_by_path = {record["path"]: record.get("sha256", "") for record in assemblies}
    for name, paths in filenames.items():
        if len(paths) > 1:
            hashes = {hash_by_path.get(str(path), "") for path in paths}
            if "" in hashes:
                kind = "同名 DLL 副本（内容未能读取）"
            else:
                kind = "相同文件的多份副本" if len(hashes) == 1 else "同名但内容不同的 DLL"
            errors.append("{0} {1}：{2}".format(
                kind, name, " | ".join("{0} [{1}]".format(path, hash_by_path.get(str(path), "?")[:12])
                                     for path in paths)))

    for guid, plugins in plugin_guids.items():
        if len(plugins) > 1:
            errors.append("重复插件 GUID {0}：{1}".format(
                guid, " | ".join("{0} v{1} ({2})".format(
                    item["name"], item["version"], item["path"]) for item in plugins)))

    for record in assemblies:
        for dependency in record["dependencies"]:
            if dependency.lower() not in plugin_guids:
                warnings.append("{0} 声明的依赖 {1} 未在 plugins 中找到；可能是可选依赖或前置位于其他目录".format(
                    record["path"], dependency))
        for incompatibility in record["incompatibilities"]:
            if incompatibility.lower() in plugin_guids:
                errors.append("{0} 声明与 {1} 不兼容，但两者均已安装".format(
                    record["path"], incompatibility))
        if check_references:
            for reference in record["references"]:
                if _is_standard_reference(reference):
                    continue
                if reference.lower() not in available_references:
                    warnings.append("{0} 引用的程序集 {1} 未在 plugins/core/Managed 中找到".format(
                        record["path"], reference))

    return {
        "plugin_root": str(plugin_root),
        "workshop_root": str(workshop_root) if workshop_root else "",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "assembly_count": len(assemblies),
        "plugin_count": sum(len(item["plugins"]) for item in assemblies),
        "assemblies": assemblies,
        "errors": errors,
        "warnings": warnings,
    }


def render_report(result: Dict[str, Any]) -> str:
    lines = [
        "# BepInEx 离线兼容性审计",
        "",
        "- 扫描目录：`{0}`".format(result["plugin_root"]),
        "- 工坊插件目录：`{0}`".format(result.get("workshop_root") or "未指定"),
        "- 生成时间：{0}".format(result["generated_at"]),
        "- 程序集：{0}；插件：{1}".format(result["assembly_count"], result["plugin_count"]),
        "- 说明：只读取 PE/CLI 元数据，不加载或执行任何插件代码。",
        "",
        "## 插件清单",
        "",
        "| GUID | 名称 | 版本 | 程序集 |",
        "|------|------|------|--------|",
    ]
    if not any(item["plugins"] for item in result["assemblies"]):
        lines.append("| - | 未发现 BepInPlugin 特性 | - | - |")
    for assembly in result["assemblies"]:
        for plugin in assembly["plugins"]:
            lines.append("| {0} | {1} | {2} | {3} |".format(
                plugin.get("guid", ""), plugin.get("name", ""),
                plugin.get("version", ""), assembly["assembly"]))
    for title, key in (("错误", "errors"), ("警告", "warnings")):
        lines.extend(["", "## {0}（{1}）".format(title, len(result[key])), ""])
        if not result[key]:
            lines.append("无")
        else:
            for index, message in enumerate(result[key], 1):
                lines.append("{0}. {1}".format(index, message))
    lines.extend([
        "",
        "## 下一步",
        "",
        "1. 先修复重复 GUID、同名 DLL 和缺失的必需依赖。",
        "2. 依赖警告包含软依赖，需结合插件 README 判断，不能一律卸载。",
        "3. 运行时 Harmony 重叠请查看游戏内 `MCS.ModSorter-audit.txt`。",
        "4. 崩溃日志仍用 `diagnose_log.py` 分析第一条 ERROR，避免被连锁报错误导。",
        "",
    ])
    return "\n".join(lines)


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="BepInEx 插件离线兼容性审计")
    parser.add_argument("root", nargs="?", default=None,
                        help="plugins 目录或 BepInEx 根目录；省略时自动发现")
    parser.add_argument("--game-path", default=None, help="觅长生游戏根目录")
    parser.add_argument("--bepinex-path", default=None, help="BepInEx 根目录")
    parser.add_argument("--steam-path", default=None, help="Steam 根目录")
    parser.add_argument("--managed-path", default=None, help="游戏 Managed 目录")
    parser.add_argument("--workshop-path", default=None,
                        help="工坊目录；指定后同时审计各 Mod 的 plugins 目录")
    parser.add_argument("--check-references", action="store_true",
                        help="额外检查引用的程序集是否存在于 plugins/core/Managed")
    parser.add_argument("--json", dest="json_output", default=None,
                        help="完整 JSON 输出路径")
    parser.add_argument("-o", "--output", default=None, help="Markdown 报告路径")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    game = discover_game_path(args.game_path, args.steam_path)
    bepinex = Path(args.bepinex_path).expanduser() if args.bepinex_path else \
        discover_bepinex(game, None, args.steam_path)
    managed = discover_managed(game, args.managed_path)
    workshop = Path(args.workshop_path).expanduser() if args.workshop_path else None
    if workshop is None and game:
        candidate = game.parent.parent / "workshop" / "content" / "1189490"
        workshop = candidate if candidate.is_dir() else None
    if workshop is None and bepinex and bepinex.parent.parent.name == "1189490":
        workshop = bepinex.parent.parent

    if args.root:
        root = Path(args.root).expanduser()
        if root.name.lower() == "plugins":
            plugin_root = root
            bepinex = bepinex or root.parent
        elif (root / "plugins").is_dir():
            plugin_root = root / "plugins"
            bepinex = bepinex or root
        else:
            plugin_root = root
    elif bepinex:
        plugin_root = bepinex / "plugins"
    elif workshop:
        plugin_root = workshop / ".bepinex-plugins-not-found"
    else:
        print("[错误] 未找到 BepInEx 或工坊目录。请用 --bepinex-path/--workshop-path。", file=sys.stderr)
        return 2

    if not plugin_root.is_dir() and not (workshop and workshop.is_dir()):
        print("[错误] 插件目录不存在: {0}".format(plugin_root), file=sys.stderr)
        return 2

    result = audit_plugins(plugin_root, bepinex, managed, args.check_references,
                           workshop_root=workshop)
    report = render_report(result)
    print("[审计] 程序集 {0}，插件 {1}，错误 {2}，警告 {3}".format(
        result["assembly_count"], result["plugin_count"],
        len(result["errors"]), len(result["warnings"])))
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
        print("[完成] Markdown: {0}".format(output))
    else:
        print(report)
    if args.json_output:
        output = Path(args.json_output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print("[完成] JSON: {0}".format(output))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
