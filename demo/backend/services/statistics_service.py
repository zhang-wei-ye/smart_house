"""
数据统计与导出服务

实现数据统计和导出功能：
- 计算平均值、最大值、最小值
- 趋势分析(简单线性回归)
- 导出CSV格式
- 导出Excel格式
"""
from datetime import datetime
from typing import Dict, Any, List, Optional
from io import BytesIO
from decimal import Decimal
import logging

import pandas as pd
import numpy as np
from sqlalchemy import select

from models.database import SensorDataModel
from utils.database import get_db_context

logger = logging.getLogger(__name__)


class StatisticsService:
    """数据统计与导出服务"""
    
    PARAMETER_FIELDS = ['temperature', 'humidity', 'light_intensity', 'soil_moisture', 'co2_concentration']
    PARAMETER_NAMES = {
        'temperature': '温度(°C)', 'humidity': '湿度(%)', 'light_intensity': '光照强度(Lux)',
        'soil_moisture': '土壤湿度(%)', 'co2_concentration': 'CO₂浓度(ppm)'
    }
    
    def _get_sensor_data(self, greenhouse_id: str, start_time: datetime, end_time: datetime) -> List[Dict]:
        """获取指定时间范围内的传感器数据"""
        try:
            with get_db_context() as db:
                records = db.query(SensorDataModel).filter(
                    SensorDataModel.greenhouse_id == greenhouse_id,
                    SensorDataModel.timestamp >= start_time,
                    SensorDataModel.timestamp <= end_time
                ).order_by(SensorDataModel.timestamp).all()
                # 在session关闭前将数据转换为字典，避免懒加载问题
                result = []
                for r in records:
                    result.append({
                        'timestamp': r.timestamp,
                        'temperature': float(r.temperature) if r.temperature is not None else None,
                        'humidity': float(r.humidity) if r.humidity is not None else None,
                        'light_intensity': r.light_intensity,
                        'soil_moisture': float(r.soil_moisture) if r.soil_moisture is not None else None,
                        'co2_concentration': r.co2_concentration
                    })
                return result
        except Exception as e:
            logger.error(f"Failed to get sensor data: {e}")
            return []
    
    def _calculate_basic_stats(self, values: List[float]) -> Dict[str, Any]:
        """计算基本统计值"""
        if not values:
            return {'avg': None, 'max': None, 'min': None, 'count': 0}
        arr = np.array(values)
        return {
            'avg': round(float(np.mean(arr)), 2),
            'max': round(float(np.max(arr)), 2),
            'min': round(float(np.min(arr)), 2),
            'count': len(values)
        }
    
    def _calculate_linear_regression(self, timestamps: List[datetime], values: List[float]) -> Dict[str, Any]:
        """计算简单线性回归趋势"""
        if len(values) < 2:
            return {'slope': None, 'trend': 'insufficient_data'}
        x = np.array([(t - timestamps[0]).total_seconds() for t in timestamps])
        y = np.array(values)
        n = len(x)
        slope = (n * np.sum(x * y) - np.sum(x) * np.sum(y)) / (n * np.sum(x**2) - np.sum(x)**2 + 1e-10)
        slope_per_hour = slope * 3600
        if abs(slope_per_hour) < 0.01:
            trend = 'stable'
        elif slope_per_hour > 0:
            trend = 'increasing'
        else:
            trend = 'decreasing'
        return {'slope_per_hour': round(float(slope_per_hour), 4), 'trend': trend}
    
    async def calculate_statistics(self, greenhouse_id: str, start_time: datetime, end_time: datetime) -> Dict[str, Any]:
        """计算数据统计"""
        records = self._get_sensor_data(greenhouse_id, start_time, end_time)
        if not records:
            return {
                'greenhouse_id': greenhouse_id, 'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(), 'data_count': 0, 'parameters': {}
            }
        result = {
            'greenhouse_id': greenhouse_id, 'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(), 'data_count': len(records), 'parameters': {}
        }
        timestamps = [r['timestamp'] for r in records]
        for field in self.PARAMETER_FIELDS:
            values = [r[field] for r in records if r[field] is not None]
            stats = self._calculate_basic_stats(values)
            trend = self._calculate_linear_regression(timestamps[:len(values)], values)
            result['parameters'][field] = {
                'name': self.PARAMETER_NAMES[field], 'statistics': stats, 'trend': trend
            }
        return result
    
    async def export_to_csv(self, greenhouse_id: str, start_time: datetime, end_time: datetime) -> BytesIO:
        """导出CSV格式"""
        records = self._get_sensor_data(greenhouse_id, start_time, end_time)
        data = []
        for r in records:
            data.append({
                '时间': r['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                '温度(°C)': r['temperature'],
                '湿度(%)': r['humidity'],
                '光照强度(Lux)': r['light_intensity'],
                '土壤湿度(%)': r['soil_moisture'],
                'CO₂浓度(ppm)': r['co2_concentration']
            })
        df = pd.DataFrame(data)
        output = BytesIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        output.seek(0)
        return output
    
    async def export_to_excel(self, greenhouse_id: str, start_time: datetime, end_time: datetime) -> BytesIO:
        """导出Excel格式"""
        records = self._get_sensor_data(greenhouse_id, start_time, end_time)
        data = []
        for r in records:
            data.append({
                '时间': r['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                '温度(°C)': r['temperature'],
                '湿度(%)': r['humidity'],
                '光照强度(Lux)': r['light_intensity'],
                '土壤湿度(%)': r['soil_moisture'],
                'CO₂浓度(ppm)': r['co2_concentration']
            })
        df = pd.DataFrame(data)
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='传感器数据', index=False)
        output.seek(0)
        return output


# 全局服务实例
statistics_service = StatisticsService()
