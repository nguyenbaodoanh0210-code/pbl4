# BÁO CÁO PBL4 — DỰ ÁN CÁC HỆ THỐNG THÔNG MINH

**TRƯỜNG ĐẠI HỌC BÁCH KHOA — ĐẠI HỌC ĐÀ NẴNG**
**KHOA CÔNG NGHỆ THÔNG TIN**

**ĐỀ TÀI:**
**HỆ THỐNG GIÁM SÁT KHU VƯỜN NGOÀI TRỜI & CHẨN ĐOÁN BỆNH ĐA PHƯƠNG THỨC (PBL4 SMARTGARDEN)**

- **Giảng viên hướng dẫn:** PGS.TS. Phạm Công Thắng
- **Nhóm thực hiện:** Nhóm 3 — Lớp học phần: 24T_Nhat1
- **Kho mã nguồn:** https://github.com/nguyenbaodoanh0210-code/pbl4
- **Hệ thống Cloud đang vận hành (HTTPS):** https://pbl4-greenhouse-api.onrender.com
- **Thời gian thực hiện:** Đà Nẵng, tháng 12/2026

| Họ và tên sinh viên | MSSV | Lớp học phần |
| :--- | :--- | :--- |
| Nguyễn Bảo Doanh | 102240299 | 24T_Nhat1 |
| Nguyễn Trọng Hân | 102240306 | 24T_Nhat1 |
| Nguyễn Anh Hoa | 102240307 | 24T_Nhat1 |
| Nguyễn Trần Thảo Nhi | 102240328 | 24T_Nhat1 |

---

# I. GIỚI THIỆU ĐỀ TÀI

## A. Hiện trạng và tầm quan trọng

Trong bối cảnh nông nghiệp đô thị và canh tác ngoài trời quy mô hộ gia đình, vườn sân thượng hay vườn thực nghiệm tại Việt Nam, các loại cây trồng phổ biến như **cây ớt (Capsicum annuum)** và **cây xà lách (Lactuca sativa)** rất nhạy cảm với biến động vi khí hậu nhiệt đới (nắng nóng đột ngột, độ ẩm không khí cao kéo dài trước và sau mưa, đất khô nhanh hoặc ngập úng cục bộ). Thực tế chăm sóc thủ công hiện nay tồn tại hai bất cập rõ rệt: thứ nhất, người trồng đóng mở máy bơm theo cảm tính nên dễ quên tắt gây ngập úng hoặc làm bơm chạy khô khi cạn nguồn nước dẫn đến hỏng động cơ; thứ hai, việc phát hiện bệnh lá (như đốm lá, xoăn lá, vàng lá, bọ phấn trắng) chỉ dựa vào mắt thường dễ chậm trễ, khó phân biệt giữa tổn thương do nấm bệnh với stress sinh lý do thời tiết.

Việc kết hợp Internet vạn vật (IoT) để giám sát vi khí hậu và điều khiển tưới an toàn, cùng Trí tuệ nhân tạo (AI) đa phương thức nhận diện sớm bệnh lá từ ảnh camera và đồng bộ trực tuyến trên Web/App di động là hướng giải quyết thiết thực, giúp giảm công chăm sóc, hạn chế rủi ro phần cứng và nâng cao chất lượng canh tác ngoài trời.

## B. Tổng quan các sản phẩm và nghiên cứu tương tự

### 1. Các giải pháp trên thế giới

Trên thế giới, nhiều nền tảng nông nghiệp chính xác thương mại (như hệ thống tưới tự động Netafim, các bộ điều khiển nhà kính công nghiệp) đạt độ tin cậy cao nhờ tích hợp cảm biến công nghiệp và điều khiển khép kín, nhưng chi phí đầu tư thiết bị và thuê bao phần mềm rất lớn, kiến trúc đóng nên khó áp dụng ở quy mô hộ gia đình. Song song đó, các ứng dụng di động nhận diện bệnh cây thuần ảnh (như Plantix hay các mô hình CNN huấn luyện trên tập PlantVillage [10]) hỗ trợ nhận diện nhiều triệu chứng lá nhưng vận hành độc lập: người dùng phải chụp thủ công, thiếu bối cảnh cảm biến vi khí hậu tại vườn, dễ sinh cảnh báo nhầm khi chụp phải nền không có lá và không liên kết với bộ điều khiển tưới.

### 2. Các sản phẩm trong nước

Tại Việt Nam, phần lớn các mô hình vườn thông minh quy mô vừa và nhỏ sử dụng mạch ESP8266/ESP32 kết hợp các nền tảng trung gian như Blynk, ThingSpeak hoặc Firebase Realtime Database để đọc cảm biến nhiệt độ, độ ẩm và bật/tắt relay từ xa. Tuy nhiên, các giải pháp này thường thiếu cơ chế xác nhận phản hồi thật (ACK) từ phần cứng sau khi phát lệnh, chưa kiểm tra tình trạng bơm chạy khô, chưa tách biệt dữ liệu theo nhiều khu canh tác và chưa tích hợp camera tự động cùng mô hình AI đa phương thức nhận diện bệnh lá.

**Bảng 2. So sánh các nhóm giải pháp hiện có với đề tài PBL4 SmartGarden**

| Tiêu chí so sánh | IoT tưới thuần cảm biến | Ứng dụng AI thuần ảnh | Nền tảng thương mại | PBL4 SmartGarden (Đề tài) |
| :--- | :--- | :--- | :--- | :--- |
| Giám sát vi khí hậu & độ ẩm đất | Có (nhiệt, ẩm KK, ẩm đất) | Không | Có (đầy đủ) | Có (DHT22 + Ẩm đất V2.0.0 hiệu chuẩn 12-bit + Dự báo Open-Meteo) |
| Điều khiển bơm & bảo vệ an toàn | Bật/tắt cơ bản, hiếm ACK | Không | Rất cao | Xác nhận ACK 2 pha, chống phát lại, lease ≤ 120s, chống chạy khô 15s |
| Thu ảnh tán lá tự động & chụp di động | Không | Chỉ chụp thủ công | Tùy chọn đắt tiền | Kết hợp ESP32-CAM (MQTT) + Camera/Thư viện điện thoại |
| Chẩn đoán bệnh đa phương thức | Không | Chỉ dựa trên ảnh đơn thuần | Hạn chế/độc quyền | MobileNetV2 6 lớp (chặn báo giả `no_leaf`) + đối chiếu cửa sổ cảm biến |
| Nền tảng người dùng & Cloud | App hãng thứ 3 (Blynk...) | App di động độc lập | Web/App trả phí | Web Dashboard MVC + App Android riêng + Cloud HTTPS miễn phí 24/7 |
| Chi phí & khả năng mở rộng | Thấp | Thấp | Rất cao | Thấp (~591.000 VNĐ), kiến trúc MVC mã nguồn mở dễ mở rộng |

## C. Các vấn đề cần giải quyết của đề tài

Từ khảo sát hiện trạng trên, đồ án tập trung giải quyết năm bài toán kỹ thuật cốt lõi:
1. **Giám sát và điều khiển bơm an toàn ở tầng phần cứng biên:** Đọc ổn định DHT22 và cảm biến độ ẩm đất điện dung V2.0.0 theo cơ chế không chặn (`millis()`), đồng thời ngăn chặn bơm chạy quá hạn khi mất mạng, bơm chạy khô khi hụt nước và lỗi thực thi lặp lệnh MQTT cũ.
2. **Tách biệt luồng ảnh dung lượng lớn khỏi luồng cảm biến:** Tránh đẩy ảnh JPEG hàng chục kilobyte chung kênh MQTT với cảm biến nhằm bảo đảm độ trễ thấp cho lệnh điều khiển bơm.
3. **Chống rò rỉ dữ liệu và chống cảnh báo bệnh giả trên tập ảnh nhỏ:** Tập ảnh lá ớt thực nghiệm có quy mô hạn chế và dễ rò rỉ nếu ảnh trùng lọt sang cả train và test; đồng thời khi camera chụp trúng nền đất, chậu hoặc vật thể không có lá, hệ thống phải từ chối gán nhãn bệnh giả.
4. **Hợp nhất ngữ cảnh môi trường vào kết quả thị giác (Multimodal Fusion):** Kết hợp xác suất phân loại ảnh với chuỗi số đo nhiệt độ, độ ẩm không khí trong cửa sổ 60 phút gần nhất để tăng/giảm độ tin cậy chẩn đoán và đưa ra khuyến nghị chăm sóc phù hợp từng giống cây.
5. **Triển khai đồng bộ Cloud HTTPS + Web + App Android với chi phí 0 đồng:** Tối ưu mô hình học sâu 6 lớp để chạy ổn định trong giới hạn 512 MB RAM của máy chủ Render Singapore miễn phí, phục vụ đồng thời trình duyệt Web và ứng dụng Android từ xa.

## D. Giải pháp tổng quan, mục tiêu và phạm vi nghiên cứu

Hệ thống **PBL4 SmartGarden** được thiết kế theo kiến trúc 3 tầng: **Tầng 1 (Thiết bị biên IoT)** tách hai node độc lập gồm `ESP32-S3-DevKitC-1` (cảm biến & bơm bảo vệ 5 lớp qua MQTT) và `ESP32-CAM` (chụp ảnh JPEG gửi qua HTTP/HTTPS); **Tầng 2 (Cloud Backend, CSDL & AI)** gồm MQTT Broker, FastAPI MVC, tiến trình `HardwareRuntime` giám sát bơm 2 giây/lần, Neon Serverless PostgreSQL (11 bảng ORM), dự báo thời tiết Open-Meteo [12] và mô hình AI 6 lớp MobileNetV2 tối ưu TFLite (8,51 MB); **Tầng 3 (Ứng dụng người dùng)** gồm Web Dashboard Desktop MVC và ứng dụng Android `PBL4 SmartGarden` (5 tab, 20 tính năng).

- **Đối tượng & phạm vi thực tế:** Tập trung cho khu vườn ngoài trời trồng cây ớt và cây xà lách chia thành từng luống canh tác (`greenhouse_areas`). Các thông số vật lý thu thập gồm nhiệt độ không khí (°C), độ ẩm không khí (%RH), độ ẩm đất (%), cường độ ánh sáng (tùy chọn khi có cảm biến hiệu chuẩn), ảnh tán lá JPEG/PNG và dự báo thời tiết công khai Open-Meteo. Hệ thống tập trung hoàn toàn vào các thông số vật lý đo được bằng phần cứng thực tế và hình ảnh tán lá.

---

# II. GIẢI PHÁP VÀ THIẾT KẾ HỆ THỐNG

## A. Giải pháp về phần cứng và truyền thông

### 1. Kiến trúc phần cứng 3 tầng và giao tiếp MQTT / HTTPS

Kiến trúc tổng thể 3 tầng của PBL4 SmartGarden được minh họa tại Hình 1. Ở tầng biên, việc tách node cảm biến/bơm (**ESP32-S3-DevKitC-1**) và node thị giác (**ESP32-CAM OV2640**) giúp việc nén và tải ảnh JPEG không làm gián đoạn vòng lặp an toàn của máy bơm. Bên cạnh firmware chính cho ESP32-S3 (`hardware/esp32_s3_irrigation/`), kho mã nguồn cũng duy trì nhánh tham khảo cho NodeMCU ESP8266 (`hardware/nodemcu_v2/`).

![Kiến trúc tổng thể 3 tầng của hệ thống PBL4 SmartGarden](report_assets/fig1_architecture.png)

*Hình 1. Kiến trúc tổng thể 3 tầng và triển khai Cloud HTTPS của hệ thống PBL4 SmartGarden.*

Hệ thống phối hợp hai giao thức chuẩn: **MQTT [4]** (cổng 1883 hoặc TLS 8883 qua `test.mosquitto.org` / HiveMQ Cloud) cho bản tin cảm biến, lệnh bơm, phản hồi ACK và lệnh chụp ảnh; và **HTTP/HTTPS REST** (hỗ trợ `WiFiClientSecure` khi `SERVER_USE_TLS=1` lên Cloud cổng 443 hoặc LAN cổng 8000) cho truyền ảnh nhị phân và giao tiếp Web/App (Bảng 3).

**Bảng 3. Quy ước các topic MQTT và endpoint HTTP/HTTPS giao tiếp thiết bị biên**

| Kênh / Giao thức | Topic MQTT hoặc Endpoint HTTP | Chiều truyền | Mục đích & Trường dữ liệu chính |
| :--- | :--- | :--- | :--- |
| MQTT Telemetry | `smart_greenhouse/24T_Nhat1/sensors` | ESP32-S3 → Server | Gửi `device_id`, `device_token`, `timestamp` (UTC), `temperature`, `humidity`, `soil_moisture` mỗi 15 giây. |
| MQTT Lệnh bơm | `smart_garden/{greenhouse_id}/pump/cmd` | Server → ESP32-S3 | Gửi `command_id` (UUID), `device_id`, `command_token`, `actuator_type: "PUMP"`, `is_on`, `run_seconds` (≤ 120s), `issued_at`, `expires_at` (≤ 10s). |
| MQTT Phản hồi bơm | `smart_garden/{greenhouse_id}/pump/feedback` | ESP32-S3 → Server | Xác nhận trạng thái relay thực tế (`device_id`, `device_token`, `command_id`, `is_on`) sau khi bật, tắt, hết hạn hoặc tự cắt chống chạy khô. |
| MQTT Lệnh chụp ảnh | `smart_garden/{greenhouse_id}/camera/cmd` | Server → ESP32-CAM | Kích hoạt chụp ảnh từ xa kèm `capture_id`, `device_id`, `trigger_type` (`MANUAL` / `SCHEDULED`). |
| HTTPS Multipart | `POST /api/camera/diagnose` | ESP32-CAM / Mobile / Web → Server | Tải ảnh JPEG/PNG (≤ 10 MB) kèm `device_id`, `capture_id`, `trigger_type` và `X-Device-Token` hoặc JWT Bearer để suy luận AI 6 lớp. |
| HTTPS Phản hồi dự phòng | `POST /api/greenhouses/pump-feedback` | Thiết bị → Server | Kênh HTTP dự phòng ghi nhận ACK trạng thái relay nếu không gửi qua MQTT. |

### 2. Các linh kiện phần cứng và bảng kê chi phí

Các linh kiện được chọn theo tiêu chí dễ tìm, bền ngoài trời, dùng bộ ADC1 không xung đột Wi-Fi và cách ly tốt nguồn động cơ (Bảng 4 và Bảng 5).

**Bảng 4. Danh sách linh kiện, thông số kỹ thuật đầu vào/đầu ra và nguyên tắc hoạt động**

| STT | Tên linh kiện | Thông số đầu vào / Nguồn | Đầu ra / Giao tiếp | Nguyên tắc hoạt động & Vai trò trong hệ thống |
| :---: | :--- | :--- | :--- | :--- |
| 1 | ESP32-S3-DevKitC-1 (N16R8) [1] | 5V qua USB (ổn áp 3,3V), 16 MB Flash, 8 MB PSRAM | Wi-Fi 2.4 GHz, GPIO 3,3V, ADC1 12-bit (0–4095) | Vi điều khiển trung tâm đọc DHT22, ẩm đất V2.0.0, đồng bộ NTP, giao tiếp MQTT hai chiều và đóng cắt relay kèm bảo vệ chạy khô. |
| 2 | ESP32-CAM AI-Thinker (OV2640) [2] | 5V DC (≥ 1A ổn định), tích hợp LED Flash | Ảnh JPEG SVGA 800×600 qua Wi-Fi HTTP/HTTPS | Chụp ảnh tán lá theo lệnh MQTT từ Web/App và đẩy lên FastAPI; tách độc lập để tránh nghẽn node cảm biến. |
| 3 | Cảm biến DHT22 (AM2302) [3] | 3,3V – 5V DC (~1,5 mA) | 1-Wire (`GPIO 5`), -40..80°C (±0,5°C), 0..100%RH (±2%) | Đo nhiệt độ và độ ẩm không khí chu kỳ ≥ 2,5s; cung cấp bối cảnh cho tầng AI đa phương thức. |
| 4 | Cảm biến độ ẩm đất điện dung V2.0.0 | 3,3V DC (tránh bão hòa ADC 3,3V) | Analog (`GPIO 6`, ADC1) | Đo thay đổi điện dung đất chống ăn mòn điện cực; hiệu chuẩn khô 3200 → 0%, ướt 1350 → 100%. |
| 5 | Module Relay 1 kênh 5V (cách ly Opto) | Điều khiển 3,3V (Jumper H — Active-HIGH), cuộn hút 5V | Tiếp điểm cơ khí COM – NO – NC (tối đa 10A) | Nhận mức HIGH từ `GPIO 4` (`RELAY_ACTIVE_LOW = false`) đóng mạch nguồn bơm độc lập, cách ly nhiễu cảm ứng ngược. |
| 6 | Máy bơm nước mini DC + ống tưới | Nguồn riêng 5V – 12V DC | Lưu lượng tưới gốc/nhỏ giọt | Tưới nước khi relay đóng; cấp nguồn độc lập tránh sụt áp reset ESP32-S3 khi động cơ khởi động. |
| 7 | Mạch nạp FTDI / Đế ESP32-CAM-MB & phụ kiện | 5V USB | UART TX/RX, dây cắm, hộp bảo vệ | Nạp firmware ESP32-CAM (nối `IO0`–`GND` khi nạp) và bảo vệ mạch ngoài trời. |

**Bảng 5. Bảng kê chi phí linh kiện dự kiến của đồ án PBL4 SmartGarden**

| STT | Hạng mục linh kiện | Số lượng | Đơn giá tham khảo (VNĐ) | Thành tiền (VNĐ) |
| :---: | :--- | :---: | :---: | :---: |
| 1 | Board ESP32-S3-DevKitC-1 (N16R8) | 1 | 185.000 | 185.000 |
| 2 | Module ESP32-CAM (OV2640) kèm đế nạp ESP32-CAM-MB | 1 | 175.000 | 175.000 |
| 3 | Cảm biến nhiệt độ – độ ẩm không khí DHT22 (AM2302) | 1 | 65.000 | 65.000 |
| 4 | Cảm biến độ ẩm đất điện dung V2.0.0 | 1 | 28.000 | 28.000 |
| 5 | Module Relay 1 kênh 5V có cách ly Opto (jumper H/L) | 1 | 18.000 | 18.000 |
| 6 | Máy bơm nước mini DC 5V/12V + ống silicon tưới | 1 | 45.000 | 45.000 |
| 7 | Nguồn adapter độc lập, breadboard, dây jumper, hộp bảo vệ | 1 bộ | 75.000 | 75.000 |
| 8 | Hạ tầng Cloud (Render Singapore, Neon PostgreSQL, Colab GPU) | 1 hệ thống | 0 (Gói Free) | 0 |
| | **Tổng cộng chi phí ước tính** | | | **591.000 VNĐ** |

### 3. Sơ đồ lắp mạch, ánh xạ chân và Thuật toán 1 bảo vệ bơm 5 lớp

Sơ đồ đấu nối nguyên lý và bảng ánh xạ chân trên mạch thật được trình bày tại Hình 2 và Bảng 6. Cảm biến độ ẩm đất bắt buộc nối vào bộ **ADC1 (`GPIO 6`)** vì ADC2 bị khóa khi bật Wi-Fi trên ESP32; Jumper trên module Relay gạt mức **H (Active-HIGH)** để tương thích mức 3,3V không tự kích khi cấp nguồn 5V.

![Sơ đồ đấu nối nguyên lý phần cứng ESP32-S3 và ESP32-CAM](report_assets/fig2_hardware_wiring.png)

*Hình 2. Sơ đồ đấu nối nguyên lý phần cứng ESP32-S3-DevKitC-1, ESP32-CAM và 5 lớp bảo vệ phần cứng.*

**Bảng 6. Bảng ánh xạ chân kết nối phần cứng trên ESP32-S3-DevKitC-1 và ESP32-CAM**

| Thiết bị / Ngoại vi | Chân trên ngoại vi | Chân trên Vi điều khiển | Hằng số cấu hình (`config.h`) | Ghi chú kỹ thuật |
| :--- | :--- | :--- | :--- | :--- |
| Module Relay 1 kênh | IN | ESP32-S3 `GPIO 4` | `RELAY_PIN = 4`, `RELAY_ACTIVE_LOW = false` | Jumper mức H; mặc định `LOW` (tắt bơm) ngay khi boot. |
| Cảm biến DHT22 | DATA | ESP32-S3 `GPIO 5` | `DHT_PIN = 5`, `DHTTYPE = DHT22` | Nguồn 3,3V; chu kỳ đọc tối thiểu 2,5 giây. |
| Cảm biến ẩm đất V2.0.0 | AOUT | ESP32-S3 `GPIO 6` | `SOIL_PIN = 6` (`SOIL_DRY_RAW=3200`, `SOIL_WET_RAW=1350`) | Kênh ADC1 an toàn Wi-Fi; cấp 3,3V tránh bão hòa. |
| Cảm biến ánh sáng (tùy chọn) | AOUT | Chưa gắn (`-1`) | `LIGHT_PIN = -1` | Trả `NAN` và không gửi số liệu giả khi chưa gắn cảm biến hiệu chuẩn. |
| Camera OV2640 (AI-Thinker) | Bus D0–D7, XCLK, SIOD/SIOC | Chân cố định ESP32-CAM | `camera_pins.h` | Có PSRAM dùng `FRAMESIZE_SVGA` (800×600), không PSRAM dùng `VGA` (640×480). |
| LED Flash ESP32-CAM | LED tích hợp | ESP32-CAM `GPIO 4` | `FLASH_LED_PIN` | Bật hỗ trợ sáng 80 ms khi chụp rồi tắt ngay. |

**Thuật toán 1. Lọc nhiễu ADC, hiệu chuẩn cảm biến và bảo vệ bơm 5 lớp trên ESP32-S3**

- *Đầu vào:* Tín hiệu 1-Wire DHT22 (`GPIO 5`), điện áp ADC1 12-bit từ cảm biến độ ẩm đất V2.0.0 (`GPIO 6`) và bản tin lệnh MQTT `pump/cmd`.
- *Đầu ra:* Bản tin JSON telemetry UTC, tín hiệu kích Relay (`GPIO 4`) và bản tin xác nhận ACK `pump/feedback`.

```text
Công thức lọc trung bình N = 10 mẫu và hiệu chuẩn tuyến tính hai điểm:
  ADC_avg = (1 / 10) × Σ_{k=1..10} analogRead(SOIL_PIN)   [cách nhau 2 ms/mẫu]
  Nếu ADC_avg ≤ 10 hoặc ADC_avg ≥ 4090  →  trả về NAN (báo hở mạch / chập cảm biến)
  Ngược lại: Soil% = clamp( (ADC_avg − 3200) × 100 ÷ (1350 − 3200), 0.0, 100.0 )

GIẢI THUẬT 1: Non-Blocking ESP32-S3 Sensor & 5-Layer Pump Safety
1. Khởi tạo: đặt GPIO 4 = LOW (Relay OFF), pumpOn ← false, recentCommands[8] ← ∅.
2. Lặp không chặn bằng millis():
   2.1. Nếu mất Wi-Fi hoặc mất MQTT khi pumpOn == true → gọi stopRelay("mất mạng").
   2.2. Mỗi 2,5 giây: đọc DHT22; nếu NaN tăng dhtFailCount (≥ 3 lần thì dhtValid ← false).
   2.3. Khi nhận MQTT pump/cmd(msg):
        a) Kiểm tra khớp 4 khóa: device_id, greenhouse_id, command_token, actuator_type == "PUMP".
        b) Nếu command_id == lastCommandId → chỉ gửi lại ACK, KHÔNG gia hạn thời gian bơm.
        c) Nếu command_id ∈ recentCommands[8] → hủy lệnh (chống phát lại Replay).
        d) Kiểm tra đồng bộ NTP: nowEpoch ≥ 1700000000 và 0 ≤ expires_at − issued_at ≤ 10s.
        e) Nếu is_on == true: yêu cầu HARDWARE_VERIFIED == true, !pumpOn, 1 ≤ run_seconds ≤ 120.
           Lưu command_id, bật Relay (GPIO 4 = HIGH), đặt pumpDeadlineMs ← now + run_seconds×1000,
           ghi mốc soilAtDryCheck ← Soil%, gửi ACK (is_on = true).
        f) Nếu is_on == false: gọi stopRelay("lệnh dừng từ xa") và gửi ACK (is_on = false).
   2.4. Khi pumpOn == true:
        a) Nếu now ≥ pumpDeadlineMs → stopRelay("hết hạn lease cứng") + gửi ACK.
        b) Sau mỗi 15 giây (DRY_RUN_CHECK_MS): đo Soil_now; nếu (Soil_now − soilAtDryCheck) < 3,0%
           → stopRelay("chống chạy khô") + gửi ACK.
   2.5. Mỗi 15 giây: nếu dhtValid và NTP hợp lệ → đóng gói JSON UTC gửi topic sensors.
```

## B. Giải pháp Trí tuệ nhân tạo

### 1. Công nghệ và thư viện AI sử dụng

- **Huấn luyện học sâu:** Python 3.12, TensorFlow / Keras `2.21.0` trên Google Colab GPU T4 để huấn luyện đối chứng đồng thời hai mô hình thị giác 6 lớp trên cùng tệp kiểm định `manifest.json`.
- **Triển khai suy luận gọn nhẹ:** `ai-edge-litert` (LiteRT / TFLite) [9], Pillow (PIL) và NumPy được đóng gói trong `api/app/ai/disease.py` (kèm cơ chế tự động ưu tiên Keras cục bộ hoặc TFLite trên Cloud thông qua biến `DISEASE_RUNTIME=tflite` và khóa đồng bộ luồng `threading.Lock()`).
- **Nghiên cứu học máy tưới tiêu:** CatBoost, Scikit-learn (Random Forest) và Pandas trong `api/scripts/` để thực nghiệm đối chứng dự báo độ ẩm đất và quyết định tưới.

### 2. Quy trình tiền xử lý ảnh và bối cảnh cảm biến

Trước khi suy luận tại `predict_disease()`, mọi tệp ảnh đầu vào được kiểm tra định dạng nhị phân thực tế (header JPEG/PNG), giới hạn dung lượng ≤ 10 MB và độ phân giải ≤ 20 megapixel nhằm chống lỗi giải mã hoặc tràn bộ nhớ. Tiếp theo, ảnh được chuyển sang hệ màu RGB 3 kênh và thay đổi kích thước về chuẩn đầu vào (`224×224` cho MobileNetV2 hoặc `160×160` cho Small CNN) theo chuẩn nội suy PIL Bicubic dải `[0, 255]` (để lớp `Rescaling` gắn sẵn bên trong mô hình tự chuẩn hóa về `[-1, 1]` hoặc `[0, 1]`, tránh sai lệch giữa lúc huấn luyện và lúc triển khai). Song song đó, dịch vụ `multimodal_service.py` truy vấn các bản ghi cảm biến của đúng luống cây trong cửa sổ 60 phút gần nhất để tổng hợp trạng thái vi khí hậu.

### 3. Kiến trúc hai mô hình phân loại 6 lớp (MobileNetV2 và Small CNN)

Hệ thống xây dựng và đối chứng công bằng hai kiến trúc mạng phân loại cùng 6 lớp (`healthy`, `leaf curl`, `leaf spot`, `whitefly`, `yellowish`, `no_leaf`):
- **Model 1 — MobileNetV2 (mô hình chính đang triển khai):** Áp dụng Transfer Learning từ trọng số ImageNet [8], khai thác các khối *Inverted Residual* và tích chập tách chiều sâu (*Depthwise Separable Convolution*) giúp trích xuất đặc trưng hình thái, đốm bệnh và gân lá mạnh mẽ ngay cả khi số ảnh mỗi lớp lá còn nhỏ, đồng thời giữ dung lượng gọn nhẹ khi xuất sang TFLite (8,51 MB).
- **Model 2 — Small CNN (mô hình đối chứng):** Mạng tích chập 3 khối (32 → 64 → 128 bộ lọc) tự thiết kế và huấn luyện hoàn toàn từ đầu trên kích thước `160×160`, nhằm kiểm chứng định lượng hiệu quả vượt trội của Học chuyển giao so với huấn luyện từ đầu.

### 4. Cơ chế chặn báo giả `no_leaf` và Hợp nhất Đa phương thức (Thuật toán 4)

Trong bài toán thực tế ngoài vườn, nếu chỉ huấn luyện 5 lớp bệnh lá, hàm Softmax sẽ luôn ép ảnh nền đất, chậu cây hay vật thể lạ thành một nhãn bệnh nào đó gây cảnh báo giả. Để giải quyết triệt để, nhóm bổ sung trực tiếp **lớp âm tính thứ 6 (`no_leaf`)** ngay trong không gian phân loại kết hợp **Thuật toán 4 (Multimodal Late Fusion)** minh họa tại Hình 3:

![Quy trình suy luận AI đa phương thức 6 lớp và điều khiển tưới an toàn](report_assets/fig4_ai_multimodal_flow.png)

*Hình 3. Quy trình suy luận AI đa phương thức 6 lớp (kèm bộ lọc `no_leaf`) và luồng điều khiển tưới an toàn 2 pha.*

```text
Công thức tổng hợp cửa sổ môi trường (W = 60 phút) và hợp nhất độ tin cậy:
  r_high                  = count(H_i ≥ H_fungal) ÷ N      [H_fungal mặc định = 85%]
  sustained_high_humidity = (H_cur ≥ H_fungal) ∧ (count ≥ 2 ∨ r_high ≥ 0,5)
  low_light_detected      = (L_cur ≤ L_fungal) ∨ (L_avg ≤ L_fungal)
  heat_stress             = (T_cur ≥ T_max)   ;   dry_stress = (H_cur ≤ H_min)
  P_final                 = clamp(P_CNN + Δ, 0,05, 0,99)

GIẢI THUẬT 4: Multimodal Late Fusion & no_leaf Guard (multimodal_service.py)
1. Chọn lớp cực đại c* = argmax(P_CNN), p* = P_CNN[c*], ánh xạ hồ sơ bệnh profile(c*).
2. Nhánh bảo vệ ảnh không có lá (no_leaf Guard):
   Nếu profile(c*) == "no_leaf":
      Đặt has_leaf ← False, Δ ← 0,00, P_final ← p*.
      Trả "Không phát hiện lá cây trong ảnh", bỏ qua đối chiếu thời tiết và
      KHÔNG tạo bản ghi recommendations hay notifications cảnh báo bệnh giả.
3. Nhánh hợp nhất ngữ cảnh môi trường (khi has_leaf == True và có dữ liệu cảm biến):
   - Hồ sơ fungal (leaf spot / fungal):
       + sustained_high_humidity ∧ low_light_detected  →  Δ = +0,12 (+12%)
       + sustained_high_humidity                       →  Δ = +0,07 (+7%)
       + H_cur < (H_max − 10%) ∧ ¬low_light            →  Δ = −0,08 (−8%, vườn khô thoáng)
   - Hồ sơ yellowish (vàng lá):
       + sustained_high_humidity ∨ low_light_detected  →  Δ = +0,08 (+8%)
       + Ngược lại (môi trường ổn định)                →  Δ = −0,04 (−4%, gợi ý kiểm tra rễ/thoát nước)
   - Hồ sơ heat_pest (leaf curl / whitefly):
       + heat_stress ∨ dry_stress                      →  Δ = +0,09 (+9%, trời nóng/khô)
       + Ngược lại                                     →  Δ = −0,04 (−4%, kiểm tra mặt dưới lá)
   - Hồ sơ healthy (khỏe mạnh):
       + sustained_high_humidity ∧ low_light_detected  →  Δ = −0,05 (phát cảnh báo sớm nguy cơ nấm)
       + Ngược lại                                     →  Δ = +0,02 (điều kiện lý tưởng)
4. Lưu đầy đủ vào camera_logs; chỉ sinh recommendations & notifications khi ¬is_healthy và has_leaf == True.
```

### 5. Giải pháp học máy tưới tiêu đối chứng và dự báo Open-Meteo

Song song với AI thị giác, nhóm nghiên cứu đối chứng hai thuật toán hồi quy/phân loại mạnh trên dữ liệu dạng bảng là **CatBoost** (Gradient Boosting trên cây đối xứng *Oblivious Trees*) và **Random Forest** (Bagging) để đánh giá khả năng dự báo độ ẩm đất và lượng nước tưới. Đồng thời, hệ thống tích hợp **Open-Meteo Forecast API** [12] (timeout 4 giây, cache 15 phút) để cung cấp dự báo nắng nóng và lượng mưa 2 ngày theo tọa độ vườn phục vụ điều chỉnh thời lượng tưới an toàn.

## C. Giải pháp phần mềm

### 1. Phát biểu bài toán và đặc tả Input/Output

Phần mềm được xây dựng theo kiến trúc **MVC** đồng nhất giữa Backend FastAPI, Web Dashboard Desktop và ứng dụng Android React Native/Expo nhằm kết nối mạch ESP32 ngoài vườn với người trồng qua Internet. Đặc tả vào/ra và ngăn xếp công nghệ được tổng hợp ở Bảng 7 và Bảng 8.

**Bảng 7. Đặc tả dữ liệu đầu vào (Input) và đầu ra (Output) của hệ thống PBL4 SmartGarden**

| Phân hệ | Dữ liệu đầu vào (Input) | Dữ liệu đầu ra (Output) |
| :--- | :--- | :--- |
| Node Cảm biến & Bơm (ESP32-S3) | Tín hiệu 1-Wire DHT22, ADC1 12-bit ẩm đất V2.0.0, lệnh MQTT `pump/cmd` có chữ ký token và hạn thực thi. | Gói MQTT JSON (`temperature`, `humidity`, `soil_moisture`, `timestamp` UTC), mức logic GPIO 4 kích relay, bản tin ACK `pump/feedback`. |
| Node Camera (ESP32-CAM) | Lệnh MQTT `camera/cmd` (`capture_id`, `trigger_type`); hình ảnh tán lá qua cảm biến OV2640. | Ảnh JPEG SVGA (800×600) gửi qua `POST /api/camera/diagnose` kèm `device_id`, `capture_id`, `device_token`. |
| Backend FastAPI & AI Engine | Telemetry MQTT, ảnh JPEG/PNG (từ ESP32-CAM, Web hoặc App), ngưỡng khu vườn, dự báo Open-Meteo. | Dữ liệu chuẩn hóa trong 11 bảng PostgreSQL, kết quả AI 6 lớp + giải thích đa phương thức, lệnh bơm có lease, khuyến nghị và thông báo. |
| Web Dashboard & App Android | Đăng ký/đăng nhập, chọn vườn/luống, bật/tắt bơm hoặc lưu ngưỡng AUTO, chụp/tải ảnh, duyệt log/thông báo. | Thông số thời gian thực, lịch sử 24 mốc & biểu đồ, trạng thái bơm phân biệt ACK thật, kết quả AI 6 lớp kèm ảnh có token, khuyến nghị & cảnh báo. |

**Bảng 8. Tổng hợp công nghệ, thư viện và công cụ triển khai hệ thống**

| Thành phần | Công nghệ / Thư viện chính | Vai trò trong hệ thống |
| :--- | :--- | :--- |
| Backend API & Worker | Python 3.12, FastAPI [5], Uvicorn (1 worker), Paho-MQTT | Cung cấp 7 nhóm REST API, phục vụ static Web Dashboard, chạy `HardwareRuntime` lắng nghe MQTT & Watchdog 2s. |
| ORM & Cơ sở dữ liệu | SQLAlchemy 2.0 [6], Pydantic v2, PostgreSQL 16 (Neon Serverless) [7] | Ánh xạ 11 bảng quan hệ, khóa ngoại tổng hợp, SSL TLS, `pool_recycle=240s`. |
| AI Thị giác & Tưới | TensorFlow/Keras (Colab T4), MobileNetV2 [8], `ai-edge-litert` (8,51 MB) [9], CatBoost, Scikit-learn | Chẩn đoán bệnh lá 6 lớp trực tiếp trên Render Free 512 MB RAM (~40 MB RAM) và nghiên cứu đối chứng tưới tiêu. |
| Web Dashboard Desktop | HTML5, CSS3 (4 tệp giao diện), JavaScript ES Modules, Node.js (`server.mjs`) | Giao diện quản trị & giám sát MVC thuần, phản hồi tốt ở 1440px / 768px / 390px. |
| Ứng dụng Mobile Android | React Native, Expo SDK 58, TypeScript, Expo Router, `expo-image-picker`, Gradle | Ứng dụng `PBL4 SmartGarden` 5 tab (20 tính năng), biên dịch APK Release cài trực tiếp trên Android. |
| Triển khai & Kiểm thử | Docker, Render Blueprint (`render.yaml`), Python `unittest`, Node `test`, `tsc` | Vận hành Cloud HTTPS Singapore miễn phí và kiểm thử hồi quy 83 kịch bản tự động. |

### 2. Phân tích chức năng, phân quyền tác nhân và đối chiếu Web – App Mobile

Hệ thống phân chia rõ ba nhóm tác nhân: **Khách chưa đăng nhập** (đăng ký tài khoản, đăng nhập JWT, kiểm tra `/health`), **Người dùng đã đăng nhập (`FARMER`)** (toàn quyền quản lý vườn/luống/thiết bị thuộc chính `user_id` của mình qua `access_service.py`, giám sát cảm biến, điều khiển bơm, chụp/chẩn đoán AI 6 lớp, áp dụng khuyến nghị và đọc thông báo) và **Thiết bị biên IoT** (xác thực qua `DEVICE_INGEST_TOKEN` để gửi telemetry, nhận lệnh bơm, gửi ACK và tải ảnh). Phân tách module MVC và đối chiếu đầy đủ 20 nhóm chức năng giữa Web và App được trình bày tại Bảng 9 và Bảng 10.

**Bảng 9. Phân tách các module nghiệp vụ Backend, Web và Mobile theo kiến trúc MVC**

| Tầng MVC | Backend (`api/app/`) | Web Dashboard (`frontend/js/`) | Mobile App (`mobile/src/`) |
| :--- | :--- | :--- | :--- |
| Model | `models/` (11 bảng ORM), `schemas/` (Pydantic DTO), `core/database.py`, `core/auth.py` | `models/apiClient.js`, `models/store.js`, `models/cameraWorkflow.js` | `api.ts` (HTTP + Multipart), `domain.ts`, `storage.ts` |
| Controller | `controllers/` (7 router: `auth`, `garden`, `device`, `actuator`, `camera`, `ai`, `alert`) | `controllers/appController.js`, `controllers/router.js` | `AppShell.tsx`, `app/_layout.tsx`, 5 route tabs (`index`, `pump`, `camera`, `alerts`, `connection`) |
| Service / AI / View | `services/` (`mqtt_service`, `actuator_service`, `actuator_feedback`, `camera_service`, `multimodal_service`, `weather_service`, `sensor_validation`), `ai/disease.py` | `views/` (`authView`, `dashboardView`, `irrigationView`, `diagnosisView`, `historyView`, `alertsView`, `gardenView`, `components`) | `GardenPanel.tsx`, `CameraPanel.tsx`, `AlertsPanel.tsx`, `ui.tsx` |

**Bảng 10. Đối chiếu 20 nhóm chức năng giữa Web Dashboard Desktop và App Mobile Android**

| STT | Nhóm chức năng | Web Dashboard Desktop | App Mobile Android (`PBL4 SmartGarden`) |
| :---: | :--- | :---: | :---: |
| 1 | Đăng ký tài khoản mới (`POST /api/auth/register`) | Có | Có |
| 2 | Đăng nhập & lưu phiên JWT (`POST /api/auth/login`) | Có | Có |
| 3 | Xem & cập nhật hồ sơ cá nhân (`/api/auth/me`) | Có | Xem thông tin phiên |
| 4 | Cấu hình URL máy chủ động (LAN / Cloud HTTPS) | Theo domain phục vụ | Có (Tab Kết nối, mặc định Cloud HTTPS) |
| 5 | Quản lý danh sách vườn & chuyển đổi khu vườn | Có (đầy đủ CRUD) | Có (chọn & theo dõi vườn) |
| 6 | Tạo / sửa / xóa khu canh tác (`greenhouse_areas`) & ngưỡng riêng | Có | Xem tổng hợp theo vườn |
| 7 | Quản lý thiết bị IoT (thêm/xóa mềm/đổi trạng thái) | Có | Hiển thị danh sách thiết bị vườn |
| 8 | Giám sát cảm biến thời gian thực (Nhiệt độ, Ẩm KK, Ẩm đất, Lux) | Có | Có (Tab Vườn) |
| 9 | Dự báo thời tiết ngoài trời 2 ngày (Open-Meteo) | Có | Tập trung số đo trực tiếp tại vườn |
| 10 | Điều khiển bơm thủ công (MANUAL) có giới hạn thời lượng | Có | Có (Tab Máy bơm) |
| 11 | Cấu hình tưới tự động (AUTO) theo ngưỡng độ ẩm đất | Có | Có (Tab Máy bơm) |
| 12 | Phân biệt trạng thái lệnh gửi vs ACK thật từ board | Có | Có (không tự thử lại lệnh bơm lỗi) |
| 13 | Thống kê phiên tưới & thời lượng tưới theo 7 ngày | Có | Theo dõi trạng thái & thời lượng phiên |
| 14 | Đồng hồ đếm lùi thời gian tưới dự kiến dừng (UTC+7) | Có | Hiển thị hạn dừng & cập nhật trạng thái |
| 15 | Cảnh báo thiếu dữ liệu / mất kết nối thiết bị | Có | Có |
| 16 | Kích hoạt chụp ảnh từ xa qua ESP32-CAM (MQTT) | Có | Có (Tab Camera AI, theo dõi `capture_id`) |
| 17 | Tải ảnh chẩn đoán AI 6 lớp từ máy tính / Camera & Thư viện điện thoại | Có (chọn file máy tính) | Có (Camera trực tiếp + Thư viện ảnh) |
| 18 | Phân tích đa phương thức 6 lớp (`no_leaf` guard) & duyệt trạng thái log | Có | Có (xem điểm 6 lớp, ảnh có token, duyệt) |
| 19 | Xem lịch sử cảm biến & thống kê Min / Trung bình / Max | Có (biểu đồ chuỗi thời gian) | Có (Tab Vườn — 24 mốc đo gần nhất) |
| 20 | Quản lý Khuyến nghị AI (Áp dụng) & Thông báo (Đánh dấu đã đọc) | Có | Có (Tab Cảnh báo — 2 phân mục riêng) |

### 3. Thiết kế cơ sở dữ liệu quan hệ PostgreSQL (ERD 11 bảng ORM)

Cơ sở dữ liệu trên **Neon Serverless PostgreSQL** (kết nối SSL TLS, `pool_recycle=240s`) được chuẩn hóa thành **11 bảng SQLAlchemy ORM** (Hình 4 và Bảng 11). Ràng buộc khóa ngoại tổng hợp `(area_id, greenhouse_id)` trên `devices`, `actuator_states` và `camera_logs` bảo đảm ở chính tầng CSDL không bao giờ gán nhầm thiết bị hay ảnh chụp sang khu vực thuộc vườn khác.

![Biểu đồ quan hệ thực thể ERD gồm 11 bảng PostgreSQL](report_assets/fig3_erd_postgresql.png)

*Hình 4. Biểu đồ quan hệ thực thể (ERD) gồm 11 bảng SQLAlchemy ORM trên Neon PostgreSQL.*

**Bảng 11. Mô tả chi tiết 11 bảng dữ liệu ORM trong cơ sở dữ liệu PostgreSQL**

| STT | Tên bảng | Khóa chính (PK) | Khóa ngoại chính (FK) | Vai trò và các trường nghiệp vụ nổi bật |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `users` | `user_id` | — | Lưu tài khoản người dùng (`email`, `password_hash` PBKDF2-SHA256, `full_name`, `role`, `is_active`, `fcm_token`). |
| 2 | `crops` | `crop_stage_id` | — | Ngưỡng nông học chuẩn Cây ớt và Cây xà lách (`min/max_temp`, `min/max_humidity`, `fungal_humidity_threshold`, `min_soil_moisture`). |
| 3 | `greenhouses` | `greenhouse_id` | `user_id`, `crop_stage_id` | Thông tin khu vườn ngoài trời (`name`, `area_sqm`, `location`, `environment_type="OUTDOOR"`). |
| 4 | `greenhouse_areas` | `area_id` | `greenhouse_id`, `crop_stage_id` | Từng luống canh tác trong vườn, hỗ trợ ghi đè ngưỡng tùy chỉnh (`custom_min/max_temp`, `custom_fungal_humidity_threshold`). |
| 5 | `devices` | `device_id` | `(area_id, greenhouse_id)` | Quản lý node cảm biến, relay và camera (`device_type`, `hardware_model`, `is_online`, `status`, `deleted_at` xóa mềm). |
| 6 | `sensor_logs` | `log_id` | `device_id` | Chuỗi thời gian đo cảm biến (`timestamp` UTC, `temperature`, `humidity`, `soil_moisture`, `light_level`). |
| 7 | `actuator_states` | `actuator_id` | `(area_id, greenhouse_id)`, `device_id` | Trạng thái bơm: tách biệt lệnh mong muốn (`is_on`) với phản hồi thật của board (`reported_on`, `reported_at`), `control_mode` và `auto_rules` (JSON). |
| 8 | `actuator_logs` | `log_id` | `actuator_id`, `user_id` | Nhật ký từng lệnh bật/tắt bơm (`action`, `trigger_source`, `ack_status`, `acknowledged_at`, `duration_seconds`, `reason`). |
| 9 | `camera_logs` | `log_id` | `device_id`, `(area_id, greenhouse_id)`, `sensor_log_id` | Lưu ảnh (`image_url`), kết quả 6 lớp (`cnn_diagnosis`, `cnn_scores`), kết quả đa phương thức (`ai_diagnosis`, `multimodal_reason`, `recommended_action`) và trạng thái duyệt (`NEW`/`REVIEWED`/`RESOLVED`). |
| 10 | `recommendations` | `rec_id` | `device_id`, `area_id`, `camera_log_id` | Khuyến nghị chăm sóc/phòng bệnh (`source_type`, `condition_diagnosis`, `action_note`, `status`: `PENDING`/`APPLIED`). |
| 11 | `notifications` | `notification_id` | `user_id`, `greenhouse_id`, `area_id`, `device_id`, `recommendation_id`, `camera_log_id` | Thông báo cảnh báo theo mức (`INFO`, `WARNING`, `CRITICAL`) và trạng thái đọc (`UNREAD`, `READ`, `read_at`). |

### 4. Thiết kế Backend FastAPI, điều khiển bơm 2 pha (Thuật toán 2) và triển khai Cloud HTTPS

Backend FastAPI chạy đúng **1 tiến trình worker (`--workers 1`)** với `ENABLE_MQTT_WORKER=true` để `HardwareRuntime` duy trì duy nhất một kết nối MQTT subscriber và một Watchdog 2 giây/lần. Toàn bộ logic kiểm soát an toàn tưới 2 pha được đặc tả bởi **Thuật toán 2**:

```text
Công thức điều chỉnh thời lượng tưới cơ sở theo dự báo Open-Meteo:
  T_run ← base_run_seconds
  Nếu 04:00 ≤ giờ_địa_phương < 10:00 và T_max_hôm_nay ≥ hot_day_c (35°C):
      T_run ← round(T_run × morning_multiplier)            [mặc định 1,0..1,5]
  Nếu giờ_địa_phương ≥ 16:00 và rain_exposed == true và P_mưa_ngày_mai ≥ 70% và mưa_mm ≥ 5 mm:
      T_run ← round(T_run × rainy_evening_multiplier)      [mặc định 0,25..1,0]
  T_run ← clamp(T_run, 1, min(max_run_seconds, 120))

GIẢI THUẬT 2: Two-Phase Safe Irrigation & 2-Second Watchdog (actuator_service.py)
1. Tiền kiểm tra gói cảm biến (sensor_validation):
   Loại bỏ gói nếu thiếu trường, giá trị NaN/ngoài dải vật lý, lệch tương lai > 5s, cũ > 120s,
   sai thứ tự thời gian, nhảy số đột biến hoặc cảm biến kẹt liên tiếp.
2. Đánh giá điều kiện bật tưới AUTO:
   a) Kiểm tra hardware_verified == true, locked == false, cảm biến và bơm thuộc cùng khu vực.
   b) Kiểm tra chưa vi phạm cooldown_seconds và tổng thời gian đã chạy 24h + T_run ≤ max_daily_seconds.
   c) Trễ vòng (Hysteresis): chỉ bật khi Soil% < start_below_pct; dừng khi Soil% ≥ stop_at_pct.
3. Phát lệnh 2 pha (KHÔNG coi PUBACK của Broker là bơm đang chạy):
   a) Sinh command_id = UUID4, issued_at = now, expires_at = now + 10s, gửi MQTT pump/cmd.
   b) Chỉ khi gửi Broker thành công mới ghi actuator_states.is_on ← true và actuator_logs(PENDING).
   c) Giao diện hiển thị PENDING cho đến khi nhận MQTT pump/feedback khớp command_id từ ESP32-S3
      → cập nhật reported_on, acknowledged_at và chuyển sang RUNNING / STOPPED.
4. Vòng lặp Watchdog độc lập mỗi 2 giây (HardwareRuntime):
   Với mọi bơm đang có is_on == true hoặc reported_on == true: nếu quá hạn scheduled_stop_at
   hoặc dữ liệu cảm biến quá cũ > 120s → tự động gửi lệnh TURN_OFF và lặp lại đến khi có ACK tắt.
```

## D. Phân tích xử lý dữ liệu trước khi huấn luyện

### 1. Thông tin về dữ liệu ảnh 6 lớp và dữ liệu tưới tiêu đã sử dụng

Hệ thống sử dụng hai nhóm dữ liệu độc lập phục vụ hai bài toán AI:
- **Bộ dữ liệu ảnh bệnh lá 6 lớp (1.000 ảnh gốc):** Gồm 500 ảnh lá ớt thuộc 5 lớp (`healthy`, `leaf curl`, `leaf spot`, `whitefly`, `yellowish`) và 500 ảnh nền không chứa lá cây (`no_leaf`). Các ảnh có độ phân giải và tỷ lệ khung hình không đồng nhất, lưu dưới định dạng JPEG/PNG, nên cần chuẩn hóa về cùng kích thước không gian RGB trước khi đưa vào mạng nơ-ron.
- **Ba bộ dữ liệu nghiên cứu AI tưới tiêu:** (a) Dữ liệu mô phỏng dự án gồm 1.200 dòng chuỗi thời gian (loại cây, giai đoạn, giá thể, diện tích, độ ẩm đất, nhiệt độ, độ ẩm không khí, ánh sáng lux, lượng nước và độ ẩm đất sau 30 phút); (b) Dữ liệu đo thực tế cây xà lách Mendeley v2 gồm 145 dòng đo trên 2 cây trong 6 ngày (1 cây tưới bình thường, 1 cây ngừng tưới); (c) Dữ liệu đối chứng phụ SIO gồm 2.000 dòng của 8 loại cây trồng (chỉ giữ các đặc trưng khí hậu và độ ẩm đất tương ứng cảm biến vật lý).

### 2. Nguồn thu thập và tổng hợp dữ liệu

Tập 5 lớp lá ớt lấy từ bộ dữ liệu học thuật `chili_plant_disease` (`api/data/chili_plant_disease`); tập 500 ảnh âm tính `no_leaf` được lấy mẫu ngẫu nhiên có kiểm soát từ lớp `Background_without_leaves` của bộ dữ liệu công khai **PlantVillage** [10]. Dữ liệu xà lách đo thực tế được tải có kiểm tra mã băm checksum từ kho mở **Mendeley Data v2** (DOI `10.17632/294zk6k5wf.2`, giấy phép CC BY 4.0) [11]; nguồn đối chứng phụ SIO chỉ lưu kịch bản tải và báo cáo cục bộ, không đưa CSV không rõ giấy phép lên Git.

## E. Tiền xử lý dữ liệu

### 1. Kiểm định chất lượng và khử rò rỉ dữ liệu ảnh (Thuật toán 3)

Để tránh lỗi rò rỉ dữ liệu nghiêm trọng (cùng một ảnh gốc hoặc ảnh biến đổi nhẹ lọt vào cả tập Train và Test làm tăng ảo độ chính xác), toàn bộ 1.000 ảnh gốc được kiểm định hoàn toàn tự động bằng `api/scripts/prepare_vision_dataset.py` **trước khi chia tập** theo **Thuật toán 3** (Bảng 12).

```text
GIẢI THUẬT 3: Leak-Free Dataset Audit (SHA-256 + DCT Perceptual Hash)
1. Giải mã từng ảnh về mảng RGB 3 kênh; loại bỏ nếu tệp lỗi không đọc được.
2. Tính đồng thời hai mã băm:
   - Mã băm chính xác trên mảng pixel: h_exact = SHA256(pixels)
   - Mã băm nhận thức 64-bit: h_dct = DCT_pHash(ảnh_xám_32×32)
3. Gom cụm các ảnh có cùng h_exact hoặc khoảng cách Hamming d_H(h_dct(i), h_dct(j)) ≤ 4.
4. Xử lý từng cụm:
   - Nếu cụm chứa ≥ 2 nhãn bệnh khác nhau → CÁCH LY toàn bộ cụm (loại 10 nhóm mâu thuẫn nhãn).
   - Nếu cụm có cùng 1 nhãn → giữ duy nhất 1 ảnh đại diện (gộp 24 nhóm trùng lặp).
5. Ghi nhận mã sha256 tệp, pixel_sha256 và group_id vào manifest.json; hàm validate_manifest()
   xác minh 0 mã trùng giữa train–val, train–test và val–test trước khi bắt đầu huấn luyện.
```

**Bảng 12. Kết quả kiểm định và làm sạch chất lượng bộ dữ liệu ảnh 6 lớp (`manifest.json`)**

| Tiêu chí kiểm định | Số lượng ghi nhận | Cách xử lý |
| :--- | :---: | :--- |
| Tổng ảnh gốc đầu vào | 1.000 ảnh | Kiểm tra toàn bộ (500 ảnh lá ớt + 500 ảnh `no_leaf`) |
| Nhóm mâu thuẫn nhãn (ảnh giống/gần giống, khác nhãn) | 10 nhóm | Cách ly và loại bỏ hoàn toàn để tránh nhiễu nhãn |
| Nhóm ảnh trùng lặp / gần trùng (`d_H ≤ 4`) cùng nhãn | 24 nhóm | Gộp nhóm, chỉ giữ duy nhất 1 ảnh đại diện |
| **Tổng ảnh sạch độc lập sau kiểm định** | **957 ảnh (95,7%)** | **0% rò rỉ giữa Train / Validation / Test** |

### 2. Chia tập dữ liệu phân tầng 70/15/15 và chia theo trục thời gian

- **Bộ dữ liệu ảnh 6 lớp:** 957 ảnh độc lập được chia phân tầng theo từng lớp tỷ lệ **70% Train / 15% Validation / 15% Test** với `seed = 42` (Bảng 13). Tập Validation dùng duy nhất cho dừng sớm và chọn checkpoint; tập Test (146 ảnh) giữ kín và chỉ đánh giá đúng một lần duy nhất ở cuối quá trình.
- **Dữ liệu tưới tiêu:** Chia nghiêm ngặt theo trục thời gian (`840/180/180` cho bộ mô phỏng; `198/40/44` cho bộ xà lách Mendeley sau khi tạo biến trễ và loại chồng ranh giới nhãn tương lai; `1.400/300/300` phân tầng cho bộ SIO không có timestamp).

**Bảng 13. Phân chia tập dữ liệu 957 ảnh độc lập 6 lớp (`seed = 42`, 0% rò rỉ)**

| STT | Lớp nhãn | Ý nghĩa tiếng Việt | Train (70%) | Validation (15%) | Test (15%) | Tổng cộng |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | `healthy` | Lá ớt khỏe mạnh | 69 | 15 | 15 | 99 |
| 2 | `leaf curl` | Xoăn lá | 60 | 13 | 14 | 87 |
| 3 | `leaf spot` | Nấm đốm lá | 70 | 15 | 15 | 100 |
| 4 | `whitefly` | Bọ phấn trắng | 67 | 15 | 15 | 97 |
| 5 | `yellowish` | Vàng lá | 51 | 11 | 12 | 74 |
| 6 | `no_leaf` | Ảnh nền không có lá cây | 350 | 75 | 75 | 500 |
| | **Tổng cộng** | **6 lớp (5 lớp có lá + 1 lớp âm tính)** | **667** | **144** | **146** | **957** |

### 3. Tiền xử lý ảnh và tạo đặc trưng trễ thời gian

- **Với ảnh lá:** Giải mã ảnh RGB 3 kênh, thay đổi kích thước với khử răng cưa (`antialias=True` khi huấn luyện và PIL Bicubic khi suy luận TFLite) về `224×224×3` (Model 1) hoặc `160×160×3` (Model 2). Bước chuẩn hóa giá trị điểm ảnh (`Rescaling(1/127.5, offset=-1)` về `[-1, 1]` cho MobileNetV2; `Rescaling(1/255)` về `[0, 1]` cho Small CNN) được tích hợp trực tiếp làm lớp đầu tiên trong đồ thị mô hình để tránh lệch tiền xử lý khi triển khai.
- **Với dữ liệu chuỗi thời gian tưới:** Tạo đặc trưng trễ độ ẩm 1 giờ trước (`lag_1h`) và mã hóa chu kỳ thời gian trong ngày bằng `sin(2π × giờ ÷ 24)` và `cos(2π × giờ ÷ 24)`; mọi bộ mã hóa phân loại chỉ `fit` duy nhất trên tập Train.

### 4. Tăng cường dữ liệu (Data Augmentation) và cân bằng trọng số lớp

Do tập ảnh 5 lớp lá ớt có số lượng nhỏ (51–70 ảnh/lớp) và chênh lệch tỷ lệ so với 350 ảnh `no_leaf`, nhóm áp dụng đồng thời **khối tăng cường dữ liệu trực tuyến (`train_augmentation`)** chỉ bật trên tập Train (tắt hoàn toàn trên Validation và Test) cùng **trọng số lớp nghịch đảo tần suất** `w_c = N_train ÷ (6 × N_c)` (Bảng 14).

**Bảng 14. Các phép tăng cường dữ liệu và cân bằng lớp trong `train_leaf_models.py`**

| Kỹ thuật | Tham số thực tế | Mục đích |
| :--- | :--- | :--- |
| `RandomFlip("horizontal")` | Lật ngang ngẫu nhiên | Mô phỏng hướng lá nghiêng trái/phải tự nhiên ngoài vườn |
| `RandomRotation(0.08)` | Xoay ngẫu nhiên ±8% (~±28,8°) | Tăng khả năng bất biến góc đặt camera ESP32-CAM và tay cầm điện thoại |
| `RandomZoom(0.10)` | Phóng to/thu nhỏ ±10% | Mô phỏng thay đổi khoảng cách từ ống kính tới tán lá |
| `class_weight` | `w_c = 667 ÷ (6 × N_c)` (ví dụ `yellowish`: 2,18; `no_leaf`: 0,32) | Cân bằng đóng góp hàm mất mát giữa lớp lá ít mẫu và lớp `no_leaf` nhiều mẫu |

### 5. Nạp dữ liệu tối ưu và chuyển đổi triển khai nhẹ TFLite

Khi huấn luyện trên Google Colab GPU T4 (`docs/colab/PBL4_Train_6Class_Vision.ipynb`), pipeline `tf.data.Dataset` sử dụng `shuffle(seed=42)`, `map(num_parallel_calls=2)` và `prefetch(1)`. Riêng Giai đoạn 1 của MobileNetV2 trích xuất và lưu đệm đặc trưng 1.280 chiều trên 3 góc nhìn của tập Train (1 bản gốc + 2 góc nhìn tăng cường ngẫu nhiên) giúp rút ngắn đáng kể thời gian hội tụ đầu phân loại. Sau khi chốt mô hình tốt nhất, tệp `.keras` được loại bỏ trạng thái optimizer và chuyển sang **TFLite (`plant_disease_model.tflite`, 8,51 MB)** để nạp qua `ai-edge-litert` với dung lượng RAM chỉ khoảng 40 MB.

## F. Huấn luyện mô hình

### 1. Giới thiệu và lý do lựa chọn mô hình

- **Chọn MobileNetV2 (Model 1 — chính):** Với 51–70 ảnh train cho mỗi lớp bệnh lá ớt, các mạng học sâu cỡ lớn như ResNet50 hay huấn luyện CNN từ đầu dễ quá khớp hoặc không đủ dữ liệu để học bộ lọc trích xuất đặc trưng bề mặt lá. MobileNetV2 tiền huấn luyện trên ImageNet mang lại sự cân bằng tối ưu giữa độ chính xác cao, số tham số gọn nhẹ (~2,26 triệu tham số backbone) và khả năng chuyển đổi TFLite 8,51 MB chạy mượt trên Cloud Free 512 MB RAM.
- **Chọn Small CNN (Model 2 — đối chứng):** Huấn luyện hoàn toàn từ đầu trên đúng cùng `manifest.json` để làm mốc đối chứng thực nghiệm, chứng minh rõ hiệu quả của Học chuyển giao.
- **Chọn CatBoost & Random Forest (đối chứng tưới tiêu):** Hai thuật toán hàng đầu cho dữ liệu cảm biến dạng bảng, được đối chiếu chặt chẽ với đường cơ sở `Persistence` (`ŷ_t = y_{t−1}`).

### 2. Kiến trúc chi tiết Model 1 (MobileNetV2) và Model 2 (Small CNN)

Cấu hình tầng lớp chính xác theo mã nguồn `api/scripts/train_leaf_models.py` được tổng hợp tại Bảng 15 và Bảng 16. Toàn bộ quá trình huấn luyện kiểm định thực hiện ngày 18/12/2026 trên **Google Colab GPU NVIDIA T4**, TensorFlow `2.21.0`, cố định `seed = 42` và hàm mất mát `sparse_categorical_crossentropy`.

**Bảng 15. Kiến trúc chi tiết Model 1 — `chili_presence_mobilenetv2_v2` (MobileNetV2)**

| Thành phần / Lớp | Cấu hình chính xác | Kích thước đầu ra | Chức năng |
| :--- | :--- | :---: | :--- |
| Input (`rgb_0_255`) | Ảnh RGB 3 kênh dải `[0, 255]` | `224×224×3` | Tiếp nhận ảnh đã resize chuẩn |
| `train_augmentation` | Flip ngang + Xoay ±8% + Zoom ±10% | `224×224×3` | Tăng cường dữ liệu (chỉ bật khi Train) |
| `Rescaling` | `1 / 127.5`, `offset = -1` | `224×224×3` | Chuẩn hóa điểm ảnh về đoạn `[-1, 1]` |
| Backbone MobileNetV2 | Pretrained ImageNet (`include_top=False`) | `7×7×1280` | Trích xuất đặc trưng phân cấp tán lá |
| `GlobalAveragePooling2D` | Trung bình không gian toàn cục | `1280` | Nén bản đồ đặc trưng thành vector 1.280 chiều |
| `Dropout` | `rate = 0,3` | `1280` | Giảm quá khớp cho đầu phân loại mới |
| `Dense` (`chili_six_classes`) | 6 nơ-ron, kích hoạt `softmax` | `6` | Xuất phân bố xác suất 6 lớp (5 lớp lá + `no_leaf`) |

**Bảng 16. Kiến trúc chi tiết Model 2 — `chili_presence_cnn_v2` (Small CNN đối chứng)**

| Thành phần / Lớp | Cấu hình chính xác | Kích thước đầu ra | Chức năng |
| :--- | :--- | :---: | :--- |
| Input (`rgb_0_255`) | Ảnh RGB 3 kênh dải `[0, 255]` | `160×160×3` | Tiếp nhận ảnh đã resize chuẩn |
| `train_augmentation` + `Rescaling` | Tăng cường khi Train + chia `255.0` | `160×160×3` | Chuẩn hóa điểm ảnh về đoạn `[0, 1]` |
| Khối tích chập 1 | `Conv2D(32, 3×3, same, ReLU) + MaxPool(2×2)` | `80×80×32` | Học đặc trưng cạnh và màu cơ bản |
| Khối tích chập 2 | `Conv2D(64, 3×3, same, ReLU) + MaxPool(2×2)` | `40×40×64` | Học kết cấu đốm và viền lá |
| Khối tích chập 3 | `Conv2D(128, 3×3, same, ReLU) + MaxPool(2×2)` | `20×20×128` | Học đặc trưng triệu chứng mức cao hơn |
| `GlobalAveragePooling2D` + `Dense` | GAP → `Dense(128, ReLU)` → `Dropout(0,35)` | `128` | Tổng hợp đặc trưng và điều chuẩn |
| `Dense` (`chili_six_classes`) | 6 nơ-ron, kích hoạt `softmax` | `6` | Xuất xác suất 6 lớp đối chứng |

### 3. Chiến lược huấn luyện hai giai đoạn và tinh chỉnh mô hình

Model 1 áp dụng chiến lược huấn luyện 2 giai đoạn có cơ chế tự động kiểm soát quá khớp (Bảng 17). Lý do giữ cố định các lớp `BatchNormalization` trong Giai đoạn 2 là để không làm lệch thống kê trung bình/phương sai đã học trên ImageNet khi batch size nhỏ (`batch_size = 8`). Thực nghiệm ngày 18/12/2026 ghi nhận Giai đoạn 2 không giảm thêm `val_loss` so với `head_checkpoint.keras`, nên kịch bản tự động chọn checkpoint Giai đoạn 1 (`head`) để xuất sang `.keras` và `.tflite` (sai lệch cực đại giữa hai định dạng `≤ 0,000002`, mã kiểm toàn vẹn `SHA-256`).

**Bảng 17. Tham số huấn luyện hai giai đoạn của MobileNetV2 và mô hình đối chứng Small CNN**

| Tham số huấn luyện | MobileNetV2 — Giai đoạn 1 (Warm-up Head) | MobileNetV2 — Giai đoạn 2 (Fine-tuning) | Small CNN (Train từ đầu) |
| :--- | :--- | :--- | :--- |
| Phần trọng số cập nhật | Chỉ `new_classifier` (backbone đóng băng) | 30 lớp cuối backbone (giữ `BatchNorm` đóng băng) | Toàn bộ mạng |
| Optimizer & Learning rate | `Adam`, `lr = 1e-3` | `Adam`, `lr = 1e-5` | `Adam`, `lr = 1e-3` |
| Lịch giảm lr & Dừng sớm | `ReduceLROnPlateau(×0,5, p=3)`, `EarlyStopping(p=6)` | `ReduceLROnPlateau(×0,5, p=3)`, `EarlyStopping(p=4)` | `ReduceLROnPlateau(×0,5, p=3)`, `EarlyStopping(p=6)` |
| Số epoch tối đa / Batch size | 40 epochs / batch 32 (trên feature cache 3 views) | 12 epochs / batch 8 | 35 epochs / batch 8 |
| Quyết định chọn cuối | **Được tự động chọn (`val_loss` tốt nhất)** | Không cải thiện `val_loss` → tự hoàn nguyên GĐ 1 | Lưu làm mô hình đối chứng |

### 4. Quy trình huấn luyện đối chứng mô hình tưới tiêu (Thuật toán 5)

```text
Công thức độ đo đánh giá hồi quy độ ẩm đất:
  MAE  = (1 / n) × Σ_{i=1..n} |y_i − ŷ_i|
  RMSE = √( (1 / n) × Σ_{i=1..n} (y_i − ŷ_i)² )
  R²   = 1 − [ Σ_{i=1..n} (y_i − ŷ_i)² ÷ Σ_{i=1..n} (y_i − ȳ)² ]
  Baseline Persistence: ŷ_t = y_{t−1}  (giữ nguyên giá trị độ ẩm đất hiện tại)

GIẢI THUẬT 5: Time-Aware Irrigation ML Benchmarking
1. Tạo đặc trưng trễ lag_1h và mã hóa chu kỳ sin/cos giờ trong ngày; chỉ fit bộ mã hóa trên tập Train.
2. Chia tập nghiêm ngặt theo trục thời gian, loại bỏ mọi mẫu có nhãn tương lai chồng qua ranh giới.
3. Huấn luyện song song CatBoost (Oblivious Trees + Ordered Boosting + Early Stopping theo Validation)
   và Random Forest (Bagging) trên đúng cùng tập chia Train/Validation/Test.
4. Đối chiếu MAE, RMSE, R² với đường cơ sở Persistence trên tập Test độc lập:
   Chỉ cho phép triển khai điều khiển bơm khi vượt qua Persistence trên dữ liệu đo vườn thực tế dài ngày.
```

---

# III. THỰC NGHIỆM VÀ KẾT QUẢ

## A. Kết quả phần cứng

### 1. Kết quả lắp ráp thiết bị

Hệ thống phần cứng biên được lắp ráp theo đúng sơ đồ nguyên lý mục II.A gồm bo mạch chính **ESP32-S3-DevKitC-1 (N16R8)** tích hợp cảm biến nhiệt độ – độ ẩm không khí **DHT22** (`GPIO 5`), cảm biến độ ẩm đất điện dung **V2.0.0** (`GPIO 6`, ADC1), module **Relay 1 kênh 5V cách ly Opto** (`GPIO 4`, cấu hình Active-HIGH `RELAY_ACTIVE_LOW = false`) đóng cắt nguồn độc lập cho máy bơm mini DC, và module **ESP32-CAM (OV2640)** độc lập hướng về tán lá. Nguồn máy bơm được tách riêng khỏi nguồn logic 5V USB của vi điều khiển nhằm loại bỏ hoàn toàn hiện tượng sụt áp gây khởi động lại mạch khi động cơ đóng cắt.

### 2. Kết quả kiểm thử phần cứng, hiệu chuẩn và bảo vệ an toàn

Quá trình đo kiểm trực tiếp trên bo mạch ESP32-S3 kết nối cổng nối tiếp (`COM7`, tốc độ `115200 baud`) xác nhận:
- **Hiệu chuẩn cảm biến chính xác:** Giá trị ADC 12-bit của cảm biến độ ẩm đất V2.0.0 đo ngoài không khí khô ổn định quanh `3200` (ánh xạ `0%`) và khi nhúng ướt ổn định quanh `1350` (ánh xạ `100%`); kết quả đo thực tế trên bàn thử nghiệm ghi nhận đồng thời các thông số ổn định (`Nhiệt độ: 25,0°C | Ẩm KK: 60,0% | Ẩm đất: 4,0% | Bơm: OFF`).
- **Xác minh Relay Active-HIGH & bảo vệ 5 lớp:** Khi gạt jumper Relay sang mức H và đặt `GPIO 4 = LOW` mặc định khi khởi động, bơm hoàn toàn không bị tự kích ngoài ý muốn; cơ chế chống chạy khô sau 15 giây (nếu độ ẩm đất tăng `< 3,0%`) và trần bơm cứng 120 giây hoạt động độc lập theo đồng hồ `millis()` không chặn lệnh dừng khẩn cấp.

## B. Kết quả xây dựng Web Dashboard và Ứng dụng Mobile Android

### 1. Giao diện xác thực (Đăng nhập và Đăng ký tài khoản)

Cả Web Dashboard Desktop (`http://localhost:8000` hoặc `https://pbl4-greenhouse-api.onrender.com`) và ứng dụng Android `PBL4 SmartGarden` đều cung cấp đầy đủ hai màn hình **Đăng nhập** và **Đăng ký tài khoản mới** (`POST /api/auth/register`, `POST /api/auth/login`), cấp phát phiên xác thực JWT Bearer và kiểm tra phân quyền chủ sở hữu khu vườn trên mọi yêu cầu API.

### 2. Giao diện Tổng quan môi trường và Dự báo thời tiết Open-Meteo

Màn hình Tổng quan tách biệt rõ ràng giữa **Môi trường tại vườn** (4 ô số đo trực tiếp từ cảm biến: Nhiệt độ °C, Độ ẩm không khí %, Độ ẩm đất %, Cường độ sáng nếu có, kèm mốc cập nhật và cảnh báo khi chưa có dữ liệu) với **Dự báo thời tiết ngoài trời 2 ngày** lấy từ Open-Meteo theo tọa độ khu vườn (Hình 5).

![Giao diện Web Dashboard Desktop của hệ thống PBL4 SmartGarden](reports/2026-11-23-irrigation/desktop.jpg)

*Hình 5. Giao diện Web Dashboard Desktop thực tế hiển thị chỉ số môi trường tại vườn, độ ẩm đất và bảng điều khiển máy bơm.*

### 3. Giao diện Điều khiển máy bơm 2 pha và Cấu hình tưới tự động

Giao diện điều khiển máy bơm (có trên cả Web và tab **Máy bơm** của App Android) cho phép chuyển chế độ `Thủ công (MANUAL)` / `Tự động (AUTO)`, thiết lập ngưỡng bật/dừng độ ẩm đất (`start_below_pct` / `stop_at_pct`), thời lượng tối đa và khóa an toàn `hardware_verified`. Trạng thái hiển thị phân biệt minh bạch giữa *Chưa rõ trạng thái*, *Chờ xác nhận (PENDING)*, *Đang bơm (RUNNING)* và *Đã dừng (STOPPED)* dựa trên bản tin ACK thật từ ESP32-S3, kèm đồng hồ dự kiến tự ngắt theo giờ UTC+7 và thống kê phiên tưới 7 ngày.

### 4. Giao diện Camera AI 6 lớp và Phân tích Đa phương thức

Trên Web (tab **Camera AI**) và App Mobile (tab **Camera AI**), người dùng có thể: (a) gửi lệnh chụp ảnh từ xa tới **ESP32-CAM** theo mã phiên `capture_id` (hoặc nhập địa chỉ luồng xem trước LAN `:81/stream` trên Web); (b) chụp trực tiếp bằng camera điện thoại hoặc chọn ảnh từ thư viện (`expo-image-picker` trên App, chọn tệp trên Web) để gửi tới `POST /api/camera/diagnose`; (c) xem kết quả phân loại 6 lớp, nhãn cảnh báo `no_leaf`, đoạn giải thích hợp nhất đa phương thức với cảm biến thời tiết, ảnh chụp có xác thực Bearer Token và bấm nút duyệt trạng thái (`Đã xem` / `Đã xử lý`).

### 5. Giao diện Quản lý Khu vườn, Lịch sử cảm biến, Khuyến nghị và Thông báo

- **Quản lý Khu vườn & Thiết bị:** Hỗ trợ tạo/sửa/xóa khu vườn, chia nhiều luống trồng riêng biệt (`Luống Cây ớt`, `Luống Cây xà lách`) với ngưỡng chuẩn nông học hoặc ngưỡng tùy chỉnh (nhiệt độ, độ ẩm khí, ngưỡng nấm `≥ 85%`) và quản lý trạng thái thiết bị IoT liên kết.
- **Lịch sử cảm biến:** Trên Web hiển thị biểu đồ chuỗi thời gian chi tiết; trên App Mobile (tab **Vườn**) hiển thị bảng thống kê Min / Trung bình / Max cùng 24 mốc đo gần nhất (`GET /api/sensors/{id}?limit=24`).
- **Khuyến nghị & Thông báo:** Tab **Cảnh báo** (App) và mục **Khuyến nghị / Thông báo** (Web) liệt kê toàn bộ gợi ý chăm sóc/phòng bệnh kèm nút **Áp dụng** (`PUT /api/recommendations/{id}/apply`) và nút **Đã đọc** (`PATCH /api/notifications/{id}/read`).

### 6. Kết quả đóng gói và cài đặt App Android PBL4 SmartGarden

Ứng dụng di động React Native / Expo đã vượt qua kiểm tra `expo lint`, `tsc --noEmit` và 11/11 unit test, được biên dịch hoàn chỉnh bằng Gradle Release thành tệp cài đặt **`PBL4-SmartGarden-demo.apk` (35,3 MB)**, cài đặt thành công (`Performing Streamed Install: Success`) và vận hành ổn định 5 tab (`Vườn`, `Máy bơm`, `Camera AI`, `Cảnh báo`, `Kết nối`) trên điện thoại thật **OPPO A77s (`CPH2473`)** kết nối trực tiếp tới Cloud HTTPS Render Singapore.

## C. Kết quả mô hình AI trả về

### 1. Kết quả đánh giá trên tập Validation và Test (6 lớp)

Hai mô hình **MobileNetV2 (224×224)** và **Small CNN (160×160)** được đánh giá công bằng trên đúng cùng tập Validation (144 ảnh) và tập Test độc lập (146 ảnh). Kết quả tổng hợp và đối chiếu F1-score từng lớp được trình bày tại Bảng 18 và Hình 6.

**Bảng 18. Kết quả đối chứng độ chính xác và F1-score 6 lớp giữa Small CNN và MobileNetV2 (18/12/2026)**

| Mô hình | Tập đánh giá | Accuracy (6 lớp) | Macro-F1 (6 lớp) | Balanced Acc (`has_leaf` vs `no_leaf`) | Disease Acc (71 ảnh có lá) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Small CNN (160×160, train từ đầu) | Validation (144) | 70,14% | 47,01% | 95,04% | 40,58% |
| **Small CNN (160×160, train từ đầu)** | **Test (146)** | **70,55%** | **47,00%** | **93,81%** | **45,07%** |
| MobileNetV2 (224×224, ImageNet) | Validation (144) | 92,36% | 86,59% | 100,00% | 84,06% |
| **MobileNetV2 (224×224, ImageNet)** | **Test (146)** | **86,99%** | **79,41%** | **97,30%** | **77,46%** |

Chi tiết F1-score của từng lớp trên 146 ảnh Test độc lập:
- `healthy` (15 ảnh): Small CNN đạt **59,09%** — MobileNetV2 đạt **72,73%** (+13,64%).
- `leaf curl` (14 ảnh): Small CNN đạt **11,11%** — MobileNetV2 đạt **72,00%** (+60,89%).
- `leaf spot` (15 ảnh): Small CNN đạt **11,11%** — MobileNetV2 đạt **83,87%** (+72,76%).
- `whitefly` (15 ảnh): Small CNN đạt **40,00%** — MobileNetV2 đạt **83,87%** (+43,87%).
- `yellowish` (12 ảnh): Small CNN đạt **66,67%** — MobileNetV2 đạt **66,67%** (tương đương).
- `no_leaf` (75 ảnh): Small CNN đạt **94,04%** — MobileNetV2 đạt **97,30%** (+3,26%).

![Biểu đồ đối chứng F1-score 6 lớp và chỉ số tổng hợp Small CNN vs MobileNetV2](report_assets/fig5_vision_comparison.png)

*Hình 6. Biểu đồ đối chứng F1-score từng lớp và các chỉ số tổng hợp giữa Small CNN và MobileNetV2 trên 146 ảnh Test độc lập.*

### 2. Phân tích ma trận nhầm lẫn

Hai ma trận nhầm lẫn trên tập Test độc lập của Model 1 (MobileNetV2) và Model 2 (Small CNN) được trình bày tại Hình 7 và Hình 8.

![Ma trận nhầm lẫn MobileNetV2 6 lớp trên tập Test](reports/2026-12-18-vision-6class/mobilenetv2_confusion_matrix_test.png)

*Hình 7. Ma trận nhầm lẫn (Confusion Matrix) của mô hình MobileNetV2 (224×224) trên 146 ảnh Test độc lập.*

![Ma trận nhầm lẫn Small CNN 6 lớp trên tập Test](reports/2026-12-18-vision-6class/cnn_confusion_matrix_test.png)

*Hình 8. Ma trận nhầm lẫn (Confusion Matrix) của mô hình Small CNN (160×160) trên 146 ảnh Test độc lập.*

- **Nhận xét từ ma trận nhầm lẫn:** Model 2 (Small CNN học từ đầu) chỉ học được đặc trưng nền `no_leaf` và màu vàng rõ rệt (`yellowish`), gần như mất khả năng phân biệt các triệu chứng có cấu trúc tinh vi (`leaf curl` và `leaf spot` đều chỉ đạt F1 **11,11%**). Ngược lại, **Model 1 (MobileNetV2)** nhờ trọng số tiền huấn luyện ImageNet nâng Macro-F1 thêm **+32,41 điểm phần trăm** (từ 47,00% lên **79,41%**) và tăng độ chính xác trên riêng 71 ảnh có lá từ 45,07% lên **77,46%**. Các lỗi nhầm còn lại chủ yếu tập trung ở lớp `yellowish` (F1 **66,67%**) do biểu hiện vàng lá có sự giao thoa thị giác với ánh sáng mạnh hoặc giai đoạn sớm của đốm lá và xoăn lá.

### 3. Kết quả nhận diện ảnh không có lá (`no_leaf`) và kiểm chứng TFLite trên Cloud

- **Hiệu quả chặn báo giả `no_leaf`:** Trên tập Test độc lập, MobileNetV2 phân biệt chính xác **72/75 ảnh nền không có lá** và **70/71 ảnh có lá**, đạt **97,30% Balanced Accuracy** (F1 `no_leaf` đạt **97,30%**). Kết hợp nhánh `no_leaf` trong Thuật toán 4, hệ thống triệt tiêu hiệu quả các cảnh báo bệnh giả khi camera chụp lệch tán lá.
- **Kiểm chứng triển khai sống trên Cloud Render (`TFLite 8,51 MB`):** Sai số xác suất cực đại giữa bản `.tflite` và bản `.keras` gốc đạt `≤ 0,000002`. Thử nghiệm gửi trực tiếp ảnh thật qua HTTPS tới `POST https://pbl4-greenhouse-api.onrender.com/api/ai/disease/predict` trả về đúng nhãn `healthy` (**98,54%**) cho ảnh lá ớt khỏe và đúng `no_leaf` (**98,58%**) cho ảnh nền không có lá.

### 4. Kết quả đối chứng mô hình tưới tiêu (CatBoost vs Random Forest)

Kết quả thực nghiệm trung thực của **Thuật toán 5** trên 3 tập dữ liệu CSV được tổng hợp ở Bảng 19.

**Bảng 19. Kết quả đối chứng nghiên cứu mô hình học máy tưới tiêu (CatBoost vs Random Forest)**

| Kịch bản thực nghiệm | Mô hình / Baseline | MAE | RMSE | R² / Độ chính xác | Nhận định khoa học |
| :--- | :--- | :---: | :---: | :---: | :--- |
| A. Dự báo ẩm đất sau 30p (1.200 dòng mô phỏng dự án) | CatBoost | 0,7284 % | 0,8905 % | R² = 0,9968 | Tốt trên dữ liệu mô phỏng theo công thức, chưa chứng minh trên đất thật. |
| A. Dự báo ẩm đất sau 30p (mô phỏng) | Random Forest | 0,9553 % | 1,2048 % | R² = 0,9941 | Kém nhẹ hơn CatBoost trên cùng tập chia thời gian. |
| A. Dự báo ẩm đất sau 30p (mô phỏng) | Baseline `Persistence` | 1,8253 % | 2,2990 % | R² = 0,9784 | — |
| B. Xà lách đo thật Mendeley v2 (dự báo sau 1 giờ) | CatBoost | 20,8604 % | 29,6967 % | R² = -0,1246 | Ngoại suy kém khi độ ẩm giảm ngoài vùng train. |
| B. Xà lách đo thật Mendeley v2 | Random Forest | 20,3861 % | 28,9612 % | R² = -0,0696 | Ngoại suy kém tương tự CatBoost. |
| B. Xà lách đo thật Mendeley v2 | **Baseline `Persistence`** | **0,5909 %** | **0,9535 %** | **R² = 0,9988** | Vượt trội cả hai model vì chuỗi đo 6 ngày quá ngắn & thiếu biến khí hậu. |
| C. Đối chứng phụ SIO (2.000 dòng, có mưa 7 ngày + bức xạ) | CatBoost / Random Forest | 2,93 / 5,44 mm | — | Đúng quyết định: **94,67% / 92,67%** | CatBoost vượt trội khi đủ biến mưa & bức xạ, nhưng không chứa cây ớt/xà lách. |

Do trên bộ xà lách đo thật cả hai mô hình học máy đều có R² âm và thua đường cơ sở `Persistence`, nhóm **chủ động giữ trọng số tưới ở thư mục nghiên cứu (`api/ml_models/research/`)** và vận hành điều khiển bơm thực tế bằng **Thuật toán 2** (ngưỡng độ ẩm đất hiệu chuẩn + Open-Meteo + bảo vệ 5 lớp).

### 5. Tốc độ, tài nguyên Cloud và kết quả kiểm thử tự động (83/83 bài kiểm thử)

Trên gói miễn phí Render Singapore giới hạn **512 MB RAM**, việc thay thế TensorFlow đầy đủ (> 600 MB RAM) bằng **`ai-edge-litert` + `plant_disease_model.tflite` (8,51 MB)** giảm mức tiêu thụ bộ nhớ AI xuống khoảng **40 MB RAM**, cho phép chạy đồng thời FastAPI + Web Dashboard + MQTT Worker + AI 6 lớp ổn định với độ trễ suy luận chỉ vài trăm mili-giây sau khi máy chủ thức dậy. Kết quả kiểm thử tự động toàn hệ thống đạt **83/83 PASS** (Bảng 20).

**Bảng 20. Kết quả kiểm thử tự động (83/83 bài kiểm thử) và kiểm chứng vận hành Cloud / APK**

| Hạng mục kiểm thử | Công cụ / Kịch bản | Số ca kiểm thử | Kết quả | Nội dung trọng tâm đã xác minh |
| :--- | :--- | :---: | :---: | :--- |
| Backend API & Nghiệp vụ (`api/tests/`) | Python `unittest` + SQLite cô lập + MQTT mock | **54** | **54/54 PASS** (2,88s) | Xác thực JWT, đăng ký/đăng nhập, lọc dữ liệu cảm biến sai/lệch giờ, chống phát lại lệnh bơm, ACK 2 pha, timeout dừng bơm, cooldown, ngân sách 24h và xử lý `no_leaf` không sinh cảnh báo bệnh giả. |
| Web Dashboard Frontend (`frontend/tests/`) | Node.js test runner + kiểm tra cú pháp ES Modules | **18** | **18/18 PASS** | Render giao diện 3 kích thước (1440px, 768px, 390px không tràn ngang), luồng camera, cập nhật trạng thái bơm theo ACK, không hiển thị giả đang tưới khi chưa có ACK. |
| Ứng dụng Mobile Android (`mobile/tests/`) | Node/TSX unit tests + `expo lint` + `tsc --noEmit` | **11** | **11/11 PASS** | Kiểm tra `summarizeReadings`, `cameraImageUri`, `cameraStatusLabel`, `severityLabel`, `uploadForm` multipart và kiểm tra kiểu TypeScript. |
| Kiểm chứng Cloud Render Singapore | Truy vấn HTTPS trực tiếp (`/health`, `/`, `/api/ai/disease/predict`) | 4 kịch bản | **PASS 100%** | Xác nhận Neon `database: ok`, MQTT `mqtt_connected: true`, Web `HTTP 200`, suy luận TFLite 6 lớp trực tiếp đúng `healthy` (98,54%) và `no_leaf` (98,58%). |
| Đóng gói & Cài đặt APK trên OPPO A77s | `build-android.ps1` (Gradle Release) + `adb install -r` | 1 bản Release | **Success** | Build thành công `PBL4-SmartGarden-demo.apk` (35,3 MB), cài đặt và khởi chạy mượt 5 tab trên điện thoại OPPO A77s (`CPH2473`). |

## D. Đánh giá và nhận xét

### 1. Ưu điểm nổi bật

- **Hoàn chỉnh từ phần cứng biên đến Cloud và di động:** Vận hành đồng bộ chuỗi ESP32-S3 + ESP32-CAM ↔ MQTT + Cloud HTTPS (Render Singapore + Neon PostgreSQL 11 bảng) ↔ Web Dashboard MVC + App Android 5 tab.
- **Kỹ thuật học máy nghiêm túc, chống rò rỉ và trung thực:** Khử rò rỉ dữ liệu ảnh bằng SHA-256 + DCT hash trước khi chia tập; đối chứng công bằng Transfer Learning vs CNN từ đầu; tối ưu TFLite chạy miễn phí trong 512 MB RAM; trung thực không ép triển khai mô hình tưới ML khi chưa đủ dữ liệu vườn thật.
- **Độ an toàn điều khiển phần cứng cao:** Tách biệt lệnh gửi và ACK thật từ board, khóa `hardware_verified`, chống phát lại lệnh, trần lease 120s, Watchdog 2s và chống chạy khô 15 giây.

### 2. Hạn chế cần nhìn nhận thẳng thắn

1. **Giới hạn phạm vi tập ảnh huấn luyện:** Mô hình AI 6 lớp mới được huấn luyện và kiểm định trên ảnh **lá ớt** quy mô nhỏ (12–15 ảnh test/lớp), chưa kiểm định độc lập trên ảnh **lá xà lách**; lớp `no_leaf` lấy từ tập nền công khai PlantVillage nên có thể gặp dịch chuyển miền (*domain shift*) khi ESP32-CAM chụp nền đất/chậu ngoài vườn thực tế.
2. **Khởi động lạnh trên gói Cloud miễn phí:** Máy chủ Render Free tự ngủ sau 15 phút không truy cập, khiến yêu cầu đầu tiên sau thời gian nghỉ có độ trễ khoảng 30–50 giây (*cold start*).
3. **Chưa đo trực tiếp thể tích nước theo lít:** Hệ thống hiện quản lý tưới theo thời lượng (giây) và độ ẩm đất, chưa gắn cảm biến lưu lượng nước.
4. **Giới hạn triệu chứng thị giác:** Các nhãn `leaf spot`, `yellowish`, `leaf curl` phản ánh triệu chứng thị giác phục vụ sàng lọc sớm, chưa thay thế chẩn đoán vi sinh/nông học chuyên sâu.

---

# IV. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## A. Kết luận

Nhóm 3 đã hoàn thành và vượt các mục tiêu ban đầu của đồ án **PBL4 SmartGarden — Hệ thống Giám sát Khu vườn Ngoài trời & Chẩn đoán Bệnh Đa phương thức** (Bảng 21). Hệ thống minh chứng khả năng tích hợp bài bản giữa kỹ thuật nhúng an toàn 5 lớp, kiến trúc phần mềm MVC thống nhất, CSDL quan hệ chuẩn hóa 11 bảng trên Cloud, mô hình AI thị giác 6 lớp gọn nhẹ (TFLite 8,51 MB) và ứng dụng di động Android hoàn chỉnh.

**Bảng 21. Đối chiếu kết quả đạt được so với mục tiêu đề ra ban đầu**

| STT | Mục tiêu ban đầu | Kết quả đạt được | Mức độ hoàn thành |
| :---: | :--- | :--- | :---: |
| 1 | Xây dựng kiến trúc IoT 3 tầng ESP32-S3 + ESP32-CAM giao tiếp MQTT & HTTP/HTTPS an toàn | Hoàn thiện firmware `esp32_s3_irrigation` (hiệu chuẩn V2.0.0, chống chạy khô 15s, ACK 2 pha, TLS tùy chọn) và `esp32_cam` (HTTP/HTTPS TLS). | Đạt 100% |
| 2 | Thiết kế CSDL PostgreSQL chuẩn hóa & Backend FastAPI MVC kèm bảo vệ dừng bơm | Hoàn thiện 11 bảng ORM có khóa ngoại tổng hợp trên Neon PostgreSQL, 7 nhóm REST API, `HardwareRuntime` Watchdog 2s, 54/54 test pass. | Đạt 100% |
| 3 | Xây dựng AI nhận diện bệnh lá đa phương thức kèm xử lý ảnh không có lá | Hoàn thiện bộ dữ liệu sạch 957 ảnh 6 lớp (0% rò rỉ), MobileNetV2 đạt 86,99% Acc / 97,30% Presence Balanced Acc, chuyển TFLite 8,51 MB chạy live trên Cloud. | Đạt 100% |
| 4 | Nghiên cứu đối chứng AI tưới tiêu và tích hợp dự báo thời tiết | Đối chứng đầy đủ CatBoost vs Random Forest trên 3 tập dữ liệu CSV, tích hợp Open-Meteo API điều chỉnh thời lượng tưới an toàn. | Đạt 100% |
| 5 | Hoàn thiện giao diện Web Dashboard & mở rộng ứng dụng Mobile Android + Cloud HTTPS | Vượt mục tiêu ban đầu: hoàn thiện cả Web MVC (18/18 test), App Android 5 tab 20 chức năng cài APK trên OPPO A77s (11/11 test) và Cloud HTTPS 24/7 trên Render. | Vượt mục tiêu |

## B. Hướng phát triển

1. **Mở rộng bộ dữ liệu ảnh thực địa (Ớt & Xà lách):** Thu thập thêm ảnh lá ớt, lá xà lách và ảnh nền chậu/đất chụp trực tiếp từ ESP32-CAM dưới nhiều điều kiện ánh sáng sáng/trưa/chiều để tinh chỉnh lại mô hình MobileNetV2, khắc phục dịch chuyển miền.
2. **Bổ sung cảm biến lưu lượng nước và nguồn năng lượng mặt trời:** Tích hợp cảm biến lưu lượng YF-S201 để thống kê chính xác lượng nước tưới theo lít và bổ sung pin năng lượng mặt trời cho vườn ngoài trời độc lập điện lưới.
3. **Thu thập dữ liệu chuỗi thời gian vườn thật cho AI tưới:** Ghi nhận cặp số đo độ ẩm đất trước–sau tưới theo mẫu `api/data/irrigation/template.csv` qua nhiều tuần để xây dựng tập dữ liệu thực đủ sâu cho mô hình học máy tưới tối ưu.
4. **Thông báo đẩy FCM thời gian thực & MQTT TLS mặc định:** Kích hoạt Firebase Cloud Messaging tới trường `users.fcm_token` đã thiết kế sẵn trong CSDL và chuyển hẳn sang MQTT Broker TLS cổng 8883 cho môi trường vận hành dài hạn.

---

# V. TÀI LIỆU THAM KHẢO

[1] Espressif Systems, *ESP32-S3 Series Datasheet & ESP32-S3-DevKitC-1 User Guide*, Espressif Technical Documentation, 2024. https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/

[2] Espressif Systems & AI-Thinker, *ESP32-CAM OV2640 Camera Module Hardware & esp32-camera Driver Documentation*, GitHub/Espressif, 2024. https://github.com/espressif/esp32-camera

[3] Aosong Electronics, *Digital-output relative humidity & temperature sensor/module DHT22 (AM2302) Datasheet*, Guangzhou Aosong Electronics Co., Ltd.

[4] OASIS Standard, *MQTT Version 3.1.1 / 5.0 Specification*, OASIS Open, 2019. https://mqtt.org/mqtt-specification/

[5] S. Ramírez, *FastAPI Framework — Modern, fast web framework for building APIs with Python*, Documentation, 2025. https://fastapi.tiangolo.com/

[6] SQLAlchemy Authors, *SQLAlchemy 2.0 ORM Documentation*, 2025. https://docs.sqlalchemy.org/

[7] The PostgreSQL Global Development Group & Neon Inc., *PostgreSQL 16 Documentation & Neon Serverless Postgres Guide*, 2025. https://www.postgresql.org/docs/

[8] M. Sandler, A. Howard, M. Zhu, A. Zhmoginov, and L.-C. Chen, “MobileNetV2: Inverted Residuals and Linear Bottlenecks,” *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, pp. 4510–4520, 2018.

[9] Google AI Edge Team, *LiteRT (TensorFlow Lite) — On-device and lightweight inference runtime*, 2025. https://ai.google.dev/edge/litert

[10] D. P. Hughes and M. Salathé, “An open access repository of images on plant health to enable the development of mobile disease diagnostics (PlantVillage),” *arXiv preprint arXiv:1511.08060*, 2015.

[11] G. Fevgas, T. Lagkas, V. Argyriou, and P. Sarigiannidis, *Lettuce Soil Moisture & Image Dataset (Version 2)*, Mendeley Data, DOI: 10.17632/294zk6k5wf.2, 2023. https://data.mendeley.com/datasets/294zk6k5wf/2

[12] Open-Meteo, *Open-Source Weather Forecast API Documentation*, 2025. https://open-meteo.com/en/docs

---

# PHỤ LỤC

## Phụ lục A. Cấu trúc thư mục dự án PBL4 SmartGarden

```text
pbl4/
├── Dockerfile                         # Container production Cloud HTTPS (Python 3.12 + TFLite + Web)
├── render.yaml                        # Blueprint triển khai Render Singapore Free (512 MB RAM)
├── CHAY_WEB.bat                       # Kịch bản khởi chạy nhanh cục bộ cổng 8000
├── api/                               # Backend FastAPI theo kiến trúc MVC
│   ├── main.py                        # Điểm khởi chạy Uvicorn
│   ├── requirements-cloud.txt         # Thư viện gọn nhẹ cho Cloud (ai-edge-litert, Pillow, NumPy)
│   ├── app/
│   │   ├── main.py                    # Khởi tạo FastAPI, lifespan HardwareRuntime, /health, StaticFiles
│   │   ├── ai/disease.py              # Suy luận AI 6 lớp hỗ trợ song song Keras và TFLite (SHA-256)
│   │   ├── core/                      # database.py (pool_recycle=240s), auth.py (JWT)
│   │   ├── models/                    # 11 bảng ORM (user, garden, device, actuator, ai_alert)
│   │   ├── schemas/                   # Pydantic DTO kiểm tra đầu vào/đầu ra nghiêm ngặt
│   │   ├── controllers/               # 7 router REST API (auth, garden, device, actuator, camera, ai, alert)
│   │   └── services/                  # mqtt_service, actuator_service, camera_service, multimodal_service, weather_service...
│   ├── ml_models/
│   │   ├── plant_disease_model.tflite # Trọng số 6 lớp MobileNetV2 TFLite (8,51 MB)
│   │   ├── plant_disease_model.keras  # Trọng số 6 lớp đầy đủ (chạy cục bộ)
│   │   ├── plant_disease_model_metadata.json
│   │   └── research/                  # Trọng số nghiên cứu CatBoost / Random Forest
│   ├── scripts/                       # prepare_vision_dataset.py, train_leaf_models.py, install_vision_model.py...
│   └── tests/                         # 54 kiểm thử đơn vị & tích hợp API
├── frontend/                          # Web Dashboard Desktop theo mô hình MVC thuần ES Modules
│   ├── index.html, server.mjs         # Trang chính và proxy phát triển cục bộ
│   ├── styles/                        # base.css, workspace.css, editorial.css, auth.css
│   ├── js/{models,controllers,views}/ # Tách biệt apiClient/store, appController/router và 8 view
│   └── tests/                         # 18 kiểm thử giao diện & luồng camera/bơm
├── mobile/                            # Ứng dụng di động Android PBL4 SmartGarden (React Native / Expo)
│   ├── app.json, package.json         # Cấu hình Expo SDK 58, quyền Camera/Thư viện, build APK
│   ├── scripts/build-android.ps1      # Tự động lint, tsc, test, prebuild và Gradle assembleRelease
│   ├── src/                           # api.ts, domain.ts, storage.ts, ui.tsx, AppShell.tsx, Garden/Camera/AlertsPanel.tsx
│   ├── src/app/                       # 5 tab Expo Router (index, pump, camera, alerts, connection)
│   └── tests/                         # 11 kiểm thử đơn vị TypeScript
├── hardware/
│   ├── esp32_s3_irrigation/           # Firmware chính ESP32-S3-DevKitC-1 (DHT22 + Soil V2.0.0 + Relay + MQTT)
│   ├── esp32_cam/                     # Firmware ESP32-CAM OV2640 (MQTT trigger + HTTP/HTTPS TLS upload)
│   └── nodemcu_v2/                    # Nhánh tham khảo cho NodeMCU ESP8266
└── docs/
    ├── BAO_CAO_PBL4.md                # Toàn văn báo cáo PBL4
    ├── DEPLOY_HTTPS.md                # Hướng dẫn triển khai Cloud HTTPS
    ├── colab/PBL4_Train_6Class_Vision.ipynb
    ├── report_assets/                 # 5 sơ đồ kỹ thuật PNG độ phân giải cao
    └── reports/                       # Báo cáo thực nghiệm 2026-11-23-irrigation & 2026-12-18-vision-6class
```

## Phụ lục B. Hướng dẫn cài đặt, triển khai Cloud HTTPS và đóng gói APK Android

### 1. Chạy kiểm thử toàn bộ hệ thống trên máy cục bộ

```bash
# 1. Kiểm thử Backend API (54/54 tests)
cd api
.\venv\Scripts\python.exe -m unittest discover -s tests -v

# 2. Kiểm thử Web Frontend (18/18 tests)
cd ..\frontend
node --test tests\*.test.mjs

# 3. Kiểm thử Mobile App (11/11 tests + ESLint + TypeScript)
cd ..\mobile
npm run lint
npx tsc --noEmit
npm test
```

### 2. Triển khai Cloud HTTPS miễn phí trên Render Singapore

1. Đẩy kho mã nguồn lên GitHub (`git push origin main`).
2. Trên bảng điều khiển Render, tạo Blueprint mới trỏ tới `render.yaml` ở thư mục gốc.
3. Khai báo 4 biến môi trường bí mật (không có dấu nháy đơn bao ngoài): `DATABASE_URL` (chuỗi kết nối Neon PostgreSQL SSL), `AUTH_TOKEN_SECRET`, `ADMIN_API_TOKEN`, `DEVICE_INGEST_TOKEN`.
4. Xác minh hoạt động bằng endpoint: `GET https://pbl4-greenhouse-api.onrender.com/health?check_database=true&check_hardware=true`.

### 3. Biên dịch và cài đặt tệp APK Android lên điện thoại thật

```bash
cd mobile
# Cấu hình EXPO_PUBLIC_API_URL=https://pbl4-greenhouse-api.onrender.com trong mobile/.env.local
powershell -ExecutionPolicy Bypass -File .\scripts\build-android.ps1
# Cài đặt trực tiếp qua USB Debugging
adb install -r .\artifacts\PBL4-SmartGarden-demo.apk
```

## Phụ lục C. Đặc tả chi tiết các nhóm REST API Backend

**Bảng 22. Danh sách đầy đủ các nhóm REST API của Backend FastAPI (`api/app/controllers/`)**

| Nhóm API | Phương thức & Đường dẫn | Xác thực | Chức năng chính |
| :--- | :--- | :---: | :--- |
| Hệ thống | `GET /health` | Công khai | Kiểm tra trạng thái sống API, kết nối CSDL Neon (`check_database=true`) và MQTT Worker (`check_hardware=true`). |
| Xác thực | `POST /api/auth/register` | Công khai | Đăng ký tài khoản người dùng mới và trả về JWT access token. |
| Xác thực | `POST /api/auth/login` | Công khai | Đăng nhập bằng email/mật khẩu và cấp phát JWT token. |
| Xác thực | `GET /api/auth/me`, `PATCH /api/auth/me` | JWT | Xem và cập nhật thông tin tài khoản hiện tại. |
| Khu vườn | `GET /api/crops` | JWT | Lấy danh mục chuẩn ngưỡng sinh học cho Cây ớt và Cây xà lách. |
| Khu vườn | `GET / POST / PUT / PATCH / DELETE /api/greenhouses[/{id}]` | JWT | Quản lý danh sách và thông tin chi tiết khu vườn ngoài trời. |
| Khu canh tác | `GET / POST / PUT / PATCH / DELETE /api/greenhouses/{id}/areas[/{area_id}]` | JWT | Quản lý luống/khu canh tác và tùy chỉnh ngưỡng nhiệt độ, độ ẩm, nấm riêng. |
| Thiết bị | `GET / POST / DELETE / PATCH /api/devices[/{device_id}/status]` | JWT | Đăng ký, xóa mềm và đổi trạng thái hoạt động của thiết bị IoT. |
| Cảm biến | `GET /api/sensors/{device_id}`, `GET /api/sensors/{device_id}/latest` | JWT | Truy vấn lịch sử chuỗi đo (hỗ trợ `limit=24`) và bản ghi mới nhất. |
| Máy bơm | `GET / PUT / PATCH /api/greenhouses/{id}/actuators[/{type}]` | JWT | Đọc trạng thái bơm (kèm ACK từ board), gửi lệnh bật/tắt MANUAL hoặc lưu ngưỡng AUTO. |
| Máy bơm | `POST /api/greenhouses/pump-feedback` | Device Token | Ghi nhận phản hồi ACK thực thi relay từ phần cứng qua HTTP dự phòng. |
| Camera AI | `POST /api/camera/diagnose` | JWT / Device Token | Tiếp nhận ảnh JPEG/PNG từ ESP32-CAM, Web hoặc App Mobile; chạy AI 6 lớp + Multimodal Fusion và lưu `camera_logs`. |
| Camera AI | `POST /api/camera/capture-trigger` | JWT | Phát lệnh MQTT chụp ảnh từ xa tới ESP32-CAM và trả về `capture_id` để theo dõi. |
| Camera AI | `GET /api/camera/logs[/{log_id}]`, `PATCH /api/camera/logs/{log_id}/status` | JWT | Xem lịch sử ảnh chẩn đoán và cập nhật trạng thái duyệt (`REVIEWED`/`RESOLVED`). |
| Camera AI | `GET /api/camera/logs/{log_id}/image` | JWT | Phục vụ tệp ảnh đã chụp có kiểm soát quyền sở hữu theo Bearer token. |
| AI trực tiếp | `POST /api/ai/disease/predict` | Công khai | Phân loại nhanh 1 ảnh JPEG/PNG qua mô hình 6 lớp không lưu vào CSDL. |
| Cảnh báo | `GET /api/recommendations`, `PUT /api/recommendations/{id}/apply` | JWT | Xem danh sách khuyến nghị chăm sóc/phòng bệnh và đánh dấu đã áp dụng. |
| Cảnh báo | `GET /api/notifications`, `PATCH /api/notifications/{id}/read` | JWT | Xem thông báo cảnh báo theo mức độ và đánh dấu đã đọc. |

## Phụ lục D. Mã nguồn tiêu biểu Phần cứng (ESP32-S3 & ESP32-CAM)

### 1. Hiệu chuẩn độ ẩm đất 12-bit, xử lý lệnh bơm chống phát lại và chống chạy khô (`hardware/esp32_s3_irrigation/src/main.cpp`)

```cpp
int readAdcAverage(int pin, int samples = 10) {
  long sum = 0;
  for (int i = 0; i < samples; ++i) { sum += analogRead(pin); delay(2); }
  return static_cast<int>(sum / samples);
}

float readSoilMoisturePercent(int* rawOut = nullptr) {
  int raw = readAdcAverage(SOIL_PIN, 10);
  if (rawOut) *rawOut = raw;
  if (raw <= 10 || raw >= 4090) return NAN;
  long pct = map(raw, SOIL_DRY_RAW, SOIL_WET_RAW, 0, 100);
  return roundf(constrain(static_cast<float>(pct), 0.0f, 100.0f) * 10.0f) / 10.0f;
}

void onCommand(char* topic, byte* payload, unsigned int length) {
  if (length > 1000) return;
  StaticJsonDocument<1024> msg;
  if (deserializeJson(msg, payload, length)) return;
  if (String(msg["device_id"] | "") != DEVICE_ID ||
      String(msg["greenhouse_id"] | "") != GREENHOUSE_ID ||
      String(msg["command_token"] | "") != DEVICE_TOKEN ||
      String(msg["actuator_type"] | "") != "PUMP" || !msg["is_on"].is<bool>()) return;
  String id = msg["command_id"] | "";
  if (id.length() == 0 || id.length() > 50) return;
  if (id == lastCommandId) { publishFeedback(); return; }
  for (const auto& seen : recentCommands) { if (seen == id) return; }
  long nowEpoch = time(nullptr);
  long issued = msg["issued_at"] | 0L, expires = msg["expires_at"] | 0L;
  if (nowEpoch < 1700000000L || issued > nowEpoch + 5L || expires < nowEpoch ||
      expires - issued > 10L || expires < issued) return;
  bool requested = msg["is_on"]; int seconds = msg["run_seconds"] | 0;
  if (requested && (!HARDWARE_VERIFIED || pumpOn || seconds < 1 || seconds > MAX_PUMP_SECONDS)) return;
  lastCommandId = id; recentCommands[commandCursor++ % 8] = id;
  if (requested) {
    unsigned long nowMs = millis();
    pumpOn = true; pumpStartMs = nowMs;
    pumpDeadlineMs = nowMs + static_cast<unsigned long>(seconds) * 1000UL;
    lastDryCheckMs = nowMs; soilAtDryCheck = readSoilMoisturePercent();
    writeRelayPin(true);
  } else { stopRelay("remote TURN_OFF"); }
  feedbackPending = true; publishFeedback();
}
```

### 2. Chụp ảnh OV2640 và tải lên qua HTTP/HTTPS TLS trên ESP32-CAM (`hardware/esp32_cam/esp32cam_firmware.ino`)

```cpp
bool captureAndUploadImage(const String& captureId, const String& triggerType) {
  pinMode(FLASH_LED_PIN, OUTPUT); digitalWrite(FLASH_LED_PIN, HIGH); delay(80);
  camera_fb_t* fb = esp_camera_fb_get(); digitalWrite(FLASH_LED_PIN, LOW);
  if (!fb) return false;
#if SERVER_USE_TLS
  WiFiClientSecure uploadClient; uploadClient.setInsecure();
#else
  WiFiClient uploadClient;
#endif
  if (!uploadClient.connect(SERVER_IP, SERVER_PORT)) { esp_camera_fb_return(fb); return false; }
  uploadClient.setTimeout(15000);
  String boundary = "----ESP32CamBoundarySmartGarden";
  String head = "--" + boundary + "\r\nContent-Disposition: form-data; name=\"file\"; filename=\"leaf_scan.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n";
  String tail = "\r\n--" + boundary + "\r\nContent-Disposition: form-data; name=\"device_id\"\r\n\r\n" + String(DEVICE_ID) +
                "\r\n--" + boundary + "\r\nContent-Disposition: form-data; name=\"capture_id\"\r\n\r\n" + captureId +
                "\r\n--" + boundary + "\r\nContent-Disposition: form-data; name=\"trigger_type\"\r\n\r\n" + triggerType +
                "\r\n--" + boundary + "--\r\n";
  size_t totalLen = head.length() + fb->len + tail.length();
  uploadClient.print("POST /api/camera/diagnose HTTP/1.1\r\nHost: " + String(SERVER_IP) +
                     "\r\nX-Device-Token: " + String(DEVICE_TOKEN) +
                     "\r\nContent-Type: multipart/form-data; boundary=" + boundary +
                     "\r\nContent-Length: " + String(totalLen) + "\r\nConnection: close\r\n\r\n");
  uploadClient.print(head); uploadClient.write(fb->buf, fb->len); uploadClient.print(tail);
  esp_camera_fb_return(fb); return true;
}
```

## Phụ lục E. Mã nguồn tiêu biểu Backend FastAPI, AI TFLite & Multimodal Fusion

### 1. Suy luận AI 6 lớp TFLite gọn nhẹ kiểm tra mã băm SHA-256 (`api/app/ai/disease.py`)

```python
if TFLITE_PATH.is_file():
    Interpreter = _load_tflite_interpreter()  # Ưu tiên ai_edge_litert, dự phòng tf.lite
    metadata = _load_validated_metadata()
    class_names, image_size = metadata["class_names"], metadata["image_size"]
    if metadata.get("tflite_sha256") and hashlib.sha256(TFLITE_PATH.read_bytes()).hexdigest() != metadata["tflite_sha256"]:
        raise ValueError("TFLite checksum does not match metadata")
    interpreter = Interpreter(model_path=str(TFLITE_PATH))
    interpreter.allocate_tensors()
    in_shape = tuple(int(v) for v in interpreter.get_input_details()[0]["shape"][1:])
    out_dim = int(interpreter.get_output_details()[0]["shape"][-1])
    if in_shape != (image_size, image_size, 3) or out_dim != len(class_names):
        raise ValueError("TFLite tensor shape does not match metadata")
    return "tflite", threading.Lock(), interpreter, metadata
```

### 2. Hợp nhất đa phương thức xử lý chuẩn lớp `no_leaf` (`api/app/services/multimodal_service.py`)

```python
info = _lookup_disease(raw_class)
profile = info["profile"]
is_healthy, has_leaf = (profile == "healthy"), (profile != "no_leaf")
summary = summarize_env_window(env_snapshot, env_history, crop_config)
delta = 0.0
if profile == "no_leaf":
    reason = f"Mô hình nhận diện ảnh không phát hiện lá cây rõ ràng ({cnn_conf * 100:.1f}%). Bỏ qua đối chiếu thời tiết."
elif profile == "fungal" and summary["sustained_high_humidity"] and summary["low_light_detected"]:
    delta = 0.12
    reason = f"Dấu hiệu {info['label_vi']} ({cnn_conf * 100:.1f}%) kèm độ ẩm cao {cur_hum:.1f}% và ánh sáng yếu (+12%)."
final_conf = _clamp(cnn_conf + delta, 0.05, 0.99)
```

## Phụ lục F. Mã nguồn tiêu biểu Ứng dụng Mobile Android (`mobile/src/api.ts`)

### 1. Tải ảnh đa phương tiện (Multipart) an toàn tới Backend

```typescript
export async function uploadForm<T>(baseUrl: string, path: string, formData: FormData, token?: string, timeoutMs = 45000): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  const headers: Record<string, string> = { Accept: "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  try {
    const response = await fetch(`${normalizeBaseUrl(baseUrl)}${path}`, { method: "POST", headers, body: formData, signal: controller.signal });
    const payload = await parseResponseBody(response);
    if (!response.ok) throw new ApiError(extractErrorMessage(payload, response.status), response.status);
    return payload as T;
  } finally { clearTimeout(timer); }
}
```

## Phụ lục G. Cấu hình triển khai Cloud Render Singapore (`render.yaml`)

### 1. Blueprint triển khai Docker miễn phí 512 MB RAM

```yaml
services:
  - type: web
    name: pbl4-greenhouse-api
    runtime: docker
    dockerfilePath: ./Dockerfile
    region: singapore
    plan: free
    healthCheckPath: /health
    autoDeploy: true
    envVars:
      - key: PORT
        value: "10000"
      - key: DISEASE_RUNTIME
        value: "tflite"
      - key: ENABLE_MQTT_WORKER
        value: "true"
      - key: MQTT_BROKER
        value: "test.mosquitto.org"
      - key: MQTT_PORT
        value: "1883"
```
