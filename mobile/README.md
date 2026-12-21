# PBL4 SmartGarden — ứng dụng Android và iPhone

App React Native/Expo với giao diện native, dùng API FastAPI của dự án. Không phải WebView và không kết nối trực tiếp PostgreSQL. Cùng tài khoản và cùng địa chỉ API sẽ truy cập cùng dữ liệu với web.

## Chức năng bản đầu

- Đăng nhập và đăng ký tài khoản trực tiếp trên app, lưu phiên bằng SecureStore trên Android/iOS; xóa phiên khi đăng xuất hoặc API trả 401.
- Kiểm tra kết nối API trước khi đăng nhập. Năm màn hình dùng Expo Router (**Vườn, Máy bơm, Camera AI, Cảnh báo, Kết nối**); nút quay lại Android từ các tab khác đưa về Vườn.
- Chọn vườn, xem từng cảm biến: nhiệt độ, độ ẩm không khí, độ ẩm đất, ánh sáng kèm **lịch sử cảm biến gần đây** (thấp / trung bình / cao + danh sách mốc đo). Không có pH/N/P/K.
- **Camera AI 6 lớp & Multimodal:** gửi lệnh chụp từ xa tới ESP32-CAM (chờ đúng mã chụp tối đa 90s), chụp trực tiếp bằng camera điện thoại hoặc chọn ảnh từ thư viện để chẩn đoán bằng MobileNetV2 6 lớp (`healthy`, `leaf curl`, `leaf spot`, `whitefly`, `yellowish`, `no_leaf`), xem ảnh bảo mật, phân tích Multimodal và cập nhật trạng thái (`Đã xem` / `Đã xử lý`).
- **Khuyến nghị & Cảnh báo:** xem danh sách khuyến nghị chăm sóc (đánh dấu đã áp dụng) và thông báo cảnh báo môi trường/bệnh (đánh dấu đã đọc).
- Làm mới mỗi 5 giây khi app ở phía trước; có cảnh báo số đo cũ, thiếu dữ liệu và lỗi mạng.
- Bật bơm có xác nhận, dừng bơm về chế độ thủ công; dùng nguyên cơ chế kiểm tra an toàn của API.
- Phân biệt yêu cầu bật/dừng với phản hồi thật từ board; không tự gửi lại lệnh khi mất mạng.
- Xem thời điểm bắt đầu/dự kiến dừng, lần tưới gần nhất/kế tiếp, thống kê và lịch sử lệnh. Hiển thị dự báo API cung cấp, tách khỏi số đo cảm biến.
- Quản trị tạo/sửa/xóa vườn, khu vực, gắn thiết bị và cấu hình ngưỡng tự tưới tiếp tục thực hiện trên web SmartGarden.

## Sử dụng với phần cứng

1. Mở `CHAY_WEB.bat` từ thư mục gốc dự án. Script chạy API, bộ nhận MQTT và kiểm tra hạn dừng bơm. Chỉ một máy chạy bộ nhận/worker dùng chung cho một hệ thống; không mở thêm worker độc lập.
2. Cho laptop, điện thoại và phần cứng truy cập cùng mạng/dịch vụ. Trong app, điền địa chỉ API của laptop, ví dụ `http://192.168.1.10:8000`. `localhost`/`127.0.0.1` trên điện thoại là điện thoại, không phải laptop.
3. Đăng nhập tài khoản đã sử dụng thành công trên web. Không mặc định tài khoản demo trong tài liệu cũ vẫn tồn tại trên database hiện tại.
4. Kiểm tra vườn, khu vực, timestamp cảm biến, trạng thái bơm và xác nhận hiệu chuẩn trên web trước khi bật.
5. Nhấn bật → xác nhận → chờ board xác nhận. Khi mất mạng, trạng thái có thể chưa biết; dùng ngắt vật lý nếu cần. App không thay bộ tự ngắt trên board.

Sau khi cài APK, không cần dây USB hay Metro để sử dụng. API/MQTT vẫn phải chạy. Khi dùng từ xa, triển khai API qua HTTPS cùng dịch vụ phần cứng; Neon chỉ là database, không thay API hoặc MQTT.

Android bản demo chỉ cho phép HTTP đến **một host nội bộ được đặt tại thời điểm build** bằng `EXPO_PUBLIC_API_URL`; host khác phải dùng HTTPS hoặc build lại. Không có ngoại lệ HTTP toàn cục. Nếu IP laptop thay đổi, build lại hoặc dùng tên miền HTTPS ổn định. iOS cho phép mạng nội bộ bằng `NSAllowsLocalNetworking`, không bật `NSAllowsArbitraryLoads`; nên dùng hostname `.local` hoặc HTTPS cho iPhone nếu phiên bản iOS chặn IP HTTP.

## Chạy mã nguồn

Yêu cầu Node.js tương thích Expo SDK 58 (đã dùng Node 24), npm và máy chủ API.

```powershell
cd D:\PBL4\mobile
npm ci
Copy-Item .env.example .env.local
# Sửa EXPO_PUBLIC_API_URL thành địa chỉ API; đây là địa chỉ công khai, không phải DATABASE_URL.
npm run typecheck
npm test
npm start
```

Expo Go có thể dùng để thử trên Android/iPhone **nếu phiên bản Expo Go hỗ trợ SDK của dự án**. Expo Go không phải bản app cài độc lập để nộp bài. Có thể dùng development build hoặc build nội bộ với EAS nếu phiên bản Expo Go không tương thích.

## Build APK độc lập trên Windows

Cần JDK 17 tương thích Gradle/Android plugin, Android SDK platform 37.0, build-tools 36.0.0/37.0.0, NDK 27.1.12297006, CMake 3.31.6. Plugin `withBuildSettings` giới hạn đường dẫn object C++ để tránh lỗi đường dẫn dài trên Windows. Cài SDK trên ổ D nếu ổ C ít dung lượng. Thiết lập JAVA_HOME theo vị trí JDK thực tế.

```powershell
cd D:\PBL4\mobile
$env:JAVA_HOME='C:\Program Files\Eclipse Adoptium\jdk-17.0.18.8-hotspot'
.\scripts\build-android.ps1 -ApiUrl 'http://192.168.1.10:8000'
```

Script tạo dự án Android từ cấu hình Expo, chạy typecheck/tests rồi build ARM64 với một worker. Kết quả: `mobile/artifacts/PBL4-SmartGarden-demo.apk`. APK này dùng khóa debug của template cho demo nội bộ, **không phải bản ký phát hành lên Play Store**. Không cần bật chế độ gỡ lỗi sau khi app đã được cài.

Cài bằng ADB sau khi bật gỡ lỗi USB và cho phép máy tính:

```powershell
& '..\.taste-skill\android-sdk\platform-tools\adb.exe' install -r '.\artifacts\PBL4-SmartGarden-demo.apk'
```

Bộ nhớ đệm npm/Gradle và tệp tạm build đặt dưới `.taste-skill` trên ổ dự án. Windows vẫn có thể tăng pagefile trên ổ C khi thiếu RAM; không chạy đồng thời training AI và build Android trên laptop ít RAM.

## Build iPhone

Mã nguồn dùng chung và cấu hình `com.pbl4.greenhouse` đã có, nhưng **Windows không thể biên dịch/ký iOS bằng Xcode**. Hai lựa chọn:

- Máy Mac + Xcode: `npm run ios`, cấu hình Apple Team/signing trong Xcode, cấp quyền mạng nội bộ trên iPhone.
- EAS Build: đăng nhập tài khoản Expo, cấu hình project bằng `eas build:configure`, đăng ký thiết bị iPhone bằng `eas device:create`, rồi `eas build --platform ios --profile preview`. Bản internal cho iPhone cần tài khoản Apple Developer và thiết bị nằm trong provisioning profile. Không gửi mật khẩu/khóa Apple vào chat hoặc commit Git.

File `eas.json` có profile `preview` và `production`. Chưa cấu hình tài khoản Expo/Apple hoặc khẳng định đã build/kiểm thử iPhone. Khi build cloud, đặt `EXPO_PUBLIC_API_URL` bằng địa chỉ API phù hợp; `.env.local` của máy này không được commit.

## Kiểm thử

`npm test`: các kiểm thử về URL, timestamp, giá trị thiếu, trạng thái xác nhận bơm, hợp đồng dừng bơm, phản hồi đến muộn, phân trang, lỗi mạng và không retry lệnh điều khiển.

Kiểm thử UI dùng máy chủ thử riêng, không gửi lệnh thật: đăng nhập, màn hình 390px, số đo cũ/thiếu, đổi vườn, dừng bơm chờ xác nhận, hết phiên và xóa token. Kiểm thử này không thay cho thử trên OPPO/iPhone và board thật. Cần kiểm thử mất Wi-Fi, giới hạn thời gian bơm và ACK từ phần cứng trong buổi demo có người giám sát.

Tài liệu nền tảng: [Expo local development](https://docs.expo.dev/guides/local-app-development/), [SecureStore](https://docs.expo.dev/versions/latest/sdk/securestore/), [EAS internal distribution](https://docs.expo.dev/build/internal-distribution/).
