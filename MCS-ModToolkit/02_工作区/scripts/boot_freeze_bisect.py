#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""启动卡死自动排查工具（觅长生创意工坊 Mod）。

背景（2026-12-10 证据）：游戏卡死在“开始进入游戏”加载页，LogOutput.log 的
最后两行固定为：

    [Info   :   Console] 找到了动画资源包
    [Info   :   Console] 加载ab

而上一次可启动的日志在同一位置之后继续输出 MCSWorldExpend / MCSExtraTools
等插件的 Start() 日志并最终完成 初始化任务0-5。启动卡死是确定性的，因此可以
用“禁用一半插件 → 启动一次 → 看日志是否越过卡点”的二分法快速定位肇事 Mod。

本工具只做三件事，且全部可回滚：

1. 清点工坊插件 DLL（含 BepInPlugin 名称/GUID，纯元数据读取，不执行代码）；
2. 通过“改名为 .mcs-off”临时禁用插件（先备份到 .mcs-boot-bisect/backups/，
   记录 SHA-256，绝不删除；enable --all 一键全部还原）；
3. 启动游戏并观察日志，把一次启动判定为 boot_ok / boot_stalled /
   boot_crashed / timeout，然后自动或半自动二分。

安全红线：
- 永不改动 2824349934（BepInEx 框架）与 2824845357（Next 框架）目录；
- 永不删除文件，只改名；所有状态写入 .mcs-boot-bisect/state.json；
- 默认 dry-run：disable / bisect 都需要显式 --apply 才真正改名。

用法示例（Windows，工坊根目录 = .../workshop/content/1189490）：

    python boot_freeze_bisect.py status  --workshop-path D:\\steam\\steamapps\\workshop\\content\\1189490
    python boot_freeze_bisect.py disable --workshop-path ... --preset suspects --apply
    python boot_freeze_bisect.py test    --workshop-path ... --game-exe D:\\steam\\steamapps\\common\\觅长生\\觅长生.exe
    python boot_freeze_bisect.py enable  --workshop-path ... --all
    python boot_freeze_bisect.py bisect  --workshop-path ... --game-exe ... --apply
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

try:
    from dotnet_metadata import MetadataError, read_assembly_metadata
except ImportError:  # pragma: no cover - allow importing as a library
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from dotnet_metadata import MetadataError, read_assembly_metadata

TOOL_VERSION = 1

# 框架工坊 ID：永远不禁用。
FRAMEWORK_IDS = ("2824349934", "2824845357")

# 禁用改名后缀：BepInEx 只加载 .dll，后缀变了即等于禁用，且随时可改回。
OFF_SUFFIX = ".mcs-off"

STATE_DIR_NAME = ".mcs-boot-bisect"

# 日志判定标记（来自 2026-12-10 卡死日志与 2026-12-07 正常日志对比）。
STALL_TAIL = "加载ab"
MENU_MARKER = "读取新主界面->"
DONE_MARKER = "初始化任务5"
CHAINLOADER_DONE = "Chainloader startup complete"

# 内置嫌疑名单：2026-12-10 卡死前发生变化的插件（详见
# 05_资料库/启动卡死诊断_20261210.md）。按嫌疑从高到低排列。
SUSPECT_PRESET = [
    {"guid": "mcsplus.core", "reason": "符仙拓展 0.36.2 首次加载，启动时应用 160 个 Harmony 补丁"},
    {"guid": "com.dove.mcs.shentongeditor", "reason": "万物编辑器 0.2.4→0.3.1 更新，新增启动期处理逻辑"},
    {"guid": "com.dove.mcs.gongfaeditor", "reason": "万物编辑器 0.3.1 的功法编辑器组件（与上一项同一 DLL）"},
    {"guid": "chuangxiang.xinjingmood", "reason": "心境联动心情 1.4.0 首次加载（卡死当次启动才生成配置）"},
]


class BisectError(ValueError):
    pass


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _now_stamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def _is_windows() -> bool:
    return os.name == "nt"


def _safe_guid(value: Any) -> str:
    return str(value or "").strip().lower()


# ---------------------------------------------------------------------------
# 日志判定（纯函数，可测试）
# ---------------------------------------------------------------------------


def read_log_tail(path: Path, max_bytes: int = 65536) -> str:
    try:
        size = path.stat().st_size
        with path.open("rb") as handle:
            if size > max_bytes:
                handle.seek(size - max_bytes)
            data = handle.read()
    except OSError:
        return ""
    return data.decode("utf-8", errors="replace")


def classify_log_text(text: str, grew_recently: bool = True,
                      stall_tail: str = STALL_TAIL) -> str:
    """把一段日志文本判为 boot_ok / boot_stalled / boot_loading / boot_empty。

    grew_recently 表示日志在观察窗口内是否还在增长；只有“尾部停在卡点且
    不再增长”才判为 boot_stalled，避免把正常加载中误判为卡死。
    """
    if not text.strip():
        return "boot_empty"
    lines = [line.rstrip("\r") for line in text.splitlines() if line.strip()]
    tail = lines[-1].strip() if lines else ""
    # 只看本次会话（最后一次 Chainloader started 之后）的内容。
    session_start = 0
    for i, line in enumerate(lines):
        if "Chainloader started" in line or CHAINLOADER_DONE in line:
            session_start = i
    session = lines[session_start:]
    if any(DONE_MARKER in line for line in session):
        return "boot_ok"
    if any(MENU_MARKER in line for line in session):
        return "boot_ok"
    if not grew_recently and stall_tail and stall_tail in tail:
        return "boot_stalled"
    return "boot_loading"


def classify_log_file(log_path: Path, stall_seconds: float = 45.0,
                      poll_seconds: float = 5.0) -> str:
    """观察日志文件：先取样，等待一小段时间看是否增长，再判定。"""
    first_size = log_path.stat().st_size if log_path.exists() else -1
    first_text = read_log_tail(log_path)
    verdict = classify_log_text(first_text, grew_recently=True)
    if verdict == "boot_ok":
        return verdict
    time.sleep(min(poll_seconds, max(stall_seconds, 1.0)))
    second_size = log_path.stat().st_size if log_path.exists() else -1
    grew = second_size != first_size
    text = read_log_tail(log_path) or first_text
    return classify_log_text(text, grew_recently=grew)


# ---------------------------------------------------------------------------
# 插件清点
# ---------------------------------------------------------------------------


def _plugin_files(workshop_root: Path) -> List[Tuple[str, Path]]:
    """返回 (工坊ID, DLL 路径)。只扫每个工坊项目的 plugins 树。"""
    found: List[Tuple[str, Path]] = []
    if not workshop_root.is_dir():
        raise BisectError("工坊目录不存在: {0}".format(workshop_root))
    for item in sorted(workshop_root.iterdir()):
        if not item.is_dir() or not item.name.isdigit():
            continue
        plugins = item / "plugins"
        if not plugins.is_dir():
            continue
        for dll in sorted(plugins.rglob("*.dll")):
            name = dll.name.lower()
            if name.endswith(OFF_SUFFIX) or ".mcs-disabled-" in name:
                continue
            if any(part in (".mcs-backups", ".mcs-boot-bisect", ".mcs-json-backups")
                   for part in dll.parts):
                continue
            found.append((item.name, dll))
    return found


def scan_plugins(workshop_root: Path) -> List[Dict[str, Any]]:
    """读取每个 DLL 的 BepInPlugin 元数据（不执行代码）。"""
    entries: List[Dict[str, Any]] = []
    for workshop_id, path in _plugin_files(workshop_root):
        record: Dict[str, Any] = {
            "workshop_id": workshop_id,
            "path": str(path),
            "relative_path": str(path.relative_to(workshop_root)),
            "is_framework": workshop_id in FRAMEWORK_IDS,
            "plugins": [],
            "error": "",
        }
        try:
            metadata = read_assembly_metadata(path)
            record["plugins"] = [
                {"guid": plugin.get("guid", ""), "name": plugin.get("name", ""),
                 "version": plugin.get("version", "")}
                for plugin in (metadata.plugins or [])
            ]
        except (MetadataError, OSError) as exc:
            record["error"] = str(exc)
        entries.append(record)
    return entries


def resolve_targets(entries: Sequence[Dict[str, Any]],
                    guids: Sequence[str] = (),
                    names: Sequence[str] = (),
                    workshop_ids: Sequence[str] = (),
                    allow_framework: bool = False) -> List[Dict[str, Any]]:
    """按 GUID / 插件名 / 工坊 ID 把选择器解析成具体 DLL 条目。"""
    want_guids = {_safe_guid(g) for g in guids if _safe_guid(g)}
    want_names = {str(n).strip().lower() for n in names if str(n).strip()}
    want_ids = {str(i).strip() for i in workshop_ids if str(i).strip()}
    hits: List[Dict[str, Any]] = []
    for entry in entries:
        if entry.get("is_framework") and not allow_framework:
            continue
        matched = False
        for plugin in entry.get("plugins", []):
            if _safe_guid(plugin.get("guid")) in want_guids:
                matched = True
            if str(plugin.get("name", "")).strip().lower() in want_names:
                matched = True
        if str(entry.get("workshop_id", "")) in want_ids:
            matched = True
        if matched:
            hits.append(entry)
    return hits


# ---------------------------------------------------------------------------
# 状态文件（禁用/还原的账本）
# ---------------------------------------------------------------------------


def state_dir(workshop_root: Path) -> Path:
    return workshop_root / STATE_DIR_NAME


def load_state(workshop_root: Path) -> Dict[str, Any]:
    path = state_dir(workshop_root) / "state.json"
    if not path.exists():
        return {"version": TOOL_VERSION, "disabled": []}
    try:
        state = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise BisectError("无法读取状态文件 {0}: {1}".format(path, exc)) from exc
    if not isinstance(state, dict) or state.get("version") != TOOL_VERSION:
        raise BisectError("不支持的状态文件版本: {0}".format(path))
    state.setdefault("disabled", [])
    return state


def save_state(workshop_root: Path, state: Dict[str, Any]) -> Path:
    directory = state_dir(workshop_root)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "state.json"
    tmp = path.with_name("state.json.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(str(tmp), str(path))
    return path


def append_journal(workshop_root: Path, event: Dict[str, Any]) -> None:
    directory = state_dir(workshop_root)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "journal.jsonl"
    event = {"time": datetime.now().isoformat(timespec="seconds"), **event}
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# 禁用 / 还原
# ---------------------------------------------------------------------------


def disable_entries(workshop_root: Path, entries: Sequence[Dict[str, Any]],
                    reason: str = "") -> Dict[str, Any]:
    """把目标 DLL 改名为 *.mcs-off；先备份并记录 SHA-256。全部成功才落账。"""
    if not entries:
        raise BisectError("没有可禁用的目标")
    state = load_state(workshop_root)
    already = {item["original"] for item in state.get("disabled", [])}
    stamp = _now_stamp()
    backup_root = state_dir(workshop_root) / "backups" / stamp
    prepared: List[Dict[str, Any]] = []
    for entry in entries:
        original = Path(entry["path"])
        if str(original) in already:
            continue
        if not original.is_file():
            raise BisectError("目标不存在: {0}".format(original))
        off_path = original.with_name(original.name + OFF_SUFFIX)
        if off_path.exists():
            raise BisectError("已存在禁用副本，先处理: {0}".format(off_path))
        prepared.append({
            "original": str(original),
            "off_path": str(off_path),
            "workshop_id": entry.get("workshop_id", ""),
            "sha256": sha256_file(original),
            "plugins": entry.get("plugins", []),
            "reason": reason,
        })
    if not prepared:
        return {"disabled": [], "note": "目标均已处于禁用状态"}
    backup_root.mkdir(parents=True, exist_ok=True)
    # 先备份全部，再改名；任何一步失败都回滚已完成的改名。
    for item in prepared:
        dest = backup_root / Path(item["original"]).name
        shutil.copy2(item["original"], dest)
        if sha256_file(dest) != item["sha256"]:
            raise BisectError("备份校验失败: {0}".format(dest))
    done: List[Dict[str, Any]] = []
    try:
        for item in prepared:
            os.replace(item["original"], item["off_path"])
            done.append(item)
    except OSError as exc:
        for item in reversed(done):
            os.replace(item["off_path"], item["original"])
        raise BisectError("改名失败已回滚: {0}".format(exc)) from exc
    state.setdefault("disabled", []).extend(done)
    state["last_stamp"] = stamp
    record_path = save_state(workshop_root, state)
    append_journal(workshop_root, {"event": "disable", "stamp": stamp,
                                   "count": len(done), "reason": reason,
                                   "files": [item["original"] for item in done]})
    return {"disabled": done, "backup_root": str(backup_root),
            "record_path": str(record_path)}


def enable_entries(workshop_root: Path, originals: Optional[Sequence[str]] = None,
                   enable_all: bool = False) -> Dict[str, Any]:
    """还原被禁用的 DLL。默认还原全部。"""
    state = load_state(workshop_root)
    disabled = state.get("disabled", [])
    if enable_all:
        selected = list(disabled)
    else:
        wanted = {str(p) for p in (originals or [])}
        selected = [item for item in disabled if item["original"] in wanted]
    if not selected:
        return {"restored": [], "note": "没有需要还原的项"}
    # 预检全部目标，避免部分还原。
    for item in selected:
        if not Path(item["off_path"]).is_file():
            raise BisectError("缺少禁用副本，无法还原: {0}".format(item["off_path"]))
        if Path(item["original"]).exists():
            raise BisectError("原路径已被占用，无法还原: {0}".format(item["original"]))
    restored: List[Dict[str, Any]] = []
    for item in selected:
        os.replace(item["off_path"], item["original"])
        check = sha256_file(Path(item["original"]))
        if check != item["sha256"]:
            raise BisectError("还原后 SHA-256 不一致: {0}".format(item["original"]))
        restored.append(item)
    keep = [item for item in disabled if item not in selected]
    state["disabled"] = keep
    save_state(workshop_root, state)
    append_journal(workshop_root, {"event": "restore" if not enable_all else "restore_all",
                                   "count": len(restored),
                                   "files": [item["original"] for item in restored]})
    return {"restored": restored}


# ---------------------------------------------------------------------------
# 启动一次游戏并判定
# ---------------------------------------------------------------------------


def find_log(workshop_root: Path, explicit: Optional[Path] = None) -> Path:
    if explicit:
        path = Path(explicit)
        if not path.is_file():
            raise BisectError("日志不存在: {0}".format(path))
        return path
    candidate = workshop_root / "2824349934" / "BepInEx" / "LogOutput.log"
    if candidate.is_file():
        return candidate
    raise BisectError("找不到 LogOutput.log，请用 --log 指定")


def _kill_process_tree(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if _is_windows():
        subprocess.call(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:  # pragma: no cover - 仅在非 Windows 调试时使用
        process.kill()
    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:  # pragma: no cover
        pass


def run_boot_test(workshop_root: Path, game_exe: Path, log_path: Path,
                  timeout_seconds: float = 240.0, stall_seconds: float = 45.0,
                  settle_seconds: float = 8.0) -> Dict[str, Any]:
    """启动游戏，观察日志直到成功/卡死/超时，然后结束进程。"""
    if not _is_windows():
        raise BisectError("test 只能在 Windows 上启动游戏；其他平台请用 watch 人工判定")
    if not game_exe.is_file():
        raise BisectError("游戏可执行文件不存在: {0}".format(game_exe))
    before_size = log_path.stat().st_size if log_path.exists() else 0
    process = subprocess.Popen([str(game_exe)], cwd=str(game_exe.parent))
    started = time.time()
    verdict = "timeout"
    detail = ""
    try:
        last_size = before_size
        last_change = time.time()
        while True:
            time.sleep(3.0)
            size = log_path.stat().st_size if log_path.exists() else 0
            if size != last_size:
                last_size = size
                last_change = time.time()
            text = read_log_tail(log_path)
            current = classify_log_text(text, grew_recently=True)
            if current == "boot_ok":
                verdict = "boot_ok"
                detail = "日志已越过卡点（出现主界面/初始化完成标记）"
                break
            if process.poll() is not None:
                verdict = "boot_crashed"
                detail = "游戏进程在越过卡点前退出"
                break
            if time.time() - last_change >= stall_seconds:
                current = classify_log_text(text, grew_recently=False)
                if current == "boot_stalled":
                    verdict = "boot_stalled"
                    detail = "日志停在卡点且 {0:.0f} 秒无增长".format(stall_seconds)
                    break
            if time.time() - started >= timeout_seconds:
                verdict = "timeout"
                detail = "超过 {0:.0f} 秒仍未越过卡点".format(timeout_seconds)
                break
    finally:
        _kill_process_tree(process)
        time.sleep(settle_seconds)
    return {"verdict": verdict, "detail": detail, "elapsed": round(time.time() - started, 1)}


# ---------------------------------------------------------------------------
# 二分
# ---------------------------------------------------------------------------


def bisect_rounds(workshop_root: Path, candidates: Sequence[Dict[str, Any]],
                  apply_changes: bool, tester) -> Dict[str, Any]:
    """对候选 DLL 集合做二分。tester() -> {"verdict": ...}。

    判定约定：禁用当前一半后仍然 boot_stalled ⇒ 肇事者不在这一半 ⇒ 缩到另一半；
    变成 boot_ok ⇒ 肇事者就在刚禁用的一半 ⇒ 缩到这一半。
    """
    journal: List[Dict[str, Any]] = []
    group = list(candidates)
    if not group:
        raise BisectError("没有候选插件")
    guard = 0
    while len(group) > 1 and guard < 64:
        guard += 1
        half = max(1, len(group) // 2)
        first_half, second_half = group[:half], group[half:]
        entry_map = {item["relative_path"]: item for item in candidates}
        # 保持“禁用集合”= first_half。
        enable_entries(workshop_root, enable_all=True)
        if apply_changes:
            disable_entries(workshop_root, first_half,
                            reason="bisect round {0}".format(guard))
        else:
            print("[dry-run] 本轮将禁用: {0}".format(
                ", ".join(item["relative_path"] for item in first_half)))
        result = tester()
        verdict = result.get("verdict", "timeout")
        journal.append({"round": guard, "disabled":
                        [item["relative_path"] for item in first_half],
                        "verdict": verdict})
        append_journal(workshop_root, {"event": "bisect_round", **journal[-1]})
        print("第 {0} 轮：禁用 {1} 个 → {2}".format(guard, len(first_half), verdict))
        if verdict == "boot_ok":
            group = first_half
        elif verdict == "boot_stalled":
            group = second_half
        else:
            raise BisectError("判定为 {0}，无法二分；请改用半自动模式逐组测试".format(verdict))
    enable_entries(workshop_root, enable_all=True)
    suspect = group[0]
    append_journal(workshop_root, {"event": "bisect_result",
                                   "suspect": suspect["relative_path"]})
    return {"suspect": suspect, "journal": journal}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--workshop-path", required=True, type=Path,
                        help="工坊根目录 .../workshop/content/1189490")


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="启动卡死自动排查（禁用/还原/单次测试/二分）")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("inventory", help="清点插件 DLL 与 BepInPlugin 元数据")
    _add_common(p)
    p.add_argument("--json", type=Path, help="输出 JSON 清单")

    p = sub.add_parser("status", help="查看当前禁用状态与最近一次启动判定")
    _add_common(p)
    p.add_argument("--log", type=Path, default=None)

    p = sub.add_parser("disable", help="禁用插件（默认 dry-run，加 --apply 才执行）")
    _add_common(p)
    p.add_argument("--preset", choices=["suspects"], help="内置嫌疑名单")
    p.add_argument("--guid", action="append", default=[], help="按 BepInPlugin GUID 选择")
    p.add_argument("--plugin", action="append", default=[], help="按插件名选择")
    p.add_argument("--id", action="append", default=[], dest="workshop_ids",
                   help="按工坊 ID 选择（禁用该项目 plugins 下全部 DLL）")
    p.add_argument("--plan", type=Path, help="按 JSON 计划禁用（含 relative_path 列表）")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--allow-framework", action="store_true",
                   help="允许禁用框架目录（危险，一般不要用）")

    p = sub.add_parser("enable", help="还原被禁用的插件")
    _add_common(p)
    p.add_argument("--all", action="store_true", dest="enable_all")
    p.add_argument("--plugin", action="append", default=[])

    p = sub.add_parser("watch", help="只观察日志并给出一次判定")
    _add_common(p)
    p.add_argument("--log", type=Path, default=None)
    p.add_argument("--stall-seconds", type=float, default=45.0)

    p = sub.add_parser("test", help="启动一次游戏并自动判定（仅 Windows）")
    _add_common(p)
    p.add_argument("--game-exe", required=True, type=Path)
    p.add_argument("--log", type=Path, default=None)
    p.add_argument("--timeout", type=float, default=240.0)
    p.add_argument("--stall-seconds", type=float, default=45.0)

    p = sub.add_parser("bisect", help="自动二分定位肇事插件（默认 dry-run）")
    _add_common(p)
    p.add_argument("--game-exe", type=Path, help="提供则全自动；否则逐组人工测试")
    p.add_argument("--only-suspects", action="store_true",
                   help="只对内置嫌疑名单二分（最快）")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--timeout", type=float, default=240.0)
    p.add_argument("--stall-seconds", type=float, default=45.0)
    p.add_argument("--log", type=Path, default=None)
    return parser


def _select_entries(args, entries: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    guids: List[str] = list(args.guid)
    names: List[str] = list(args.plugin)
    ids: List[str] = list(args.workshop_ids)
    direct: List[Dict[str, Any]] = []
    if getattr(args, "preset", None) == "suspects":
        guids.extend(item["guid"] for item in SUSPECT_PRESET)
    if getattr(args, "plan", None):
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8-sig"))
        for action in plan.get("actions", plan.get("suspects", [])):
            if action.get("guid"):
                guids.append(action["guid"])
            if action.get("plugin_name"):
                names.append(action["plugin_name"])
            relative = str(action.get("relative_path") or "")
            for entry in entries:
                if relative and entry["relative_path"] == relative:
                    direct.append(entry)
    if not (guids or names or ids or direct):
        raise BisectError("请指定 --preset / --guid / --plugin / --id / --plan")
    hits = resolve_targets(entries, guids=guids, names=names,
                           workshop_ids=ids, allow_framework=args.allow_framework)
    seen = {hit["relative_path"] for hit in hits}
    for entry in direct:
        if entry["is_framework"] and not args.allow_framework:
            continue
        if entry["relative_path"] not in seen:
            hits.append(entry)
            seen.add(entry["relative_path"])
    if not hits:
        raise BisectError("没有匹配到任何插件 DLL")
    return hits


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_argument_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 2
    workshop_root = Path(args.workshop_path).expanduser().resolve()
    if not workshop_root.is_dir():
        print("[错误] 工坊目录不存在: {0}".format(workshop_root))
        return 2

    if args.command == "inventory":
        entries = scan_plugins(workshop_root)
        if args.json:
            Path(args.json).write_text(
                json.dumps({"version": TOOL_VERSION, "workshop_root": str(workshop_root),
                            "entries": entries}, ensure_ascii=False, indent=2),
                encoding="utf-8")
            print("[已写入] {0}".format(args.json))
        for entry in entries:
            names = ", ".join("{0} v{1}".format(p["name"], p["version"])
                              for p in entry["plugins"]) or "(无 BepInPlugin)"
            print("{0:12} {1}  {2}".format(entry["workshop_id"], entry["relative_path"], names))
        print("共 {0} 个 DLL".format(len(entries)))
        return 0

    if args.command == "status":
        state = load_state(workshop_root)
        print("当前已禁用 {0} 个：".format(len(state.get("disabled", []))))
        for item in state.get("disabled", []):
            print("  - {0}".format(item["original"]))
        log_path = None
        try:
            log_path = find_log(workshop_root, args.log)
        except BisectError as exc:
            print("[日志] {0}".format(exc))
        if log_path:
            verdict = classify_log_text(read_log_tail(log_path), grew_recently=False)
            print("最近日志判定：{0}（{1}）".format(verdict, log_path))
        journal = state_dir(workshop_root) / "journal.jsonl"
        if journal.is_file():
            lines = journal.read_text(encoding="utf-8").splitlines()
            print("最近事件：")
            for line in lines[-5:]:
                print("  " + line)
        return 0

    if args.command == "disable":
        entries = scan_plugins(workshop_root)
        hits = _select_entries(args, entries)
        print("将禁用 {0} 个 DLL：".format(len(hits)))
        for hit in hits:
            print("  - {0}  [{1}]".format(hit["relative_path"],
                  ", ".join(p["name"] for p in hit["plugins"]) or "?"))
        if not args.apply:
            print("[dry-run] 未加 --apply，不做任何修改。确认无误后追加 --apply。")
            return 0
        result = disable_entries(workshop_root, hits, reason="manual")
        for item in result["disabled"]:
            print("[已禁用] {0}".format(item["original"]))
        print("[备份] {0}".format(result.get("backup_root", "")))
        print("[还原] python boot_freeze_bisect.py enable --workshop-path ... --all")
        return 0

    if args.command == "enable":
        if args.enable_all:
            result = enable_entries(workshop_root, enable_all=True)
        else:
            state = load_state(workshop_root)
            wanted = [item["original"] for item in state.get("disabled", [])
                      if any(name in item["original"] for name in args.plugin)]
            if args.plugin and not wanted:
                raise BisectError("按名称没有匹配到已禁用的插件")
            result = enable_entries(workshop_root, originals=wanted or None,
                                    enable_all=not args.plugin)
        for item in result["restored"]:
            print("[已还原] {0}".format(item["original"]))
        if not result["restored"]:
            print(result.get("note", "无操作"))
        return 0

    if args.command == "watch":
        log_path = find_log(workshop_root, args.log)
        verdict = classify_log_file(log_path, stall_seconds=args.stall_seconds)
        print("判定：{0}".format(verdict))
        tail = read_log_tail(log_path, max_bytes=2048)
        print("日志尾部：")
        for line in tail.splitlines()[-8:]:
            print("  " + line)
        return 0 if verdict == "boot_ok" else 1

    if args.command == "test":
        log_path = find_log(workshop_root, args.log)
        result = run_boot_test(workshop_root, Path(args.game_exe), log_path,
                               timeout_seconds=args.timeout,
                               stall_seconds=args.stall_seconds)
        print("判定：{0}（{1}，用时 {2}s）".format(
            result["verdict"], result["detail"], result["elapsed"]))
        append_journal(workshop_root, {"event": "test", **result})
        return 0 if result["verdict"] == "boot_ok" else 1

    if args.command == "bisect":
        entries = [e for e in scan_plugins(workshop_root) if not e["is_framework"]]
        if args.only_suspects:
            entries = resolve_targets(entries,
                                      guids=[item["guid"] for item in SUSPECT_PRESET])
        entries = [e for e in entries if e["plugins"] or e["workshop_id"]]
        if not entries:
            raise BisectError("没有候选插件")
        print("候选插件 {0} 个".format(len(entries)))
        log_path = find_log(workshop_root, args.log)

        def tester() -> Dict[str, Any]:
            if args.game_exe:
                return run_boot_test(workshop_root, Path(args.game_exe), log_path,
                                     timeout_seconds=args.timeout,
                                     stall_seconds=args.stall_seconds)
            answer = input("请手动启动游戏观察结果后输入 [ok=已到主界面 / stall=仍卡死]: ")
            return {"verdict": "boot_ok" if answer.strip().lower() in {"ok", "y", "1"}
                    else "boot_stalled"}

        result = bisect_rounds(workshop_root, entries, args.apply, tester)
        suspect = result["suspect"]
        print("定位结果：{0}（工坊 {1}，插件 {2}）".format(
            suspect["relative_path"], suspect["workshop_id"],
            ", ".join(p["name"] for p in suspect["plugins"])))
        print("请向 Mod 作者反馈，或长期禁用该 DLL；用 enable --all 可还原全部现场。")
        return 0

    parser.print_help()
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BisectError as exc:
        print("[错误] {0}".format(exc))
        sys.exit(1)
