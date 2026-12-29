"""Privacy-first, read-only PC resource audit. Python 3.10+; stdlib only."""
import argparse
import ctypes
import json
import os
import platform
import shutil
import sys
from pathlib import Path

GIB = 1024 ** 3

def gib(n):
    return round(n / GIB, 2)

def memory_bytes():
    """Return (total, available), or (None, None) on unsupported systems."""
    if sys.platform == "win32":
        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (name, ctypes.c_ulonglong) for name in
                ("total", "available", "page_total", "page_available",
                 "virtual_total", "virtual_available", "extended_available")]
        info = MemoryStatus()
        info.length = ctypes.sizeof(info)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(info)):
            return info.total, info.available
    elif sys.platform.startswith("linux"):
        try:
            values = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                key, _, value = line.partition(":")
                if key in ("MemTotal", "MemAvailable"):
                    values[key] = int(value.split()[0]) * 1024
            return values.get("MemTotal"), values.get("MemAvailable")
        except (OSError, ValueError, IndexError):
            pass
    return None, None

def status(percent, warning=75, critical=90):
    if percent is None:
        return "UNKNOWN"
    return "CRITICAL" if percent >= critical else "WARNING" if percent >= warning else "OK"

def usage(total, available):
    if total is None or available is None or total <= 0 or not 0 <= available <= total:
        return {"total_gib": None, "available_gib": None, "used_percent": None, "status": "UNKNOWN"}
    percent = round(100 * (total - available) / total, 2)
    return {"total_gib": gib(total), "available_gib": gib(available),
            "used_percent": percent, "status": status(percent)}

def collect(path="."):
    total, available = memory_bytes()
    disk = shutil.disk_usage(path)
    return {"schema": 1, "os": platform.system(), "architecture": platform.machine(),
            "logical_cpus": os.cpu_count(), "memory": usage(total, available),
            "disk": usage(disk.total, disk.free)}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", default=".", help="Disk or directory to inspect (not included in output).")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args(argv)
    try:
        result = collect(args.path)
    except OSError:
        print("Unable to inspect the requested filesystem.", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("ATLAS PC AUDIT | read-only")
        print(f"{result['os']} / {result['architecture']} | logical CPUs: {result['logical_cpus']}")
        for name in ("memory", "disk"):
            d = result[name]
            print(f"{name.upper()}: {d['available_gib']} GiB available / {d['total_gib']} GiB total | {d['status']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
