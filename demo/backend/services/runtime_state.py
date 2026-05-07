"""
运行时状态
"""
from threading import Lock


_active_greenhouse_id = ""
_lock = Lock()


def set_active_greenhouse_id(greenhouse_id: str) -> None:
    global _active_greenhouse_id
    with _lock:
        _active_greenhouse_id = greenhouse_id


def get_active_greenhouse_id(default: str = "") -> str:
    with _lock:
        return _active_greenhouse_id or default
