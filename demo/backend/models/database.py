"""
智慧大棚系统 - SQLAlchemy数据库模型定义

数据库表结构：
- greenhouse: 大棚信息表
- sensor_data: 环境数据表
- threshold_config: 阈值配置表
- device_status: 设备状态表
- device_control_log: 设备控制日志表
- disease_detection: 病害检测结果表
- alert: 告警表
"""
from sqlalchemy import Column, String, Integer, BigInteger, Float, Boolean, Text, DateTime, DECIMAL, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class GreenhouseModel(Base):
    """大棚信息表
    
    存储大棚的基本信息，包括名称、位置、种植作物类型和生长阶段。
    
    Attributes:
        id: 大棚唯一标识符 (UUID格式)
        name: 大棚名称
        location: 大棚位置描述
        crop_type: 种植作物类型 (如 tomato, cucumber)
        growth_stage: 作物生长阶段 (如 seedling, flowering, fruiting)
        created_at: 创建时间
    """
    __tablename__ = "greenhouse"
    
    id = Column(String(36), primary_key=True, comment="大棚唯一标识符")
    name = Column(String(100), nullable=False, comment="大棚名称")
    location = Column(String(200), comment="大棚位置")
    crop_type = Column(String(50), comment="作物类型")
    growth_stage = Column(String(50), comment="生长阶段")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")


class SensorDataModel(Base):
    """环境数据表
    
    存储传感器采集的环境数据，包括温度、湿度、光照、土壤湿度和CO₂浓度。
    
    Attributes:
        id: 自增主键
        greenhouse_id: 关联的大棚ID
        temperature: 温度 (°C)，范围 [-40, 80]
        humidity: 相对湿度 (%)，范围 [0, 100]
        light_intensity: 光照强度 (Lux)，范围 [0, 200000]
        soil_moisture: 土壤湿度 (%)，范围 [0, 100]
        co2_concentration: CO₂浓度 (ppm)，范围 [0, 10000]
        timestamp: 数据采集时间
    """
    __tablename__ = "sensor_data"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    greenhouse_id = Column(String(36), nullable=False, index=True, comment="大棚ID")
    temperature = Column(DECIMAL(5, 2), comment="温度(°C)")
    humidity = Column(DECIMAL(5, 2), comment="相对湿度(%)")
    light_intensity = Column(Integer, comment="光照强度(Lux)")
    soil_moisture = Column(DECIMAL(5, 2), comment="土壤湿度(%)")
    co2_concentration = Column(Integer, comment="CO₂浓度(ppm)")
    timestamp = Column(DateTime, nullable=False, index=True, comment="采集时间")
    
    __table_args__ = (
        Index('idx_sensor_greenhouse_time', 'greenhouse_id', 'timestamp'),
    )


class ThresholdConfigModel(Base):
    """阈值配置表
    
    存储不同作物不同生长阶段的环境参数阈值配置。
    
    Attributes:
        id: 自增主键
        crop_type: 作物类型 (如 tomato, cucumber)
        growth_stage: 生长阶段 (如 seedling, flowering, fruiting)
        temp_min/temp_max: 温度阈值范围 (°C)
        humidity_min/humidity_max: 湿度阈值范围 (%)
        light_min/light_max: 光照强度阈值范围 (Lux)
        soil_moisture_min/soil_moisture_max: 土壤湿度阈值范围 (%)
        co2_min/co2_max: CO₂浓度阈值范围 (ppm)
    """
    __tablename__ = "threshold_config"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增主键")
    crop_type = Column(String(50), nullable=False, comment="作物类型")
    growth_stage = Column(String(50), nullable=False, comment="生长阶段")
    temp_min = Column(DECIMAL(5, 2), comment="温度下限(°C)")
    temp_max = Column(DECIMAL(5, 2), comment="温度上限(°C)")
    humidity_min = Column(DECIMAL(5, 2), comment="湿度下限(%)")
    humidity_max = Column(DECIMAL(5, 2), comment="湿度上限(%)")
    light_min = Column(Integer, comment="光照下限(Lux)")
    light_max = Column(Integer, comment="光照上限(Lux)")
    soil_moisture_min = Column(DECIMAL(5, 2), comment="土壤湿度下限(%)")
    soil_moisture_max = Column(DECIMAL(5, 2), comment="土壤湿度上限(%)")
    co2_min = Column(Integer, comment="CO₂浓度下限(ppm)")
    co2_max = Column(Integer, comment="CO₂浓度上限(ppm)")
    
    __table_args__ = (
        Index('uk_crop_stage', 'crop_type', 'growth_stage', unique=True),
    )


class DeviceStatusModel(Base):
    """设备状态表
    
    存储大棚内各设备的当前状态。
    
    Attributes:
        id: 自增主键
        greenhouse_id: 关联的大棚ID
        device_type: 设备类型 (fan, pump, heater, light, shade, window)
        status: 设备状态 (on, off)
        last_updated: 最后更新时间
    """
    __tablename__ = "device_status"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增主键")
    greenhouse_id = Column(String(36), nullable=False, comment="大棚ID")
    device_type = Column(String(20), nullable=False, comment="设备类型")
    status = Column(String(10), nullable=False, comment="设备状态")
    last_updated = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="最后更新时间")
    
    __table_args__ = (
        Index('uk_greenhouse_device', 'greenhouse_id', 'device_type', unique=True),
    )


class DeviceControlLogModel(Base):
    """设备控制日志表
    
    记录设备控制操作的历史日志。
    
    Attributes:
        id: 自增主键
        greenhouse_id: 关联的大棚ID
        device_type: 设备类型 (fan, pump, heater, light, shade, window)
        action: 控制动作 (on, off, set)
        trigger_type: 触发类型 (auto: 自动控制, manual: 手动控制)
        success: 操作是否成功
        error_message: 错误信息 (如果失败)
        timestamp: 操作时间
    """
    __tablename__ = "device_control_log"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    greenhouse_id = Column(String(36), nullable=False, index=True, comment="大棚ID")
    device_type = Column(String(20), nullable=False, comment="设备类型")
    action = Column(String(20), nullable=False, comment="控制动作")
    trigger_type = Column(String(20), nullable=False, comment="触发类型(auto/manual)")
    success = Column(Boolean, comment="是否成功")
    error_message = Column(Text, comment="错误信息")
    timestamp = Column(DateTime, server_default=func.now(), index=True, comment="操作时间")
    
    __table_args__ = (
        Index('idx_control_greenhouse_time', 'greenhouse_id', 'timestamp'),
    )


class DiseaseDetectionModel(Base):
    """病害检测结果表
    
    存储病害检测的结果，包括检测到的病害类型、置信度和位置信息。
    
    Attributes:
        id: 自增主键
        greenhouse_id: 关联的大棚ID
        image_url: 检测图像的URL
        disease_type: 病害类型
        confidence: 检测置信度 (0-1)
        bbox_x/bbox_y: 病害位置左上角坐标
        bbox_width/bbox_height: 病害区域宽高
        timestamp: 检测时间
    """
    __tablename__ = "disease_detection"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="自增主键")
    greenhouse_id = Column(String(36), nullable=False, index=True, comment="大棚ID")
    image_url = Column(String(500), nullable=False, comment="图像URL")
    disease_type = Column(String(100), comment="病害类型")
    confidence = Column(DECIMAL(5, 4), comment="置信度")
    bbox_x = Column(Integer, comment="检测框X坐标")
    bbox_y = Column(Integer, comment="检测框Y坐标")
    bbox_width = Column(Integer, comment="检测框宽度")
    bbox_height = Column(Integer, comment="检测框高度")
    timestamp = Column(DateTime, nullable=False, index=True, comment="检测时间")
    
    __table_args__ = (
        Index('idx_disease_greenhouse_time', 'greenhouse_id', 'timestamp'),
    )


class AlertModel(Base):
    """告警表
    
    存储系统产生的各类告警信息。
    
    Attributes:
        id: 告警唯一标识符 (UUID格式)
        greenhouse_id: 关联的大棚ID
        alert_type: 告警类型 (environment: 环境异常, disease: 病害检测, device: 设备故障)
        alert_level: 告警级别 (info, warning, critical)
        title: 告警标题
        message: 告警详细信息
        is_read: 是否已读
        created_at: 创建时间
    """
    __tablename__ = "alert"
    
    id = Column(String(36), primary_key=True, comment="告警唯一标识符")
    greenhouse_id = Column(String(36), nullable=False, index=True, comment="大棚ID")
    alert_type = Column(String(20), nullable=False, comment="告警类型")
    alert_level = Column(String(20), nullable=False, comment="告警级别")
    title = Column(String(200), nullable=False, comment="告警标题")
    message = Column(Text, comment="告警详情")
    is_read = Column(Boolean, server_default='0', comment="是否已读")
    created_at = Column(DateTime, server_default=func.now(), index=True, comment="创建时间")
    
    __table_args__ = (
        Index('idx_alert_greenhouse_time', 'greenhouse_id', 'created_at'),
    )


class UserModel(Base):
    """用户表

    存储系统登录用户信息。普通管理员仅能绑定单个大棚，超级管理员可为空表示全权限。
    """
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增主键")
    username = Column(String(50), nullable=False, unique=True, index=True, comment="登录账号")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    role = Column(String(20), nullable=False, server_default="greenhouse_admin", comment="角色")
    greenhouse_id = Column(String(36), nullable=True, comment="绑定的大棚ID")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")


# 导出所有模型，方便其他模块导入
__all__ = [
    'Base',
    'GreenhouseModel',
    'SensorDataModel',
    'ThresholdConfigModel',
    'DeviceStatusModel',
    'DeviceControlLogModel',
    'DiseaseDetectionModel',
    'AlertModel',
    'UserModel',
]
