# -*- coding: utf-8 -*-
"""setup_env.py - one-click environment setup.

Steps:
  1. Verify Python 3.9+
  2. Install frida 16.5.9 (pinned; 17.x breaks the Java bridge used here)
  3. Locate adb: PATH -> common emulator installs -> download platform-tools
  4. Connect to the emulator
  5. Run `pro_trials.py --env` as a final self-check

Usage:
    python setup_env.py
    python setup_env.py --check     # check only, do not install anything
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
ADB_CANDIDATES = [
    os.environ.get("ADB_PATH", ""),
    str(BASE / "platform-tools" / "adb.exe"),
    r"C:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe",
    r"C:\Program Files\Netease\MuMuPlayerGlobal-12.0\shell\adb.exe",
    r"C:\Program Files (x86)\Netease\MuMuPlayer-12.0\shell\adb.exe",
    r"D:\Program Files\Netease\MuMu\nx_main\adb.exe",
    r"D:\Program Files\Netease\MuMu\nx_device\12.0\shell\adb.exe",
    r"C:\Program Files\Netease\MuMu\nx_main\adb.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"),
    os.path.expandvars(r"%USERPROFILE%\AppData\Local\Android\Sdk\platform-tools\adb.exe"),
]
PLATFORM_TOOLS_URL = "https://dl.google.com/android/repository/platform-tools-latest-windows.zip"


def step(msg):
    print("\n> %s" % msg, flush=True)


def ok(msg):
    print("   [OK] %s" % msg, flush=True)


def warn(msg):
    print("   [!]  %s" % msg, flush=True)


def die(msg):
    print("\n[X] %s" % msg, flush=True)
    sys.exit(1)


def check_python():
    step("Checking Python")
    v = sys.version_info
    print("   %s  (%s)" % (platform.python_version(), platform.architecture()[0]))
    if v < (3, 9):
        die("Python is too old. Install 3.10+ from https://www.python.org/downloads/")
    ok("Python is supported")


def frida_version():
    try:
        import frida
        return frida.__version__
    except Exception:
        return ""


def install_frida():
    step("Installing frida 16.5.9 (pinned)")
    current = frida_version()
    if current.startswith("16."):
        ok("frida %s is already installed" % current)
        return
    if current:
        warn("Found frida %s. 17.x is not compatible; replacing it." % current)

    commands = [
        [sys.executable, "-m", "pip", "install", "--no-cache-dir", "frida==16.5.9"],
        [sys.executable, "-m", "pip", "install", "--no-cache-dir",
         "-i", "https://pypi.tuna.tsinghua.edu.cn/simple", "frida==16.5.9"],
    ]
    for cmd in commands:
        print("   " + " ".join(cmd[2:]))
        result = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
        if result.returncode == 0:
            break
        tail = (result.stderr or result.stdout).strip().splitlines()
        if tail:
            print("   " + tail[-1][:160])

    version = frida_version()
    if version.startswith("16."):
        ok("frida %s installed" % version)
        return
    die("frida install failed. Manual command:\n"
        "   pip install frida==16.5.9")


def download_platform_tools():
    dest = BASE / "platform-tools"
    print("   Downloading platform-tools to %s" % dest)
    tmp = Path(tempfile.gettempdir()) / "platform-tools.zip"
    with urllib.request.urlopen(PLATFORM_TOOLS_URL, timeout=180) as response, open(tmp, "wb") as target:
        target.write(response.read())
    with zipfile.ZipFile(tmp) as archive:
        archive.extractall(BASE)
    tmp.unlink(missing_ok=True)
    adb = dest / "adb.exe"
    if adb.exists():
        ok("platform-tools ready: %s" % adb)
        return str(adb)
    die("platform-tools downloaded but adb.exe is missing")


def find_adb():
    step("Locating adb")
    for candidate in ADB_CANDIDATES:
        if not candidate:
            continue
        if candidate in ("adb", "adb.exe"):
            continue
        if Path(candidate).exists():
            ok("Found %s" % candidate)
            return candidate
    which = shutil.which("adb")
    if which:
        ok("Found on PATH: %s" % which)
        return which
    warn("adb not found; downloading platform-tools")
    return download_platform_tools()


def connect_emulator(adb):
    step("Connecting to the emulator")
    ports = ["16384", "7555", "16416", "21503", "62001", "16448", "5555"]
    for port in ports:
        subprocess.run(
            [adb, "connect", "127.0.0.1:%s" % port],
            capture_output=True, text=True, errors="ignore",
        )
    out = subprocess.run(
        [adb, "devices"], capture_output=True, text=True, errors="ignore",
    ).stdout
    devices = [line.split("\t")[0] for line in out.splitlines()[1:] if "\tdevice" in line]
    if not devices:
        warn("No device found. Start MuMu (or another emulator) and enable ADB debugging.")
        print("   " + out.strip().replace("\n", "\n   "))
        return None
    ok("Devices: %s" % ", ".join(devices))
    return devices[0]


def run_check(adb, serial):
    step("Final self-check (pro_trials.py --env)")
    env = dict(os.environ)
    env["ADB_PATH"] = adb
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    cmd = [sys.executable, "pro_trials.py", "--env"]
    if serial:
        cmd += ["--serial", serial]
    result = subprocess.run(
        cmd, cwd=str(BASE), env=env, capture_output=True,
        encoding="utf-8", errors="ignore",
    )
    print(result.stdout.strip() or result.stderr.strip())
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(description="One-click environment setup")
    parser.add_argument("--check", action="store_true", help="check only, do not install")
    args = parser.parse_args()

    print("=" * 60)
    print("  Google AI Pro free tier - environment setup")
    print("=" * 60)
    check_python()

    if args.check:
        adb = find_adb()
        serial = connect_emulator(adb) if adb else None
        good = run_check(adb, serial) if adb else False
        print("\n" + "=" * 60)
        print("  RESULT: %s" % ("READY" if good else "NOT READY"))
        print("=" * 60)
        return 0 if good else 1

    install_frida()
    adb = find_adb()
    serial = connect_emulator(adb)

    if serial:
        good = run_check(adb, serial)
        print("\n" + "=" * 60)
        if good:
            print("  ENVIRONMENT READY")
            print("  Next: double-click 04_Start_Pro_Trial.bat")
        else:
            print("  SETUP FINISHED BUT THE SELF-CHECK FAILED")
            print("  Fix the items above, then run 01_Environment_Check.bat again.")
        print("=" * 60)
        return 0 if good else 1

    print("\nThe emulator or ADB is not ready. Start the emulator and run this again.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
