#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Windows 定时工作集清理器（纯 Python 标准库）。

它只对指定进程调用 Windows ``EmptyWorkingSet``，把暂时不活跃的物理页移出
工作集；不会结束进程、不会删除文件、不需要管理员，也不会清理系统待机列表。
游戏需要这些页时 Windows 会自动调回，因此过于频繁的清理可能造成短暂卡顿。

示例：
  python memory_cleaner.py --once
  python memory_cleaner.py --process "觅长生.exe" --interval 300
  python memory_cleaner.py --interval 600 --threshold 85 --log-file memory-clean.log

默认每 300 秒检查一次；可用 --threshold 设置只有系统内存占用超过阈值才清理。
"""

from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes as wt
import os
import sys
import time
from datetime import datetime
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


class WindowsMemoryCleaner:
    TH32CS_SNAPPROCESS = 0x00000002
    PROCESS_QUERY_INFORMATION = 0x0400
    PROCESS_SET_QUOTA = 0x0100

    def __init__(self) -> None:
        if os.name != "nt":
            raise RuntimeError("memory_cleaner.py 只能在 Windows 上运行")
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.psapi = ctypes.WinDLL("psapi", use_last_error=True)
        self._configure_api()

    def _configure_api(self) -> None:
        self.kernel32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
        self.kernel32.CreateToolhelp32Snapshot.restype = wt.HANDLE
        self.kernel32.Process32FirstW.argtypes = [wt.HANDLE, ctypes.POINTER(self.ProcessEntry)]
        self.kernel32.Process32FirstW.restype = wt.BOOL
        self.kernel32.Process32NextW.argtypes = [wt.HANDLE, ctypes.POINTER(self.ProcessEntry)]
        self.kernel32.Process32NextW.restype = wt.BOOL
        self.kernel32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
        self.kernel32.OpenProcess.restype = wt.HANDLE
        self.kernel32.CloseHandle.argtypes = [wt.HANDLE]
        self.kernel32.CloseHandle.restype = wt.BOOL
        self.kernel32.GetLastError.restype = wt.DWORD

        self.psapi.GetProcessMemoryInfo.argtypes = [
            wt.HANDLE, ctypes.POINTER(self.ProcessMemoryCounters), wt.DWORD
        ]
        self.psapi.GetProcessMemoryInfo.restype = wt.BOOL
        self.psapi.EmptyWorkingSet.argtypes = [wt.HANDLE]
        self.psapi.EmptyWorkingSet.restype = wt.BOOL

        self.kernel32.GlobalMemoryStatusEx.argtypes = [ctypes.POINTER(self.MemoryStatus)]
        self.kernel32.GlobalMemoryStatusEx.restype = wt.BOOL

    class ProcessEntry(ctypes.Structure):
        _fields_ = [
            ("dwSize", wt.DWORD),
            ("cntUsage", wt.DWORD),
            ("th32ProcessID", wt.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wt.DWORD),
            ("cntThreads", wt.DWORD),
            ("th32ParentProcessID", wt.DWORD),
            ("pcPriClassBase", wt.LONG),
            ("dwFlags", wt.DWORD),
            ("szExeFile", wt.WCHAR * 260),
        ]

    class ProcessMemoryCounters(ctypes.Structure):
        _fields_ = [
            ("cb", wt.DWORD),
            ("PageFaultCount", wt.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
            ("PrivateUsage", ctypes.c_size_t),
        ]

    class MemoryStatus(ctypes.Structure):
        _fields_ = [
            ("dwLength", wt.DWORD),
            ("dwMemoryLoad", wt.DWORD),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    def find_processes(self, name: str,
                       pid: Optional[int] = None) -> List[Tuple[int, str]]:
        if pid is not None:
            return [(pid, name)]
        snapshot = self.kernel32.CreateToolhelp32Snapshot(self.TH32CS_SNAPPROCESS, 0)
        if snapshot == wt.HANDLE(-1).value:
            raise OSError(ctypes.get_last_error(), "CreateToolhelp32Snapshot failed")
        entry = self.ProcessEntry()
        entry.dwSize = ctypes.sizeof(entry)
        result: List[Tuple[int, str]] = []
        try:
            ok = self.kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
            while ok:
                if entry.szExeFile.casefold() == name.casefold():
                    result.append((int(entry.th32ProcessID), entry.szExeFile))
                ok = self.kernel32.Process32NextW(snapshot, ctypes.byref(entry))
        finally:
            self.kernel32.CloseHandle(snapshot)
        return result

    def system_memory(self) -> Dict[str, int]:
        status = self.MemoryStatus()
        status.dwLength = ctypes.sizeof(status)
        if not self.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            raise OSError(ctypes.get_last_error(), "GlobalMemoryStatusEx failed")
        return {
            "load_percent": int(status.dwMemoryLoad),
            "total_mb": int(status.ullTotalPhys) // (1024 * 1024),
            "available_mb": int(status.ullAvailPhys) // (1024 * 1024),
        }

    def process_memory(self, handle: wt.HANDLE) -> Dict[str, int]:
        counters = self.ProcessMemoryCounters()
        counters.cb = ctypes.sizeof(counters)
        if not self.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
            raise OSError(ctypes.get_last_error(), "GetProcessMemoryInfo failed")
        return {
            "working_set_mb": int(counters.WorkingSetSize) // (1024 * 1024),
            "private_mb": int(counters.PrivateUsage) // (1024 * 1024),
            "pagefile_mb": int(counters.PagefileUsage) // (1024 * 1024),
        }

    def clean_process(self, pid: int, name: str, dry_run: bool = False,
                      min_working_set_mb: int = 0) -> Dict[str, object]:
        access = self.PROCESS_QUERY_INFORMATION | self.PROCESS_SET_QUOTA
        handle = self.kernel32.OpenProcess(access, False, pid)
        if not handle:
            error = ctypes.get_last_error()
            return {"pid": pid, "name": name, "ok": False,
                    "skipped": False, "error": f"OpenProcess 失败（WinError {error}）"}
        try:
            before = self.process_memory(handle)
            if before["working_set_mb"] < min_working_set_mb:
                return {"pid": pid, "name": name, "ok": True, "skipped": True,
                        "reason": "工作集低于阈值", "before": before, "after": before}
            if dry_run:
                return {"pid": pid, "name": name, "ok": True, "skipped": False,
                        "dry_run": True, "before": before, "after": before}
            if not self.psapi.EmptyWorkingSet(handle):
                error = ctypes.get_last_error()
                return {"pid": pid, "name": name, "ok": False, "skipped": False,
                        "error": f"EmptyWorkingSet 失败（WinError {error}）",
                        "before": before}
            after = self.process_memory(handle)
            return {"pid": pid, "name": name, "ok": True, "skipped": False,
                    "before": before, "after": after}
        except OSError as exc:
            return {"pid": pid, "name": name, "ok": False,
                    "skipped": False, "error": str(exc)}
        finally:
            self.kernel32.CloseHandle(handle)

    def clean(self, process_name: str, pid: Optional[int] = None,
              dry_run: bool = False, threshold: int = 0,
              min_working_set_mb: int = 0) -> List[Dict[str, object]]:
        memory = self.system_memory()
        if threshold > 0 and memory["load_percent"] < threshold:
            return [{"ok": True, "skipped": True, "name": process_name,
                     "reason": f"系统内存占用 {memory['load_percent']}% 低于阈值 {threshold}%",
                     "system": memory}]
        processes = self.find_processes(process_name, pid)
        if not processes:
            return [{"ok": False, "skipped": True, "name": process_name,
                     "reason": "没有找到目标进程", "system": memory}]
        results = []
        for process_id, exe_name in processes:
            result = self.clean_process(process_id, exe_name, dry_run,
                                        min_working_set_mb)
            result["system"] = memory
            results.append(result)
        return results


def _log(message: str, log_file: Optional[str] = None) -> None:
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    print(line, flush=True)
    if log_file:
        parent = os.path.dirname(os.path.abspath(log_file))
        os.makedirs(parent, exist_ok=True)
        with open(log_file, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")


def _format_result(result: Dict[str, object]) -> str:
    name = result.get("name", "")
    pid = result.get("pid", "-")
    if result.get("skipped"):
        return f"{name} (PID {pid}) 跳过：{result.get('reason', '')}"
    if not result.get("ok"):
        return f"{name} (PID {pid}) 清理失败：{result.get('error', '未知错误')}"
    before = result.get("before", {})
    after = result.get("after", {})
    if result.get("dry_run"):
        return (f"{name} (PID {pid}) 预演：工作集 {before.get('working_set_mb', 0)} MB，"
                "未调用清理 API")
    return (f"{name} (PID {pid}) 工作集 {before.get('working_set_mb', 0)} MB -> "
            f"{after.get('working_set_mb', 0)} MB")


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Windows 定时工作集清理器")
    parser.add_argument("--process", default="觅长生.exe",
                        help="目标进程名（默认：觅长生.exe）")
    parser.add_argument("--pid", type=int, default=None,
                        help="只清理指定 PID；与 --process 同时提供时以 PID 为准")
    parser.add_argument("--interval", type=int, default=300,
                        help="循环清理间隔秒数（默认 300，最小 60）")
    parser.add_argument("--threshold", type=int, default=0,
                        help="系统内存占用达到该百分比才清理；0 表示每轮都清理")
    parser.add_argument("--min-working-set-mb", type=int, default=256,
                        help="目标工作集低于该 MB 数时跳过（默认 256）")
    parser.add_argument("--once", action="store_true",
                        help="只执行一次后退出")
    parser.add_argument("--dry-run", action="store_true",
                        help="只显示将要清理的进程，不调用 EmptyWorkingSet")
    parser.add_argument("--log-file", default=None,
                        help="可选：追加写入日志文件")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_argument_parser().parse_args(argv)
    if args.interval < 60:
        print("[错误] --interval 不能小于 60 秒，避免频繁换页造成卡顿。", file=sys.stderr)
        return 2
    if not 0 <= args.threshold <= 100:
        print("[错误] --threshold 必须在 0-100 之间。", file=sys.stderr)
        return 2
    if args.min_working_set_mb < 0:
        print("[错误] --min-working-set-mb 不能为负数。", file=sys.stderr)
        return 2
    if os.name != "nt":
        print("[错误] 该脚本使用 Windows EmptyWorkingSet API，只能在 Windows 运行。",
              file=sys.stderr)
        return 2

    try:
        cleaner = WindowsMemoryCleaner()
    except Exception as exc:
        print(f"[错误] 初始化 Windows API 失败: {exc}", file=sys.stderr)
        return 2

    _log(f"启动内存清理：process={args.process} interval={args.interval}s "
         f"threshold={args.threshold}% min_ws={args.min_working_set_mb}MB "
         f"dry_run={args.dry_run}", args.log_file)
    try:
        while True:
            results = cleaner.clean(args.process, args.pid, args.dry_run,
                                    args.threshold, args.min_working_set_mb)
            for result in results:
                _log(_format_result(result), args.log_file)
            if args.once:
                return 0 if any(result.get("ok") for result in results) else 1
            time.sleep(args.interval)
    except KeyboardInterrupt:
        _log("收到 Ctrl+C，退出。", args.log_file)
        return 0
    except Exception as exc:
        _log(f"运行异常：{exc}", args.log_file)
        return 1


if __name__ == "__main__":
    sys.exit(main())
