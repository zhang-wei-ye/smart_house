"""初始数据库架构

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

创建智慧大棚系统的所有基础表：
- greenhouse: 大棚信息表
- sensor_data: 环境数据表
- threshold_config: 阈值配置表
- device_status: 设备状态表
- device_control_log: 设备控制日志表
- disease_detection: 病害检测结果表
- alert: 告警表
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """升级数据库 - 创建所有表"""
    
    # 创建大棚信息表
    op.create_table(
        'greenhouse',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('location', sa.String(200)),
        sa.Column('crop_type', sa.String(50)),
        sa.Column('growth_stage', sa.String(50)),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )
    
    # 创建环境数据表
    op.create_table(
        'sensor_data',
        sa.Column('id', sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column('greenhouse_id', sa.String(36), nullable=False),
        sa.Column('temperature', sa.DECIMAL(5, 2)),
        sa.Column('humidity', sa.DECIMAL(5, 2)),
        sa.Column('light_intensity', sa.Integer),
        sa.Column('soil_moisture', sa.DECIMAL(5, 2)),
        sa.Column('co2_concentration', sa.Integer),
        sa.Column('timestamp', sa.DateTime, nullable=False),
    )
    op.create_index('idx_sensor_greenhouse_id', 'sensor_data', ['greenhouse_id'])
    op.create_index('idx_sensor_timestamp', 'sensor_data', ['timestamp'])
    op.create_index('idx_sensor_greenhouse_time', 'sensor_data', ['greenhouse_id', 'timestamp'])
    
    # 创建阈值配置表
    op.create_table(
        'threshold_config',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('crop_type', sa.String(50), nullable=False),
        sa.Column('growth_stage', sa.String(50), nullable=False),
        sa.Column('temp_min', sa.DECIMAL(5, 2)),
        sa.Column('temp_max', sa.DECIMAL(5, 2)),
        sa.Column('humidity_min', sa.DECIMAL(5, 2)),
        sa.Column('humidity_max', sa.DECIMAL(5, 2)),
        sa.Column('light_min', sa.Integer),
        sa.Column('light_max', sa.Integer),
        sa.Column('soil_moisture_min', sa.DECIMAL(5, 2)),
        sa.Column('soil_moisture_max', sa.DECIMAL(5, 2)),
        sa.Column('co2_min', sa.Integer),
        sa.Column('co2_max', sa.Integer),
    )
    op.create_index('uk_crop_stage', 'threshold_config', ['crop_type', 'growth_stage'], unique=True)
    
    # 创建设备状态表
    op.create_table(
        'device_status',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('greenhouse_id', sa.String(36), nullable=False),
        sa.Column('device_type', sa.String(20), nullable=False),
        sa.Column('status', sa.String(10), nullable=False),
        sa.Column('last_updated', sa.DateTime, server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    op.create_index('uk_greenhouse_device', 'device_status', ['greenhouse_id', 'device_type'], unique=True)
    
    # 创建设备控制日志表
    op.create_table(
        'device_control_log',
        sa.Column('id', sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column('greenhouse_id', sa.String(36), nullable=False),
        sa.Column('device_type', sa.String(20), nullable=False),
        sa.Column('action', sa.String(20), nullable=False),
        sa.Column('trigger_type', sa.String(20), nullable=False),
        sa.Column('success', sa.Boolean),
        sa.Column('error_message', sa.Text),
        sa.Column('timestamp', sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index('idx_control_greenhouse_id', 'device_control_log', ['greenhouse_id'])
    op.create_index('idx_control_timestamp', 'device_control_log', ['timestamp'])
    op.create_index('idx_control_greenhouse_time', 'device_control_log', ['greenhouse_id', 'timestamp'])
    
    # 创建病害检测结果表
    op.create_table(
        'disease_detection',
        sa.Column('id', sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column('greenhouse_id', sa.String(36), nullable=False),
        sa.Column('image_url', sa.String(500), nullable=False),
        sa.Column('disease_type', sa.String(100)),
        sa.Column('confidence', sa.DECIMAL(5, 4)),
        sa.Column('bbox_x', sa.Integer),
        sa.Column('bbox_y', sa.Integer),
        sa.Column('bbox_width', sa.Integer),
        sa.Column('bbox_height', sa.Integer),
        sa.Column('timestamp', sa.DateTime, nullable=False),
    )
    op.create_index('idx_disease_greenhouse_id', 'disease_detection', ['greenhouse_id'])
    op.create_index('idx_disease_timestamp', 'disease_detection', ['timestamp'])
    op.create_index('idx_disease_greenhouse_time', 'disease_detection', ['greenhouse_id', 'timestamp'])
    
    # 创建告警表
    op.create_table(
        'alert',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('greenhouse_id', sa.String(36), nullable=False),
        sa.Column('alert_type', sa.String(20), nullable=False),
        sa.Column('alert_level', sa.String(20), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('message', sa.Text),
        sa.Column('is_read', sa.Boolean, server_default='0'),
        sa.Column('created_at', sa.DateTime, server_default=sa.func.now()),
    )
    op.create_index('idx_alert_greenhouse_id', 'alert', ['greenhouse_id'])
    op.create_index('idx_alert_created_at', 'alert', ['created_at'])
    op.create_index('idx_alert_greenhouse_time', 'alert', ['greenhouse_id', 'created_at'])


def downgrade() -> None:
    """降级数据库 - 删除所有表"""
    
    # 删除告警表
    op.drop_index('idx_alert_greenhouse_time', table_name='alert')
    op.drop_index('idx_alert_created_at', table_name='alert')
    op.drop_index('idx_alert_greenhouse_id', table_name='alert')
    op.drop_table('alert')
    
    # 删除病害检测结果表
    op.drop_index('idx_disease_greenhouse_time', table_name='disease_detection')
    op.drop_index('idx_disease_timestamp', table_name='disease_detection')
    op.drop_index('idx_disease_greenhouse_id', table_name='disease_detection')
    op.drop_table('disease_detection')
    
    # 删除设备控制日志表
    op.drop_index('idx_control_greenhouse_time', table_name='device_control_log')
    op.drop_index('idx_control_timestamp', table_name='device_control_log')
    op.drop_index('idx_control_greenhouse_id', table_name='device_control_log')
    op.drop_table('device_control_log')
    
    # 删除设备状态表
    op.drop_index('uk_greenhouse_device', table_name='device_status')
    op.drop_table('device_status')
    
    # 删除阈值配置表
    op.drop_index('uk_crop_stage', table_name='threshold_config')
    op.drop_table('threshold_config')
    
    # 删除环境数据表
    op.drop_index('idx_sensor_greenhouse_time', table_name='sensor_data')
    op.drop_index('idx_sensor_timestamp', table_name='sensor_data')
    op.drop_index('idx_sensor_greenhouse_id', table_name='sensor_data')
    op.drop_table('sensor_data')
    
    # 删除大棚信息表
    op.drop_table('greenhouse')
