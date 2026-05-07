"""
用户认证API路由
"""
from base64 import b64decode, b64encode
from hashlib import pbkdf2_hmac
from hmac import compare_digest
from os import urandom
from typing import Any, Dict
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.database import GreenhouseModel, UserModel
from api.access_control import get_current_user
from services.auth_session import get_session, set_session
from services.runtime_state import set_active_greenhouse_id
from utils.database import get_db

router = APIRouter()


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)
    greenhouse_id: str = Field(..., min_length=1, max_length=36)


class CreateGreenhouseRequest(BaseModel):
    id: str = Field(..., min_length=1, max_length=36)
    name: str = Field(..., min_length=1, max_length=100)
    location: str = Field(..., min_length=1, max_length=200)
    crop_type: str = Field(..., min_length=1, max_length=50)
    growth_stage: str = Field(..., min_length=1, max_length=50)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=128)


class ActiveGreenhouseRequest(BaseModel):
    greenhouse_id: str = Field(..., min_length=1, max_length=36)


def _hash_password(password: str) -> str:
    salt = urandom(16)
    digest = pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
    return f"{b64encode(salt).decode()}:{b64encode(digest).decode()}"


def _verify_password(password: str, password_hash: str) -> bool:
    try:
        salt_b64, digest_b64 = password_hash.split(":")
        salt = b64decode(salt_b64.encode())
        expected = b64decode(digest_b64.encode())
    except Exception:
        return False

    current = pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
    return compare_digest(current, expected)


@router.get("/auth/greenhouses")
def get_greenhouses(db: Session = Depends(get_db)) -> Dict[str, Any]:
    rows = db.execute(select(GreenhouseModel)).scalars().all()
    return {
        "status": "ok",
        "data": [{"id": row.id, "name": row.name} for row in rows]
    }


@router.post("/auth/greenhouses")
def create_greenhouse(
    data: CreateGreenhouseRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    if current_user.get("role") != "super_admin":
        raise HTTPException(status_code=403, detail="仅超级管理员可创建大棚")

    exists = db.execute(select(GreenhouseModel).where(GreenhouseModel.id == data.id)).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="大棚ID已存在")

    greenhouse = GreenhouseModel(
        id=data.id,
        name=data.name,
        location=data.location,
        crop_type=data.crop_type,
        growth_stage=data.growth_stage
    )
    db.add(greenhouse)
    db.commit()
    return {"status": "ok", "message": "大棚创建成功"}


@router.post("/auth/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)) -> Dict[str, Any]:
    exists = db.execute(select(UserModel).where(UserModel.username == data.username)).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=400, detail="账号已存在")

    greenhouse = db.execute(
        select(GreenhouseModel).where(GreenhouseModel.id == data.greenhouse_id)
    ).scalar_one_or_none()
    if not greenhouse:
        raise HTTPException(status_code=400, detail="所选大棚不存在")

    occupied_admin = db.execute(
        select(UserModel).where(
            UserModel.greenhouse_id == data.greenhouse_id,
            UserModel.role == "greenhouse_admin"
        )
    ).scalar_one_or_none()
    if occupied_admin:
        raise HTTPException(status_code=400, detail="该大棚已绑定管理员账号")

    user = UserModel(
        username=data.username,
        password_hash=_hash_password(data.password),
        role="greenhouse_admin",
        greenhouse_id=data.greenhouse_id
    )
    db.add(user)
    db.commit()

    return {"status": "ok", "message": "注册成功"}


@router.post("/auth/login")
def login(data: LoginRequest, db: Session = Depends(get_db)) -> Dict[str, Any]:
    user = db.execute(select(UserModel).where(UserModel.username == data.username)).scalar_one_or_none()
    if (not user) or (not _verify_password(data.password, user.password_hash)):
        raise HTTPException(status_code=401, detail="密码输入错误")

    token = str(uuid4())
    active_greenhouse_id = user.greenhouse_id
    if user.role == "super_admin" and not active_greenhouse_id:
        first_greenhouse = db.execute(
            select(GreenhouseModel).order_by(GreenhouseModel.id.asc())
        ).scalars().first()
        active_greenhouse_id = first_greenhouse.id if first_greenhouse else ""

    set_session(token, {
        "username": user.username,
        "role": user.role,
        "greenhouse_id": user.greenhouse_id,
        "active_greenhouse_id": active_greenhouse_id
    })
    if active_greenhouse_id:
        set_active_greenhouse_id(active_greenhouse_id)

    return {
        "status": "ok",
        "token": token,
        "user": {
            "username": user.username,
            "role": user.role,
            "greenhouse_id": user.greenhouse_id,
            "active_greenhouse_id": active_greenhouse_id
        }
    }


@router.post("/auth/active-greenhouse")
def set_active_greenhouse(
    data: ActiveGreenhouseRequest,
    x_auth_token: str = Header(default="", alias="X-Auth-Token"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    if not x_auth_token:
        raise HTTPException(status_code=401, detail="未登录")
    session = get_session(x_auth_token)
    if not session:
        raise HTTPException(status_code=401, detail="登录已失效")

    greenhouse = db.execute(
        select(GreenhouseModel).where(GreenhouseModel.id == data.greenhouse_id)
    ).scalar_one_or_none()
    if not greenhouse:
        raise HTTPException(status_code=400, detail="大棚不存在")

    if session.get("role") != "super_admin":
        if session.get("greenhouse_id") != data.greenhouse_id:
            raise HTTPException(status_code=403, detail="无权切换该大棚")

    session["active_greenhouse_id"] = data.greenhouse_id
    set_session(x_auth_token, session)
    set_active_greenhouse_id(data.greenhouse_id)
    return {"status": "ok", "greenhouse_id": data.greenhouse_id}
