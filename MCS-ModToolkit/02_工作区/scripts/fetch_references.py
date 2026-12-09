#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch a small, pinned set of upstream reference files from GitHub.

This is intentionally a curated reference downloader, not a crawler and not a
workshop downloader. Every source is pinned to a commit/tag and verified with a
SHA-256 manifest. Existing files are checked offline; use --force to replace one
that no longer matches the pinned upstream content.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

MAX_FILE_BYTES = 4 * 1024 * 1024
DEFAULT_OUTPUT = Path(__file__).resolve().parents[2] / "05_资料库" / "上游参考"

NEXT_REF = "e4efda5af573ba3998b52e1005120fce688f6d70"
BEPINEX_REF = "83b0f5e11401d29d076520b5f0525defe1a7fd55"
GAME_REF = "5cc931c24259f7ba015e76806ed89af9b22dc81e"
MAP_REF = "2de7967970ee9077aab031e2e8c4968d1b2c7382"
HEHUAN_REF = "337ec605921b4cdb895be928ce60c1c27294fe3c"
HARMONY_REF = "v2.4.3"

SOURCES: List[Dict[str, str]] = [
    {"repo": "magicskysword/Next", "ref": NEXT_REF, "path": "Update.md",
     "purpose": "Next 版本变迁与修复记录"},
    {"repo": "magicskysword/Next", "ref": NEXT_REF, "path": "version.json",
     "purpose": "Next 源码分支版本声明（与工坊发布版本分别记录）"},
    {"repo": "magicskysword/Next", "ref": NEXT_REF, "path": "Readme.md",
     "purpose": "Next 分发渠道、依赖和构建说明"},
    {"repo": "magicskysword/Next", "ref": NEXT_REF, "path": "Next/Next.csproj",
     "purpose": "Next 目标框架、程序集名和依赖线索"},
    {"repo": "magicskysword/Next", "ref": NEXT_REF,
     "path": "Next/Scr/Core/Patch/JsonDataPatch.cs",
     "purpose": "Next JSON 数据加载/覆盖逻辑参考"},
    {"repo": "magicskysword/Next", "ref": NEXT_REF, "path": "LICENSE",
     "purpose": "Next MIT 许可证"},

    {"repo": "BepInEx/BepInEx", "ref": BEPINEX_REF,
     "path": "BepInEx/Bootstrap/Chainloader.cs",
     "purpose": "BepInEx 5 插件发现、依赖与排序逻辑"},
    {"repo": "BepInEx/BepInEx", "ref": BEPINEX_REF,
     "path": "BepInEx/Contract/Attributes.cs",
     "purpose": "BepInPlugin、BepInDependency、BepInIncompatibility 实际 API"},
    {"repo": "BepInEx/BepInEx", "ref": BEPINEX_REF, "path": "LICENSE",
     "purpose": "BepInEx 许可证"},
    {"repo": "pardeike/Harmony", "ref": HARMONY_REF, "path": "README.md",
     "purpose": "Harmony 当前版本与兼容说明"},
    {"repo": "pardeike/Harmony", "ref": HARMONY_REF, "path": "LICENSE",
     "purpose": "Harmony 许可证"},

    {"repo": "shabbywu/michangsheng", "ref": GAME_REF,
     "path": "src/Assembly-CSharp/WorkshopTool.cs",
     "purpose": "游戏工坊 Mod.bin 发现路径"},
    {"repo": "shabbywu/michangsheng", "ref": GAME_REF,
     "path": "src/Assembly-CSharp/GUIPackage/Equip_Manager.cs",
     "purpose": "装备槽 API 参考"},
    {"repo": "shabbywu/michangsheng", "ref": GAME_REF,
     "path": "src/Assembly-CSharp/PlayerBeiBaoManager.cs",
     "purpose": "背包/装备索引 API 参考"},
    {"repo": "shabbywu/michangsheng", "ref": GAME_REF,
     "path": "src/Assembly-CSharp/RoundManager.cs",
     "purpose": "回合/战斗 API 参考"},
    {"repo": "shabbywu/michangsheng", "ref": GAME_REF,
     "path": "src/Assembly-CSharp/Tools.cs",
     "purpose": "游戏工具 API 参考"},

    {"repo": "chiqingsan/MapEnhanced-Fixed", "ref": MAP_REF, "path": "README.md",
     "purpose": "地图增强具体修复案例"},
    {"repo": "chiqingsan/MapEnhanced-Fixed", "ref": MAP_REF,
     "path": "MapEnhanced/Plugin.cs", "purpose": "地图增强兼容插件入口"},
    {"repo": "chiqingsan/MapEnhanced-Fixed", "ref": MAP_REF,
     "path": "MapEnhanced/PatchListAvatarFix.cs", "purpose": "NPC 列表异常修复补丁"},
    {"repo": "chiqingsan/MapEnhanced-Fixed", "ref": MAP_REF,
     "path": "MapEnhanced/PatchSafeHeadShow.cs", "purpose": "头像裁剪修复补丁"},

    {"repo": "ranxi0405/mcs-hehuan-fix", "ref": HEHUAN_REF, "path": "README.md",
     "purpose": "合欢宗/东皇 JSON 撞名冲突修复案例"},
    {"repo": "ranxi0405/mcs-hehuan-fix", "ref": HEHUAN_REF,
     "path": "CHANGELOG.md", "purpose": "合欢宗修复版本记录"},
]


def _source_url(source: Dict[str, str]) -> str:
    return "https://github.com/{repo}/blob/{ref}/{path}".format(**source)


def _content_api_url(source: Dict[str, str]) -> str:
    from urllib.parse import quote
    return "https://api.github.com/repos/{repo}/contents/{path}?ref={ref}".format(
        repo=source["repo"], path=quote(source["path"]), ref=source["ref"])


def _destination(output: Path, source: Dict[str, str]) -> Path:
    safe_repo = source["repo"].replace("/", "__")
    parts = Path(source["path"]).parts
    if any(part in {"..", "."} for part in parts):
        raise ValueError("非法参考路径")
    return output / safe_repo / Path(*parts)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _download(api_url: str) -> bytes:
    request = urllib.request.Request(
        api_url, headers={"User-Agent": "MCS-ModToolkit/1.1",
                          "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = response.read(MAX_FILE_BYTES + 1)
    if len(payload) > MAX_FILE_BYTES:
        raise ValueError("GitHub API 响应超过大小限制")
    document = json.loads(payload.decode("utf-8"))
    if document.get("encoding") != "base64" or "content" not in document:
        raise ValueError("GitHub 未返回可下载的文件内容（可能过大或不是文件）")
    data = base64.b64decode(document["content"])
    if len(data) > MAX_FILE_BYTES:
        raise ValueError("参考文件超过 {0} MiB，拒绝下载".format(MAX_FILE_BYTES // 1024 // 1024))
    return data


def fetch_references(output: Path = DEFAULT_OUTPUT, force: bool = False,
                     verify_only: bool = False) -> Dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    records: List[Dict[str, Any]] = []
    failures: List[str] = []
    for source in SOURCES:
        destination = _destination(output, source)
        record = dict(source)
        record.update({"url": _source_url(source),
                       "content_api_url": _content_api_url(source),
                       "relative_path": str(destination.relative_to(output))})
        try:
            if verify_only:
                if not destination.is_file():
                    raise FileNotFoundError("文件不存在")
                data = destination.read_bytes()
                record["sha256"] = _sha256(data)
                record["status"] = "verified"
            elif destination.is_file() and not force:
                data = destination.read_bytes()
                record["sha256"] = _sha256(data)
                record["status"] = "kept"
            else:
                data = _download(_content_api_url(source))
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
                record["sha256"] = _sha256(data)
                record["status"] = "downloaded"
            record["size"] = len(data)
        except (OSError, urllib.error.URLError, ValueError) as exc:
            record["status"] = "failed"
            record["error"] = str(exc)
            failures.append("{repo}/{path}: {error}".format(error=exc, **source))
        records.append(record)

    manifest = {
        "schema": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "policy": "Pinned GitHub references only; no workshop content or game binaries.",
        "records": records,
    }
    manifest_path = output / "manifest.json"
    if not verify_only or not manifest_path.is_file():
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                 encoding="utf-8")
    return manifest


def _verify_manifest(output: Path) -> int:
    manifest_path = output / "manifest.json"
    if not manifest_path.is_file():
        print("[错误] 找不到 {0}".format(manifest_path), file=sys.stderr)
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    failed = 0
    for record in manifest.get("records", []):
        path = output / record["relative_path"]
        if not path.is_file():
            print("[缺失] {0}".format(record["relative_path"]))
            failed += 1
            continue
        digest = _sha256(path.read_bytes())
        if digest != record.get("sha256"):
            print("[变更] {0}".format(record["relative_path"]))
            failed += 1
    if failed:
        print("[失败] {0} 个参考文件未通过完整性校验。".format(failed), file=sys.stderr)
        return 1
    print("[通过] {0} 个固定参考文件完整性校验通过。".format(len(manifest.get("records", []))))
    return 0


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="下载/校验觅长生上游参考资料（固定 GitHub 提交）")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--force", action="store_true", help="重新下载并覆盖参考文件")
    parser.add_argument("--verify", action="store_true", help="只按 manifest 离线校验，不联网")
    parser.add_argument("--list", action="store_true", help="列出固定资料清单")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    if args.list:
        for source in SOURCES:
            print("{repo}@{ref}  {path}  # {purpose}".format(**source))
        return 0
    if args.verify:
        return _verify_manifest(args.output)
    manifest = fetch_references(args.output, force=args.force)
    counts: Dict[str, int] = {}
    for record in manifest["records"]:
        counts[record["status"]] = counts.get(record["status"], 0) + 1
    print("[完成] 固定参考文件：{0}".format(counts))
    print("[清单] {0}".format(args.output / "manifest.json"))
    return 1 if counts.get("failed") else 0


if __name__ == "__main__":
    sys.exit(main())
