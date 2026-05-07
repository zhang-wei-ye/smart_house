-- 智慧大棚系统测试数据
USE smart_greenhouse;

-- 插入最近24小时的传感器数据（每30分钟一条）
INSERT INTO sensor_data (greenhouse_id, temperature, humidity, light_intensity, soil_moisture, co2_concentration, timestamp) VALUES
('GH001', 25.5, 65.2, 35000, 62.5, 580, DATE_SUB(NOW(), INTERVAL 24 HOUR)),
('GH001', 24.8, 66.5, 32000, 61.8, 595, DATE_SUB(NOW(), INTERVAL 23.5 HOUR)),
('GH001', 24.2, 68.0, 28000, 61.2, 610, DATE_SUB(NOW(), INTERVAL 23 HOUR)),
('GH001', 23.5, 70.2, 22000, 60.5, 625, DATE_SUB(NOW(), INTERVAL 22.5 HOUR)),
('GH001', 22.8, 72.5, 15000, 59.8, 640, DATE_SUB(NOW(), INTERVAL 22 HOUR)),
('GH001', 22.0, 74.0, 8000, 59.0, 655, DATE_SUB(NOW(), INTERVAL 21.5 HOUR)),
('GH001', 21.5, 75.5, 3000, 58.5, 670, DATE_SUB(NOW(), INTERVAL 21 HOUR)),
('GH001', 21.0, 76.0, 500, 58.0, 680, DATE_SUB(NOW(), INTERVAL 20.5 HOUR)),
('GH001', 20.5, 76.5, 200, 57.5, 690, DATE_SUB(NOW(), INTERVAL 20 HOUR)),
('GH001', 20.2, 77.0, 100, 57.0, 700, DATE_SUB(NOW(), INTERVAL 19.5 HOUR)),
('GH001', 20.0, 77.5, 50, 56.5, 710, DATE_SUB(NOW(), INTERVAL 19 HOUR)),
('GH001', 19.8, 78.0, 30, 56.0, 720, DATE_SUB(NOW(), INTERVAL 18.5 HOUR)),
('GH001', 20.0, 77.5, 100, 55.5, 715, DATE_SUB(NOW(), INTERVAL 18 HOUR)),
('GH001', 20.5, 76.5, 500, 55.0, 700, DATE_SUB(NOW(), INTERVAL 17.5 HOUR)),
('GH001', 21.2, 75.0, 2000, 54.5, 680, DATE_SUB(NOW(), INTERVAL 17 HOUR)),
('GH001', 22.0, 73.5, 8000, 54.0, 660, DATE_SUB(NOW(), INTERVAL 16.5 HOUR)),
('GH001', 23.0, 71.0, 18000, 53.5, 640, DATE_SUB(NOW(), INTERVAL 16 HOUR)),
('GH001', 24.2, 68.5, 28000, 53.0, 620, DATE_SUB(NOW(), INTERVAL 15.5 HOUR)),
('GH001', 25.5, 66.0, 38000, 52.5, 600, DATE_SUB(NOW(), INTERVAL 15 HOUR)),
('GH001', 26.8, 63.5, 45000, 52.0, 580, DATE_SUB(NOW(), INTERVAL 14.5 HOUR)),
('GH001', 27.5, 61.0, 50000, 51.5, 560, DATE_SUB(NOW(), INTERVAL 14 HOUR)),
('GH001', 28.2, 59.5, 52000, 51.0, 550, DATE_SUB(NOW(), INTERVAL 13.5 HOUR)),
('GH001', 28.8, 58.0, 53000, 50.5, 540, DATE_SUB(NOW(), INTERVAL 13 HOUR)),
('GH001', 29.0, 57.5, 52000, 50.0, 535, DATE_SUB(NOW(), INTERVAL 12.5 HOUR)),
('GH001', 28.5, 58.5, 50000, 55.0, 545, DATE_SUB(NOW(), INTERVAL 12 HOUR)),
('GH001', 28.0, 60.0, 48000, 60.0, 555, DATE_SUB(NOW(), INTERVAL 11.5 HOUR)),
('GH001', 27.5, 61.5, 45000, 62.0, 565, DATE_SUB(NOW(), INTERVAL 11 HOUR)),
('GH001', 27.0, 63.0, 42000, 63.5, 575, DATE_SUB(NOW(), INTERVAL 10.5 HOUR)),
('GH001', 26.5, 64.5, 38000, 64.0, 585, DATE_SUB(NOW(), INTERVAL 10 HOUR)),
('GH001', 26.0, 66.0, 35000, 64.5, 595, DATE_SUB(NOW(), INTERVAL 9.5 HOUR)),
('GH001', 25.5, 67.5, 30000, 65.0, 605, DATE_SUB(NOW(), INTERVAL 9 HOUR)),
('GH001', 25.0, 68.5, 25000, 65.5, 615, DATE_SUB(NOW(), INTERVAL 8.5 HOUR)),
('GH001', 24.5, 70.0, 20000, 66.0, 625, DATE_SUB(NOW(), INTERVAL 8 HOUR)),
('GH001', 24.0, 71.5, 15000, 66.5, 635, DATE_SUB(NOW(), INTERVAL 7.5 HOUR)),
('GH001', 23.5, 72.5, 10000, 67.0, 645, DATE_SUB(NOW(), INTERVAL 7 HOUR)),
('GH001', 23.0, 73.5, 5000, 67.5, 655, DATE_SUB(NOW(), INTERVAL 6.5 HOUR)),
('GH001', 22.5, 74.5, 2000, 68.0, 665, DATE_SUB(NOW(), INTERVAL 6 HOUR)),
('GH001', 22.0, 75.0, 500, 68.5, 675, DATE_SUB(NOW(), INTERVAL 5.5 HOUR)),
('GH001', 21.5, 75.5, 200, 69.0, 685, DATE_SUB(NOW(), INTERVAL 5 HOUR)),
('GH001', 21.2, 76.0, 100, 69.5, 690, DATE_SUB(NOW(), INTERVAL 4.5 HOUR)),
('GH001', 21.5, 75.5, 500, 70.0, 680, DATE_SUB(NOW(), INTERVAL 4 HOUR)),
('GH001', 22.0, 74.5, 2000, 70.5, 665, DATE_SUB(NOW(), INTERVAL 3.5 HOUR)),
('GH001', 23.0, 72.5, 8000, 71.0, 645, DATE_SUB(NOW(), INTERVAL 3 HOUR)),
('GH001', 24.0, 70.0, 18000, 71.5, 620, DATE_SUB(NOW(), INTERVAL 2.5 HOUR)),
('GH001', 25.0, 67.5, 28000, 72.0, 600, DATE_SUB(NOW(), INTERVAL 2 HOUR)),
('GH001', 26.0, 65.0, 35000, 72.5, 580, DATE_SUB(NOW(), INTERVAL 1.5 HOUR)),
('GH001', 26.5, 63.5, 40000, 73.0, 565, DATE_SUB(NOW(), INTERVAL 1 HOUR)),
('GH001', 27.0, 62.0, 42000, 73.5, 555, DATE_SUB(NOW(), INTERVAL 0.5 HOUR)),
('GH001', 27.2, 61.5, 43000, 74.0, 550, NOW());

-- 插入设备状态
INSERT INTO device_status (greenhouse_id, device_type, status) VALUES
('GH001', 'fan', 'off'),
('GH001', 'pump', 'off'),
('GH001', 'heater', 'off'),
('GH001', 'light', 'off'),
('GH001', 'shade', 'off'),
('GH001', 'window', 'off')
ON DUPLICATE KEY UPDATE status = VALUES(status);

-- 插入设备控制日志
INSERT INTO device_control_log (greenhouse_id, device_type, action, trigger_type, success, timestamp) VALUES
('GH001', 'fan', 'on', 'auto', 1, DATE_SUB(NOW(), INTERVAL 12 HOUR)),
('GH001', 'window', 'on', 'auto', 1, DATE_SUB(NOW(), INTERVAL 12 HOUR)),
('GH001', 'fan', 'off', 'auto', 1, DATE_SUB(NOW(), INTERVAL 10 HOUR)),
('GH001', 'window', 'off', 'auto', 1, DATE_SUB(NOW(), INTERVAL 10 HOUR)),
('GH001', 'pump', 'on', 'auto', 1, DATE_SUB(NOW(), INTERVAL 8 HOUR)),
('GH001', 'pump', 'off', 'auto', 1, DATE_SUB(NOW(), INTERVAL 7.5 HOUR)),
('GH001', 'light', 'on', 'manual', 1, DATE_SUB(NOW(), INTERVAL 6 HOUR)),
('GH001', 'light', 'off', 'manual', 1, DATE_SUB(NOW(), INTERVAL 4 HOUR)),
('GH001', 'heater', 'on', 'auto', 1, DATE_SUB(NOW(), INTERVAL 3 HOUR)),
('GH001', 'heater', 'off', 'auto', 1, DATE_SUB(NOW(), INTERVAL 2 HOUR));

-- 插入告警数据
INSERT INTO alert (id, greenhouse_id, alert_type, alert_level, title, message, is_read, created_at) VALUES
(UUID(), 'GH001', 'environment', 'warning', '温度过高告警', '当前温度 29.0°C 超过上限 28°C', 1, DATE_SUB(NOW(), INTERVAL 12 HOUR)),
(UUID(), 'GH001', 'environment', 'warning', '湿度过低告警', '当前湿度 57.5% 低于下限 60%', 1, DATE_SUB(NOW(), INTERVAL 12 HOUR)),
(UUID(), 'GH001', 'environment', 'info', '土壤湿度过低提示', '当前土壤湿度 50.0% 低于下限 60%', 0, DATE_SUB(NOW(), INTERVAL 8 HOUR)),
(UUID(), 'GH001', 'device', 'info', '水泵自动启动', '土壤湿度低于阈值，水泵已自动启动', 0, DATE_SUB(NOW(), INTERVAL 8 HOUR)),
(UUID(), 'GH001', 'environment', 'warning', '光照不足告警', '当前光照强度 200Lux 低于下限 20000Lux', 0, DATE_SUB(NOW(), INTERVAL 5 HOUR));

-- 插入病害检测记录
INSERT INTO disease_detection (greenhouse_id, image_url, disease_type, confidence, bbox_x, bbox_y, bbox_width, bbox_height, timestamp) VALUES
('GH001', '/static/disease_images/img001.jpg', NULL, NULL, NULL, NULL, NULL, NULL, DATE_SUB(NOW(), INTERVAL 24 HOUR)),
('GH001', '/static/disease_images/img002.jpg', '叶斑病', 0.8520, 120, 80, 150, 120, DATE_SUB(NOW(), INTERVAL 18 HOUR)),
('GH001', '/static/disease_images/img003.jpg', NULL, NULL, NULL, NULL, NULL, NULL, DATE_SUB(NOW(), INTERVAL 12 HOUR)),
('GH001', '/static/disease_images/img004.jpg', '白粉病', 0.9150, 200, 150, 180, 140, DATE_SUB(NOW(), INTERVAL 6 HOUR)),
('GH001', '/static/disease_images/img004.jpg', '灰霉病', 0.7820, 450, 300, 120, 100, DATE_SUB(NOW(), INTERVAL 6 HOUR));
