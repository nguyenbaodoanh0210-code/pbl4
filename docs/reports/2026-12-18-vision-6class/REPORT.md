# Báo cáo đánh giá mô hình AI nhận diện bệnh lá ớt 6 lớp (kèm `no_leaf`)

- **Ngày huấn luyện & kiểm định:** 18/12/2026 (Google Colab GPU T4, TensorFlow `2.21.0`)
- **Script tái lập:** `api/scripts/prepare_vision_dataset.py`, `api/scripts/train_leaf_models.py`, `docs/colab/PBL4_Train_6Class_Vision.ipynb`
- **Mô hình kích hoạt cho API:** `chili_presence_mobilenetv2_v2` (`api/ml_models/plant_disease_model.keras`)

## 1. Dữ liệu đã kiểm định & khử rò rỉ (`manifest.json`)

- Nguồn 5 lớp lá ớt: `api/data/chili_plant_disease` (500 ảnh gốc) + nguồn lớp âm tính `no_leaf`: PlantVillage `Background_without_leaves` (lấy mẫu ngẫu nhiên có kiểm soát 500 ảnh).
- Kiểm định bằng SHA-256 pixel và DCT perceptual hash (Hamming ≤ 4) **trước khi chia tập**:
  - **Loại bỏ (cách ly) 10 nhóm mâu thuẫn nhãn** (ảnh giống nhau/gần giống nhau nhưng gắn 2 nhãn khác nhau).
  - **Gộp 24 nhóm ảnh trùng lặp** (chỉ giữ 1 đại diện duy nhất) để đảm bảo **0% rò rỉ giữa train / val / test**.
- Tổng số ảnh độc lập sau làm sạch: **957 ảnh** (chia tỷ lệ 70% / 15% / 15% theo từng lớp, `seed = 42`):

| Lớp | Train | Val | Test | Tổng |
| --- | ---: | ---: | ---: | ---: |
| `healthy` | 69 | 15 | 15 | 99 |
| `leaf curl` | 60 | 13 | 14 | 87 |
| `leaf spot` | 70 | 15 | 15 | 100 |
| `whitefly` | 67 | 15 | 15 | 97 |
| `yellowish` | 51 | 11 | 12 | 74 |
| `no_leaf` | 350 | 75 | 75 | 500 |
| **Tổng cộng** | **667** | **144** | **146** | **957** |

## 2. So sánh Small CNN vs MobileNetV2 trên cùng tập chia độc lập

| Mô hình | Tập đánh giá | Accuracy (6 lớp) | Macro-F1 (6 lớp) | Balanced Acc (`has_leaf` vs `no_leaf`) | Disease Acc (chỉ trên 71 ảnh có lá) |
| --- | --- | ---: | ---: | ---: | ---: |
| **Small CNN (`160×160`, train từ đầu)** | Validation | 70.14% | 47.01% | 95.04% | 40.58% |
| **Small CNN (`160×160`, train từ đầu)** | **Test** | **70.55%** | **47.00%** | **93.81%** | **45.07%** |
| **MobileNetV2 (`224×224`, ImageNet)** | Validation | 92.36% | 86.59% | 100.00% | 84.06% |
| **MobileNetV2 (`224×224`, ImageNet)** | **Test** | **86.99%** | **79.41%** | **97.30%** | **77.46%** |

### Kết quả F1-score từng lớp trên tập Test (146 ảnh độc lập)

| Lớp | Support (Test) | Small CNN F1 | MobileNetV2 F1 |
| --- | ---: | ---: | ---: |
| `healthy` | 15 | 59.09% | **72.73%** |
| `leaf curl` | 14 | 11.11% | **72.00%** |
| `leaf spot` | 15 | 11.11% | **83.87%** |
| `whitefly` | 15 | 40.00% | **83.87%** |
| `yellowish` | 12 | 66.67% | **66.67%** |
| `no_leaf` | 75 | 94.04% | **97.30%** |
| **Macro Avg** | **146** | **47.00%** | **79.41%** |

## 3. Phân tích & biểu đồ ma trận nhầm lẫn

- **Lý do chọn MobileNetV2 cho API PBL4:** Với tập dữ liệu lá ớt nhỏ (51–70 ảnh train/lớp), Small CNN học từ đầu không đủ đặc trưng để phân biệt các triệu chứng chi tiết (`leaf curl`, `leaf spot` chỉ đạt F1 11.1%). Transfer learning từ **MobileNetV2 ImageNet** (đóng băng backbone học đầu phân loại; tự động giữ stage `head` vì fine-tune 30 lớp cuối không cải thiện `val_loss`) giúp tăng Macro-F1 từ **47.00% lên 79.41%** (+32.41 điểm phần trăm) và nhận diện có/không có lá đạt **97.30% Balanced Accuracy** (72/75 ảnh `no_leaf` đúng, 70/71 ảnh có lá đúng).
- **Xử lý `no_leaf` ở tầng Multimodal:** Khi mô hình dự đoán `no_leaf`, `multimodal_service.py` đặt `has_leaf = False`, trả chẩn đoán *"Không phát hiện lá cây trong ảnh"*, giữ `confidence_delta = 0.0` (không cộng trọng số thời tiết) và **không sinh khuyến nghị/cảnh báo bệnh giả**.

### Ma trận nhầm lẫn trên tập Test

![MobileNetV2 Confusion Matrix](mobilenetv2_confusion_matrix_test.png)

![Small CNN Confusion Matrix](cnn_confusion_matrix_test.png)

## 4. Hạn chế cần nêu trung thực trong báo cáo PBL4

1. Tập ảnh lá ớt thực nghiệm còn nhỏ (12–15 ảnh test/lớp), chủ yếu là lá ớt và chưa kiểm định trên lá xà lách hay ảnh chụp thực tế đa điều kiện ánh sáng từ ESP32-CAM ngoài vườn.
2. Lớp `no_leaf` lấy từ ảnh nền công khai (khác phân phối nền chậu/đất/khung vườn ngoài trời), nên có thể xảy ra dịch chuyển miền (domain shift) khi đặt camera thật — cần bổ sung thêm ảnh nền chụp trực tiếp từ ESP32-CAM ở các phiên bản sau.
3. Các nhãn `leaf spot`, `yellowish`, `leaf curl` phản ánh triệu chứng thị giác, chưa thay thế chẩn đoán vi sinh/nông học chuyên sâu.
