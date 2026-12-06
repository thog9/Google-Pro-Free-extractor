#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local web dashboard for the Google AI Pro free-tier toolkit.

Run:
    python dashboard.py
    python dashboard.py --port 8787 --no-browser

The server binds to 127.0.0.1 only and exposes:
    GET  /                     -> ui/index.html
    GET  /api/state            -> quick environment snapshot (JSON)
    GET  /api/log?since=N      -> new console lines since index N (JSON)
    POST /api/run?action=...   -> start env | install | scan | start
    POST /api/stop             -> stop the running job
    POST /api/open-folder      -> open the toolkit folder
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

BASE = Path(__file__).resolve().parent
UI_DIR = BASE / "ui"
MODULE_APK = BASE / "lib" / "modules" / "module_910.apk"
HOST = "127.0.0.1"
DEFAULT_PORT = 8787

ACTIONS = {
    "env": [sys.executable, "pro_trials.py", "--env", "--fix"],
    "install": [sys.executable, "setup_env.py"],
    "scan": [sys.executable, "pro_trials.py", "--scan"],
    "start": [sys.executable, "pro_trials.py"],
}

ADB_CANDIDATES = [
    os.environ.get("ADB_PATH", ""),
    str(BASE / "platform-tools" / "adb.exe"),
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

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

STATE = {
    "python": "%d.%d.%d" % sys.version_info[:3],
    "frida": "",
    "adb": "",
    "devices": [],
    "account": "",
    "module": MODULE_APK.is_file(),
    "moduleSize": MODULE_APK.stat().st_size if MODULE_APK.is_file() else 0,
    "running": False,
    "action": "",
    "cwd": str(BASE),
}
STATE_LOCK = threading.Lock()
JOB = {"proc": None, "action": "", "lines": [], "code": None, "started": 0.0}
JOB_LOCK = threading.Lock()
_CACHE = {"frida": None, "at": 0.0}


# --------------------------------------------------------------------------- helpers

def find_adb():
    which = shutil.which("adb")
    if which and Path(which).is_file():
        return which
    for candidate in ADB_CANDIDATES:
        if candidate and Path(candidate).is_file():
            return candidate
    return ""


def frida_version():
    try:
        result = subprocess.run(
            [sys.executable, "-c", "import frida;print(frida.__version__)"],
            capture_output=True, text=True, timeout=15,
            encoding="utf-8", errors="replace",
            creationflags=CREATE_NO_WINDOW,
        )
        if result.returncode == 0:
            lines = result.stdout.strip().splitlines()
            return lines[-1] if lines else ""
    except Exception:
        pass
    return ""


def cached_frida():
    now = time.time()
    if _CACHE["frida"] is None or now - _CACHE["at"] > 60:
        _CACHE["frida"] = frida_version()
        _CACHE["at"] = now
    return _CACHE["frida"]


def adb_devices(adb):
    if not adb:
        return []
    try:
        result = subprocess.run(
            [adb, "devices"], capture_output=True, text=True, timeout=8,
            encoding="utf-8", errors="replace", creationflags=CREATE_NO_WINDOW,
        )
    except Exception:
        return []
    devices = []
    for line in (result.stdout or "").splitlines()[1:]:
        if "\tdevice" in line:
            devices.append(line.split("\t")[0].strip())
    return devices


def device_account(adb, serial):
    if not adb or not serial:
        return ""
    try:
        result = subprocess.run(
            [adb, "-s", serial, "shell",
             "dumpsys account 2>/dev/null | grep -o 'Account {[^}]*}'"],
            capture_output=True, text=True, timeout=8,
            encoding="utf-8", errors="replace", creationflags=CREATE_NO_WINDOW,
        )
        match = re.search(
            r"Account \{name=([^,]+), type=com\.google\}", result.stdout or "",
        )
        if match:
            return match.group(1).strip()
    except Exception:
        pass
    return ""


def collect_state():
    adb = find_adb()
    devices = adb_devices(adb)
    account = device_account(adb, devices[0]) if devices else ""
    module = MODULE_APK.is_file()
    with JOB_LOCK:
        proc = JOB["proc"]
        running = proc is not None and proc.poll() is None
        action = JOB["action"] if running else ""
    return {
        "python": "%d.%d.%d" % sys.version_info[:3],
        "frida": cached_frida(),
        "adb": adb,
        "devices": devices,
        "account": account,
        "module": module,
        "moduleSize": MODULE_APK.stat().st_size if module else 0,
        "running": running,
        "action": action,
        "cwd": str(BASE),
    }


def state_loop():
    while True:
        try:
            snapshot = collect_state()
            with STATE_LOCK:
                STATE.clear()
                STATE.update(snapshot)
        except Exception:
            pass
        time.sleep(12)


# --------------------------------------------------------------------------- jobs

def pump(proc):
    try:
        for line in proc.stdout:
            with JOB_LOCK:
                JOB["lines"].append(line.rstrip("\r\n"))
    except Exception:
        pass
    finally:
        try:
            proc.wait()
        except Exception:
            pass
        with JOB_LOCK:
            JOB["code"] = proc.returncode


def start_job(action):
    command = ACTIONS.get(action)
    if not command:
        return "unknown action"
    with JOB_LOCK:
        proc = JOB["proc"]
        if proc is not None and proc.poll() is None:
            return "busy"
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        try:
            proc = subprocess.Popen(
                command,
                cwd=str(BASE),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=CREATE_NO_WINDOW,
            )
        except Exception as exc:
            return "could not start: %s" % exc
        JOB.update({
            "proc": proc,
            "action": action,
            "lines": [],
            "code": None,
            "started": time.time(),
        })
    threading.Thread(target=pump, args=(proc,), daemon=True).start()
    return ""


def stop_job():
    with JOB_LOCK:
        proc = JOB["proc"]
    if proc is None or proc.poll() is not None:
        return False
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW,
            )
        else:
            proc.terminate()
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
    return True


def open_folder():
    try:
        if os.name == "nt":
            os.startfile(str(BASE))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(BASE)])
        else:
            subprocess.Popen(["xdg-open", str(BASE)])
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------- HTTP

class Handler(BaseHTTPRequestHandler):
    server_version = "FreeTierDashboard/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass

    def send_json(self, payload, status=200):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def serve_static(self, path):
        if path in ("", "/"):
            path = "/index.html"
        relative = unquote(path.lstrip("/"))
        target = (UI_DIR / relative).resolve()
        try:
            target.relative_to(UI_DIR.resolve())
        except ValueError:
            self.send_error(403)
            return
        if not target.is_file():
            self.send_error(404)
            return
        content_type = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".svg": "image/svg+xml",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".ico": "image/x-icon",
        }.get(target.suffix.lower(), "application/octet-stream")
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/state":
            with STATE_LOCK:
                snapshot = dict(STATE)
            with JOB_LOCK:
                proc = JOB["proc"]
                snapshot["running"] = proc is not None and proc.poll() is None
                snapshot["action"] = JOB["action"] if snapshot["running"] else ""
            self.send_json(snapshot)
            return
        if parsed.path == "/api/log":
            query = parse_qs(parsed.query)
            try:
                since = int(query.get("since", ["0"])[0])
            except ValueError:
                since = 0
            with JOB_LOCK:
                lines = JOB["lines"][since:]
                next_index = len(JOB["lines"])
                proc = JOB["proc"]
                running = proc is not None and proc.poll() is None
                code = JOB["code"]
                if not running and code is None and proc is not None:
                    code = proc.returncode
                payload = {
                    "lines": lines,
                    "next": next_index,
                    "running": running,
                    "code": code,
                    "action": JOB["action"],
                }
            self.send_json(payload)
            return
        if parsed.path == "/api/run":
            self.send_json({"ok": False, "error": "use POST"}, 405)
            return
        self.serve_static(parsed.path)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/run":
            action = parse_qs(parsed.query).get("action", [""])[0]
            error = start_job(action)
            if error:
                status = 409 if error == "busy" else 400
                self.send_json({"ok": False, "error": error}, status)
            else:
                self.send_json({"ok": True, "action": action})
            return
        if parsed.path == "/api/stop":
            self.send_json({"ok": stop_job()})
            return
        if parsed.path == "/api/open-folder":
            self.send_json({"ok": open_folder()})
            return
        self.send_json({"ok": False, "error": "not found"}, 404)


# --------------------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description="Google AI Pro free-tier dashboard")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    if not UI_DIR.is_dir():
        print("[X] UI directory not found: %s" % UI_DIR)
        return 1

    threading.Thread(target=state_loop, daemon=True).start()

    server = None
    for port in range(args.port, args.port + 10):
        try:
            server = ThreadingHTTPServer((HOST, port), Handler)
            break
        except OSError:
            continue
    if server is None:
        print("[X] No free port between %d and %d" % (args.port, args.port + 9))
        return 1

    url = "http://%s:%d/" % (HOST, server.server_address[1])
    print("=" * 60)
    print("  Google AI Pro Free Tier - dashboard")
    print("  %s" % url)
    print("  Press Ctrl+C to stop.")
    print("=" * 60)

    if not args.no_browser:
        threading.Timer(0.7, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
