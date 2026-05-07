"""
智慧大棚系统 - FastAPI 主入口
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api import environment, devices, threshold, disease, alerts, statistics, auth
from api.access_control import get_current_user
from models.database import UserModel
from utils.database import engine
from utils.scheduler import scheduler_startup, scheduler_shutdown, task_scheduler
from services.smart_controller_service import init_smart_controller_with_alert_service
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理

    启动时初始化定时任务调度器和串口服务，关闭时清理资源。
    """
    # 保证认证用户表存在，避免首次接入时无法注册
    UserModel.__table__.create(bind=engine, checkfirst=True)

    init_smart_controller_with_alert_service()
    await scheduler_startup()

    # 启动串口传感器服务（如果启用）
    if settings.SERIAL_ENABLED:
        from services.serial_service import serial_service
        serial_service.start()

    yield

    # 关闭串口服务
    if settings.SERIAL_ENABLED:
        from services.serial_service import serial_service
        await serial_service.stop()

    await scheduler_shutdown()


app = FastAPI(
    title="智慧大棚系统 API",
    description="智慧大棚环境监测、智能控制、病害识别和远程管理系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(environment.router, prefix="/api/v1", tags=["环境监测"])
app.include_router(devices.router, prefix="/api/v1", tags=["设备控制"])
app.include_router(threshold.router, prefix="/api/v1", tags=["阈值配置"])
app.include_router(disease.router, prefix="/api/v1", tags=["病害检测"])
app.include_router(alerts.router, prefix="/api/v1", tags=["告警管理"])
app.include_router(statistics.router, prefix="/api/v1", tags=["数据统计"])
app.include_router(auth.router, prefix="/api/v1", tags=["用户认证"])


@app.get("/", tags=["健康检查"])
async def root():
    """API根路径，用于健康检查"""
    return {"status": "ok", "message": "智慧大棚系统API服务运行中"}


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}


@app.get("/scheduler/status", tags=["调度器"])
async def scheduler_status(
    current_user = Depends(get_current_user)
):
    """
    获取定时任务调度器状态
    
    返回调度器运行状态和所有任务信息。
    """
    if current_user.get("role") != "super_admin":
        raise HTTPException(status_code=403, detail="仅超级管理员可查看调度器状态")
    return task_scheduler.get_job_status()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
