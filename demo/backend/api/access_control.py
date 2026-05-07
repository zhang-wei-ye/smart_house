"""
访问控制依赖
"""
from typing import Any, Dict

from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.database import GreenhouseModel
from services.auth_session import get_session
from utils.database import get_db


def get_current_user(x_auth_token: str = Header(default="", alias="X-Auth-Token")) -> Dict[str, Any]:
    if not x_auth_token:
        raise HTTPException(status_code=401, detail="未登录")
    session = get_session(x_auth_token)
    if not session:
        raise HTTPException(status_code=401, detail="登录已失效")
    return session


def resolve_greenhouse_id(
    greenhouse_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
    x_selected_greenhouse_id: str = Header(default="", alias="X-Selected-Greenhouse-Id"),
    db: Session = Depends(get_db)
) -> str:
    role = current_user.get("role")
    user_greenhouse_id = current_user.get("greenhouse_id")

    if role == "super_admin":
        target_greenhouse_id = x_selected_greenhouse_id or greenhouse_id
        ensure_greenhouse_exists(target_greenhouse_id, db)
        return target_greenhouse_id

    if not user_greenhouse_id:
        raise HTTPException(status_code=403, detail="当前账号未绑定大棚")

    if greenhouse_id != user_greenhouse_id:
        raise HTTPException(status_code=403, detail="无权访问该大棚")

    ensure_greenhouse_exists(user_greenhouse_id, db)
    return user_greenhouse_id


def ensure_greenhouse_exists(greenhouse_id: str, db: Session) -> None:
    row = db.execute(
        select(GreenhouseModel).where(GreenhouseModel.id == greenhouse_id)
    ).scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=400, detail="大棚不存在")
