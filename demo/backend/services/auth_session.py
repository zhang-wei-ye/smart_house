"""
认证会话管理
"""
from typing import Any, Dict, Optional


_sessions: Dict[str, Dict[str, Any]] = {}


def set_session(token: str, payload: Dict[str, Any]) -> None:
    _sessions[token] = payload


def get_session(token: str) -> Optional[Dict[str, Any]]:
    return _sessions.get(token)


def remove_session(token: str) -> None:
    _sessions.pop(token, None)
