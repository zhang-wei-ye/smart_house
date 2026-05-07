from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
PID_FILE = ROOT_DIR / ".run" / "system_pids.json"


def _taskkill(pid: int) -> None:
    subprocess.run(
        ["taskkill", "/PID", str(pid), "/T", "/F"],
        capture_output=True,
        text=True,
        check=False,
    )


def _list_listening_pids(port: int) -> set[int]:
    """Return PIDs listening on given port."""
    result = subprocess.run(
        ["netstat", "-ano", "-p", "tcp"],
        capture_output=True,
        text=True,
        check=False,
    )
    pids: set[int] = set()
    marker = f":{port}"
    for line in result.stdout.splitlines():
        if "LISTENING" not in line or marker not in line:
            continue
        parts = line.split()
        if len(parts) < 5:
            continue
        pid_text = parts[-1].strip()
        if pid_text.isdigit():
            pids.add(int(pid_text))
    return pids


def _kill_port_listeners(port: int) -> bool:
    """Kill all LISTENING processes on port, with retries."""
    killed_any = False
    for _ in range(3):
        pids = _list_listening_pids(port)
        if not pids:
            break
        for pid in pids:
            _taskkill(pid)
            killed_any = True
        time.sleep(0.4)
    return killed_any


def main() -> int:
    print(f"[INFO] Project root: {ROOT_DIR}")
    killed_any = False

    if PID_FILE.exists():
        try:
            data = json.loads(PID_FILE.read_text(encoding="utf-8"))
            for _, pid in data.items():
                if isinstance(pid, int) and pid > 0:
                    _taskkill(pid)
                    killed_any = True
            PID_FILE.unlink(missing_ok=True)
            print("[INFO] Closed processes from PID file.")
        except Exception as exc:
            print(f"[WARN] Failed to parse PID file: {exc}")

    # Fallback cleanup: stop backend and frontend service ports.
    killed_8001 = _kill_port_listeners(8001)
    killed_3000 = _kill_port_listeners(3000)
    if killed_8001 or killed_3000:
        killed_any = True
    print("[INFO] Ensured backend(8001) and frontend(3000) listeners are stopped.")

    if killed_any:
        print("[DONE] System stopped.")
    else:
        print("[DONE] No recorded processes found; fallback cleanup applied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

