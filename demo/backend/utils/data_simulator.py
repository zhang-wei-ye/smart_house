"""
数据模拟器 - 智慧大棚环境数据模拟生成

支持功能:
- 温度、湿度、光照、土壤湿度、CO₂浓度的模拟生成
- 日夜变化规律模拟
- 随机波动和噪声
- 异常数据注入
- 季节性变化（可选）
"""
import math
import random
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from enum import Enum

from config import SIMULATOR_CONFIG
from models.schemas import SensorData


class AnomalyType(str, Enum):
    """异常类型枚举"""
    HIGH_TEMP = "high_temp"              # 高温异常
    LOW_TEMP = "low_temp"                # 低温异常
    HIGH_HUMIDITY = "high_humidity"      # 高湿度异常
    LOW_HUMIDITY = "low_humidity"        # 低湿度异常
    HIGH_CO2 = "high_co2"                # 高CO₂异常
    LOW_CO2 = "low_co2"                  # 低CO₂异常
    LOW_SOIL_MOISTURE = "low_soil_moisture"  # 低土壤湿度
    HIGH_SOIL_MOISTURE = "high_soil_moisture"  # 高土壤湿度（过度灌溉）
    LOW_LIGHT = "low_light"              # 低光照
    HIGH_LIGHT = "high_light"            # 高光照（强光）
    SENSOR_FAILURE = "sensor_failure"    # 传感器故障（极端值）


class Season(str, Enum):
    """季节枚举"""
    SPRING = "spring"
    SUMMER = "summer"
    AUTUMN = "autumn"
    WINTER = "winter"


class DataSimulator:
    """
    环境数据模拟器
    
    生成符合真实场景特征的传感器数据，支持：
    - 日夜变化规律
    - 随机波动
    - 异常数据注入
    - 季节性变化
    """
    
    def __init__(self, config: Dict[str, Any] = None, seed: Optional[int] = None):
        """
        初始化模拟器
        
        Args:
            config: 模拟器配置，默认使用全局配置
            seed: 随机数种子，用于可重复的测试
        """
        self.config = config or SIMULATOR_CONFIG
        self._last_soil_moisture = self.config["soil_moisture"]["base"]
        self._anomaly_probability = 0.0  # 默认不注入异常
        self._season = None  # 默认不启用季节变化
        
        if seed is not None:
            random.seed(seed)
    
    def set_anomaly_probability(self, probability: float) -> None:
        """
        设置异常数据注入概率
        
        Args:
            probability: 异常概率 (0.0 - 1.0)
        """
        self._anomaly_probability = max(0.0, min(1.0, probability))
    
    def set_season(self, season: Optional[Season]) -> None:
        """
        设置当前季节（影响基准值）
        
        Args:
            season: 季节枚举值，None表示不启用季节变化
        """
        self._season = season
    
    def reset_soil_moisture(self, value: Optional[float] = None) -> None:
        """
        重置土壤湿度状态
        
        Args:
            value: 重置值，默认使用配置的基准值
        """
        if value is not None:
            self._last_soil_moisture = max(0, min(100, value))
        else:
            self._last_soil_moisture = self.config["soil_moisture"]["base"]
    
    def _get_hour_factor(self, timestamp: Optional[datetime] = None) -> float:
        """
        获取时间因子（用于模拟日夜变化）
        
        使用正弦函数模拟日夜变化：
        - 中午12点达到最高值 (1.0)
        - 凌晨0点达到最低值 (-1.0)
        
        Args:
            timestamp: 时间戳，默认使用当前时间
            
        Returns:
            时间因子 (-1 到 1)
        """
        if timestamp is None:
            timestamp = datetime.now()
        hour = timestamp.hour + timestamp.minute / 60.0
        # 使用正弦函数，6点为0，12点为1，18点为0，0点为-1
        return math.sin((hour - 6) * math.pi / 12)
    
    def _get_season_factor(self) -> Dict[str, float]:
        """
        获取季节调整因子
        
        Returns:
            各参数的季节调整因子字典
        """
        if self._season is None:
            return {
                "temperature": 0,
                "humidity": 0,
                "light_intensity": 1.0,
                "co2": 0
            }
        
        season_factors = {
            Season.SPRING: {
                "temperature": -2,      # 春季温度略低
                "humidity": 5,          # 春季湿度略高
                "light_intensity": 0.9, # 春季光照略弱
                "co2": 0
            },
            Season.SUMMER: {
                "temperature": 5,       # 夏季温度高
                "humidity": -5,         # 夏季湿度略低
                "light_intensity": 1.2, # 夏季光照强
                "co2": -50              # 夏季CO₂略低（通风多）
            },
            Season.AUTUMN: {
                "temperature": -3,      # 秋季温度略低
                "humidity": 0,
                "light_intensity": 0.85,# 秋季光照减弱
                "co2": 20
            },
            Season.WINTER: {
                "temperature": -8,      # 冬季温度低
                "humidity": -10,        # 冬季湿度低
                "light_intensity": 0.6, # 冬季光照弱
                "co2": 50               # 冬季CO₂略高（通风少）
            }
        }
        
        return season_factors.get(self._season, {
            "temperature": 0,
            "humidity": 0,
            "light_intensity": 1.0,
            "co2": 0
        })
    
    def generate_temperature(self, timestamp: Optional[datetime] = None) -> float:
        """
        生成模拟温度
        
        温度特征：
        - 基准值约25°C
        - 日间温度高，夜间温度低
        - 中午12点左右达到最高
        - 凌晨4-5点达到最低
        
        Args:
            timestamp: 时间戳，默认使用当前时间
            
        Returns:
            温度值 (°C)，范围 [-40, 80]
        """
        cfg = self.config["temperature"]
        base = cfg["base"]
        amplitude = cfg["amplitude"]
        noise = cfg["noise"]
        
        # 日夜变化
        hour_factor = self._get_hour_factor(timestamp)
        
        # 季节调整
        season_factor = self._get_season_factor()
        season_adjustment = season_factor.get("temperature", 0)
        
        # 计算温度值
        value = base + season_adjustment + amplitude * hour_factor + random.gauss(0, noise)
        
        # 限制在有效范围内
        return round(max(-40, min(80, value)), 2)
    
    def generate_humidity(self, timestamp: Optional[datetime] = None) -> float:
        """
        生成模拟湿度
        
        湿度特征：
        - 基准值约65%
        - 与温度呈负相关（温度高时湿度低）
        - 清晨湿度较高，午后湿度较低
        
        Args:
            timestamp: 时间戳，默认使用当前时间
            
        Returns:
            相对湿度 (%)，范围 [0, 100]
        """
        cfg = self.config["humidity"]
        base = cfg["base"]
        amplitude = cfg["amplitude"]
        noise = cfg["noise"]
        
        # 湿度与温度呈负相关
        hour_factor = -self._get_hour_factor(timestamp)
        
        # 季节调整
        season_factor = self._get_season_factor()
        season_adjustment = season_factor.get("humidity", 0)
        
        # 计算湿度值
        value = base + season_adjustment + amplitude * hour_factor + random.gauss(0, noise)
        
        # 限制在有效范围内
        return round(max(0, min(100, value)), 2)
    
    def generate_light_intensity(self, timestamp: Optional[datetime] = None) -> int:
        """
        生成模拟光照强度
        
        光照特征：
        - 日间最高可达50000 Lux
        - 夜间（20:00-06:00）为0
        - 中午12点左右达到最高
        - 阴天会有随机衰减
        
        Args:
            timestamp: 时间戳，默认使用当前时间
            
        Returns:
            光照强度 (Lux)，范围 [0, 200000]
        """
        cfg = self.config["light_intensity"]
        day_max = cfg["day_max"]
        night_min = cfg["night_min"]
        
        if timestamp is None:
            timestamp = datetime.now()
        hour = timestamp.hour + timestamp.minute / 60.0
        
        # 夜间（20:00 - 06:00）光照为0或极低
        if hour >= 20 or hour < 6:
            # 夜间可能有少量人工光源
            return int(night_min + random.randint(0, 10))
        
        # 日出日落过渡期（6:00-7:00 和 19:00-20:00）
        if 6 <= hour < 7:
            # 日出过渡
            transition_factor = (hour - 6)
            base_light = day_max * 0.3 * transition_factor
        elif 19 <= hour < 20:
            # 日落过渡
            transition_factor = (20 - hour)
            base_light = day_max * 0.3 * transition_factor
        else:
            # 正常日间，使用正弦函数模拟
            hour_factor = max(0, self._get_hour_factor(timestamp))
            base_light = day_max * hour_factor
        
        # 季节调整
        season_factor = self._get_season_factor()
        light_multiplier = season_factor.get("light_intensity", 1.0)
        
        # 添加随机波动（模拟云层遮挡等）
        cloud_factor = 0.7 + random.random() * 0.3  # 70%-100%
        
        value = base_light * light_multiplier * cloud_factor
        
        # 限制在有效范围内
        return int(max(0, min(200000, value)))
    
    def generate_soil_moisture(self, timestamp: Optional[datetime] = None) -> float:
        """
        生成模拟土壤湿度
        
        土壤湿度特征：
        - 基准值约60%
        - 随时间缓慢下降（蒸发和植物吸收）
        - 当湿度过低时模拟灌溉（湿度回升）
        - 有状态记忆，连续调用会体现变化趋势
        
        Args:
            timestamp: 时间戳（当前实现中未使用，保留接口一致性）
            
        Returns:
            土壤湿度 (%)，范围 [0, 100]
        """
        cfg = self.config["soil_moisture"]
        decay_rate = cfg["decay_rate"]
        noise = cfg["noise"]
        
        # 土壤湿度缓慢下降（模拟蒸发和植物吸收）
        decay = decay_rate * random.random()
        self._last_soil_moisture -= decay
        
        # 添加随机噪声
        self._last_soil_moisture += random.gauss(0, noise)
        
        # 如果湿度过低，模拟自动灌溉
        if self._last_soil_moisture < 30:
            # 灌溉后湿度回升到基准值附近
            self._last_soil_moisture = cfg["base"] + random.uniform(0, 10)
        
        # 限制在有效范围内
        self._last_soil_moisture = max(0, min(100, self._last_soil_moisture))
        
        return round(self._last_soil_moisture, 2)
    
    def generate_co2_concentration(self, timestamp: Optional[datetime] = None) -> int:
        """
        生成模拟CO₂浓度
        
        CO₂浓度特征：
        - 基准值约600ppm
        - 夜间浓度较高（植物呼吸作用）
        - 日间浓度较低（光合作用消耗）
        - 通风会降低浓度
        
        Args:
            timestamp: 时间戳，默认使用当前时间
            
        Returns:
            CO₂浓度 (ppm)，范围 [0, 10000]
        """
        cfg = self.config["co2_concentration"]
        base = cfg["base"]
        amplitude = cfg["amplitude"]
        noise = cfg["noise"]
        
        # CO₂浓度在夜间较高（植物呼吸作用，无光合作用消耗）
        hour_factor = -self._get_hour_factor(timestamp)
        
        # 季节调整
        season_factor = self._get_season_factor()
        season_adjustment = season_factor.get("co2", 0)
        
        # 计算CO₂浓度
        value = base + season_adjustment + amplitude * hour_factor + random.gauss(0, noise)
        
        # 限制在有效范围内
        return int(max(0, min(10000, value)))
    
    def generate_sensor_data(
        self, 
        greenhouse_id: str, 
        timestamp: Optional[datetime] = None
    ) -> SensorData:
        """
        生成完整的传感器数据
        
        Args:
            greenhouse_id: 大棚ID
            timestamp: 时间戳，默认使用当前时间
            
        Returns:
            传感器数据对象
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        data = SensorData(
            greenhouse_id=greenhouse_id,
            temperature=self.generate_temperature(timestamp),
            humidity=self.generate_humidity(timestamp),
            light_intensity=self.generate_light_intensity(timestamp),
            soil_moisture=self.generate_soil_moisture(timestamp),
            co2_concentration=self.generate_co2_concentration(timestamp),
            timestamp=timestamp
        )
        
        # 根据概率注入异常
        if self._anomaly_probability > 0 and random.random() < self._anomaly_probability:
            anomaly_type = random.choice(list(AnomalyType))
            data = self.inject_anomaly(data, anomaly_type)
        
        return data
    
    def generate_batch_data(
        self,
        greenhouse_id: str,
        count: int,
        interval_seconds: int = 30,
        start_time: Optional[datetime] = None
    ) -> List[SensorData]:
        """
        批量生成传感器数据
        
        Args:
            greenhouse_id: 大棚ID
            count: 生成数据条数
            interval_seconds: 数据间隔（秒）
            start_time: 起始时间，默认从当前时间往前推算
            
        Returns:
            传感器数据列表
        """
        if start_time is None:
            start_time = datetime.now() - timedelta(seconds=interval_seconds * (count - 1))
        
        data_list = []
        current_time = start_time
        
        for _ in range(count):
            data = self.generate_sensor_data(greenhouse_id, current_time)
            data_list.append(data)
            current_time += timedelta(seconds=interval_seconds)
        
        return data_list
    
    def inject_anomaly(
        self, 
        data: SensorData, 
        anomaly_type: AnomalyType
    ) -> SensorData:
        """
        注入异常数据（用于测试告警系统）
        
        Args:
            data: 原始传感器数据
            anomaly_type: 异常类型
            
        Returns:
            包含异常的传感器数据
        """
        data_dict = data.model_dump()
        
        if anomaly_type == AnomalyType.HIGH_TEMP:
            # 高温异常：35-45°C
            data_dict["temperature"] = round(random.uniform(35, 45), 2)
        
        elif anomaly_type == AnomalyType.LOW_TEMP:
            # 低温异常：5-15°C
            data_dict["temperature"] = round(random.uniform(5, 15), 2)
        
        elif anomaly_type == AnomalyType.HIGH_HUMIDITY:
            # 高湿度异常：85-98%
            data_dict["humidity"] = round(random.uniform(85, 98), 2)
        
        elif anomaly_type == AnomalyType.LOW_HUMIDITY:
            # 低湿度异常：10-30%
            data_dict["humidity"] = round(random.uniform(10, 30), 2)
        
        elif anomaly_type == AnomalyType.HIGH_CO2:
            # 高CO₂异常：1200-2500ppm
            data_dict["co2_concentration"] = random.randint(1200, 2500)
        
        elif anomaly_type == AnomalyType.LOW_CO2:
            # 低CO₂异常：200-350ppm
            data_dict["co2_concentration"] = random.randint(200, 350)
        
        elif anomaly_type == AnomalyType.LOW_SOIL_MOISTURE:
            # 低土壤湿度：15-35%
            data_dict["soil_moisture"] = round(random.uniform(15, 35), 2)
        
        elif anomaly_type == AnomalyType.HIGH_SOIL_MOISTURE:
            # 高土壤湿度（过度灌溉）：90-100%
            data_dict["soil_moisture"] = round(random.uniform(90, 100), 2)
        
        elif anomaly_type == AnomalyType.LOW_LIGHT:
            # 低光照：1000-10000 Lux（日间）
            data_dict["light_intensity"] = random.randint(1000, 10000)
        
        elif anomaly_type == AnomalyType.HIGH_LIGHT:
            # 高光照：80000-150000 Lux
            data_dict["light_intensity"] = random.randint(80000, 150000)
        
        elif anomaly_type == AnomalyType.SENSOR_FAILURE:
            # 传感器故障：随机选择一个参数设为极端值
            failure_type = random.choice([
                "temperature", "humidity", "light_intensity", 
                "soil_moisture", "co2_concentration"
            ])
            if failure_type == "temperature":
                data_dict["temperature"] = random.choice([-40, 80])
            elif failure_type == "humidity":
                data_dict["humidity"] = random.choice([0, 100])
            elif failure_type == "light_intensity":
                data_dict["light_intensity"] = 200000
            elif failure_type == "soil_moisture":
                data_dict["soil_moisture"] = random.choice([0, 100])
            elif failure_type == "co2_concentration":
                data_dict["co2_concentration"] = 10000
        
        return SensorData(**data_dict)
    
    def generate_anomaly_data(
        self,
        greenhouse_id: str,
        anomaly_type: AnomalyType,
        timestamp: Optional[datetime] = None
    ) -> SensorData:
        """
        直接生成包含指定异常的数据
        
        Args:
            greenhouse_id: 大棚ID
            anomaly_type: 异常类型
            timestamp: 时间戳
            
        Returns:
            包含异常的传感器数据
        """
        normal_data = self.generate_sensor_data(greenhouse_id, timestamp)
        return self.inject_anomaly(normal_data, anomaly_type)
    
    def get_current_config(self) -> Dict[str, Any]:
        """
        获取当前模拟器配置
        
        Returns:
            配置字典
        """
        return {
            "config": self.config.copy(),
            "anomaly_probability": self._anomaly_probability,
            "season": self._season.value if self._season else None,
            "last_soil_moisture": self._last_soil_moisture
        }


# 全局模拟器实例
data_simulator = DataSimulator()
