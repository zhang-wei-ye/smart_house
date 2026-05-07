"""
智能控制服务

实现智能大棚的核心控制逻辑，包括：
- 阈值配置管理：获取、更新作物阈值配置
- 智能控制决策：根据环境数据和阈值生成设备控制指令
- 设备状态管理：执行控制指令、获取设备状态、记录控制日志
- 告警集成：设备控制失败时触发告警

Requirements:
- 2.1-2.4: 智能通风控制
- 3.1-3.2: 智能灌溉控制
- 4.1-4.3: 温度调节控制
- 5.1-5.2: 光照补偿控制
- 6.2-6.3: 阈值配置管理
- 11.1, 11.3: 设备控制
- 12.3: 设备故障告警
"""
from typing import List, Optional, Dict, Any, TYPE_CHECKING
from datetime import datetime, timedelta
import logging

from sqlalchemy.orm import Session

from models.schemas import (
    SensorData,
    ThresholdConfig,
    DeviceCommand,
    DeviceStatus,
    DeviceType
)
from models.database import (
    ThresholdConfigModel,
    GreenhouseModel,
    DeviceStatusModel,
    DeviceControlLogModel
)
from utils.database import get_db_context
from config import settings

if TYPE_CHECKING:
    from services.alert_service import AlertService

logger = logging.getLogger(__name__)


# 预设阈值配置数据
DEFAULT_THRESHOLDS: Dict[str, Dict[str, Dict[str, Any]]] = {
    "tomato": {
        "seedling": {
            "temp_min": 20, "temp_max": 28,
            "humidity_min": 60, "humidity_max": 80,
            "light_min": 20000, "light_max": 50000,
            "soil_moisture_min": 60, "soil_moisture_max": 80,
            "co2_min": 400, "co2_max": 1000
        },
        "flowering": {
            "temp_min": 22, "temp_max": 30,
            "humidity_min": 50, "humidity_max": 70,
            "light_min": 30000, "light_max": 60000,
            "soil_moisture_min": 55, "soil_moisture_max": 75,
            "co2_min": 600, "co2_max": 1200
        },
        "fruiting": {
            "temp_min": 24, "temp_max": 32,
            "humidity_min": 50, "humidity_max": 65,
            "light_min": 35000, "light_max": 70000,
            "soil_moisture_min": 50, "soil_moisture_max": 70,
            "co2_min": 600, "co2_max": 1200
        }
    },
    "cucumber": {
        "seedling": {
            "temp_min": 22, "temp_max": 30,
            "humidity_min": 70, "humidity_max": 90,
            "light_min": 15000, "light_max": 40000,
            "soil_moisture_min": 70, "soil_moisture_max": 85,
            "co2_min": 400, "co2_max": 1000
        },
        "flowering": {
            "temp_min": 25, "temp_max": 32,
            "humidity_min": 60, "humidity_max": 80,
            "light_min": 25000, "light_max": 50000,
            "soil_moisture_min": 65, "soil_moisture_max": 80,
            "co2_min": 600, "co2_max": 1200
        },
        "fruiting": {
            "temp_min": 24, "temp_max": 30,
            "humidity_min": 55, "humidity_max": 75,
            "light_min": 30000, "light_max": 55000,
            "soil_moisture_min": 60, "soil_moisture_max": 75,
            "co2_min": 600, "co2_max": 1200
        }
    },
    "pepper": {
        "seedling": {
            "temp_min": 22, "temp_max": 30,
            "humidity_min": 60, "humidity_max": 80,
            "light_min": 20000, "light_max": 45000,
            "soil_moisture_min": 60, "soil_moisture_max": 80,
            "co2_min": 400, "co2_max": 1000
        },
        "flowering": {
            "temp_min": 24, "temp_max": 32,
            "humidity_min": 55, "humidity_max": 75,
            "light_min": 30000, "light_max": 60000,
            "soil_moisture_min": 55, "soil_moisture_max": 75,
            "co2_min": 600, "co2_max": 1200
        }
    }
}


class SmartControllerService:
    """
    智能控制服务
    
    提供智能大棚的核心控制功能：
    1. 阈值配置管理 - 获取和更新作物阈值配置
    2. 智能控制决策 - 根据环境数据生成设备控制指令
    3. 设备状态管理 - 执行控制指令和获取设备状态
    4. 告警集成 - 设备控制失败时触发告警
    """
    
    def __init__(self, db: Optional[Session] = None, alert_service: Optional["AlertService"] = None):
        self._db = db
        self._threshold_cache: Dict[str, ThresholdConfig] = {}
        self._device_status_cache: Dict[str, Dict[str, str]] = {}
        self._manual_override_until: Dict[str, datetime] = {}
        self._alert_service = alert_service
    
    # ============== 阈值配置管理 ==============
    
    async def get_threshold_config(
        self,
        crop_type: str,
        growth_stage: str
    ) -> Optional[ThresholdConfig]:
        """根据作物类型和生长阶段获取阈值配置"""
        cache_key = f"{crop_type}:{growth_stage}"
        
        if cache_key in self._threshold_cache:
            return self._threshold_cache[cache_key]
        
        try:
            with get_db_context() as db:
                result = db.query(ThresholdConfigModel).filter(
                    ThresholdConfigModel.crop_type == crop_type,
                    ThresholdConfigModel.growth_stage == growth_stage
                ).first()
                
                if result:
                    config = ThresholdConfig(
                        crop_type=result.crop_type,
                        growth_stage=result.growth_stage,
                        temp_min=float(result.temp_min),
                        temp_max=float(result.temp_max),
                        humidity_min=float(result.humidity_min),
                        humidity_max=float(result.humidity_max),
                        light_min=result.light_min,
                        light_max=result.light_max,
                        soil_moisture_min=float(result.soil_moisture_min),
                        soil_moisture_max=float(result.soil_moisture_max),
                        co2_min=result.co2_min,
                        co2_max=result.co2_max
                    )
                    self._threshold_cache[cache_key] = config
                    return config
        except Exception as e:
            logger.warning(f"Failed to get threshold from database: {e}")
        
        if crop_type in DEFAULT_THRESHOLDS:
            if growth_stage in DEFAULT_THRESHOLDS[crop_type]:
                preset = DEFAULT_THRESHOLDS[crop_type][growth_stage]
                config = ThresholdConfig(
                    crop_type=crop_type,
                    growth_stage=growth_stage,
                    **preset
                )
                self._threshold_cache[cache_key] = config
                return config
        
        return None

    async def get_threshold_for_greenhouse(self, greenhouse_id: str) -> Optional[ThresholdConfig]:
        """根据大棚绑定的作物类型和生长阶段获取阈值配置"""
        try:
            with get_db_context() as db:
                greenhouse = db.query(GreenhouseModel).filter(
                    GreenhouseModel.id == greenhouse_id
                ).first()

            if greenhouse and greenhouse.crop_type and greenhouse.growth_stage:
                threshold = await self.get_threshold_config(
                    greenhouse.crop_type,
                    greenhouse.growth_stage
                )
                if threshold:
                    return threshold

            logger.warning(
                f"Greenhouse {greenhouse_id} missing crop/stage config, fallback to tomato/seedling"
            )
        except Exception as e:
            logger.warning(f"Failed to resolve greenhouse threshold for {greenhouse_id}: {e}")

        return await self.get_threshold_config("tomato", "seedling")

    async def update_threshold_config(self, config: ThresholdConfig) -> bool:
        """更新阈值配置"""
        try:
            with get_db_context() as db:
                existing = db.query(ThresholdConfigModel).filter(
                    ThresholdConfigModel.crop_type == config.crop_type,
                    ThresholdConfigModel.growth_stage == config.growth_stage
                ).first()
                
                if existing:
                    existing.temp_min = config.temp_min
                    existing.temp_max = config.temp_max
                    existing.humidity_min = config.humidity_min
                    existing.humidity_max = config.humidity_max
                    existing.light_min = config.light_min
                    existing.light_max = config.light_max
                    existing.soil_moisture_min = config.soil_moisture_min
                    existing.soil_moisture_max = config.soil_moisture_max
                    existing.co2_min = config.co2_min
                    existing.co2_max = config.co2_max
                else:
                    new_config = ThresholdConfigModel(
                        crop_type=config.crop_type,
                        growth_stage=config.growth_stage,
                        temp_min=config.temp_min,
                        temp_max=config.temp_max,
                        humidity_min=config.humidity_min,
                        humidity_max=config.humidity_max,
                        light_min=config.light_min,
                        light_max=config.light_max,
                        soil_moisture_min=config.soil_moisture_min,
                        soil_moisture_max=config.soil_moisture_max,
                        co2_min=config.co2_min,
                        co2_max=config.co2_max
                    )
                    db.add(new_config)
                db.commit()
            
            cache_key = f"{config.crop_type}:{config.growth_stage}"
            self._threshold_cache[cache_key] = config
            logger.info(f"Updated threshold config for {config.crop_type}/{config.growth_stage}")
            return True
        except Exception as e:
            logger.error(f"Failed to update threshold config: {e}")
            return False
    
    async def get_all_crops(self) -> List[Dict[str, Any]]:
        """获取所有支持的作物类型及其生长阶段"""
        crops = []
        for crop_type, stages in DEFAULT_THRESHOLDS.items():
            crops.append({
                "crop_type": crop_type,
                "growth_stages": list(stages.keys())
            })
        return crops

    
    # ============== 智能控制核心逻辑 ==============
    
    async def evaluate_and_control(
        self,
        sensor_data: SensorData,
        threshold: ThresholdConfig
    ) -> List[DeviceCommand]:
        """评估环境数据并生成控制指令"""
        commands: List[DeviceCommand] = []
        greenhouse_id = sensor_data.greenhouse_id

        high_temp = sensor_data.temperature > threshold.temp_max
        low_temp = sensor_data.temperature < threshold.temp_min
        high_humidity = sensor_data.humidity > threshold.humidity_max
        high_co2 = sensor_data.co2_concentration > threshold.co2_max
        low_soil = sensor_data.soil_moisture < threshold.soil_moisture_min
        high_soil = sensor_data.soil_moisture >= threshold.soil_moisture_max
        low_light = sensor_data.light_intensity < threshold.light_min

        ventilation_needed = high_temp or high_humidity or high_co2

        # 通风设备：只有在需要通风时开启，否则关闭，避免“范围内仍开着”
        commands.append(DeviceCommand(
            greenhouse_id=greenhouse_id,
            device_type=DeviceType.FAN,
            action="on" if ventilation_needed else "off"
        ))
        commands.append(DeviceCommand(
            greenhouse_id=greenhouse_id,
            device_type=DeviceType.WINDOW,
            action="on" if ventilation_needed else "off"
        ))

        # 遮阳帘：仅高温时开启
        commands.append(DeviceCommand(
            greenhouse_id=greenhouse_id,
            device_type=DeviceType.SHADE,
            action="on" if high_temp else "off"
        ))

        # 加热器：仅低温时开启
        commands.append(DeviceCommand(
            greenhouse_id=greenhouse_id,
            device_type=DeviceType.HEATER,
            action="on" if low_temp else "off"
        ))

        # 水泵：低于下限开，达到上限关；处于中间区间保持关闭
        commands.append(DeviceCommand(
            greenhouse_id=greenhouse_id,
            device_type=DeviceType.PUMP,
            action="on" if low_soil else "off"
        ))

        # 补光灯：低于下限开，达到下限及以上关
        commands.append(DeviceCommand(
            greenhouse_id=greenhouse_id,
            device_type=DeviceType.LIGHT,
            action="on" if low_light else "off"
        ))

        return self._deduplicate_commands(commands)
    
    def _deduplicate_commands(self, commands: List[DeviceCommand]) -> List[DeviceCommand]:
        """去除重复的设备控制指令"""
        seen: Dict[str, DeviceCommand] = {}
        for cmd in commands:
            key = f"{cmd.greenhouse_id}:{cmd.device_type.value}"
            seen[key] = cmd
        return list(seen.values())

    def _manual_override_key(self, greenhouse_id: str, device_type: str) -> str:
        return f"{greenhouse_id}:{device_type}"

    def _is_in_manual_override(self, greenhouse_id: str, device_type: str) -> bool:
        key = self._manual_override_key(greenhouse_id, device_type)
        until = self._manual_override_until.get(key)
        return bool(until and datetime.now() < until)

    def _set_manual_override(self, greenhouse_id: str, device_type: str) -> None:
        key = self._manual_override_key(greenhouse_id, device_type)
        self._manual_override_until[key] = datetime.now() + timedelta(
            seconds=settings.MANUAL_OVERRIDE_SECONDS
        )

    async def evaluate_and_execute_auto_control(
        self,
        sensor_data: SensorData,
        threshold: ThresholdConfig
    ) -> List[Dict[str, Any]]:
        """
        根据阈值评估并执行自动控制，返回执行结果。
        手动控制保护窗口内的设备不会被自动控制覆盖。
        """
        commands = await self.evaluate_and_control(sensor_data, threshold)
        logger.info(
            "自动控制评估: greenhouse=%s temp=%.2f(%.2f~%.2f) hum=%.2f(%.2f~%.2f) "
            "light=%s(%s~%s) soil=%.2f(%.2f~%.2f) co2=%s(%s~%s)",
            sensor_data.greenhouse_id,
            sensor_data.temperature, threshold.temp_min, threshold.temp_max,
            sensor_data.humidity, threshold.humidity_min, threshold.humidity_max,
            sensor_data.light_intensity, threshold.light_min, threshold.light_max,
            sensor_data.soil_moisture, threshold.soil_moisture_min, threshold.soil_moisture_max,
            sensor_data.co2_concentration, threshold.co2_min, threshold.co2_max
        )
        results: List[Dict[str, Any]] = []

        for command in commands:
            device_type = command.device_type.value
            in_manual_override = self._is_in_manual_override(command.greenhouse_id, device_type)
            if (not settings.AUTO_CONTROL_STRICT_MODE) and in_manual_override:
                results.append({
                    "device_type": device_type,
                    "action": command.action,
                    "skipped": True,
                    "reason": "manual_override"
                })
                continue

            success = await self.execute_command(command, trigger_type="auto")
            results.append({
                "device_type": device_type,
                "action": command.action,
                "skipped": False,
                "success": success
            })
        logger.info("自动控制决策结果: greenhouse=%s results=%s", sensor_data.greenhouse_id, results)
        return results

    
    # ============== 设备状态管理 ==============
    
    def set_alert_service(self, alert_service: "AlertService"):
        """设置告警服务实例"""
        self._alert_service = alert_service
    
    async def execute_command(self, command: DeviceCommand, trigger_type: str = "auto") -> bool:
        """
        执行设备控制指令（模拟模式）
        
        当设备控制失败时，会触发设备故障告警。
        
        Args:
            command: 设备控制指令
            trigger_type: 触发类型 (auto/manual)
            
        Returns:
            是否执行成功
            
        Validates: Requirements 2.5, 4.4, 11.4, 12.3
        """
        success = True
        error_message = None
        
        try:
            greenhouse_id = command.greenhouse_id
            device_type = command.device_type.value
            action = command.action

            if trigger_type == "manual" and action in {"on", "off", "set"}:
                self._set_manual_override(greenhouse_id, device_type)
            
            if greenhouse_id not in self._device_status_cache:
                self._device_status_cache[greenhouse_id] = {}
            
            if action == "on":
                self._device_status_cache[greenhouse_id][device_type] = "on"
            elif action == "off":
                self._device_status_cache[greenhouse_id][device_type] = "off"
            elif action == "set" and command.value is not None:
                self._device_status_cache[greenhouse_id][device_type] = f"set:{command.value}"
            
            await self._update_device_status_in_db(greenhouse_id, device_type, 
                self._device_status_cache[greenhouse_id][device_type])
            logger.info(f"Executed command: {device_type} -> {action} for {greenhouse_id}")
        except Exception as e:
            success = False
            error_message = str(e)
            logger.error(f"Failed to execute command: {e}")
            
            # 设备控制失败时触发告警
            if self._alert_service:
                try:
                    await self._alert_service.create_device_failure_alert(
                        greenhouse_id=command.greenhouse_id,
                        command=command,
                        error_message=error_message
                    )
                except Exception as alert_error:
                    logger.error(f"Failed to create device failure alert: {alert_error}")
        
        await self._log_device_control(command.greenhouse_id, command.device_type.value,
            command.action, trigger_type, success, error_message)
        return success
    
    async def execute_command_with_alert(
        self, 
        command: DeviceCommand, 
        trigger_type: str = "auto",
        simulate_failure: bool = False
    ) -> bool:
        """
        执行设备控制指令，支持模拟失败场景
        
        此方法用于测试和演示设备故障告警功能。
        
        Args:
            command: 设备控制指令
            trigger_type: 触发类型 (auto/manual)
            simulate_failure: 是否模拟失败
            
        Returns:
            是否执行成功
        """
        if simulate_failure:
            error_message = "Simulated device failure for testing"
            logger.warning(f"Simulating device failure: {command.device_type.value}")
            
            # 记录失败日志
            await self._log_device_control(
                command.greenhouse_id, 
                command.device_type.value,
                command.action, 
                trigger_type, 
                False, 
                error_message
            )
            
            # 触发告警
            if self._alert_service:
                await self._alert_service.create_device_failure_alert(
                    greenhouse_id=command.greenhouse_id,
                    command=command,
                    error_message=error_message
                )
            
            return False
        
        return await self.execute_command(command, trigger_type)
    
    async def _update_device_status_in_db(self, greenhouse_id: str, device_type: str, status: str):
        """更新数据库中的设备状态"""
        try:
            with get_db_context() as db:
                existing = db.query(DeviceStatusModel).filter(
                    DeviceStatusModel.greenhouse_id == greenhouse_id,
                    DeviceStatusModel.device_type == device_type
                ).first()
                
                if existing:
                    existing.status = status
                    existing.last_updated = datetime.now()
                else:
                    db.add(DeviceStatusModel(
                        greenhouse_id=greenhouse_id,
                        device_type=device_type,
                        status=status,
                        last_updated=datetime.now()
                    ))
                db.commit()
        except Exception as e:
            logger.error(f"Failed to update device status: {e}")
    
    async def _log_device_control(self, greenhouse_id: str, device_type: str, action: str,
                                   trigger_type: str, success: bool, error_message: Optional[str] = None):
        """记录设备控制日志"""
        try:
            with get_db_context() as db:
                db.add(DeviceControlLogModel(
                    greenhouse_id=greenhouse_id,
                    device_type=device_type,
                    action=action,
                    trigger_type=trigger_type,
                    success=success,
                    error_message=error_message,
                    timestamp=datetime.now()
                ))
                db.commit()
        except Exception as e:
            logger.error(f"Failed to log device control: {e}")
    
    async def get_device_status(self, greenhouse_id: str, 
                                 device_type: Optional[DeviceType] = None) -> List[DeviceStatus]:
        """获取设备状态"""
        statuses: List[DeviceStatus] = []
        
        try:
            with get_db_context() as db:
                query = db.query(DeviceStatusModel).filter(
                    DeviceStatusModel.greenhouse_id == greenhouse_id)
                if device_type:
                    query = query.filter(DeviceStatusModel.device_type == device_type.value)
                
                for result in query.all():
                    statuses.append(DeviceStatus(
                        greenhouse_id=result.greenhouse_id,
                        device_type=DeviceType(result.device_type),
                        status=result.status,
                        last_updated=result.last_updated
                    ))
                if statuses:
                    return statuses
        except Exception as e:
            logger.warning(f"Failed to get device status from database: {e}")
        
        # 返回默认状态
        device_types = [device_type] if device_type else list(DeviceType)
        for dt in device_types:
            statuses.append(DeviceStatus(
                greenhouse_id=greenhouse_id,
                device_type=dt if isinstance(dt, DeviceType) else DeviceType(dt),
                status="off",
                last_updated=datetime.now()
            ))
        return statuses
    
    async def get_control_logs(self, greenhouse_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """获取设备控制日志"""
        logs = []
        try:
            with get_db_context() as db:
                results = db.query(DeviceControlLogModel).filter(
                    DeviceControlLogModel.greenhouse_id == greenhouse_id
                ).order_by(DeviceControlLogModel.timestamp.desc()).limit(limit).all()
                
                for r in results:
                    logs.append({
                        "id": r.id, "greenhouse_id": r.greenhouse_id,
                        "device_type": r.device_type, "action": r.action,
                        "trigger_type": r.trigger_type, "success": r.success,
                        "error_message": r.error_message,
                        "timestamp": r.timestamp.isoformat() if r.timestamp else None
                    })
        except Exception as e:
            logger.error(f"Failed to get control logs: {e}")
        return logs


# 全局服务实例
smart_controller_service = SmartControllerService()


def init_smart_controller_with_alert_service():
    """
    初始化智能控制服务与告警服务的集成
    
    在应用启动时调用此函数，将告警服务注入到智能控制服务中。
    """
    from services.alert_service import alert_service
    smart_controller_service.set_alert_service(alert_service)
