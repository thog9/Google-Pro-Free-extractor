# -*- coding: utf-8 -*-
"""
Google AI Pro free-trial stacking toolkit.

Pipeline:
  1. Environment self-check (Python / adb / frida / root / Google One / Play Store / billing module)
  2. Query the candidate SKUs and keep only US$0.00 trial offers
  3. Drop the 15-month tier (checkout fails for that tier)
  4. Open the Play checkout with every remaining trial in one stack
  5. You confirm the purchase manually inside the emulator

Usage:
    python pro_trials.py                 # check + scan + open checkout
    python pro_trials.py --scan          # scan only, never opens checkout
    python pro_trials.py --env           # environment check only
    python pro_trials.py --env --fix     # environment check + auto repair
    python pro_trials.py --serial 127.0.0.1:16448
    python pro_trials.py --list-devices
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Candidate SKUs
# ---------------------------------------------------------------------------
# The 15-month tier is excluded on purpose: the Play checkout fails for it.
EXCLUDED_MONTHS = 15.0

CANDIDATE_SKUS = [
    "g1.2tb.ai.18months_eft",
    "g1.2tb.ai.12months_eft",
    "g1.2tb.ai.9months_eft",
    "g1.2tb.ai.6months_eft",
    "g1.2tb.ai.4months_eft",
    "g1.2tb.ai.3months_eft",
    "g1.2tb.ai.2months_eft",
    "g1.2tb.ai.1month_eft",
    "g1.2tb.ai.subs_variant",
    "g1.5tb.ai.12months_eft",
    "g1.5tb.ai.6months_eft",
    "g1.30tb.ai.12months_eft",
    "g1.play.2tb.ai",
    "g1.play.2tb.ai.student",
    "g1.play.ai",
    "g1.ai.2tb.12months_eft",
    "g1.ai.5tb.12months_eft",
    "g1.gemini.2tb.12months_eft",
]

HERE = Path(__file__).resolve().parent
LIB_DIR = HERE / "lib"
MODULE_APK = LIB_DIR / "modules" / "module_910.apk"
REQUIRED_FRIDA = "16.5.9"

ADB_CANDIDATES = [
    os.environ.get("ADB_PATH", ""),
    str(HERE / "platform-tools" / "adb.exe"),
    r"C:\platform-tools\adb.exe",
    r"C:\adb\adb.exe",
    r"D:\platform-tools\adb.exe",
    r"D:\adb\adb.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"),
    os.path.expandvars(r"%USERPROFILE%\AppData\Local\Android\Sdk\platform-tools\adb.exe"),
    r"C:\Program Files\Netease\MuMu\nx_device\12.0\shell\adb.exe",
    r"D:\Program Files\Netease\MuMu\nx_device\12.0\shell\adb.exe",
    r"C:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe",
    r"D:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe",
    r"C:\Program Files\LDPlayer\LDPlayer9\adb.exe",
    r"D:\Program Files\LDPlayer\LDPlayer9\adb.exe",
    r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe",
]

EMU_PORTS = ("16384", "16416", "16448", "7555", "62001", "21503", "5555")

ADB = ""


# ---------------------------------------------------------------------------
# Console helpers
# ---------------------------------------------------------------------------
def configure_console():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def ok(msg):
    print("   [OK] %s" % msg, flush=True)


def warn(msg):
    print("   [!]  %s" % msg, flush=True)


def bad(msg):
    print("   [X]  %s" % msg, flush=True)


def note(msg):
    print("   ... %s" % msg, flush=True)


def head(msg):
    print("\n== %s ==" % msg, flush=True)


# ---------------------------------------------------------------------------
# Process helpers
# ---------------------------------------------------------------------------
def run(cmd, timeout=120):
    try:
        p = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace",
        )
        return p.returncode, p.stdout or "", p.stderr or ""
    except FileNotFoundError:
        return 127, "", "not found"
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"
    except Exception as exc:
        return 1, "", str(exc)


def sh(*args, timeout=60):
    return run([ADB] + list(args), timeout=timeout)


# ---------------------------------------------------------------------------
# Environment checks
# ---------------------------------------------------------------------------
def check_python():
    head("Python")
    ver = "%d.%d.%d" % sys.version_info[:3]
    if sys.version_info < (3, 9):
        bad("Python %s is too old (3.9+ required): %s" % (ver, sys.executable))
        return False
    ok("Python %s" % ver)
    if "WindowsApps" in sys.executable:
        warn("This looks like the Microsoft Store placeholder Python. "
             "frida may fail to install; use the official python.org build if it does.")
    return True


def frida_version():
    code, out, _ = run(
        [sys.executable, "-c", "import frida;print(frida.__version__)"],
        timeout=120,
    )
    if code == 0:
        return out.strip()
    return ""


def check_frida(fix):
    head("frida (desktop)")
    ver = frida_version()
    if ver:
        ok("frida %s" % ver)
        if not ver.startswith(REQUIRED_FRIDA):
            warn("Pinned version is %s, found %s. "
                 "Keep frida-server on the device on the exact same version."
                 % (REQUIRED_FRIDA, ver))
        return True
    bad("frida is not installed")
    if not fix:
        note("Run 01_Environment_Check.bat to install it automatically.")
        return False
    note("Installing frida==%s ..." % REQUIRED_FRIDA)
    code, out, err = run(
        [sys.executable, "-m", "pip", "install", "frida==%s" % REQUIRED_FRIDA, "-q"],
        timeout=900,
    )
    if code == 0 and frida_version():
        ok("frida installed: %s" % frida_version())
        return True
    bad("frida install failed")
    if err:
        note(err.strip().splitlines()[-1] if err.strip() else "")
    note("Manual command: %s -m pip install frida==%s" % (sys.executable, REQUIRED_FRIDA))
    return False


def find_adb():
    global ADB
    head("adb")
    found = ""
    which = shutil.which("adb")
    if which and Path(which).is_file():
        code, _, _ = run([which, "version"], timeout=20)
        if code == 0:
            found = which
    if not found:
        for cand in ADB_CANDIDATES:
            if not cand:
                continue
            p = Path(cand)
            if not p.is_file():
                continue
            code, _, _ = run([str(p), "version"], timeout=20)
            if code == 0:
                found = str(p)
                break
    if not found:
        bad("adb.exe not found")
        note("Install Android platform-tools or use the adb bundled with your emulator.")
        note("Expected locations include:")
        note("  %s" % (HERE / "platform-tools" / "adb.exe"))
        note(r"  C:\platform-tools\adb.exe")
        note("  %s" % os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"))
        note("MuMu / LDPlayer also ship an adb.exe you can point ADB_PATH to.")
        return ""
    ADB = found
    ok("adb: %s" % found)
    if "MuMu" in found or "Netease" in found:
        warn("Using the emulator-bundled adb. It usually works, but platform-tools is safer.")
    run([ADB, "start-server"], timeout=60)
    return found


def list_devices(connect_auto=True):
    if not ADB:
        return []
    if connect_auto:
        for port in EMU_PORTS:
            run([ADB, "connect", "127.0.0.1:%s" % port], timeout=8)
    code, out, _ = run([ADB, "devices"], timeout=20)
    if code != 0:
        return []
    devs = []
    for line in out.splitlines()[1:]:
        line = line.strip()
        if not line or "\t" not in line:
            continue
        serial, state = line.split("\t", 1)
        if state.strip() == "device":
            devs.append(serial.strip())
    return devs


def device_account(serial):
    """Read the Google account signed in on the device; return "" if unknown."""
    code, out, _ = run(
        [ADB, "-s", serial, "shell",
         "dumpsys account 2>/dev/null | grep -o 'Account {[^}]*}'"],
        timeout=25,
    )
    if code == 0 and out.strip():
        m = re.search(r"Account \{name=([^,]+), type=com\.google\}", out)
        if m:
            return m.group(1).strip()

    # Fallback: query the GMS account database.
    code, out, _ = run(
        [ADB, "-s", serial, "shell",
         "content query --uri content://com.google.android.gms.accounts/accounts "
         "2>/dev/null"],
        timeout=25,
    )
    if code == 0 and out.strip():
        m = re.search(r"name=([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+)", out)
        if m:
            return m.group(1).strip()
    return ""


def check_device(preferred=None):
    head("Emulator device")
    devs = list_devices()
    if not devs:
        bad("No online device detected")
        note("Start the emulator and enable 'ADB debugging / local connection' in its settings.")
        note("Auto-connect already tried ports: %s" % ", ".join(EMU_PORTS))
        return None

    ok("%d online device(s)" % len(devs))
    rows = []
    for d in devs:
        acct = device_account(d)
        code, boot, _ = run(
            [ADB, "-s", d, "shell", "getprop sys.boot_completed"], timeout=15,
        )
        booted = boot.strip() == "1"
        rows.append({"serial": d, "account": acct, "booted": booted})
        print(
            "     %-22s %s  %s" % (
                d,
                "boot completed" if booted else "still booting",
                acct or "no Google account",
            )
        )

    if preferred:
        chosen = [r for r in rows if r["serial"] == preferred]
        if not chosen:
            bad("Requested device %s is not online" % preferred)
            return None
        pick = chosen[0]
        if not pick["booted"]:
            bad("Requested device %s has not finished booting" % preferred)
            return None
        if not pick["account"]:
            bad("No Google account found on %s" % preferred)
            return None
    else:
        good = [r for r in rows if r["booted"] and r["account"]]
        if not good:
            bad("No Google account detected - the environment is not ready")
            note("Check these in order:")
            note("  1) Sign in to a Google account inside the emulator (Settings -> Accounts)")
            note("  2) Make sure Play Store and Google Play services are installed and open")
            note("  3) Make sure the emulator has internet (open www.google.com in the browser)")
            note("  4) Right after boot the account list may still be loading - wait 30s and retry")
            return None
        pick = good[0]

    ok("Account: %s" % pick["account"])
    return pick["serial"]


def check_root(serial):
    head("Root access")
    code, out, _ = sh("-s", serial, "shell", "id", timeout=20)
    out = (out or "").strip()
    if "uid=0" in out:
        ok("Already root")
        return True
    note("Requesting root ...")
    sh("-s", serial, "root", timeout=20)
    code, out, _ = sh("-s", serial, "shell", "id", timeout=20)
    if "uid=0" in (out or ""):
        ok("Already root")
        return True
    bad("No root access")
    note("Enable root in the emulator settings (MuMu: Settings -> Other -> Root permission).")
    return False


def check_packages(serial):
    head("Required apps")
    ok_all = True
    code, out, _ = sh("-s", serial, "shell", "pm list packages", timeout=40)
    pkgs = out or ""
    for label, pkg in (
        ("Play Store", "com.android.vending"),
        ("Google One", "com.google.android.apps.subscriptions.red"),
        ("Google Play services", "com.google.android.gms"),
    ):
        if pkg in pkgs:
            ok("%s installed" % label)
        else:
            bad("%s is missing (%s)" % (label, pkg))
            ok_all = False
    if not ok_all:
        note("Install Play Store + Google One in the emulator and sign in before retrying.")
    return ok_all


def check_module():
    head("Billing module")
    if MODULE_APK.is_file():
        ok("module_910.apk present (%.0f KB)" % (MODULE_APK.stat().st_size / 1024))
        return True
    bad("Missing lib\\modules\\module_910.apk")
    note("This file is required (Billing 9.1.0). Extract the whole folder, not just the scripts.")
    return False


def write_env_local():
    head("Environment record")
    p = HERE / "_env.local.bat"
    try:
        content = (
            "@echo off\r\n"
            "rem generated by pro_trials.py - do not edit\r\n"
            'set "ADB_PATH=%s"\r\n' % ADB
        )
        with open(p, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
        ok("Wrote %s" % p.name)
    except Exception as exc:
        warn("Could not write _env.local.bat: %s" % exc)


def env_check(fix, preferred_serial=None):
    print("=" * 64)
    print("  Pro trial stacking - environment check%s" % (" (auto repair)" if fix else ""))
    print("=" * 64)
    py_ok = check_python()
    fr_ok = check_frida(fix)
    adb_ok = find_adb()
    if not adb_ok:
        print("\n[X] Environment is incomplete. Fix the adb problem first.\n")
        return None
    serial = check_device(preferred_serial)
    if not serial:
        print("\n[X] Environment is incomplete. Sign in to Google inside the emulator.\n")
        return None
    root_ok = check_root(serial)
    pkg_ok = check_packages(serial)
    mod_ok = check_module()
    write_env_local()
    if not (py_ok and fr_ok and root_ok and pkg_ok and mod_ok):
        print("\n[X] Environment check failed. Follow the hints above and retry.\n")
        return None
    print("\n[OK] Environment check passed\n")
    return serial


# ---------------------------------------------------------------------------
# Period -> months
# ---------------------------------------------------------------------------
_PERIOD_RE = re.compile(r"P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)W)?(?:(\d+)D)?")


def period_to_months(period):
    if not period:
        return 0.0
    m = _PERIOD_RE.fullmatch(str(period).strip())
    if not m:
        return 0.0
    years = int(m.group(1) or 0)
    months = int(m.group(2) or 0)
    weeks = int(m.group(3) or 0)
    days = int(m.group(4) or 0)
    return years * 12 + months + weeks * 7 / 30.0 + days / 30.0


def months_label(m):
    if m <= 0:
        return "?"
    if abs(m - round(m)) < 0.01:
        n = int(round(m))
        if n % 12 == 0 and n >= 12:
            years = n // 12
            return "%d months (%d year%s)" % (n, years, "" if years == 1 else "s")
        return "%d months" % n
    return "%.1f months" % m


# ---------------------------------------------------------------------------
# Bridge library
# ---------------------------------------------------------------------------
def load_bridge(serial):
    for p in (str(LIB_DIR), str(HERE)):
        if os.path.isdir(p) and p not in sys.path:
            sys.path.insert(0, p)
    try:
        import multiline_ultra as M
    except Exception as exc:
        bad("Could not import the billing bridge: %s" % exc)
        note("Make sure the lib directory sits next to this script.")
        raise SystemExit(1)
    try:
        import plan_a_device as device
        device.SERIAL = serial
        device.pick_device = lambda: None
        device.ADB = ADB or device.find_adb()
    except Exception as exc:
        bad("Could not import the device module: %s" % exc)
        raise SystemExit(1)
    return M


# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------
def scan_trials(bridge, candidates):
    print("[1/3] Querying %d candidate SKUs ..." % len(candidates))
    try:
        offers = bridge.query(candidates)
    except Exception as exc:
        print("      [X] Query failed: %s" % exc)
        print("          Reason: network down / Play not ready / frida disconnected")
        return None
    print("      Returned %d offer(s)" % len(offers))

    trials, skipped = [], []
    seen = set()
    for row in offers:
        prod = row.get("product")
        token = row.get("token")
        if not prod or not token or prod in seen:
            continue
        phases = row.get("phases")
        if not isinstance(phases, list) or not phases:
            continue
        h = phases[0]
        try:
            micros = int(h.get("micros") or -1)
        except (TypeError, ValueError):
            continue
        if micros != 0:
            continue
        months = period_to_months(h.get("period"))
        if months <= 0:
            continue
        seen.add(prod)
        item = {
            "product": prod,
            "offerId": row.get("id") or "(base)",
            "token": token,
            "period": h.get("period"),
            "months": months,
        }
        if abs(months - EXCLUDED_MONTHS) < 0.01:
            skipped.append(item)
            continue
        trials.append(item)

    trials.sort(key=lambda x: x["months"])
    if skipped:
        print("      Removed %d offer(s) on the 15-month tier (checkout fails for it):" % len(skipped))
        for s in skipped:
            print("        - %s" % s["product"])
    return trials


def print_trials(trials):
    if not trials:
        print("      [X] No free trial offers available")
        return
    print("\n[2/3] Available free trials (sorted by duration, longest last):")
    print("      %-3s %-32s %-16s %s" % ("#", "SKU", "Offer", "Duration"))
    print("      " + "-" * 70)
    for i, t in enumerate(trials, 1):
        print("      %-3d %-32s %-16s %s"
              % (i, t["product"], t["offerId"], months_label(t["months"])))
    print("      " + "-" * 70)
    print("      %d offer(s); longest %s, shortest %s"
          % (len(trials), months_label(trials[-1]["months"]),
             months_label(trials[0]["months"])))
    print("      Entitlement lasts about %s (the longest offer, not a sum)"
          % months_label(trials[-1]["months"]))


def launch_stack(bridge, trials):
    if not trials:
        print("[X] No trial to open")
        return False
    items = [{"product": t["product"], "offerToken": t["token"], "keep": False}
             for t in trials]
    print("\n[3/3] Opening the checkout with %d trial(s) ..." % len(items))
    try:
        bridge.launch({
            "action": "launch",
            "stage": "stack-trials",
            "oldToken": "",
            "items": items,
            "expectedProducts": [t["product"] for t in trials],
        })
    except Exception as exc:
        print("      [X] Launch failed: %s" % exc)
        print("          Reason: network down / previous order still processing / Play cache issue")
        return False
    print("      [OK] Checkout opened")
    return True


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main():
    global ADB
    configure_console()
    ap = argparse.ArgumentParser(description="Google AI Pro free-trial stacking")
    ap.add_argument("--serial", default=None, help="target device serial")
    ap.add_argument("--scan", action="store_true", help="scan only, never open checkout")
    ap.add_argument("--env", action="store_true", help="environment check only")
    ap.add_argument("--fix", action="store_true", help="auto-install missing dependencies")
    ap.add_argument("--list-devices", action="store_true", help="list online devices")
    ap.add_argument("--skus", default=None, help="comma-separated SKU override")
    args = ap.parse_args()

    if args.list_devices:
        if not find_adb():
            return 1
        devs = list_devices()
        if not devs:
            print("No online device")
            return 1
        for d in devs:
            print("%-22s %s" % (d, device_account(d) or "no Google account"))
        return 0

    if args.serial:
        if not find_adb():
            return 1
        if args.env:
            return 0 if env_check(args.fix, args.serial) else 1
        check_python()
        if not frida_version():
            bad("frida is not installed")
            note("Run 01_Environment_Check.bat, or add --fix in env mode.")
            return 1
        if not check_module():
            return 1
        serial = args.serial
        if serial not in list_devices():
            bad("Device %s is not online" % serial)
            run([ADB, "connect", serial], timeout=10)
            if serial not in list_devices():
                return 1
        acct = device_account(serial)
        if not acct:
            bad("No Google account found on device %s" % serial)
            note("Make sure the emulator is signed in, Play Store + Google One are installed, "
                 "and the network works.")
            return 1
        ok("Device %s (%s)" % (serial, acct))
    else:
        serial = env_check(args.fix)
        if not serial:
            return 1
        if args.env:
            return 0

    candidates = CANDIDATE_SKUS
    if args.skus:
        candidates = [s.strip() for s in args.skus.split(",") if s.strip()]

    M = load_bridge(serial)
    try:
        with M.FridaBridge() as bridge:
            trials = scan_trials(bridge, candidates)
            if trials is None:
                return 1
            print_trials(trials)
            if args.scan:
                print("\n(--scan mode: checkout was not opened)")
                return 0
            if not trials:
                return 1
            if not launch_stack(bridge, trials):
                return 1
            print("""
---------------------------------------------------------------
Verify the checkout inside the emulator:

  - Title: "Google AI Pro (5 TB) + N more items"
  - Today's charge must be US$0.00
  - "and N more" is a collapsed group, not a missing item

When everything looks right:
  1. Tap [Subscribe]
  2. The final confirmation page appears (durations + "cancel before XX")
  3. Tap [Subscribe] again
  4. Wait for "processing" to finish - do not disconnect for ~15 seconds

WARNING: disconnecting during those 15 seconds voids the order.
---------------------------------------------------------------""")
            return 0
    except Exception as exc:
        print("\n[X] Runtime error: %s" % exc)
        print("    If this is a frida connection problem, reopen Google One and retry.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
