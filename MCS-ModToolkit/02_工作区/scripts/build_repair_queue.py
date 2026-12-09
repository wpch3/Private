#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Turn a collect_diagnostics.py bundle into a per-Mod repair queue.

The queue is evidence-based and read-only. Every installed Mod remains
"unverified" until a real game test is recorded; static analysis alone never
marks a Mod as fixed.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

ID_AFTER_WORKSHOP = re.compile(
    r"(?:<WORKSHOP>|workshop[\\/]+content[\\/]+1189490)[\\/]+(\d{6,12})",
    re.IGNORECASE,
)
ID_SEGMENT = re.compile(r"(?<!\d)(\d{6,12})(?!\d)")

RULE_CATEGORIES = {
    "HH_MAIJIU_TYPE_RESOLVE": ("版本/前置", "P0"),
    "NEXT_UNKNOWN_SETTING": ("版本/前置", "P0"),
    "NEXT_RANDOMMAP_PARSE": ("版本/前置", "P0"),
    "HARMONY_ADDITEM_PATCH": ("冲突", "P1"),
    "INCOMPATIBLE_PET": ("冲突", "P1"),
    "NEXTMORECOMMAND_DEP": ("前置/依赖", "P1"),
    "AUTOCHECK_NRE": ("其他/诊断工具", "P2"),
    "JSON_INVALID_NUMBER": ("数据/JSON", "P1"),
    "XINYUYUE_LOAD": ("失效/加载", "P1"),
    "MCSEXTRA_INIT": ("失效/加载", "P1"),
    "GENERIC_ERROR": ("闪退/异常", "P1"),
    None: ("闪退/异常", "P1"),
}

PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}


def _load_json(path: Path, default: Any) -> Any:
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _extract_ids(text: str) -> Set[str]:
    return set(ID_AFTER_WORKSHOP.findall(text or ""))


def _path_ids(path: str, known_ids: Set[str]) -> Set[str]:
    text = str(path or "")
    ids = _extract_ids(text)
    ids.update(value for value in ID_SEGMENT.findall(text) if value in known_ids)
    return ids


def _render_queue(queue: Dict[str, Any]) -> str:
    summary = queue["summary"]
    lines = [
        "# 觅长生 400+ Mod 修复任务队列",
        "",
        "- 生成时间：{0}".format(queue["generated_at"]),
        "- 已清点 Mod：{0}".format(summary["total_mods"]),
        "- 有静态问题证据：{0}".format(summary["affected_mods"]),
        "- 待游戏内验证：{0}".format(summary["unverified_mods"]),
        "- 队列任务：{0}".format(summary["issue_count"]),
        "",
        "> 静态扫描不能证明 Mod 已修复。每个任务必须记录备份、改动、复测日志和回滚结果。",
        "",
        "## 优先级统计",
        "",
        "| 优先级 | 任务数 |",
        "|--------|--------|",
    ]
    for priority in ["P0", "P1", "P2", "P3"]:
        lines.append("| {0} | {1} |".format(priority, summary["priorities"].get(priority, 0)))
    lines.extend([
        "",
        "## 任务清单",
        "",
        "| 任务 | 优先级 | 类别 | 工坊 ID | Mod | 证据 | 建议动作 | 状态 |",
        "|------|--------|------|---------|-----|------|----------|------|",
    ])
    for index, issue in enumerate(queue["issues"], 1):
        evidence = issue["evidence"][0].replace("|", "\\|").replace("\n", " ")
        if len(evidence) > 180:
            evidence = evidence[:177] + "..."
        action = issue["suggested_action"].replace("|", "\\|")
        lines.append("| T-{0:04d} | {1} | {2} | {3} | {4} | {5} | {6} | {7} |".format(
            index, issue["priority"], issue["category"], issue.get("workshop_id") or "全局/待定位",
            issue.get("mod_name") or "待定位", evidence, action, issue["status"]))
    lines.extend([
        "",
        "## 全量 Mod 覆盖表",
        "",
        "| 工坊 ID | 名称 | 形式 | 状态 | 关联任务 |",
        "|---------|------|------|------|----------|",
    ])
    for mod in queue["mods"]:
        lines.append("| {0} | {1} | {2} | {3} | {4} |".format(
            mod.get("id", "-"), str(mod.get("name", "未知")).replace("|", "\\|"),
            mod.get("form", "-"), mod["status"], len(mod["issue_indexes"])))
    lines.extend([
        "",
        "## 执行与验收",
        "",
        "1. P0 先处理框架、缺失文件、插件加载和首条致命异常；记录修改前的 ZIP/目录备份。",
        "2. 每个任务只改一个变量，重启游戏并保存新的 `LogOutput.log`。",
        "3. 冲突类使用二分法；数据类先修 JSON；版本类先统一前置，不按文件名排序。",
        "4. 内容和谐、资源缺失和游戏内功能需人工逐项测试，不能由静态扫描判定。",
        "5. 只有复测通过且回滚点明确的任务才可标为 `verified`。",
        "",
    ])
    return "\n".join(lines)


def build_repair_queue(bundle: Path) -> Dict[str, Any]:
    bundle = Path(bundle)
    diagnostics = _load_json(bundle / "diagnostics.json", {})
    inventory = _load_json(bundle / "inventory.json", {})
    compatibility = _load_json(bundle / "compatibility.json", {})
    log_diagnosis = _load_json(bundle / "log-diagnosis.json", {})

    mods: List[Dict[str, Any]] = []
    by_id: Dict[str, Dict[str, Any]] = {}
    for source in inventory.get("mods", []):
        mod = {
            "id": str(source.get("id", "")),
            "name": source.get("name", "未知"),
            "form": source.get("form", "未知"),
            "type": source.get("type", "未分类"),
            "status": "unverified",
            "issue_indexes": [],
        }
        mods.append(mod)
        if mod["id"]:
            by_id[mod["id"]] = mod
    known_ids = set(by_id)
    for source in inventory.get("missing_items", []):
        mod_id = str(source.get("id", ""))
        mod = {
            "id": mod_id,
            "name": source.get("title", "未知"),
            "form": "缺失",
            "type": "未分类",
            "status": "missing",
            "issue_indexes": [],
        }
        mods.append(mod)
        if mod_id:
            by_id[mod_id] = mod
    mods.sort(key=lambda item: int(item["id"]) if item["id"].isdigit() else 10**20)

    def sanitize_evidence(text: Any) -> str:
        value = str(text)
        for key, label in (("root", "<WORKSHOP>"), ("acf_path", "<ACF>")):
            raw_path = str(inventory.get(key, ""))
            if raw_path:
                for variant in {raw_path, raw_path.replace("\\", "/"), raw_path.replace("/", "\\")}:
                    value = value.replace(variant, label)
        value = re.sub(r"(?i)\b[A-Z]:[\\/][^\r\n\"|]*?(?=:\s|[\r\n\"|]|$)",
                       "<LOCAL_PATH>", value)
        value = re.sub(r"(?i)/home/[^/\s]+", "<HOME>", value)
        return value

    dll_owners: Dict[str, Set[str]] = defaultdict(set)
    active_dlls: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for mod in inventory.get("mods", []):
        mod_id = str(mod.get("id"))
        details = mod.get("dll_details")
        if details is None:
            details = [{"path": dll, "active": str(dll).replace("\\", "/").lower().startswith("plugins/")}
                       for dll in mod.get("dlls", [])]
        for detail in details:
            dll_name = Path(str(detail.get("path", "")).replace("\\", "/")).name.lower()
            if not dll_name:
                continue
            dll_owners[dll_name].add(mod_id)
            if detail.get("active"):
                active_dlls[dll_name].append({
                    "workshop_id": mod_id,
                    "mod_name": mod.get("name", "未知"),
                    "path": detail.get("path", ""),
                    "sha256": detail.get("sha256", ""),
                })

    issues: List[Dict[str, Any]] = []

    def owners_for_text(text: str) -> Set[str]:
        owners = _extract_ids(text)
        lowered = (text or "").lower()
        for dll_name, ids in dll_owners.items():
            if dll_name and dll_name in lowered:
                owners.update(ids)
        return owners

    def add_issue(priority: str, category: str, evidence: str,
                  action: str, owners: Optional[Iterable[str]] = None,
                  source: str = "unknown", rule_id: Optional[str] = None) -> None:
        owner_set = {value for value in (owners or []) if value}
        targets = sorted(owner_set, key=lambda value: int(value) if value.isdigit() else 10**20)
        if not targets:
            targets = [None]
        for mod_id in targets:
            issues.append({
                "priority": priority,
                "category": category,
                "workshop_id": mod_id,
                "mod_name": by_id.get(mod_id, {}).get("name") if mod_id else None,
                "source": source,
                "rule_id": rule_id,
                "evidence": [sanitize_evidence(evidence)],
                "suggested_action": sanitize_evidence(action),
                "status": "pending",
                "backup": None,
                "verification_log": None,
                "rollback": None,
            })

    for mod_id, mod in by_id.items():
        if mod["status"] == "missing":
            add_issue("P0", "缺失/失效", "ACF 有订阅记录，但工坊目录缺少对应 Mod。",
                      "在 Steam 中验证文件完整性并重新订阅；不要从来源不明页面替换文件。",
                      [mod_id], "inventory.missing_items")
        for warning in next((item for item in inventory.get("mods", [])
                             if str(item.get("id")) == mod_id), {}).get("warnings", []):
            add_issue("P1", "元数据/解析", str(warning),
                      "备份后检查 Mod.bin/Next 配置；保留原始文件并用扫描器复验。",
                      [mod_id], "inventory.warnings")

    critical_dlls = {
        "hh_maijiu.dll", "mcsextratools.dll", "elementalmastery.dll",
        "nextmorecommand.dll", "npcteach.dll", "vtools.dll",
    }
    for dll_name, copies in sorted(active_dlls.items()):
        if len(copies) < 2:
            continue
        evidence = "活动 plugins 中有 {0} 个同名 DLL 候选：{1}；SHA-256 {2}。".format(
            len(copies), dll_name,
            " | ".join("{0} {1} {2}".format(copy.get("workshop_id"), copy.get("mod_name"),
                                            copy.get("sha256", "")[:12] or "未计算") for copy in copies))
        add_issue("P0" if dll_name in critical_dlls else "P1", "冲突/重复 DLL", evidence,
                  "先备份并核对程序集身份、SHA-256 及实际加载来源；保留唯一正确前置，禁用重复提供者，不直接删除工坊文件。",
                  {copy["workshop_id"] for copy in copies if copy.get("workshop_id")},
                  "inventory.duplicate_dlls")

    for mod in inventory.get("mods", []):
        for dependency in mod.get("dependencies", []):
            dependency = str(dependency)
            if dependency.isdigit() and dependency not in known_ids:
                add_issue("P1", "前置/依赖",
                          "{0} {1} 声明依赖工坊 {2}，但本地未安装。".format(
                              mod.get("id"), mod.get("name"), dependency),
                          "在 Steam 工坊核对并订阅该前置；若已下架，先禁用依赖它的 Mod。",
                          [str(mod.get("id"))], "inventory.missing_dependencies")

    for finding in inventory.get("json_findings", []):
        path = str(finding.get("path", ""))
        owners = _path_ids(path, known_ids) or owners_for_text(path)
        add_issue("P2", "数据/JSON（严格校验）",
                  "{0}: {1}".format(path, finding.get("error", "JSON 错误")),
                  "先用编码识别/保守修复工具处理并备份；Newtonsoft 可能容忍注释或尾逗号，需游戏内复测。",
                  owners, "inventory.json_findings")

    duplicate_evidence = {issue["evidence"][0] for issue in issues
                          if issue["source"] == "inventory.duplicate_dlls"}
    duplicate_names = {name.lower() for name in active_dlls
                       if len(active_dlls[name]) >= 2}
    for level, category, priority in [("errors", "冲突/插件加载", "P0"),
                                      ("warnings", "前置/依赖", "P1")]:
        for message in compatibility.get(level, []):
            if str(message) in duplicate_evidence or any(name in str(message).lower()
                                                        for name in duplicate_names):
                continue
            owners = owners_for_text(str(message))
            add_issue(priority, category, str(message),
                      "先备份；按 GUID/程序集名核对前置与重复项，消除审计错误后重启复测。",
                      owners, "compatibility." + level)

    versions = diagnostics.get("versions", {})
    log_candidate = bundle / "LogOutput.sanitized.log"
    if not log_candidate.is_file():
        log_candidate = bundle / "LogOutput.raw.log"
    log_text_for_versions = ""
    if log_candidate.is_file():
        try:
            log_text_for_versions = log_candidate.read_text(encoding="utf-8", errors="replace")
        except OSError:
            pass
    uses_next = any(
        mod.get("is_next") is True or str(mod.get("is_need_next", "")).lower() in {"true", "1", "yes"}
        for mod in inventory.get("mods", [])
    )
    if versions.get("SteamApp", {}).get("buildid"):
        add_issue("P3", "版本/环境",
                  "Steam appmanifest buildid={0}，StateFlags={1}，lastupdated={2}。".format(
                      versions["SteamApp"].get("buildid", ""),
                      versions["SteamApp"].get("state_flags", ""),
                      versions["SteamApp"].get("lastupdated", "")),
                  "记录 Steam 客户端实际游戏版本；版本号相同仍需结合更新日期判断。",
                  [], "diagnostics.SteamApp")

    for component, info in versions.items():
        if not info.get("error"):
            continue
        if component == "Next" and re.search(r"Loading \[Next\s+[^\]]+\]", log_text_for_versions):
            continue
        is_p0 = component in {"BepInEx", "Assembly-CSharp"} or (component == "Next" and uses_next)
        priority = "P0" if is_p0 else "P1"
        add_issue(priority, "版本/前置", "{0}: {1}".format(component, info.get("error")),
                  "确认实际游戏/BepInEx/Next 路径和文件；不要为消除警告而覆盖未知版本。",
                  source="diagnostics.versions")

    log_path = bundle / "LogOutput.sanitized.log"
    if not log_path.is_file():
        log_path = bundle / "LogOutput.raw.log"
    log_lines: List[str] = []
    if log_path.is_file():
        try:
            log_lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            log_lines = []

    grouped: Dict[Tuple[str, str, Optional[str]], Dict[str, Any]] = {}
    entries: List[Tuple[str, Optional[str], Any]] = []
    for rule_id, values in log_diagnosis.get("by_rule", {}).items():
        entries.extend((rule_id, rule_id, value) for value in values)
    for value in log_diagnosis.get("unclassified", []):
        entries.append((None, None, value))
    for bucket_rule, rule_id, value in entries:
        if isinstance(value, dict):
            line_no = int(value.get("line", value.get("line_no", 0)) or 0)
            raw = str(value.get("raw_line", value.get("line", "")))
        elif isinstance(value, (list, tuple)) and len(value) >= 2:
            line_no = int(value[0] or 0)
            raw = str(value[-1])
        else:
            continue
        context = "\n".join(log_lines[max(0, line_no - 4):line_no + 3])
        owners = owners_for_text(context) or owners_for_text(raw)
        category, priority = RULE_CATEGORIES.get(bucket_rule, RULE_CATEGORIES[None])
        owner_key = ",".join(sorted(owners)) if owners else ""
        key = (category, owner_key, bucket_rule)
        if key not in grouped:
            grouped[key] = {"priority": priority, "category": category, "rule_id": bucket_rule,
                            "owners": owners, "evidence": [], "count": 0}
        grouped[key]["count"] += 1
        if len(grouped[key]["evidence"]) < 5:
            grouped[key]["evidence"].append("L{0}: {1}".format(line_no, raw))
    for group in grouped.values():
        for mod_id in sorted(group["owners"]) or [None]:
            evidence = list(group["evidence"])
            if group["count"] > len(evidence):
                evidence.append("另有 {0} 条同类日志。".format(group["count"] - len(evidence)))
            add_issue(group["priority"], group["category"], "\n".join(evidence),
                      "先处理首条 ERROR；备份后更新/禁用单个目标，二分验证并保存新日志。",
                      [mod_id] if mod_id else None, "log", group["rule_id"])

    issues.sort(key=lambda item: (PRIORITY_ORDER.get(item["priority"], 9),
                                  item.get("workshop_id") or "", item["category"]))
    mod_issue_counts: Counter = Counter()
    for index, issue in enumerate(issues):
        mod_id = issue.get("workshop_id")
        if mod_id in by_id:
            by_id[mod_id]["issue_indexes"].append(index)
            mod_issue_counts[mod_id] += 1
    for mod_id, mod in by_id.items():
        if mod["status"] != "missing":
            mod["status"] = "affected" if mod_issue_counts[mod_id] else "unverified"

    priorities = Counter(issue["priority"] for issue in issues)
    return {
        "schema": 1,
        "generated_at": diagnostics.get("generated_at", ""),
        "summary": {
            "total_mods": len(mods),
            "affected_mods": sum(1 for mod in mods if mod["status"] == "affected"),
            "missing_mods": sum(1 for mod in mods if mod["status"] == "missing"),
            "unverified_mods": sum(1 for mod in mods if mod["status"] == "unverified"),
            "issue_count": len(issues),
            "priorities": {key: priorities.get(key, 0) for key in ["P0", "P1", "P2", "P3"]},
        },
        "issues": issues,
        "mods": mods,
    }


def write_repair_queue(bundle: Path, output: Optional[Path] = None) -> Dict[str, Any]:
    queue = build_repair_queue(bundle)
    output = Path(output or bundle)
    output.mkdir(parents=True, exist_ok=True)
    (output / "repair-queue.json").write_text(
        json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "repair-queue.md").write_text(_render_queue(queue), encoding="utf-8")
    return queue


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="从诊断包生成逐 Mod 修复任务队列")
    parser.add_argument("--bundle", required=True, type=Path, help="collect_diagnostics.py 输出目录")
    parser.add_argument("--output", type=Path, default=None, help="默认写入诊断包目录")
    parser.add_argument("--fail-on-p0", action="store_true", help="存在 P0 时返回退出码 2")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    if not (args.bundle / "diagnostics.json").is_file():
        print("[错误] 找不到 {0}；请先运行 collect_diagnostics.py。".format(
            args.bundle / "diagnostics.json"), file=sys.stderr)
        return 1
    queue = write_repair_queue(args.bundle, args.output)
    summary = queue["summary"]
    print("[完成] Mod {total_mods}，受影响 {affected_mods}，待验证 {unverified_mods}，"
          "任务 {issue_count}，P0 {0}".format(summary["priorities"]["P0"], **summary))
    print("[输出] {0}".format((args.output or args.bundle) / "repair-queue.md"))
    return 2 if args.fail_on_p0 and summary["priorities"]["P0"] else 0


if __name__ == "__main__":
    sys.exit(main())
