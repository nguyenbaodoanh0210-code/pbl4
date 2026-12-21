# PBL4 SmartGarden Mobile

Ứng dụng React Native + Expo cho Android và iPhone, dùng chung API FastAPI với web PBL4. Phục vụ demo môn Vi điều khiển và vận hành SmartGarden: đăng nhập, đăng ký tài khoản, xem cảm biến, chọn vườn/khu vực, bật/dừng bơm, xem lịch sử tưới. Phải phản ánh xác nhận từ board, không dùng dữ liệu giả trong bản cài. Không kết nối trực tiếp Neon hoặc giữ khóa MQTT trong app.

Android kiểm thử trên OPPO A77s. iOS dùng cùng mã nguồn nhưng cần build/ký và kiểm thử trên iPhone riêng. Bản demo cho phép HTTP nội bộ; triển khai từ xa phải dùng HTTPS. Không thêm pH/N/P/K. Camera/huấn luyện AI và quản lý cấu hình hiệu chuẩn tiếp tục dùng web hiện tại, ngoài phạm vi bản mobile đầu tiên.
