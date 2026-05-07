# 智慧大棚系统 - 后端服务

基于FastAPI的智慧大棚环境监测、智能控制、病害识别和远程管理系统后端服务。

## 技术栈

- **框架**: FastAPI
- **数据库**: MySQL 8.0 + Redis 7.x
- **ORM**: SQLAlchemy
- **深度学习**: PyTorch + YOLOv5s
- **定时任务**: APScheduler
- **测试**: pytest + hypothesis

## 项目结构

```
backend/
├── api/                    # API路由模块
│   ├── __init__.py
│   ├── environment.py      # 环境监测API
│   ├── devices.py          # 设备控制API
│   ├── threshold.py        # 阈值配置API
│   ├── disease.py          # 病害检测API
│   ├── alerts.py           # 告警管理API
│   └── statistics.py       # 数据统计API
├── models/                 # 数据模型
│   ├── __init__.py
│   ├── schemas.py          # Pydantic模型
│   └── database.py         # SQLAlchemy模型
├── services/               # 业务服务
│   ├── __init__.py
│   ├── environment_service.py
│   ├── smart_controller_service.py
│   ├── disease_detector_service.py
│   ├── alert_service.py
│   └── statistics_service.py
├── utils/                  # 工具模块
│   ├── __init__.py
│   ├── database.py         # 数据库连接
│   ├── redis_client.py     # Redis客户端
│   ├── data_simulator.py   # 数据模拟器
│   └── scheduler.py        # 定时任务调度
├── tests/                  # 测试模块
│   ├── __init__.py
│   ├── conftest.py         # pytest配置
│   ├── test_models.py      # 模型测试
│   └── test_api.py         # API测试
├── main.py                 # 应用入口
├── config.py               # 配置文件
├── requirements.txt        # 依赖列表
├── .env.example            # 环境变量示例
└── README.md               # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库等信息
```

### 3. 初始化数据库

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE smart_greenhouse CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 运行数据库迁移
cd backend
alembic upgrade head
```

#### Alembic迁移命令

```bash
# 查看当前迁移版本
alembic current

# 查看迁移历史
alembic history

# 升级到最新版本
alembic upgrade head

# 回滚到上一个版本
alembic downgrade -1

# 自动生成新迁移（基于模型变更）
alembic revision --autogenerate -m "描述信息"

# 手动创建空迁移
alembic revision -m "描述信息"
```

### 4. 启动服务

```bash
# 开发模式
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 或直接运行
python main.py
```

### 5. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API端点

### 环境监测
- `GET /api/v1/greenhouse/{id}/environment/current` - 获取当前环境状态
- `GET /api/v1/greenhouse/{id}/environment/history` - 获取历史数据

### 设备控制
- `GET /api/v1/greenhouse/{id}/devices/status` - 获取设备状态
- `POST /api/v1/greenhouse/{id}/devices/control` - 控制设备

### 阈值配置
- `GET /api/v1/threshold/crops` - 获取作物类型列表
- `GET /api/v1/threshold/{crop_type}/{growth_stage}` - 获取阈值配置
- `PUT /api/v1/threshold/{crop_type}/{growth_stage}` - 更新阈值配置

### 病害检测
- `POST /api/v1/greenhouse/{id}/disease/detect` - 执行病害检测
- `GET /api/v1/greenhouse/{id}/disease/history` - 获取检测历史

### 告警管理
- `GET /api/v1/greenhouse/{id}/alerts` - 获取告警列表
- `PUT /api/v1/alerts/{alert_id}/read` - 标记告警已读

### 数据统计
- `GET /api/v1/greenhouse/{id}/statistics` - 获取数据统计
- `GET /api/v1/greenhouse/{id}/export` - 导出数据

## 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_models.py

# 生成覆盖率报告
pytest --cov=. --cov-report=html
```

## 开发说明

- 当前阶段使用模拟数据，无需硬件对接
- 数据模拟器会生成符合真实场景特征的传感器数据
- 系统设计支持未来无缝切换到真实硬件数据源

## License

MIT License
