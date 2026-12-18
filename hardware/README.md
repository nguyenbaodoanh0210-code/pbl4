# Kết nối phần cứng với PBL4

Bản ghép ngày 26/11/2026 lấy cấu hình ESP32-S3 và cách cập nhật ảnh từ ZIP của nhóm, giữ giao thức chụp ảnh có mã xác nhận và điều khiển bơm có giới hạn thời gian của code hiện tại. Không dùng lại mật khẩu, IP máy bạn hoặc firmware đã biên dịch trong ZIP.

## 1. Chọn board và chuẩn bị cấu hình

- **Cảm biến & Máy bơm chính (ESP32-S3-DevKitC-1 — khớp mạch thật VĐK):** [mã nguồn](esp32_s3_irrigation/src/main.cpp), [cấu hình mẫu](esp32_s3_irrigation/include/config.example.h), [PlatformIO](esp32_s3_irrigation/platformio.ini).
- **Camera (ESP32-S3 OV2640 / AI-Thinker):** [mã nguồn chung](esp32_cam/esp32cam_firmware.ino), [sơ đồ chân](esp32_cam/camera_pins.h), [PlatformIO](esp32_cam/platformio.ini).
- **NodeMCU v2 (dự phòng tham khảo):** [mã nguồn NodeMCU](nodemcu_v2/nodemcu_firmware.ino), [PlatformIO](nodemcu_v2/platformio.ini).
- Trong mỗi thư mục board, sao chép `config.example.h` thành `config.h` (`include/config.h` đối với `esp32_s3_irrigation`), điền Wi-Fi, broker, tài khoản broker, ID vườn/thiết bị và token. `config.h` được Git bỏ qua. Token phải khớp `DEVICE_INGEST_TOKEN` trong `api/.env` (hoặc biến môi trường Cloud); ID phải tồn tại và ACTIVE trong database, đúng loại `CAMERA_NODE`/`SENSOR_NODE` và đúng khu vực.
- Camera dùng `SERVER_IP`:
  - Chạy nội bộ LAN: đặt IP LAN của máy tính chạy API, `SERVER_PORT = 8000`, `#define SERVER_USE_TLS 0`.
  - Chạy Cloud HTTPS (Hugging Face Spaces / Render / Railway): đặt domain Cloud (ví dụ `pbl4-greenhouse-api.onrender.com`), `SERVER_PORT = 443`, `#define SERVER_USE_TLS 1`.

### Cảm biến & Bơm ESP32-S3-DevKitC-1 (đã kiểm chứng phần cứng thật từ VĐK)

| Ngoại vi | Chân GPIO | Ghi chú thực nghiệm |
| --- | --- | --- |
| Relay máy bơm | `GPIO 4` (`RELAY_PIN`) | Đặt jumper mức **HIGH (`H`)**, `RELAY_ACTIVE_LOW = false` (tránh kẹt đóng relay 5V khi GPIO ESP32-S3 xuất 3.3V) |
| Cảm biến DHT22 | `GPIO 5` (`DHT_PIN`) | Đọc chu kỳ ≥ 2.5s, chịu lỗi 3 lần `NaN` liên tiếp |
| Cảm biến độ ẩm đất điện dung v2.0.0 | `GPIO 6` (`SOIL_PIN`) | Chân ADC1 12-bit (không xung đột Wi-Fi), cấp nguồn **3.3V**, trung bình 10 mẫu; hiệu chuẩn **`SOIL_DRY_RAW = 3200` (0%)** → **`SOIL_WET_RAW = 1350` (100%)** |
| Cảm biến ánh sáng (tùy chọn) | `LIGHT_PIN = -1` | Để `-1` khi chưa gắn; không gửi giá trị ADC thô giả làm lux |

- Cơ chế bảo vệ tích hợp trực tiếp trên board: relay luôn OFF khi khởi động, giới hạn thời gian bơm tối đa theo lệnh (`run_seconds <= 120s`), tự ngắt ngay nếu rớt Wi-Fi/MQTT, **chống chạy khô 15 giây** (tự tắt bơm nếu độ ẩm đất tăng `< 3%` sau 15 giây chạy bơm), và gửi phản hồi xác nhận `smart_garden/{GREENHOUSE_ID}/pump/feedback` cho Web & Mobile App.
- Giữ `HARDWARE_VERIFIED = false` cho tới khi kiểm tra thực tế đóng/ngắt relay, nguồn bơm tách riêng và thử dừng khẩn cấp.

### Camera ESP32-S3 từ ZIP

Chọn môi trường `esp32-s3-devkitc-1`: flash 16 MB, PSRAM OPI (`qio_opi`). Kiểm tra đúng biến thể board trước khi nạp. Sơ đồ này dành cho cách nối OV2640 trong ZIP, không phải mọi ESP32-S3.

| Tín hiệu | GPIO |
|---|---|
| XCLK / SIOD / SIOC | 15 / 4 / 5 |
| Y9 / Y8 / Y7 / Y6 | 16 / 17 / 18 / 12 |
| Y5 / Y4 / Y3 / Y2 | 10 / 8 / 9 / 11 |
| VSYNC / HREF / PCLK | 6 / 7 / 13 |
| Flash LED | 2 |
| PWDN / RESET | -1 / -1 (không nối) |

AI-Thinker ESP32-CAM dùng môi trường `esp32cam`, tự chọn sơ đồ chân cũ, đèn GPIO4. Không dùng hướng dẫn nối AI-Thinker cho S3. `src/main.cpp` chỉ bao gồm file `.ino` chung để tránh hai bản firmware lệch nhau.

### NodeMCU và dữ liệu còn thiếu

Môi trường `nodemcuv2`: DHT22 ở D4, relay ở D1, LDR ở A0. Firmware hiện nhận nhiệt độ/độ ẩm không khí, in ADC của LDR ra Serial để hiệu chuẩn. Hai hàm `readSoilMoisturePercent()` và `readCalibratedLightLux()` còn trả giá trị chưa có; cần bổ sung theo cảm biến/cách nối thực tế. NodeMCU chỉ có một A0, không nối đồng thời hai ngõ ra analog vào chân này.

Không thay độ ẩm đất bằng độ ẩm không khí, không đổi trực tiếp ADC thành lux. API lưu số đo còn thiếu là null và chặn tự tưới khi dữ liệu không đủ. `HARDWARE_VERIFIED` mặc định false; chỉ bật sau khi kiểm tra relay, hiệu chuẩn cảm biến, và thử dừng bơm khi hết hạn/mất mạng. Board vẫn giữ giới hạn mỗi lệnh, phản hồi xác nhận và ngắt relay khi mất kết nối.

## 2. Biên dịch và nạp

Cài PlatformIO, mở thư mục board tương ứng, rồi chạy:

```powershell
# Board cảm biến & bơm ESP32-S3 (mạch thật VĐK + PBL4), với include/config.h của nhóm
pio run -d hardware/esp32_s3_irrigation -e esp32-s3-devkitc-1
pio run -d hardware/esp32_s3_irrigation -e esp32-s3-devkitc-1 -t upload
# Camera S3, với config.h của nhóm
pio run -d hardware/esp32_cam -e esp32-s3-devkitc-1
pio run -d hardware/esp32_cam -e esp32-s3-devkitc-1 -t upload
# NodeMCU (dự phòng), với config.h của nhóm
pio run -d hardware/nodemcu_v2 -e nodemcuv2
pio run -d hardware/nodemcu_v2 -e nodemcuv2 -t upload
```

Các môi trường `esp32-s3-check`, `esp32cam-check`, `nodemcuv2-check` chỉ biên dịch với thông tin mẫu, không dùng để nạp chạy thật. Firmware camera cần đồng bộ giờ NTP để xác thực lệnh chụp.

## 3. Chạy và kiểm tra

1. Cấu hình `api/.env` và database theo README API. Mở `CHAY_WEB.bat`; web và API dùng `http://localhost:8000`. Script bật MQTT và bộ kiểm tra thời hạn bơm cùng API. Không mở thêm `app.mqtt_client` hoặc `app.irrigation_worker` riêng.
2. Mở `http://localhost:8000/health?check_database=true&check_hardware=true`. `database: ok`, `running: true`, `mqtt_connected: true` xác nhận API/database/broker; chưa xác nhận board đã nối dây hoặc gửi dữ liệu.
3. Nạp đúng firmware, mở Serial 115200, kiểm tra Wi-Fi, broker và đồng bộ giờ. Xem số đo mới đúng ID thiết bị trên web.
4. Chọn đúng vườn/camera và bấm chụp. Board nhận mã chụp, gửi ảnh về API; HTTP 201 là thành công. Web đợi đúng mã tối đa 90 giây. Ảnh đến muộn hoặc ảnh do cảnh báo môi trường tự chụp được tải lại mỗi 5 giây khi đang ở trang camera và không có thao tác chụp/tải ảnh.
5. Kiểm tra relay trên phần cứng thật trước khi dùng bơm. Kiểm thử phần mềm và biên dịch thành công không thay thế bước này.

Chỉ một máy trong nhóm chạy bộ nhận MQTT/điều khiển cho vườn dùng chung. Khóa tiến trình chỉ ngăn chạy trùng trong cùng thư mục trên một máy. Ảnh lưu trên ổ của máy API; dùng một API chung nếu muốn mọi thành viên xem cùng ảnh.

## Những phần không lấy từ ZIP

Các API/frontend cũ trùng phiên bản nền đã được bỏ qua để giữ quyền truy cập ảnh, kiểm tra dữ liệu và giới hạn bơm mới. Không phục hồi pH/N/P/K, không thay trọng số AI, không ghi đè công việc chuẩn bị huấn luyện CNN/MobileNetV2. Tài liệu demo trong ZIP có mô tả chân camera và kết quả AI không khớp code nên không dùng làm hướng dẫn chạy.

## Trạng thái kiểm tra ngày 26/11/2026

- API: 53 kiểm thử đạt trên database tạm, MQTT giả lập; không gửi lệnh đến bơm thật.
- Frontend: 18 kiểm thử đạt; đã kiểm tra trên trình duyệt ảnh upload độc lập tự xuất hiện, vùng tải ảnh hoạt động sau cập nhật và file đang chọn không bị mất. Không có lỗi JavaScript trong lượt kiểm tra này.
- Firmware: chưa xác nhận biên dịch thành công. Bộ công cụ PlatformIO tải bị ngắt (`IncompleteRead`) qua nhiều mirror; lượt tải thay thế cũng quá chậm và đã được dừng. Cần chạy lại các môi trường `*-check` khi tải đủ công cụ, rồi mới nạp cấu hình thật.
- Chưa kiểm thử với board/bơm thật. Còn thiếu thông tin nối cảm biến độ ẩm đất và hiệu chuẩn ánh sáng để hoàn thiện hai hàm đọc cảm biến.
