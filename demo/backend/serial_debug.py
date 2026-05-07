"""
串口调试脚本
运行: python serial_debug.py
Ctrl+C 退出
"""
import serial
import time

PORT = "COM11"
BAUD = 115200

print(f"打开 {PORT} @ {BAUD}bps，持续监听30秒，Ctrl+C可提前退出...")
try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)
    start = time.time()
    received = 0
    while time.time() - start < 30:
        raw = ser.readline()
        if raw:
            received += 1
            print(f"[{received}] {raw.decode('utf-8', errors='replace').strip()}")
        else:
            print(f"  等待中... ({int(time.time()-start)}s)", end="\r")
    ser.close()
    print(f"\n结束，共收到 {received} 条数据")
except KeyboardInterrupt:
    print("\n用户中断")
    ser.close()
except Exception as e:
    print(f"错误: {e}")
