"""
阈值配置API路由
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.schemas import ThresholdConfig
from models.database import GreenhouseModel, ThresholdConfigModel
from api.access_control import get_current_user, resolve_greenhouse_id
from services.smart_controller_service import smart_controller_service
from utils.database import get_db

router = APIRouter()


def _ensure_super_admin(user: Dict[str, Any]) -> None:
    if user.get("role") != "super_admin":
        raise HTTPException(status_code=403, detail="仅超级管理员可执行该操作")


class ThresholdUpdateRequest(BaseModel):
    """阈值更新请求"""
    temp_min: float = Field(default=20)
    temp_max: float = Field(default=30)
    humidity_min: float = Field(default=50)
    humidity_max: float = Field(default=80)
    light_min: int = Field(default=20000)
    light_max: int = Field(default=50000)
    soil_moisture_min: float = Field(default=50)
    soil_moisture_max: float = Field(default=80)
    co2_min: int = Field(default=400)
    co2_max: int = Field(default=1200)


@router.get("/threshold/crops")
async def get_all_crops(
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """获取所有支持的作物类型"""
    _ensure_super_admin(current_user)
    crops = await smart_controller_service.get_all_crops()
    return {"crops": crops}


@router.get("/threshold/{crop_type}/{growth_stage}")
async def get_threshold_config(
    crop_type: str,
    growth_stage: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """获取指定作物和生长阶段的阈值配置"""
    _ensure_super_admin(current_user)
    config = await smart_controller_service.get_threshold_config(crop_type, growth_stage)
    if not config:
        raise HTTPException(status_code=404, detail=f"未找到 {crop_type}/{growth_stage} 的阈值配置")
    return {
        "crop_type": config.crop_type, "growth_stage": config.growth_stage,
        "thresholds": {
            "temperature": {"min": config.temp_min, "max": config.temp_max},
            "humidity": {"min": config.humidity_min, "max": config.humidity_max},
            "light_intensity": {"min": config.light_min, "max": config.light_max},
            "soil_moisture": {"min": config.soil_moisture_min, "max": config.soil_moisture_max},
            "co2_concentration": {"min": config.co2_min, "max": config.co2_max}
        }
    }


@router.put("/threshold/{crop_type}/{growth_stage}")
async def update_threshold_config(
    crop_type: str, 
    growth_stage: str, 
    request: ThresholdUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """更新阈值配置"""
    _ensure_super_admin(current_user)
    try:
        threshold_config = ThresholdConfig(
            crop_type=crop_type, 
            growth_stage=growth_stage,
            temp_min=request.temp_min, 
            temp_max=request.temp_max,
            humidity_min=request.humidity_min, 
            humidity_max=request.humidity_max,
            light_min=request.light_min, 
            light_max=request.light_max,
            soil_moisture_min=request.soil_moisture_min, 
            soil_moisture_max=request.soil_moisture_max,
            co2_min=request.co2_min, 
            co2_max=request.co2_max
        )
        success = await smart_controller_service.update_threshold_config(threshold_config)
        if success:
            return {"status": "ok", "message": "阈值配置更新成功"}
        raise HTTPException(status_code=500, detail="阈值配置更新失败")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"配置格式错误: {str(e)}")


@router.get("/greenhouse/{greenhouse_id}/threshold/current")
async def get_current_threshold_config(
    greenhouse_id: str,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """获取当前大棚生效的阈值配置"""
    greenhouse = db.execute(
        select(GreenhouseModel).where(GreenhouseModel.id == allowed_greenhouse_id)
    ).scalar_one_or_none()
    if not greenhouse:
        raise HTTPException(status_code=404, detail="未找到大棚信息")

    registered_crop_type = greenhouse.crop_type or ""
    registered_growth_stage = greenhouse.growth_stage or ""

    config = await smart_controller_service.get_threshold_for_greenhouse(allowed_greenhouse_id)
    if not config:
        raise HTTPException(status_code=404, detail="未找到可用阈值配置")

    crop_stages_map = {
        item["crop_type"]: item["growth_stages"]
        for item in await smart_controller_service.get_all_crops()
    }
    available_stages = crop_stages_map.get(registered_crop_type, [])

    return {
        "greenhouse_id": allowed_greenhouse_id,
        "crop_type": registered_crop_type or config.crop_type,
        "growth_stage": registered_growth_stage or config.growth_stage,
        "registered_crop_type": registered_crop_type,
        "registered_growth_stage": registered_growth_stage,
        "effective_crop_type": config.crop_type,
        "effective_growth_stage": config.growth_stage,
        "available_stages": available_stages,
        "thresholds": {
            "temperature": {"min": config.temp_min, "max": config.temp_max},
            "humidity": {"min": config.humidity_min, "max": config.humidity_max},
            "light_intensity": {"min": config.light_min, "max": config.light_max},
            "soil_moisture": {"min": config.soil_moisture_min, "max": config.soil_moisture_max},
            "co2_concentration": {"min": config.co2_min, "max": config.co2_max}
        }
    }


@router.get("/greenhouse/{greenhouse_id}/threshold/{growth_stage}")
async def get_greenhouse_threshold_by_stage(
    greenhouse_id: str,
    growth_stage: str,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """按大棚和生长阶段获取阈值（作物类型由大棚绑定信息决定）"""
    greenhouse = db.execute(
        select(GreenhouseModel).where(GreenhouseModel.id == allowed_greenhouse_id)
    ).scalar_one_or_none()
    if not greenhouse or not greenhouse.crop_type:
        raise HTTPException(status_code=404, detail="未找到大棚作物信息")

    config = await smart_controller_service.get_threshold_config(greenhouse.crop_type, growth_stage)
    if not config:
        raise HTTPException(status_code=404, detail=f"未找到阶段 {growth_stage} 的阈值配置")

    return {
        "greenhouse_id": allowed_greenhouse_id,
        "crop_type": greenhouse.crop_type,
        "growth_stage": growth_stage,
        "thresholds": {
            "temperature": {"min": config.temp_min, "max": config.temp_max},
            "humidity": {"min": config.humidity_min, "max": config.humidity_max},
            "light_intensity": {"min": config.light_min, "max": config.light_max},
            "soil_moisture": {"min": config.soil_moisture_min, "max": config.soil_moisture_max},
            "co2_concentration": {"min": config.co2_min, "max": config.co2_max}
        }
    }


@router.put("/greenhouse/{greenhouse_id}/threshold/{growth_stage}")
async def update_greenhouse_threshold_by_stage(
    greenhouse_id: str,
    growth_stage: str,
    request: ThresholdUpdateRequest,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """按大棚和生长阶段更新阈值（强制使用大棚绑定作物）"""
    greenhouse = db.execute(
        select(GreenhouseModel).where(GreenhouseModel.id == allowed_greenhouse_id)
    ).scalar_one_or_none()
    if not greenhouse or not greenhouse.crop_type:
        raise HTTPException(status_code=404, detail="未找到大棚作物信息")

    # 优先使用已配置/预设的阶段列表；若为自定义作物且无预设，允许按当前请求阶段保存
    crops = await smart_controller_service.get_all_crops()
    crop_stages_map = {item["crop_type"]: item["growth_stages"] for item in crops}
    allowed_stages = set(crop_stages_map.get(greenhouse.crop_type, []))

    existing_stage_rows = db.execute(
        select(ThresholdConfigModel.growth_stage).where(
            ThresholdConfigModel.crop_type == greenhouse.crop_type
        )
    ).scalars().all()
    allowed_stages.update(existing_stage_rows)

    if allowed_stages and growth_stage not in allowed_stages:
        raise HTTPException(status_code=400, detail="该大棚作物不支持此生长阶段")

    threshold_config = ThresholdConfig(
        crop_type=greenhouse.crop_type,
        growth_stage=growth_stage,
        temp_min=request.temp_min,
        temp_max=request.temp_max,
        humidity_min=request.humidity_min,
        humidity_max=request.humidity_max,
        light_min=request.light_min,
        light_max=request.light_max,
        soil_moisture_min=request.soil_moisture_min,
        soil_moisture_max=request.soil_moisture_max,
        co2_min=request.co2_min,
        co2_max=request.co2_max
    )
    success = await smart_controller_service.update_threshold_config(threshold_config)
    if not success:
        raise HTTPException(status_code=500, detail="阈值配置更新失败")

    # 将当前大棚生长周期同步为本次保存的周期，确保实时监控读取到最新生效阈值
    if greenhouse.growth_stage != growth_stage:
        greenhouse.growth_stage = growth_stage
        db.commit()

    return {
        "status": "ok",
        "message": "阈值配置更新成功",
        "effective_crop_type": greenhouse.crop_type,
        "effective_growth_stage": growth_stage
    }
