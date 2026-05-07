"""
智慧大棚系统 - 配置文件
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用配置
    APP_NAME: str = "智慧大棚系统"
    DEBUG: bool = True
    
    # 数据库配置
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "dameng888"
    MYSQL_DATABASE: str = "smart_greenhouse"
    
    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    # 数据模拟器配置
    SIMULATOR_INTERVAL: int = 30  # 数据采集间隔(秒)
    SIMULATOR_ENABLED: bool = False  # 是否启用模拟器（已切换为真实传感器）
    AUTO_CONTROL_ENABLED: bool = True  # 是否启用阈值自动控制
    AUTO_CONTROL_INTERVAL: int = 10  # 自动控制评估间隔(秒)
    MANUAL_OVERRIDE_SECONDS: int = 180  # 手动控制保护时长(秒)
    AUTO_CONTROL_STRICT_MODE: bool = True  # 严格模式：自动控制不受手动保护窗口影响

    # 串口配置
    SERIAL_PORT: str = "COM11"
    SERIAL_BAUDRATE: int = 115200
    SERIAL_ENABLED: bool = True  # 是否启用串口传感器
    
    # 病害检测配置
    DISEASE_MODEL_PATH: str = "best.pt"
    DISEASE_CONFIDENCE_THRESHOLD: float = 0.8
    IMAGE_CAPTURE_INTERVAL: int = 3600  # 图像采集间隔(秒)
    
    # 文件存储配置
    UPLOAD_DIR: str = "uploads"
    IMAGE_DIR: str = "uploads/images"
    EXPORT_DIR: str = "uploads/exports"
    
    @property
    def DATABASE_URL(self) -> str:
        """获取数据库连接URL"""
        return f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
    
    @property
    def REDIS_URL(self) -> str:
        """获取Redis连接URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 模拟数据生成器配置
SIMULATOR_CONFIG = {
    "temperature": {
        "base": 25,          # 基准温度 25°C
        "amplitude": 5,      # 日变化幅度 ±5°C
        "noise": 0.5         # 随机噪声
    },
    "humidity": {
        "base": 65,          # 基准湿度 65%
        "amplitude": 10,     # 波动幅度 ±10%
        "noise": 2           # 随机噪声
    },
    "light_intensity": {
        "day_max": 50000,    # 日间最高 50000 Lux
        "night_min": 0       # 夜间最低 0 Lux
    },
    "soil_moisture": {
        "base": 60,          # 基准土壤湿度 60%
        "decay_rate": 0.5,   # 缓慢下降率
        "noise": 1           # 随机噪声
    },
    "co2_concentration": {
        "base": 600,         # 基准CO₂浓度 600ppm
        "amplitude": 100,    # 波动幅度 ±100ppm
        "noise": 20          # 随机噪声
    }
}

# 创建全局配置实例
settings = Settings()
