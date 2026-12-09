"""Muc "Vai tro cua Edge Impulse va doi chieu voi may tinh" (bo sung 09/12/2026), dung chung cho 04, 05, 11.
Doc so lieu tu ket_qua/edge_impulse/doi_chieu_cau_hinh.json, byom_int8_sua.json, danh_gia_lai_cac_impulse.json
va ket_qua/thiet_bi_bien/tong_hop.json."""
import os, json, csv

HERE = os.path.dirname(os.path.abspath(__file__))
EI = os.path.join(HERE, "ket_qua", "edge_impulse")


def pct(x, d=1):
    return "–" if x is None else f"{x * 100:.{d}f}%".replace(".", ",")


def so_lieu():
    D = json.load(open(os.path.join(EI, "doi_chieu_cau_hinh.json")))
    B = json.load(open(os.path.join(EI, "byom_int8_sua.json")))
    PC = {r["cau_hinh"]: r for r in json.load(open(os.path.join(HERE, "ket_qua", "thiet_bi_bien", "tong_hop.json")))}
    DS = {os.path.basename(r["file"]).replace(".tflite", ""): r for r in csv.DictReader(open(os.path.join(HERE, "mo_hinh", "danh_sach_mo_hinh.csv")))}
    return D, B, PC, DS


def tom_tat():
    """Mot cau cho muc tom tat."""
    D, B, PC, DS = so_lieu()
    c = {x["ma"]: x for x in D["cau_hinh"]}
    return (f"Năm cấu hình bàn giao cho SV3 đã được huấn luyện lại trên Edge Impulse để kiểm chứng chéo: hiện tượng int8 tụt ở ảnh 96×96, alpha 0,35 lặp lại ở đó "
            f"(float32 {pct(c['V2a035_96']['ei']['test_f32'])}, int8 {pct(c['V2a035_96']['ei']['test_int8'])}); ba bản int8 đã sửa được tải lên Edge Impulse và đạt "
            + ", ".join(pct(v["acc_edge_impulse"]) for v in B["mo_hinh"].values()) + " theo cách chấm của Edge Impulse.")


def them(h, para, bullet, table, caption, tieu_de, bang="B"):
    """tieu_de: tieu de muc; bang: tien to so bang (vd 'B' -> Bang B1, B2)."""
    D, B, PC, DS = so_lieu()
    C = {x["ma"]: x for x in D["cau_hinh"]}
    c5, c96 = C["V2a035_160"], C["V2a035_96"]

    h(tieu_de)
    para("Mục này được bổ sung ngày 09/12/2026 để nói rõ Edge Impulse được dùng vào việc gì trong phần của SV2, và đặt số của Edge Impulse cạnh số trên máy tính cho từng cấu hình đã bàn giao.")

    h("Phân vai giữa máy tính và Edge Impulse", 2)
    bullet("Đề cương ghi huấn luyện MobileNetV2 và lượng tử hoá int8 trên Edge Impulse. Phần này đã làm đủ: cả năm cấu hình bàn giao cho SV3 đều có bản huấn luyện trên Edge Impulse, mỗi bản có float32 và int8.")
    bullet("Máy tính được dùng thêm cho những việc Edge Impulse bản miễn phí không làm được hoặc làm rất chậm: thử 7 cấu hình tham số và 12 cấu hình kiến trúc, mỗi cấu hình 3 seed; lưu dự đoán của từng ảnh; chẩn đoán vì sao int8 tụt; chia lại dữ liệu theo nhóm quả; Grad-CAM. Việc chọn cấu hình dựa trên các số này.")
    bullet("Edge Impulse giữ vai trò kiểm chứng chéo: cùng dữ liệu, cùng cấu hình, một công cụ khác huấn luyện và lượng tử hoá. Nếu hai bên cho cùng kết luận thì kết luận không phụ thuộc vào mã của nhóm.")
    bullet(f"Với cấu hình chính (160×160, alpha 0,35), Edge Impulse báo int8 {pct(c5['ei']['test_int8'], 2)}, thấp hơn {pct(c5['may_lai']['int8'], 2)} của bản int8 trên máy tính. Khi lấy đúng file int8 của Edge Impulse về và chấm bằng cùng cách với mô hình trên máy tính "
           f"(cùng {D['n_test']} ảnh, co ảnh bilinear, lấy lớp có xác suất lớn nhất) thì nó cũng đạt {pct(c5['may_lai']['int8'], 2)}. Phần chênh là do cách chấm: Edge Impulse tính dự đoán có độ tin cậy dưới 0,6 là sai và co ảnh theo cách riêng. Hai mô hình int8 tương đương nhau.")
    bullet("Hai việc nằm ngoài phạm vi đề cương và được làm thêm: khảo sát MobileNetV3 (đề cương ghi không so sánh với kiến trúc khác) và cách sửa lớp đầu ra cho bản int8 (đề cương không đặt mục tiêu cải tiến thuật toán). "
           "Mô hình chính bàn giao vẫn là MobileNetV2 lượng tử hoá theo cách thông thường, đúng đề cương; kết luận chính không phụ thuộc vào hai việc làm thêm này.")

    h("Năm cấu hình bàn giao, huấn luyện lại trên Edge Impulse", 2)
    para(f"Mỗi cấu hình là một impulse riêng trong project {D['project']}; impulse đầu tiên (cấu hình chính) được giữ nguyên, không huấn luyện lại. Cài đặt giống nhau ở cả năm impulse: {D['cai_dat']}.")
    rows = []
    for x in D["cau_hinh"]:
        p = PC[x["ma"]]; e = x["ei"]; m = x.get("may_lai") or {}
        rows.append([f"alpha {x['alpha']:.2f}".replace(".", ",") + f" · {x['anh']}×{x['anh']}" + (" (*)" if x.get("gan_dung") else ""),
                     f"{pct(p['test_f32_tb'])} / {pct(p['test_int8_tb'])}",
                     f"{pct(e['val_f32'])} / {pct(e['val_int8'])}",
                     f"{pct(e['test_f32'])} / {pct(e['test_int8'])}",
                     f"{pct(m.get('f32'))} / {pct(m.get('int8'))}"])
    table(["Cấu hình", "Máy tính, Test (TB 3 seed)", "Edge Impulse, Validation", "Edge Impulse, Test (Edge Impulse báo)", "File của Edge Impulse chấm lại trên máy, Test"],
          rows, [3.2, 3.2, 3.2, 3.4, 3.6], size=10)
    caption(f"Bảng {bang}1. Accuracy float32 / int8 của năm cấu hình trên máy tính và trên Edge Impulse, {D['n_test']} ảnh kiểm tra. "
            "Cột Edge Impulse báo tính dự đoán dưới ngưỡng 0,6 là sai; cột cuối lấy lớp có xác suất lớn nhất. (*) cấu hình gần đúng, xem ghi chú bên dưới")
    bullet(f"Hiện tượng int8 tụt ở ảnh 96×96, alpha 0,35 lặp lại trên Edge Impulse: float32 {pct(c96['ei']['test_f32'])} nhưng int8 chỉ {pct(c96['ei']['test_int8'])} "
           f"(trên máy tính {pct(PC['V2a035_96']['test_f32_tb'])} và {pct(PC['V2a035_96']['test_int8_tb'])}). Đây là cài đặt mặc định của Edge Impulse cho MobileNetV2, nên lỗi này không phải do mã huấn luyện của nhóm.")
    for t in D["nhan_xet"]:
        bullet(t)
    bullet("(*) Edge Impulse chỉ có trọng số MobileNetV2 cho ảnh 96×96 với alpha 0,35 trở xuống và cho ảnh 160×160 với alpha 0,35 trở lên; không có trọng số cho ảnh 128×128 và cho alpha 0,50 ở 96×96. "
           "Hai cấu hình này được chạy bằng trọng số 160×160 cùng alpha với ảnh đầu vào nhỏ hơn, còn trên máy tính Keras có trọng số riêng cho từng kích thước. Vì vậy hai dòng này chỉ là gần đúng.")
    bullet("Những điểm khác nhau còn lại giữa hai bên: trên Edge Impulse mỗi cấu hình chỉ chạy một lần, số trên máy tính là trung bình 3 seed; Edge Impulse dùng lựa chọn không có lớp Dense cuối và có thêm 10 epoch tinh chỉnh, mô hình trên máy tính có lớp Dense 16 nơ-ron và không tinh chỉnh; "
           "Edge Impulse tách ngẫu nhiên 20% làm tập kiểm định nên Validation ở đó cao hơn Test. Vì vậy chỉ nên so xu hướng, không so từng phần mười điểm.")

    h("Ba bản int8 đã sửa lớp đầu ra, chấm trên Edge Impulse", 2)
    para(f"Cách sửa lớp đầu ra không làm được trong luồng huấn luyện thông thường của Edge Impulse, nên ba file int8 đã sửa được tải lên theo kiểu Bring Your Own Model vào một project riêng ({B['project']}), mỗi file một impulse. "
         f"{B['n_test']} ảnh kiểm tra được tải lên mục Testing và chấm bằng Model testing của Edge Impulse.")
    rows = []
    for ten, v in B["mo_hinh"].items():
        rows.append([f"{v['anh']}×{v['anh']}", pct(float(DS[ten]["test_accuracy"])), pct(v["acc_argmax"]), pct(v["acc_edge_impulse"]),
                     f"{v['ram_kb']:.0f}".replace(".", ","), f"{v['rom_kb']:.0f}", f"{v['ms_cortex_m4f']}"])
    table(["Ảnh vào", "Máy tính", "Edge Impulse, lấy lớp lớn nhất", "Edge Impulse báo (ngưỡng 0,6)", "RAM (KB)", "Flash (KB)", "Độ trễ (ms)"], rows, [1.8, 2.0, 3.0, 3.0, 2.0, 2.0, 2.2], size=10)
    caption(f"Bảng {bang}2. Ba bản int8 đã sửa (MobileNetV2 alpha 0,35) chấm trên Edge Impulse. RAM, flash, độ trễ là ước tính của Edge Impulse cho vi điều khiển Cortex-M4F 80 MHz, không phải điện thoại")
    b96 = B["mo_hinh"]["V2a035_96_int8_sua"]
    _lech = [abs(float(DS[t]["test_accuracy"]) - v["acc_argmax"]) * 100 for t, v in B["mo_hinh"].items()]
    bullet(f"Edge Impulse chạy được ba file này và cho kết quả gần với máy tính: khi cùng lấy lớp lớn nhất, lệch từ {min(_lech):.1f} đến {max(_lech):.1f} điểm".replace(".", ",") + " (Edge Impulse tự co ảnh theo cách của nó). "
           f"Bản 96×96 đã sửa đạt {pct(b96['acc_argmax'])}, so với {pct(c96['ei']['test_int8'])} của bản int8 96×96 do chính Edge Impulse lượng tử hoá.")
    bullet("Trang Deployment của project này có mục Run this model (quét mã QR hoặc Launch in browser) để chạy mô hình bằng camera điện thoại. Mình chưa thử mục này trên điện thoại; đó là phần của SV3.")
    bullet("Việc tải lên chỉ kiểm tra rằng file chạy được và cho đúng kết quả trên một công cụ khác. Nó không thay cho việc đo RAM và độ trễ trên điện thoại.")
