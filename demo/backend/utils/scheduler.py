"""
定时任务调度器

使用APScheduler实现定时任务调度，支持：
- 模拟数据生成任务（每30秒）
- 任务的启动、暂停、恢复、移除
- 与FastAPI生命周期集成

Requirements: 1.1, 1.6
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR, JobExecutionEvent
from typing import Callable, Optional, Dict, Any
from datetime import datetime
import logging
from sqlalchemy import select

from config import settings
from utils.data_simulator import data_simulator
from utils.database import get_async_db_context
from models.database import SensorDataModel
from models.schemas import SensorData
from services.runtime_state import get_active_greenhouse_id

logger = logging.getLogger(__name__)

# 默认大棚ID（用于模拟数据生成）
DEFAULT_GREENHOUSE_ID = "GH001"


class TaskScheduler:
    """
    定时任务调度器
    
    使用单例模式确保全局只有一个调度器实例。
    支持添加、移除、暂停、恢复定时任务。
    
    Example:
        from utils.scheduler import task_scheduler
        
        # 启动调度器
        task_scheduler.start()
        
        # 添加自定义任务
        task_scheduler.add_interval_job(
            func=my_task,
            job_id="my_task",
            seconds=60
        )
        
        # 关闭调度器
        task_scheduler.shutdown()
    """
    
    _instance: Optional['TaskScheduler'] = None
    _scheduler: Optional[AsyncIOScheduler] = None
    _initialized: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._scheduler = AsyncIOScheduler(
                timezone='Asia/Shanghai',
                job_defaults={
                    'coalesce': True,  # 合并错过的任务
                    'max_instances': 1,  # 同一任务最大并发实例数
                    'misfire_grace_time': 30  # 错过执行的容忍时间（秒）
                }
            )
            # 添加任务执行事件监听
            self._scheduler.add_listener(
                self._job_listener,
                EVENT_JOB_EXECUTED | EVENT_JOB_ERROR
            )
            self._initialized = True
            logger.info("任务调度器初始化完成")
    
    @property
    def scheduler(self) -> AsyncIOScheduler:
        """获取调度器实例"""
        return self._scheduler
    
    @property
    def is_running(self) -> bool:
        """检查调度器是否正在运行"""
        return self._scheduler.running if self._scheduler else False
    
    def _job_listener(self, event: JobExecutionEvent):
        """
        任务执行事件监听器
        
        Args:
            event: 任务执行事件
        """
        if event.exception:
            logger.error(
                f"任务执行失败: {event.job_id}, "
                f"错误: {event.exception}"
            )
        else:
            logger.debug(f"任务执行成功: {event.job_id}")
    
    def start(self):
        """启动调度器"""
        if not self._scheduler.running:
            self._scheduler.start()
            logger.info("任务调度器已启动")
    
    def shutdown(self, wait: bool = True):
        """
        关闭调度器
        
        Args:
            wait: 是否等待正在执行的任务完成
        """
        if self._scheduler.running:
            self._scheduler.shutdown(wait=wait)
            logger.info("任务调度器已关闭")
    
    def add_interval_job(
        self,
        func: Callable,
        job_id: str,
        seconds: int,
        start_date: Optional[datetime] = None,
        **kwargs
    ) -> bool:
        """
        添加间隔执行任务
        
        Args:
            func: 任务函数（支持异步函数）
            job_id: 任务唯一标识
            seconds: 执行间隔（秒）
            start_date: 首次执行时间，默认立即执行
            **kwargs: 传递给任务函数的参数
            
        Returns:
            bool: 是否添加成功
        """
        try:
            self._scheduler.add_job(
                func,
                trigger=IntervalTrigger(seconds=seconds, start_date=start_date),
                id=job_id,
                replace_existing=True,
                kwargs=kwargs
            )
            logger.info(f"已添加定时任务: {job_id}, 间隔: {seconds}秒")
            return True
        except Exception as e:
            logger.error(f"添加定时任务失败: {job_id}, 错误: {e}")
            return False
    
    def remove_job(self, job_id: str) -> bool:
        """
        移除任务
        
        Args:
            job_id: 任务ID
            
        Returns:
            bool: 是否移除成功
        """
        try:
            self._scheduler.remove_job(job_id)
            logger.info(f"已移除定时任务: {job_id}")
            return True
        except Exception as e:
            logger.warning(f"移除任务失败: {job_id}, 错误: {e}")
            return False
    
    def pause_job(self, job_id: str) -> bool:
        """
        暂停任务
        
        Args:
            job_id: 任务ID
            
        Returns:
            bool: 是否暂停成功
        """
        try:
            self._scheduler.pause_job(job_id)
            logger.info(f"已暂停定时任务: {job_id}")
            return True
        except Exception as e:
            logger.warning(f"暂停任务失败: {job_id}, 错误: {e}")
            return False
    
    def resume_job(self, job_id: str) -> bool:
        """
        恢复任务
        
        Args:
            job_id: 任务ID
            
        Returns:
            bool: 是否恢复成功
        """
        try:
            self._scheduler.resume_job(job_id)
            logger.info(f"已恢复定时任务: {job_id}")
            return True
        except Exception as e:
            logger.warning(f"恢复任务失败: {job_id}, 错误: {e}")
            return False
    
    def get_job(self, job_id: str) -> Optional[Any]:
        """
        获取任务信息
        
        Args:
            job_id: 任务ID
            
        Returns:
            任务对象，不存在返回None
        """
        return self._scheduler.get_job(job_id)
    
    def get_jobs(self) -> list:
        """
        获取所有任务
        
        Returns:
            任务列表
        """
        return self._scheduler.get_jobs()
    
    def get_job_status(self) -> Dict[str, Any]:
        """
        获取所有任务状态
        
        Returns:
            任务状态字典
        """
        jobs = self._scheduler.get_jobs()
        return {
            "running": self._scheduler.running,
            "job_count": len(jobs),
            "jobs": [
                {
                    "id": job.id,
                    "name": job.name,
                    "next_run_time": str(job.next_run_time) if job.next_run_time else None,
                    "pending": job.pending
                }
                for job in jobs
            ]
        }


# 全局调度器实例
task_scheduler = TaskScheduler()


# ============== 定时任务函数 ==============

async def generate_and_store_sensor_data(greenhouse_id: str = DEFAULT_GREENHOUSE_ID):
    """
    生成模拟传感器数据并存储到数据库
    
    此任务每30秒执行一次，生成模拟的环境数据并存储。
    同时检查环境参数是否超标，触发相应告警。
    
    Args:
        greenhouse_id: 大棚ID
        
    Requirements: 1.1, 1.6, 12.1
    """
    try:
        target_greenhouse_id = get_active_greenhouse_id(greenhouse_id)
        # 生成模拟数据
        sensor_data = data_simulator.generate_sensor_data(target_greenhouse_id)
        
        logger.info(
            f"生成模拟数据 - 大棚: {target_greenhouse_id}, "
            f"温度: {sensor_data.temperature}°C, "
            f"湿度: {sensor_data.humidity}%, "
            f"光照: {sensor_data.light_intensity}Lux, "
            f"土壤湿度: {sensor_data.soil_moisture}%, "
            f"CO₂: {sensor_data.co2_concentration}ppm"
        )
        
        # 存储到数据库
        async with get_async_db_context() as db:
            db_record = SensorDataModel(
                greenhouse_id=sensor_data.greenhouse_id,
                temperature=sensor_data.temperature,
                humidity=sensor_data.humidity,
                light_intensity=sensor_data.light_intensity,
                soil_moisture=sensor_data.soil_moisture,
                co2_concentration=sensor_data.co2_concentration,
                timestamp=sensor_data.timestamp
            )
            db.add(db_record)
            await db.commit()
            
        logger.debug(f"传感器数据已存储到数据库: {target_greenhouse_id}")
        
        # 检查环境参数、触发告警并执行自动控制
        await check_environment_and_control(sensor_data)
        
    except Exception as e:
        logger.error(f"生成或存储传感器数据失败: {e}")
        raise


async def check_environment_and_control(sensor_data):
    """
    检查环境参数、触发告警并执行自动控制
    
    当环境参数超过阈值时，自动创建告警。
    
    Args:
        sensor_data: 传感器数据
        
    Requirements: 12.1
    """
    try:
        from services.alert_service import alert_service
        from services.smart_controller_service import smart_controller_service
        
        threshold = await smart_controller_service.get_threshold_for_greenhouse(sensor_data.greenhouse_id)
        
        if threshold:
            # 检查环境参数并触发告警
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
        else:
            logger.warning("未找到阈值配置，跳过环境告警检查")
            
    except Exception as e:
        logger.error(f"检查环境告警失败: {e}")


async def run_auto_control_for_latest_data(greenhouse_id: str = DEFAULT_GREENHOUSE_ID):
    """
    使用数据库最新一条环境数据执行自动控制。
    即使暂时没有新采样数据，也会按阈值周期性评估设备开关。
    """
    if not settings.AUTO_CONTROL_ENABLED:
        return

    try:
        from services.smart_controller_service import smart_controller_service

        async with get_async_db_context() as db:
            greenhouse_ids_result = await db.execute(
                select(SensorDataModel.greenhouse_id).distinct()
            )
            greenhouse_ids = [gid for gid in greenhouse_ids_result.scalars().all() if gid]

        # 兼容没有历史数据或刚启动时的默认场景
        if not greenhouse_ids:
            target_greenhouse_id = get_active_greenhouse_id(greenhouse_id)
            greenhouse_ids = [target_greenhouse_id] if target_greenhouse_id else []

        for gid in greenhouse_ids:
            async with get_async_db_context() as db:
                latest_result = await db.execute(
                    select(SensorDataModel)
                    .where(SensorDataModel.greenhouse_id == gid)
                    .order_by(SensorDataModel.timestamp.desc())
                    .limit(1)
                )
                latest = latest_result.scalars().first()

            if not latest:
                logger.debug(f"自动控制跳过：{gid}暂无环境数据")
                continue

            sensor_data = SensorData(
                greenhouse_id=latest.greenhouse_id,
                temperature=float(latest.temperature),
                humidity=float(latest.humidity),
                light_intensity=int(latest.light_intensity),
                soil_moisture=float(latest.soil_moisture),
                co2_concentration=int(latest.co2_concentration),
                timestamp=latest.timestamp
            )
            threshold = await smart_controller_service.get_threshold_for_greenhouse(gid)
            if not threshold:
                continue

            auto_results = await smart_controller_service.evaluate_and_execute_auto_control(
                sensor_data,
                threshold
            )
            executed_count = len([r for r in auto_results if not r.get("skipped")])
            skipped_count = len([r for r in auto_results if r.get("skipped")])
            if executed_count or skipped_count:
                logger.info(
                    f"自动控制任务完成: greenhouse={gid} 执行{executed_count}条, "
                    f"手动保护跳过{skipped_count}条"
                )
    except Exception as e:
        logger.error(f"自动控制任务失败: {e}")


# ============== 调度器初始化函数 ==============

def setup_scheduled_tasks():
    """
    设置所有定时任务
    
    在应用启动时调用此函数，配置所有需要的定时任务。
    同时初始化告警服务与智能控制服务的集成。
    """
    # 初始化智能控制服务与告警服务的集成
    try:
        from services.smart_controller_service import init_smart_controller_with_alert_service
        init_smart_controller_with_alert_service()
        logger.info("已初始化智能控制服务与告警服务的集成")
    except Exception as e:
        logger.warning(f"初始化告警服务集成失败: {e}")
    
    if settings.SIMULATOR_ENABLED:
        # 添加模拟数据生成任务
        task_scheduler.add_interval_job(
            func=generate_and_store_sensor_data,
            job_id="sensor_data_simulator",
            seconds=settings.SIMULATOR_INTERVAL,
            greenhouse_id=DEFAULT_GREENHOUSE_ID
        )
        logger.info(
            f"已配置模拟数据生成任务，间隔: {settings.SIMULATOR_INTERVAL}秒"
        )
    else:
        logger.info("模拟器已禁用，跳过模拟数据任务")

    if settings.AUTO_CONTROL_ENABLED:
        task_scheduler.add_interval_job(
            func=run_auto_control_for_latest_data,
            job_id="auto_control_executor",
            seconds=settings.AUTO_CONTROL_INTERVAL,
            greenhouse_id=DEFAULT_GREENHOUSE_ID
        )
        logger.info(
            f"已配置自动控制任务，间隔: {settings.AUTO_CONTROL_INTERVAL}秒"
        )


def start_scheduler():
    """
    启动调度器并设置定时任务
    
    在FastAPI应用启动时调用。
    """
    setup_scheduled_tasks()
    task_scheduler.start()
    logger.info("定时任务调度器启动完成")


def stop_scheduler():
    """
    停止调度器
    
    在FastAPI应用关闭时调用。
    """
    task_scheduler.shutdown(wait=True)
    logger.info("定时任务调度器已停止")


# ============== FastAPI生命周期集成 ==============

async def scheduler_startup():
    """
    FastAPI启动事件处理器
    
    用于在应用启动时初始化调度器。
    
    Example:
        from fastapi import FastAPI
        from utils.scheduler import scheduler_startup, scheduler_shutdown
        
        app = FastAPI()
        
        @app.on_event("startup")
        async def startup():
            await scheduler_startup()
        
        @app.on_event("shutdown")
        async def shutdown():
            await scheduler_shutdown()
    """
    start_scheduler()


async def scheduler_shutdown():
    """
    FastAPI关闭事件处理器
    
    用于在应用关闭时清理调度器资源。
    """
    stop_scheduler()
