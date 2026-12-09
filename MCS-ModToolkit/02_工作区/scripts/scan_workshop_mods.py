#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""觅长生 Steam 创意工坊扫描与缺口分析。

修复重点：
  * mod.bin 是 .NET BinaryFormatter（MS-NRBF），不再按 JSON 猜解析。
  * 名称/作者/版本优先取 mod.bin、Next 的 modConfig.json 和 Steam ACF；
    解析失败会明确标注，绝不把 SteamID 当作者。
  * 缺口匹配使用每个推荐项的精确别名，不再“任意一个词命中就算已有”。
  * 可选输出 JSON，便于其他 Python 工具继续处理。

用法：
  python scan_workshop_mods.py "D:/Steam/steamapps/workshop/content/1189490"
  python scan_workshop_mods.py "D:/Steam/steamapps/workshop/content/1189490" \
      --acf "D:/Steam/steamapps/workshop/appworkshop_1189490.acf" \
      --scan-json --json mod_inventory.json -o mod_inventory.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from nrbf import NRBFError, read_mod_bin

APP_ID = "1189490"
MAX_JSON_BYTES = 32 * 1024 * 1024


# ---------------------------------------------------------------------------
# 推荐清单与精确别名。how=make 表示本项目应提供源码，而不是去工坊找。
# ---------------------------------------------------------------------------

RECOMMENDED_MODS = [
    {"type": "前置框架", "name": "基础框架-BepInEx", "required": True,
     "how": "download", "aliases": ["bepinex", "bepinex5", "bepinex 5"],
     "note": "所有 Mod 的总前置；优先识别 BepInEx/core/BepInEx.dll"},
    {"type": "前置框架", "name": "Next - Mod前置框架", "required": True,
     "how": "download", "aliases": ["next - mod前置框架", "next mod前置框架",
                                    "next-mod前置框架", "next框架", "next framework"],
     "note": "JSON 数据型 Mod 的前置，保持最新"},
    {"type": "前置框架", "name": "埋久工具库 (HH_MaiJiu)", "required": True,
     "how": "download", "aliases": ["埋久工具库", "hh_maijiu", "hhmaijiu"],
     "note": "MJSpine/MoreFight/PetSystem/JiuZhou 依赖，版本必须匹配"},

    {"type": "优化兼容", "name": "内存优化 Mod", "required": True,
     "how": "make", "aliases": ["mcs.memoryoptimizer", "mcsmemoryoptimizer",
                                "觅长生内存优化", "内存优化mod"],
     "note": "本项目自制，含定时工作集清理"},
    {"type": "优化兼容", "name": "Mod 兼容审计 / 依赖检查", "required": True,
     "how": "make", "aliases": ["mcs.modsorter", "mcsmodsorter",
                                "觅长生mod兼容检查", "觅长生mod自动排序"],
     "note": "BepInEx 已按 GUID 和依赖拓扑排序；文件名/目录不能控制顺序，本项目只做兼容审计"},
    {"type": "优化兼容", "name": "多 Mod 兼容补丁", "required": False,
     "how": "download", "aliases": ["多mod兼容补丁", "多mod兼容", "mod兼容补丁",
                                    "autocheckmodidconflict"],
     "note": "工坊已有，保持最新"},
    {"type": "优化兼容", "name": "旧版 Mod 新版本兼容补丁", "required": False,
     "how": "download", "aliases": ["旧版mod新版本兼容补丁", "老mod兼容补丁"],
     "note": "优先使用工坊现有补丁；没有时按具体日志逐个适配"},

    {"type": "装备功法", "name": "装备所有功法神通与装备 Mod", "required": True,
     "how": "make", "aliases": ["mcs.equipall", "mcsequipall", "觅长生一键全装备"],
     "note": "本项目自制，一键装备已学功法/神通与每类最优装备"},
    {"type": "装备功法", "name": "更多装备栏", "required": False,
     "how": "download", "aliases": ["更多装备栏", "额外装备栏", "more equipment slots"],
     "note": "工坊已有（更多装备栏·器道版）"},

    {"type": "便利流畅", "name": "Skip Combat / 跳过战斗", "required": False,
     "how": "download", "aliases": ["skip combat", "skipcombat", "跳过战斗"],
     "note": "确认保持最新"},
    {"type": "便利流畅", "name": "游戏速度调节", "required": False,
     "how": "download", "aliases": ["游戏速度调节", "游戏速度", "gamespeed", "time speed"],
     "note": "万物编辑器自带，或单独安装"},
    {"type": "便利流畅", "name": "自动论道 / 自动结算", "required": False,
     "how": "download", "aliases": ["自动论道", "自动结算", "auto lundao", "autolundao"],
     "note": "减少重复操作，间接降低负载"},
]

# 分类使用较长的词，避免“丹/器/图”等单字把大量 Mod 误归类。
TYPE_RULES = [
    ("前置库", [("bepinex", 8), ("hh_maijiu", 8), ("埋久工具库", 8),
                ("mod前置框架", 8), ("前置框架", 6), ("framework", 4),
                ("工具库", 5), ("next.dll", 5)]),
    ("优化兼容", [("内存优化", 8), ("内存清理", 8), ("自动排序", 7),
                  ("加载顺序", 6), ("兼容补丁", 7), ("多mod兼容", 7),
                  ("autocheckmodidconflict", 7), ("优化", 4), ("兼容", 3),
                  ("fix", 3), ("patch", 3), ("memory", 4), ("cleaner", 4)]),
    ("立绘画面", [("动态立绘", 7), ("立绘", 6), ("spine", 5), ("美化", 5),
                  ("texture", 4), ("材质", 4), ("画面", 3), ("ui", 2)]),
    ("功法神通", [("功法", 5), ("神通", 5), ("剑法", 5), ("技能", 4),
                  ("传承", 3), ("gongfa", 5), ("shentong", 5), ("skill", 3)]),
    ("丹器炼制", [("炼丹", 6), ("炼器", 6), ("丹方", 5), ("丹药", 5),
                  ("法宝", 4), ("器物", 4), ("liandan", 5), ("lianqi", 5)]),
    ("剧情拓展", [("剧情", 5), ("故事", 4), ("奇遇", 4), ("任务", 3),
                  ("plot", 4), ("story", 4), ("quest", 3)]),
    ("NPC扩展", [("npc", 4), ("人物", 3), ("角色", 3), ("门派", 3), ("关系", 2)]),
    ("战斗扩展", [("多人战斗", 7), ("战斗拓展", 6), ("战斗", 4), ("斗法", 4),
                  ("fight", 3), ("combat", 3)]),
    ("灵兽宠物", [("灵兽", 6), ("宠物", 5), ("宝可梦", 5), ("petsystem", 6),
                  ("pet", 3), ("lingshou", 5)]),
    ("地图场景", [("地图", 5), ("场景", 4), ("九州", 5), ("秘境", 4),
                  ("dungeon", 4), ("randommap", 6), ("map", 2)]),
    ("经济系统", [("拍卖", 5), ("商店", 4), ("交易", 4), ("灵石", 3),
                  ("货币", 3), ("auction", 5), ("trade", 3)]),
]


def _norm(text: Any) -> str:
    if text is None:
        return ""
    text = str(text).strip().lower()
    text = text.replace("＿", "_").replace("－", "-").replace("—", "-")
    return re.sub(r"[\s_\-/\\]+", "", text)


def _md(value: Any) -> str:
    if value is None or value == "":
        return "-"
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return ", ".join(_as_text(item) for item in value)
    return str(value).strip()


def _first_text(*values: Any) -> str:
    for value in values:
        text = _as_text(value)
        if text:
            return text
    return ""


def _read_json(path: str) -> Optional[Dict[str, Any]]:
    try:
        if os.path.getsize(path) > MAX_JSON_BYTES:
            return None
        with open(path, "rb") as handle:
            content, _encoding = _decode_json_text(handle.read())
        value = json.loads(content, parse_constant=_reject_json_constant)
        return value if isinstance(value, dict) else None
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError):
        return None


def _walk_files(root: str, limit: int = 20_000) -> Iterable[Tuple[str, List[str]]]:
    """Yield (directory, filenames), pruning obvious junk and bounding work."""
    count = 0
    skip_dirs = {".git", ".svn", "__pycache__", "node_modules", "bin", "obj",
                 ".mcs-backups", ".mcs-json-backups"}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d.lower() not in skip_dirs]
        count += 1
        if count > limit:
            return
        yield dirpath, filenames


def find_next_configs(mod_dir: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    for dirpath, filenames in _walk_files(mod_dir, limit=4000):
        for filename in filenames:
            if filename.lower() != "modconfig.json":
                continue
            path = os.path.join(dirpath, filename)
            metadata = _read_json(path)
            rel = os.path.relpath(path, mod_dir)
            if metadata is None:
                findings.append({"path": path, "relative_path": rel,
                                 "metadata": {}, "parse_error": True})
            else:
                findings.append({"path": path, "relative_path": rel,
                                 "metadata": metadata, "parse_error": False})
    return findings


def find_sidecar_manifests(mod_dir: str) -> List[Dict[str, Any]]:
    names = {"manifest.json", "mod.json", "modinfo.json", "about.json"}
    findings: List[Dict[str, Any]] = []
    for dirpath, filenames in _walk_files(mod_dir, limit=4000):
        for filename in filenames:
            if filename.lower() not in names:
                continue
            path = os.path.join(dirpath, filename)
            metadata = _read_json(path)
            if metadata is not None:
                findings.append({"path": path,
                                 "relative_path": os.path.relpath(path, mod_dir),
                                 "metadata": metadata})
    return findings


def find_dlls(mod_dir: str) -> List[str]:
    dlls: List[str] = []
    for dirpath, filenames in _walk_files(mod_dir, limit=4000):
        parts = [p.lower() for p in os.path.relpath(dirpath, mod_dir).split(os.sep)]
        if "core" in parts and "bepinex" in parts:
            continue
        for filename in filenames:
            if filename.lower().endswith(".dll"):
                dlls.append(os.path.join(dirpath, filename))
                if len(dlls) >= 1000:
                    return dlls
    return dlls


# ---------------------------------------------------------------------------
# Valve KeyValues / ACF parsing
# ---------------------------------------------------------------------------


def _vdf_unescape(value: str) -> str:
    replacements = {"n": "\n", "r": "\r", "t": "\t", '"': '"', "\\": "\\"}
    return re.sub(r"\\(.)", lambda match: replacements.get(match.group(1),
                                                             match.group(1)),
                  value, flags=re.DOTALL)


def _vdf_tokens(text: str) -> List[str]:
    tokens: List[str] = []
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        if char.isspace():
            index += 1
            continue
        if text.startswith("//", index):
            newline = text.find("\n", index + 2)
            index = length if newline < 0 else newline + 1
            continue
        if char in "{}":
            tokens.append(char)
            index += 1
            continue
        if char == '"':
            index += 1
            value: List[str] = []
            while index < length:
                char = text[index]
                if char == "\\" and index + 1 < length:
                    value.append(char)
                    value.append(text[index + 1])
                    index += 2
                    continue
                if char == '"':
                    index += 1
                    break
                value.append(char)
                index += 1
            else:
                raise ValueError("unterminated quoted ACF value")
            tokens.append(_vdf_unescape("".join(value)))
            continue
        start = index
        while index < length and not text[index].isspace() and text[index] not in "{}":
            index += 1
        if start == index:
            raise ValueError(f"unexpected ACF character at offset {index}")
        tokens.append(text[start:index])
    return tokens


def parse_keyvalues(text: str) -> Dict[str, Any]:
    """Parse Valve KeyValues/ACF without evaluating any content."""
    tokens = _vdf_tokens(text)
    position = 0

    def parse_value() -> Any:
        nonlocal position
        if position >= len(tokens):
            raise ValueError("unexpected end of ACF")
        token = tokens[position]
        if token == "{":
            position += 1
            return parse_object()
        position += 1
        return token

    def parse_object() -> Dict[str, Any]:
        nonlocal position
        result: Dict[str, Any] = {}
        while position < len(tokens):
            token = tokens[position]
            if token == "}":
                position += 1
                return result
            if token == "{":
                raise ValueError("unexpected '{' in ACF object")
            position += 1
            result[token] = parse_value()
        raise ValueError("unterminated ACF object")

    if not tokens:
        return {}
    if tokens[0] != "{":
        # ACF files normally have one top-level key (for example AppWorkshop).
        key = tokens[0]
        position = 1
        value = parse_value()
        if position != len(tokens):
            raise ValueError("trailing data after ACF root")
        return {key: value}
    value = parse_value()
    if position != len(tokens) or not isinstance(value, dict):
        raise ValueError("invalid ACF root")
    return value


def read_acf(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8-sig", errors="replace") as handle:
        return parse_keyvalues(handle.read())


def discover_acf(root: str, explicit: Optional[str] = None) -> Optional[str]:
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    root_abs = os.path.abspath(root)
    filename = f"appworkshop_{APP_ID}.acf"
    candidates: List[str] = []
    if os.path.basename(root_abs).lower() == APP_ID:
        candidates.append(os.path.join(os.path.dirname(root_abs), filename))
    candidates.extend([
        os.path.join(root_abs, filename),
        os.path.join(root_abs, "workshop", filename),
        os.path.join(root_abs, "steamapps", "workshop", filename),
    ])
    current = root_abs
    for _ in range(5):
        candidates.extend([
            os.path.join(current, filename),
            os.path.join(current, "workshop", filename),
            os.path.join(current, "steamapps", "workshop", filename),
        ])
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    return None


def _acf_items(acf: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    root = acf.get("AppWorkshop", acf)
    if not isinstance(root, dict):
        return {}
    installed = root.get("WorkshopItemsInstalled", {})
    details = root.get("WorkshopItemDetails", {})
    installed = installed if isinstance(installed, dict) else {}
    details = details if isinstance(details, dict) else {}
    result: Dict[str, Dict[str, Any]] = {}
    for item_id in set(installed) | set(details):
        merged: Dict[str, Any] = {}
        if isinstance(installed.get(item_id), dict):
            merged.update(installed[item_id])
        if isinstance(details.get(item_id), dict):
            merged.update(details[item_id])
        result[str(item_id)] = merged
    return result


def _normalise_workshop_root(root: str) -> str:
    root_abs = os.path.abspath(root)
    child = os.path.join(root_abs, APP_ID)
    if os.path.isdir(child) and not any(name.isdigit() for name in
                                       os.listdir(root_abs) if
                                       os.path.isdir(os.path.join(root_abs, name))):
        return child
    return root_abs


# ---------------------------------------------------------------------------
# Metadata and classification
# ---------------------------------------------------------------------------


def classify_mod(name: str, mod_dir: str, extra_text: str = "",
                 dlls: Optional[Sequence[str]] = None) -> str:
    """Classify using metadata plus content paths, with weighted phrases."""
    dlls = dlls or []
    path_names = [os.path.splitext(os.path.basename(path))[0] for path in dlls]
    text = _norm(" ".join([name or "", extra_text or ""] + path_names))
    scores: Dict[str, int] = {}
    for mod_type, rules in TYPE_RULES:
        score = 0
        for keyword, weight in rules:
            if _norm(keyword) in text:
                score += weight
        if score:
            scores[mod_type] = score
    if not scores:
        return "其他"
    return max(scores.items(), key=lambda item: (item[1], -list(scores).index(item[0])))[0]


def _extract_published_file_id(bin_meta: Dict[str, Any]) -> str:
    value = bin_meta.get("PublishedFileId")
    if isinstance(value, dict):
        value = value.get("m_PublishedFileId")
    return _as_text(value)


def _list_value(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [_as_text(item) for item in value if _as_text(item)]
    text = _as_text(value)
    return [text] if text else []


def _build_mod_record(mod_id: str, mod_dir: str,
                      acf_meta: Optional[Dict[str, Any]],
                      hash_files: bool = False) -> Dict[str, Any]:
    acf_meta = acf_meta or {}
    warnings: List[str] = []
    bin_meta: Dict[str, Any] = {}
    bin_error = ""
    mod_bin = os.path.join(mod_dir, "mod.bin")
    if not os.path.isfile(mod_bin):
        # Windows users may have Mod.bin; Linux previews are case-sensitive.
        for filename in os.listdir(mod_dir):
            if filename.lower() == "mod.bin":
                mod_bin = os.path.join(mod_dir, filename)
                break
    if os.path.isfile(mod_bin):
        try:
            bin_meta = read_mod_bin(mod_bin)
        except (OSError, UnicodeError, ValueError, NRBFError, RecursionError) as exc:
            bin_error = f"mod.bin 解析失败: {exc}"
            warnings.append(bin_error)

    next_configs = find_next_configs(mod_dir)
    manifests = find_sidecar_manifests(mod_dir)
    dlls = find_dlls(mod_dir)
    next_metas = [item["metadata"] for item in next_configs if not item.get("parse_error")]
    for item in next_configs:
        if item.get("parse_error"):
            warnings.append(f"Next 配置损坏: {item['relative_path']}")

    primary_next = next_metas[0] if next_metas else {}
    primary_manifest = manifests[0]["metadata"] if manifests else {}
    bin_title = _first_text(bin_meta.get("Title"), bin_meta.get("title"),
                            bin_meta.get("Name"))
    acf_title = _first_text(acf_meta.get("title"), acf_meta.get("Title"),
                            acf_meta.get("name"))
    next_names = [_first_text(meta.get("Name"), meta.get("name"), meta.get("Title"))
                  for meta in next_metas]
    next_names = [name for name in next_names if name]
    manifest_name = _first_text(primary_manifest.get("name"),
                                primary_manifest.get("Name"),
                                primary_manifest.get("title"))

    if bin_title:
        name = bin_title
        name_source = "mod.bin (NRBF)"
    elif len(next_names) == 1:
        name = next_names[0]
        name_source = "Next Config/modConfig.json"
    elif len(next_names) > 1:
        name = f"{next_names[0]} 等 {len(next_names)} 个 Next 组件"
        name_source = "Next Config/modConfig.json (多个)"
    elif acf_title:
        name = acf_title
        name_source = "Steam appworkshop ACF"
    elif manifest_name:
        name = manifest_name
        name_source = "JSON manifest"
    elif dlls:
        stems = sorted({os.path.splitext(os.path.basename(path))[0] for path in dlls})
        name = stems[0] if len(stems) == 1 else f"{stems[0]} 等 {len(stems)} 个 DLL"
        name_source = "DLL 文件名"
    else:
        name = f"(未命名 Mod {mod_id})"
        name_source = "文件夹 ID 兜底"
        warnings.append("没有可读取的名称元数据")

    author = _first_text(primary_next.get("Author"), primary_next.get("author"),
                         primary_manifest.get("author"),
                         primary_manifest.get("Author"))
    version = _first_text(primary_next.get("Version"), primary_next.get("version"),
                          primary_manifest.get("version"),
                          primary_manifest.get("Version"))
    description = _first_text(primary_next.get("Description"),
                              primary_next.get("description"),
                              bin_meta.get("Des"), bin_meta.get("Description"),
                              acf_meta.get("description"))
    workshop_title = _first_text(acf_title, bin_title, manifest_name)
    published_id = _extract_published_file_id(bin_meta)
    if published_id and published_id != mod_id:
        warnings.append(f"mod.bin 的 PublishedFileId={published_id} 与文件夹 ID={mod_id} 不一致")

    dependencies = _list_value(bin_meta.get("LastDependencies"))
    if not dependencies:
        dependencies = _list_value(bin_meta.get("Dependencies"))
    tags = _list_value(bin_meta.get("Tags")) + _list_value(acf_meta.get("tags"))

    is_next = bool(next_configs) or any(
        "next" in [part.lower() for part in os.path.relpath(path, mod_dir).split(os.sep)]
        for path in dlls
    )
    # A Next mod can be data-only and have no DLL.
    if any(item["relative_path"].lower().replace("\\", "/").startswith("plugins/next/")
           for item in next_configs):
        is_next = True
    is_dll = bool(dlls)
    forms: List[str] = []
    if is_dll:
        forms.append("DLL")
    if is_next:
        forms.append("Next")
    if bin_meta:
        forms.append("Mod.bin")
    if not forms and manifests:
        forms.append("JSON")
    form = "+".join(forms) if forms else "未知"

    extra_text = " ".join([
        workshop_title, description, " ".join(tags), " ".join(dependencies),
        " ".join(next_names),
        " ".join(os.path.splitext(os.path.basename(path))[0] for path in dlls),
    ])
    mod_type = classify_mod(name, mod_dir, extra_text=extra_text, dlls=dlls)

    components = []
    for item in next_configs:
        meta = item["metadata"]
        components.append({
            "name": _first_text(meta.get("Name"), meta.get("name"), meta.get("Title")),
            "author": _first_text(meta.get("Author"), meta.get("author")),
            "version": _first_text(meta.get("Version"), meta.get("version")),
            "path": item["relative_path"],
            "parse_error": bool(item.get("parse_error")),
        })

    dll_details = []
    for path in dlls:
        relative = os.path.relpath(path, mod_dir)
        normalized = relative.replace("\\", "/").lower()
        info: Dict[str, Any] = {
            "path": relative,
            "active": normalized.startswith("plugins/"),
        }
        try:
            info["size"] = os.path.getsize(path)
            if hash_files and info["active"]:
                digest = hashlib.sha256()
                with open(path, "rb") as handle:
                    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                        digest.update(chunk)
                info["sha256"] = digest.hexdigest()
        except OSError as exc:
            info["error"] = str(exc)
        dll_details.append(info)

    return {
        "id": mod_id,
        "dir": mod_dir,
        "name": name,
        "name_source": name_source,
        "workshop_title": workshop_title,
        "author": author,
        "version": version,
        "description": description,
        "type": mod_type,
        "form": form,
        "is_dll": is_dll,
        "is_next": is_next,
        "has_mod_bin": bool(bin_meta),
        "mod_bin_error": bin_error,
        "published_file_id": published_id,
        "steam_id": _as_text(bin_meta.get("SteamID")),
        "tags": tags,
        "dependencies": dependencies,
        "is_need_next": bin_meta.get("IsNeedNext"),
        "components": components,
        "dlls": [os.path.relpath(path, mod_dir) for path in dlls],
        "dll_details": dll_details,
        "in_acf": acf_meta is not None,
        "acf": acf_meta,
        "warnings": warnings,
    }


def scan_workshop_details(root: str, acf_path: Optional[str] = None,
                          hash_files: bool = False) -> Dict[str, Any]:
    root = _normalise_workshop_root(root)
    warnings: List[str] = []
    acf_file = discover_acf(root, acf_path)
    acf_items: Dict[str, Dict[str, Any]] = {}
    if acf_file:
        try:
            acf_items = _acf_items(read_acf(acf_file))
        except (OSError, ValueError) as exc:
            warnings.append(f"ACF 解析失败: {exc}")
            acf_file = None
    elif acf_path:
        warnings.append(f"找不到指定 ACF: {acf_path}")
    else:
        warnings.append("未找到 appworkshop_1189490.acf；将使用 mod.bin/Next 配置，订阅缺失项无法核对")

    mods: List[Dict[str, Any]] = []
    seen_ids = set()
    if os.path.isdir(root):
        for entry in sorted(os.listdir(root)):
            mod_dir = os.path.join(root, entry)
            if not entry.isdigit() or not os.path.isdir(mod_dir):
                continue
            seen_ids.add(entry)
            mods.append(_build_mod_record(entry, mod_dir, acf_items.get(entry),
                                          hash_files=hash_files))

    missing_items = []
    for item_id in sorted(set(acf_items) - seen_ids, key=lambda value: int(value)):
        meta = acf_items[item_id]
        missing_items.append({
            "id": item_id,
            "title": _first_text(meta.get("title"), meta.get("Title")),
            "description": _as_text(meta.get("description")),
            "time_updated": _as_text(meta.get("timeupdated")),
            "reason": "ACF 中有记录，但 content/1189490 下缺少对应目录",
        })

    return {
        "root": root,
        "acf_path": acf_file,
        "acf_item_count": len(acf_items),
        "mods": mods,
        "missing_items": missing_items,
        "warnings": warnings,
    }


def scan_workshop(root: str, acf_path: Optional[str] = None,
                  hash_files: bool = False) -> List[Dict[str, Any]]:
    """Compatibility wrapper returning only the mod list."""
    return scan_workshop_details(root, acf_path, hash_files=hash_files)["mods"]


# ---------------------------------------------------------------------------
# JSON damage scan
# ---------------------------------------------------------------------------


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"非法 JSON 常量 {value}")


def _decode_json_text(data: bytes) -> Tuple[str, str]:
    """Decode common workshop JSON encodings without silent replacements."""
    if data.startswith(b"\xef\xbb\xbf"):
        return data.decode("utf-8-sig"), "utf-8-sig"
    if data.startswith(b"\xff\xfe") or data.startswith(b"\xfe\xff"):
        return data.decode("utf-16"), "utf-16"
    try:
        return data.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        # Many older Chinese workshop mods use GBK/GB18030. Valid text in that
        # encoding is not a JSON error and must not be reported as one.
        return data.decode("gb18030"), "gb18030"


def scan_json_findings(root: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    for dirpath, filenames in _walk_files(root, limit=20_000):
        rel_parts = [part.lower() for part in os.path.relpath(dirpath, root).split(os.sep)]
        if "next" not in rel_parts and "config" not in rel_parts:
            continue
        for filename in filenames:
            if not filename.lower().endswith(".json"):
                continue
            path = os.path.join(dirpath, filename)
            try:
                if os.path.getsize(path) > MAX_JSON_BYTES:
                    findings.append({"path": path, "error": "文件超过 32 MiB，跳过",
                                     "strict": True})
                    continue
                with open(path, "rb") as handle:
                    data = handle.read()
                content, encoding = _decode_json_text(data)
                json.loads(content, parse_constant=_reject_json_constant)
                if re.search(r":\s*\[?\s*[\"']\.\.\.[\"']\s*[,}\]]", content):
                    findings.append({"path": path, "encoding": encoding,
                                     "error": "数值位置出现字符串 \"...\"", "strict": True})
            except json.JSONDecodeError as exc:
                findings.append({"path": path,
                                 "error": f"JSON 解析失败: {exc.msg}",
                                 "line": exc.lineno, "column": exc.colno,
                                 "strict": True})
            except (OSError, UnicodeError, ValueError) as exc:
                findings.append({"path": path, "error": str(exc), "strict": True})
    return findings


def scan_json_illegal(root: str) -> List[str]:
    """Compatibility wrapper returning paths only."""
    return [item["path"] for item in scan_json_findings(root)]


# ---------------------------------------------------------------------------
# Gap analysis and report
# ---------------------------------------------------------------------------


def _mod_search_text(mod: Dict[str, Any]) -> str:
    values = [mod.get("name"), mod.get("workshop_title"), mod.get("author")]
    values.extend(mod.get("tags", []))
    values.extend(mod.get("dependencies", []))
    values.extend(component.get("name") for component in mod.get("components", []))
    values.extend(os.path.splitext(os.path.basename(path))[0]
                  for path in mod.get("dlls", []))
    return _norm(" ".join(_as_text(value) for value in values))


def analyse_gaps(mods: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    results = []
    for recommendation in RECOMMENDED_MODS:
        aliases = [_norm(alias) for alias in recommendation["aliases"]]
        matches = [mod for mod in mods
                   if any(alias and alias in _mod_search_text(mod) for alias in aliases)]
        # Strong file-level checks for the three frameworks.
        if recommendation["name"] == "基础框架-BepInEx":
            matches = [mod for mod in mods if mod["id"] == "2824349934" or
                       any(os.path.basename(path).lower() == "bepinex.dll"
                           for path in mod.get("dlls", []))]
        elif recommendation["name"] == "Next - Mod前置框架":
            matches = [mod for mod in mods if
                       any(os.path.basename(path).lower() == "next.dll"
                           for path in mod.get("dlls", [])) or
                       _norm(mod.get("name")) in {_norm("Next - Mod前置框架"),
                                                  _norm("Next Mod前置框架")}]
        elif recommendation["name"] == "埋久工具库 (HH_MaiJiu)":
            matches = [mod for mod in mods if
                       any(os.path.basename(path).lower() == "hh_maijiu.dll"
                           for path in mod.get("dlls", [])) or
                       "埋久工具库" in _mod_search_text(mod)]
        if matches:
            status = "已有"
        elif recommendation["how"] == "make":
            status = "需自制/编译部署"
        else:
            status = "缺失"
        results.append({**recommendation, "status": status,
                        "matches": [mod["id"] for mod in matches]})
    return results


def render_inventory(mods: Sequence[Dict[str, Any]], root: str,
                     details: Optional[Dict[str, Any]] = None) -> str:
    details = details or {}
    out: List[str] = []
    out.append("# 觅长生 工坊 Mod 清单与缺口分析")
    out.append("")
    out.append(f"- **扫描目录**: `{root}`")
    out.append(f"- **生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    out.append(f"- **Mod 总数**: {len(mods)}")
    out.append(f"- **Steam ACF**: `{details.get('acf_path') or '未找到'}`")
    out.append("- **元数据优先级**: mod.bin（MS-NRBF）→ Next modConfig.json → Steam ACF → JSON manifest → DLL 文件名")
    out.append("")

    warnings = list(details.get("warnings", []))
    for mod in mods:
        warnings.extend(f"{mod['id']} {mod['name']}: {warning}"
                        for warning in mod.get("warnings", []))
    if warnings:
        out.append("## 扫描警告")
        out.append("")
        for warning in warnings[:80]:
            out.append(f"- {_md(warning)}")
        if len(warnings) > 80:
            out.append(f"- 另有 {len(warnings) - 80} 条警告，详见 JSON 输出。")
        out.append("")

    out.append("## 按类型统计")
    out.append("")
    out.append("| 类型 | 数量 |")
    out.append("|------|------|")
    for mod_type, count in Counter(mod["type"] for mod in mods).most_common():
        out.append(f"| {_md(mod_type)} | {count} |")
    out.append("")

    form_counter = Counter(mod["form"] for mod in mods)
    out.append("**构成**：" + "，".join(f"{form} {count} 个"
                                      for form, count in form_counter.most_common()))
    out.append("")

    out.append("## 分类 Mod 清单")
    out.append("")
    for mod_type in sorted({mod["type"] for mod in mods}):
        group = [mod for mod in mods if mod["type"] == mod_type]
        out.append(f"### {mod_type}（{len(group)} 个）")
        out.append("")
        out.append("| ID | 名称 | 工坊标题 | 作者 | 版本 | 形式 | 名称来源 |")
        out.append("|----|------|----------|------|------|------|----------|")
        for mod in sorted(group, key=lambda item: item["name"].lower()):
            link = f"https://steamcommunity.com/sharedfiles/filedetails/?id={mod['id']}"
            out.append(f"| {mod['id']} | [{_md(mod['name'])}]({link}) | "
                       f"{_md(mod['workshop_title'])} | {_md(mod['author'])} | "
                       f"{_md(mod['version'])} | {_md(mod['form'])} | {_md(mod['name_source'])} |")
        out.append("")

    multi = [mod for mod in mods if len(mod.get("components", [])) > 1]
    if multi:
        out.append("## 单个工坊项包含的多个 Next 组件")
        out.append("")
        for mod in multi:
            out.append(f"- **{mod['id']} {mod['name']}**")
            for component in mod["components"]:
                out.append(f"  - {_md(component['name'])} v{_md(component['version'])} "
                           f"（{_md(component['path'])}）")
        out.append("")

    missing = details.get("missing_items", [])
    if missing:
        out.append("## ACF 已订阅但本地缺失")
        out.append("")
        out.append("| ID | 标题 | 原因 |")
        out.append("|----|------|------|")
        for item in missing:
            out.append(f"| {item['id']} | {_md(item['title'])} | {_md(item['reason'])} |")
        out.append("")

    out.append("## 缺口分析（精确别名匹配）")
    out.append("")
    out.append("| 类型 | 推荐 Mod | 必需 | 获取方式 | 状态 | 命中 ID | 说明 |")
    out.append("|------|----------|------|----------|------|--------|------|")
    for item in analyse_gaps(mods):
        how = "下载" if item["how"] == "download" else "自制"
        status = {"已有": "✅ 已有", "缺失": "❌ 缺失",
                  "需自制/编译部署": "🔨 需自制/编译部署"}[item["status"]]
        out.append(f"| {_md(item['type'])} | {_md(item['name'])} | "
                   f"{'是' if item['required'] else '否'} | {how} | {status} | "
                   f"{_md(', '.join(item['matches']))} | {_md(item['note'])} |")
    out.append("")

    out.append("## 建议优先级")
    out.append("")
    out.append("1. 先处理扫描警告中解析失败的 Mod；元数据错误的清单不能作为兼容修复依据。")
    out.append("2. 更新 Next 与埋久工具库前置，再处理依赖它们的单个 Mod。")
    out.append("3. BepInEx 5 已按 `[BepInDependency]` 拓扑排序；不要再靠改 DLL 文件名排序。")
    out.append("4. 使用 `compatibility_audit.py` 核对重复 DLL、缺失依赖和日志中的冲突。")
    out.append("5. 内存优化建议先用 `memory_cleaner.py --once` 做一次安全测试，再启用定时清理。")
    out.append("")
    return "\n".join(out)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="觅长生 工坊 Mod 扫描与缺口分析")
    parser.add_argument("root", help="工坊目录，通常是 workshop/content/1189490")
    parser.add_argument("-o", "--output", default=None, help="Markdown 报告输出路径")
    parser.add_argument("--json", dest="json_output", default=None,
                        help="完整结构化 JSON 输出路径")
    parser.add_argument("--acf", default=None,
                        help="可选：appworkshop_1189490.acf 路径")
    parser.add_argument("--scan-json", action="store_true",
                        help="额外校验 Next/Config 下的 JSON 文件")
    parser.add_argument("--hash-dlls", action="store_true",
                        help="计算 plugins 下 DLL 的 SHA-256，用于区分相同文件名的不同版本")
    args = parser.parse_args(argv)

    if not os.path.isdir(args.root):
        print(f"[错误] 目录不存在: {args.root}", file=sys.stderr)
        return 1

    details = scan_workshop_details(args.root, args.acf, hash_files=args.hash_dlls)
    if args.scan_json:
        details["json_findings"] = scan_json_findings(details["root"])
    mods = details["mods"]
    print(f"[扫描] 发现 {len(mods)} 个工坊项，ACF 记录 {details['acf_item_count']} 项，"
          f"本地缺失 {len(details['missing_items'])} 项")
    parsed = sum(1 for mod in mods if mod["has_mod_bin"])
    print(f"[元数据] mod.bin 成功解析 {parsed}/{len(mods)}；"
          f"Next 配置 {sum(len(mod['components']) for mod in mods)} 份")

    report = render_inventory(mods, details["root"], details)
    if args.output:
        parent = os.path.dirname(os.path.abspath(args.output))
        os.makedirs(parent, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(report)
        print(f"[完成] Markdown 已写入: {args.output}")
    else:
        print(report)

    if args.json_output:
        parent = os.path.dirname(os.path.abspath(args.json_output))
        os.makedirs(parent, exist_ok=True)
        with open(args.json_output, "w", encoding="utf-8") as handle:
            json.dump(details, handle, ensure_ascii=False, indent=2)
        print(f"[完成] JSON 已写入: {args.json_output}")

    if args.scan_json:
        findings = details["json_findings"]
        if findings:
            print("\n[JSON 扫描] 发现损坏或可疑配置：")
            for item in findings:
                location = item["path"]
                if item.get("line"):
                    location += f":{item['line']}:{item['column']}"
                print(f"  - {location}: {item['error']}")
        else:
            print("\n[JSON 扫描] Next/Config 下的 JSON 均可正常解析。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
