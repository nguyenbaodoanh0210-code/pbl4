# Triển khai API & Web PBL4 qua HTTPS cố định (Cloud 24/7)

Hướng dẫn đưa backend FastAPI (`api/`) + giao diện web (`frontend/`) + bộ nhận MQTT/giám sát bơm (`HardwareRuntime`) lên Cloud có **địa chỉ `https://...` cố định**, giúp **Android (`PBL4-Greenhouse-demo.apk`), iPhone, Web và NodeMCU** kết nối ổn định trên mọi mạng Wi-Fi/4G mà **không cần bật laptop** và **không cần build lại APK khi đổi Wi-Fi**.

## 1. So sánh 3 nền tảng Cloud đã cấu hình sẵn

| Nền tảng | File cấu hình | RAM miễn phí | Chạy được AI TensorFlow (ảnh lá)? | Ngủ đông (sleep)? | Phù hợp nhất khi |
| --- | --- | --- | --- | --- | --- |
| **Hugging Face Spaces (Docker)** | `Dockerfile` | **16 GB RAM** (2 vCPU) | **Có** (`INSTALL_VISION=true`) | Sau 48 giờ không dùng | Muốn chạy **đủ cả AI nhận diện bệnh + MQTT + Web + App** miễn phí |
| **Render** | `render.yaml` + `Dockerfile` | 512 MB RAM (Singapore) | Không (dùng `INSTALL_VISION=false`, trả 503 ở route AI ảnh; cảm biến/bơm/app/web chạy bình thường) | Sau 15 phút không request | Cần link HTTPS gần VN (Singapore), chỉ cần cảm biến/bơm/app VĐK |
| **Railway** | `railway.json` + `Dockerfile` | Tùy gói (trial/Hobby) | Có nếu đặt `INSTALL_VISION=true` và RAM ≥ 2 GB | Không ngủ đông | Cần uptime 24/7 ổn định liên tục cho MQTT worker |

> [!IMPORTANT]
> **Quy tắc 1 worker duy nhất cho cả nhóm:**
> - Container luôn chạy `--workers 1` và `numInstances: 1` để không bị trùng bộ nhận MQTT và bộ tự ngắt bơm.
> - Khi đã bật `ENABLE_MQTT_WORKER=true` trên Cloud, **không chạy song song `CHAY_WEB.bat`** trên laptop cho cùng một vườn/broker.

---

## 2. Danh sách biến môi trường bắt buộc (Secret / Environment Variables)

Không bao giờ commit file `.env` thật lên GitHub. Nhập các biến sau trực tiếp trong trang quản trị của nền tảng Cloud:

| Biến | Bắt buộc | Giá trị gợi ý / ghi chú |
| --- | --- | --- |
| `DATABASE_URL` | Có | Chuỗi kết nối **Neon PostgreSQL** dạng `postgresql+psycopg2://USER:PASSWORD@HOST/neondb?sslmode=require` |
| `AUTH_TOKEN_SECRET` | Có | Chuỗi ngẫu nhiên tối thiểu 32 byte (dùng ký JWT đăng nhập) |
| `ADMIN_API_TOKEN` | Có | Chuỗi ngẫu nhiên dài khác `AUTH_TOKEN_SECRET` |
| `DEVICE_INGEST_TOKEN` | Có | Token khớp với `DEVICE_TOKEN` trong `config.h` của NodeMCU và ESP32-CAM |
| `ENABLE_MQTT_WORKER` | Có | Đặt `true` trên **duy nhất 1** server chạy thật |
| `MQTT_BROKER` | Có | Ví dụ `test.mosquitto.org` (demo) hoặc host HiveMQ Cloud/EMQX riêng |
| `MQTT_PORT` | Có | `1883` (hoặc `8883` nếu bật TLS) |
| `MQTT_TOPIC` | Có | `smart_greenhouse/24T_Nhat1/sensors` (khớp firmware) |
| `MQTT_TLS` | Tùy chọn | `true` nếu dùng broker TLS (khuyên dùng ngoài demo), mặc định `false` |
| `MQTT_USERNAME` / `MQTT_PASSWORD` | Tùy chọn | Điền nếu dùng broker riêng có xác thực |
| `DEMO_MODE` | Tùy chọn | `false` |
| `CAMERA_UPLOAD_DIR` | Tùy chọn | Đường dẫn thư mục lưu ảnh nếu gắn Persistent Disk / Volume (mặc định `/app/api/uploads/camera`) |

---

## 3. Cách triển khai nhanh theo từng nền tảng

### Cách A — Render (nhanh nhất từ GitHub, vùng Singapore)

1. Push toàn bộ mã nguồn (gồm `Dockerfile`, `.dockerignore`, `render.yaml`, `api/requirements-cloud.txt`) lên nhánh `main` trên GitHub.
2. Vào [Render Dashboard](https://dashboard.render.com/) → **New +** → **Blueprint** → chọn repo `pbl4`.
3. Render tự đọc [render.yaml](../render.yaml), tạo dịch vụ `pbl4-greenhouse-api` (region `singapore`, healthcheck `/health`).
4. Điền các biến bí mật (`DATABASE_URL`, `AUTH_TOKEN_SECRET`, `ADMIN_API_TOKEN`, `DEVICE_INGEST_TOKEN`, và `MQTT_USERNAME`/`MQTT_PASSWORD` nếu có) → bấm **Apply**.
5. Khi trạng thái là **Live**, kiểm tra:
   - `https://<ten-service>.onrender.com/health?check_database=true&check_hardware=true`
   - Kỳ vọng trả về `{"status": "ok", "database": "ok", "hardware": {"running": true, "mqtt_connected": true}}`.

> **Lưu ý Render Free:** Dịch vụ sẽ ngủ sau 15 phút không có truy cập web/API (khi ngủ thì MQTT worker cũng tạm dừng cho tới khi có request mới đánh thức). Trước buổi demo, mở lại URL `/health` để chắc chắn server đang thức.

---

### Cách B — Hugging Face Spaces (miễn phí 16 GB RAM, chạy được cả AI MobileNetV2)

1. Tạo một Space mới tại [Hugging Face Spaces](https://huggingface.co/new-space):
   - **SDK:** `Docker` (Blank template)
   - **Hardware:** `CPU basic · 2 vCPU · 16 GB` (Free)
   - **Visibility:** `Public` hoặc `Private` (lưu ý: nếu chọn `Private`, app mobile cần thêm header HF token; với demo app trực tiếp từ điện thoại nên để **Public** nhưng bảo vệ toàn bộ dữ liệu bằng tài khoản đăng nhập + `AUTH_TOKEN_SECRET` + `DEVICE_INGEST_TOKEN`).
2. Trong `Settings → Variables and secrets`:
   - Thêm các **Secrets**: `DATABASE_URL`, `AUTH_TOKEN_SECRET`, `ADMIN_API_TOKEN`, `DEVICE_INGEST_TOKEN` (và `MQTT_USERNAME`/`MQTT_PASSWORD` nếu dùng broker riêng).
   - Thêm các **Variables**:
     - `PORT=7860`
     - `ENABLE_MQTT_WORKER=true`
     - `MQTT_BROKER=test.mosquitto.org`
     - `MQTT_PORT=1883`
     - `MQTT_TOPIC=smart_greenhouse/24T_Nhat1/sensors`
     - `MQTT_TLS=false`
     - `DEMO_MODE=false`
3. Đẩy gói mã nguồn sạch (đã tự bật `INSTALL_VISION=true`, `PORT=7860`, kèm header `README.md` chuẩn HF Docker và chỉ ~11,4 MB không dính file > 10 MB) bằng đúng **1 lệnh PowerShell** từ `D:\PBL4`:
   ```powershell
   .\scripts\deploy_hf_space.ps1 -SpaceUrl https://huggingface.co/spaces/<username>/<space-name>
   ```
   *(Khi được hỏi mật khẩu: nhập Username Hugging Face và Access Token có quyền **Write** tạo tại `https://huggingface.co/settings/tokens`.)*
4. Sau khi trạng thái chuyển **Running** (~2–4 phút build Docker lần đầu), kiểm tra URL cố định:
   - `https://<username>-<space-name>.hf.space/health?check_database=true&check_hardware=true`
   - `https://<username>-<space-name>.hf.space/api/ai/disease/info` (xác nhận đã nạp đủ 6 lớp `healthy`, `leaf curl`, `leaf spot`, `whitefly`, `yellowish`, `no_leaf`).

---

### Cách C — Railway (24/7 không ngủ đông)

1. Vào [Railway](https://railway.com/) → **New Project** → **Deploy from GitHub Repo** → chọn repo `pbl4`.
2. Railway tự nhận [railway.json](../railway.json) và [Dockerfile](../Dockerfile) (`numReplicas: 1`, healthcheck `/health`).
3. Thêm đầy đủ biến môi trường ở mục 2 (tùy chọn thêm build arg `INSTALL_VISION=true` nếu gói đủ RAM ≥ 2 GB).
4. Vào **Settings → Networking → Generate Domain** để lấy tên miền `https://<project>.up.railway.app`.

---

## 4. Kết nối App Mobile (Android & iPhone) và Web vào URL HTTPS

1. **Android (`mobile/artifacts/PBL4-Greenhouse-demo.apk`)**:
   - **Không cần build lại APK.** Mở app → nhập thẳng URL `https://<domain-cloud>` vào ô **Địa chỉ máy chủ API** (không thêm `/docs` hay `/api`) → bấm **Kiểm tra kết nối** → đăng nhập tài khoản đã tạo trên web.
   - Khi muốn đặt sẵn URL HTTPS này làm mặc định cho các lần build APK/iOS sau, cập nhật `EXPO_PUBLIC_API_URL=https://<domain-cloud>` trong `mobile/.env.local` (hoặc biến môi trường EAS Build).
2. **iPhone (Expo / EAS Build)**:
   - Dùng trực tiếp `https://<domain-cloud>`, vượt qua hoàn toàn giới hạn ATS của iOS mà không cần mạng LAN `.local`.
3. **Web Dashboard**:
   - Mở trực tiếp `https://<domain-cloud>/` trên trình duyệt bất kỳ (điện thoại hoặc máy tính).

---

## 5. Lưu ý về phần cứng khi dùng Cloud HTTPS

- **ESP32-S3 cảm biến & bơm (`hardware/esp32_s3_irrigation/`)** (và NodeMCU dự phòng): giao tiếp qua **MQTT Broker**, chỉ cần Wi-Fi ra Internet là hoạt động 24/7 với Cloud API mà không cần biết IP/domain của API. Hỗ trợ cả MQTT thường (`MQTT_USE_TLS 0`, cổng `1883`) và MQTT TLS (`MQTT_USE_TLS 1`, cổng `8883` cho HiveMQ Cloud).
- **ESP32-CAM / ESP32-S3-CAM (`hardware/esp32_cam/esp32cam_firmware.ino`)**:
  - Đã hỗ trợ tải ảnh trực tiếp lên Cloud **HTTPS** bằng `WiFiClientSecure`: trong `hardware/esp32_cam/config.h`, chỉ cần đặt `SERVER_IP = "<domain-cloud>"` (không kèm `https://`), `SERVER_PORT = 443`, và `#define SERVER_USE_TLS 1`.
- **Lưu trữ ảnh upload**: filesystem container trên Render Free / HF Spaces là tạm thời (mất ảnh khi redeploy/khởi động lại). Nếu cần giữ ảnh lâu dài trên Cloud, gắn Persistent Disk (Render/Railway) và trỏ biến `CAMERA_UPLOAD_DIR` tới thư mục đĩa gắn thêm.
