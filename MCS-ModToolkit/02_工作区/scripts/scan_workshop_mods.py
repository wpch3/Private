#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
觅长生 工坊 Mod 扫描与缺口分析工具 (scan_workshop_mods.py)

功能：
  1. 扫描本地 Steam 创意工坊目录（workshop/content/1189490），逐个 Mod 识别类型。
  2. 区分 DLL 插件型 Mod 与 Next JSON 数据型 Mod。
  3. 读取每个 Mod 的名称、版本、作者、依赖，输出分类清单。
  4. 对照「推荐强力 Mod 清单」，输出缺口分析（缺什么类型 / 建议下载或自制什么）。
  5. 可选：扫描 Next Mod 的 JSON 配置文件，检测非法数字等损坏。

用法（在你本机运行，路径换成你的工坊目录）：
  python scan_workshop_mods.py "D:/steam/steamapps/workshop/content/1189490"
  python scan_workshop_mods.py "D:/steam/steamapps/workshop/content/1189490" -o mod_inventory.md
  python scan_workshop_mods.py "D:/steam/steamapps/workshop/content/1189490" --scan-json

工坊目录结构说明：
  1189490/<ModID>/
      preview.png          预览图
      mod.bin              Steam 工坊元数据（可解析名称/版本/依赖）
      plugins/             DLL 插件（BepInEx）或 Next Mod 目录
        Next/mod<名称>/    Next 数据型 Mod
"""

import argparse
import json
import os
import re
import struct
import sys
from collections import Counter, defaultdict
from datetime import datetime

APP_ID = "1189490"
WORKSHOP_ROOT_NAME = "workshop"

# ---------------------------------------------------------------------------
# 推荐强力 Mod 清单（按类型）。用于缺口分析。
# type: 分类；recommend: 建议；required: 是否强烈建议；how: 获取方式（download/make）
# ---------------------------------------------------------------------------
RECOMMENDED_MODS = [
    # 前置框架
    {"type": "前置框架", "name": "基础框架-BepInEx", "required": True,
     "how": "download", "note": "所有 Mod 的总前置，必须订阅"},
    {"type": "前置框架", "name": "Next - Mod前置框架", "required": True,
     "how": "download", "note": "JSON 数据型 Mod 的前置，保持最新"},
    {"type": "前置框架", "name": "埋久工具库 (HH_MaiJiu)", "required": True,
     "how": "download", "note": "MJSpine/MoreFight/PetSystem/JiuZhou 依赖，版本必须匹配"},

    # 优化 / 兼容 / 防闪退
    {"type": "优化兼容", "name": "内存优化 Mod", "required": True,
     "how": "make", "note": "本项目自制，降低 400+ Mod 的内存与加载压力"},
    {"type": "优化兼容", "name": "Mod 自动排序 / 加载顺序管理", "required": True,
     "how": "make", "note": "本项目自制，按依赖拓扑排序加载，减少冲突"},
    {"type": "优化兼容", "name": "多 Mod 兼容补丁", "required": False,
     "how": "download", "note": "工坊已有，检测多 Mod 冲突并打补丁"},
    {"type": "优化兼容", "name": "旧版 Mod 新版本兼容补丁", "required": False,
     "how": "make", "note": "针对失效的老 Mod 做兼容适配"},

    # 玩法增强
    {"type": "装备功法", "name": "装备所有功法神通与装备 Mod", "required": True,
     "how": "make", "note": "本项目自制，一键装备全部功法/神通/装备"},
    {"type": "装备功法", "name": "更多装备栏", "required": False,
     "how": "download", "note": "工坊已有（更多装备栏·器道版）"},

    # 便利 / 流畅
    {"type": "便利流畅", "name": "Skip Combat / 跳过战斗", "required": False,
     "how": "download", "note": "你已装，确认为最新"},
    {"type": "便利流畅", "name": "游戏速度调节", "required": False,
     "how": "download", "note": "万物编辑器自带，或单独装"},
    {"type": "便利流畅", "name": "自动论道 / 自动结算", "required": False,
     "how": "download", "note": "减少重复操作，间接降负载"},
]

# Mod 类型关键词映射：根据路径/名称特征归类
TYPE_KEYWORDS = {
    "优化兼容": ["优化", "兼容", "fix", "patch", "内存", "排序", "sort", "清理", "clean"],
    "立绘画面": ["立绘", "spine", "画面", "ui", "美化", "texture", "材质"],
    "功法神通": ["功法", "神通", "技能", "skill", "gongfa", "shentong", "剑法", "传承"],
    "丹器炼制": ["炼丹", "炼器", "丹", "器", "liandan", "炼器", "丹方"],
    "剧情拓展": ["剧情", "故事", "plot", "story", "任务", "奇遇"],
    "NPC扩展": ["npc", "人物", "角色", "门派", "关系", "npc拓展"],
    "战斗扩展": ["战斗", "fight", "战斗拓展", "多人战斗", "斗法"],
    "灵兽宠物": ["灵兽", "宠物", "pet", "宝可梦", "lingshou"],
    "地图场景": ["地图", "map", "场景", "九州", "秘境", "dungeon", "副本"],
    "经济系统": ["拍卖", "商店", "交易", "灵石", "货币", "auction", "trade"],
    "前置库": ["工具库", "前置", "framework", "lib", "core", "基础"],
}


def classify_mod(name, mod_dir):
    """根据名称和目录内容判断 Mod 类型。"""
    text = (name or "").lower() + " " + os.path.basename(mod_dir).lower()
    for mod_type, keywords in TYPE_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in text:
                return mod_type
    # 看目录里有没有 Next/mod*
    plugins = os.path.join(mod_dir, "plugins")
    if os.path.isdir(plugins):
        next_dir = os.path.join(plugins, "Next")
        if os.path.isdir(next_dir):
            return "数据Mod(JSON)"
        # 有 dll
        for _, _, files in os.walk(plugins):
            if any(f.lower().endswith(".dll") for f in files):
                return "插件Mod(DLL)"
    return "其他"


def is_dll_mod(mod_dir):
    """判断是否为 DLL 插件型 Mod。"""
    plugins = os.path.join(mod_dir, "plugins")
    if not os.path.isdir(plugins):
        return False
    for _, _, files in os.walk(plugins):
        if any(f.lower().endswith(".dll") for f in files):
            return True
    return False


def is_next_mod(mod_dir):
    """判断是否为 Next 数据型 Mod。"""
    return os.path.isdir(os.path.join(mod_dir, "plugins", "Next"))


def read_mod_bin(mod_dir):
    """
    读取 mod.bin（Steam 工坊元数据二进制）。
    mod.bin 前 4 字节是 magic，后面是 JSON 字符串。
    不同版本格式略有差异，这里做容错解析。
    """
    mod_bin = os.path.join(mod_dir, "mod.bin")
    if not os.path.isfile(mod_bin):
        return {}
    try:
        with open(mod_bin, "rb") as f:
            data = f.read()
    except OSError:
        return {}
    # 尝试找到 JSON 起始位置（跳过二进制头）
    # 常见：前 4 字节 magic + 长度，或直接以 { 开头
    json_start = -1
    for i in range(len(data) - 1):
        if data[i:i+1] == b"{" and data[i+1:i+2].isdigit():
            json_start = i
            break
    if json_start == -1:
        # 尝试找第一个 {
        json_start = data.find(b"{")
    if json_start == -1:
        return {}
    try:
        json_str = data[json_start:].decode("utf-8", errors="replace")
        obj = json.loads(json_str)
        return obj
    except (json.JSONDecodeError, ValueError):
        return {}


def scan_workshop(root):
    """扫描工坊根目录，返回 Mod 清单。"""
    mods = []
    if not os.path.isdir(root):
        return mods

    for entry in sorted(os.listdir(root)):
        mod_dir = os.path.join(root, entry)
        if not os.path.isdir(mod_dir):
            continue
        # 跳过非 Mod 目录（如 BepInEx 本体所在目录已是 Mod）
        if not entry.isdigit():
            continue

        meta = read_mod_bin(mod_dir)
        # Steam 工坊元数据字段名兼容
        name = meta.get("name") or meta.get("title") or meta.get("Name") or ""
        author = meta.get("author") or meta.get("Author") or ""
        version = meta.get("version") or meta.get("Version") or ""
        # 依赖（Steam workshop requireditems 通常在外部，这里读描述里的线索）
        description = meta.get("description") or meta.get("Description") or ""

        mods.append({
            "id": entry,
            "dir": mod_dir,
            "name": name or f"(未命名 Mod)",
            "author": author,
            "version": version,
            "description": description,
            "type": classify_mod(name, mod_dir),
            "is_dll": is_dll_mod(mod_dir),
            "is_next": is_next_mod(mod_dir),
        })
    return mods


def scan_json_illegal(root):
    """扫描 Next Mod 的 JSON，检测非法数字 '...' 等损坏。"""
    findings = []
    if not os.path.isdir(root):
        return findings
    for dirpath, _, filenames in os.walk(root):
        # 只看 plugins/Next 下
        if "Next" not in dirpath.replace("\\", "/"):
            continue
        for fn in filenames:
            if not fn.lower().endswith(".json"):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                with open(fp, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                if re.search(r":\s*\.\.\.\s*[,}\n]", content) or re.search(r"\[\s*\.\.\.\s*,", content):
                    findings.append(fp)
            except (OSError, UnicodeDecodeError):
                continue
    return findings


def render_inventory(mods, root):
    out = []
    out.append("# 觅长生 工坊 Mod 清单与缺口分析")
    out.append("")
    out.append(f"- **扫描目录**: `{root}`")
    out.append(f"- **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    out.append(f"- **Mod 总数**: {len(mods)}")
    out.append("")

    # 按类型统计
    type_counter = Counter(m["type"] for m in mods)
    out.append("## 按类型统计")
    out.append("")
    out.append("| 类型 | 数量 |")
    out.append("|------|------|")
    for t, c in type_counter.most_common():
        out.append(f"| {t} | {c} |")
    out.append("")

    # DLL vs JSON 统计
    dll_count = sum(1 for m in mods if m["is_dll"])
    next_count = sum(1 for m in mods if m["is_next"])
    out.append(f"**构成**: DLL 插件型 Mod {dll_count} 个，Next 数据型 Mod {next_count} 个")
    out.append("")

    # 分类清单
    out.append("## 分类 Mod 清单")
    out.append("")
    for mod_type in sorted(type_counter.keys()):
        group = [m for m in mods if m["type"] == mod_type]
        out.append(f"### {mod_type}（{len(group)} 个）")
        out.append("")
        out.append("| ID | 名称 | 作者 | 版本 | 形式 | 工坊链接 |")
        out.append("|----|------|------|------|------|----------|")
        for m in sorted(group, key=lambda x: x["name"]):
            form = "DLL" if m["is_dll"] else ("Next" if m["is_next"] else "?")
            link = f"https://steamcommunity.com/sharedfiles/filedetails/?id={m['id']}"
            out.append(f"| {m['id']} | {m['name']} | {m['author'] or '-'} | {m['version'] or '-'} | {form} | [链接]({link}) |")
        out.append("")

    # 缺口分析
    out.append("## 缺口分析（对照推荐强力 Mod 清单）")
    out.append("")
    out.append("下表列出推荐 Mod，并标注你库里是否已有（按名称/关键词匹配）。")
    out.append("")
    out.append("| 类型 | 推荐 Mod | 必需 | 获取方式 | 状态 | 说明 |")
    out.append("|------|----------|------|----------|------|------|")

    all_names = " ".join(m["name"] for m in mods)
    for rec in RECOMMENDED_MODS:
        # 简单关键词匹配判断是否已存在
        rec_name = rec["name"]
        # 取关键词（去掉"Mod"等通用词）
        keywords = [k for k in re.findall(r"[\u4e00-\u9fff]+|[A-Za-z]+", rec_name) if k not in ("Mod", "mod")]
        found = any(kw in all_names for kw in keywords) if keywords else False
        status = "✅ 已有" if found else "❌ 缺失"
        if rec["how"] == "make" and not found:
            status = "🔨 需自制"
        how_map = {"download": "下载", "make": "自制"}
        out.append(f"| {rec['type']} | {rec_name} | {'是' if rec['required'] else '否'} | "
                   f"{how_map.get(rec['how'], rec['how'])} | {status} | {rec['note']} |")
    out.append("")

    # 建议
    out.append("## 建议优先级")
    out.append("")
    out.append("**立即处理（防崩溃）**：")
    out.append("1. 更新 Next 前置框架到最新版（解决 RandomMap.json 解析 + 配置类型报错）。")
    out.append("2. 更新埋久工具库到最新版，并同步更新 MJSpine / MoreFight / PetSystem / JiuZhou（解决 HH_MaiJiu 反射报错）。")
    out.append("3. 更新等价交换转化桌，排查 addItem 补丁冲突源。")
    out.append("")
    out.append("**自制 Mod（本项目提供源码）**：")
    out.append("1. 内存优化 Mod —— 降低 400+ Mod 的内存占用与加载压力。")
    out.append("2. Mod 自动排序 Mod —— 按依赖拓扑排序加载，减少冲突与闪退。")
    out.append("3. 装备所有功法神通与装备 Mod —— 一键全装备。")
    out.append("")
    out.append("**可下载补充**：")
    out.append("- 多 Mod 兼容补丁（已有，保持最新）")
    out.append("- 更多装备栏·器道版（已有）")
    out.append("- 自动论道 / 跳过战斗（已有，保持最新，间接降负载）")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="觅长生 工坊 Mod 扫描与缺口分析")
    ap.add_argument("root", help="工坊目录，如 D:/steam/steamapps/workshop/content/1189490")
    ap.add_argument("-o", "--output", default=None, help="报告输出路径")
    ap.add_argument("--scan-json", action="store_true", help="额外扫描 Next JSON 配置损坏")
    args = ap.parse_args()

    root = args.root
    if not os.path.isdir(root):
        print(f"[错误] 目录不存在: {root}", file=sys.stderr)
        sys.exit(1)

    mods = scan_workshop(root)
    print(f"[扫描] 发现 {len(mods)} 个 Mod")
    report = render_inventory(mods, root)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"[完成] 清单已写入: {args.output}")
    else:
        print(report)

    if args.scan_json:
        findings = scan_json_illegal(root)
        if findings:
            print("\n[JSON 扫描] 发现含非法数字的配置文件：")
            for fp in findings:
                print(f"  - {fp}")
        else:
            print("\n[JSON 扫描] 未发现含非法数字的配置文件。")


if __name__ == "__main__":
    main()
