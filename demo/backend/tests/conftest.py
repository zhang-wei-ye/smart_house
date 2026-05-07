"""
Pytest配置和共享fixtures
"""
import pytest
from fastapi.testclient import TestClient
from datetime import datetime

from main import app
from models.schemas import SensorData, ThresholdConfig


@pytest.fixture
def client():
    """FastAPI测试客户端"""
    return TestClient(app)


@pytest.fixture
def sample_sensor_data():
    """示例传感器数据"""
    return SensorData(
        greenhouse_id="gh-test-001",
        temperature=25.5,
        humidity=65.0,
        light_intensity=35000,
        soil_moisture=60.0,
        co2_concentration=600,
        timestamp=datetime.now()
    )


@pytest.fixture
def sample_threshold_config():
    """示例阈值配置"""
    return ThresholdConfig(
        crop_type="tomato",
        growth_stage="seedling",
        temp_min=20.0,
        temp_max=28.0,
        humidity_min=60.0,
        humidity_max=80.0,
        light_min=20000,
        light_max=50000,
        soil_moisture_min=60.0,
        soil_moisture_max=80.0,
        co2_min=400,
        co2_max=1000
    )
