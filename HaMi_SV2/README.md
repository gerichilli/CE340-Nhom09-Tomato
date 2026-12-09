# CE340 – Nhóm 09 – Phần việc SV2 (Vũ Thị Hà Mi): huấn luyện MobileNetV2

Thư mục này chứa toàn bộ phần huấn luyện mô hình (Nội dung 3 trong đề cương).

**Dữ liệu (từ 30/11/2026):** dùng bộ do SV1 làm sạch, đặt ở `../Dataset_clean/` (train / val / test, kèm `manifest.csv` và `summary.json` của SV1). Bộ SV2 tự làm sạch trước đó đã bỏ; kết quả huấn luyện trên bộ cũ lưu ở `luu_tru_bo_cu/` để đối chiếu, không dùng cho báo cáo.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `01_thong_ke_du_lieu.py` | Đọc `summary.json` và `manifest.csv` của SV1, ghi thống kê bộ dữ liệu vào `ket_qua/du_lieu/` |
| `02_huan_luyen_mobilenetv2.py` | Huấn luyện 7 cấu hình MobileNetV2, xuất float32 + int8 (TFLite), đánh giá |
| `03_tai_len_edge_impulse.py` | Tải bộ dữ liệu sạch lên Edge Impulse (cần API key của project; key này không xoá được dữ liệu cũ, phải xoá trong Dashboard → Danger zone trước) |
| `03c_cham_lai_cac_impulse.py` | Chấm lại trên máy các file `.tflite` của 4 impulse thêm ngày 09/12 (96, 128, alpha 0,50) |
| `03b_cham_lai_mo_hinh_edge_impulse.py` | Chấm lại trên máy hai file `.tflite` tải từ Edge Impulse, với 5 kiểu co ảnh |
| `04_viet_bao_cao.py` | Tạo file Word phần huấn luyện từ các số liệu trong `ket_qua/` |
| `05_viet_file_doc_lai.py` | Tạo file Word đọc lại: cách làm, kết quả, phân tích |
| `06_khao_sat_thiet_bi_bien.py` | Khảo sát cho thiết bị biên: 4 kiến trúc × 3 kích thước ảnh × 3 seed, so float32 với int8, kèm MAC, dung lượng, RAM ước tính, độ trễ |
| `07_chan_doan_int8.py` | Thử 4 cách lượng tử hoá để tìm vì sao bản int8 tụt accuracy |
| `08_danh_gia_dataset_sv1.py` | Kiểm tra độc lập bộ của SV1 (toàn vẹn, trùng, rò rỉ giữa các tập); kết quả ở `ket_qua/danh_gia_sv1/`. Phần so với bộ cũ đã chạy trước khi bỏ bộ cũ, không chạy lại được |
| `09_huan_luyen_thu_tren_sv1.py` | Huấn luyện thử 3 seed trên bộ SV1 và bộ cũ để so (đã chạy trước khi bỏ bộ cũ) |
| `10_viet_bao_cao_tuan_4_5_6.py` | Tạo ba file báo cáo tuần 4, 5, 6 trong thư mục `Project/` theo mẫu tuần 3 |
| `11_viet_huong_dan_tung_buoc.py` | Tạo file Word hướng dẫn từng bước (làm gì, vì sao, làm thế nào, đọc kết quả) |
| `muc_thiet_bi_bien.py` | Mục khảo sát thiết bị biên dùng chung cho hai file Word |
| `ket_qua/thiet_bi_bien/` | Số liệu 36 lần huấn luyện, `tong_hop.csv`, hai đồ thị, `chan_doan_int8.json` |
| `mo_hinh/ung_vien_thiet_bi_bien/` | Bốn mô hình ứng viên (float32 + int8) cho SV3 đo trên điện thoại, kèm `thong_tin.json` |
| `ket_qua/edge_impulse/` | Kết quả và các file `.tflite` từ Edge Impulse: cấu hình chính (`ei_mobilenetv2_160_*`), bốn impulse thêm ngày 09/12 (`ei_v2a*`), `doi_chieu_cau_hinh.json`, `byom_int8_sua.json` |
| `muc_edge_impulse.py` | Mục "Vai trò của Edge Impulse và đối chiếu với máy tính", dùng chung cho ba file báo cáo |
| `.env` | API key Edge Impulse – không chia sẻ |
| `../Dataset_clean/` | Bộ dữ liệu 3 lớp do SV1 làm sạch và chia tập 70/15/15 (bộ gốc giữ nguyên) |
| `ket_qua/du_lieu/` | Thống kê số ảnh trước và sau làm sạch |
| `luu_tru_bo_cu/` | Script làm sạch, mô hình, kết quả và hai file Word của bộ dữ liệu cũ |
| `ket_qua/huan_luyen/C1…C7/` | Lịch sử huấn luyện, đồ thị, ma trận nhầm lẫn, dự đoán từng ảnh test, 2 file `.tflite` |
| `ket_qua/huan_luyen/tong_hop.csv` | Bảng so sánh 7 cấu hình |
| `mo_hinh/` | Hai mô hình được chọn (float32, int8) + `labels.txt` – giao cho SV3 và SV4 |
| `Nhom09_SV2_HaMi_Phan_huan_luyen.docx` | Phần huấn luyện viết sẵn cho báo cáo |
| `Nhom09_SV2_HaMi_Huong_dan_tung_buoc.docx` | Hướng dẫn từng bước, 25 trang, cho người mới |

## Chạy lại

```bash
~/.venvs/ce340/bin/python 01_thong_ke_du_lieu.py
~/.venvs/ce340/bin/python 02_huan_luyen_mobilenetv2.py
~/.venvs/ce340/bin/python 06_khao_sat_thiet_bi_bien.py   # khoảng 1 giờ, chạy lại thì bỏ qua lần đã có kết quả
~/.venvs/ce340/bin/python 07_chan_doan_int8.py V3Smin_160 V2a035_96
~/.venvs/ce340/bin/python 04_viet_bao_cao.py
~/.venvs/ce340/bin/python 05_viet_file_doc_lai.py
```

Môi trường: Python 3.11, TensorFlow 2.16.2 (`~/.venvs/ce340`). Seed cố định 42.

## Dùng mô hình (cho SV3, SV4)

- Đầu vào: ảnh RGB, giá trị 0–255, kích thước xem trong `mo_hinh/cau_hinh_duoc_chon.json` (trường `size`). Việc chuẩn hoá về [-1, 1] đã nằm trong mô hình.
- Bản int8: đầu vào kiểu int8, lấy `scale` và `zero_point` từ interpreter (thường chỉ cần trừ 128).
- Đầu ra: 3 xác suất theo thứ tự trong `labels.txt` (Ripe, Rotten, Unripe).

## Khảo sát cho thiết bị biên (tóm tắt, trên bộ dữ liệu của SV1)

- 5 trên 12 cấu hình có bản int8 đạt 90% ở cả 3 seed, tất cả là MobileNetV2.
- MobileNetV3 Small (cả bản minimalistic): float32 94–98%, int8 chỉ còn 57–76%.
- MobileNetV2 0,35 ảnh 96×96: int8 67–73% ở cả 3 seed (sửa được lên khoảng 97% bằng cách huấn luyện lại lớp đầu ra, xem mục cuối); ảnh 128×128 đạt 94,5% với ít hơn 36% phép tính so với 160×160.
- Độ trễ đo trên CPU máy tính và RAM là ước tính; số trên điện thoại do SV3 đo.

## Cách chọn cấu hình chính

Tiêu chí là accuracy kiểm định của phiên bản yếu hơn (int8). Trong các cấu hình cách điểm cao nhất không quá 1 điểm phần trăm, chọn cấu hình đơn giản nhất (không fine-tune trước). Trên bộ của SV1, C6 (có fine-tune) cao nhất nhưng C5 chỉ kém 0,6 điểm nên C5 được chọn; xem `ket_qua/huan_luyen/cach_chon.json`. Mô hình C6 vẫn có trong `ket_qua/huan_luyen/C6/`.

## Đối chiếu với bài báo và ba cải thiện (09/12)

| File | Việc |
|---|---|
| `12_chia_theo_qua.py` | Gom ảnh thành nhóm (cùng quả) bằng đặc trưng ImageNet, ghi hai cách chia mới: G (nhóm ảnh gần giống) và K (theo cụm) |
| `13_huan_luyen_chia_theo_qua.py` | Huấn luyện lại C5 trên 3 cách chia × 3 seed |
| `14_go_loi_int8_tung_tang.py` | Đo sai số int8 từng tầng, thử giữ một số tầng ở dạng số thực |
| `15_sua_int8_96.py` | Sửa bản int8: huấn luyện lại lớp đầu ra trên đặc trưng của mạng nền int8 |
| `16_grad_cam_va_nen.py` | Grad-CAM, che viền/giữa ảnh, đổi màu nền |
| `17_viet_doi_chieu_va_cai_thien.py` | Xuất `Nhom09_SV2_HaMi_Doi_chieu_bai_bao_va_cai_thien.docx` |

Kết quả nằm ở `ket_qua/chia_theo_qua/`, `ket_qua/go_loi_int8/`, `ket_qua/grad_cam/`.
Thứ tự chạy: 12 → 13 → 14 (V2a035_96, V2a035_160) → 15 → 16 → 17, rồi chạy lại 04, 05, 11 để ba file Word cũ lấy số mới (`muc_cai_thien.py` là mục dùng chung).

Kết quả chính (trung bình 3 seed, tập kiểm tra):

| | float32 | int8 |
|---|---|---|
| C5, chia theo ảnh (cách đang dùng) | 97,9% | 95,8% |
| C5, chia theo nhóm ảnh gần giống (G) | 96,1% | 95,4% |
| C5, chia theo cụm (K, khó nhất) | 92,5% | 90,3% |
| MobileNetV2 0,35 96×96, trước → sau khi sửa lớp đầu ra | 95,8% | 70,6% → 97,0% |
| MobileNetV2 0,35 128×128, trước → sau khi sửa | 96,9% | 95,0% → 97,5% |
| MobileNetV2 0,35 160×160, trước → sau khi sửa | 97,9% | 95,4% → 98,1% |

Mô hình có phụ thuộc nền ảnh: đổi nền sáng sang nền đỏ làm accuracy trên 165 ảnh thử từ 98,8% còn 72,1%.

Chưa làm: chấm trên bộ dữ liệu cà chua khác (SV4), tăng cường nền, so với QAT. Mô hình chính trong `mo_hinh/` vẫn là C5 chưa sửa; các bản đã sửa nằm trong `mo_hinh/ung_vien_thiet_bi_bien/` (đuôi `_int8_sua`).

Thư mục `Bài báo khoa học/` (PDF) không đưa lên git.

## Edge Impulse (bổ sung 09/12)

Máy tính dùng để thử nhiều cấu hình, nhiều seed và phân tích; Edge Impulse dùng để huấn luyện lại các cấu hình đã chọn và kiểm chứng chéo. Hai project, không project nào ghi đè lên kết quả cũ:

| Project | Nội dung |
|---|---|
| `Tomato-Nhom09-CE340` | Impulse #1 là cấu hình chính (giữ nguyên từ 30/11). Thêm 4 impulse: alpha 0,35 96×96; alpha 0,50 160×160; alpha 0,35 128×128 (gần đúng); alpha 0,50 96×96 (gần đúng). Edge Impulse không có trọng số cho 128 và cho alpha 0,50 ở 96, nên hai impulse gần đúng dùng trọng số 160×160 |
| `Tomato-Nhom09-int8-sua` | Ba bản `_int8_sua` (96, 128, 160) tải lên kiểu Bring Your Own Model, mỗi bản một impulse; 973 ảnh kiểm tra ở mục Testing. Trang Deployment có mã QR để chạy bằng camera điện thoại (chưa thử trên điện thoại) |

Số liệu: `ket_qua/edge_impulse/doi_chieu_cau_hinh.json` và `byom_int8_sua.json`; bảng nằm ở cuối ba file báo cáo. SV3 cần được thêm vào hai project (Dashboard → Collaborators) mới dùng được.

## Bàn giao cho SV3 và SV4 (09/12)

Mỗi bạn một file: SV3 đọc `Nhom09_SV2_HaMi_Huong_dan_cho_SV3.docx` (đo trên điện thoại), SV4 đọc `Nhom09_SV2_HaMi_Huong_dan_cho_SV4.docx` (chấm trên một bộ dữ liệu cà chua khác). Mọi thứ cần dùng nằm trong `mo_hinh/`:

| File | Nội dung |
|---|---|
| `tomato_mobilenetv2_*.tflite` | Mô hình chính (C5) |
| `ung_vien_thiet_bi_bien/` | 12 mô hình khác để SV3 đo, kèm `thong_tin.json` |
| `danh_sach_mo_hinh.csv` | Mọi mô hình: ưu tiên đo, kích thước ảnh, dung lượng, accuracy chấm lại |
| `chay_thu.py` | Đoán một ảnh, chấm một thư mục ảnh, đo độ trễ |
| `anh_mau/` + `dap_an.csv` | 12 ảnh mẫu và kết quả đúng, để kiểm tra ứng dụng trên điện thoại |
| `phieu_do_SV3.csv` | Phiếu để SV3 điền số đo |

```bash
cd mo_hinh
python chay_thu.py --mo_hinh tomato_mobilenetv2_int8.tflite --anh anh_mau/Rotten_1.jpg
python chay_thu.py --tat_ca --thu_muc ../../Dataset_clean/test --ghi ket_qua.csv
```

`18_ban_giao_sv3_sv4.py` tạo lại toàn bộ gói này.
