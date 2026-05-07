from __future__ import annotations

import json
import os
import subprocess
import time
import webbrowser
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"
PYTHON_EXE = Path(r"F:\anaconda1\python.exe")
BACKEND_PORT = 8001
FRONTEND_PORT = 3000
FRONTEND_URL = "http://localhost:3000"
BACKEND_HEALTH_URL = f"http://127.0.0.1:{BACKEND_PORT}/health"
PID_FILE = ROOT_DIR / ".run" / "system_pids.json"


def _check_paths() -> None:
    if not PYTHON_EXE.exists():
        raise FileNotFoundError(f"Python not found: {PYTHON_EXE}")
    if not (BACKEND_DIR / "main.py").exists():
        raise FileNotFoundError(f"Backend entry not found: {BACKEND_DIR / 'main.py'}")
    if not (FRONTEND_DIR / "package.json").exists():
        raise FileNotFoundError(f"Frontend package.json not found: {FRONTEND_DIR / 'package.json'}")


def _spawn_in_new_console(command: str, cwd: Path, env: dict[str, str] | None = None) -> subprocess.Popen:
    kwargs = {
        "cwd": str(cwd),
        "shell": True,
        "env": env,
    }
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_CONSOLE
    return subprocess.Popen(command, **kwargs)


def _is_http_ok(url: str, timeout: float = 1.5) -> bool:
    try:
        with urlopen(url, timeout=timeout) as resp:
            return 200 <= resp.status < 400
    except (URLError, TimeoutError, OSError):
        return False


def _wait_http_ok(url: str, name: str, timeout_sec: int) -> bool:
    start = time.time()
    while time.time() - start < timeout_sec:
        if _is_http_ok(url):
            print(f"[OK] {name} is ready: {url}")
            return True
        time.sleep(1)
    print(f"[ERROR] {name} not ready within {timeout_sec}s: {url}")
    return False


def _save_started_pids(pids: dict[str, int]) -> None:
    PID_FILE.parent.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(json.dumps(pids, ensure_ascii=False, indent=2), encoding="utf-8")


def _kill_port_listener(port: int) -> None:
    """Kill existing listener on the specified port (Windows)."""
    if os.name != "nt":
        return
    cmd = f'for /f "tokens=5" %a in (\'netstat -ano ^| findstr :{port} ^| findstr LISTENING\') do taskkill /F /PID %a'
    subprocess.run(["cmd", "/c", cmd], capture_output=True, text=True, check=False)


def main() -> int:
    print(f"[INFO] Project root: {ROOT_DIR}")
    _check_paths()

    backend_env = os.environ.copy()
    backend_env["PYTHONPATH"] = ""

    backend_cmd = (
        f'"{PYTHON_EXE}" -m uvicorn --app-dir "{BACKEND_DIR}" '
        f"main:app --host 0.0.0.0 --port {BACKEND_PORT} --reload"
    )
    frontend_cmd = "npm run dev"

    started_pids: dict[str, int] = {}

    # Always restart both services to avoid reusing stale dev processes.
    print(f"[INFO] Cleaning existing listeners on ports {BACKEND_PORT} and {FRONTEND_PORT}...")
    _kill_port_listener(BACKEND_PORT)
    _kill_port_listener(FRONTEND_PORT)
    time.sleep(1)

    print(f"[INFO] Starting backend on port {BACKEND_PORT}...")
    backend_proc = _spawn_in_new_console(backend_cmd, BACKEND_DIR, env=backend_env)
    started_pids["backend_console_pid"] = backend_proc.pid

    print("[INFO] Starting frontend...")
    frontend_proc = _spawn_in_new_console(frontend_cmd, FRONTEND_DIR)
    started_pids["frontend_console_pid"] = frontend_proc.pid

    if started_pids:
        _save_started_pids(started_pids)
        print(f"[INFO] Saved PIDs to: {PID_FILE}")

    backend_ok = _wait_http_ok(BACKEND_HEALTH_URL, "Backend", timeout_sec=45)
    frontend_ok = _wait_http_ok(FRONTEND_URL, "Frontend", timeout_sec=60)

    if backend_ok and frontend_ok:
        print("[INFO] Opening browser...")
        webbrowser.open(FRONTEND_URL)
    else:
        print("[WARN] Startup incomplete. Please check opened terminal windows for errors.")

    print("[DONE] Startup flow finished.")
    print("[TIP] Run stop_system.py to close started consoles.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"[ERROR] {exc}")
        raise SystemExit(1)

