"""
环境监测服务

实现环境数据的接收、存储和查询功能。
- receive_sensor_data: 接收并存储传感器数据
- get_current_status: 获取当前环境状态
- get_history_data: 获取历史数据(支持时间范围查询)

Requirements: 1.6, 13.2
"""
from datetime import datetime
from typing import List, Optional
import logging

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from models.schemas import SensorData
from models.database import SensorDataModel
from utils.database import get_async_db_context

logger = logging.getLogger(__name__)


class EnvironmentMonitorService:
    """
    环境监测服务
    
    负责处理传感器数据的接收、存储和查询操作。
    支持异步数据库操作，提高并发性能。
    """
    
    async def receive_sensor_data(self, data: SensorData) -> bool:
        """
        接收并存储传感器数据
        
        将传感器采集的环境数据存储到数据库中。
        数据包括温度、湿度、光照强度、土壤湿度和CO2浓度。
        
        Args:
            data: 传感器数据对象，包含所有环境参数
            
        Returns:
            bool: 存储成功返回True，失败返回False
        """
        try:
            async with get_async_db_context() as db:
                sensor_record = SensorDataModel(
                    greenhouse_id=data.greenhouse_id,
                    temperature=data.temperature,
                    humidity=data.humidity,
                    light_intensity=data.light_intensity,
                    soil_moisture=data.soil_moisture,
                    co2_concentration=data.co2_concentration,
                    timestamp=data.timestamp
                )
                db.add(sensor_record)
                
            logger.info(
                f"Sensor data stored for greenhouse {data.greenhouse_id}"
            )
            return True
            
        except Exception as e:
            logger.error(f"Failed to store sensor data: {e}")
            return False
    
    async def receive_sensor_data_with_session(
        self, 
        data: SensorData, 
        db: AsyncSession
    ) -> bool:
        """
        使用外部会话接收并存储传感器数据
        
        Args:
            data: 传感器数据对象
            db: 外部提供的异步数据库会话
            
        Returns:
            bool: 存储成功返回True，失败返回False
        """
        try:
            sensor_record = SensorDataModel(
                greenhouse_id=data.greenhouse_id,
                temperature=data.temperature,
                humidity=data.humidity,
                light_intensity=data.light_intensity,
                soil_moisture=data.soil_moisture,
                co2_concentration=data.co2_concentration,
                timestamp=data.timestamp
            )
            db.add(sensor_record)
            await db.flush()
            
            logger.info(
                f"Sensor data added for greenhouse {data.greenhouse_id}"
            )
            return True
            
        except Exception as e:
            logger.error(f"Failed to add sensor data: {e}")
            return False
    
    async def get_current_status(self, greenhouse_id: str) -> Optional[SensorData]:
        """
        获取当前环境状态
        
        查询指定大棚的最新传感器数据。
        
        Args:
            greenhouse_id: 大棚ID
            
        Returns:
            Optional[SensorData]: 最新的传感器数据，无数据返回None
        """
        try:
            async with get_async_db_context() as db:
                stmt = (
                    select(SensorDataModel)
                    .where(SensorDataModel.greenhouse_id == greenhouse_id)
                    .order_by(desc(SensorDataModel.timestamp))
                    .limit(1)
                )
                
                result = await db.execute(stmt)
                record = result.scalar_one_or_none()
                
                if record is None:
                    logger.warning(
                        f"No sensor data found for greenhouse {greenhouse_id}"
                    )
                    return None
                
                return self._model_to_schema(record)
                
        except Exception as e:
            logger.error(
                f"Failed to get current status for {greenhouse_id}: {e}"
            )
            return None
    
    async def get_current_status_with_session(
        self, 
        greenhouse_id: str, 
        db: AsyncSession
    ) -> Optional[SensorData]:
        """
        使用外部会话获取当前环境状态
        
        Args:
            greenhouse_id: 大棚ID
            db: 外部提供的异步数据库会话
            
        Returns:
            Optional[SensorData]: 最新的传感器数据
        """
        try:
            stmt = (
                select(SensorDataModel)
                .where(SensorDataModel.greenhouse_id == greenhouse_id)
                .order_by(desc(SensorDataModel.timestamp))
                .limit(1)
            )
            
            result = await db.execute(stmt)
            record = result.scalar_one_or_none()
            
            if record is None:
                return None
            
            return self._model_to_schema(record)
            
        except Exception as e:
            logger.error(f"Failed to get current status: {e}")
            return None
    
    async def get_history_data(
        self,
        greenhouse_id: str,
        start_time: datetime,
        end_time: datetime,
        limit: Optional[int] = None
    ) -> List[SensorData]:
        """
        获取历史数据(支持时间范围查询)
        
        查询指定大棚在指定时间范围内的所有传感器数据。
        数据按时间升序排列。
        
        Args:
            greenhouse_id: 大棚ID
            start_time: 查询开始时间（包含）
            end_time: 查询结束时间（包含）
            limit: 可选的结果数量限制
            
        Returns:
            List[SensorData]: 历史传感器数据列表，按时间升序排列
        """
        try:
            async with get_async_db_context() as db:
                stmt = (
                    select(SensorDataModel)
                    .where(
                        SensorDataModel.greenhouse_id == greenhouse_id,
                        SensorDataModel.timestamp >= start_time,
                        SensorDataModel.timestamp <= end_time
                    )
                    .order_by(SensorDataModel.timestamp)
                )
                
                if limit is not None and limit > 0:
                    stmt = stmt.limit(limit)
                
                result = await db.execute(stmt)
                records = result.scalars().all()
                
                sensor_data_list = [
                    self._model_to_schema(record) for record in records
                ]
                
                logger.info(
                    f"Retrieved {len(sensor_data_list)} records for "
                    f"greenhouse {greenhouse_id}"
                )
                
                return sensor_data_list
                
        except Exception as e:
            logger.error(
                f"Failed to get history data for {greenhouse_id}: {e}"
            )
            return []
    
    async def get_history_data_with_session(
        self,
        greenhouse_id: str,
        start_time: datetime,
        end_time: datetime,
        db: AsyncSession,
        limit: Optional[int] = None
    ) -> List[SensorData]:
        """
        使用外部会话获取历史数据
        
        Args:
            greenhouse_id: 大棚ID
            start_time: 查询开始时间
            end_time: 查询结束时间
            db: 外部提供的异步数据库会话
            limit: 可选的结果数量限制
            
        Returns:
            List[SensorData]: 历史传感器数据列表
        """
        try:
            stmt = (
                select(SensorDataModel)
                .where(
                    SensorDataModel.greenhouse_id == greenhouse_id,
                    SensorDataModel.timestamp >= start_time,
                    SensorDataModel.timestamp <= end_time
                )
                .order_by(SensorDataModel.timestamp)
            )
            
            if limit is not None and limit > 0:
                stmt = stmt.limit(limit)
            
            result = await db.execute(stmt)
            records = result.scalars().all()
            
            return [self._model_to_schema(record) for record in records]
            
        except Exception as e:
            logger.error(f"Failed to get history data: {e}")
            return []
    
    def _model_to_schema(self, record: SensorDataModel) -> SensorData:
        """
        将数据库模型转换为Pydantic模型
        
        Args:
            record: 数据库记录
            
        Returns:
            SensorData: Pydantic数据模型
        """
        return SensorData(
            greenhouse_id=record.greenhouse_id,
            temperature=float(record.temperature) if record.temperature else 0.0,
            humidity=float(record.humidity) if record.humidity else 0.0,
            light_intensity=record.light_intensity or 0,
            soil_moisture=float(record.soil_moisture) if record.soil_moisture else 0.0,
            co2_concentration=record.co2_concentration or 0,
            timestamp=record.timestamp
        )


# 创建服务单例，方便其他模块使用
environment_service = EnvironmentMonitorService()
