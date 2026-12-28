# THƯ MỤC PHẦN CỨNG IOT — SMART OUTDOOR GARDEN (PBL4)

Thư mục PlatformIO này quản lý mã nguồn cho **2 mạch ESP32-S3** giao tiếp với Web qua **MQTT** (`test.mosquitto.org:1883`).

## Cấu trúc Thư mục

```text
hardware/
├── platformio.ini              # 2 môi trường build: [env:esp32_cam] và [env:esp32_sensor_pump]
├── README.md                   # Hướng dẫn cấu trúc, sơ đồ chân & cách nạp code
└── src/
    ├── cam/
    │   └── main.cpp            # ESP32-S3 Camera: nhận lệnh MQTT, chụp ảnh gửi FastAPI (/api/camera/diagnose)
    └── sensor_pump/
        ├── config.h            # Cấu hình Wi-Fi, MQTT, chân phần cứng, hiệu chuẩn đất & ngưỡng bơm 4 tầng
        └── main.cpp            # ESP32-S3 Cảm biến (DHT22, Đất, LDR) + Máy bơm 4 tầng giao tiếp MQTT
```

## Phân chia 2 mạch ESP32-S3

### 1. Mạch Camera (`env:esp32_cam`)
- **Mã nguồn:** `src/cam/main.cpp`
- **Chức năng:** Khởi tạo camera OV2640 trên ESP32-S3 N16R8, nhận lệnh `CAPTURE` / `TRIGGER` qua MQTT và gửi ảnh HTTP POST lên FastAPI (`10.116.9.138:8000/api/camera/diagnose`).
- **MQTT Topic:**
  - Subscribe: `smart_garden/garden-outdoor-01/camera/cmd`

### 2. Mạch Cảm biến & Máy bơm (`env:esp32_sensor_pump`)
- **Mã nguồn:** `src/sensor_pump/main.cpp` và `src/sensor_pump/config.h`
- **Sơ đồ chân (trong `config.h`):**
  - Relay máy bơm: `GPIO 4` (`RELAY_ACTIVE_LOW = false`)
  - DHT22: `GPIO 5`
  - Cảm biến độ ẩm đất: `GPIO 6`
  - Cảm biến ánh sáng LDR: `GPIO 2` (đổi trong `config.h` nếu cắm chân khác)
- **MQTT Topics:**
  - Publish cảm biến (15s/lần): `smart_greenhouse/24T_Nhat1/sensors`
  - Subscribe lệnh bơm: `smart_garden/garden-outdoor-01/control`
  - Publish trạng thái bơm: `smart_garden/garden-outdoor-01/status`
  - Publish lịch sử tưới: `smart_garden/garden-outdoor-01/history`

## Cách nạp code bằng PlatformIO

Trong VS Code (PlatformIO), chọn đúng môi trường ở thanh công cụ phía dưới hoặc chạy lệnh:

```bash
# Nạp cho mạch Camera
pio run -e esp32_cam -t upload

# Nạp cho mạch Cảm biến & Máy bơm
pio run -e esp32_sensor_pump -t upload
```
