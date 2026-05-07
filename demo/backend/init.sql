-- 智慧大棚系统建表SQL
-- 创建数据库
CREATE DATABASE IF NOT EXISTS smart_greenhouse CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE smart_greenhouse;

-- 大棚信息表
CREATE TABLE IF NOT EXISTS greenhouse (
    id VARCHAR(36) PRIMARY KEY COMMENT '大棚唯一标识符',
    name VARCHAR(100) NOT NULL COMMENT '大棚名称',
    location VARCHAR(200) COMMENT '大棚位置',
    crop_type VARCHAR(50) COMMENT '作物类型',
    growth_stage VARCHAR(50) COMMENT '生长阶段',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='大棚信息表';

-- 环境数据表
CREATE TABLE IF NOT EXISTS sensor_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    greenhouse_id VARCHAR(36) NOT NULL COMMENT '大棚ID',
    temperature DECIMAL(5,2) COMMENT '温度(°C)',
    humidity DECIMAL(5,2) COMMENT '相对湿度(%)',
    light_intensity INT COMMENT '光照强度(Lux)',
    soil_moisture DECIMAL(5,2) COMMENT '土壤湿度(%)',
    co2_concentration INT COMMENT 'CO₂浓度(ppm)',
    timestamp DATETIME NOT NULL COMMENT '采集时间',
    INDEX idx_greenhouse_id (greenhouse_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_sensor_greenhouse_time (greenhouse_id, timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='环境数据表';

-- 阈值配置表
CREATE TABLE IF NOT EXISTS threshold_config (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    crop_type VARCHAR(50) NOT NULL COMMENT '作物类型',
    growth_stage VARCHAR(50) NOT NULL COMMENT '生长阶段',
    temp_min DECIMAL(5,2) COMMENT '温度下限(°C)',
    temp_max DECIMAL(5,2) COMMENT '温度上限(°C)',
    humidity_min DECIMAL(5,2) COMMENT '湿度下限(%)',
    humidity_max DECIMAL(5,2) COMMENT '湿度上限(%)',
    light_min INT COMMENT '光照下限(Lux)',
    light_max INT COMMENT '光照上限(Lux)',
    soil_moisture_min DECIMAL(5,2) COMMENT '土壤湿度下限(%)',
    soil_moisture_max DECIMAL(5,2) COMMENT '土壤湿度上限(%)',
    co2_min INT COMMENT 'CO₂浓度下限(ppm)',
    co2_max INT COMMENT 'CO₂浓度上限(ppm)',
    UNIQUE KEY uk_crop_stage (crop_type, growth_stage)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='阈值配置表';

-- 设备状态表
CREATE TABLE IF NOT EXISTS device_status (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    greenhouse_id VARCHAR(36) NOT NULL COMMENT '大棚ID',
    device_type VARCHAR(20) NOT NULL COMMENT '设备类型',
    status VARCHAR(10) NOT NULL COMMENT '设备状态',
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
    UNIQUE KEY uk_greenhouse_device (greenhouse_id, device_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备状态表';

-- 设备控制日志表
CREATE TABLE IF NOT EXISTS device_control_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    greenhouse_id VARCHAR(36) NOT NULL COMMENT '大棚ID',
    device_type VARCHAR(20) NOT NULL COMMENT '设备类型',
    action VARCHAR(20) NOT NULL COMMENT '控制动作',
    trigger_type VARCHAR(20) NOT NULL COMMENT '触发类型(auto/manual)',
    success TINYINT(1) COMMENT '是否成功',
    error_message TEXT COMMENT '错误信息',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    INDEX idx_greenhouse_id (greenhouse_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_control_greenhouse_time (greenhouse_id, timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备控制日志表';

-- 病害检测结果表
CREATE TABLE IF NOT EXISTS disease_detection (
    id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
    greenhouse_id VARCHAR(36) NOT NULL COMMENT '大棚ID',
    image_url VARCHAR(500) NOT NULL COMMENT '图像URL',
    disease_type VARCHAR(100) COMMENT '病害类型',
    confidence DECIMAL(5,4) COMMENT '置信度',
    bbox_x INT COMMENT '检测框X坐标',
    bbox_y INT COMMENT '检测框Y坐标',
    bbox_width INT COMMENT '检测框宽度',
    bbox_height INT COMMENT '检测框高度',
    timestamp DATETIME NOT NULL COMMENT '检测时间',
    INDEX idx_greenhouse_id (greenhouse_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_disease_greenhouse_time (greenhouse_id, timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='病害检测结果表';

-- 告警表
CREATE TABLE IF NOT EXISTS alert (
    id VARCHAR(36) PRIMARY KEY COMMENT '告警唯一标识符',
    greenhouse_id VARCHAR(36) NOT NULL COMMENT '大棚ID',
    alert_type VARCHAR(20) NOT NULL COMMENT '告警类型',
    alert_level VARCHAR(20) NOT NULL COMMENT '告警级别',
    title VARCHAR(200) NOT NULL COMMENT '告警标题',
    message TEXT COMMENT '告警详情',
    is_read TINYINT(1) DEFAULT 0 COMMENT '是否已读',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_greenhouse_id (greenhouse_id),
    INDEX idx_created_at (created_at),
    INDEX idx_alert_greenhouse_time (greenhouse_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='告警表';

-- 插入预设阈值数据
INSERT INTO threshold_config (crop_type, growth_stage, temp_min, temp_max, humidity_min, humidity_max, light_min, light_max, soil_moisture_min, soil_moisture_max, co2_min, co2_max) VALUES
('tomato', 'seedling', 20, 28, 60, 80, 20000, 50000, 60, 80, 400, 1000),
('tomato', 'flowering', 22, 30, 50, 70, 30000, 60000, 55, 75, 600, 1200),
('tomato', 'fruiting', 24, 32, 50, 65, 35000, 70000, 50, 70, 600, 1200),
('cucumber', 'seedling', 22, 30, 70, 90, 15000, 40000, 70, 85, 400, 1000),
('cucumber', 'flowering', 25, 32, 60, 80, 25000, 50000, 65, 80, 600, 1200),
('cucumber', 'fruiting', 24, 30, 55, 75, 30000, 55000, 60, 75, 600, 1200),
('pepper', 'seedling', 22, 30, 60, 80, 20000, 45000, 60, 80, 400, 1000),
('pepper', 'flowering', 24, 32, 55, 75, 30000, 60000, 55, 75, 600, 1200);

-- 插入默认大棚
INSERT INTO greenhouse (id, name, location, crop_type, growth_stage) VALUES
('GH001', '1号大棚', '东区A排', 'tomato', 'seedling');
