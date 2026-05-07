"""插入预设阈值数据

Revision ID: 002_seed_data
Revises: 001_initial
Create Date: 2024-01-01 00:00:01.000000

插入番茄和黄瓜的预设阈值配置数据。
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002_seed_data'
down_revision: Union[str, None] = '001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """升级数据库 - 插入预设阈值数据"""
    
    # 预设阈值数据
    threshold_data = [
        # 番茄 - 苗期
        {
            'crop_type': 'tomato',
            'growth_stage': 'seedling',
            'temp_min': 20.0, 'temp_max': 28.0,
            'humidity_min': 60.0, 'humidity_max': 80.0,
            'light_min': 20000, 'light_max': 50000,
            'soil_moisture_min': 60.0, 'soil_moisture_max': 80.0,
            'co2_min': 400, 'co2_max': 1000
        },
        # 番茄 - 开花期
        {
            'crop_type': 'tomato',
            'growth_stage': 'flowering',
            'temp_min': 22.0, 'temp_max': 30.0,
            'humidity_min': 50.0, 'humidity_max': 70.0,
            'light_min': 30000, 'light_max': 60000,
            'soil_moisture_min': 55.0, 'soil_moisture_max': 75.0,
            'co2_min': 600, 'co2_max': 1200
        },
        # 番茄 - 结果期
        {
            'crop_type': 'tomato',
            'growth_stage': 'fruiting',
            'temp_min': 24.0, 'temp_max': 32.0,
            'humidity_min': 50.0, 'humidity_max': 65.0,
            'light_min': 35000, 'light_max': 70000,
            'soil_moisture_min': 50.0, 'soil_moisture_max': 70.0,
            'co2_min': 600, 'co2_max': 1200
        },
        # 黄瓜 - 苗期
        {
            'crop_type': 'cucumber',
            'growth_stage': 'seedling',
            'temp_min': 22.0, 'temp_max': 30.0,
            'humidity_min': 70.0, 'humidity_max': 90.0,
            'light_min': 15000, 'light_max': 40000,
            'soil_moisture_min': 70.0, 'soil_moisture_max': 85.0,
            'co2_min': 400, 'co2_max': 1000
        },
        # 黄瓜 - 开花期
        {
            'crop_type': 'cucumber',
            'growth_stage': 'flowering',
            'temp_min': 25.0, 'temp_max': 32.0,
            'humidity_min': 60.0, 'humidity_max': 80.0,
            'light_min': 25000, 'light_max': 50000,
            'soil_moisture_min': 65.0, 'soil_moisture_max': 80.0,
            'co2_min': 600, 'co2_max': 1200
        },
        # 黄瓜 - 结果期
        {
            'crop_type': 'cucumber',
            'growth_stage': 'fruiting',
            'temp_min': 24.0, 'temp_max': 30.0,
            'humidity_min': 60.0, 'humidity_max': 75.0,
            'light_min': 30000, 'light_max': 55000,
            'soil_moisture_min': 60.0, 'soil_moisture_max': 75.0,
            'co2_min': 600, 'co2_max': 1200
        },
    ]
    
    # 插入数据
    threshold_config = sa.table(
        'threshold_config',
        sa.column('crop_type', sa.String),
        sa.column('growth_stage', sa.String),
        sa.column('temp_min', sa.DECIMAL),
        sa.column('temp_max', sa.DECIMAL),
        sa.column('humidity_min', sa.DECIMAL),
        sa.column('humidity_max', sa.DECIMAL),
        sa.column('light_min', sa.Integer),
        sa.column('light_max', sa.Integer),
        sa.column('soil_moisture_min', sa.DECIMAL),
        sa.column('soil_moisture_max', sa.DECIMAL),
        sa.column('co2_min', sa.Integer),
        sa.column('co2_max', sa.Integer),
    )
    
    op.bulk_insert(threshold_config, threshold_data)
    
    # 插入默认大棚数据
    greenhouse = sa.table(
        'greenhouse',
        sa.column('id', sa.String),
        sa.column('name', sa.String),
        sa.column('location', sa.String),
        sa.column('crop_type', sa.String),
        sa.column('growth_stage', sa.String),
    )
    
    op.bulk_insert(greenhouse, [
        {
            'id': 'gh-001',
            'name': '1号大棚',
            'location': '东区A排',
            'crop_type': 'tomato',
            'growth_stage': 'seedling'
        },
        {
            'id': 'gh-002',
            'name': '2号大棚',
            'location': '东区B排',
            'crop_type': 'cucumber',
            'growth_stage': 'flowering'
        },
    ])
    
    # 插入默认设备状态
    device_status = sa.table(
        'device_status',
        sa.column('greenhouse_id', sa.String),
        sa.column('device_type', sa.String),
        sa.column('status', sa.String),
    )
    
    device_types = ['fan', 'pump', 'heater', 'light', 'shade', 'window']
    device_data = []
    for gh_id in ['gh-001', 'gh-002']:
        for device_type in device_types:
            device_data.append({
                'greenhouse_id': gh_id,
                'device_type': device_type,
                'status': 'off'
            })
    
    op.bulk_insert(device_status, device_data)


def downgrade() -> None:
    """降级数据库 - 删除预设数据"""
    
    # 删除设备状态数据
    op.execute("DELETE FROM device_status WHERE greenhouse_id IN ('gh-001', 'gh-002')")
    
    # 删除大棚数据
    op.execute("DELETE FROM greenhouse WHERE id IN ('gh-001', 'gh-002')")
    
    # 删除阈值配置数据
    op.execute("DELETE FROM threshold_config WHERE crop_type IN ('tomato', 'cucumber')")
