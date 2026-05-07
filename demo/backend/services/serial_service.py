"""
串口传感器数据读取服务

通过串口（CH340）读取硬件传感器的JSON数据，解析后存入数据库。
数据格式: {"temperature": 25.5, "humidity": 65.0, "soil_moisture": 60.0, "co2": 600, "illuminance": 101}
"""
import json
import asyncio
import logging
from datetime import datetime
from typing import Optional

import serial
import serial.tools.list_ports

from config import settings
from models.database import SensorDataModel
from services.runtime_state import get_active_greenhouse_id
from utils.database import get_async_db_context

logger = logging.getLogger(__name__)

# 默认大棚ID
DEFAULT_GREENHOUSE_ID = "GH001"


class SerialSensorService:
    """串口传感器数据读取服务"""

    def __init__(self, port: str, baudrate: int = 9600):
        self.port = port
        self.baudrate = baudrate
        self._serial: Optional[serial.Serial] = None
        self._running = False
        self._task: Optional[asyncio.Task] = None

    def _open(self) -> bool:
        try:
            self._serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=2
            )
            logger.info(f"串口已打开: {self.port} @ {self.baudrate}bps")
            return True
        except serial.SerialException as e:
            logger.error(f"打开串口失败 {self.port}: {e}")
            return False

    def _close(self):
        if self._serial and self._serial.is_open:
            self._serial.close()
            logger.info(f"串口已关闭: {self.port}")

    def _parse(self, line: str) -> Optional[dict]:
        """解析JSON数据行"""
        try:
            data = json.loads(line.strip())
            required = {"temperature", "humidity", "soil_moisture", "co2", "illuminance"}
            if not required.issubset(data.keys()):
                logger.warning(f"数据字段不完整: {data}")
                return None
            return data
        except json.JSONDecodeError as e:
            logger.warning(f"JSON解析失败: {line!r}, 错误: {e}")
            return None

    async def _store(self, data: dict):
        """将解析后的数据存入数据库，并触发告警检查"""
        try:
            target_greenhouse_id = get_active_greenhouse_id(DEFAULT_GREENHOUSE_ID)
            async with get_async_db_context() as db:
                record = SensorDataModel(
                    greenhouse_id=target_greenhouse_id,
                    temperature=float(data["temperature"]),
                    humidity=float(data["humidity"]),
                    light_intensity=int(data["illuminance"]),
                    soil_moisture=float(data["soil_moisture"]),
                    co2_concentration=int(data["co2"]),
                    timestamp=datetime.now()
                )
                db.add(record)
                await db.commit()

            logger.info(
                f"传感器数据已存储 - 温度:{data['temperature']}°C "
                f"湿度:{data['humidity']}% 土壤:{data['soil_moisture']}% "
                f"CO₂:{data['co2']}ppm 光照:{data['illuminance']}Lux"
            )

            # 触发告警检查
            await self._check_alerts(data, target_greenhouse_id)

        except Exception as e:
            logger.error(f"存储传感器数据失败: {e}")

    async def _check_alerts(self, data: dict, greenhouse_id: str):
        """检查环境参数，触发告警并执行自动控制"""
        try:
            from models.schemas import SensorData
            from services.alert_service import alert_service
            from services.smart_controller_service import smart_controller_service

            sensor_data = SensorData(
                greenhouse_id=greenhouse_id,
                temperature=float(data["temperature"]),
                humidity=float(data["humidity"]),
                light_intensity=int(data["illuminance"]),
                soil_moisture=float(data["soil_moisture"]),
                co2_concentration=int(data["co2"]),
                timestamp=datetime.now()
            )

            threshold = await smart_controller_service.get_threshold_for_greenhouse(greenhouse_id)
            if threshold:
                alerts = await alert_service.check_environment_alerts(sensor_data, threshold)
                if alerts:
                    logger.info(f"触发了 {len(alerts)} 个环境告警")

                if settings.AUTO_CONTROL_ENABLED:
                    auto_results = await smart_controller_service.evaluate_and_execute_auto_control(
                        sensor_data,
                        threshold
                    )
                    executed_count = len([r for r in auto_results if not r.get("skipped")])
                    skipped_count = len([r for r in auto_results if r.get("skipped")])
                    if executed_count or skipped_count:
                        logger.info(
                            f"自动控制评估完成: 执行{executed_count}条, "
                            f"手动保护跳过{skipped_count}条"
                        )
        except Exception as e:
            logger.error(f"告警检查失败: {e}")

    async def _read_loop(self):
        """异步读取串口数据的主循环"""
        while self._running:
            try:
                if not self._serial or not self._serial.is_open:
                    logger.warning("串口未打开，尝试重连...")
                    if not self._open():
                        await asyncio.sleep(5)
                        continue

                # 在线程池中执行阻塞读取
                line = await asyncio.get_event_loop().run_in_executor(
                    None, self._readline
                )

                if line:
                    parsed = self._parse(line)
                    if parsed:
                        await self._store(parsed)

            except Exception as e:
                logger.error(f"串口读取异常: {e}")
                self._close()
                await asyncio.sleep(3)

    def _readline(self) -> Optional[str]:
        """同步读取一行（在线程池中调用）"""
        try:
            if self._serial and self._serial.in_waiting > 0:
                return self._serial.readline().decode("utf-8", errors="ignore")
            return None
        except Exception as e:
            logger.error(f"读取串口数据失败: {e}")
            return None

    def start(self):
        """启动串口读取服务"""
        if self._running:
            return
        if not self._open():
            logger.error("串口服务启动失败")
            return
        self._running = True
        self._task = asyncio.create_task(self._read_loop())
        logger.info("串口传感器服务已启动")

    async def stop(self):
        """停止串口读取服务"""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._close()
        logger.info("串口传感器服务已停止")


# 全局实例，端口和波特率从配置读取
serial_service = SerialSensorService(
    port=settings.SERIAL_PORT,
    baudrate=settings.SERIAL_BAUDRATE
)
