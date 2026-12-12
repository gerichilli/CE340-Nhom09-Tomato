"""Muc "Kiem chung bo sung: chia theo nhom qua, sua int8 96x96, mo hinh nhin vao dau"
dung chung cho 04, 05 va 11.  Doc so tu ket_qua/{chia_theo_qua, go_loi_int8, grad_cam} (do 12-16 tao ra)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__)); KQ = os.path.join(HERE, os.environ.get("KQ", "ket_qua"))


def pct(x, d=1):
    return f"{float(x) * 100:.{d}f}%".replace(".", ",")


def so_lieu():
    C = json.load(open(os.path.join(KQ, "chia_theo_qua", "ket_qua_huan_luyen.json")))
    S = json.load(open(os.path.join(KQ, "go_loi_int8", "sua_lop_dau_ra.json")))
    G = json.load(open(os.path.join(KQ, "go_loi_int8", "V2a035_96", "giu_float.json")))
    N = json.load(open(os.path.join(KQ, "grad_cam", "ket_qua.json")))
    return C, S, G, N


def tom_tat():
    """Ba cau ngan de chen vao phan tom tat cua cac bao cao."""
    C, S, G, N = so_lieu(); s96 = S["V2a035_96"]; dn = N["doi_nen"]["ket_qua"]
    return [
        f"Khi chia lại dữ liệu theo nhóm quả (cùng một quả không nằm ở hai tập), accuracy kiểm tra của cấu hình được chọn là {pct(C['G']['test_float32_tb'])} (float32) và {pct(C['G']['test_int8_tb'])} (int8); với cách chia khó nhất là {pct(C['K']['test_float32_tb'])} và {pct(C['K']['test_int8_tb'])}. Con số theo cách chia theo ảnh ({pct(C['CU']['test_float32_tb'])}) là cận trên.",
        f"Bản int8 của MobileNetV2 0,35 ảnh 96×96 đã sửa được: huấn luyện lại riêng lớp đầu ra trên đặc trưng của mạng nền int8 đưa accuracy kiểm tra từ {pct(s96['test_int8_truoc_tb'])} lên {pct(s96['test_int8_sau_tb'])} (trung bình 3 seed), dung lượng không đổi.",
        f"Mô hình có phụ thuộc nền ảnh: chỉ riêng màu viền ảnh đã đoán đúng nhãn {pct(N['chi_mau_vien']['accuracy'], 0)}; đổi nền sáng sang nền đỏ làm accuracy trên {N['doi_nen']['so_anh']} ảnh thử từ {pct(dn['goc (trang)']['accuracy'])} còn {pct(dn['do']['accuracy'])}.",
    ]


def them(h, para, bullet, table, caption, tieu_de, bang, muc_con=None):
    """tieu_de: tieu de muc; bang: so bang dau tien; muc_con: tien to danh so muc con (vd '8.' hoac '12.')."""
    C, S, G, N = so_lieu(); cu, g, k = C["CU"], C["G"], C["K"]; s96, s160 = S["V2a035_96"], S["V2a035_160"]
    gc = N["grad_cam"]; dn = N["doi_nen"]["ket_qua"]; che = N["che"]; mc = muc_con or ""
    h(tieu_de)
    para("Phần này làm sau khi đối chiếu cách làm của nhóm với các bài báo (Waseem 2025 chia tập theo quả; Nagel 2021 có quy trình gỡ lỗi lượng tử hoá theo từng tầng; Quach 2023 dùng Grad-CAM để xem mô hình nhìn vào đâu). Bản đầy đủ có hình nằm ở file Nhom09_SV2_HaMi_Doi_chieu_bai_bao_va_cai_thien.docx.")

    h(f"{mc}1. Chia lại dữ liệu theo nhóm quả", 2)
    para("Bộ dữ liệu không có mã quả, nên ảnh cùng lớp được gom thành nhóm bằng đặc trưng ImageNet của MobileNetV2, rồi chia 70/15/15 theo nhóm. Cách G gom các ảnh gần giống nhau (cùng một quả ở góc khác). Cách K gom thành 60 cụm mỗi lớp và đưa cả cụm vào một tập, nên tập kiểm tra gồm kiểu ảnh mô hình chưa thấy. Cấu hình được chọn (C5) được huấn luyện lại với 3 seed cho mỗi cách.")
    f = lambda v, t: f"{pct(v[t + '_tb'])} ({pct(v[t + '_min'])[:-1]}–{pct(v[t + '_max'])})"
    table(["Cách chia", "1-NN không huấn luyện", "float32", "int8"],
          [[n, pct(v["1nn_test"]), f(v, "test_float32"), f(v, "test_int8")] for n, v in
           (("Theo ảnh (cách đang dùng)", cu), ("G: theo nhóm ảnh gần giống", g), ("K: theo cụm (khó nhất)", k))], [5.2, 3.4, 3.8, 3.8], size=10.5)
    caption(f"Bảng {bang}. Accuracy kiểm tra của C5 theo cách chia (trung bình 3 seed, trong ngoặc là thấp nhất–cao nhất)")
    para(f"Cột 1-NN là cách đoán không cần huấn luyện: lấy nhãn của ảnh huấn luyện giống nhất. Với cách chia theo ảnh, 1-NN đạt {pct(cu['1nn_test'])}, tức gần như ảnh kiểm tra nào cũng có ảnh gần giống trong tập huấn luyện. Với hai cách chia mới con số này còn {pct(g['1nn_test'])} và {pct(k['1nn_test'])}. Khi báo cáo nên dùng khoảng {pct(k['test_float32_tb'], 0)}–{pct(g['test_float32_tb'], 0)} cho float32. Việc gom nhóm dựa trên độ giống của ảnh nên không chắc tách đúng từng quả.")

    h(f"{mc}2. Gỡ lỗi int8 ở ảnh 96×96 theo từng tầng và sửa", 2)
    gf = lambda n: pct(G["giu_float"][n]["val"])
    table(["Tầng giữ ở dạng số thực", "Accuracy kiểm định"],
          [["Không giữ tầng nào (int8 hết)", pct(G["val_int8_het"])], ["5 tầng đầu", gf("5 tang dau")], ["10 tầng đầu", gf("10 tang dau")],
           ["20 tầng cuối", gf("20 tang cuoi")], ["Mô hình số thực", pct(G["val_float"])]], [8, 5], size=10.5)
    caption(f"Bảng {bang + 1}. MobileNetV2 0,35 ảnh 96×96: accuracy kiểm định khi giữ một số tầng ở dạng số thực (seed 42)")
    c1, c2 = s96["42"]["cm_truoc"], s96["42"]["cm_sau"]
    para(f"Giữ 10 tầng đầu ở dạng số thực thì accuracy trở lại ngang mức số thực; giữ 20 tầng cuối không có tác dụng. Lỗi vì vậy sinh ra ở phần đầu mạng nền. Lỗi có hướng: ở seed 42 có {c1[0][1]} trong {sum(c1[0])} ảnh Ripe bị đoán thành Rotten.")
    para("Cách sửa: giữ nguyên mạng nền, chạy mạng nền int8 trên tập huấn luyện để lấy đặc trưng, rồi huấn luyện lại lớp đầu ra trên các đặc trưng đó. Mô hình cuối vẫn int8 toàn bộ và cùng dung lượng.")
    table(["Cấu hình", "float32", "int8 trước", "int8 sau"],
          [[n, pct(v["test_float_tb"]), pct(v["test_int8_truoc_tb"]), pct(v["test_int8_sau_tb"])] for n, v in
           (("MobileNetV2 0,35, 96×96", s96), ("MobileNetV2 0,35, 128×128", S.get("V2a035_128")), ("MobileNetV2 0,35, 160×160", s160)) if v and "test_int8_sau_tb" in v], [6, 3, 3, 3], size=10.5)
    caption(f"Bảng {bang + 2}. Accuracy kiểm tra trước và sau khi huấn luyện lại lớp đầu ra (trung bình 3 seed, cách chia theo ảnh)")
    para(f"Sau khi sửa, số ảnh Ripe bị đoán thành Rotten ở seed 42 còn {c2[0][1]}. Giới hạn: chưa so được với huấn luyện có lượng tử hoá đầy đủ (QAT) vì thư viện không chạy với Keras 3; mới thử trên một kiến trúc; chưa rõ vì sao riêng 96×96 bị nặng. Các bản đã sửa (đuôi _int8_sua) đã được đưa vào mo_hinh/ung_vien_thiet_bi_bien/ để SV3 đo; mô hình chính trong mo_hinh/ vẫn là C5 chưa sửa.")

    h(f"{mc}3. Mô hình nhìn vào quả hay nhìn vào nền", 2)
    cv = N["chi_mau_vien"]
    table(["Phép kiểm tra (mô hình cùng cấu hình C5, float32, tập kiểm tra)", "Kết quả"], [
        ["Ảnh gốc", pct(N["test_goc"]["accuracy"])],
        ["Chỉ dùng màu viền ảnh, không dùng mô hình", f"{pct(cv['accuracy'])} (đoán bừa: {pct(cv['doan_bua_lop_dong_nhat'])})"],
        ["Grad-CAM: phần chú ý nằm ở vùng giữa ảnh", f"{pct(gc['ti_le_chu_y_o_giua'])} (trải đều: 36%)"],
        ["Che viền ảnh bằng màu xám, giữ quả", pct(che["che_vien_xam"]["accuracy"])],
        ["Che giữa ảnh bằng màu xám, chỉ còn nền", f"{pct(che['che_giua_xam']['accuracy'])} (recall Unripe {pct(che['che_giua_xam']['recall']['Unripe'], 0)})"],
        [f"Đổi nền sáng thành nền đen ({N['doi_nen']['so_anh']} ảnh)", f"{pct(dn['goc (trang)']['accuracy'])} → {pct(dn['den']['accuracy'])}"],
        ["Đổi nền sáng thành nền đỏ", f"{pct(dn['goc (trang)']['accuracy'])} → {pct(dn['do']['accuracy'])}"],
    ], [9.5, 6.5], size=10.5)
    caption(f"Bảng {bang + 3}. Các phép kiểm tra sự phụ thuộc vào nền ảnh")
    para("Mô hình chủ yếu nhìn vào quả, nhưng vẫn dùng nền: khi chỉ còn nền nó vẫn nhận ra gần hết ảnh Unripe, và đổi màu nền làm accuracy giảm. Ứng dụng trên điện thoại sẽ kém hơn khi chụp trên nền lạ. Mặt nạ nền tách bằng ngưỡng màu nên chỉ thay được một phần nền; các con số cho biết có phụ thuộc, chưa đo chính xác mức độ.")
