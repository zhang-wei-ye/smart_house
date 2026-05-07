"""
环境监测API路由

提供环境数据的查询和接收功能：
- GET /greenhouse/{id}/environment/current - 获取当前环境状态
- GET /greenhouse/{id}/environment/history - 获取历史环境数据
- POST /greenhouse/{id}/environment/data - 接收传感器数据

Requirements: 10.1, 13.2
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List

from models.schemas import SensorData
from api.access_control import resolve_greenhouse_id
from services.environment_service import environment_service
from utils.time_utils import format_local_datetime

router = APIRouter()


@router.get("/greenhouse/{greenhouse_id}/environment/current")
async def get_current_environment(
    greenhouse_id: str,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """获取大棚当前环境状态"""
    data = await environment_service.get_current_status(allowed_greenhouse_id)
    if not data:
        return {"greenhouse_id": allowed_greenhouse_id, "status": "no_data", "message": "暂无环境数据"}
    return {
        "greenhouse_id": allowed_greenhouse_id, "status": "ok",
        "data": {
            "temperature": data.temperature, "humidity": data.humidity,
            "light_intensity": data.light_intensity, "soil_moisture": data.soil_moisture,
            "co2_concentration": data.co2_concentration,
            "timestamp": format_local_datetime(data.timestamp)
        }
    }


@router.get("/greenhouse/{greenhouse_id}/environment/history")
async def get_environment_history(
    greenhouse_id: str,
    start_time: Optional[datetime] = Query(None, description="开始时间"),
    end_time: Optional[datetime] = Query(None, description="结束时间"),
    limit: Optional[int] = Query(1000, description="返回记录数量限制"),
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """获取大棚历史环境数据"""
    if end_time is None:
        end_time = datetime.now()
    if start_time is None:
        start_time = end_time - timedelta(hours=24)
    if start_time > end_time:
        raise HTTPException(status_code=400, detail="开始时间不能晚于结束时间")
    
    data_list = await environment_service.get_history_data(allowed_greenhouse_id, start_time, end_time, limit)
    return {
        "greenhouse_id": allowed_greenhouse_id, "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(), "count": len(data_list),
        "data": [{"temperature": d.temperature, "humidity": d.humidity,
                  "light_intensity": d.light_intensity, "soil_moisture": d.soil_moisture,
                  "co2_concentration": d.co2_concentration,
                  "timestamp": format_local_datetime(d.timestamp)} for d in data_list]
    }


@router.post("/greenhouse/{greenhouse_id}/environment/data")
async def receive_sensor_data(
    greenhouse_id: str,
    data: Dict[str, Any],
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """接收传感器数据"""
    try:
        sensor_data = SensorData(
            greenhouse_id=allowed_greenhouse_id,
            temperature=data.get("temperature", 0), humidity=data.get("humidity", 0),
            light_intensity=data.get("light_intensity", 0), soil_moisture=data.get("soil_moisture", 0),
            co2_concentration=data.get("co2_concentration", 0),
            timestamp=datetime.fromisoformat(data["timestamp"]) if data.get("timestamp") else datetime.now()
        )
        success = await environment_service.receive_sensor_data(sensor_data)
        if success:
            return {"status": "ok", "greenhouse_id": allowed_greenhouse_id, "message": "数据接收成功"}
        raise HTTPException(status_code=500, detail="数据存储失败")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"数据格式错误: {str(e)}")
