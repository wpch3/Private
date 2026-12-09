#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Collect a privacy-conscious MCS/BepInEx diagnostic bundle.

The bundle contains versions, a sanitized LogOutput.log tail, workshop inventory,
JSON findings, plugin metadata audit and a file manifest. It never collects save
files, account credentials or third-party DLL binaries.

Example:
  python collect_diagnostics.py --game-path "D:/Steam/steamapps/common/觅长生" --zip
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from build_mods import (discover_bepinex, discover_game_path, discover_managed,
                        discover_steam_libraries)
from build_repair_queue import write_repair_queue
from compatibility_audit import audit_plugins, render_report as render_audit_report
from diagnose_log import diagnose, render_report as render_log_report
from dotnet_metadata import MetadataError, read_assembly_metadata
from scan_workshop_mods import (
    analyse_gaps,
    parse_keyvalues,
    render_inventory,
    scan_json_findings,
    scan_workshop_details,
)


def _write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _path_variants(path: Path) -> Iterable[str]:
    text = str(path)
    yield text
    yield text.replace("\\", "/")
    yield text.replace("/", "\\")


def _sanitize_text(text: str, replacements: Sequence[Tuple[str, str]]) -> str:
    for needle, label in replacements:
        if not needle or needle in {".", "/", "\\"}:
            continue
        text = re.sub(re.escape(needle), label, text, flags=re.IGNORECASE)
    text = re.sub(r"(?i)([A-Z]:\\Users\\)[^\\/\s]+", r"\1<USER>", text)
    text = re.sub(r"(?i)(/home/)[^/\s]+", r"\1<USER>", text)
    text = re.sub(r"\b7656119\d{10}\b", "<STEAMID64>", text)
    return text


def _sanitize_obj(value: Any, replacements: Sequence[Tuple[str, str]]) -> Any:
    if isinstance(value, str):
        return _sanitize_text(value, replacements)
    if isinstance(value, list):
        return [_sanitize_obj(item, replacements) for item in value]
    if isinstance(value, tuple):
        return [_sanitize_obj(item, replacements) for item in value]
    if isinstance(value, dict):
        return {key: _sanitize_obj(item, replacements) for key, item in value.items()}
    return value


def _tail_text(path: Path, max_bytes: int) -> Tuple[str, bool]:
    size = path.stat().st_size
    truncated = size > max_bytes
    with path.open("rb") as handle:
        if truncated:
            handle.seek(size - max_bytes)
        data = handle.read()
    text = data.decode("utf-8", errors="replace")
    if truncated:
        text = "[... 日志前部已截断，仅保留尾部 ...]\n" + text
    return text, truncated


def _assembly_info(path: Path) -> Dict[str, Any]:
    result: Dict[str, Any] = {"path": str(path)}
    try:
        metadata = read_assembly_metadata(path)
        result.update({"name": metadata.name, "version": metadata.version,
                       "reference_count": len(metadata.references)})
    except MetadataError as exc:
        result["error"] = str(exc)
    return result


def _find_named_dll(root: Optional[Path], name: str) -> Optional[Path]:
    if not root or not root.is_dir():
        return None
    try:
        for path in root.rglob("*.dll"):
            if path.name.lower() == name.lower():
                return path
    except OSError:
        return None
    return None


def _windows_file_version(path: Path) -> Dict[str, Any]:
    if os.name != "nt":
        return {}
    env = os.environ.copy()
    env["MCS_DIAG_EXE"] = str(path)
    command = [
        "powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
        "(Get-Item -LiteralPath $env:MCS_DIAG_EXE).VersionInfo | "
        "Select-Object FileVersion,ProductVersion | ConvertTo-Json -Compress",
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=20,
                                env=env, check=False)
        if result.returncode != 0:
            return {"error": result.stderr.strip() or "PowerShell 读取版本失败"}
        return json.loads(result.stdout or "{}")
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return {"error": str(exc)}


def _game_executable(game: Optional[Path]) -> Optional[Path]:
    if not game or not game.is_dir():
        return None
    candidates = [path for path in game.glob("*.exe")
                  if "crashhandler" not in path.name.lower()]
    return sorted(candidates, key=lambda path: path.name.lower())[0] if candidates else None


def _steam_manifest_info(game: Optional[Path]) -> Dict[str, Any]:
    candidates: List[Path] = []
    if game:
        candidates.append(game.parent.parent / "appmanifest_1189490.acf")
    for library in discover_steam_libraries(None):
        candidates.append(library / "steamapps" / "appmanifest_1189490.acf")
    for path in candidates:
        if not path.is_file():
            continue
        try:
            data = parse_keyvalues(path.read_text(encoding="utf-8-sig", errors="replace"))
            state = data.get("AppState", {})
            if not isinstance(state, dict):
                continue
            return {
                "path": str(path),
                "appid": state.get("appid", "1189490"),
                "name": state.get("name", ""),
                "buildid": state.get("buildid", ""),
                "lastupdated": state.get("lastupdated", ""),
                "installdir": state.get("installdir", ""),
                "state_flags": state.get("StateFlags", ""),
            }
        except (OSError, ValueError):
            continue
    return {"error": "未找到 appmanifest_1189490.acf"}


def _render_summary(result: Dict[str, Any]) -> str:
    lines = [
        "# 觅长生诊断包摘要",
        "",
        "- 生成时间：{0}".format(result["generated_at"]),
        "- 游戏目录：`{0}`".format(result["paths"]["game"]),
        "- BepInEx：`{0}`".format(result["paths"]["bepinex"]),
        "- 工坊目录：`{0}`".format(result["paths"]["workshop"]),
        "",
        "## 版本",
        "",
        "| 组件 | 名称 | 版本 | 状态 |",
        "|------|------|------|------|",
    ]
    for key, info in result["versions"].items():
        lines.append("| {0} | {1} | {2} | {3} |".format(
            key, info.get("name", "-"),
            info.get("version", info.get("runtime_version", info.get(
                "FileVersion", info.get("source_version", info.get("buildid", "-"))))),
            "错误" if info.get("error") else "已读取"))
    lines.extend([
        "",
        "## 统计",
        "",
        "- 工坊 Mod：{0}".format(result["counts"]["workshop_mods"]),
        "- ACF 缺失项：{0}".format(result["counts"]["missing_workshop_items"]),
        "- JSON 问题：{0}".format(result["counts"]["json_findings"]),
        "- 插件程序集：{0}".format(result["counts"]["audited_assemblies"]),
        "- 审计错误：{0}".format(result["counts"]["audit_errors"]),
        "- 审计警告：{0}".format(result["counts"]["audit_warnings"]),
        "- 日志错误行：{0}".format(result["counts"]["log_errors"]),
        "",
        "## 警告",
        "",
    ])
    if result["warnings"]:
        lines.extend("- " + item for item in result["warnings"])
    else:
        lines.append("无")
    lines.extend([
        "",
        "## 下一步",
        "",
        "1. 先处理审计错误和日志中的第一条 ERROR。",
        "2. 更新 BepInEx / Next / 工具库到相同兼容组合，不要用文件名调整加载顺序。",
        "3. 对每个失败 Mod 单独备份、修复、复测；不要一次改全部 400+ Mod。",
        "4. 将本目录或 ZIP 提供给维护者；不要附加存档或账号信息。",
        "",
    ])
    return "\n".join(lines)


def collect_diagnostics(game_path: Optional[Path], bepinex_path: Optional[Path],
                        workshop_path: Optional[Path], managed_path: Optional[Path],
                        output_dir: Path, log_path: Optional[Path] = None,
                        max_log_bytes: int = 16 * 1024 * 1024,
                        include_raw_log: bool = False,
                        include_raw_paths: bool = False,
                        skip_json_scan: bool = False,
                        check_references: bool = True) -> Dict[str, Any]:
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    game_path = game_path.resolve() if game_path else None
    bepinex_path = bepinex_path.resolve() if bepinex_path else None
    workshop_path = workshop_path.resolve() if workshop_path else None
    managed_path = managed_path.resolve() if managed_path else None
    log_path = log_path.resolve() if log_path else None
    warnings: List[str] = []

    versions: Dict[str, Dict[str, Any]] = {}
    next_dll = _find_named_dll(bepinex_path / "plugins", "Next.dll") if bepinex_path else None
    if next_dll is None and workshop_path:
        next_dll = _find_named_dll(workshop_path / "2824845357" / "plugins", "Next.dll")
    if next_dll is None and workshop_path:
        next_dll = _find_named_dll(workshop_path, "Next.dll")
    version_paths = {
        "BepInEx": bepinex_path / "core" / "BepInEx.dll" if bepinex_path else None,
        "Harmony": bepinex_path / "core" / "0Harmony.dll" if bepinex_path else None,
        "Assembly-CSharp": managed_path / "Assembly-CSharp.dll" if managed_path else None,
        "Next": next_dll,
    }
    for label, path in version_paths.items():
        if path and path.is_file():
            versions[label] = _assembly_info(path)
        else:
            versions[label] = {"error": "未找到"}
    next_dll = version_paths.get("Next")
    next_version = next_dll.parent / "version.json" if next_dll else None
    if next_version and next_version.is_file():
        try:
            data = json.loads(next_version.read_text(encoding="utf-8-sig"))
            versions["Next"]["source_version"] = data.get("Version", data.get("version", ""))
        except (OSError, ValueError) as exc:
            versions["Next"]["source_version_error"] = str(exc)
    versions["SteamApp"] = _steam_manifest_info(game_path)

    executable = _game_executable(game_path)
    if executable:
        versions["GameEXE"] = {"name": executable.name, **_windows_file_version(executable)}
    else:
        versions["GameEXE"] = {"error": "未找到游戏 EXE"}

    if log_path is None and bepinex_path:
        log_path = bepinex_path / "LogOutput.log"
    log_result: Optional[Dict[str, Any]] = None
    log_text = ""
    replacements: List[Tuple[str, str]] = []
    for label, path in (("GAME", game_path), ("BEPINEX", bepinex_path),
                        ("WORKSHOP", workshop_path), ("MANAGED", managed_path),
                        ("OUTPUT", output_dir)):
        if path:
            replacements.extend((variant, "<{0}>".format(label))
                                for variant in _path_variants(path))
    replacements.sort(key=lambda item: len(item[0]), reverse=True)

    if log_path and log_path.is_file():
        log_text, truncated = _tail_text(log_path, max_log_bytes)
        runtime_next = re.search(r"Loading \[Next\s+([^\]]+)\]", log_text)
        if runtime_next:
            versions["Next"]["runtime_version"] = runtime_next.group(1).strip()
            versions["Next"]["name"] = versions["Next"].get("name") or "Next"
            versions["Next"].pop("error", None)
        if truncated:
            warnings.append("LogOutput.log 过大，仅保留尾部 {0} MiB。".format(
                max_log_bytes // (1024 * 1024)))
        sanitized_log = output_dir / ("LogOutput.raw.log" if include_raw_log
                                      else "LogOutput.sanitized.log")
        stored_log = log_text if include_raw_log else _sanitize_text(log_text, replacements)
        sanitized_log.write_text(stored_log, encoding="utf-8")
        log_result = diagnose(str(sanitized_log))
        if log_result:
            _write_json(output_dir / "log-diagnosis.json", log_result)
            (output_dir / "log-diagnosis.md").write_text(
                render_log_report(log_result), encoding="utf-8")
    else:
        warnings.append("未找到 LogOutput.log；请提供 --log 或确认 BepInEx 路径。")

    inventory: Optional[Dict[str, Any]] = None
    if workshop_path and workshop_path.is_dir():
        inventory = scan_workshop_details(str(workshop_path), hash_files=True)
        inventory["gaps"] = analyse_gaps(inventory["mods"])
        if not skip_json_scan:
            inventory["json_findings"] = scan_json_findings(str(workshop_path))
        else:
            inventory["json_findings"] = []
        _write_json(output_dir / "inventory.json", inventory)
        (output_dir / "inventory.md").write_text(
            render_inventory(inventory["mods"], str(workshop_path)),
            encoding="utf-8")
    else:
        warnings.append("未找到工坊目录；跳过 Mod 清单扫描。")

    audit: Optional[Dict[str, Any]] = None
    plugin_root = bepinex_path / "plugins" if bepinex_path else None
    if (plugin_root and plugin_root.is_dir()) or (workshop_path and workshop_path.is_dir()):
        audit = audit_plugins(plugin_root or workshop_path / ".bepinex-plugins-not-found",
                              bepinex_path, managed_path,
                              check_references=check_references,
                              workshop_root=workshop_path)
        _write_json(output_dir / "compatibility.json", audit)
        (output_dir / "compatibility.md").write_text(
            render_audit_report(audit), encoding="utf-8")
    else:
        warnings.append("未找到 BepInEx/plugins 或工坊目录；跳过插件元数据审计。")

    if not include_raw_paths:
        for path in sorted(output_dir.iterdir()):
            if path.is_file() and path.suffix.lower() in {".json", ".md", ".log"} \
                    and not (include_raw_log and path.name.endswith(".raw.log")):
                try:
                    path.write_text(_sanitize_text(path.read_text(encoding="utf-8"), replacements),
                                    encoding="utf-8")
                except OSError:
                    pass

    result: Dict[str, Any] = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "paths": {
            "game": str(game_path or ""),
            "bepinex": str(bepinex_path or ""),
            "workshop": str(workshop_path or ""),
            "managed": str(managed_path or ""),
            "log": str(log_path or ""),
        },
        "versions": versions,
        "counts": {
            "workshop_mods": len(inventory["mods"]) if inventory else 0,
            "missing_workshop_items": len(inventory["missing_items"]) if inventory else 0,
            "json_findings": len(inventory["json_findings"]) if inventory else 0,
            "audited_assemblies": audit["assembly_count"] if audit else 0,
            "audit_errors": len(audit["errors"]) if audit else 0,
            "audit_warnings": len(audit["warnings"]) if audit else 0,
            "log_errors": log_result["total_errors"] if log_result else 0,
        },
        "warnings": warnings,
    }
    if not include_raw_paths:
        result = _sanitize_obj(result, replacements)

    (output_dir / "summary.md").write_text(
        _sanitize_text(_render_summary(result), replacements), encoding="utf-8")
    _write_json(output_dir / "diagnostics.json", result)
    if inventory or audit or log_result:
        write_repair_queue(output_dir)

    files = []
    for path in sorted(output_dir.iterdir()):
        if path.is_file() and path.name != "manifest.json":
            files.append({"name": path.name, "size": path.stat().st_size,
                          "sha256": _sha256(path)})
    _write_json(output_dir / "manifest.json",
                {"generated_at": result["generated_at"], "files": files})
    return result


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="采集觅长生/BepInEx 诊断包（默认脱敏）")
    parser.add_argument("--game-path", default=None, help="觅长生游戏根目录")
    parser.add_argument("--bepinex-path", default=None, help="BepInEx 根目录（包含 core）")
    parser.add_argument("--workshop-path", default=None,
                        help="工坊目录，通常是 workshop/content/1189490")
    parser.add_argument("--managed-path", default=None, help="游戏 *_Data/Managed 目录")
    parser.add_argument("--steam-path", default=None, help="Steam 根目录")
    parser.add_argument("--log", default=None, help="显式指定 LogOutput.log")
    parser.add_argument("--output", default="mcs-diagnostics", help="输出目录")
    parser.add_argument("--max-log-mb", type=int, default=16, help="最多保留日志尾部 MB 数")
    parser.add_argument("--include-raw-log", action="store_true",
                        help="保留原始日志（可能包含本机路径，分享前需人工脱敏）")
    parser.add_argument("--include-raw-paths", action="store_true",
                        help="JSON 中保留原始路径（默认替换为占位符）")
    parser.add_argument("--skip-json-scan", action="store_true",
                        help="跳过工坊 Next/Config JSON 校验")
    parser.add_argument("--no-reference-check", action="store_true",
                        help="兼容审计不检查程序集引用")
    parser.add_argument("--zip", action="store_true", help="额外生成 ZIP 诊断包")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    if args.max_log_mb < 1:
        print("[错误] --max-log-mb 不能小于 1。", file=sys.stderr)
        return 2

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
    if workshop is None:
        for library in discover_steam_libraries(args.steam_path):
            candidate = library / "steamapps" / "workshop" / "content" / "1189490"
            if candidate.is_dir():
                workshop = candidate
                break

    output_dir = Path(args.output).expanduser().resolve()
    try:
        result = collect_diagnostics(
            game, bepinex, workshop, managed, output_dir,
            log_path=Path(args.log).expanduser() if args.log else None,
            max_log_bytes=args.max_log_mb * 1024 * 1024,
            include_raw_log=args.include_raw_log,
            include_raw_paths=args.include_raw_paths,
            skip_json_scan=args.skip_json_scan,
            check_references=not args.no_reference_check,
        )
    except (OSError, ValueError) as exc:
        print("[错误] 诊断包采集失败：{0}".format(exc), file=sys.stderr)
        return 1

    print("[完成] 诊断包目录：{0}".format(output_dir))
    print("[统计] Mod {workshop_mods}，JSON 问题 {json_findings}，"
          "审计错误 {audit_errors}，日志错误 {log_errors}".format(**result["counts"]))
    if args.zip:
        archive = output_dir.with_name(output_dir.name + ".zip")
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            for path in sorted(output_dir.rglob("*")):
                if path.is_file():
                    bundle.write(path, arcname=str(Path(output_dir.name) / path.relative_to(output_dir)))
        print("[完成] ZIP：{0}".format(archive))
    return 0


if __name__ == "__main__":
    sys.exit(main())
