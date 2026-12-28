#pragma once

// ============================================================
// 1. CẤU HÌNH WIFI & FIREBASE REALTIME DATABASE
// ============================================================
#define WIFI_SSID             "HAN"
#define WIFI_PASSWORD         "19112006"

#define DATABASE_URL          "smart-3e243-default-rtdb.asia-southeast1.firebasedatabase.app"
#define DEVICE_BASE_PATH      "devices/garden-outdoor-01"

// ============================================================
// 2. CẤU HÌNH CHÂN PHẦN CỨNG (ESP32-S3)
// ============================================================
#define RELAY_PIN             4     // Chân điều khiển Relay máy bơm
#define DHT_PIN               5     // Chân DATA của DHT22
#define SOIL_PIN              6     // Chân AOUT của cảm biến đất v2.0.0
#define LDR_PIN               2     // Chân ADC cảm biến ánh sáng LDR (ADC1_CH1 trên ESP32-S3)

#define DHTTYPE               DHT22
#define RELAY_ACTIVE_LOW      false // Đổi thành false nếu Relay kích mức HIGH
#define LDR_INVERTED          false // Đổi thành true nếu module LDR cho ADC cao khi trời tối

// ============================================================
// 3. HIỆU CHUẨN CẢM BIẾN ĐỘ ẨM ĐẤT (ADC 12-BIT: 0 - 4095)
// ============================================================
const int SOIL_DRY_RAW       = 3200; // Giá trị ADC khi để khô ngoài không khí
const int SOIL_WET_RAW       = 1350; // Giá trị ADC khi nhúng ngập vạch đo vào nước
const int SOIL_ADC_MIN_VALID = 100;  // Ngưỡng ADC tối thiểu hợp lệ (tránh chập mass / đứt dây)
const int SOIL_ADC_MAX_VALID = 4000; // Ngưỡng ADC tối đa hợp lệ (tránh hở mạch / treo nguồn)
const int SOIL_MAX_FAIL_COUNT = 3;   // Số lần đọc ADC bất thường liên tiếp để báo lỗi

// ============================================================
// 4. NGƯỠNG RA QUYẾT ĐỊNH 4 TẦNG
// ============================================================
// Tầng 1: An toàn chống chạy khô / lỗi cảm biến / quá thời gian
const unsigned long DRY_RUN_CHECK_MS    = 15000;  // 15 giây tham chiếu chống chạy khô
const float         MIN_MOISTURE_GAIN   = 5.0;    // Tăng < 5% sau chuỗi nhịp bơm -> khóa Auto
const int           DRY_RUN_MAX_PULSES  = 3;      // Số nhịp 5s+10s tối đa không tăng ẩm trước khi khóa lỗi
const int           MAX_RESCUE_RETRIES  = 3;      // Số lần tưới cứu nguy liên tiếp tối đa trước khi khóa lỗi
const unsigned long MAX_AUTO_PUMP_MS    = 120000; // Giới hạn bơm tự động tiêu chuẩn tối đa 2 phút (120000 ms)

// Tầng 2: Chống ngập úng (Cooldown chờ nước ngấm & kiểm tra lại)
const unsigned long COOLDOWN_MS         = 10000;  // 10 giây nghỉ chờ nước ngấm rồi kiểm tra lại

// Tầng 3: Bảo vệ sinh học (dựa trên DHT22)
const float TEMP_HOT_C                  = 35.0;   // > 35°C -> chặn tưới
const float TEMP_COLD_C                 = 15.0;   // < 15°C -> chặn tưới
const float AIR_HUM_HIGH_PCT            = 85.0;   // > 85%  -> chặn tưới

// Tầng 4: Kích hoạt bơm (tất cả các tầng AUTO: bật 5s -> nghỉ 10s kiểm tra lại)
const float SOIL_CRITICAL_PCT           = 15.0;   // < 15%: Tưới cứu nguy
const float SOIL_DRY_MAX_PCT            = 40.0;   // 15% - 40%: Tưới tiêu chuẩn
const float SOIL_TARGET_PCT             = 70.0;   // Dừng bơm ngay nếu đạt 70%
const unsigned long STANDARD_PUMP_MS    = 5000;   // Bơm tiêu chuẩn 5 giây mỗi nhịp
const unsigned long RESCUE_PUMP_MS      = 5000;   // Bơm cứu nguy 5 giây mỗi nhịp
const unsigned long MAX_MANUAL_PUMP_MS  = 300000; // Giới hạn bơm thủ công tối đa 5 phút (300000 ms)
const unsigned long HISTORY_MIN_PUMP_MS = 2000;   // Thời gian bơm tối thiểu (2 giây) để ghi lịch sử

// Chu kỳ hoạt động & kết nối (non-blocking)
const unsigned long SENSOR_READ_MS          = 2000;  // Đọc cảm biến đất mỗi 2 giây
const unsigned long DHT_READ_MS             = 2500;  // Chu kỳ tối thiểu đọc DHT22 (>= 2.5 giây)
const int           DHT_MAX_FAIL_COUNT      = 3;     // Chỉ báo lỗi DHT sau 3 lần đọc hỏng liên tiếp
const unsigned long FB_POLL_CTRL_MS         = 1500;  // Chu kỳ đọc lệnh điều khiển từ Firebase (1.5 giây)
const unsigned long FB_PUSH_DATA_MS         = 5000;  // Chu kỳ đẩy dữ liệu cảm biến & trạng thái lên Firebase (5 giây)
const unsigned long WIFI_CONNECT_TIMEOUT_MS = 15000; // Timeout chờ WiFi lúc khởi động (15 giây)
const unsigned long WIFI_RECONNECT_MS       = 15000; // Chu kỳ thử kết nối lại WiFi khi mất mạng
const unsigned long NTP_RETRY_MS            = 30000; // Chu kỳ đồng bộ lại NTP khi chưa có giờ chuẩn