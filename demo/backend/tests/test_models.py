"""
数据模型测试
"""
import pytest
from datetime import datetime

from models.schemas import (
    SensorData,
    ThresholdConfig,
    DeviceCommand,
    DeviceType,
    Alert,
    AlertType,
    AlertLevel
)


class TestSensorData:
    """传感器数据模型测试"""
    
    def test_create_sensor_data(self, sample_sensor_data):
        """测试创建传感器数据"""
        assert sample_sensor_data.greenhouse_id == "gh-test-001"
        assert sample_sensor_data.temperature == 25.5
        assert sample_sensor_data.humidity == 65.0
    
    def test_sensor_data_json_serialization(self, sample_sensor_data):
        """测试JSON序列化"""
        json_str = sample_sensor_data.model_dump_json()
        assert "greenhouse_id" in json_str
        assert "temperature" in json_str
    
    def test_sensor_data_validation(self):
        """测试数据验证"""
        with pytest.raises(ValueError):
            SensorData(
                greenhouse_id="test",
                temperature=100,  # 超出范围
                humidity=65.0,
                light_intensity=35000,
                soil_moisture=60.0,
                co2_concentration=600,
                timestamp=datetime.now()
            )


class TestThresholdConfig:
    """阈值配置模型测试"""
    
    def test_create_threshold_config(self, sample_threshold_config):
        """测试创建阈值配置"""
        assert sample_threshold_config.crop_type == "tomato"
        assert sample_threshold_config.growth_stage == "seedling"
        assert sample_threshold_config.temp_min == 20.0
        assert sample_threshold_config.temp_max == 28.0
