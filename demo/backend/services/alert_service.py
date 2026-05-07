"""
告警服务

实现告警的创建、查询和管理功能，包括：
- create_alert: 创建告警
- get_alert_history: 获取告警历史
- mark_as_read: 标记告警已读
- 环境参数超标告警触发
- 设备控制失败告警触发

Requirements:
- 12.1: 环境参数超过阈值时发送告警通知
- 12.2: 检测到作物病害时发送病害预警通知
- 12.3: 设备故障时发送设备异常通知
- 12.5: 记录所有告警历史并支持查询
"""
from typing import List, Optional
from datetime import datetime
import uuid
import logging

from models.schemas import Alert, AlertType, AlertLevel, SensorData, ThresholdConfig, DeviceCommand
from models.database import AlertModel
from utils.database import get_db_context

logger = logging.getLogger(__name__)


class AlertService:
    """
    告警服务
    
    提供告警管理功能：
    1. 创建告警 - 创建并持久化告警记录
    2. 获取告警历史 - 查询大棚的告警记录
    3. 标记已读 - 将告警标记为已读状态
    4. 告警触发 - 环境参数超标和设备故障时触发告警
    """
    
    def __init__(self):
        """初始化告警服务"""
        pass
    
    async def create_alert(
        self,
        greenhouse_id: str,
        alert_type: AlertType,
        level: AlertLevel,
        title: str,
        message: str
    ) -> Alert:
        """
        创建告警
        
        创建一个新的告警记录并持久化到数据库。
        
        Args:
            greenhouse_id: 大棚ID
            alert_type: 告警类型 (environment, disease, device)
            level: 告警级别 (info, warning, critical)
            title: 告警标题
            message: 告警消息详情
            
        Returns:
            创建的告警对象
            
        Validates: Requirements 12.1, 12.2, 12.3
        """
        alert_id = str(uuid.uuid4())
        timestamp = datetime.now()
        
        # 创建告警对象
        alert = Alert(
            alert_id=alert_id,
            greenhouse_id=greenhouse_id,
            alert_type=alert_type,
            alert_level=level,
            title=title,
            message=message,
            timestamp=timestamp,
            is_read=False
        )
        
        # 持久化到数据库
        try:
            with get_db_context() as db:
                alert_model = AlertModel(
                    id=alert_id,
                    greenhouse_id=greenhouse_id,
                    alert_type=alert_type.value,
                    alert_level=level.value,
                    title=title,
                    message=message,
                    is_read=False,
                    created_at=timestamp
                )
                db.add(alert_model)
                db.commit()
            logger.info(f"Created alert: {alert_id} - {title}")
        except Exception as e:
            logger.error(f"Failed to persist alert to database: {e}")
            # 即使数据库保存失败，仍返回告警对象
        
        return alert
    
    async def send_notification(
        self,
        alert: Alert,
        channels: List[str]
    ) -> bool:
        """
        发送通知
        
        通过指定渠道发送告警通知（模拟实现）。
        
        Args:
            alert: 告警对象
            channels: 通知渠道列表 (sms, push)
            
        Returns:
            是否发送成功
            
        Validates: Requirements 12.4
        """
        # 模拟发送通知
        for channel in channels:
            if channel == "sms":
                logger.info(f"[SMS] Sending alert notification: {alert.title}")
            elif channel == "push":
                logger.info(f"[PUSH] Sending alert notification: {alert.title}")
            else:
                logger.warning(f"Unknown notification channel: {channel}")
        
        return True
    
    async def get_alert_history(
        self,
        greenhouse_id: str,
        limit: int = 100,
        include_read: bool = True
    ) -> List[Alert]:
        """
        获取告警历史
        
        查询指定大棚的告警历史记录。
        
        Args:
            greenhouse_id: 大棚ID
            limit: 返回记录数量限制，默认100
            include_read: 是否包含已读告警，默认True
            
        Returns:
            告警列表，按时间倒序排列
            
        Validates: Requirements 12.5
        """
        alerts: List[Alert] = []
        
        try:
            with get_db_context() as db:
                query = db.query(AlertModel).filter(
                    AlertModel.greenhouse_id == greenhouse_id
                )
                
                if not include_read:
                    query = query.filter(AlertModel.is_read == False)
                
                results = query.order_by(
                    AlertModel.created_at.desc()
                ).limit(limit).all()
                
                for result in results:
                    alerts.append(Alert(
                        alert_id=result.id,
                        greenhouse_id=result.greenhouse_id,
                        alert_type=AlertType(result.alert_type),
                        alert_level=AlertLevel(result.alert_level),
                        title=result.title,
                        message=result.message or "",
                        timestamp=result.created_at,
                        is_read=result.is_read or False
                    ))
            logger.debug(f"Retrieved {len(alerts)} alerts for greenhouse {greenhouse_id}")
        except Exception as e:
            logger.error(f"Failed to get alert history: {e}")
        
        return alerts
    
    async def mark_as_read(self, alert_id: str) -> bool:
        """
        标记告警为已读
        
        将指定告警标记为已读状态。
        
        Args:
            alert_id: 告警ID
            
        Returns:
            是否标记成功
            
        Validates: Requirements 12.5
        """
        try:
            with get_db_context() as db:
                alert = db.query(AlertModel).filter(
                    AlertModel.id == alert_id
                ).first()
                
                if alert:
                    alert.is_read = True
                    db.commit()
                    logger.info(f"Marked alert {alert_id} as read")
                    return True
                else:
                    logger.warning(f"Alert not found: {alert_id}")
                    return False
        except Exception as e:
            logger.error(f"Failed to mark alert as read: {e}")
            return False
    
    async def get_alert_by_id(self, alert_id: str) -> Optional[Alert]:
        """
        根据ID获取告警
        
        Args:
            alert_id: 告警ID
            
        Returns:
            告警对象，如果不存在则返回None
        """
        try:
            with get_db_context() as db:
                result = db.query(AlertModel).filter(
                    AlertModel.id == alert_id
                ).first()
                
                if result:
                    return Alert(
                        alert_id=result.id,
                        greenhouse_id=result.greenhouse_id,
                        alert_type=AlertType(result.alert_type),
                        alert_level=AlertLevel(result.alert_level),
                        title=result.title,
                        message=result.message or "",
                        timestamp=result.created_at,
                        is_read=result.is_read or False
                    )
        except Exception as e:
            logger.error(f"Failed to get alert by id: {e}")
        
        return None
    
    async def get_unread_count(self, greenhouse_id: str) -> int:
        """
        获取未读告警数量
        
        Args:
            greenhouse_id: 大棚ID
            
        Returns:
            未读告警数量
        """
        try:
            with get_db_context() as db:
                count = db.query(AlertModel).filter(
                    AlertModel.greenhouse_id == greenhouse_id,
                    AlertModel.is_read == False
                ).count()
                return count
        except Exception as e:
            logger.error(f"Failed to get unread count: {e}")
            return 0
    
    # ============== 告警触发逻辑 ==============
    
    async def check_environment_alerts(
        self,
        sensor_data: SensorData,
        threshold: ThresholdConfig
    ) -> List[Alert]:
        """
        检查环境参数并触发告警
        
        当环境参数超过阈值时，自动创建相应的告警。
        
        Args:
            sensor_data: 传感器数据
            threshold: 阈值配置
            
        Returns:
            创建的告警列表
            
        Validates: Requirements 12.1
        """
        alerts: List[Alert] = []
        greenhouse_id = sensor_data.greenhouse_id
        
        # 温度超标检查
        if sensor_data.temperature > threshold.temp_max:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.WARNING,
                title="温度过高告警",
                message=f"当前温度 {sensor_data.temperature}°C 超过上限 {threshold.temp_max}°C"
            )
            alerts.append(alert)
        elif sensor_data.temperature < threshold.temp_min:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.WARNING,
                title="温度过低告警",
                message=f"当前温度 {sensor_data.temperature}°C 低于下限 {threshold.temp_min}°C"
            )
            alerts.append(alert)
        
        # 湿度超标检查
        if sensor_data.humidity > threshold.humidity_max:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.WARNING,
                title="湿度过高告警",
                message=f"当前湿度 {sensor_data.humidity}% 超过上限 {threshold.humidity_max}%"
            )
            alerts.append(alert)
        elif sensor_data.humidity < threshold.humidity_min:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.WARNING,
                title="湿度过低告警",
                message=f"当前湿度 {sensor_data.humidity}% 低于下限 {threshold.humidity_min}%"
            )
            alerts.append(alert)
        
        # CO₂浓度超标检查
        if sensor_data.co2_concentration > threshold.co2_max:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.WARNING,
                title="CO₂浓度过高告警",
                message=f"当前CO₂浓度 {sensor_data.co2_concentration}ppm 超过上限 {threshold.co2_max}ppm"
            )
            alerts.append(alert)
        elif sensor_data.co2_concentration < threshold.co2_min:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.INFO,
                title="CO₂浓度过低提示",
                message=f"当前CO₂浓度 {sensor_data.co2_concentration}ppm 低于下限 {threshold.co2_min}ppm"
            )
            alerts.append(alert)
        
        # 土壤湿度超标检查
        if sensor_data.soil_moisture < threshold.soil_moisture_min:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.WARNING,
                title="土壤湿度过低告警",
                message=f"当前土壤湿度 {sensor_data.soil_moisture}% 低于下限 {threshold.soil_moisture_min}%"
            )
            alerts.append(alert)
        elif sensor_data.soil_moisture > threshold.soil_moisture_max:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.INFO,
                title="土壤湿度过高提示",
                message=f"当前土壤湿度 {sensor_data.soil_moisture}% 超过上限 {threshold.soil_moisture_max}%"
            )
            alerts.append(alert)
        
        # 光照强度超标检查
        if sensor_data.light_intensity < threshold.light_min:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.INFO,
                title="光照不足提示",
                message=f"当前光照强度 {sensor_data.light_intensity}Lux 低于下限 {threshold.light_min}Lux"
            )
            alerts.append(alert)
        elif sensor_data.light_intensity > threshold.light_max:
            alert = await self.create_alert(
                greenhouse_id=greenhouse_id,
                alert_type=AlertType.ENVIRONMENT,
                level=AlertLevel.INFO,
                title="光照过强提示",
                message=f"当前光照强度 {sensor_data.light_intensity}Lux 超过上限 {threshold.light_max}Lux"
            )
            alerts.append(alert)
        
        if alerts:
            logger.info(f"Generated {len(alerts)} environment alerts for greenhouse {greenhouse_id}")
        
        return alerts
    
    async def create_device_failure_alert(
        self,
        greenhouse_id: str,
        command: DeviceCommand,
        error_message: str
    ) -> Alert:
        """
        创建设备控制失败告警
        
        当设备控制指令执行失败时，创建设备故障告警。
        
        Args:
            greenhouse_id: 大棚ID
            command: 失败的设备控制指令
            error_message: 错误信息
            
        Returns:
            创建的告警对象
            
        Validates: Requirements 2.5, 4.4, 11.4, 12.3
        """
        device_names = {
            "fan": "风扇",
            "pump": "水泵",
            "heater": "加热器",
            "light": "补光灯",
            "shade": "遮阳帘",
            "window": "电动窗"
        }
        
        device_name = device_names.get(command.device_type.value, command.device_type.value)
        action_names = {"on": "开启", "off": "关闭", "set": "设置"}
        action_name = action_names.get(command.action, command.action)
        
        alert = await self.create_alert(
            greenhouse_id=greenhouse_id,
            alert_type=AlertType.DEVICE,
            level=AlertLevel.CRITICAL,
            title=f"{device_name}控制失败",
            message=f"设备 {device_name} {action_name}操作失败: {error_message}"
        )
        
        logger.warning(f"Device failure alert created for {device_name} in greenhouse {greenhouse_id}")
        return alert
    
    async def create_disease_alert(
        self,
        greenhouse_id: str,
        disease_type: str,
        confidence: float,
        image_url: str
    ) -> Alert:
        """
        创建病害检测告警
        
        当检测到高置信度病害时，创建病害告警。
        
        Args:
            greenhouse_id: 大棚ID
            disease_type: 病害类型
            confidence: 置信度
            image_url: 检测图像URL
            
        Returns:
            创建的告警对象
            
        Validates: Requirements 8.3, 12.2
        """
        # 根据置信度确定告警级别
        if confidence >= 0.9:
            level = AlertLevel.CRITICAL
        elif confidence >= 0.8:
            level = AlertLevel.WARNING
        else:
            level = AlertLevel.INFO
        
        alert = await self.create_alert(
            greenhouse_id=greenhouse_id,
            alert_type=AlertType.DISEASE,
            level=level,
            title=f"检测到病害: {disease_type}",
            message=f"检测到 {disease_type}，置信度: {confidence:.1%}。检测图像: {image_url}"
        )
        
        logger.warning(f"Disease alert created: {disease_type} (confidence: {confidence:.1%})")
        return alert


# 全局服务实例
alert_service = AlertService()
