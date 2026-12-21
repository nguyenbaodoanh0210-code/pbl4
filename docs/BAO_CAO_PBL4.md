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

# LỜI MỞ ĐẦU (TÓM TẮT ĐỒ ÁN)

Trong bối cảnh nông nghiệp đô thị và canh tác ngoài trời đối với các loại cây nhạy cảm với vi khí hậu như cây ớt và cây xà lách, việc giám sát môi trường, tưới tiêu thủ công và phát hiện bệnh lá bằng mắt thường thường chậm trễ, dễ gây ngập úng, cháy máy bơm do chạy khô hoặc chẩn đoán nhầm tác nhân gây bệnh. Xuất phát từ bài toán thực tiễn đó cùng yêu cầu của học phần PBL4 – Dự án các hệ thống thông minh, nhóm thực hiện đề tài **“Hệ thống Giám sát Khu vườn Ngoài trời & Chẩn đoán Bệnh Đa phương thức (PBL4 SmartGarden)”** nhằm kết hợp đồng bộ Internet vạn vật (IoT), Điện toán đám mây và Trí tuệ nhân tạo (AI). Hệ thống sử dụng vi điều khiển ESP32-S3-DevKitC-1 (tích hợp cảm biến DHT22, cảm biến độ ẩm đất điện dung V2.0.0 đã hiệu chuẩn 12-bit, relay kích bơm nước kèm bảo vệ chống chạy khô 15 giây và giới hạn thời gian bơm cứng) giao tiếp hai chiều qua MQTT, kết hợp module ESP32-CAM (OV2640) thu thập ảnh tán lá gửi qua HTTP/HTTPS. Nền tảng phần mềm được tổ chức theo kiến trúc MVC gồm Backend FastAPI triển khai Cloud HTTPS miễn phí trên Render Singapore, cơ sở dữ liệu Neon Serverless PostgreSQL gồm 11 bảng ORM, mô hình AI thị giác 6 lớp MobileNetV2 (đạt 86,99% Accuracy và 97,30% cân bằng nhận diện có/không có lá trên tập kiểm định độc lập, tối ưu sang TFLite 8,51 MB) hợp nhất đa phương thức với dữ liệu môi trường, cùng giao diện Web Dashboard trên máy tính và ứng dụng di động Android PBL4 SmartGarden. Kết quả kiểm thử tự động đạt 83/83 bài kiểm thử thành công và hệ thống vận hành ổn định trên môi trường Cloud thực tế.

---

# BẢNG PHÂN CÔNG NHIỆM VỤ

**Bảng 1. Phân công nhiệm vụ và tự đánh giá của các thành viên Nhóm 3**

| Sinh viên thực hiện | Các nhiệm vụ đảm nhận | Tự đánh giá (Đã hoàn thành / Chưa hoàn thành / Không triển khai) |
| :--- | :--- | :--- |
| Nguyễn Bảo Doanh (102240299) | Thu thập, kiểm định chống rò rỉ dữ liệu ảnh 6 lớp và dữ liệu tưới; huấn luyện, đối chứng mô hình Small CNN, MobileNetV2 (Colab GPU), chuyển đổi TFLite 8,51 MB; nghiên cứu đối chứng CatBoost/Random Forest; xây dựng tầng suy luận `api/app/ai/` và hợp nhất đa phương thức `multimodal_service.py`. | Đã hoàn thành |
| Nguyễn Trọng Hân (102240306) | Thiết kế, lắp ráp và hiệu chuẩn phần cứng mạch ESP32-S3-DevKitC-1 (DHT22, cảm biến ẩm đất V2.0.0, Relay bơm nước) và ESP32-CAM (OV2640); lập trình firmware `hardware/esp32_s3_irrigation/` và `hardware/esp32_cam/`; cấu hình MQTT, bảo vệ chống chạy khô và kiểm thử ngoài trời. | Đã hoàn thành |
| Nguyễn Anh Hoa (102240307) | Thiết kế cơ sở dữ liệu PostgreSQL (11 bảng ORM, ràng buộc khóa ngoại tổng hợp, migration), xây dựng Backend FastAPI MVC, tiến trình MQTT Worker (`HardwareRuntime`), cơ chế xác nhận ACK hai chiều và Watchdog dừng bơm 2 giây; triển khai Cloud HTTPS (Docker/Render/Neon) và kiểm thử `api/tests/` (54/54 pass). | Đã hoàn thành |
| Nguyễn Trần Thảo Nhi (102240328) | Thiết kế và lập trình Web Dashboard Desktop MVC (`frontend/`, proxy `server.mjs`, kiểm thử 18/18 pass); phát triển và đóng gói ứng dụng Android `PBL4 SmartGarden` (React Native/Expo 5 tab, 20 tính năng, kiểm thử 11/11 pass, cài đặt APK thực tế); tổng hợp số liệu và hoàn thiện báo cáo PBL4. | Đã hoàn thành |

---

# DANH MỤC HÌNH VẼ, BẢNG BIỂU VÀ TỪ VIẾT TẮT

## Danh mục hình vẽ

- **Hình 1.** Kiến trúc tổng thể 3 tầng và triển khai Cloud HTTPS của hệ thống PBL4 SmartGarden.
- **Hình 2.** Sơ đồ đấu nối nguyên lý phần cứng ESP32-S3-DevKitC-1, ESP32-CAM và 5 lớp bảo vệ phần cứng.
- **Hình 3.** Biểu đồ quan hệ thực thể (ERD) gồm 11 bảng SQLAlchemy ORM trên Neon PostgreSQL.
- **Hình 4.** Quy trình suy luận AI đa phương thức 6 lớp (kèm bộ lọc `no_leaf`) và luồng điều khiển tưới an toàn 2 pha.
- **Hình 5.** Giao diện Web Dashboard Desktop thực tế của hệ thống PBL4 SmartGarden.
- **Hình 6.** Biểu đồ đối chứng F1-score 6 lớp và các chỉ số tổng hợp giữa Small CNN (160×160) và MobileNetV2 (224×224) trên tập Test độc lập (146 ảnh).
- **Hình 7.** Ma trận nhầm lẫn (Confusion Matrix) của mô hình MobileNetV2 6 lớp trên tập Test độc lập.
- **Hình 8.** Ma trận nhầm lẫn (Confusion Matrix) của mô hình Small CNN 6 lớp trên tập Test độc lập.

## Danh mục bảng biểu

- **Bảng 1.** Phân công nhiệm vụ và tự đánh giá của các thành viên Nhóm 3.
- **Bảng 2.** So sánh các nhóm giải pháp giám sát cây trồng và chẩn đoán bệnh hiện có với đề tài PBL4 SmartGarden.
- **Bảng 3.** Đặc tả dữ liệu đầu vào (Input) và đầu ra (Output) của toàn hệ thống.
- **Bảng 4.** Quy ước các topic MQTT và endpoint HTTP/HTTPS giao tiếp với thiết bị biên.
- **Bảng 5.** Danh sách linh kiện, thông số kỹ thuật đầu vào/đầu ra và nguyên tắc hoạt động.
- **Bảng 6.** Bảng kê chi phí linh kiện dự kiến của đồ án.
- **Bảng 7.** Bảng ánh xạ chân kết nối phần cứng trên ESP32-S3-DevKitC-1 và ESP32-CAM.
- **Bảng 8.** Tổng hợp công nghệ, thư viện và công cụ triển khai hệ thống.
- **Bảng 9.** Mô tả chi tiết 11 bảng dữ liệu ORM trong cơ sở dữ liệu PostgreSQL.
- **Bảng 10.** Phân tách các module nghiệp vụ Backend và Frontend theo mô hình MVC.
- **Bảng 11.** Bảng đối chiếu 20 nhóm chức năng giữa Web Dashboard Desktop và App Mobile Android.
- **Bảng 12.** Nguồn gốc và phân chia tập dữ liệu 957 ảnh độc lập sau kiểm định chống rò rỉ.
- **Bảng 13.** Điều kiện thực nghiệm, cấu hình phần cứng và tham số vận hành hệ thống.
- **Bảng 14.** Kết quả đối chứng độ chính xác và F1-score 6 lớp giữa Small CNN và MobileNetV2 trên tập Test độc lập.
- **Bảng 15.** Kết quả đối chứng nghiên cứu mô hình học máy tưới tiêu (CatBoost vs Random Forest).
- **Bảng 16.** Kết quả kiểm thử tự động (83/83 test) và kiểm chứng vận hành Cloud/APK thực tế.
- **Bảng 17.** Đối chiếu kết quả đạt được so với mục tiêu đề ra ban đầu.
- **Bảng 18.** Đặc tả danh sách đầy đủ các nhóm REST API Backend FastAPI (Phụ lục C).

## Danh mục từ viết tắt

| Từ viết tắt | Tiếng Anh đầy đủ | Nghĩa tiếng Việt |
| :--- | :--- | :--- |
| ACK | Acknowledgment | Bản tin xác nhận thực thi từ phần cứng |
| ADC | Analog-to-Digital Converter | Bộ chuyển đổi tín hiệu tương tự sang số |
| AI | Artificial Intelligence | Trí tuệ nhân tạo |
| API | Application Programming Interface | Giao diện lập trình ứng dụng |
| APK | Android Package Kit | Tệp gói cài đặt ứng dụng Android |
| CNN | Convolutional Neural Network | Mạng nơ-ron tích chập |
| CSDL | Cơ sở dữ liệu (Database) | Hệ thống lưu trữ dữ liệu có cấu trúc |
| ERD | Entity Relationship Diagram | Biểu đồ quan hệ thực thể |
| GPIO | General-Purpose Input/Output | Chân vào/ra đa năng của vi điều khiển |
| HTTPS | Hypertext Transfer Protocol Secure | Giao thức truyền tải siêu văn bản bảo mật TLS |
| IoT | Internet of Things | Internet vạn vật |
| JWT | JSON Web Token | Chuỗi mã hóa xác thực phiên đăng nhập |
| MAE / RMSE | Mean Absolute Error / Root Mean Squared Error | Sai số tuyệt đối trung bình / Căn bậc hai sai số bình phương trung bình |
| MQTT | Message Queuing Telemetry Transport | Giao thức truyền tin nhẹ theo mô hình Publish/Subscribe |
| MVC | Model – View – Controller | Kiến trúc phần mềm tách biệt dữ liệu, giao diện và điều khiển |
| NTP | Network Time Protocol | Giao thức đồng bộ thời gian qua mạng |
| ORM | Object-Relational Mapping | Ánh xạ đối tượng sang bảng cơ sở dữ liệu quan hệ |
| REST | Representational State Transfer | Kiến trúc thiết kế dịch vụ web chuẩn HTTP |
| TFLite | TensorFlow Lite / LiteRT | Định dạng thực thi mô hình học sâu gọn nhẹ trên biên và đám mây |

---

# 1. GIỚI THIỆU

## 1.1. Đặt vấn đề và bối cảnh thực tiễn

Trong canh tác quy mô hộ gia đình, vườn sân thượng và vườn thực nghiệm ngoài trời tại Việt Nam, các loại cây trồng phổ biến như **cây ớt (Capsicum annuum)** và **cây xà lách (Lactuca sativa)** chịu tác động trực tiếp từ biến động thời tiết nhiệt đới (nắng gắt, độ ẩm không khí tăng đột biến trước và sau mưa, đất khô nhanh hoặc úng cục bộ). Thực tế vận hành thủ công hiện nay bộc lộ hai nhóm hạn chế lớn. Thứ nhất, việc theo dõi môi trường và đóng mở máy bơm bằng cảm tính có độ trễ cao: nếu quên tắt bơm sẽ gây ngập úng, thối rễ hoặc làm bơm chạy khô khi cạn nguồn nước dẫn đến hỏng động cơ; ngược lại, nếu tưới không đúng ngưỡng độ ẩm đất hoặc tưới phun vào chiều tối khi độ ẩm không khí cao sẽ tạo điều kiện bùng phát nấm bệnh. Thứ hai, việc phát hiện bệnh trên tán lá (như đốm lá, xoăn lá, vàng lá hay bọ phấn trắng) chỉ dựa vào quan sát bằng mắt thường dễ bỏ sót giai đoạn sớm và khó phân biệt giữa tổn thương do nấm bệnh với hiện tượng sinh lý do nắng nóng hay úng nước.

Xuất phát từ bài toán đó, việc xây dựng một hệ thống thông minh tích hợp cảm biến môi trường thời gian thực, điều khiển bơm nước an toàn có xác nhận phần cứng, thu thập ảnh tán lá tự động và suy luận bệnh cây bằng AI đa phương thức, đồng thời cho phép người dùng giám sát mọi lúc mọi nơi qua trình duyệt web và ứng dụng điện thoại di động là hướng giải quyết thiết thực và giàu tính ứng dụng.

## 1.2. Khảo sát hiện trạng các sản phẩm và giải pháp tương tự

Qua khảo sát các giải pháp trong nước và quốc tế đang được triển khai cho canh tác thông minh, nhóm phân chia hiện trạng thành ba nhóm chính và đối chiếu trực tiếp với hệ thống đề xuất ở Bảng 2:

1. **Nhóm giải pháp IoT tưới cây thuần cảm biến (ESP8266/ESP32 kết hợp Blynk, ThingSpeak hoặc Firebase):** Các mô hình này đo được nhiệt độ, độ ẩm không khí, độ ẩm đất và bật/tắt relay từ xa. Tuy nhiên, đa số mới dừng ở mức ngưỡng cứng đơn giản, ít cơ chế xác nhận phản hồi thật (ACK) từ phần cứng sau khi gửi lệnh, không kiểm tra chạy khô động cơ và hoàn toàn thiếu khả năng quan sát tán lá hay chẩn đoán bệnh cây.
2. **Nhóm ứng dụng nhận diện bệnh cây thuần ảnh (Plantix, các mô hình CNN huấn luyện trên PlantVillage [10]):** Người dùng chụp ảnh lá cây bằng điện thoại để mô hình phân loại bệnh. Hạn chế cốt lõi là thiếu bối cảnh vi khí hậu tại vườn (nhiệt độ, độ ẩm kéo dài, ánh sáng) nên dễ sinh cảnh báo giả khi thời tiết khô thoáng, không tích hợp tự động chụp định kỳ bằng camera biên, không xử lý tốt tình huống ảnh không có lá (`no_leaf`) và tách rời hoàn toàn khỏi hệ thống tưới.
3. **Nhóm nền tảng nông nghiệp chính xác thương mại (Netafim, hệ thống nhà kính công nghiệp):** Đạt độ tin cậy cao nhưng chi phí đầu tư thiết bị, cảm biến công nghiệp và phí thuê bao phần mềm rất lớn, kiến trúc đóng, khó tùy biến cho quy mô vườn thực nghiệm hay hộ gia đình.

**Bảng 2. So sánh các nhóm giải pháp hiện có với đề tài PBL4 SmartGarden**

| Tiêu chí so sánh | IoT tưới thuần cảm biến | Ứng dụng AI thuần ảnh | Nền tảng thương mại | PBL4 SmartGarden (Đề tài) |
| :--- | :--- | :--- | :--- | :--- |
| Giám sát vi khí hậu & độ ẩm đất | Có (nhiệt, ẩm KK, ẩm đất) | Không | Có (đầy đủ) | Có (DHT22 + Ẩm đất V2.0.0 hiệu chuẩn 12-bit + Dự báo Open-Meteo) |
| Điều khiển bơm & bảo vệ an toàn | Bật/tắt cơ bản, hiếm ACK | Không | Rất cao | Xác nhận ACK 2 pha, chống phát lại, lease ≤ 120s, chống chạy khô 15s |
| Thu ảnh tán lá tự động & chụp di động | Không | Chỉ chụp thủ công | Tùy chọn đắt tiền | Kết hợp ESP32-CAM (MQTT) + Camera/Thư viện điện thoại |
| Chẩn đoán bệnh đa phương thức | Không | Chỉ dựa trên ảnh đơn thuần | Hạn chế/độc quyền | MobileNetV2 6 lớp (có `no_leaf`) + đối chiếu cửa sổ cảm biến môi trường |
| Nền tảng người dùng & Cloud | App hãng thứ 3 (Blynk...) | App di động độc lập | Web/App trả phí | Web Dashboard MVC + App Android riêng + Cloud HTTPS miễn phí 24/7 |
| Chi phí & khả năng mở rộng | Thấp | Thấp | Rất cao | Thấp (~550.000 VNĐ), mã nguồn mở MVC dễ mở rộng |

## 1.3. Vấn đề cần giải quyết và ý tưởng cốt lõi

Để khắc phục những khoảng trống kỹ thuật đã phân tích ở mục 1.2, đề tài giải quyết đồng thời năm bài toán cốt lõi:

- **Bài toán 1 — Thu thập cảm biến và điều khiển bơm an toàn ở tầng biên:** Làm sao đọc chính xác dữ liệu từ DHT22 và cảm biến độ ẩm đất điện dung V2.0.0 mà không gây nghẽn mạch, đồng thời ngăn chặn tình trạng bơm chạy vô hạn khi mất kết nối mạng, bơm chạy khô khi cạn nước hoặc thực thi nhầm lệnh cũ bị broker phát lại.
- **Bài toán 2 — Tách luồng truyền ảnh nặng khỏi node cảm biến:** Ảnh JPEG từ camera có dung lượng hàng chục kilobyte, nếu dồn qua kênh MQTT chung với cảm biến sẽ gây nghẽn gói tin và trễ điều khiển bơm.
- **Bài toán 3 — Phân loại bệnh lá đáng tin cậy trên tập dữ liệu nhỏ và chống báo giả:** Tập ảnh lá ớt thực nghiệm có quy mô hạn chế và dễ rò rỉ dữ liệu nếu chứa ảnh trùng lặp giữa train/test; đồng thời khi camera chụp trúng nền đất, chậu hoặc vật thể không có lá, hệ thống không được phép gán nhãn bệnh giả.
- **Bài toán 4 — Hợp nhất ngữ cảnh môi trường (Multimodal Fusion):** Kết hợp điểm xác suất từ mạng thị giác với chuỗi số đo nhiệt độ, độ ẩm không khí tại thời điểm chụp để điều chỉnh mức độ tin cậy và đưa ra khuyến nghị canh tác phù hợp từng loại cây.
- **Bài toán 5 — Triển khai đồng bộ Cloud HTTPS + Web + Mobile với chi phí bằng 0:** Đưa mô hình học sâu 6 lớp chạy ổn định trên máy chủ miễn phí giới hạn 512 MB RAM (Render Singapore) mà vẫn phục vụ đồng thời cả Web Dashboard Desktop và ứng dụng Android từ xa qua mạng 4G/Wi-Fi.

**Ý tưởng cốt lõi:** Nhóm tách phần cứng biên thành hai node độc lập theo chức năng — node **ESP32-S3-DevKitC-1** chuyên đọc cảm biến và điều khiển bơm có bảo vệ 5 lớp qua MQTT; node **ESP32-CAM** chuyên nhận lệnh chụp và đẩy ảnh JPEG trực tiếp qua HTTP/HTTPS Multipart. Toàn bộ dữ liệu hội tụ tại **Backend FastAPI MVC** triển khai trên Cloud HTTPS cùng **Neon PostgreSQL (11 bảng)**, vận hành mô hình **MobileNetV2 6 lớp ở định dạng TFLite (8,51 MB)** để tiết kiệm bộ nhớ, từ đó cung cấp API thống nhất cho cả **Web Dashboard Desktop** và **App Android PBL4 SmartGarden**.

## 1.4. Mục tiêu, đối tượng, phạm vi và ý nghĩa đề tài

### Mục tiêu cụ thể

1. Xây dựng hoàn chỉnh hệ thống IoT 3 tầng vận hành trên mạch phần cứng thực tế ESP32-S3-DevKitC-1 (DHT22, cảm biến ẩm đất điện dung V2.0.0, relay bơm nước) và ESP32-CAM (OV2640), truyền thông ổn định qua MQTT và HTTP/HTTPS.
2. Thiết kế và vận hành CSDL quan hệ PostgreSQL gồm 11 bảng chuẩn hóa (ràng buộc khóa ngoại tổng hợp theo khu vực), Backend FastAPI theo kiến trúc MVC kèm tiến trình nền `HardwareRuntime` giám sát an toàn bơm 2 giây/lần.
3. Kiểm định làm sạch tập dữ liệu ảnh 6 lớp (`healthy`, `leaf curl`, `leaf spot`, `whitefly`, `yellowish`, `no_leaf`), huấn luyện đối chứng Small CNN và MobileNetV2, chuyển đổi sang TFLite 8,51 MB và xây dựng bộ hợp nhất đa phương thức xử lý chuẩn lớp `no_leaf`.
4. Nghiên cứu đối chứng trung thực hai thuật toán học máy tưới tiêu (CatBoost và Random Forest) trên dữ liệu mô phỏng và dữ liệu xà lách đo thực tế để xác định giới hạn triển khai khoa học.
5. Hoàn thiện hai ứng dụng đầu cuối: Web Dashboard Desktop (MVC) và App Mobile Android (`PBL4 SmartGarden`, 5 tab, 20 chức năng, đóng gói APK cài trên điện thoại thật), triển khai Cloud HTTPS và kiểm thử tự động toàn diện.

### Đối tượng và phạm vi nghiên cứu

- **Đối tượng cây trồng:** Cây ớt và cây xà lách trồng ngoài trời trong khu vườn chia luống/khu vực canh tác (`greenhouse_areas`).
- **Thông số đo lường thực tế:** Nhiệt độ không khí (°C), độ ẩm không khí (%RH), độ ẩm đất (%), cường độ ánh sáng (tùy chọn khi gắn cảm biến đã hiệu chuẩn), ảnh tán lá JPEG/PNG và dự báo thời tiết công khai theo tọa độ từ Open-Meteo [12]. **Phạm vi loại trừ có chủ đích:** Dự án đã loại bỏ hoàn toàn các cảm biến và tính năng phân bón pH, N, P, K (endpoint cũ trả mã `HTTP 410 Gone`) vì không có cảm biến đất hóa học thực tế để kiểm chứng.
- **Môi trường vận hành:** Hỗ trợ đồng thời hai chế độ — chạy cục bộ LAN (`CHAY_WEB.bat` cổng 8000 hoặc chế độ dev với `server.mjs`) và chạy Cloud HTTPS 24/7 trên Render Singapore kết hợp Neon Serverless PostgreSQL.

### Ý nghĩa khoa học và thực tiễn

- **Về mặt khoa học:** Thể hiện quy trình kỹ thuật học máy nghiêm túc: kiểm định khử rò rỉ dữ liệu ảnh bằng hàm băm pixel (SHA-256) và băm nhận thức (DCT perceptual hash) trước khi chia tập; đối chứng định lượng Transfer Learning so với CNN học từ đầu; trung thực đánh giá giới hạn của CatBoost/Random Forest trên tập dữ liệu đo thực ngắn ngày thay vì tuyên bố quá mức; áp dụng cơ chế xác nhận trạng thái phần cứng hai pha (Board ACK tách biệt Broker PUBACK).
- **Về mặt thực tiễn:** Mang lại giải pháp chi phí thấp, cài đặt nhanh trên điện thoại Android của người trồng qua kết nối Cloud HTTPS, giảm nguy cơ cháy bơm và hỗ trợ nhận diện sớm bệnh lá ngoài trời.

## 1.5. Đề xuất giải pháp tổng quan và bố cục báo cáo

Hệ thống được tổ chức thành 3 tầng rõ rệt (minh họa ở Hình 1 trong Chương 2): **Tầng 1 (Thiết bị biên IoT)** gồm ESP32-S3 và ESP32-CAM; **Tầng 2 (Cloud Backend, CSDL & AI)** gồm MQTT Broker, FastAPI MVC, HardwareRuntime, 6-Class TFLite Multimodal AI và Neon PostgreSQL; **Tầng 3 (Ứng dụng người dùng)** gồm Web Dashboard Desktop MVC và App Mobile Android.

Phần còn lại của báo cáo được trình bày theo trình tự: **Chương 2** trình bày chi tiết giải pháp phần cứng, truyền thông, CSDL, phần mềm MVC và AI đa phương thức; **Chương 3** trình bày dữ liệu, công cụ, điều kiện thực nghiệm, kết quả sản phẩm, chỉ số đánh giá định lượng và kết quả kiểm thử; **Chương 4** tổng kết đối chiếu mục tiêu và hướng phát triển; **Chương 5** liệt kê danh mục tài liệu tham khảo theo chuẩn; và **Phụ lục A–G** trình bày cấu trúc thư mục, hướng dẫn triển khai, đặc tả API và mã nguồn tiêu biểu tách biệt hoàn toàn khỏi thân báo cáo.

---

# 2. GIẢI PHÁP

Trước khi đi vào thiết kế chi tiết từng phân hệ, nhóm xác định các yêu cầu chức năng (5 nhóm: Thu thập & giám sát thời gian thực; Điều khiển bơm & bảo vệ an toàn; Thu ảnh & chẩn đoán bệnh đa phương thức 6 lớp; Quản lý vườn/khu/thiết bị/tài khoản; Khuyến nghị & cảnh báo) và yêu cầu phi chức năng (an toàn dừng bơm khi mất mạng, xác thực JWT và `device_token`, kiến trúc MVC dễ bảo trì, tối ưu bộ nhớ ≤ 512 MB RAM trên Cloud). Đặc tả dữ liệu vào/ra tổng thể được tổng hợp tại Bảng 3.

**Bảng 3. Đặc tả dữ liệu đầu vào (Input) và đầu ra (Output) của hệ thống PBL4 SmartGarden**

| Phân hệ | Dữ liệu đầu vào (Input) | Dữ liệu đầu ra (Output) |
| :--- | :--- | :--- |
| Node Cảm biến & Bơm (ESP32-S3) | Tín hiệu 1-Wire từ DHT22, điện áp ADC1 12-bit từ cảm biến ẩm đất V2.0.0, lệnh MQTT `pump/cmd` có chữ ký token và hạn thực thi. | Bản tin MQTT JSON (`temperature`, `humidity`, `soil_moisture`, `timestamp` UTC), trạng thái mức logic GPIO 4 kích relay, bản tin xác nhận `pump/feedback` (ACK). |
| Node Camera (ESP32-CAM) | Lệnh MQTT `camera/cmd` (`capture_id`, `trigger_type`) hoặc yêu cầu chụp định kỳ; ánh sáng phản xạ tán lá qua cảm biến OV2640. | Ảnh JPEG độ phân giải SVGA (800×600) gửi qua `POST /api/camera/diagnose` kèm `device_id`, `capture_id`, `device_token`. |
| Backend FastAPI & AI Engine | Chuỗi telemetry MQTT, ảnh JPEG/PNG (từ ESP32-CAM, Web hoặc App Mobile), cấu hình ngưỡng khu vườn, dữ liệu dự báo thời tiết Open-Meteo. | Bản ghi chuẩn hóa trong 11 bảng PostgreSQL, kết quả chẩn đoán 6 lớp (kèm `has_leaf`, giải thích đa phương thức, điểm từng lớp), lệnh điều khiển bơm có lease, khuyến nghị và thông báo. |
| Web Dashboard & App Android | Thao tác đăng ký/đăng nhập, chọn vườn/khu, bấm bật/tắt bơm hoặc lưu ngưỡng AUTO, bấm chụp ảnh hoặc tải ảnh từ điện thoại, duyệt log/thông báo. | Bảng thông số thời gian thực, lịch sử cảm biến 24 mốc & biểu đồ, trạng thái bơm phân biệt rõ ACK thật của board, kết quả AI 6 lớp kèm ảnh có xác thực token, danh sách khuyến nghị & cảnh báo. |

## 2.1. Giải pháp về phần cứng và truyền thông

### 2.1.1. Kiến trúc phần cứng 3 tầng và sơ đồ khối kết nối IoT

Kiến trúc tổng thể của hệ thống PBL4 SmartGarden gồm 3 tầng tách biệt được minh họa tại Hình 1. Tầng thiết bị biên gồm hai vi điều khiển hoạt động độc lập nhằm đảm bảo tính thời gian thực và tránh treo mạch: **ESP32-S3-DevKitC-1 (N16R8)** đảm nhiệm đọc cảm biến môi trường và đóng cắt relay bơm nước, trong khi **ESP32-CAM (OV2640)** chuyên trách chụp và tải ảnh lá cây. Bên cạnh nhánh phần cứng chính ESP32-S3 (kế thừa và nâng cấp từ mạch đã kiểm chứng thực tế), kho mã nguồn dự án cũng duy trì các nhánh firmware tham khảo (`hardware/nodemcu_v2/` cho NodeMCU ESP8266 và `hardware/esp32/`) nhằm phục vụ khả năng mở rộng đa phần cứng.

![Kiến trúc tổng thể 3 tầng của hệ thống PBL4 SmartGarden](report_assets/fig1_architecture.png)

*Hình 1. Kiến trúc tổng thể 3 tầng và triển khai Cloud HTTPS của hệ thống PBL4 SmartGarden.*

### 2.1.2. Giao thức truyền thông và quy ước trao đổi dữ liệu

Hệ thống phối hợp song song hai giao thức chuẩn công nghiệp để tối ưu độ trễ và băng thông:

- **Giao thức MQTT [4] (cổng 1883 hoặc TLS 8883):** Dùng cho các bản tin kích thước nhỏ, tần suất đều và yêu cầu phản hồi hai chiều giữa ESP32-S3, ESP32-CAM và tiến trình `HardwareRuntime` trên máy chủ thông qua MQTT Broker (`test.mosquitto.org` ở cấu hình demo hoặc HiveMQ Cloud khi bật TLS `MQTT_USE_TLS=1`). Mọi bản tin từ thiết bị và lệnh điều khiển từ máy chủ đều bắt buộc mang `device_token` (khớp biến môi trường `DEVICE_INGEST_TOKEN`) cùng `device_id`, `greenhouse_id` và dấu thời gian UTC đồng bộ NTP.
- **Giao thức HTTP/HTTPS REST:** Dùng cho dữ liệu nhị phân dung lượng lớn (ảnh JPEG gửi từ ESP32-CAM qua `WiFiClientSecure` khi `SERVER_USE_TLS=1` lên Render Cloud cổng 443, hoặc `WiFiClient` khi chạy LAN cổng 8000) và toàn bộ giao tiếp giữa Web Dashboard, App Mobile Android với Backend FastAPI (xác thực bằng Bearer JWT Token).

**Bảng 4. Quy ước các topic MQTT và endpoint HTTP/HTTPS giao tiếp thiết bị biên**

| Kênh / Giao thức | Topic MQTT hoặc Endpoint HTTP | Chiều truyền | Mục đích & Trường dữ liệu chính |
| :--- | :--- | :--- | :--- |
| MQTT Telemetry | `smart_greenhouse/24T_Nhat1/sensors` | ESP32-S3 → Server | Gửi `device_id`, `device_token`, `timestamp` (UTC), `temperature`, `humidity`, `soil_moisture` mỗi 15 giây. |
| MQTT Lệnh bơm | `smart_garden/{greenhouse_id}/pump/cmd` | Server → ESP32-S3 | Gửi `command_id` (UUID), `device_id`, `command_token`, `actuator_type: "PUMP"`, `is_on`, `run_seconds` (≤ 120s), `issued_at`, `expires_at` (≤ 10s). |
| MQTT Phản hồi bơm | `smart_garden/{greenhouse_id}/pump/feedback` | ESP32-S3 → Server | Xác nhận trạng thái relay thực tế (`device_id`, `device_token`, `command_id`, `is_on`) sau khi bật, tắt, hết hạn hoặc tự cắt chống chạy khô. |
| MQTT Lệnh chụp ảnh | `smart_garden/{greenhouse_id}/camera/cmd` | Server → ESP32-CAM | Kích hoạt chụp ảnh từ xa kèm `capture_id`, `device_id`, `trigger_type` (`MANUAL` / `SCHEDULED`). |
| HTTPS Multipart | `POST /api/camera/diagnose` | ESP32-CAM / Mobile / Web → Server | Tải ảnh JPEG/PNG (≤ 10 MB) kèm `device_id`, `capture_id`, `trigger_type` và `X-Device-Token` hoặc JWT Bearer để suy luận AI 6 lớp. |
| HTTPS Phản hồi dự phòng | `POST /api/greenhouses/pump-feedback` | Thiết bị → Server | Kênh HTTP dự phòng ghi nhận ACK trạng thái relay nếu không gửi qua MQTT. |

### 2.1.3. Danh sách linh kiện, thông số kỹ thuật và nguyên tắc hoạt động

Các linh kiện phần cứng chính được tuyển chọn theo tiêu chí phổ biến, bền bỉ trong môi trường vườn ngoài trời, có bộ chuyển đổi ADC1 không xung đột Wi-Fi và cách ly nguồn động cơ an toàn. Chi tiết thông số được liệt kê tại Bảng 5.

**Bảng 5. Danh sách linh kiện, thông số kỹ thuật đầu vào/đầu ra và nguyên tắc hoạt động**

| STT | Tên linh kiện | Thông số đầu vào / Nguồn | Đầu ra / Giao tiếp | Nguyên tắc hoạt động & Vai trò trong hệ thống |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Vi điều khiển ESP32-S3-DevKitC-1 (N16R8) [1] | 5V qua cổng USB (mạch ổn áp 3.3V nội bộ), 16 MB Flash, 8 MB PSRAM | Wi-Fi 2.4 GHz, GPIO 3.3V, ADC1 12-bit (0–4095) | Bộ điều khiển trung tâm đọc cảm biến DHT22, ẩm đất V2.0.0, đồng bộ NTP, giao tiếp MQTT hai chiều và đóng cắt relay kèm bảo vệ chạy khô. |
| 2 | Module ESP32-CAM AI-Thinker (OV2640) [2] | 5V DC (≥ 1A ổn định), tích hợp khe thẻ nhớ & LED Flash | Ảnh JPEG SVGA 800×600 qua Wi-Fi HTTP/HTTPS | Thu thập ảnh tán lá theo lệnh MQTT từ Web/App và đẩy lên Backend FastAPI; hoạt động độc lập tránh gây nghẽn node cảm biến. |
| 3 | Cảm biến nhiệt độ & độ ẩm DHT22 (AM2302) [3] | 3.3V – 5V DC, dòng tiêu thụ ~1.5 mA | Tín hiệu số 1-Wire (`GPIO 5`), dải -40..80°C (±0.5°C), 0..100%RH (±2%) | Đo vi khí hậu không khí tại khu vườn theo chu kỳ ≥ 2,5 giây; cung cấp đầu vào cho bộ hợp nhất AI đa phương thức đánh giá nguy cơ nấm/nóng khô. |
| 4 | Cảm biến độ ẩm đất điện dung V2.0.0 | 3.3V DC (cấp 3.3V để tránh bão hòa ADC của ESP32-S3) | Điện áp tương tự Analog (`GPIO 6`, ADC1) | Đo thay đổi điện dung môi trường đất (chống ăn mòn điện cực tốt hơn loại điện trở); độ ẩm tăng thì điện áp đầu ra giảm (hiệu chuẩn khô 3200 → 0%, ướt 1350 → 100%). |
| 5 | Module Relay 1 kênh 5V (cách ly Opto) | Điều khiển 3.3V/5V (Jumper H — Active-HIGH), nguồn cuộn hút 5V | Tiếp điểm đóng mở cơ khí COM – NO – NC (tối đa 10A) | Nhận mức logic HIGH từ `GPIO 4` (`RELAY_ACTIVE_LOW = false`) để đóng mạch cấp nguồn độc lập cho máy bơm, cách ly điện áp cảm ứng ngược khỏi vi điều khiển. |
| 6 | Máy bơm nước mini DC + ống tưới | 5V – 12V DC từ nguồn riêng độc lập | Lưu lượng tưới gốc/nhỏ giọt | Thực hiện tưới nước khi relay đóng; cấp nguồn tách riêng giúp tránh sụt áp gây reset ESP32-S3 khi động cơ khởi động. |
| 7 | Mạch nạp FTDI USB-to-TTL / Đế ESP32-CAM-MB & phụ kiện | 5V USB | UART TX/RX, dây cắm, hộp chống ẩm | Nạp chương trình cho ESP32-CAM (nối `IO0`–`GND` khi nạp) và bảo vệ bảng mạch khi vận hành ngoài trời. |

### 2.1.4. Bảng kê chi phí linh kiện tổng cộng của đồ án

Chi phí linh kiện phần cứng thực tế (mang tính tham khảo theo mặt bằng giá bán lẻ linh kiện điện tử tại Đà Nẵng/Việt Nam; nhóm đối chiếu lại hóa đơn thực mua trước khi in nộp) được tổng hợp trong Bảng 6. Toàn bộ hạ tầng Cloud (Render Free, Neon Free, MQTT Broker, Google Colab GPU miễn phí) và công cụ phát triển đều có chi phí 0 VNĐ.

**Bảng 6. Bảng kê chi phí linh kiện dự kiến của đồ án PBL4 SmartGarden**

| STT | Hạng mục linh kiện | Số lượng | Đơn giá tham khảo (VNĐ) | Thành tiền (VNĐ) |
| :--- | :--- | :---: | :---: | :---: |
| 1 | Board ESP32-S3-DevKitC-1 (N16R8) | 1 | 185.000 | 185.000 |
| 2 | Module ESP32-CAM (OV2640) kèm đế nạp ESP32-CAM-MB | 1 | 175.000 | 175.000 |
| 3 | Cảm biến nhiệt độ – độ ẩm không khí DHT22 (AM2302) | 1 | 65.000 | 65.000 |
| 4 | Cảm biến độ ẩm đất điện dung V2.0.0 | 1 | 28.000 | 28.000 |
| 5 | Module Relay 1 kênh 5V có cách ly Opto (hỗ trợ jumper H/L) | 1 | 18.000 | 18.000 |
| 6 | Máy bơm nước mini DC 5V/12V + ống silicon tưới | 1 | 45.000 | 45.000 |
| 7 | Nguồn adapter độc lập, breadboard, dây jumper, hộp bảo vệ | 1 bộ | 75.000 | 75.000 |
| 8 | Hạ tầng Cloud (Render Singapore, Neon PostgreSQL, Colab GPU) | 1 hệ thống | 0 (Gói Free) | 0 |
| | **Tổng cộng chi phí ước tính** | | | **591.000 VNĐ** |

### 2.1.5. Sơ đồ đấu nối nguyên lý và ánh xạ chân kết nối

Sơ đồ đấu nối nguyên lý giữa ESP32-S3-DevKitC-1, DHT22, cảm biến độ ẩm đất V2.0.0, module Relay cách ly Opto, máy bơm mini DC cùng node ESP32-CAM độc lập được trình bày ở Hình 2 và Bảng 7. Một chi tiết kỹ thuật quan trọng rút ra từ quá trình kiểm nghiệm phần cứng thực tế là: cảm biến độ ẩm đất phải nối vào chân thuộc bộ **ADC1 (`GPIO 6`)** thay vì ADC2 (vốn bị khóa khi bật Wi-Fi trên họ ESP32), đồng thời Jumper trên module Relay phải gạt sang mức **H (Active-HIGH)** để tương thích mức logic 3,3V của ESP32-S3 mà không bị hiện tượng tự kích dẫn ngoài ý muốn khi cấp nguồn 5V cho cuộn hút.

![Sơ đồ đấu nối nguyên lý phần cứng ESP32-S3 và ESP32-CAM](report_assets/fig2_hardware_wiring.png)

*Hình 2. Sơ đồ đấu nối nguyên lý phần cứng ESP32-S3-DevKitC-1, ESP32-CAM và 5 lớp bảo vệ phần cứng.*

**Bảng 7. Bảng ánh xạ chân kết nối phần cứng trên ESP32-S3-DevKitC-1 và ESP32-CAM**

| Thiết bị / Ngoại vi | Chân trên ngoại vi | Chân trên Vi điều khiển | Hằng số cấu hình (`config.h`) | Ghi chú kỹ thuật |
| :--- | :--- | :--- | :--- | :--- |
| Module Relay 1 kênh | IN | ESP32-S3 `GPIO 4` | `RELAY_PIN = 4`, `RELAY_ACTIVE_LOW = false` | Jumper mức H; mặc định `LOW` (tắt bơm) ngay khi boot. |
| Cảm biến DHT22 | DATA | ESP32-S3 `GPIO 5` | `DHT_PIN = 5`, `DHTTYPE = DHT22` | Nguồn 3,3V; chu kỳ đọc tối thiểu 2,5 giây. |
| Cảm biến ẩm đất V2.0.0 | AOUT | ESP32-S3 `GPIO 6` | `SOIL_PIN = 6` (`SOIL_DRY_RAW=3200`, `SOIL_WET_RAW=1350`) | Kênh ADC1 an toàn Wi-Fi; cấp 3,3V tránh bão hòa. |
| Cảm biến ánh sáng (tùy chọn) | AOUT | Chưa gắn (`-1`) | `LIGHT_PIN = -1` | Trả `NAN` và không gửi số liệu giả khi chưa gắn cảm biến hiệu chuẩn. |
| Camera OV2640 (AI-Thinker) | Bus D0–D7, XCLK, SIOD/SIOC | Chân cố định ESP32-CAM | `camera_pins.h` | Có PSRAM dùng `FRAMESIZE_SVGA` (800×600), không PSRAM dùng `VGA` (640×480). |
| LED Flash ESP32-CAM | LED tích hợp | ESP32-CAM `GPIO 4` | `FLASH_LED_PIN` | Bật hỗ trợ sáng 80 ms khi chụp rồi tắt ngay. |

### 2.1.6. Thuật toán xử lý cảm biến và cơ chế bảo vệ phần cứng 5 lớp

Toàn bộ firmware trên ESP32-S3 (`hardware/esp32_s3_irrigation/src/main.cpp`, trích dẫn tại Phụ lục D) được lập trình theo kiến trúc **không chặn (non-blocking)** bằng hàm `millis()` để không làm treo kênh nhận lệnh dừng khẩn cấp:

1. **Lọc nhiễu và hiệu chuẩn cảm biến:** Cảm biến độ ẩm đất đọc trung bình cộng 10 mẫu liên tiếp cách nhau 2 ms (`readAdcAverage(SOIL_PIN, 10)`). Nếu giá trị thô `raw ≤ 10` hoặc `raw ≥ 4090` (dấu hiệu đứt dây hoặc chập mạch), firmware trả về `NAN` và bỏ qua trường `soil_moisture` thay vì gửi số liệu sai 0% hoặc 100%. Với giá trị hợp lệ, độ ẩm đất được ánh xạ tuyến tính theo hai điểm hiệu chuẩn thực nghiệm:

   Độ ẩm đất (%) = clamp( (ADC_raw − 3200) × 100 ÷ (1350 − 3200), 0, 100 )

   Đối với DHT22, thuật toán chịu lỗi tạm thời tối đa 3 lần đọc liên tiếp (`DHT_MAX_FAIL_COUNT = 3`) trước khi đánh dấu mất tín hiệu cảm biến.
2. **Bảo vệ phần cứng 5 lớp:**
   - *Lớp 1 — Khởi động và mất mạng an toàn:* Ngay khi khởi động (`setup()`) hoặc mất kết nối Wi-Fi/MQTT trong lúc bơm đang chạy, firmware lập tức kéo `GPIO 4` về trạng thái tắt.
   - *Lớp 2 — Xác thực & chống phát lại lệnh (Replay Protection):* Chỉ chấp nhận lệnh MQTT khớp đủ 4 khóa (`device_id`, `greenhouse_id`, `command_token`, `actuator_type == "PUMP"`), có `command_id` chưa xuất hiện trong bộ đệm vòng 8 lệnh gần nhất và thời gian đồng bộ NTP nằm trong cửa sổ hợp lệ ≤ 10 giây (`expires_at − issued_at ≤ 10`). Nếu nhận trùng `command_id` đang chạy, board chỉ gửi lại ACK mà tuyệt đối không gia hạn thời gian bơm.
   - *Lớp 3 — Trần thời gian bơm cứng (Hard Lease Ceiling):* Mọi lệnh bật đều phải kèm `run_seconds` nằm trong `[1, 120]` (`MAX_PUMP_SECONDS = 120`), board tự ngắt ngay khi `millis()` vượt quá `pumpDeadlineMs`.
   - *Lớp 4 — Chống chạy khô động cơ (Dry-run Protection):* Kế thừa trực tiếp bài học mạch thực tế, sau mỗi 15 giây bơm liên tục (`DRY_RUN_CHECK_MS = 15000`), nếu độ ẩm đất tăng nhỏ hơn 3,0% (`DRY_RUN_MIN_GAIN_PCT = 3.0`), firmware tự cắt relay chống cháy bơm và lập tức phát ACK báo trạng thái tắt.
   - *Lớp 5 — Khóa xác nhận mạch thật (`HARDWARE_VERIFIED`):* Mặc định đặt `false` trong mã nguồn mẫu để ngăn kích bơm ngoài ý muốn trước khi người vận hành kiểm tra nguồn bơm độc lập và cơ chế tự ngắt.

## 2.2. Giải pháp về phần mềm

### 2.2.1. Kiến trúc phần mềm MVC và công nghệ triển khai

Phần mềm của PBL4 SmartGarden áp dụng nhất quán kiến trúc **Model – View – Controller (MVC)** ở cả máy chủ Backend lẫn giao diện Web Desktop, kết hợp cấu trúc phân lớp rõ ràng trên ứng dụng Mobile Android (React Native / Expo Router). Toàn bộ công nghệ và thư viện sử dụng được tổng hợp tại Bảng 8.

**Bảng 8. Tổng hợp công nghệ, thư viện và công cụ triển khai hệ thống**

| Thành phần | Công nghệ / Thư viện chính | Vai trò trong hệ thống |
| :--- | :--- | :--- |
| Backend API & Worker | Python 3.12, FastAPI [5], Uvicorn (1 worker), Paho-MQTT | Cung cấp REST API chuẩn hóa, phục vụ static Web Dashboard, chạy tiến trình `HardwareRuntime` lắng nghe MQTT và Watchdog dừng bơm 2 giây/lần. |
| ORM & Cơ sở dữ liệu | SQLAlchemy 2.0 [6], Pydantic v2, PostgreSQL 16 (Neon Serverless) [7] | Ánh xạ 11 bảng dữ liệu quan hệ, xác thực kiểu dữ liệu chặt chẽ, tối ưu kết nối đám mây (`pool_recycle=240s`, SSL TLS). |
| AI Thị giác 6 lớp | TensorFlow/Keras (huấn luyện Colab GPU T4), MobileNetV2 [8], `ai-edge-litert` (TFLite 8,51 MB) [9], Pillow, NumPy | Phân loại 6 lớp bệnh lá ớt kèm `no_leaf`; chạy trực tiếp trên Render Free 512 MB RAM với mức tiêu thụ bộ nhớ ~40 MB RAM. |
| AI Tưới tiêu (Nghiên cứu) | CatBoost, Scikit-learn (Random Forest), Pandas | Huấn luyện đối chứng dự báo độ ẩm đất và quyết định tưới trên dữ liệu mô phỏng và dữ liệu thực Mendeley/SIO. |
| Dự báo thời tiết | Open-Meteo Forecast API [12] | Cung cấp dự báo nhiệt độ cực đại và lượng mưa 2 ngày theo tọa độ khu vườn (timeout 4s, cache thành công 15 phút). |
| Web Dashboard Desktop | HTML5, CSS3 (4 tệp giao diện), JavaScript ES Modules [8], Node.js (`server.mjs` proxy cho dev) | Giao diện quản trị và giám sát trực quan theo mô hình MVC thuần (không phụ thuộc framework nặng). |
| Ứng dụng Mobile Android | React Native, Expo SDK 58, TypeScript, Expo Router, `expo-image-picker`, Gradle Release APK | Ứng dụng di động 5 tab (`PBL4 SmartGarden`) kết nối thẳng Cloud HTTPS, hỗ trợ chụp ảnh chẩn đoán AI 6 lớp, điều khiển bơm và nhận cảnh báo. |
| Triển khai & Kiểm thử | Docker (`Dockerfile`), Render Blueprint (`render.yaml`), Python `unittest`, Node `test`, Expo lint / `tsc` | Đóng gói đồng nhất môi trường Cloud HTTPS Singapore và tự động hóa kiểm thử hồi quy 83 kịch bản. |

### 2.2.2. Thiết kế cơ sở dữ liệu PostgreSQL (ERD và 11 bảng ORM)

Cơ sở dữ liệu trên **Neon Serverless PostgreSQL** được chuẩn hóa thành **11 bảng SQLAlchemy ORM** (định nghĩa trong `api/app/models/`), kết nối bảo mật qua SSL và thiết lập `pool_recycle=240` nhằm tránh lỗi ngắt phiên nhàn rỗi trên môi trường serverless. Điểm nổi bật trong thiết kế là việc bổ sung ràng buộc duy nhất `uq_greenhouse_areas_id_greenhouse` trên cặp `(area_id, greenhouse_id)` cùng các khóa ngoại tổng hợp (`ForeignKeyConstraint`) trên `devices`, `actuator_states` và `camera_logs`, giúp ngăn triệt để lỗi gắn nhầm thiết bị hoặc ảnh chụp sang khu vực thuộc khu vườn khác. Sơ đồ ERD được minh họa tại Hình 3 và mô tả chi tiết tại Bảng 9.

![Biểu đồ quan hệ thực thể ERD gồm 11 bảng PostgreSQL](report_assets/fig3_erd_postgresql.png)

*Hình 3. Biểu đồ quan hệ thực thể (ERD) gồm 11 bảng SQLAlchemy ORM trên Neon PostgreSQL.*

**Bảng 9. Mô tả chi tiết 11 bảng dữ liệu ORM trong cơ sở dữ liệu PostgreSQL**

| STT | Tên bảng | Khóa chính (PK) | Khóa ngoại chính (FK) | Vai trò và các trường nghiệp vụ nổi bật |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `users` | `user_id` | — | Lưu tài khoản người dùng (`email`, `password_hash` băm an toàn, `full_name`, `role`, `is_active`, `fcm_token`). |
| 2 | `crops` | `crop_stage_id` | — | Danh mục chuẩn nông học cho từng cây và giai đoạn (Cây ớt, Cây xà lách): `min/max_temp`, `min/max_humidity`, `fungal_humidity_threshold`, `min_soil_moisture`. |
| 3 | `greenhouses` | `greenhouse_id` | `user_id`, `crop_stage_id` | Thông tin khu vườn ngoài trời (`name`, `area_sqm`, `location`, `environment_type="OUTDOOR"`). |
| 4 | `greenhouse_areas` | `area_id` | `greenhouse_id`, `crop_stage_id` | Các luống/khu canh tác riêng trong vườn, hỗ trợ ngưỡng tùy chỉnh (`custom_min/max_temp`, `custom_fungal_humidity_threshold`). |
| 5 | `devices` | `device_id` | `(area_id, greenhouse_id)` | Quản lý node cảm biến, relay và camera (`device_type`, `hardware_model`, `is_online`, `status`, `deleted_at` xóa mềm). |
| 6 | `sensor_logs` | `log_id` | `device_id` | Chuỗi thời gian đo cảm biến (`timestamp` có múi giờ, `temperature`, `humidity`, `soil_moisture`, `light_level`). |
| 7 | `actuator_states` | `actuator_id` | `(area_id, greenhouse_id)`, `device_id` | Trạng thái hiện hành của máy bơm: phân biệt rõ lệnh mong muốn (`is_on`) với trạng thái xác nhận từ board (`reported_on`, `reported_at`), chế độ `control_mode` (`MANUAL`/`AUTO`) và cấu hình `auto_rules` (JSON). |
| 8 | `actuator_logs` | `log_id` | `actuator_id`, `user_id` | Nhật ký từng lệnh bật/tắt bơm (`action`, `trigger_source`, `ack_status`, `acknowledged_at`, `duration_seconds`, `reason`) phục vụ thống kê tưới theo ngày. |
| 9 | `camera_logs` | `log_id` | `device_id`, `(area_id, greenhouse_id)`, `sensor_log_id` | Lưu ảnh (`image_url`), kết quả CNN 6 lớp (`cnn_diagnosis`, `cnn_confidence`, `cnn_scores`), kết quả hợp nhất đa phương thức (`ai_diagnosis`, `confidence_score`, `multimodal_reason`, `recommended_action`), ảnh chụp môi trường lúc chụp và trạng thái duyệt (`NEW`/`REVIEWED`/`RESOLVED`). |
| 10 | `recommendations` | `rec_id` | `device_id`, `area_id`, `camera_log_id` | Khuyến nghị chăm sóc/phòng bệnh sinh ra từ AI hoặc cảm biến (`source_type`, `condition_diagnosis`, `action_note`, `status`: `PENDING`/`APPLIED`). |
| 11 | `notifications` | `notification_id` | `user_id`, `greenhouse_id`, `area_id`, `device_id`, `recommendation_id`, `camera_log_id` | Thông báo cảnh báo theo mức độ (`INFO`, `WARNING`, `CRITICAL`) và trạng thái đọc (`UNREAD`, `READ`, `read_at`). |

### 2.2.3. Thiết kế Backend FastAPI, HardwareRuntime và cơ chế an toàn dừng bơm

Backend FastAPI (`api/app/main.py`) tổ chức phân tầng chặt chẽ thành 7 nhóm controller, 12 dịch vụ nghiệp vụ và bộ suy luận AI (Bảng 10). Khi khởi động bằng `Dockerfile` hoặc `CHAY_WEB.bat`, hệ thống bắt buộc chạy đúng **1 tiến trình worker (`--workers 1`)** với `ENABLE_MQTT_WORKER=true` để `HardwareRuntime` duy trì duy nhất một kết nối MQTT subscriber và một vòng lặp Watchdog kiểm tra chu kỳ 2 giây, tránh xung đột phát lệnh trùng lặp.

**Bảng 10. Phân tách các module nghiệp vụ Backend và Frontend theo mô hình MVC**

| Tầng MVC | Backend (`api/app/`) | Web Dashboard (`frontend/js/`) | Mobile App (`mobile/src/`) |
| :--- | :--- | :--- | :--- |
| Model (Dữ liệu & Trạng thái) | `models/` (11 bảng ORM), `schemas/` (Pydantic DTO), `core/database.py`, `core/auth.py` | `models/apiClient.js`, `models/store.js`, `models/cameraWorkflow.js` | `api.ts` (HTTP + Multipart upload), `domain.ts`, `storage.ts` |
| Controller (Điều phối & API) | `controllers/` (7 router: `auth`, `garden`, `device`, `actuator`, `camera`, `ai`, `alert`) | `controllers/appController.js`, `controllers/router.js` | `AppShell.tsx`, `app/_layout.tsx`, 5 route tabs (`index`, `pump`, `camera`, `alerts`, `connection`) |
| Service / AI / View | `services/` (`mqtt_service`, `actuator_service`, `actuator_feedback`, `camera_service`, `multimodal_service`, `weather_service`, `sensor_validation`), `ai/disease.py` | `views/` (`authView`, `dashboardView`, `irrigationView`, `diagnosisView`, `historyView`, `alertsView`, `gardenView`, `components`) | `GardenPanel.tsx`, `CameraPanel.tsx`, `AlertsPanel.tsx`, `ui.tsx` |

**Cơ chế kiểm tra dữ liệu và điều khiển bơm an toàn 2 pha (Luồng B trong Hình 4):**
1. Mọi gói tin cảm biến đi qua `sensor_validation.py` để loại bỏ gói tin thiếu trường, giá trị `NaN`/ngoài dải vật lý, dấu thời gian lệch tương lai > 5 giây, quá cũ > 120 giây hoặc sai thứ tự thời gian; phát hiện nhảy số đột biến và cảm biến bị kẹt trước khi cho phép tưới tự động.
2. Trước khi phát lệnh bật bơm (`actuator_service.py`), hệ thống kiểm tra đồng thời: quyền sở hữu vườn, trạng thái xác nhận phần cứng, khóa tưới, thời gian nghỉ (cooldown), khung giờ cho phép, ngân sách tưới tối đa trong 24 giờ và điều chỉnh thời lượng theo dự báo thời tiết Open-Meteo (chỉ giảm thời lượng chiều tối khi khu vực ngoài trời nhận mưa trực tiếp và xác suất mưa ≥ 70%, lượng mưa ≥ 5 mm; không áp dụng cho nhà kính kín).
3. Việc gửi thành công lệnh lên MQTT Broker (PUBACK) **không được coi là máy bơm đang chảy nước**: trạng thái hiển thị trên Web và App chỉ xác nhận máy bơm đang chạy khi nhận được bản tin `pump/feedback` (ACK) khớp `command_id` từ chính ESP32-S3 (`actuator_feedback.py`). Khi quá hạn lease hoặc dữ liệu đất mất hợp lệ, Watchdog 2 giây tự động gửi lệnh dừng và lặp lại nếu chưa có ACK tắt.

### 2.2.4. Giải pháp Trí tuệ nhân tạo Đa phương thức 6 lớp và Tối ưu TFLite

Luồng suy luận AI đa phương thức được minh họa tại Luồng A của Hình 4 và triển khai trong `api/app/ai/disease.py` cùng `api/app/services/multimodal_service.py`:

1. **Tầng thị giác 6 lớp (`MobileNetV2` → `TFLite`):** Mô hình sử dụng xương sống **MobileNetV2** (tiền huấn luyện ImageNet, đầu vào `224×224×3` RGB nội suy PIL Bicubic dải `[0, 255]`) [8] phân loại 6 lớp: `healthy`, `leaf curl`, `leaf spot`, `whitefly`, `yellowish` và lớp âm tính **`no_leaf`** (ảnh không chứa lá cây). Sau khi huấn luyện trên Google Colab GPU T4, trọng số `.keras` được chuyển đổi sang **TFLite (`plant_disease_model.tflite`, dung lượng 8,51 MB)** với sai số softmax cực đại so với bản `.keras` ≤ `0,000002`, kèm kiểm tra toàn vẹn mã băm **SHA-256** khi nạp. Nhờ thực thi bằng thư viện gọn nhẹ `ai-edge-litert` (khoảng 40 MB RAM thay vì > 600 MB RAM của TensorFlow đầy đủ) [9] và khóa đồng bộ luồng `threading.Lock()`, toàn bộ AI 6 lớp chạy ổn định trực tiếp trên máy chủ Render Free 512 MB RAM.
2. **Bảo vệ chống cảnh báo bệnh giả với lớp `no_leaf`:** Khi mô hình nhận diện `no_leaf`, tầng hợp nhất đặt `has_leaf = False`, trả chẩn đoán *"Không phát hiện lá cây trong ảnh"*, giữ mức điều chỉnh độ tin cậy `confidence_delta = 0,0` (bỏ qua đối chiếu thời tiết) và `camera_service.py` không sinh bản ghi khuyến nghị hay thông báo bệnh giả.
3. **Hợp nhất đa phương thức (Late Fusion) theo bối cảnh môi trường:** Với các ảnh có lá, hệ thống truy xuất ảnh chụp cảm biến gần nhất và cửa sổ lịch sử 60 phút của chính luống cây đó (`summarize_env_window`) để điều chỉnh xác suất tin cậy và sinh giải thích tiếng Việt:
   - Nhóm nấm đốm lá (`leaf spot`/`fungal`): nếu độ ẩm không khí cao kéo dài (≥ 85%) kèm ánh sáng yếu, tăng độ tin cậy **+12%**; chỉ ẩm cao kéo dài tăng **+7%**; ngược lại nếu vườn khô thoáng (ẩm thấp dưới ngưỡng tối đa 10% và đủ sáng), giảm **-8%** và khuyến nghị kiểm tra mặt lá trực tiếp.
   - Nhóm vàng lá (`yellowish`): ẩm cao kéo dài hoặc thiếu sáng tăng **+8%**; môi trường ổn định giảm **-4%** và gợi ý kiểm tra thoát nước/rễ.
   - Nhóm xoăn lá & bọ phấn trắng (`leaf curl`, `whitefly`): gặp stress nóng (≥ 33°C) hoặc khô (≤ 55%RH) tăng **+9%**; ngược lại giảm **-4%**.
   - Nhóm khỏe mạnh (`healthy`): nếu lá chưa có vết bệnh nhưng độ ẩm cao kéo dài kèm thiếu sáng, giảm **-5%** và phát cảnh báo sớm phòng nấm.

![Quy trình suy luận AI đa phương thức 6 lớp và điều khiển tưới an toàn](report_assets/fig4_ai_multimodal_flow.png)

*Hình 4. Quy trình suy luận AI đa phương thức 6 lớp (kèm bộ lọc `no_leaf`) và luồng điều khiển tưới an toàn 2 pha.*

### 2.2.5. Thiết kế Web Dashboard Desktop MVC và Ứng dụng Mobile Android (PBL4 SmartGarden)

Nhằm đáp ứng cả nhu cầu quản trị chuyên sâu trên máy tính lẫn theo dõi linh hoạt ngoài vườn bằng điện thoại, nhóm phát triển song song hai giao diện dùng chung một Backend REST API chuẩn hóa:

- **Web Dashboard Desktop (`frontend/`):** Tổ chức theo mô hình MVC thuần ES Modules gồm màn hình Đăng nhập/Đăng ký và 6 phân vùng chức năng chính (Tổng quan môi trường & dự báo Open-Meteo 2 ngày, Điều khiển tưới & thống kê phiên tưới theo ngày, AI Camera 6 lớp & duyệt trạng thái ảnh, Lịch sử cảm biến & biểu đồ, Trung tâm Khuyến nghị & Thông báo, Quản lý Vườn/Khu/Thiết bị).
- **Ứng dụng Mobile Android (`mobile/` — `PBL4 SmartGarden`):** Xây dựng bằng React Native / Expo Router (TypeScript), đóng gói tệp cài đặt độc lập `PBL4-SmartGarden-demo.apk` (35,3 MB) kết nối trực tiếp tới `https://pbl4-greenhouse-api.onrender.com`. Ứng dụng gồm **5 tab điều hướng dưới cùng**: (1) **Vườn** (chọn vườn, thông số trực tiếp, trạng thái bơm, bảng lịch sử 24 mốc đo Min/TB/Max); (2) **Máy bơm** (điều khiển MANUAL/AUTO an toàn, thiết lập ngưỡng ẩm đất và thời lượng tối đa, hiển thị phân biệt lệnh gửi và ACK thật của board); (3) **Camera AI** (kích chụp ESP32-CAM từ xa theo `capture_id`, chụp trực tiếp bằng camera điện thoại hoặc chọn ảnh thư viện qua `expo-image-picker`, xem điểm 6 lớp + giải thích đa phương thức + ảnh có xác thực Bearer Token + nút duyệt Đã xem/Đã xử lý); (4) **Cảnh báo** (xem và áp dụng khuyến nghị AI, xem và đánh dấu đã đọc thông báo); (5) **Kết nối** (cấu hình URL máy chủ, đăng ký tài khoản mới và đăng nhập).

Bảng đối chiếu đầy đủ 20 nhóm chức năng giữa Web Dashboard và App Mobile được trình bày ở Bảng 11.

**Bảng 11. Đối chiếu 20 nhóm chức năng giữa Web Dashboard Desktop và App Mobile Android**

| STT | Nhóm chức năng | Web Dashboard Desktop | App Mobile Android (`PBL4 SmartGarden`) |
| :---: | :--- | :---: | :---: |
| 1 | Đăng ký tài khoản mới (`POST /api/auth/register`) | Có | Có |
| 2 | Đăng nhập & lưu phiên JWT (`POST /api/auth/login`) | Có | Có (SecureStore/AsyncStorage) |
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

---

# 3. KẾT QUẢ

## 3.1. Dữ liệu sử dụng và phương pháp làm sạch, chống rò rỉ

### 3.1.1. Bộ dữ liệu thị giác 6 lớp nhận diện bệnh lá ớt (kèm `no_leaf`)

Bộ dữ liệu huấn luyện mô hình thị giác kết hợp hai nguồn: 500 ảnh gốc thuộc 5 lớp bệnh lá ớt (`api/data/chili_plant_disease`: `healthy`, `leaf curl`, `leaf spot`, `whitefly`, `yellowish`) và 500 ảnh âm tính không có lá lấy mẫu có kiểm soát từ lớp `Background_without_leaves` của bộ dữ liệu công khai PlantVillage [10] cho lớp `no_leaf`.

Nhằm tránh lỗi rò rỉ dữ liệu phổ biến trong bài toán ảnh nhỏ (cùng một ảnh gốc hoặc bản biến đổi nhẹ lọt vào cả tập train và test làm tăng ảo độ chính xác), nhóm xây dựng script `api/scripts/prepare_vision_dataset.py` thực hiện kiểm định bằng **mã băm pixel SHA-256** và **mã băm nhận thức DCT perceptual hash (khoảng cách Hamming ≤ 4)** trên toàn bộ 1.000 ảnh **trước khi chia tập**:
- Cách ly và loại bỏ **10 nhóm mâu thuẫn nhãn** (các ảnh giống hoặc gần giống nhau nhưng bị gán hai nhãn bệnh khác nhau).
- Gộp **24 nhóm ảnh trùng lặp** (chỉ giữ lại đúng 1 ảnh đại diện duy nhất).

Sau bước làm sạch, bộ dữ liệu còn lại **957 ảnh hoàn toàn độc lập** (0% rò rỉ giữa các tập), được chia phân tầng theo tỷ lệ **70% Train / 15% Validation / 15% Test** với `seed = 42` như trình bày ở Bảng 12.

**Bảng 12. Phân chia tập dữ liệu 957 ảnh độc lập 6 lớp sau kiểm định chống rò rỉ (`manifest.json`)**

| STT | Lớp nhãn | Ý nghĩa tiếng Việt | Train (70%) | Validation (15%) | Test (15%) | Tổng cộng |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | `healthy` | Lá ớt khỏe mạnh | 69 | 15 | 15 | 99 |
| 2 | `leaf curl` | Xoăn lá | 60 | 13 | 14 | 87 |
| 3 | `leaf spot` | Nấm đốm lá | 70 | 15 | 15 | 100 |
| 4 | `whitefly` | Bọ phấn trắng | 67 | 15 | 15 | 97 |
| 5 | `yellowish` | Vàng lá | 51 | 11 | 12 | 74 |
| 6 | `no_leaf` | Ảnh nền không có lá cây | 350 | 75 | 75 | 500 |
| | **Tổng cộng** | **6 lớp (5 lớp có lá + 1 lớp âm tính)** | **667** | **144** | **146** | **957** |

### 3.1.2. Dữ liệu nghiên cứu đối chứng mô hình học máy tưới tiêu

Để đánh giá khách quan khả năng ứng dụng học máy vào dự báo độ ẩm đất và quyết định tưới, nhóm thực hiện thực nghiệm trên ba nguồn dữ liệu độc lập:
1. **Dữ liệu mô phỏng dự án (1.200 dòng):** Chia theo trình tự thời gian 840 train / 180 validation / 180 test (loại chồng nhãn ở ranh giới), đầu vào gồm loại cây, giai đoạn, giá thể, diện tích, độ ẩm đất hiện tại, nhiệt độ, độ ẩm không khí, ánh sáng lux và lượng nước dự kiến để dự báo độ ẩm đất sau 30 phút.
2. **Dữ liệu xà lách đo thực tế Mendeley v2 [11] (DOI `10.17632/294zk6k5wf.2`):** 145 dòng đo thực trên 2 cây xà lách trong 6 ngày (một cây có tưới, một cây ngừng tưới); sau khi tạo biến trễ (lag) và chia theo mốc thời gian chung thu được 198 train / 40 validation / 44 test để dự báo độ ẩm sau 1 giờ.
3. **Dữ liệu đối chứng phụ SIO mô phỏng công khai (2.000 dòng, 8 loại cây):** Chia phân tầng 1.400 / 300 / 300 (đã loại bỏ cột pH khỏi đầu vào) để đối chiếu bài toán phân loại quyết định tưới và hồi quy lượng nước tưới (mm).

## 3.2. Công cụ, framework và điều kiện tiến hành thực nghiệm

Quá trình huấn luyện, triển khai và kiểm thử được tiến hành trên môi trường chuẩn hóa, có khả năng tái lập thông qua các kịch bản tự động. Các tham số cấu hình và điều kiện thực nghiệm được tổng hợp tại Bảng 13.

**Bảng 13. Điều kiện thực nghiệm, cấu hình phần cứng và tham số vận hành hệ thống**

| Hạng mục | Cấu hình & Tham số thực nghiệm |
| :--- | :--- |
| Môi trường huấn luyện Vision AI | Google Colab GPU T4, TensorFlow `2.21.0`, notebook `docs/colab/PBL4_Train_6Class_Vision.ipynb`, ngày kiểm định 18/12/2026. |
| Chiến lược huấn luyện MobileNetV2 | Đầu vào `224×224×3` RGB, đóng băng backbone ImageNet học lớp phân loại đầu ra (`head`); kiểm thử fine-tune 30 lớp cuối không giảm `val_loss` nên hệ thống tự động giữ checkpoint `head` tốt nhất. |
| Môi trường Cloud triển khai thực tế | Render Web Service (vùng Singapore, gói Free 512 MB RAM, Docker Python 3.12, `DISEASE_RUNTIME=tflite`, `ENABLE_MQTT_WORKER=true`, 1 worker); CSDL Neon Serverless PostgreSQL (SSL); MQTT Broker `test.mosquitto.org:1883`. |
| Thiết bị Mobile kiểm thử thực tế | Điện thoại Android OPPO A77s (`CPH2473`), cài đặt trực tiếp bản Release APK `PBL4-SmartGarden-demo.apk` (35,3 MB) qua ADB USB, kết nối trực tiếp tới `https://pbl4-greenhouse-api.onrender.com`. |
| Phần cứng IoT & Tham số an toàn | ESP32-S3-DevKitC-1 + DHT22 (`GPIO 5`) + Cảm biến ẩm đất V2.0.0 (`GPIO 6`, khô `3200` / ướt `1350`) + Relay Active-HIGH (`GPIO 4`) + ESP32-CAM OV2640; chu kỳ gửi telemetry 15s; Watchdog server 2s; trần bơm cứng 120s; chống chạy khô 15s (< 3,0% tăng ẩm). |

## 3.3. Kết quả sản phẩm phần mềm, Cloud và phần cứng

Hệ thống đã hoàn thiện và vận hành đồng bộ trên cả ba nền tảng:
- **Dịch vụ Cloud HTTPS hoạt động trực tuyến:** Endpoint kiểm tra sức khỏe `GET https://pbl4-greenhouse-api.onrender.com/health?check_database=true&check_hardware=true` trả về trạng thái sống đầy đủ (`{"status": "ok", "database": "ok", "hardware": {"running": true, "mqtt_connected": true}}`), chứng minh Backend FastAPI, Neon PostgreSQL và kết nối MQTT Worker vận hành liên thông trên môi trường đám mây.
- **Giao diện Web Dashboard Desktop MVC:** Truy cập trực tiếp tại địa chỉ gốc của máy chủ (cả trên Cloud HTTPS lẫn LAN cổng 8000), hiển thị đầy đủ chỉ số môi trường tại vườn, độ ẩm đất, dự báo Open-Meteo, bảng điều khiển máy bơm kèm trạng thái xác nhận từ board, chẩn đoán AI Camera 6 lớp và quản lý khu vườn (Hình 5).
- **Ứng dụng Mobile Android `PBL4 SmartGarden`:** Đã biên dịch thành công tệp APK Release (35,3 MB) và cài đặt trực tiếp lên điện thoại OPPO A77s với 5 tab chức năng hoàn chỉnh (`Vườn`, `Máy bơm`, `Camera AI`, `Cảnh báo`, `Kết nối`).

![Giao diện Web Dashboard Desktop của hệ thống PBL4 SmartGarden](reports/2026-11-23-irrigation/desktop.jpg)

*Hình 5. Giao diện Web Dashboard Desktop thực tế hiển thị chỉ số môi trường, độ ẩm đất và bảng điều khiển tưới.*

**Ghi chú hoàn thiện hình ảnh thực tế trước khi in nộp:** Trước khi xuất bản in, nhóm có thể chèn bổ sung 2–3 ảnh chụp trực tiếp mô hình phần cứng ESP32-S3 + ESP32-CAM lắp ngoài vườn và ảnh chụp màn hình 5 tab ứng dụng Android `PBL4 SmartGarden` trên điện thoại OPPO A77s ngay sau mục này để tăng tính trực quan.

## 3.4. Đánh giá hiệu suất (Metrics) của các mô hình AI

### 3.4.1. Đánh giá mô hình nhận diện bệnh lá 6 lớp (Small CNN vs MobileNetV2)

Hai kiến trúc mạng **Small CNN (160×160, huấn luyện từ đầu)** và **MobileNetV2 (224×224, Transfer Learning từ ImageNet)** được đánh giá công bằng trên đúng cùng tập Validation (144 ảnh) và tập Test độc lập (146 ảnh). Kết quả tổng hợp và F1-score chi tiết từng lớp được trình bày tại Bảng 14, biểu đồ so sánh ở Hình 6 và hai ma trận nhầm lẫn ở Hình 7, Hình 8.

**Bảng 14. Đối chứng kết quả đánh giá giữa Small CNN và MobileNetV2 trên cùng tập chia độc lập (18/12/2026)**

| Mô hình / Chỉ số | Tập đánh giá | Accuracy (6 lớp) | Macro-F1 (6 lớp) | Balanced Acc (`has_leaf` vs `no_leaf`) | Disease Acc (71 ảnh có lá) |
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

![Ma trận nhầm lẫn MobileNetV2 6 lớp trên tập Test](reports/2026-12-18-vision-6class/mobilenetv2_confusion_matrix_test.png)

*Hình 7. Ma trận nhầm lẫn (Confusion Matrix) của mô hình MobileNetV2 (224×224) trên 146 ảnh Test độc lập.*

![Ma trận nhầm lẫn Small CNN 6 lớp trên tập Test](reports/2026-12-18-vision-6class/cnn_confusion_matrix_test.png)

*Hình 8. Ma trận nhầm lẫn (Confusion Matrix) của mô hình Small CNN (160×160) trên 146 ảnh Test độc lập.*

**Phân tích kỹ thuật và kiểm chứng suy luận trực tiếp trên Cloud:**
- Với tập huấn luyện lá ớt quy mô nhỏ (51–70 ảnh/lớp), Small CNN học từ đầu bị suy giảm mạnh trên các triệu chứng cần trích xuất kết cấu tinh vi như `leaf curl` và `leaf spot` (F1 chỉ đạt 11,11%). Ngược lại, **MobileNetV2 Transfer Learning** nâng Macro-F1 từ **47,00% lên 79,41%** (+32,41 điểm phần trăm), nâng độ chính xác riêng trên 71 ảnh có lá từ **45,07% lên 77,46%**, và phân biệt đúng 72/75 ảnh `no_leaf` cùng 70/71 ảnh có lá (**97,30% Balanced Accuracy**).
- Sau khi lượng tử hóa/chuyển đổi sang TFLite (`8,51 MB`), kiểm chứng sai số đầu ra giữa `.tflite` và `.keras` đạt tối đa **≤ 0,000002** (tương đương tuyệt đối). Thử nghiệm gửi ảnh thật trực tiếp lên endpoint live `POST https://pbl4-greenhouse-api.onrender.com/api/ai/disease/predict` cho kết quả: ảnh lá ớt khỏe mạnh nhận diện đúng `healthy` (**98,54%**), ảnh nền không có lá nhận diện đúng `no_leaf` (**98,58%**).

### 3.4.2. Kết quả nghiên cứu đối chứng mô hình tưới tiêu (CatBoost vs Random Forest)

Song song với AI thị giác, nhóm đã huấn luyện và đối chứng hai mô hình học máy tưới tiêu (CatBoost và Random Forest) trên 3 kịch bản dữ liệu và tổng hợp trung thực ở Bảng 15.

**Bảng 15. Kết quả đối chứng nghiên cứu mô hình học máy tưới tiêu (CatBoost vs Random Forest)**

| Kịch bản thực nghiệm | Mô hình / Baseline | MAE | RMSE | R² / Độ chính xác | Nhận định khoa học |
| :--- | :--- | :---: | :---: | :---: | :--- |
| A. Dự báo ẩm đất sau 30p (1.200 dòng mô phỏng dự án) | CatBoost | 0,7284 % | 0,8905 % | R² = 0,9968 | Tốt trên dữ liệu sinh theo công thức, chưa chứng minh trên đất thật. |
| A. Dự báo ẩm đất sau 30p (mô phỏng) | Random Forest | 0,9553 % | 1,2048 % | R² = 0,9941 | Kém hơn CatBoost nhẹ trên cùng tập chia thời gian. |
| A. Dự báo ẩm đất sau 30p (mô phỏng) | Baseline giữ nguyên độ ẩm | 1,8253 % | 2,2990 % | R² = 0,9784 | — |
| B. Xà lách đo thật Mendeley v2 (dự báo sau 1 giờ) | CatBoost | 20,8604 % | 29,6967 % | R² = -0,1246 | Ngoại suy kém khi độ ẩm giảm ngoài vùng train. |
| B. Xà lách đo thật Mendeley v2 | Random Forest | 20,3861 % | 28,9612 % | R² = -0,0696 | Ngoại suy kém tương tự CatBoost. |
| B. Xà lách đo thật Mendeley v2 | **Baseline giữ nguyên độ ẩm** | **0,5909 %** | **0,9535 %** | **R² = 0,9988** | Vượt trội cả hai model vì chuỗi đo 6 ngày quá ngắn & thiếu biến khí hậu. |
| C. Đối chứng phụ SIO (2.000 dòng, có mưa 7 ngày + bức xạ) | CatBoost / Random Forest | 2,93 / 5,44 mm | — | Đúng quyết định: **94,67% / 92,67%** | CatBoost vượt trội hơn khi đủ đầu vào mưa & bức xạ, nhưng không chứa cây ớt/xà lách. |

**Quyết định kỹ thuật mang tính khoa học:** Do trên tập xà lách đo thực tế cả CatBoost lẫn Random Forest đều thua đường cơ sở giữ nguyên độ ẩm (R² âm), nhóm **chủ động không giao quyền điều khiển bơm trực tiếp cho mô hình học máy** mà lưu trọng số ở thư mục nghiên cứu (`api/ml_models/research/`). Vận hành thực tế sử dụng điều khiển theo ngưỡng độ ẩm đất đã hiệu chuẩn kết hợp dự báo mưa/nắng Open-Meteo và 5 lớp bảo vệ an toàn. Đây là cách tiếp cận trung thực, an toàn và có trách nhiệm trong kỹ thuật hệ thống thông minh.

## 3.5. Quy trình kiểm thử và kết quả đánh giá hệ thống

Toàn bộ các phân hệ phần mềm được kiểm thử hồi quy tự động song song với kiểm chứng vận hành trực tiếp trên hạ tầng Cloud và thiết bị di động thật. Kết quả chi tiết được tổng hợp ở Bảng 16.

**Bảng 16. Kết quả kiểm thử tự động (83/83 bài kiểm thử) và kiểm chứng thực tế**

| Hạng mục kiểm thử | Công cụ / Kịch bản | Số ca kiểm thử | Kết quả | Nội dung trọng tâm đã xác minh |
| :--- | :--- | :---: | :---: | :--- |
| Backend API & Nghiệp vụ (`api/tests/`) | Python `unittest` + SQLite cô lập + MQTT mock | **54** | **54/54 PASS** (2,88s) | Xác thực JWT, đăng ký/đăng nhập, lọc dữ liệu cảm biến sai/lệch giờ, chống phát lại lệnh bơm, ACK 2 pha, timeout dừng bơm, cooldown, ngân sách 24h, xử lý `no_leaf` không sinh cảnh báo bệnh giả, mã `410 Gone` cho API phân bón cũ. |
| Web Dashboard Frontend (`frontend/tests/`) | Node.js test runner + kiểm tra cú pháp ES Modules | **18** | **18/18 PASS** | Render giao diện 3 kích thước (1440px, 768px, 390px không tràn ngang), luồng camera, cập nhật trạng thái bơm theo ACK, không hiển thị giả đang tưới khi chưa có ACK. |
| Ứng dụng Mobile Android (`mobile/tests/`) | Node/TSX unit tests + `expo lint` + `tsc --noEmit` | **11** | **11/11 PASS** | Kiểm tra `summarizeReadings`, `cameraImageUri`, `cameraStatusLabel`, `severityLabel`, `uploadForm` multipart, kiểm tra kiểu TypeScript nghiêm ngặt. |
| Kiểm chứng Cloud Render Singapore | Truy vấn HTTPS trực tiếp (`/health`, `/`, `/api/ai/disease/predict`) | 4 kịch bản | **PASS 100%** | Xác nhận database Neon `ok`, MQTT Worker `connected: true`, Web `HTTP 200`, suy luận TFLite 6 lớp trực tiếp đúng `healthy` (98,54%) và `no_leaf` (98,58%). |
| Đóng gói & Cài đặt APK trên OPPO A77s | `build-android.ps1` (Gradle Release) + `adb install -r` | 1 bản Release | **Success** | Build thành công `PBL4-SmartGarden-demo.apk` (35,3 MB), cài đặt và khởi chạy thành công 5 tab trên điện thoại OPPO A77s (`CPH2473`). |

## 3.6. Nhận xét, ưu điểm và hạn chế

### Ưu điểm nổi bật

- **Tính đồng bộ và hoàn chỉnh cao:** Bao phủ trọn vẹn chuỗi giá trị từ phần cứng biên (ESP32-S3 + ESP32-CAM), Cloud HTTPS 24/7 (Render + Neon + MQTT), AI 6 lớp TFLite gọn nhẹ đến cả hai ứng dụng người dùng cuối (Web Desktop và App Android 5 tab).
- **An toàn vận hành nhiều lớp:** Phân biệt rõ lệnh đã gửi và phản hồi ACK thật từ board, giới hạn thời gian bơm cứng ≤ 120s, chống phát lại lệnh, chống chạy khô 15 giây và loại bỏ hoàn toàn cảnh báo bệnh giả khi ảnh không chứa lá (`no_leaf`).
- **Tư duy khoa học trung thực:** Kiểm định chống rò rỉ dữ liệu ảnh bài bản và không ép triển khai mô hình ML tưới khi chưa đủ dữ liệu vườn thực tế.

### Hạn chế cần nhìn nhận thẳng thắn

1. **Quy mô và độ đa dạng dữ liệu ảnh:** Tập ảnh kiểm định lá ớt còn nhỏ (12–15 ảnh test/lớp), chưa có nhiều ảnh lá xà lách thực tế và lớp `no_leaf` lấy từ tập nền công khai PlantVillage nên có thể gặp dịch chuyển miền (*domain shift*) khi ESP32-CAM chụp nền chậu/đất ngoài vườn thực tế.
2. **Độ trễ thức dậy trên gói Cloud miễn phí:** Máy chủ Render gói Free tự ngủ sau 15 phút không có truy cập, khiến yêu cầu đầu tiên sau thời gian nghỉ mất khoảng 30–50 giây khởi động lạnh (*cold start*).
3. **Đo lưu lượng nước thực tế:** Hệ thống hiện kiểm soát tưới theo thời lượng (giây) và ngưỡng độ ẩm đất, chưa gắn cảm biến lưu lượng (flow sensor) nên chưa thống kê chính xác thể tích nước theo đơn vị lít.
4. **Kiểm chứng tải cao và môi trường khắc nghiệt dài ngày:** Firmware ESP32-S3 tích hợp PBL4 mới kế thừa mạch VĐK đã kiểm chứng thực tế và rà soát mã nguồn kỹ lưỡng, cần thêm thử nghiệm vận hành liên tục dài ngày ngoài trời dưới mưa nắng cùng tải đồng thời lớn trên PostgreSQL.

---

# 4. KẾT LUẬN

## 4.1. Đánh giá đối chiếu với mục tiêu đề ra

Bảng 17 đối chiếu toàn bộ các mục tiêu đặt ra ban đầu của đồ án PBL4 với kết quả nghiệm thu thực tế.

**Bảng 17. Đối chiếu kết quả đạt được so với mục tiêu đề ra ban đầu**

| STT | Mục tiêu ban đầu | Kết quả đạt được | Mức độ hoàn thành |
| :---: | :--- | :--- | :---: |
| 1 | Xây dựng kiến trúc IoT 3 tầng ESP32-S3 + ESP32-CAM giao tiếp MQTT & HTTP/HTTPS an toàn | Hoàn thiện firmware `esp32_s3_irrigation` (hiệu chuẩn V2.0.0, chống chạy khô 15s, ACK 2 pha, TLS tùy chọn) và `esp32_cam` (HTTP/HTTPS TLS). | Đạt 100% |
| 2 | Thiết kế CSDL PostgreSQL chuẩn hóa & Backend FastAPI MVC kèm bảo vệ dừng bơm | Hoàn thiện 11 bảng ORM có khóa ngoại tổng hợp trên Neon PostgreSQL, 7 nhóm REST API, `HardwareRuntime` Watchdog 2s, 54/54 test pass. | Đạt 100% |
| 3 | Xây dựng AI nhận diện bệnh lá đa phương thức kèm xử lý ảnh không có lá | Hoàn thiện bộ dữ liệu sạch 957 ảnh 6 lớp (0% rò rỉ), MobileNetV2 đạt 86,99% Acc / 97,30% Presence Balanced Acc, chuyển TFLite 8,51 MB chạy live trên Cloud. | Đạt 100% |
| 4 | Nghiên cứu đối chứng AI tưới tiêu và tích hợp dự báo thời tiết | Đối chứng đầy đủ CatBoost vs Random Forest trên 3 tập dữ liệu, tích hợp Open-Meteo API điều chỉnh thời lượng tưới an toàn. | Đạt 100% |
| 5 | Hoàn thiện giao diện Web Dashboard & mở rộng ứng dụng Mobile Android + Cloud HTTPS | Vượt mục tiêu ban đầu: hoàn thiện cả Web MVC (18/18 test), App Android 5 tab 20 chức năng cài APK trên OPPO A77s (11/11 test) và Cloud HTTPS 24/7 trên Render. | Vượt mục tiêu |

## 4.2. Kết luận chung

Nhóm 3 đã xây dựng thành công hệ thống **PBL4 SmartGarden — Hệ thống Giám sát Khu vườn Ngoài trời & Chẩn đoán Bệnh Đa phương thức** đáp ứng đầy đủ yêu cầu của học phần Dự án các hệ thống thông minh. Hệ thống chứng minh khả năng kết hợp hiệu quả giữa kỹ thuật nhúng an toàn (ESP32-S3, ESP32-CAM), kiến trúc phần mềm chuẩn MVC (FastAPI, PostgreSQL, Web ES Modules, React Native/Expo), triển khai đám mây gọn nhẹ (Docker, TFLite 8,51 MB) và phương pháp đánh giá học máy nghiêm túc, trung thực.

## 4.3. Hướng phát triển trong tương lai

1. **Mở rộng dữ liệu ảnh thực địa:** Thu thập ảnh tán lá ớt, lá xà lách và ảnh nền chậu/đất chụp trực tiếp từ ESP32-CAM dưới nhiều điều kiện ánh sáng sáng/trưa/chiều để tinh chỉnh lại mô hình MobileNetV2, giảm dịch chuyển miền.
2. **Nâng cấp cảm biến lưu lượng và nguồn năng lượng mặt trời:** Bổ sung cảm biến lưu lượng nước YF-S201 để đo chính xác lượng nước tưới theo lít và tích hợp pin năng lượng mặt trời cho vườn ngoài trời không có điện lưới.
3. **Thu thập dữ liệu chuỗi thời gian dài hạn cho AI tưới:** Ghi nhận cặp số đo độ ẩm trước–sau tưới kèm lượng nước thật và thời tiết qua nhiều tuần để xây dựng bộ dữ liệu thực đủ sâu cho mô hình CatBoost/chuỗi thời gian dự báo lịch tưới tối ưu.
4. **Đẩy thông báo thời gian thực (Push Notification FCM) & Bảo mật MQTT TLS mặc định:** Kích hoạt Firebase Cloud Messaging tới trường `users.fcm_token` đã thiết kế sẵn trong CSDL và chuyển hẳn sang MQTT Broker có xác thực TLS 8883 cho môi trường sản xuất.

---

# 5. DANH MỤC TÀI LIỆU THAM KHẢO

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
    ├── BAO_CAO_PBL4.md                # Toàn văn báo cáo PBL4 (tệp này)
    ├── DEPLOY_HTTPS.md                # Hướng dẫn triển khai Cloud HTTPS
    ├── colab/PBL4_Train_6Class_Vision.ipynb
    ├── report_assets/                 # 5 sơ đồ kỹ thuật PNG độ phân giải cao
    └── reports/                       # Báo cáo thực nghiệm 2026-11-23-irrigation & 2026-12-18-vision-6class
```

## Phụ lục B. Hướng dẫn cài đặt, triển khai Cloud HTTPS và đóng gói APK Android

### B.1. Chạy kiểm thử toàn bộ hệ thống trên máy cục bộ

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

### B.2. Triển khai Cloud HTTPS miễn phí trên Render Singapore

1. Đẩy kho mã nguồn lên GitHub (`git push origin main`).
2. Trên bảng điều khiển Render, tạo Blueprint mới trỏ tới `render.yaml` ở thư mục gốc.
3. Khai báo 4 biến môi trường bí mật (không có dấu nháy đơn bao ngoài): `DATABASE_URL` (chuỗi kết nối Neon PostgreSQL SSL), `AUTH_TOKEN_SECRET`, `ADMIN_API_TOKEN`, `DEVICE_INGEST_TOKEN`.
4. Xác minh hoạt động bằng endpoint: `GET https://pbl4-greenhouse-api.onrender.com/health?check_database=true&check_hardware=true`.

### B.3. Biên dịch và cài đặt tệp APK Android lên điện thoại thật

```bash
cd mobile
# Cấu hình EXPO_PUBLIC_API_URL=https://pbl4-greenhouse-api.onrender.com trong mobile/.env.local
powershell -ExecutionPolicy Bypass -File .\scripts\build-android.ps1
# Cài đặt trực tiếp qua USB Debugging
adb install -r .\artifacts\PBL4-SmartGarden-demo.apk
```

## Phụ lục C. Đặc tả chi tiết các nhóm REST API Backend

**Bảng 18. Danh sách đầy đủ các nhóm REST API của Backend FastAPI (`api/app/controllers/`)**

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
| AI trực tiếp | `POST /api/ai/disease/predict` | Công khai | Phân loại nhanh 1 ảnh JPEG/PNG qua mô hình 6 lớp không lưu vào CSDL (`POST /api/ai/fertilizer/predict` trả `410 Gone`). |
| Cảnh báo | `GET /api/recommendations`, `PUT /api/recommendations/{id}/apply` | JWT | Xem danh sách khuyến nghị chăm sóc/phòng bệnh và đánh dấu đã áp dụng. |
| Cảnh báo | `GET /api/notifications`, `PATCH /api/notifications/{id}/read` | JWT | Xem thông báo cảnh báo theo mức độ và đánh dấu đã đọc. |

## Phụ lục D. Mã nguồn tiêu biểu Phần cứng (ESP32-S3 & ESP32-CAM)

### D.1. Hiệu chuẩn độ ẩm đất 12-bit, xử lý lệnh bơm chống phát lại và chống chạy khô (`hardware/esp32_s3_irrigation/src/main.cpp`)

```cpp
// Đọc trung bình 10 mẫu ADC1 và hiệu chuẩn tuyến tính độ ẩm đất V2.0.0
int readAdcAverage(int pin, int samples = 10) {
  long sum = 0;
  for (int i = 0; i < samples; ++i) {
    sum += analogRead(pin);
    delay(2);
  }
  return static_cast<int>(sum / samples);
}

float readSoilMoisturePercent(int* rawOut = nullptr) {
  int raw = readAdcAverage(SOIL_PIN, 10);
  if (rawOut) *rawOut = raw;
  if (raw <= 10 || raw >= 4090) return NAN; // Phát hiện đứt dây / chập cảm biến
  long pct = map(raw, SOIL_DRY_RAW, SOIL_WET_RAW, 0, 100);
  float clamped = constrain(static_cast<float>(pct), 0.0f, 100.0f);
  return roundf(clamped * 10.0f) / 10.0f;
}

// Xác thực lệnh MQTT, chống phát lại command_id và áp trần lease <= 120s
void onCommand(char* topic, byte* payload, unsigned int length) {
  if (length > 1000) return;
  StaticJsonDocument<1024> msg;
  if (deserializeJson(msg, payload, length)) return;

  if (String(msg["device_id"] | "") != DEVICE_ID ||
      String(msg["greenhouse_id"] | "") != GREENHOUSE_ID ||
      String(msg["command_token"] | "") != DEVICE_TOKEN ||
      String(msg["actuator_type"] | "") != "PUMP" ||
      !msg["is_on"].is<bool>()) return;

  String id = msg["command_id"] | "";
  if (id.length() == 0 || id.length() > 50) return;
  if (id == lastCommandId) { publishFeedback(); return; } // Trùng lệnh: chỉ gửi lại ACK
  for (const auto& seen : recentCommands) { if (seen == id) return; }

  long nowEpoch = time(nullptr);
  long issued = msg["issued_at"] | 0L;
  long expires = msg["expires_at"] | 0L;
  if (nowEpoch < 1700000000L || issued > nowEpoch + 5L ||
      expires < nowEpoch || expires - issued > 10L || expires < issued) return;

  bool requested = msg["is_on"];
  int seconds = msg["run_seconds"] | 0;
  if (requested && (!HARDWARE_VERIFIED || pumpOn || seconds < 1 || seconds > MAX_PUMP_SECONDS)) return;

  lastCommandId = id;
  recentCommands[commandCursor++ % 8] = id;
  if (requested) {
    unsigned long nowMs = millis();
    pumpOn = true;
    pumpStartMs = nowMs;
    pumpDeadlineMs = nowMs + static_cast<unsigned long>(seconds) * 1000UL;
    lastDryCheckMs = nowMs;
    soilAtDryCheck = readSoilMoisturePercent();
    writeRelayPin(true);
  } else {
    stopRelay("remote TURN_OFF");
  }
  feedbackPending = true;
  publishFeedback();
}
```

### D.2. Chụp ảnh OV2640 và tải lên qua HTTP/HTTPS TLS trên ESP32-CAM (`hardware/esp32_cam/esp32cam_firmware.ino`)

```cpp
bool captureAndUploadImage(const String& captureId, const String& triggerType) {
  pinMode(FLASH_LED_PIN, OUTPUT);
  digitalWrite(FLASH_LED_PIN, HIGH);
  delay(80);
  camera_fb_t* fb = esp_camera_fb_get();
  digitalWrite(FLASH_LED_PIN, LOW);
  if (!fb) return false;

#if SERVER_USE_TLS
  WiFiClientSecure uploadClient;
  uploadClient.setInsecure();
#else
  WiFiClient uploadClient;
#endif
  if (!uploadClient.connect(SERVER_IP, SERVER_PORT)) {
    esp_camera_fb_return(fb);
    return false;
  }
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
  uploadClient.print(head);
  uploadClient.write(fb->buf, fb->len);
  uploadClient.print(tail);
  esp_camera_fb_return(fb);
  return true;
}
```

## Phụ lục E. Mã nguồn tiêu biểu Backend FastAPI, AI TFLite & Multimodal Fusion

### E.1. Suy luận AI 6 lớp TFLite gọn nhẹ kiểm tra mã băm SHA-256 (`api/app/ai/disease.py`)

```python
if TFLITE_PATH.is_file():
    Interpreter = _load_tflite_interpreter()  # Ưu tiên ai_edge_litert, dự phòng tf.lite
    metadata = _load_validated_metadata()
    class_names = metadata["class_names"]
    image_size = metadata["image_size"]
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

### E.2. Hợp nhất đa phương thức xử lý chuẩn lớp `no_leaf` (`api/app/services/multimodal_service.py`)

```python
info = _lookup_disease(raw_class)
profile = info["profile"]
is_healthy = profile == "healthy"
has_leaf = profile != "no_leaf"
summary = summarize_env_window(env_snapshot, env_history, crop_config)

delta = 0.0
if profile == "no_leaf":
    reason = (
        f"Mô hình nhận diện ảnh không phát hiện lá cây rõ ràng ({cnn_conf * 100:.1f}%). "
        "Bỏ qua đối chiếu bệnh theo thời tiết để tránh cảnh báo nhầm."
    )
elif profile == "fungal" and summary["sustained_high_humidity"] and summary["low_light_detected"]:
    delta = 0.12
    reason = (
        f"Hình ảnh ghi nhận dấu hiệu {info['label_vi']} ({cnn_conf * 100:.1f}%). "
        f"Thời tiết ngoài vườn có độ ẩm cao {cur_hum:.1f}% kết hợp ánh sáng yếu "
        f"→ điều kiện thuận lợi cho nấm bệnh (+12% độ tin cậy)."
    )
final_conf = _clamp(cnn_conf + delta, 0.05, 0.99)
```

## Phụ lục F. Mã nguồn tiêu biểu Ứng dụng Mobile Android (React Native / Expo)

### F.1. Tải ảnh đa phương tiện (Multipart) an toàn tới Backend (`mobile/src/api.ts`)

```typescript
export async function uploadForm<T>(
  baseUrl: string,
  path: string,
  formData: FormData,
  token?: string,
  timeoutMs = 45000,
): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  const headers: Record<string, string> = { Accept: "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  try {
    const response = await fetch(`${normalizeBaseUrl(baseUrl)}${path}`, {
      method: "POST",
      headers,
      body: formData,
      signal: controller.signal,
    });
    const payload = await parseResponseBody(response);
    if (!response.ok) throw new ApiError(extractErrorMessage(payload, response.status), response.status);
    return payload as T;
  } finally {
    clearTimeout(timer);
  }
}
```

## Phụ lục G. Cấu hình Container Cloud và Render Blueprint

### G.1. Cấu hình triển khai miễn phí Render Singapore (`render.yaml`)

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
