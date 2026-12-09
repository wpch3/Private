#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare two diagnostic bundles without claiming a game-level fix.

The comparison is read-only. A clean static result is reported as
``static_pass``; it never becomes ``verified`` because game testing and
rollback evidence are outside what a log scan can prove.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


def _load(path: Path, default: Any) -> Any:
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _normalise_message(text: str) -> str:
    value = str(text or "").strip()
    value = value.replace("\\", "/")
    value = re.sub(r"(?i)(<WORKSHOP>|workshop/content/1189490)/", "<WORKSHOP>/", value)
    value = re.sub(r"(?i)[A-Z]:/[^\r\n\"|]*?(?=:\s|[\r\n\"|]|$)", "<LOCAL_PATH>", value)
    value = re.sub(r"(?i)/home/[^/\s]+", "<HOME>", value)
    value = re.sub(r"\b\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:\.\d+)?\b", "<TIME>", value)
    value = re.sub(r"\s+", " ", value)
    return value


def _rule_counters(log_diagnosis: Dict[str, Any]) -> Dict[str, Counter]:
    counters: Dict[str, Counter] = {}
    for rule_id, values in log_diagnosis.get("by_rule", {}).items():
        counter: Counter = Counter()
        for value in values:
            if isinstance(value, dict):
                raw = value.get("raw_line", value.get("line", ""))
            elif isinstance(value, (list, tuple)) and len(value) >= 2:
                raw = value[-1]
            else:
                raw = value
            counter[_normalise_message(raw)] += 1
        counters[str(rule_id)] = counter
    unclassified: Counter = Counter()
    for value in log_diagnosis.get("unclassified", []):
        if isinstance(value, dict):
            raw = value.get("raw_line", value.get("line", ""))
        elif isinstance(value, (list, tuple)) and len(value) >= 2:
            raw = value[-1]
        else:
            raw = value
        unclassified[_normalise_message(raw)] += 1
    if unclassified:
        counters["UNCLASSIFIED"] = unclassified
    return counters


def _counter_diff(before: Counter, after: Counter) -> Dict[str, List[Dict[str, Any]]]:
    increased = []
    resolved = []
    for message, count in sorted((after - before).items()):
        increased.append({"message": message, "before": before.get(message, 0), "after": count})
    for message, count in sorted((before - after).items()):
        resolved.append({"message": message, "before": count, "after": after.get(message, 0)})
    return {"increased": increased, "resolved": resolved}


def _canonical_json_path(path: str) -> str:
    value = str(path or "").replace("\\", "/")
    match = re.search(r"(?:<WORKSHOP>|workshop/content/1189490)/(\d{6,12})/(.+)$",
                      value, re.IGNORECASE)
    if match:
        return "<WORKSHOP>/{0}/{1}".format(match.group(1), match.group(2))
    match = re.search(r"/(\d{6,12})/(plugins/.+)$", value, re.IGNORECASE)
    if match:
        return "<WORKSHOP>/{0}/{1}".format(match.group(1), match.group(2))
    return _normalise_message(value)


def _json_counter(inventory: Dict[str, Any]) -> Counter:
    counter: Counter = Counter()
    for finding in inventory.get("json_findings", []):
        key = "{0}: {1}".format(_canonical_json_path(finding.get("path", "")),
                                 _normalise_message(finding.get("error", "JSON 错误")))
        counter[key] += 1
    return counter


def _audit_counter(audit: Dict[str, Any], level: str) -> Counter:
    return Counter(_normalise_message(message) for message in audit.get(level, []))


def _dll_hashes(inventory: Dict[str, Any], target_ids: Iterable[str]) -> Dict[str, Dict[str, str]]:
    targets = {str(value) for value in target_ids}
    result: Dict[str, Dict[str, str]] = {}
    for mod in inventory.get("mods", []):
        mod_id = str(mod.get("id", ""))
        if targets and mod_id not in targets:
            continue
        hashes: Dict[str, str] = {}
        for detail in mod.get("dll_details", []):
            path = str(detail.get("path", "")).replace("\\", "/")
            digest = str(detail.get("sha256", ""))
            if path and digest:
                hashes[path] = digest
        if hashes:
            result[mod_id] = hashes
    return result


def _version_summary(diagnostics: Dict[str, Any]) -> Dict[str, Any]:
    versions = diagnostics.get("versions", {})
    summary: Dict[str, Any] = {}
    for name in ("BepInEx", "Harmony", "Next", "Assembly-CSharp", "SteamApp", "GameEXE"):
        info = versions.get(name, {})
        summary[name] = {
            "version": info.get("version", info.get("runtime_version", info.get(
                "FileVersion", info.get("buildid", "")))),
            "error": info.get("error", ""),
            "buildid": info.get("buildid", ""),
            "lastupdated": info.get("lastupdated", ""),
        }
    return summary


def compare_bundles(before_dir: Path, after_dir: Path,
                    target_ids: Sequence[str] = ()) -> Dict[str, Any]:
    before_dir = Path(before_dir)
    after_dir = Path(after_dir)
    before_diag = _load(before_dir / "diagnostics.json", {})
    after_diag = _load(after_dir / "diagnostics.json", {})
    before_inv = _load(before_dir / "inventory.json", {})
    after_inv = _load(after_dir / "inventory.json", {})
    before_audit = _load(before_dir / "compatibility.json", {})
    after_audit = _load(after_dir / "compatibility.json", {})
    before_log = _load(before_dir / "log-diagnosis.json", {})
    after_log = _load(after_dir / "log-diagnosis.json", {})

    before_rules = _rule_counters(before_log)
    after_rules = _rule_counters(after_log)
    rule_diffs: Dict[str, Any] = {}
    for rule_id in sorted(set(before_rules) | set(after_rules)):
        diff = _counter_diff(before_rules.get(rule_id, Counter()),
                             after_rules.get(rule_id, Counter()))
        if diff["increased"] or diff["resolved"]:
            rule_diffs[rule_id] = diff

    before_errors = int(before_diag.get("counts", {}).get("log_errors", 0))
    after_errors = int(after_diag.get("counts", {}).get("log_errors", 0))
    audit_baseline_valid = int(before_audit.get("assembly_count", 0) or 0) > 0
    audit_diff = {
        "baseline_valid": audit_baseline_valid,
        "errors": _counter_diff(_audit_counter(before_audit, "errors"),
                                _audit_counter(after_audit, "errors")),
        "warnings": _counter_diff(_audit_counter(before_audit, "warnings"),
                                  _audit_counter(after_audit, "warnings")),
    }
    json_diff = _counter_diff(_json_counter(before_inv), _json_counter(after_inv))
    dll_diff = {
        "baseline_has_hashes": bool(_dll_hashes(before_inv, target_ids)),
        "before": _dll_hashes(before_inv, target_ids),
        "after": _dll_hashes(after_inv, target_ids),
    }
    dll_diff["changed"] = {
        mod_id: sorted(path for path in set(dll_diff["before"].get(mod_id, {})) |
                       set(dll_diff["after"].get(mod_id, {}))
                       if dll_diff["before"].get(mod_id, {}).get(path) !=
                       dll_diff["after"].get(mod_id, {}).get(path))
        for mod_id in sorted(set(dll_diff["before"]) | set(dll_diff["after"]))
    }

    increased_errors = sum(len(item["increased"]) for item in rule_diffs.values())
    resolved_errors = sum(len(item["resolved"]) for item in rule_diffs.values())
    new_audit_errors = len(audit_diff["errors"]["increased"]) if audit_baseline_valid else 0
    static_regression = after_errors > before_errors or increased_errors > 0 or new_audit_errors > 0
    missing_inputs = [name for name in ("diagnostics.json", "log-diagnosis.json",
                                        "inventory.json", "compatibility.json")
                      if not (before_dir / name).is_file() or not (after_dir / name).is_file()]
    if static_regression:
        status = "static_regression"
    elif missing_inputs or not audit_baseline_valid:
        status = "static_incomplete"
    else:
        status = "static_pass"
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "before": str(before_dir),
        "after": str(after_dir),
        "target_ids": list(target_ids),
        "status": status,
        "missing_inputs": missing_inputs,
        "verified": False,
        "note": "static_pass 只表示日志/审计未增加；仍需游戏内功能测试、备份和回滚记录。",
        "log_errors": {"before": before_errors, "after": after_errors,
                       "increased_signatures": increased_errors,
                       "resolved_signatures": resolved_errors},
        "rule_diffs": rule_diffs,
        "json": json_diff,
        "audit": audit_diff,
        "dll_hashes": dll_diff,
        "versions": {"before": _version_summary(before_diag),
                     "after": _version_summary(after_diag)},
    }


def _render(report: Dict[str, Any]) -> str:
    lines = [
        "# 诊断包对比报告",
        "",
        "- 生成时间：{0}".format(report["generated_at"]),
        "- 静态结果：`{0}`".format(report["status"]),
        "- 缺失输入：{0}".format("、".join(report["missing_inputs"]) or "无"),
        "- 游戏内验证：**未完成**（`verified=false`）",
        "- 日志错误：{0} → {1}".format(report["log_errors"]["before"],
                                      report["log_errors"]["after"]),
        "- 新增错误签名：{0}；消失错误签名：{1}".format(
            report["log_errors"]["increased_signatures"],
            report["log_errors"]["resolved_signatures"]),
        "",
        "> {0}".format(report["note"]),
        "",
        "## 日志规则变化",
        "",
    ]
    if not report["rule_diffs"]:
        lines.append("无签名变化。")
    else:
        for rule_id, diff in report["rule_diffs"].items():
            lines.extend(["### {0}".format(rule_id), ""])
            for item in diff["increased"]:
                lines.append("- 增加 {0} → {1}：`{2}`".format(
                    item["before"], item["after"], item["message"]))
            for item in diff["resolved"]:
                lines.append("- 减少 {0} → {1}：`{2}`".format(
                    item["before"], item["after"], item["message"]))
            lines.append("")
    lines.extend([
        "## JSON 严格校验",
        "",
        "- 新增：{0}；消失：{1}".format(len(report["json"]["increased"]),
                                      len(report["json"]["resolved"])),
        "",
        "## 兼容性审计",
        "",
        "- 旧包程序集数：{0}".format("有效" if report["audit"]["baseline_valid"] else "无效/为 0"),
        "- 新增审计错误：{0}；消失审计错误：{1}".format(
            len(report["audit"]["errors"]["increased"]),
            len(report["audit"]["errors"]["resolved"])),
        "",
        "## DLL 哈希",
        "",
        "- 旧包含有哈希：{0}".format("是" if report["dll_hashes"]["baseline_has_hashes"] else "否"),
    ])
    changed = {mod_id: paths for mod_id, paths in report["dll_hashes"]["changed"].items() if paths}
    if not changed:
        lines.append("- 无目标 DLL 哈希变化或缺少基线。")
    else:
        for mod_id, paths in changed.items():
            lines.append("- {0}：{1}".format(mod_id, "、".join(paths)))
    lines.extend([
        "",
        "## 版本变化",
        "",
        "| 组件 | 修复前 | 修复后 |",
        "|------|--------|--------|",
    ])
    for name in report["versions"]["before"]:
        before = report["versions"]["before"][name]
        after = report["versions"]["after"][name]
        lines.append("| {0} | {1} | {2} |".format(
            name, before.get("version") or before.get("error") or "-",
            after.get("version") or after.get("error") or "-"))
    lines.extend([
        "",
        "## 人工验收字段",
        "",
        "- 修改前备份：",
        "- 修改文件与前后 SHA-256：",
        "- 游戏内测试场景与结果：",
        "- 回滚点与回滚结果：",
        "- 新日志路径：",
        "",
    ])
    return "\n".join(lines)


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="对比两个觅长生诊断包；只做静态回归判断")
    parser.add_argument("--before", required=True, type=Path, help="修复前诊断包目录")
    parser.add_argument("--after", required=True, type=Path, help="修复后诊断包目录")
    parser.add_argument("--target-id", action="append", default=[], help="重点核对的工坊 ID，可重复")
    parser.add_argument("--output", type=Path, default=None, help="Markdown 报告路径")
    parser.add_argument("--json", dest="json_output", type=Path, default=None, help="JSON 报告路径")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    for path in (args.before, args.after):
        if not path.is_dir():
            print("[错误] 诊断包目录不存在: {0}".format(path), file=sys.stderr)
            return 2
        if not (path / "diagnostics.json").is_file():
            print("[错误] 缺少 diagnostics.json: {0}".format(path), file=sys.stderr)
            return 2
    report = compare_bundles(args.before, args.after, args.target_id)
    rendered = _render(report)
    print("[完成] {0}；日志错误 {1} → {2}；verified=false".format(
        report["status"], report["log_errors"]["before"], report["log_errors"]["after"]))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        print("[报告] {0}".format(args.output))
    else:
        print(rendered)
    if args.json_output:
        args.json_output.parent.mkdir(parents=True, exist_ok=True)
        args.json_output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print("[JSON] {0}".format(args.json_output))
    return 0 if report["status"] == "static_pass" else 1


if __name__ == "__main__":
    sys.exit(main())
