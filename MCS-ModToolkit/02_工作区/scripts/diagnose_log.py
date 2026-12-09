#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
觅长生 Mod 日志诊断工具 (diagnose_log.py)

功能：
  1. 解析 BepInEx 的 LogOutput.log，提取全部 ERROR / 异常行。
  2. 按根因分类，输出带修复建议的 Markdown 报告。
  3. 识别受影响的 Mod（按工坊 ID / 路径 / 名称）。
  4. 可选：扫描本地工坊目录，定位缺失/损坏的配置文件。

用法：
  python diagnose_log.py <LogOutput.log 路径> [-o 报告输出路径]
  python diagnose_log.py <LogOutput.log> --scan <workshop/content/1189490 目录>

示例：
  python diagnose_log.py /tmp/arena-coding-uploads/LogOutput.log
  python diagnose_log.py D:/steam/steamapps/workshop/content/1189490/../LogOutput.log \
      --scan D:/steam/steamapps/workshop/content/1189490
"""

import argparse
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime

# ---------------------------------------------------------------------------
# 规则定义：每条正则匹配一类报错，绑定根因、影响范围与修复建议。
# 正则基于 觅长生 BepInEx 5.x 实际日志格式调校。
# ---------------------------------------------------------------------------

RULES = [
    {
        "id": "HH_MAIJIU_TYPE_RESOLVE",
        "name": "HH_MaiJiu 程序集类型解析失败（版本不匹配）",
        "pattern": re.compile(
            r"Could not resolve type[^\n]*assembly:HH_MaiJiu"
            r"|Could not load type of field '[^']+'[^\n]*HH_MaiJiu"
        ),
        "severity": "严重",
        "cause": "埋久工具库提供的 HH_MaiJiu.dll 版本与依赖它的 Mod 编译时版本不一致，"
                 "反射加载字段类型时找不到对应类型。",
        "fix": [
            "到创意工坊把「埋久工具库」更新到最新版（确保 HH_MaiJiu.dll 版本足够新）。",
            "同步更新受影响的 Mod：自定义动态立绘、多人战斗拓展、灵兽框架、九州 到匹配版本。",
            "确认 HH_MaiJiu.dll 与这些 Mod 的 dll 都在 BepInEx/plugins 下，且无多份副本。",
        ],
    },
    {
        "id": "NEXT_UNKNOWN_SETTING",
        "name": "Next 配置类型不支持（Next 版本过旧）",
        "pattern": re.compile(r"Unknown mod setting type: (Dropdown|Custom|Toggle)"),
        "severity": "严重",
        "cause": "部分 Mod 使用了 Next 较新版本才支持的配置类型（Dropdown/Custom），"
                 "当前 Next 框架版本过旧无法识别。",
        "fix": [
            "把 Next 前置框架（Next - Mod前置框架）更新到创意工坊最新版。",
            "Next 升级后重启游戏，这些配置项即可正常识别。",
        ],
    },
    {
        "id": "NEXT_RANDOMMAP_PARSE",
        "name": "Next 副本 JSON 解析失败（Next 版本过旧/数据格式不符）",
        "pattern": re.compile(
            r"RandomMap\.json 解析失败|加载mod 数据出错.*RandomMap"
        ),
        "severity": "严重",
        "cause": "Mod 的 Data/FuBenJsonData/*/RandomMap.json 在 Next 当前版本下解析时抛空引用，"
                 "通常是 Next 版本过旧，或该 JSON 格式与 Next 不兼容。",
        "fix": [
            "升级 Next 前置框架到最新版（多数情况可解决）。",
            "若升级后仍报错，找到报错日志里点名的 Mod（灵界/九州/雍州/颍州/多人战斗拓展），"
            "到工坊检查其 RandomMap.json 是否为最新格式，或更新该 Mod。",
        ],
    },
    {
        "id": "HARMONY_ADDITEM_PATCH",
        "name": "Harmony 补丁 addItem 冲突（多 Mod 同补丁）",
        "pattern": re.compile(
            r"Failed to patch void KBEngine\.Avatar::addItem[^\n]*__args does not contain a valid index"
        ),
        "severity": "中",
        "cause": "等价交换转化桌等 Mod 用 Harmony 补丁 KBEngine.Avatar.addItem，"
                 "补丁参数索引无效，且常因多个 Mod 同时补丁同一方法而冲突。",
        "fix": [
            "更新「等价交换转化桌」到最新版。",
            "用二分法排查：暂时禁用其他补丁 addItem 的 Mod，定位冲突源后二选一。",
            "该错误一般不影响游戏主流程，快捷键功能仍可用，但建议消除以避免潜在崩溃。",
        ],
    },
    {
        "id": "INCOMPATIBLE_PET",
        "name": "Mod 声明与 MaiJiu.MCS.Pet 不兼容",
        "pattern": re.compile(
            r"Could not load \[[^\]]+\] because it is incompatible with: MaiJiu\.MCS\.Pet"
        ),
        "severity": "中",
        "cause": "MCSQuanLiuPaiData 声明了与灵兽系统 (MaiJiu.MCS.Pet) 的硬不兼容。",
        "fix": [
            "更新 MCSQuanLiuPaiData 到支持当前灵兽框架的版本。",
            "或更新灵兽框架 (PetSystem) 到与该 Mod 兼容的版本。",
        ],
    },
    {
        "id": "NEXTMORECOMMAND_DEP",
        "name": "NextMoreCommand 依赖 GUID 不匹配",
        "pattern": re.compile(
            r"Could not load \[UnsubscribeNextMoreCommandOld[^\]]*\]"
            r"[^\n]*missing dependencies: skyswordkill\.plugin\.NextMoreCommand"
        ),
        "severity": "低",
        "cause": "UnsubscribeNextMoreCommandOld 依赖旧版插件 ID skyswordkill.plugin.NextMoreCommand，"
                 "但你装的是新版 NextMoreCommands（插件 ID 不同），导致依赖声明对不上。",
        "fix": [
            "卸载 UnsubscribeNextMoreCommandOld（它仅用于清理旧版，新版 NextMoreCommands 已不需要）。",
            "或确认 NextMoreCommands 为最新版后，移除这个清理工具。",
        ],
    },
    {
        "id": "AUTOCHECK_NRE",
        "name": "AutoCheckModIdConflict 检查器自身空引用崩溃",
        "pattern": re.compile(
            r"载入Mod【[^】]+】的ModIdData时出错"
        ),
        "severity": "低",
        "cause": "AutoCheckModIdConflict 这个诊断 Mod 自身代码在读取某些 Mod 元数据时字段缺失，"
                 "抛出空引用（错误信息与 Object reference not set 通常在相邻两行）。"
                 "不是被检查 Mod 的问题。",
        "fix": [
            "更新 AutoCheckModIdConflict 到最新版。",
            "若仍崩溃，可临时禁用它——它只是诊断工具，不影响游戏运行。",
        ],
    },
    {
        "id": "JSON_INVALID_NUMBER",
        "name": "配置文件含非法数字（...）",
        "pattern": re.compile(
            r"JsonReaderException[^\n]*is not a valid number"
        ),
        "severity": "中",
        "cause": "某个 Next Mod 的配置 JSON 里把数值写成了 '...'，导致 Newtonsoft.Json 解析失败。",
        "fix": [
            "用 scan_workshop_mods.py --scan-json 扫描 plugins/Next 下所有 json，"
            "定位含 '...' 的配置文件。",
            "手动把该数值修正为合法数字后重启游戏。",
        ],
    },
    {
        "id": "XINYUYUE_LOAD",
        "name": "XinYuYueTools 加载失败",
        "pattern": re.compile(r"XinYuYueTools 加载"),
        "severity": "低",
        "cause": "XinYuYueTools 插件加载过程报错，可能依赖缺失或与游戏版本不匹配。",
        "fix": [
            "到工坊检查 XinYuYueTools 是否为最新版本，更新或重新订阅。",
        ],
    },
    {
        "id": "MCSEXTRA_INIT",
        "name": "MCSExtraTools 初始化失败（多为 HH_MaiJiu 连锁）",
        "pattern": re.compile(
            r"MCSExtraTools[^\n]*初始化[^\n]*失败|自动反射初始化出现问题"
        ),
        "severity": "中",
        "cause": "多为 HH_MaiJiu 版本不匹配的连锁反应——MCSExtraTools 通过反射初始化物品吸收、"
                 "NPC 物品吸收、物品类型时，因目标 Mod 依赖的 HH_MaiJiu 类型无法解析而失败。",
        "fix": [
            "优先修复 HH_MaiJiu 版本不匹配（见对应分类），本类报错通常随之消失。",
        ],
    },
    {
        "id": "GENERIC_ERROR",
        "name": "其他未分类错误",
        "pattern": re.compile(r"\[Error"),
        "severity": "提示",
        "cause": "未被上述规则覆盖的报错行。",
        "fix": [
            "查看下方原始日志行，结合上下文定位。",
        ],
    },
]

# 从日志行中提取工坊 ID（路径形如 ...\workshop\content\1189490\<ID>\...）
ID_PATTERN = re.compile(r"workshop[\\/]+content[\\/]+1189490[\\/]+(\d{6,12})", re.IGNORECASE)

# 提取 Mod 名称（Loading [名称 版本] 形式）
LOAD_PATTERN = re.compile(r"Loading \[([^\]]+)\]")


def extract_mod_ids(text):
    """从一段日志文本中提取所有工坊 Mod ID。"""
    return sorted(set(ID_PATTERN.findall(text)))


def classify_line(line):
    """对单行日志匹配规则，返回 (rule_id, match)。优先匹配更具体的规则。"""
    # 按规则 id 顺序匹配，前面的更具体
    for rule in RULES:
        if rule["pattern"].search(line):
            return rule["id"], rule["pattern"].search(line)
    return None, None


def diagnose(log_path):
    """主诊断函数：读取日志，分类所有错误。"""
    if not os.path.isfile(log_path):
        print(f"[错误] 找不到日志文件: {log_path}", file=sys.stderr)
        return None

    with open(log_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    errors = []  # 每项: (line_no, rule_id, raw_line)
    all_mod_ids = set()

    for idx, raw in enumerate(lines, start=1):
        # 收集所有工坊 ID（用于统计库内 Mod）
        for mid in ID_PATTERN.findall(raw):
            all_mod_ids.add(mid)

        if "[Error" in raw or "Exception" in raw or "解析失败" in raw:
            rule_id, _ = classify_line(raw)
            errors.append((idx, rule_id, raw.rstrip("\r\n")))

    # 按规则聚合
    by_rule = defaultdict(list)
    for line_no, rule_id, raw in errors:
        by_rule[rule_id].append((line_no, raw))

    # 统计加载成功的插件数
    loaded_count = sum(1 for l in lines if "Loading [" in l)
    # 只统计插件加载失败；"Could not load type/field" 是类型解析连锁，不是插件数。
    failed_count = sum(1 for l in lines if "Could not load [" in l)

    result = {
        "log_path": log_path,
        "total_lines": len(lines),
        "total_errors": len(errors),
        "loaded_plugins": loaded_count,
        "could_not_load": failed_count,
        "all_mod_ids": sorted(all_mod_ids),
        "by_rule": by_rule,
        "unclassified": [e for e in errors if e[1] is None],
    }
    return result


def find_rule(rule_id):
    for r in RULES:
        if r["id"] == rule_id:
            return r
    return None


def render_report(result):
    """渲染 Markdown 诊断报告。"""
    out = []
    out.append("# 觅长生 Mod 日志诊断报告")
    out.append("")
    out.append(f"- **日志文件**: `{result['log_path']}`")
    out.append(f"- **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    out.append(f"- **日志总行数**: {result['total_lines']}")
    out.append(f"- **报错总数**: {result['total_errors']}")
    out.append(f"- **已加载插件行**: {result['loaded_plugins']}")
    out.append(f"- **Could not load 数**: {result['could_not_load']}")
    out.append(f"- **日志中识别到的工坊 Mod ID 数**: {len(result['all_mod_ids'])}")
    out.append("")
    out.append("## 报错分类汇总")
    out.append("")
    out.append("| 根因 | 严重度 | 数量 |")
    out.append("|------|--------|------|")

    order = ["HH_MAIJIU_TYPE_RESOLVE", "NEXT_UNKNOWN_SETTING", "NEXT_RANDOMMAP_PARSE",
             "HARMONY_ADDITEM_PATCH", "INCOMPATIBLE_PET", "NEXTMORECOMMAND_DEP",
             "AUTOCHECK_NRE", "JSON_INVALID_NUMBER", "XINYUYUE_LOAD", "MCSEXTRA_INIT"]
    for rid in order:
        if rid in result["by_rule"]:
            r = find_rule(rid)
            out.append(f"| {r['name']} | {r['severity']} | {len(result['by_rule'][rid])} |")
    if result["unclassified"]:
        out.append(f"| 其他未分类 | 提示 | {len(result['unclassified'])} |")
    out.append("")

    # 逐类详情
    for rid in order:
        if rid not in result["by_rule"]:
            continue
        r = find_rule(rid)
        out.append(f"## {r['name']}（{r['severity']}，{len(result['by_rule'][rid])} 条）")
        out.append("")
        out.append(f"**根因**：{r['cause']}")
        out.append("")
        out.append("**修复建议**：")
        for i, fix in enumerate(r["fix"], 1):
            out.append(f"{i}. {fix}")
        out.append("")
        out.append("**受影响日志行**（前 10 条）：")
        out.append("```")
        for line_no, raw in result["by_rule"][rid][:10]:
            out.append(f"L{line_no}: {raw}")
        out.append("```")
        out.append("")

    # 受影响 Mod ID 清单
    if result["all_mod_ids"]:
        out.append("## 日志中出现的全部工坊 Mod ID")
        out.append("")
        out.append("以下 ID 可配合工坊链接核对：`https://steamcommunity.com/sharedfiles/filedetails/?id=<ID>`")
        out.append("")
        for i, mid in enumerate(result["all_mod_ids"], 1):
            out.append(f"- {mid}")
        out.append("")

    # 未分类错误
    if result["unclassified"]:
        out.append("## 其他未分类错误（需人工查看）")
        out.append("")
        out.append("```")
        for line_no, _rid, raw in result["unclassified"][:20]:
            out.append(f"L{line_no}: {raw}")
        out.append("```")
        out.append("")

    return "\n".join(out)


def scan_json_for_illegal_number(root):
    """扫描目录下所有 .json，定位含非法数字 '...' 的文件。"""
    findings = []
    if not os.path.isdir(root):
        return findings
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if not fn.lower().endswith(".json"):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                with open(fp, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                # 粗略检测：出现单独的 '...' 作为值
                if re.search(r":\s*\.\.\.\s*[,}\n]", content) or re.search(r"\[\s*\.\.\.\s*,", content):
                    findings.append(fp)
            except (OSError, UnicodeDecodeError):
                continue
    return findings


def main():
    ap = argparse.ArgumentParser(description="觅长生 Mod 日志诊断工具")
    ap.add_argument("log_path", help="LogOutput.log 文件路径")
    ap.add_argument("-o", "--output", default=None, help="报告输出路径（默认打印到 stdout）")
    ap.add_argument("--scan", default=None, help="可选：扫描本地工坊目录，定位损坏配置文件")
    args = ap.parse_args()

    result = diagnose(args.log_path)
    if result is None:
        sys.exit(1)

    report = render_report(result)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"[完成] 报告已写入: {args.output}")
    else:
        print(report)

    # 额外扫描
    if args.scan:
        findings = scan_json_for_illegal_number(args.scan)
        if findings:
            print("\n[扫描] 发现含非法数字 '...' 的 JSON 文件：")
            for fp in findings:
                print(f"  - {fp}")
        else:
            print("\n[扫描] 未发现含非法数字的 JSON 文件。")

    # 退出码：有严重错误返回 1
    if result["by_rule"].get("HH_MAIJIU_TYPE_RESOLVE") or \
       result["by_rule"].get("NEXT_UNKNOWN_SETTING") or \
       result["by_rule"].get("NEXT_RANDOMMAP_PARSE"):
        sys.exit(1)


if __name__ == "__main__":
    main()
