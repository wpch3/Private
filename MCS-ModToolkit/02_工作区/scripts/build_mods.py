#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build and deploy the MCS BepInEx plugins without opening Visual Studio.

The script discovers Steam/game/BepInEx paths, finds an available .NET compiler,
builds the selected project(s), and optionally deploys with a timestamped backup.
Only Python's standard library is required; a compiler is still required to
produce a DLL (.NET SDK, MSBuild, Roslyn csc, or Mono mcs).

Examples:
  python build_mods.py list
  python build_mods.py doctor --game-path "D:/Steam/steamapps/common/觅长生"
  python build_mods.py build --game-path "D:/Steam/steamapps/common/觅长生" --mod all
  python build_mods.py build --game-path "D:/Steam/steamapps/common/觅长生" \
      --mod memory --deploy
"""

from __future__ import annotations

import argparse
import ctypes
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from scan_workshop_mods import parse_keyvalues

APP_ID = "1189490"
MODS: Dict[str, Dict[str, str]] = {
    "memory": {"project": "McsMemoryOptimizer/McsMemoryOptimizer.csproj",
               "assembly": "McsMemoryOptimizer.dll", "label": "内存优化"},
    "sorter": {"project": "McsModSorter/McsModSorter.csproj",
               "assembly": "McsModSorter.dll", "label": "Mod 兼容检查"},
    "equip": {"project": "McsEquipAll/McsEquipAll.csproj",
              "assembly": "McsEquipAll.dll", "label": "一键全装备"},
}
SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = SCRIPT_DIR.parent
MODS_DIR = WORKSPACE_DIR / "mods"
TOOLKIT_DIR = WORKSPACE_DIR.parent
DEFAULT_OUTPUT = TOOLKIT_DIR / "build" / "mods"


class BuildError(RuntimeError):
    pass


def _exists_file(path: Optional[Path]) -> bool:
    return bool(path and path.is_file())


def _read_text(path: Path, encoding: str = "utf-8", errors: str = "replace") -> str:
    return path.read_text(encoding=encoding, errors=errors)


def _steam_default_roots() -> List[Path]:
    candidates: List[Path] = []
    if os.name == "nt":
        program_files = Path(os.environ.get("ProgramFiles(x86)",
                                            r"C:\Program Files (x86)"))
        candidates.append(program_files / "Steam")
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                r"Software\Valve\Steam") as key:
                value, _ = winreg.QueryValueEx(key, "SteamPath")
                if value:
                    candidates.insert(0, Path(value))
        except OSError:
            pass
    else:
        candidates.extend([Path.home() / ".steam" / "steam",
                           Path.home() / ".local" / "share" / "Steam"])
    return candidates


def discover_steam_libraries(explicit: Optional[str] = None) -> List[Path]:
    roots: List[Path] = []
    if explicit:
        roots.append(Path(explicit).expanduser())
    env_path = os.environ.get("SteamPath") or os.environ.get("STEAM_PATH")
    if env_path:
        roots.append(Path(env_path).expanduser())
    roots.extend(_steam_default_roots())

    libraries: List[Path] = []
    seen = set()
    for root in roots:
        for candidate in (root, *sorted(root.glob("steamapps/common/../.."))):
            try:
                resolved = candidate.resolve()
            except OSError:
                continue
            if resolved in seen:
                continue
            seen.add(resolved)
            libraries.append(resolved)
            library_file = resolved / "steamapps" / "libraryfolders.vdf"
            if not library_file.is_file():
                continue
            try:
                data = parse_keyvalues(_read_text(library_file))
                payload = data.get("libraryfolders", data.get("LibraryFolders", {}))
                if not isinstance(payload, dict):
                    continue
                for value in payload.values():
                    if isinstance(value, dict):
                        path = value.get("path")
                    else:
                        path = value
                    if not path:
                        continue
                    library_path = Path(str(path)).expanduser()
                    if library_path not in libraries:
                        libraries.append(library_path)
            except (OSError, ValueError):
                continue
    return libraries


def _game_markers(path: Path) -> bool:
    if not path.is_dir():
        return False
    if list(path.glob("*_Data/Managed")):
        return True
    return (path / "觅长生_Data" / "Managed").is_dir()


def discover_game_path(explicit: Optional[str] = None,
                       steam_path: Optional[str] = None) -> Optional[Path]:
    candidates: List[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    env_path = os.environ.get("McsPath")
    if env_path:
        candidates.append(Path(env_path).expanduser())

    for library in discover_steam_libraries(steam_path):
        steamapps = library / "steamapps"
        manifest = steamapps / f"appmanifest_{APP_ID}.acf"
        if manifest.is_file():
            try:
                data = parse_keyvalues(_read_text(manifest))
                app_state = data.get("AppState", {})
                install_dir = app_state.get("installdir") if isinstance(app_state, dict) else None
                if install_dir:
                    candidates.append(steamapps / "common" / str(install_dir))
            except (OSError, ValueError):
                pass
        candidates.extend([steamapps / "common" / "觅长生",
                           steamapps / "common" / "MiChangSheng"])

    for candidate in candidates:
        if _game_markers(candidate):
            return candidate.resolve()
    return None


def discover_bepinex(game_path: Optional[Path], explicit: Optional[str] = None,
                     steam_path: Optional[str] = None) -> Optional[Path]:
    candidates: List[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    if game_path:
        candidates.append(game_path / "BepInEx")
        doorstop = game_path / "doorstop_config.ini"
        if doorstop.is_file():
            try:
                for line in _read_text(doorstop).splitlines():
                    if "=" not in line or line.lstrip().startswith(("#", ";")):
                        continue
                    key, value = line.split("=", 1)
                    if key.strip().lower() != "target_assembly":
                        continue
                    target = Path(value.strip().replace("\\", "/"))
                    if target.is_absolute():
                        candidates.append(target.parent.parent)
                    else:
                        candidates.append((game_path / target).resolve().parent.parent)
            except OSError:
                pass
        # common/<game> -> ../../workshop/content/...
        candidates.append(game_path.parent.parent / "workshop" / "content" /
                          APP_ID / "2824349934" / "BepInEx")

    for library in discover_steam_libraries(steam_path):
        workshop = library / "steamapps" / "workshop" / "content" / APP_ID
        candidates.append(workshop / "2824349934" / "BepInEx")
        if workshop.is_dir():
            for child in workshop.iterdir():
                if child.is_dir():
                    candidates.append(child / "BepInEx")

    for candidate in candidates:
        try:
            if (candidate / "core" / "BepInEx.dll").is_file():
                return candidate.resolve()
        except OSError:
            continue
    return None


def discover_managed(game_path: Optional[Path], explicit: Optional[str] = None) -> Optional[Path]:
    if explicit:
        path = Path(explicit).expanduser()
        return path.resolve() if path.is_dir() else None
    if not game_path:
        return None
    candidates = [game_path / "觅长生_Data" / "Managed"]
    candidates.extend(sorted(game_path.glob("*_Data/Managed")))
    for candidate in candidates:
        if (candidate / "Assembly-CSharp.dll").is_file():
            return candidate.resolve()
    return None


def _run(command: Sequence[str], dry_run: bool = False,
         cwd: Optional[Path] = None) -> None:
    printable = subprocess.list2cmdline([str(item) for item in command]) \
        if os.name == "nt" else " ".join(_shell_quote(str(item)) for item in command)
    print(f"[执行] {printable}", flush=True)
    if dry_run:
        return
    result = subprocess.run([str(item) for item in command], cwd=str(cwd) if cwd else None)
    if result.returncode != 0:
        raise BuildError(f"命令退出码 {result.returncode}: {printable}")


def _shell_quote(value: str) -> str:
    if value and all(char.isalnum() or char in "/._-:" for char in value):
        return value
    return "'" + value.replace("'", "'\"'\"'") + "'"


def _vswhere() -> Optional[Path]:
    if os.name != "nt":
        return None
    program_files = Path(os.environ.get("ProgramFiles(x86)",
                                        r"C:\Program Files (x86)"))
    path = program_files / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    return path if path.is_file() else None


def locate_compiler(explicit: Optional[str] = None,
                    build_system: str = "auto") -> Dict[str, str]:
    if explicit:
        path = shutil.which(explicit) or explicit
        if not Path(path).is_file():
            raise BuildError(f"找不到编译器: {explicit}")
        return {"kind": _compiler_kind(Path(path)), "path": str(Path(path).resolve())}

    choices = ["auto"] if build_system == "auto" else [build_system]
    for choice in choices:
        if choice in ("auto", "dotnet"):
            dotnet = shutil.which("dotnet")
            if dotnet:
                try:
                    result = subprocess.run([dotnet, "--list-sdks"],
                                            capture_output=True, text=True, timeout=20)
                    if result.returncode == 0 and result.stdout.strip():
                        return {"kind": "dotnet", "path": dotnet}
                except (OSError, subprocess.SubprocessError):
                    pass
        if choice in ("auto", "msbuild"):
            msbuild = shutil.which("msbuild") or shutil.which("msbuild.exe")
            if msbuild:
                return {"kind": "msbuild", "path": msbuild}
            vswhere = _vswhere()
            if vswhere:
                try:
                    result = subprocess.run([
                        str(vswhere), "-latest", "-requires",
                        "Microsoft.Component.MSBuild", "-find",
                        r"MSBuild\**\Bin\MSBuild.exe"
                    ], capture_output=True, text=True, timeout=20)
                    for line in result.stdout.splitlines():
                        if line.strip() and Path(line.strip()).is_file():
                            return {"kind": "msbuild", "path": line.strip()}
                except (OSError, subprocess.SubprocessError):
                    pass
        if choice in ("auto", "csc"):
            if os.name == "nt":
                framework = Path(os.environ.get("WINDIR", r"C:\Windows")) / \
                    "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
                if framework.is_file():
                    return {"kind": "csc", "path": str(framework)}
            csc = shutil.which("csc") or shutil.which("csc.exe")
            if csc:
                return {"kind": "csc", "path": csc}
        if choice in ("auto", "mcs"):
            mcs = shutil.which("mcs")
            if mcs:
                return {"kind": "mcs", "path": mcs}
    raise BuildError("未找到可用编译器。安装 .NET SDK（无需 Visual Studio），"
                     "或安装 MSBuild Build Tools / Mono mcs 后重试。")


def _compiler_kind(path: Path) -> str:
    name = path.name.lower()
    if name.startswith("dotnet"):
        return "dotnet"
    if name.startswith("msbuild"):
        return "msbuild"
    if name.startswith("mcs"):
        return "mcs"
    return "csc"


def _short_ascii_path(path: Path) -> str:
    """Use the Windows 8.3 path when available to avoid the BepInEx Chinese-path bug."""
    text = str(path)
    if all(ord(char) < 128 for char in text) or os.name != "nt":
        return text
    try:
        get_short_path = ctypes.windll.kernel32.GetShortPathNameW
        get_short_path.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint]
        get_short_path.restype = ctypes.c_uint
        buffer = ctypes.create_unicode_buffer(32768)
        length = get_short_path(text, buffer, len(buffer))
        if length:
            return buffer.value
    except Exception:
        pass
    return text


def _required_references(bepinex: Path, managed: Path,
                         mod_key: str = "memory") -> List[Path]:
    required = [
        bepinex / "core" / "BepInEx.dll",
        managed / "UnityEngine.dll",
        managed / "Assembly-CSharp.dll",
    ]
    # 0Harmony 仅兼容检查插件需要；其他插件不再安装 Harmony 补丁。
    if mod_key == "sorter":
        required.append(bepinex / "core" / "0Harmony.dll")
    # 新 Unity 将核心类型拆到该程序集；旧 Unity 不需要，存在时才添加。
    core_module = managed / "UnityEngine.CoreModule.dll"
    if core_module.is_file():
        required.append(core_module)
    scene_module = managed / "UnityEngine.SceneManagementModule.dll"
    if mod_key in ("memory", "equip") and scene_module.is_file():
        required.append(scene_module)
    if mod_key == "equip":
        required.extend([managed / "UnityEngine.UI.dll",
                         managed / "Newtonsoft.Json.dll"])
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise BuildError("缺少编译引用:\n  " + "\n  ".join(missing))
    return required


def _project_sources(project: Path) -> List[Path]:
    return sorted(project.parent.rglob("*.cs"))


def _find_built_dll(output_dir: Path, assembly: str,
                    project_dir: Path) -> Optional[Path]:
    direct = output_dir / assembly
    if direct.is_file():
        return direct
    for root in (project_dir / "bin", output_dir):
        if root.is_dir():
            matches = list(root.rglob(assembly))
            if matches:
                return sorted(matches, key=lambda path: path.stat().st_mtime)[-1]
    return None


def build_one(mod_key: str, game_path: Path, bepinex: Path, managed: Path,
              compiler: Dict[str, str], output_dir: Path,
              configuration: str = "Release", dry_run: bool = False) -> Path:
    info = MODS[mod_key]
    project = (MODS_DIR / info["project"]).resolve()
    if not project.is_file():
        raise BuildError(f"找不到项目文件: {project}")
    output_dir.mkdir(parents=True, exist_ok=True)
    references = _required_references(bepinex, managed, mod_key)
    game_arg = _short_ascii_path(game_path)
    bepinex_arg = _short_ascii_path(bepinex)
    managed_arg = _short_ascii_path(managed)
    output_arg = _short_ascii_path(output_dir)

    if compiler["kind"] in ("dotnet", "msbuild"):
        command = [compiler["path"]]
        if compiler["kind"] == "dotnet":
            command.extend(["build", str(project), "--nologo", "-c", configuration])
        else:
            command.extend([str(project), "/t:Restore;Build", "/nologo",
                            f"/p:Configuration={configuration}"])
        command.extend([
            f"/p:McsPath={game_arg}" if compiler["kind"] == "msbuild"
            else f"-p:McsPath={game_arg}",
            f"/p:BepInExPath={bepinex_arg}" if compiler["kind"] == "msbuild"
            else f"-p:BepInExPath={bepinex_arg}",
            f"/p:ManagedPath={managed_arg}" if compiler["kind"] == "msbuild"
            else f"-p:ManagedPath={managed_arg}",
            f"/p:OutputPath={output_arg}{os.sep}" if compiler["kind"] == "msbuild"
            else f"-p:OutputPath={output_arg}{os.sep}",
        ])
        _run(command, dry_run=dry_run, cwd=project.parent)
    else:
        sources = _project_sources(project)
        if not sources:
            raise BuildError(f"项目没有 C# 源码: {project.parent}")
        assembly_path = output_dir / info["assembly"]
        framework_refs: List[Path] = []
        if os.name == "nt":
            framework_root = Path(os.environ.get("WINDIR", r"C:\Windows")) / \
                "Microsoft.NET/Framework64/v4.0.30319"
        else:
            framework_root = Path("/usr/lib/mono/4.5")
        for name in ("System.dll", "System.Core.dll"):
            candidate = framework_root / name
            if candidate.is_file():
                framework_refs.append(candidate)

        if compiler["kind"] == "mcs":
            # 源码保持 C# 5 语法，旧版 mcs/csc 也能编译。
            command = [compiler["path"], "-target:library", "-langversion:5",
                       f"-out:{assembly_path}"]
            command.extend(f"-r:{_short_ascii_path(path)}" for path in references)
            command.extend(f"-r:{_short_ascii_path(path)}" for path in framework_refs)
            command.extend(str(path) for path in sources)
            _run(command, dry_run=dry_run, cwd=project.parent)
        else:
            rsp = output_dir / f"{mod_key}.rsp"
            lines = [
                "/nologo", "/target:library",
                "/optimize+", "/debug-", "/codepage:65001",
                f"/out:{_short_ascii_path(assembly_path)}",
            ]
            lines.extend(f"/r:{_short_ascii_path(path)}" for path in references)
            lines.extend(f"/r:{_short_ascii_path(path)}" for path in framework_refs)
            lines.extend(f'"{_short_ascii_path(path)}"' for path in sources)
            rsp.write_text("\n".join(lines), encoding="utf-8")
            _run([compiler["path"], f"@{_short_ascii_path(rsp)}"],
                 dry_run=dry_run, cwd=project.parent)

    built = _find_built_dll(output_dir, info["assembly"], project.parent)
    if built is None and not dry_run:
        raise BuildError(f"编译结束但找不到 {info['assembly']}，请检查上方编译器输出")
    return built or (output_dir / info["assembly"])


def deploy_one(dll: Path, bepinex: Path, dry_run: bool = False) -> Path:
    plugins = bepinex / "plugins"
    if not dry_run:
        plugins.mkdir(parents=True, exist_ok=True)
    target = plugins / dll.name
    duplicates: List[Path] = []
    for path in plugins.rglob(dll.name):
        if path.resolve() != target.resolve():
            duplicates.append(path)
    if duplicates:
        print("[警告] 发现同名插件副本，BepInEx 可能加载错版本：")
        for path in duplicates:
            print(f"  - {path}")
    if target.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup = plugins / ".mcs-backups" / stamp / dll.name
        backup.parent.mkdir(parents=True, exist_ok=True)
        print(f"[备份] {target} -> {backup}")
        if not dry_run:
            shutil.copy2(target, backup)
    print(f"[部署] {dll} -> {target}")
    if not dry_run:
        shutil.copy2(dll, target)
    return target


def _ascii_warning(path: Path, label: str) -> None:
    if any(ord(char) > 127 for char in str(path)):
        print(f"[警告] {label} 含非 ASCII 字符：{path}")
        print("        BepInEx 对中文路径有已知问题；建议把游戏/工坊放到纯英文目录，"
              "或确认 Windows 8.3 短路径可用。")


def doctor(args: argparse.Namespace) -> int:
    game = discover_game_path(args.game_path, args.steam_path)
    bepinex = discover_bepinex(game, args.bepinex_path, args.steam_path)
    managed = discover_managed(game, args.managed_path)
    print(f"游戏目录: {game or '未找到'}")
    print(f"BepInEx:  {bepinex or '未找到'}")
    print(f"Managed:  {managed or '未找到'}")
    if game:
        _ascii_warning(game, "游戏目录")
    if bepinex:
        _ascii_warning(bepinex, "BepInEx 目录")
    if bepinex and managed:
        missing: List[str] = []
        checked: List[Path] = []
        for mod_key in MODS:
            try:
                checked.extend(_required_references(bepinex, managed, mod_key))
            except BuildError as exc:
                missing.append(f"{mod_key}: {exc}")
        if missing:
            print("编译引用: 不完整")
            for message in missing:
                print("  - " + message.replace("\n", "\n    "))
            return 1
        print("编译引用: 完整")
        for path in sorted(set(checked)):
            print(f"  - {path}")
    else:
        print("编译引用: 无法检查（先找到游戏与 BepInEx）")
        return 1
    try:
        compiler = locate_compiler(args.compiler, args.build_system)
        print(f"编译器:   {compiler['kind']} -> {compiler['path']}")
    except BuildError as exc:
        print(f"编译器:   {exc}")
        return 1
    return 0


def build_command(args: argparse.Namespace) -> int:
    game = discover_game_path(args.game_path, args.steam_path)
    if not game:
        raise BuildError("未找到觅长生游戏目录。请使用 --game-path 或设置 McsPath 环境变量。")
    bepinex = discover_bepinex(game, args.bepinex_path, args.steam_path)
    if not bepinex:
        raise BuildError("未找到 BepInEx。请使用 --bepinex-path 指定包含 core/BepInEx.dll 的目录。")
    managed = discover_managed(game, args.managed_path)
    if not managed:
        raise BuildError("未找到 Managed 程序集目录。请使用 --managed-path 指定。")
    compiler = locate_compiler(args.compiler, args.build_system)
    selected = list(MODS) if args.mod == "all" else [args.mod]
    output_dir = Path(args.output_dir).expanduser().resolve() \
        if args.output_dir else DEFAULT_OUTPUT
    print(f"游戏: {game}")
    print(f"BepInEx: {bepinex}")
    print(f"编译器: {compiler['kind']} -> {compiler['path']}")
    print(f"输出: {output_dir}")
    _ascii_warning(game, "游戏目录")
    _ascii_warning(bepinex, "BepInEx 目录")

    built_assemblies: List[Path] = []
    for mod_key in selected:
        print(f"\n=== 构建 {MODS[mod_key]['label']} ===")
        built_assemblies.append(build_one(mod_key, game, bepinex, managed,
                                          compiler, output_dir,
                                          args.configuration, args.dry_run))
    if args.deploy:
        for dll in built_assemblies:
            deploy_one(dll, bepinex, args.dry_run)
    print("\n[完成] 所选 Mod 已构建。" + ("并部署。" if args.deploy else "未部署。"))
    return 0


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="无需 Visual Studio 的觅长生 Mod 构建/部署工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--game-path", default=None, help="觅长生游戏根目录")
    common.add_argument("--bepinex-path", default=None, help="BepInEx 根目录（包含 core）")
    common.add_argument("--managed-path", default=None, help="游戏 *_Data/Managed 目录")
    common.add_argument("--steam-path", default=None, help="Steam 根目录")
    common.add_argument("--compiler", default=None, help="显式指定编译器可执行文件")
    common.add_argument("--build-system", choices=["auto", "dotnet", "msbuild", "csc", "mcs"],
                        default="auto", help="构建方式，默认自动发现")

    list_parser = subparsers.add_parser("list", help="列出可构建 Mod")
    list_parser.set_defaults(func=lambda _args: _list_mods())

    doctor_parser = subparsers.add_parser("doctor", parents=[common],
                                          help="检查路径、引用和编译器")
    doctor_parser.set_defaults(func=doctor)

    build_parser = subparsers.add_parser("build", parents=[common],
                                         help="构建并可选部署")
    build_parser.add_argument("--mod", choices=["all", *MODS.keys()], default="all",
                              help="选择 Mod，默认 all")
    build_parser.add_argument("--configuration", default="Release",
                              help="Release 或 Debug")
    build_parser.add_argument("--output-dir", default=None,
                              help="DLL 输出目录，默认项目 build/mods")
    build_parser.add_argument("--deploy", action="store_true",
                              help="构建后复制到 BepInEx/plugins（自动备份旧文件）")
    build_parser.add_argument("--dry-run", action="store_true",
                              help="只打印将执行的命令，不实际编译/部署")
    build_parser.set_defaults(func=build_command)
    return parser


def _list_mods() -> int:
    for key, info in MODS.items():
        print(f"{key:8} {info['label']:16} {info['assembly']}")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_argument_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except BuildError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n[取消] 用户中断。", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
