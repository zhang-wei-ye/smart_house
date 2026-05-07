"""
设备控制API路由

提供设备状态查询和控制功能：
- GET /greenhouse/{id}/devices/status - 获取设备状态
- POST /greenhouse/{id}/devices/control - 控制设备
- GET /greenhouse/{id}/devices/logs - 获取控制日志

Requirements: 11.1, 11.3
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, List, Optional

from models.schemas import DeviceCommand, DeviceType
from api.access_control import resolve_greenhouse_id
from services.smart_controller_service import smart_controller_service

router = APIRouter()


@router.get("/greenhouse/{greenhouse_id}/devices/status")
async def get_devices_status(
    greenhouse_id: str,
    device_type: Optional[str] = None,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """获取大棚设备状态"""
    dt = DeviceType(device_type) if device_type else None
    statuses = await smart_controller_service.get_device_status(allowed_greenhouse_id, dt)
    return {
        "greenhouse_id": allowed_greenhouse_id,
        "devices": [{"device_type": s.device_type.value, "status": s.status,
                     "last_updated": s.last_updated.isoformat() if s.last_updated else None} for s in statuses]
    }


@router.post("/greenhouse/{greenhouse_id}/devices/control")
async def control_device(
    greenhouse_id: str,
    command: Dict[str, Any],
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """控制设备"""
    try:
        device_type = DeviceType(command.get("device_type"))
        action = command.get("action", "on")
        value = command.get("value")
        
        cmd = DeviceCommand(greenhouse_id=allowed_greenhouse_id, device_type=device_type, action=action, value=value)
        success = await smart_controller_service.execute_command(cmd, trigger_type="manual")
        
        if success:
            return {"status": "ok", "message": f"设备 {device_type.value} {action} 成功"}
        raise HTTPException(status_code=500, detail="设备控制失败")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"无效的设备类型: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"设备控制失败: {str(e)}")


@router.get("/greenhouse/{greenhouse_id}/devices/logs")
async def get_control_logs(
    greenhouse_id: str,
    limit: int = 100,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """获取设备控制日志"""
    logs = await smart_controller_service.get_control_logs(allowed_greenhouse_id, limit)
    return {"greenhouse_id": allowed_greenhouse_id, "count": len(logs), "logs": logs}
