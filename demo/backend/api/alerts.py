"""
告警管理API路由

提供告警查询和管理功能：
- GET /greenhouse/{id}/alerts - 获取告警列表
- PUT /alerts/{alert_id}/read - 标记告警已读
- GET /greenhouse/{id}/alerts/unread-count - 获取未读告警数量

Requirements: 12.5
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Dict, Any, Optional

from api.access_control import get_current_user, resolve_greenhouse_id
from services.alert_service import alert_service
from utils.time_utils import format_local_datetime

router = APIRouter()


@router.get("/greenhouse/{greenhouse_id}/alerts")
async def get_alerts(
    greenhouse_id: str,
    limit: int = Query(100, description="返回记录数量限制"),
    include_read: bool = Query(True, description="是否包含已读告警"),
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """获取大棚告警列表"""
    alerts = await alert_service.get_alert_history(allowed_greenhouse_id, limit, include_read)
    return {
        "greenhouse_id": allowed_greenhouse_id, "count": len(alerts),
        "alerts": [{"alert_id": a.alert_id, "alert_type": a.alert_type.value,
                    "alert_level": a.alert_level.value, "title": a.title, "message": a.message,
                    "timestamp": format_local_datetime(a.timestamp),
                    "is_read": a.is_read} for a in alerts]
    }


@router.put("/alerts/{alert_id}/read")
async def mark_alert_read(
    alert_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """标记告警为已读"""
    alert = await alert_service.get_alert_by_id(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="告警不存在")

    if current_user.get("role") != "super_admin":
        if alert.greenhouse_id != current_user.get("greenhouse_id"):
            raise HTTPException(status_code=403, detail="无权操作该告警")

    success = await alert_service.mark_as_read(alert_id)
    if success:
        return {"status": "ok", "message": "告警已标记为已读"}
    raise HTTPException(status_code=404, detail="告警不存在")


@router.get("/greenhouse/{greenhouse_id}/alerts/unread-count")
async def get_unread_count(
    greenhouse_id: str,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """获取未读告警数量"""
    count = await alert_service.get_unread_count(allowed_greenhouse_id)
    return {"greenhouse_id": allowed_greenhouse_id, "unread_count": count}
