"""Muc "Khao sat chon mo hinh cho thiet bi bien" dung chung cho 04_viet_bao_cao.py va 05_viet_file_doc_lai.py.
Doc so lieu tu ket_qua/thiet_bi_bien/tong_hop.json va chan_doan_int8.json (do 06 va 07 tao ra)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
TB = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), "thiet_bi_bien")


def pct(x, d=1):
    return f"{x * 100:.{d}f}%".replace(".", ",")


def num(x, d=1):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def them(h, para, bullet, table, caption, figure, muc, bang, hinh, doc_lai=False):
    """muc: so muc (vd 7); bang, hinh: so bang / hinh dau tien duoc dung."""
    n_test = json.load(open(os.path.join(HERE, os.environ.get("MH", "mo_hinh"), "cau_hinh_duoc_chon.json")))["n_test"]
    rows = json.load(open(os.path.join(TB, "tong_hop.json")))
    R = {r["cau_hinh"]: r for r in rows}
    CD = json.load(open(os.path.join(TB, "chan_doan_int8.json")))
    dat = [r for r in rows if r["dat_muc_tieu"]]
    ms0 = min(r["ms_int8"] for r in rows)
    c5, a128, b96, b160 = R["V2a035_160"], R["V2a035_128"], R["V2a050_96"], R["V2a050_160"]
    v3 = [r for r in rows if r["kien_truc"].startswith("MobileNetV3")]
    giam = lambda a, b, k: f"{(1 - a[k] / b[k]) * 100:.0f}%"

    h(f"{muc}. Khảo sát bổ sung: chọn mô hình cho thiết bị biên")
    h(f"{muc}.1. Câu hỏi và cách làm", 2)
    para("Thiết bị biên thường không có GPU, CPU chậm và bộ nhớ nhỏ, nên mô hình chạy trên đó là bản int8. "
         "Câu hỏi của phần này: cấu hình nào rẻ nhất mà bản int8 vẫn đạt mục tiêu 90%? "
         "Các bài báo nhóm đã khảo sát trong đề cương chỉ báo accuracy của bản float32 chạy trên máy chủ, không so float32 với int8 và không báo chi phí tính toán.")
    bullet("Lưới khảo sát: 4 kiến trúc (MobileNetV2 alpha 0,35 và 0,5; MobileNetV3 Small; MobileNetV3 Small minimalistic) × 3 kích thước ảnh (96, 128, 160) = 12 cấu hình.")
    bullet("Mỗi cấu hình huấn luyện 3 lần với 3 seed (42, 1, 2), tổng 36 lần. Dữ liệu, cách chia tập, lớp đầu ra và tham số giữ như phần huấn luyện chính (20 epoch, learning rate 0,0005, không fine-tune).")
    bullet("Tiêu chí đạt: accuracy int8 trên tập kiểm định từ 90% trở lên ở cả 3 seed. Tập kiểm tra chỉ dùng để báo kết quả.")
    bullet("Chi phí: số phép nhân-cộng (MAC), dung lượng file int8, RAM kích hoạt ước tính, độ trễ một luồng CPU.")
    if doc_lai:
        para("Giải thích nhanh: MAC là số phép nhân-cộng của một lần suy luận, không phụ thuộc máy nên dùng để so chi phí tính toán. "
             "MobileNetV3 Small minimalistic là bản MobileNetV3 bỏ hàm kích hoạt hard-swish và khối squeeze-excite, được thiết kế để dễ lượng tử hoá hơn. "
             "Seed là số khởi tạo ngẫu nhiên; chạy nhiều seed để biết chênh lệch nào là thật, chênh lệch nào do may rủi.")

    h(f"{muc}.2. Kết quả", 2)
    data = []
    for r in rows:
        data.append([r["kien_truc"].replace("MobileNet", "").replace(" minimalistic", " min").replace("0.", "0,") + f" · {r['anh']}",
                     num(r["mac_trieu"]), num(r["kb_int8"], 0), num(r["ram_kb_int8"], 0), f"×{num(r['ms_int8'] / ms0)}",
                     pct(r["test_f32_tb"]), f"{pct(r['test_int8_tb'])} ({pct(r['test_int8_min'])}–{pct(r['test_int8_max'])})",
                     "Đạt" if r["dat_muc_tieu"] else "Không"])
    table(["Kiến trúc · ảnh", "MAC (triệu)", "File int8 (KB)", "RAM ước tính (KB)", "Độ trễ tương đối", "Test float32", "Test int8: TB (thấp nhất–cao nhất)", "Đạt 90%"],
          data, [3.3, 1.5, 1.5, 1.7, 1.6, 1.7, 3.6, 1.4], size=9.5)
    caption(f"Bảng {bang}. Mười hai cấu hình, trung bình 3 seed, trên {n_test} ảnh kiểm tra. V2 = MobileNetV2, V3 = MobileNetV3. "
            "Độ trễ đo trên CPU máy tính (Apple M4, 1 luồng), lấy cấu hình nhanh nhất làm ×1")
    figure(os.path.join(TB, "float32_vs_int8.png"), 16, f"Hình {hinh}. Accuracy float32 và int8 theo kích thước ảnh; vùng tô là khoảng thấp nhất–cao nhất qua 3 seed")
    figure(os.path.join(TB, "danh_doi_int8.png"), 16, f"Hình {hinh + 1}. Đánh đổi giữa accuracy int8 và chi phí (độ trễ, dung lượng file)")

    h(f"{muc}.3. Nhận xét", 2)
    bullet(f"{len(dat)} trên {len(rows)} cấu hình đạt mục tiêu, tất cả đều là MobileNetV2. Không cấu hình MobileNetV3 nào đạt.")
    bullet(f"Hiện tượng int8 tụt ở MobileNetV2 0,35 ảnh 96×96 lặp lại ở cả 3 seed: float32 {pct(R['V2a035_96']['test_f32_tb'])}, int8 {pct(R['V2a035_96']['test_int8_min'])}–{pct(R['V2a035_96']['test_int8_max'])}. "
           "Đây không phải kết quả may rủi của một lần chạy. Với alpha 0,35, ảnh 128×128 là mức nhỏ nhất mà int8 còn đạt.")
    bullet(f"MobileNetV2 0,35 ảnh 128×128: file bằng cấu hình đang dùng (160×160), số phép tính giảm {giam(a128, c5, 'mac_trieu')}, RAM ước tính giảm {giam(a128, c5, 'ram_kb_int8')}, "
           f"accuracy int8 {pct(a128['test_int8_tb'])} so với {pct(c5['test_int8_tb'])}.")
    bullet(f"MobileNetV2 0,5 ảnh 96×96: ít phép tính nhất trong các cấu hình đạt ({num(b96['mac_trieu'])} triệu MAC, giảm {giam(b96, c5, 'mac_trieu')} so với cấu hình đang dùng) và RAM ước tính thấp nhất ({num(b96['ram_kb_int8'], 0)} KB), "
           f"nhưng file lớn hơn ({num(b96['kb_int8'], 0)} KB so với {num(c5['kb_int8'], 0)} KB) và accuracy int8 thấp hơn ({pct(b96['test_int8_tb'])}).")
    bullet(f"MobileNetV2 0,5 ảnh 160×160 chính xác nhất: int8 {pct(b160['test_int8_tb'])}, gần bằng float32 (kém {num(b160['tut_int8_diem'], 2)} điểm), đổi lại tốn {num(b160['mac_trieu'])} triệu MAC.")
    bullet(f"MobileNetV3 Small: bản float32 tốt ({pct(min(r['test_f32_tb'] for r in v3))}–{pct(max(r['test_f32_tb'] for r in v3))}) nhưng bản int8 chỉ còn {pct(min(r['test_int8_tb'] for r in v3), 0)}–{pct(max(r['test_int8_tb'] for r in v3), 0)}, "
           "và ảnh càng lớn càng tụt nhiều. Bản minimalistic cũng tụt như bản thường, nên hard-swish và squeeze-excite không phải nguyên nhân duy nhất.")
    bullet("So với Quach và cộng sự (2024), bài báo có MobileNetV3 Small cao hơn MobileNetV2 trên bản float32: ở float32 kết quả của nhóm cũng cho hai kiến trúc ngang nhau tại ảnh 160×160, "
           "nhưng sau khi lượng tử hoá int8 thì thứ tự đảo ngược. Xếp hạng theo float32 không dùng được để chọn mô hình cho thiết bị biên.")

    h(f"{muc}.4. Chẩn đoán vì sao int8 tụt", 2)
    a, b = CD["V3Smin_160"], CD["V2a035_96"]
    table(["Cách lượng tử hoá", "V3 Small min · 160", "V2 0,35 · 96"], [
        ["float32 (không lượng tử hoá)", pct(a["float32"]), pct(b["float32"])],
        ["Chỉ lượng tử hoá trọng số", pct(a["chi_luong_tu_hoa_trong_so"]), pct(b["chi_luong_tu_hoa_trong_so"])],
        ["int8 toàn phần, 300 ảnh hiệu chỉnh", pct(a["int8_300_anh"]), pct(b["int8_300_anh"])],
        ["int8 toàn phần, 1.500 ảnh hiệu chỉnh", pct(a["int8_1500_anh"]), pct(b["int8_1500_anh"])],
        ["Kích hoạt 16 bit, trọng số 8 bit", pct(a["kich_hoat_16bit_trong_so_8bit"]), pct(b["kich_hoat_16bit_trong_so_8bit"])],
    ], [7.0, 4.2, 4.2])
    caption(f"Bảng {bang + 1}. Accuracy trên tập kiểm định khi đổi cách lượng tử hoá (huấn luyện lại 1 lần, seed 42; dòng float32 lấy từ lần huấn luyện cùng seed trong khảo sát)")
    d = lambda x, k: num((x["float32"] - x[k]) * 100)
    bullet(f"Chỉ lượng tử hoá trọng số thì accuracy chỉ giảm {d(a, 'chi_luong_tu_hoa_trong_so')} và {d(b, 'chi_luong_tu_hoa_trong_so')} điểm, còn int8 toàn phần giảm {d(a, 'int8_300_anh')} và {d(b, 'int8_300_anh')} điểm. Phần lớn lỗi nằm ở bước lượng tử hoá giá trị kích hoạt, không nằm ở trọng số.")
    bullet("Tăng số ảnh hiệu chỉnh từ 300 lên 1.500 không cải thiện, nên nguyên nhân không phải thiếu ảnh hiệu chỉnh.")
    bullet(f"Kích hoạt 16 bit cứu được MobileNetV3 (lên {pct(a['kich_hoat_16bit_trong_so_8bit'])}) nhưng không cứu được MobileNetV2 0,35 ảnh 96×96 ({pct(b['kich_hoat_16bit_trong_so_8bit'])}). Hai trường hợp có thể có nguyên nhân khác nhau; nguyên nhân chính xác chưa xác định được.")
    bullet("Chưa thử huấn luyện có tính đến lượng tử hoá (quantization-aware training), cách thường dùng để sửa lỗi này.")

    h(f"{muc}.5. Khuyến nghị", 2)
    bullet(f"Giữ MobileNetV2 0,35 ảnh 160×160 làm mô hình chính (int8 trung bình 3 seed {pct(c5['test_int8_tb'])}, {num(c5['kb_int8'], 0)} KB).")
    bullet(f"Nếu thiết bị yếu: dùng MobileNetV2 0,35 ảnh 128×128, mất khoảng {num((c5['test_int8_tb'] - a128['test_int8_tb']) * 100)} điểm accuracy để giảm {giam(a128, c5, 'mac_trieu')} phép tính. Khoảng dao động qua 3 seed của hai cấu hình chồng lên nhau, nên mức chênh này chưa chắc chắn.")
    bullet("Không dùng MobileNetV3 Small với cách lượng tử hoá sau huấn luyện hiện tại.")
    bullet("Bốn mô hình ứng viên (hai bản float32 và int8) đã để trong mo_hinh/ung_vien_thiet_bi_bien/ để SV3 đo độ trễ và RAM trên điện thoại.")

    h(f"{muc}.6. Giới hạn của khảo sát", 2)
    bullet("Độ trễ đo trên CPU máy tính, chỉ dùng để xếp hạng tương đối. Số của thiết bị biên phải do SV3 đo trên điện thoại.")
    bullet("RAM là ước tính thô từ kích thước các tensor trong file .tflite, không phải số đo.")
    bullet("MobileNetV3 mới chạy trên máy tính, chưa chạy trên Edge Impulse.")
    bullet("Tập kiểm tra vẫn cùng nguồn Tomato v4; 3 seed là ít, chênh lệch dưới 1 điểm giữa các cấu hình chưa chắc chắn.")
    bullet("Điểm mới chỉ xét so với các tài liệu tham khảo trong đề cương của nhóm, không khẳng định là mới so với toàn bộ các nghiên cứu.")
