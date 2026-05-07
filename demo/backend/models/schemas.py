"""
智慧大棚系统 - Pydantic数据模型定义
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class DeviceType(str, Enum):
    """设备类型枚举"""
    FAN = "fan"           # 风扇
    PUMP = "pump"         # 水泵
    HEATER = "heater"     # 加热器
    LIGHT = "light"       # 补光灯
    SHADE = "shade"       # 遮阳帘
    WINDOW = "window"     # 电动窗


class AlertType(str, Enum):
    """告警类型枚举"""
    ENVIRONMENT = "environment"   # 环境参数异常
    DISEASE = "disease"           # 病害检测
    DEVICE = "device"             # 设备故障


class AlertLevel(str, Enum):
    """告警级别枚举"""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class SensorData(BaseModel):
    """传感器数据模型"""
    greenhouse_id: str = Field(..., description="大棚ID")
    temperature: float = Field(..., ge=-40, le=80, description="温度 (°C)")
    humidity: float = Field(..., ge=0, le=100, description="相对湿度 (%)")
    light_intensity: int = Field(..., ge=0, le=200000, description="光照强度 (Lux)")
    soil_moisture: float = Field(..., ge=0, le=100, description="土壤湿度 (%)")
    co2_concentration: int = Field(..., ge=0, le=10000, description="CO₂浓度 (ppm)")
    timestamp: datetime = Field(default_factory=datetime.now, description="采集时间")
    
    class Config:
        json_schema_extra = {
            "example": {
                "greenhouse_id": "gh-001",
                "temperature": 25.5,
                "humidity": 65.0,
                "light_intensity": 35000,
                "soil_moisture": 60.0,
                "co2_concentration": 600,
                "timestamp": "2024-01-15T10:30:00"
            }
        }


class ThresholdConfig(BaseModel):
    """阈值配置模型"""
    crop_type: str = Field(..., description="作物类型")
    growth_stage: str = Field(..., description="生长阶段")
    temp_min: float = Field(..., description="温度下限 (°C)")
    temp_max: float = Field(..., description="温度上限 (°C)")
    humidity_min: float = Field(..., description="湿度下限 (%)")
    humidity_max: float = Field(..., description="湿度上限 (%)")
    light_min: int = Field(..., description="光照下限 (Lux)")
    light_max: int = Field(..., description="光照上限 (Lux)")
    soil_moisture_min: float = Field(..., description="土壤湿度下限 (%)")
    soil_moisture_max: float = Field(..., description="土壤湿度上限 (%)")
    co2_min: int = Field(..., description="CO₂浓度下限 (ppm)")
    co2_max: int = Field(..., description="CO₂浓度上限 (ppm)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "crop_type": "tomato",
                "growth_stage": "seedling",
                "temp_min": 20.0,
                "temp_max": 28.0,
                "humidity_min": 60.0,
                "humidity_max": 80.0,
                "light_min": 20000,
                "light_max": 50000,
                "soil_moisture_min": 60.0,
                "soil_moisture_max": 80.0,
                "co2_min": 400,
                "co2_max": 1000
            }
        }


class DeviceCommand(BaseModel):
    """设备控制指令模型"""
    greenhouse_id: str = Field(..., description="大棚ID")
    device_type: DeviceType = Field(..., description="设备类型")
    action: str = Field(..., description="操作: on, off, set")
    value: Optional[int] = Field(None, description="可选的设置值")
    
    class Config:
        json_schema_extra = {
            "example": {
                "greenhouse_id": "gh-001",
                "device_type": "fan",
                "action": "on",
                "value": None
            }
        }


class DeviceStatus(BaseModel):
    """设备状态模型"""
    greenhouse_id: str = Field(..., description="大棚ID")
    device_type: DeviceType = Field(..., description="设备类型")
    status: str = Field(..., description="状态: on, off, error")
    last_updated: datetime = Field(default_factory=datetime.now, description="最后更新时间")


class BoundingBox(BaseModel):
    """检测框模型"""
    x: int = Field(..., ge=0, description="左上角X坐标")
    y: int = Field(..., ge=0, description="左上角Y坐标")
    width: int = Field(..., gt=0, description="宽度")
    height: int = Field(..., gt=0, description="高度")


class DiseaseDetection(BaseModel):
    """病害检测结果模型"""
    disease_type: str = Field(..., description="病害类型")
    confidence: float = Field(..., ge=0, le=1, description="置信度 (0-1)")
    bounding_box: BoundingBox = Field(..., description="病害位置")


class DetectionResult(BaseModel):
    """检测结果模型"""
    image_id: str = Field(..., description="图像ID")
    greenhouse_id: str = Field(..., description="大棚ID")
    timestamp: datetime = Field(..., description="检测时间")
    detections: List[DiseaseDetection] = Field(default_factory=list, description="检测结果列表")
    image_url: str = Field(..., description="图像URL")


class Alert(BaseModel):
    """告警消息模型"""
    alert_id: str = Field(..., description="告警ID")
    greenhouse_id: str = Field(..., description="大棚ID")
    alert_type: AlertType = Field(..., description="告警类型")
    alert_level: AlertLevel = Field(..., description="告警级别")
    title: str = Field(..., description="告警标题")
    message: str = Field(..., description="告警消息")
    timestamp: datetime = Field(default_factory=datetime.now, description="告警时间")
    is_read: bool = Field(default=False, description="是否已读")


class Greenhouse(BaseModel):
    """大棚信息模型"""
    id: str = Field(..., description="大棚ID")
    name: str = Field(..., description="大棚名称")
    location: Optional[str] = Field(None, description="位置")
    crop_type: Optional[str] = Field(None, description="作物类型")
    growth_stage: Optional[str] = Field(None, description="生长阶段")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
