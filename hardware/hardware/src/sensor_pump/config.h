#pragma once

// ============================================================
// 1. CẤU HÌNH WIFI & MQTT
// ============================================================
#define WIFI_SSID             "HONOR X7b"
#define WIFI_PASSWORD         "12345678"

#define SENSOR_DEVICE_ID      "NODEMCU-CHILI-01"
#define DEVICE_TOKEN          "UP/maSoJ2+8pkBbYUiXqs5h/7cSqw5WvK2yaSaFw8jh6EMvMZuNrGfu5s+hyt8qG"

#define MQTT_BROKER           "test.mosquitto.org"
#define MQTT_PORT             1883
#define TOPIC_SENSORS         "smart_greenhouse/24T_Nhat1/sensors"
#define TOPIC_PUMP_CMD        "smart_garden/garden-outdoor-01/control"
#define TOPIC_PUMP_STATUS     "smart_garden/garden-outdoor-01/status"
#define TOPIC_PUMP_HISTORY    "smart_garden/garden-outdoor-01/history"

// ============================================================
// 2. CẤU HÌNH CHÂN PHẦN CỨNG (ESP32-S3)
// ============================================================
#define RELAY_PIN             4     // Chân điều khiển Relay máy bơm
#define DHT_PIN               5     // Chân DATA của DHT22
#define SOIL_PIN              6     // Chân AOUT của cảm biến đất v2.0.0
#define LDR_PIN               2     // Chân ADC cảm biến ánh sáng LDR (ADC1_CH1 trên ESP32-S3)

#define DHTTYPE               DHT22
#define RELAY_ACTIVE_LOW      false // Đổi thành false nếu Relay kích mức HIGH

// ============================================================
// 3. HIỆU CHUẨN CẢM BIẾN ĐỘ ẨM ĐẤT (ADC 12-BIT: 0 - 4095)
// ============================================================
const int SOIL_DRY_RAW = 3200; // Giá trị ADC khi để khô ngoài không khí
const int SOIL_WET_RAW = 1350; // Giá trị ADC khi nhúng ngập vạch đo vào nước

// ============================================================
// 4. NGƯỠNG RA QUYẾT ĐỊNH 4 TẦNG
// ============================================================
// Tầng 1: An toàn chống chạy khô / lỗi cảm biến
const unsigned long DRY_RUN_CHECK_MS    = 15000;  // 15 giây
const float         MIN_MOISTURE_GAIN   = 5.0;    // Tăng < 5% -> khóa Auto

// Tầng 2: Chống ngập úng (Cooldown chờ nước ngấm)
const unsigned long COOLDOWN_MS         = 5000;   // 5 giây

// Tầng 3: Bảo vệ sinh học (dựa trên DHT22)
const float TEMP_HOT_C                  = 35.0;   // > 35°C -> chặn tưới
const float TEMP_COLD_C                 = 15.0;   // < 15°C -> chặn tưới
const float AIR_HUM_HIGH_PCT            = 85.0;   // > 85%  -> chặn tưới

// Tầng 4: Kích hoạt bơm
const float SOIL_CRITICAL_PCT           = 15.0;   // < 15%: Tưới cứu nguy
const float SOIL_DRY_MAX_PCT            = 40.0;   // 15% - 40%: Tưới tiêu chuẩn
const float SOIL_TARGET_PCT             = 70.0;   // Dừng bơm khi đạt 70%
const unsigned long RESCUE_PUMP_MS      = 3000;   // Bơm cứu nguy 3 giây
const unsigned long MAX_MANUAL_PUMP_MS  = 300000; // Giới hạn bơm thủ công tối đa 5 phút (300000 ms)
const unsigned long HISTORY_MIN_PUMP_MS = 2000;   // Thời gian bơm tối thiểu (2 giây) để ghi lịch sử

// Chu kỳ hoạt động & kết nối (non-blocking)
const unsigned long SENSOR_READ_MS          = 2000;  // Đọc cảm biến đất mỗi 2 giây
const unsigned long DHT_READ_MS             = 2500;  // Chu kỳ tối thiểu đọc DHT22 (>= 2.5 giây)
const int           DHT_MAX_FAIL_COUNT      = 3;     // Chỉ báo lỗi DHT sau 3 lần đọc hỏng liên tiếp
#define MQTT_SEND_INTERVAL_MS               15000UL  // Gửi dữ liệu cảm biến qua MQTT mỗi 15 giây
#define MQTT_RECONNECT_MS                   3000UL   // Chu kỳ thử kết nối lại MQTT
const unsigned long WIFI_CONNECT_TIMEOUT_MS = 15000; // Timeout chờ WiFi lúc khởi động (15 giây)
const unsigned long WIFI_RECONNECT_MS       = 15000; // Chu kỳ thử kết nối lại WiFi khi mất mạng
const unsigned long NTP_RETRY_MS            = 30000; // Chu kỳ đồng bộ lại NTP khi chưa có giờ chuẩn