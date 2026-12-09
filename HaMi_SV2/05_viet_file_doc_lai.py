"""
CE340 - Nhom 09 - SV2: tao file Word "doc lai" - trinh bay cach lam, ket qua va phan tich.
Chay:  ~/.venvs/ce340/bin/python 05_viet_file_doc_lai.py
"""
import os, json, csv
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
KQ = os.path.join(HERE, "ket_qua")
CLASSES = ["Ripe", "Rotten", "Unripe"]
clean = json.load(open(os.path.join(KQ, "du_lieu", "thong_ke.json")))
DG = json.load(open(os.path.join(KQ, "danh_gia_sv1", "kiem_tra.json")))
HT = json.load(open(os.path.join(KQ, "danh_gia_sv1", "huan_luyen_thu.json")))
best = json.load(open(os.path.join(HERE, "mo_hinh", "cau_hinh_duoc_chon.json")))
rows = list(csv.DictReader(open(os.path.join(KQ, "huan_luyen", "tong_hop.csv"))))
EI = json.load(open(os.path.join(KQ, "edge_impulse", "ket_qua_edge_impulse.json")))
EIL = json.load(open(os.path.join(KQ, "edge_impulse", "danh_gia_lai_tren_may.json")))
RS = json.load(open(os.path.join(KQ, "edge_impulse", "thu_kieu_co_anh.json")))
B = best["name"]; f32, i8 = best["float32"], best["int8"]


def pct(x, d=2):
    return f"{100 * float(x):.{d}f}".replace(".", ",") + "%"


def num(x, d=1):
    return f"{float(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


TBB = json.load(open(os.path.join(KQ, "thiet_bi_bien", "tong_hop.json")))
_v3 = [r for r in TBB if r["kien_truc"].startswith("MobileNetV3")]; _dat = [r for r in TBB if r["dat_muc_tieu"]]
_tb = {r["cau_hinh"]: r for r in TBB}
_v3f = f"{pct(min(r['test_f32_tb'] for r in _v3), 0)[:-1]}–{pct(max(r['test_f32_tb'] for r in _v3), 0)}"
_v3i = f"{pct(min(r['test_int8_tb'] for r in _v3), 0)[:-1]}–{pct(max(r['test_int8_tb'] for r in _v3), 0)}"
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(13)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for s in doc.sections:
    s.left_margin = Cm(3); s.right_margin = Cm(2); s.top_margin = Cm(2); s.bottom_margin = Cm(2)


def para(text="", bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(6)
    return p


def h(text, level=1):
    p = para(text, bold=True, size=14 if level == 1 else 13)
    p.paragraph_format.space_before = Pt(12 if level == 1 else 6); p.paragraph_format.keep_with_next = True
    _n[0] = 0


def bullet(text, lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if lead:
        p.add_run(lead + " ").bold = True
    p.add_run(text); p.paragraph_format.space_after = Pt(3)


_n = [0]


def step(text):
    _n[0] += 1
    p = doc.add_paragraph(); p.add_run(f"{_n[0]}. ").bold = True; p.add_run(text)
    p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.6); p.paragraph_format.space_after = Pt(3)


def table(header, data, widths=None, size=11):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, x in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""
        r = c.paragraphs[0].add_run(str(x)); r.bold = True; r.font.size = Pt(size)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in data:
        cells = t.add_row().cells
        for i, x in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(x)); r.font.size = Pt(size)
            if i and len(str(x)) < 25:
                cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def caption(text):
    para(text, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)


def figure(path, width, text):
    doc.add_picture(path, width=Cm(width)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(text)


# ============================================================
para("ĐỒ ÁN CE340 – NHÓM 09 – NHẬN DẠNG VÀ PHÂN LOẠI CÀ CHUA", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
para("TÀI LIỆU ĐỌC LẠI: CÁCH LÀM, KẾT QUẢ VÀ PHÂN TÍCH PHẦN HUẤN LUYỆN MÔ HÌNH", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=15)
para("Phần việc của SV2 – Vũ Thị Hà Mi (25210299) · thực hiện 28/11–01/12/2026, số liệu trên bộ dữ liệu do SV1 làm sạch", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

h("1. Đọc nhanh")
R = {r["cau_hinh"]: r for r in rows}
CC = json.load(open(os.path.join(KQ, "huan_luyen", "cach_chon.json")))
_c14 = [R[c] for c in ("C1", "C2", "C3", "C4")]
_i96 = f"{pct(min(float(r['test_acc_int8']) for r in _c14), 0)}–{pct(max(float(r['test_acc_int8']) for r in _c14), 0)}"
_f96 = f"{pct(min(float(r['test_acc_f32']) for r in _c14), 0)}–{pct(max(float(r['test_acc_f32']) for r in _c14), 0)}"
_tut_may = num(100 * (f32['test']['accuracy'] - i8['test']['accuracy']))
_tut_ei = num(100 * (EI['testing']['float32']['accuracy'] - EI['testing']['int8']['accuracy']))
bullet(f"Dữ liệu: dùng bộ Tomato v4 do SV1 làm sạch, còn {num(clean['tong_sach'], 0)} trên {num(clean['tong_goc'], 0)} ảnh, chia 70/15/15. Bộ mình tự làm sạch trước đó đã bỏ, toàn bộ mô hình được huấn luyện lại trên bộ của SV1.")
bullet(f"MobileNetV2 với ảnh 160×160, alpha 0,35 đạt mục tiêu của đề cương (khoảng 90%) ở cả hai phiên bản: trên máy tính float32 {pct(f32['test']['accuracy'])}, int8 {pct(i8['test']['accuracy'])}; trên Edge Impulse float32 {pct(EI['testing']['float32']['accuracy'])}, int8 {pct(EI['testing']['int8']['accuracy'])}.")
bullet(f"Với ảnh 96×96 và alpha 0,35 (cấu hình mặc định của Edge Impulse), bản float32 vẫn đạt {_f96} nhưng bản int8 tụt còn {_i96}. Đây là lý do chọn ảnh 160×160.")
bullet("Lỗi còn lại gần như chỉ nằm ở cặp Ripe và Rotten. Lớp Unripe hầu như không bị nhầm.")
bullet(f"Bản int8 nhỏ hơn float32 khoảng {num(f32['size_kb'] / i8['size_kb'])}–{num(EIL['float32']['size_kb'] / EIL['int8']['size_kb'])} lần; accuracy kém float32 {_tut_may} điểm phần trăm trên máy tính và {_tut_ei} điểm trên Edge Impulse.")
bullet("Tập kiểm tra vẫn chứa ảnh của những quả đã có trong tập huấn luyện (chụp góc khác), nên các con số trên cao hơn khả năng thật với quả mới (mục 3.3); mục 8 đo lại bằng cách chia theo nhóm quả.")
bullet(f"Khảo sát bổ sung cho thiết bị biên (mục 7): trong 12 cấu hình × 3 seed, {len(_dat)} cấu hình có bản int8 đạt 90% ở cả 3 seed, tất cả là MobileNetV2. MobileNetV3 Small float32 đạt {_v3f} nhưng int8 chỉ còn {_v3i}. MobileNetV2 0,35 ảnh 128×128 là lựa chọn nhẹ hơn cấu hình đang dùng mà int8 vẫn đạt {pct(_tb['V2a035_128']['test_int8_tb'], 1)}.")
import muc_cai_thien, muc_edge_impulse
bullet(muc_edge_impulse.tom_tat() + " (mục 12)")
for _t in muc_cai_thien.tom_tat():
    bullet(_t + " (mục 8)")
bullet("Chưa làm: đo RAM và độ trễ trên điện thoại (SV3), đánh giá trên bộ dữ liệu độc lập (SV4), rà nhãn bằng mắt.")

h("2. Nhiệm vụ của SV2 và tình trạng")
table(["Việc trong đề cương", "Tình trạng", "Kết quả nằm ở đâu"], [
    ["Làm quen Edge Impulse, MobileNetV2 (tuần 3)", "Đã có trong báo cáo tuần 3", "Báo cáo tuần 3"],
    ["Chạy thử quy trình trên Edge Impulse (tuần 4)", "Xong", "Project Tomato-Nhom09-CE340"],
    ["Huấn luyện MobileNetV2 bằng transfer learning trên Edge Impulse (tuần 5)", "Xong: năm cấu hình trên Edge Impulse, và trên máy tính để thử nhiều cấu hình", "ket_qua/huan_luyen, ket_qua/edge_impulse, mục 12"],
    ["Điều chỉnh learning rate, số epoch, kích thước ảnh", "Xong, 7 cấu hình trên máy tính; kích thước ảnh và alpha chạy lại trên Edge Impulse", "ket_qua/huan_luyen/tong_hop.csv"],
    ["Xuất hai phiên bản float32 và int8, lượng tử hoá int8 trên Edge Impulse", "Xong: mô hình chính có 4 file .tflite (2 từ máy tính, 2 từ Edge Impulse); bốn cấu hình còn lại cũng có đủ hai bản từ Edge Impulse", "mo_hinh/, ket_qua/edge_impulse/"],
    ["Ngoài đề cương (làm thêm)", "Khảo sát MobileNetV3; sửa lớp đầu ra cho int8; chia lại theo nhóm quả; kiểm tra nền ảnh", "Mục 7, 8"],
    ["Viết phần huấn luyện trong báo cáo", "Xong bản nháp", "Nhom09_SV2_HaMi_Phan_huan_luyen.docx"],
    ["Dữ liệu: nhận bộ SV1 làm sạch, kiểm tra lại độc lập", "Xong, đã huấn luyện lại trên bộ này", "Dataset_clean/, ket_qua/danh_gia_sv1"],
], [6.2, 5.0, 5.0], size=10.5)
caption("Bảng 1. Đối chiếu nhiệm vụ SV2 trong đề cương với phần đã làm")

h("3. Bước 1 – Dữ liệu: bộ do SV1 làm sạch")
h("3.1. Vì sao đổi bộ dữ liệu", 2)
para("Lúc đầu mình tự làm sạch bộ Tomato v4 để không phải chờ. Ngày 30/11 SV1 giao bộ đã làm sạch chính thức, nên mình bỏ bộ tự làm, "
     "dùng bộ của SV1 (thư mục Dataset_clean) và huấn luyện lại toàn bộ. Mọi số liệu trong tài liệu này là trên bộ của SV1. "
     "Kết quả trên bộ cũ được lưu ở HaMi_SV2/luu_tru_bo_cu/ để đối chiếu.")
h("3.2. SV1 đã làm sạch như thế nào", 2)
ld = clean["ly_do_loai"]
step(f"Bộ gốc có {num(clean['tong_goc'], 0)} ảnh 224×224, ba lớp Ripe, Rotten, Unripe, mỗi lớp 2.500 ảnh.")
step(f"Bỏ {ld.get('exact_duplicate', 0)} ảnh trùng hoàn toàn.")
step(f"Bỏ {ld.get('near_or_source_duplicate', 0)} ảnh gần trùng hoặc cùng ảnh nguồn. Gần trùng nghĩa là perceptual hash khác không quá {clean['nguong']['phash']} bit và SSIM từ {str(clean['nguong']['ssim']).replace('.', ',')} trở lên, so ở {clean['so_huong_so_sanh']} hướng xoay và lật.")
step("Giữ nguyên nhãn, chia lại 70/15/15 với seed 42. Mỗi ảnh đều có dòng ghi trong manifest.csv (giữ hay loại, lý do, mã SHA-256).")
data = []
for sp, sp2, name in (("train", "train", "Huấn luyện"), ("valid", "val", "Kiểm định"), ("test", "test", "Kiểm tra")):
    g, s2 = clean["goc"][sp], clean["sach"][sp2]
    data.append([name] + [f"{g[c]} → {s2[c]}" for c in CLASSES] + [f"{sum(g.values())} → {sum(s2.values())}"])
tg = {c: sum(clean["goc"][sp][c] for sp in clean["goc"]) for c in CLASSES}
ts = {c: sum(clean["sach"][sp][c] for sp in clean["sach"]) for c in CLASSES}
data.append(["Tổng"] + [f"{tg[c]} → {ts[c]}" for c in CLASSES] + [f"{sum(tg.values())} → {sum(ts.values())}"])
table(["Tập", "Ripe", "Rotten", "Unripe", "Tổng"], data, [3, 3.2, 3.2, 3.2, 3.4])
caption("Bảng 2. Số ảnh trong bộ gốc → trong bộ đã làm sạch (hai bộ chia tập khác nhau)")
bullet(f"Lớp Unripe mất {tg['Unripe'] - ts['Unripe']} ảnh nên bộ dữ liệu không còn cân bằng (Ripe {ts['Ripe']}, Rotten {ts['Rotten']}, Unripe {ts['Unripe']}). Mình dùng trọng số lớp khi huấn luyện để bù, không cắt bớt hai lớp kia.")
h("3.3. Mình kiểm tra lại bộ này và thấy gì", 2)
para("Trước khi dùng, mình kiểm tra độc lập bằng script 08_danh_gia_dataset_sv1.py và huấn luyện thử bằng script 09.")
bullet(f"{num(DG['so_anh'], 0)} ảnh, không ảnh hỏng, tất cả 224×224 RGB. File trên đĩa khớp 100% với manifest. Không còn ảnh trùng hoàn toàn, không ảnh nguồn nào nằm ở hai tập, không ảnh nào bị đổi nhãn.", "Đạt:")
bullet("Các cặp ảnh giống nhau nhưng khác nhãn mình đã xem bằng mắt, đều là hai quả khác nhau trên nền trắng.", "Nhãn:")
_h = HT["SV1"]; _c = HT["SV2"]
bullet(f"Cùng cấu hình, 3 seed: bộ SV1 cho test int8 {pct(_h['int8_test']['tb'], 1)}, bộ mình tự làm trước đó cho {pct(_c['int8_test']['tb'], 1)}. Chênh lệch nằm trong dao động giữa các seed, hai bộ tương đương.", "So với bộ cũ:")
bullet(f"Cùng một quả chụp góc khác, hoặc bản lật/xoay, vẫn nằm ở cả tập huấn luyện và tập kiểm tra. Chỉ lấy nhãn của ảnh huấn luyện giống nhất, không cần huấn luyện, đã đúng {pct(_h['seeds'][0]['acc_1NN_dac_trung_ImageNet'], 1)} trên tập kiểm tra. Vì vậy accuracy đo trên tập kiểm tra này cao hơn khả năng thật với quả mới. Bộ mình tự làm cũng có điểm yếu này ({pct(_c['seeds'][0]['acc_1NN_dac_trung_ImageNet'], 1)}), đây là giới hạn của nguồn Tomato v4.", "Điểm yếu 1:")
_nen = _h["nen_theo_lop"]
bullet(f"Nền ảnh lệch theo lớp. Ảnh nền trắng: Ripe {_nen['Ripe']['trang']}, Rotten {_nen['Rotten']['trang']}, Unripe {_nen['Unripe']['trang']}. Ảnh nền đen: Ripe {_nen['Ripe']['den']}, Rotten {_nen['Rotten']['den']}, Unripe {_nen['Unripe']['den']}. Mô hình có thể học nền thay vì học quả; quả chín trên nền trắng là trường hợp nên thử khi đánh giá.", "Điểm yếu 2:")
figure(os.path.join(KQ, "danh_gia_sv1", "cap_khac_tap_giong_nhat.jpg"), 15.5, "Hình 1. Các cặp ảnh giống nhau nhất nằm ở hai tập khác nhau trong bộ đã làm sạch (mỗi cặp: trái và phải)")

h("4. Bước 2 – Huấn luyện trên máy tính")
h("4.1. Vì sao huấn luyện trên máy tính trước", 2)
para("Edge Impulse giới hạn thời gian mỗi job và mỗi lần chạy mất nhiều phút. Huấn luyện trên máy tính bằng TensorFlow cho phép thử nhiều cấu hình "
     "trong vài phút, lưu lại toàn bộ số liệu, rồi chỉ mang cấu hình tốt nhất lên Edge Impulse chạy lại. Mô hình trên máy tính được dựng giống khối "
     "Transfer Learning (Images) của Edge Impulse.")
h("4.2. Các khái niệm dùng trong phần này", 2)
bullet("lấy MobileNetV2 đã học sẵn trên ImageNet, giữ nguyên (đóng băng) phần trích đặc trưng, chỉ huấn luyện lớp phân loại mới cho 3 lớp cà chua. Nhờ vậy vài nghìn ảnh là đủ.", "Transfer learning:")
bullet("hệ số độ rộng của MobileNetV2. Alpha 0,35 nghĩa là mỗi lớp chỉ có 35% số kênh so với bản đầy đủ, nên mô hình nhỏ và nhanh hơn.", "Alpha:")
bullet("mở lại một phần mô hình nền và huấn luyện tiếp với learning rate rất nhỏ sau khi lớp phân loại đã ổn.", "Fine-tune:")
bullet("phiên bản gốc, trọng số là số thực 32 bit.", "float32:")
bullet("phiên bản lượng tử hoá, trọng số và phép tính đổi sang số nguyên 8 bit. File nhỏ hơn và chạy nhanh hơn trên thiết bị yếu, đổi lại có thể mất một ít độ chính xác.", "int8:")
bullet("tập kiểm định dùng để chọn cấu hình; tập kiểm tra chỉ dùng để báo kết quả cuối, không dùng để chọn.", "Kiểm định và kiểm tra:")
h("4.3. Cài đặt chung", 2)
bullet("Đầu ra: Global Average Pooling → Dense 16 nơ-ron → Dropout 0,1 → Dense 3 lớp (softmax).")
bullet("Adam, batch 32, giữ trọng số ở epoch có val_loss thấp nhất, seed 42.")
bullet("Tăng cường dữ liệu chỉ trên tập huấn luyện: lật, xoay, phóng to/thu nhỏ, đổi độ sáng.")
cw = best["class_weight"]
bullet("Trọng số lớp: " + ", ".join(f"{c} {str(cw[c]).replace('.', ',')}" for c in CLASSES) + " (lớp ít ảnh được tính nặng hơn).")
bullet("int8: lượng tử hoá sau huấn luyện, dùng 300 ảnh huấn luyện để hiệu chỉnh.")
h("4.4. Bảy cấu hình đã thử", 2)
data = []
for r in rows:
    data.append([r["cau_hinh"] + (" ✔" if r["chon"] else ""), f"{r['anh']}×{r['anh']}", r["alpha"].replace(".", ","), str(float(r["lr"])).replace(".", ","), r["epoch"],
                 r["fine_tune"] if r["fine_tune"] != "0" else "–", pct(r["val_acc_f32"], 1), pct(r["val_acc_int8"], 1), pct(r["test_acc_f32"], 1), pct(r["test_acc_int8"], 1),
                 num(r["kb_f32"], 0), num(r["kb_int8"], 0)])
table(["Cấu hình", "Ảnh", "Alpha", "LR", "Epoch", "Fine-tune", "Val f32", "Val int8", "Test f32", "Test int8", "KB f32", "KB int8"],
      data, [1.7, 1.6, 1.2, 1.4, 1.2, 1.3, 1.4, 1.4, 1.4, 1.4, 1.3, 1.2], size=10)
caption("Bảng 3. Accuracy của 7 cấu hình trên tập kiểm định (Val) và kiểm tra (Test); ✔ là cấu hình được chọn")
h("4.5. Đọc bảng này như thế nào", 2)
bullet(f"Cột Test f32 nằm trong khoảng {pct(min(float(r['test_acc_f32']) for r in rows), 1)} đến {pct(max(float(r['test_acc_f32']) for r in rows), 1)}. Với float32, cấu hình nào cũng vượt mục tiêu 90%; tăng epoch, fine-tune hay đổi learning rate chỉ thay đổi 1–2 điểm.", "Float32 không kén cấu hình.")
bullet(f"C1–C4 dùng ảnh 96×96, alpha 0,35: int8 chỉ còn {_i96}. Bốn cấu hình này khác nhau về epoch, learning rate và fine-tune, nhưng int8 đều hỏng như nhau, nên nguyên nhân không nằm ở các tham số đó.", "Int8 rất kén kích thước ảnh.")
bullet(f"C5 và C6 chỉ đổi ảnh lên 160×160 thì int8 lên {pct(R['C5']['test_acc_int8'], 1)} và {pct(R['C6']['test_acc_int8'], 1)}. C7 giữ ảnh 96×96 nhưng tăng alpha lên 0,5 thì int8 được {pct(R['C7']['test_acc_int8'], 1)}, đổi lại file to gấp rưỡi.", "Hai cách cứu int8.")
bullet(f"Yêu cầu của đề tài là cả hai phiên bản đều dùng được, nên tiêu chí chọn là accuracy kiểm định của phiên bản yếu hơn. {CC['diem_cao_nhat']} (có fine-tune) có điểm cao nhất, {pct(CC['diem'][CC['diem_cao_nhat']], 1)}; {B} được {pct(CC['diem'][B], 1)}, thấp hơn {num(100 * (CC['diem'][CC['diem_cao_nhat']] - CC['diem'][B]))} điểm. "
       f"Chênh lệch dưới 1 điểm nằm trong dao động giữa các seed (mục 7), nên mình đặt quy tắc: trong các cấu hình cách điểm cao nhất không quá 1 điểm thì chọn cấu hình đơn giản nhất. {B} không cần fine-tune và huấn luyện nhanh gấp đôi. Mô hình C6 vẫn được lưu trong ket_qua/huan_luyen/C6 nếu nhóm muốn dùng.", f"Vì sao chọn {B}.")
bullet("Trên bộ dữ liệu cũ mình đã kiểm tra và loại trừ lỗi công cụ: file int8 có lượng tử theo kênh và đã gộp BatchNorm đúng; đổi cách chuẩn hoá đầu vào, tăng số ảnh hiệu chỉnh, đổi kiểu lớp đầu ra đều cho kết quả tương tự. Nguyên nhân sâu hơn (vì sao 96×96 nhạy với lượng tử hoá) mình chưa xác định được.", "Điều chưa giải thích được.")
h(f"4.6. Kết quả của cấu hình {B}", 2)
figure(os.path.join(KQ, "huan_luyen", B, "curves.png"), 15, f"Hình 2. Accuracy và loss theo epoch của {B}")
para("Đường validation đi ngang từ khoảng epoch 8–10, đường train còn nhích lên chậm; khoảng cách giữa hai đường nhỏ (khoảng 1 điểm accuracy). Chưa thấy overfitting rõ và 20 epoch là đủ.")
data = []
for c in CLASSES:
    a, b2 = f32["test"]["per_class"][c], i8["test"]["per_class"][c]
    data.append([c] + [pct(a[k], 1) for k in ("precision", "recall", "f1-score")] + [pct(b2[k], 1) for k in ("precision", "recall", "f1-score")])
data.append(["Accuracy chung", "", pct(f32["test"]["accuracy"]), "", "", pct(i8["test"]["accuracy"]), ""])
table(["Lớp", "P f32", "R f32", "F1 f32", "P int8", "R int8", "F1 int8"], data, [3.4, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1])
caption(f"Bảng 4. Precision (P), recall (R), F1 từng lớp trên {best['n_test']} ảnh kiểm tra – mô hình huấn luyện trên máy tính")
t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, kind in enumerate(("float32", "int8")):
    t.rows[0].cells[i].paragraphs[0].add_run().add_picture(os.path.join(KQ, "huan_luyen", B, f"cm_{kind}.png"), width=Cm(7.5))
caption("Hình 3. Ma trận nhầm lẫn trên tập kiểm tra: float32 (trái), int8 (phải). Hàng là nhãn thật, cột là dự đoán")
cf, ci = f32["test"]["confusion_matrix"], i8["test"]["confusion_matrix"]
bullet(f"float32 sai {best['n_test'] - sum(cf[i][i] for i in range(3))} ảnh, int8 sai {best['n_test'] - sum(ci[i][i] for i in range(3))} ảnh trên {best['n_test']} ảnh.")
bullet(f"Gần hết lỗi là Ripe ↔ Rotten: float32 {cf[0][1]} + {cf[1][0]} ảnh, int8 {ci[0][1]} + {ci[1][0]} ảnh. Quả hỏng thường vẫn đỏ, chỉ khác ở vết thâm hoặc mốc, nên khi ảnh nhỏ hoặc vết hỏng nằm khuất thì dễ lẫn với quả chín.")
bullet(f"Lượng tử hoá làm tăng riêng lỗi Ripe bị đoán thành Rotten ({cf[0][1]} → {ci[0][1]} ảnh).")
bullet("Unripe khác hẳn về màu nên gần như không nhầm, dù ít ảnh nhất.")

h("5. Bước 3 – Chạy lại trên Edge Impulse")
h("5.1. Các bước đã làm", 2)
step("Tạo project riêng tư Tomato-Nhom09-CE340 (project cũ gerichilli-project-1 không bị đụng tới).")
step(f"Tải bộ dữ liệu sạch bằng script 03_tai_len_edge_impulse.py qua API của Edge Impulse: train + val vào Training ({num(EI['du_lieu']['training'], 0)} ảnh), test vào Testing ({EI['du_lieu']['testing']} ảnh), không lỗi. Trước đó phải xoá dữ liệu của bộ cũ trong Dashboard → Danger zone, vì API key của project không có quyền xoá.")
step("Create impulse: Image data 160×160, Resize mode Squash → khối Image → khối Transfer Learning (Images).")
step("Khối Image: Color depth RGB → Save parameters → Generate features.")
step("Khối Transfer learning: MobileNetV2 160x160 0.35 (no final dense layer, 0.1 dropout), 20 training cycles, learning rate 0,0005, bật Data augmentation, bật Auto-weight classes, validation 20%, huấn luyện trên CPU.")
step("Model testing: Classify all cho float32; bật thêm Test 'Quantized (int8)' model trong phần cài đặt rồi Classify all lần nữa.")
step("Tải hai file TensorFlow Lite (float32 và int8) từ Edge Impulse về ket_qua/edge_impulse.")
h("5.2. Kết quả do Edge Impulse báo", 2)
od = EI["on_device_uoc_tinh_cortex_m4f_80mhz"]
table(["Phiên bản", "Val accuracy", "Val loss", "Test accuracy", "RAM ước tính", "Flash ước tính", "Độ trễ ước tính"],
      [["float32", pct(EI["validation"]["float32"]["accuracy"], 1), num(EI["validation"]["float32"]["loss"], 2), pct(EI["testing"]["float32"]["accuracy"]), od["float32"]["peak_ram"], od["float32"]["flash"], f"{od['float32']['inferencing_ms']} ms"],
       ["int8", pct(EI["validation"]["int8"]["accuracy"], 1), num(EI["validation"]["int8"]["loss"], 2), pct(EI["testing"]["int8"]["accuracy"]), od["int8"]["peak_ram"], od["int8"]["flash"], f"{od['int8']['inferencing_ms']} ms"]],
      [2.1, 2.2, 1.8, 2.4, 2.4, 2.4, 2.7])
caption("Bảng 5. Kết quả trên Edge Impulse")
table(["Nhãn thật", "→ Ripe", "→ Rotten", "→ Unripe", "Uncertain"],
      [[f"{c} (float32)"] + [str(v).replace(".", ",") + "%" for v in EI["testing"]["float32"]["cm_pct"][i]] for i, c in enumerate(CLASSES)] +
      [[f"{c} (int8)"] + [str(v).replace(".", ",") + "%" for v in EI["testing"]["int8"]["cm_pct"][i]] for i, c in enumerate(CLASSES)],
      [4.2, 2.6, 2.6, 2.6, 2.6])
caption("Bảng 6. Ma trận nhầm lẫn trên tập Testing của Edge Impulse (phần trăm theo hàng)")
figure(os.path.join(KQ, "edge_impulse", "ei_model_testing_int8.jpg"), 14.5, "Hình 4. Trang Model testing của Edge Impulse, phiên bản int8")
bullet("RAM, flash và độ trễ ở Bảng 5 là ước tính cho vi điều khiển Cortex-M4F 80 MHz (thiết bị mặc định của Edge Impulse), không phải cho điện thoại. Điện thoại sẽ nhanh hơn nhiều; số đo thật là phần của SV3.")
bullet("Edge Impulse coi ảnh có độ tin cậy cao nhất dưới 0,6 là uncertain và tính là sai, nên accuracy của Edge Impulse chặt hơn cách tính thông thường một chút.")
bullet(f"Val accuracy của Edge Impulse ({pct(EI['validation']['float32']['accuracy'], 1)} với float32) cao hơn Test accuracy vì Edge Impulse tách ngẫu nhiên 20% Training làm tập kiểm định. Con số để so sánh là Test accuracy.")

h("6. So sánh và phân tích")
table(["", "Máy tính (C5)", "Edge Impulse"], [
    ["Lớp đầu ra", "Dense 16 + Dropout 0,1", "Không có lớp Dense, Dropout 0,1"],
    ["Ảnh dùng để học", f"{best['n_train']} (tập kiểm định {best['n_valid']} tách theo nhóm)", f"{num(EI['du_lieu']['training'], 0)}, Edge Impulse tự tách 20% ngẫu nhiên"],
    ["Test accuracy float32", pct(f32["test"]["accuracy"]), pct(EI["testing"]["float32"]["accuracy"])],
    ["Test accuracy int8", pct(i8["test"]["accuracy"]), pct(EI["testing"]["int8"]["accuracy"])],
    ["Kích thước file float32", f"{num(f32['size_kb'], 0)} KB", f"{num(EIL['float32']['size_kb'], 0)} KB"],
    ["Kích thước file int8", f"{num(i8['size_kb'], 0)} KB", f"{num(EIL['int8']['size_kb'], 0)} KB"],
    ["Ripe bị đoán thành Rotten (int8)", f"{ci[0][1]} / {sum(ci[0])} ảnh", f"{str(EI['testing']['int8']['cm_pct'][0][1]).replace('.', ',')}% ảnh Ripe"],
], [5.6, 5.3, 5.3])
caption(f"Bảng 7. Hai lần huấn luyện đặt cạnh nhau (cùng {best['n_test']} ảnh kiểm tra)")
bullet(f"Hai bên cho cùng một bức tranh: float32 khoảng 97%; int8 {pct(i8['test']['accuracy'], 1)} trên máy tính và {pct(EI['testing']['int8']['accuracy'], 1)} trên Edge Impulse, đều vượt mục tiêu 90%. Việc hai công cụ độc lập ra kết quả gần nhau làm kết quả đáng tin hơn.", "Kết quả nhất quán.")
bullet("Ở cả hai bên, lượng tử hoá chủ yếu làm tăng số ảnh Ripe bị đoán thành Rotten. Nếu ứng dụng thật coi trọng việc không vứt nhầm quả chín, đây là điểm cần cải thiện đầu tiên.", "Int8 yếu ở cùng một chỗ.")
bullet(f"Khi mình tự chấm lại hai file .tflite của Edge Impulse trên máy tính, accuracy thay đổi theo cách co ảnh từ 224 về 160: float32 từ {pct(min(v['float32'] for k, v in RS.items() if k != 'ghi_chu'), 1)} đến {pct(max(v['float32'] for k, v in RS.items() if k != 'ghi_chu'), 1)}, "
       f"int8 từ {pct(min(v['int8'] for k, v in RS.items() if k != 'ghi_chu'), 1)} đến {pct(max(v['int8'] for k, v in RS.items() if k != 'ghi_chu'), 1)}. "
       f"Chênh tới {num(100 * (max(v['int8'] for k, v in RS.items() if k != 'ghi_chu') - min(v['int8'] for k, v in RS.items() if k != 'ghi_chu')))} điểm ở bản int8 chỉ vì thuật toán co ảnh. SV3 cần để ý điểm này khi đưa mô hình lên điện thoại: ảnh camera phải được co theo cùng kiểu với lúc huấn luyện.", "Mô hình nhạy với cách co ảnh.")
bullet("Các nghiên cứu nhóm đã khảo sát trong đề cương báo 95–98% cho bài toán tương tự (Quach 2024: MobileNetV2 95,16%; Phan 2023: 97–98%, recall lớp hỏng thấp nhất). Kết quả của nhóm nằm trong cùng khoảng và cùng gặp khó ở lớp hỏng. Lưu ý các bài đó dùng dữ liệu và số lớp khác nên chỉ so được ở mức xu hướng.", "So với các bài báo.")

import muc_thiet_bi_bien
muc_thiet_bi_bien.them(h, para, lambda t: bullet(t), table, caption, figure, muc=7, bang=8, hinh=5, doc_lai=True)

muc_cai_thien.them(h, para, lambda t: bullet(t), table, caption, "8. Kiểm chứng bổ sung: chia theo nhóm quả, sửa int8 96×96, kiểm tra nền ảnh", bang=10, muc_con="8.")
_C, _S, _G, _N = muc_cai_thien.so_lieu(); _p1 = muc_cai_thien.pct

h("9. Câu hỏi có thể gặp khi báo cáo")
for q, a in [
    (f"Vì sao số ảnh giảm từ {num(clean['tong_goc'], 0)} xuống {num(clean['tong_sach'], 0)}?", f"Vì SV1 bỏ {num(clean['tong_goc'] - clean['tong_sach'], 0)} ảnh trùng hoặc gần trùng. Giữ chúng lại sẽ làm kết quả trên tập kiểm tra đẹp giả."),
    ("Vì sao đổi bộ dữ liệu giữa chừng?", "Bộ đầu là mình tự làm sạch để không phải chờ. Khi SV1 giao bộ chính thức, mình kiểm tra lại, thấy hai bộ tương đương về chất lượng, nên chuyển sang bộ của SV1 để cả nhóm dùng chung một bộ, và huấn luyện lại toàn bộ."),
    ("Vì sao không dùng luôn cách chia train/valid/test có sẵn của Roboflow?", "Vì cách chia đó để ảnh trùng và gần trùng nằm ở cả tập huấn luyện và tập kiểm tra."),
    ("Vì sao chọn ảnh 160×160 mà không phải 96×96 cho nhẹ?", f"Kích thước file hai bên gần như bằng nhau (cùng alpha 0,35). Ở 96×96 bản int8 chỉ còn {_i96}, ở 160×160 là {pct(R['C5']['test_acc_int8'], 0)}. Sau đó mình tìm được cách sửa bản 96×96 (mục 8.2, lên {_p1(_S['V2a035_96']['test_int8_sau_tb'])}), nhưng mô hình đã bàn giao vẫn là 160×160."),
    ("Int8 kém float32 bao nhiêu, có đáng không?", f"Kém {_tut_may} điểm trên máy tính và {_tut_ei} điểm trên Edge Impulse; đổi lại file nhỏ hơn 2,6–2,8 lần và Edge Impulse ước tính RAM giảm từ 1,1 MB xuống 400 KB."),
    ("Dữ liệu lệch lớp thì xử lý thế nào?", "Dùng trọng số lớp (Auto-weight classes trên Edge Impulse). Kết quả cho thấy lớp ít ảnh nhất (Unripe) vẫn có recall cao nhất."),
    ("Kết quả 97% có chắc dùng được ngoài thực tế không?", f"Chưa chắc. Khi chia lại để cùng một quả không nằm ở hai tập, float32 còn {_p1(_C['G']['test_float32_tb'])}, và với cách chia khó nhất là {_p1(_C['K']['test_float32_tb'])} (mục 8.1). Mô hình cũng phụ thuộc nền ảnh (mục 8.3). Phải chờ kết quả trên bộ dữ liệu độc lập của SV4 và thử camera thật của SV3."),
    ("Mô hình nhìn vào quả hay nhìn vào nền?", f"Chủ yếu nhìn vào quả: {_p1(_N['grad_cam']['ti_le_chu_y_o_giua'], 0)} sự chú ý theo Grad-CAM nằm ở vùng giữa ảnh. Nhưng nó vẫn dùng nền: đổi nền sáng sang nền đỏ làm accuracy từ {_p1(_N['doi_nen']['ket_qua']['goc (trang)']['accuracy'])} còn {_p1(_N['doi_nen']['ket_qua']['do']['accuracy'])}."),
    ("Vì sao không dùng MobileNetV3 cho mới hơn?", f"Đã thử MobileNetV3 Small. Bản float32 đạt {_v3f} nhưng bản int8, là bản chạy trên thiết bị biên, chỉ còn {_v3i}. MobileNetV2 giữ được accuracy sau lượng tử hoá."),
    ("Hướng mới của đề tài so với tài liệu tham khảo là gì?", "Chọn mô hình theo ràng buộc của thiết bị biên: so float32 với int8 trên nhiều kiến trúc, kích thước ảnh và nhiều seed, kèm chi phí tính toán. Ngoài ra nhóm khoanh được lỗi int8 ở ảnh 96×96 vào các tầng đầu, chỉ ra lỗi có hướng (Ripe thành Rotten) và sửa được bằng cách chỉ huấn luyện lại lớp đầu ra. Việc MobileNet dễ mất accuracy khi lượng tử hoá thì đã được biết từ trước (Krishnamoorthi 2018; Nagel 2021), nên điểm mới ở mức ứng dụng, không phải phương pháp mới."),
    ("Vì sao phải huấn luyện cả trên máy tính lẫn Edge Impulse?", "Máy tính để thử nhiều cấu hình, nhiều seed và giữ dự đoán từng ảnh; Edge Impulse là công cụ ghi trong đề cương, dùng để huấn luyện lại năm cấu hình đã chọn, kiểm chứng chéo và lấy ước tính RAM, flash, độ trễ. Hai bên cho cùng kết luận (mục 12)."),
    ("Edge Impulse báo int8 94,55%, máy tính báo 96,92%, mô hình nào tốt hơn?", "Tương đương. Lấy file int8 của Edge Impulse về chấm bằng cùng cách với mô hình trên máy tính thì cũng ra 96,92%. Số 94,55% thấp hơn vì Edge Impulse tính dự đoán dưới ngưỡng 0,6 là sai và co ảnh theo cách riêng."),
    ("MobileNetV3 và cách sửa int8 có trong đề cương không?", "Không. Đề cương ghi không so sánh kiến trúc khác và không cải tiến thuật toán. Hai việc này là làm thêm; mô hình chính bàn giao vẫn là MobileNetV2 lượng tử hoá theo cách thông thường."),
]:
    p = doc.add_paragraph(); p.add_run("Hỏi: " + q).bold = True; p.paragraph_format.space_after = Pt(0)
    para("Đáp: " + a)

h("10. Hạn chế và việc còn lại")
bullet("Tập kiểm tra cùng nguồn với tập huấn luyện; chưa có kết quả trên bộ dữ liệu độc lập (SV4).")
bullet("Các bảng ở mục 4 đến 7 dùng cách chia theo ảnh nên cao hơn khả năng thật với quả mới. Mục 8.1 đã đo lại bằng cách chia theo nhóm quả, nhưng nhóm được gom bằng độ giống của ảnh chứ không có mã quả; bộ dữ liệu chung của nhóm vẫn là cách chia của SV1.")
bullet("Nền ảnh lệch theo lớp và mô hình có dựa vào nền (mục 8.3). Chưa huấn luyện lại với tăng cường nền để khắc phục.")
bullet("Cách sửa int8 96×96 (mục 8.2) chưa so với QAT và chưa thay cho mô hình chính đã bàn giao. Edge Impulse không làm được cách sửa này trong luồng huấn luyện của nó; ba file đã sửa chỉ được tải lên đó để chấm lại (mục 12).")
bullet("Chưa rà bằng mắt toàn bộ nhãn.")
bullet("Chưa đo RAM, độ trễ trên điện thoại (SV3).")
bullet("Bảy cấu hình ở Bảng 3 chỉ chạy một seed; khảo sát ở mục 7 chạy 3 seed, chênh lệch dưới 1 điểm giữa các cấu hình vẫn chưa chắc chắn.")
bullet("Trên Edge Impulse mỗi cấu hình chỉ chạy một lần (không lặp nhiều seed); hai trong năm cấu hình là gần đúng vì Edge Impulse không có trọng số tương ứng (mục 12).")
bullet("Tập kiểm định trên Edge Impulse do nền tảng tách ngẫu nhiên, không theo nhóm ảnh như trên máy tính.")
bullet("Khối Transfer Learning của Edge Impulse tự tinh chỉnh thêm 10 epoch sau 20 epoch chính và dùng lựa chọn không có lớp Dense cuối, nên mô hình ở đó không trùng hẳn với C5 trên máy tính (C5 không tinh chỉnh, có lớp Dense 16 nơ-ron).")

h("11. File nằm ở đâu")
table(["File hoặc thư mục (trong Project/)", "Nội dung"], [
    ["Dataset_clean/", "Bộ dữ liệu do SV1 làm sạch, đã chia train / val / test, kèm manifest.csv và summary.json"],
    ["HaMi_SV2/mo_hinh/", "Hai file .tflite huấn luyện trên máy tính + labels.txt"],
    ["HaMi_SV2/ket_qua/edge_impulse/", "Hai file .tflite từ Edge Impulse, số liệu, ảnh chụp màn hình"],
    ["HaMi_SV2/ket_qua/huan_luyen/", "Số liệu, đồ thị, ma trận nhầm lẫn, dự đoán từng ảnh của 7 cấu hình"],
    ["HaMi_SV2/ket_qua/du_lieu/, ket_qua/danh_gia_sv1/", "Thống kê bộ dữ liệu; kết quả kiểm tra lại bộ của SV1 và các cặp ảnh nghi ngờ"],
    ["HaMi_SV2/luu_tru_bo_cu/", "Mô hình, kết quả và hai file Word của bộ dữ liệu cũ (không dùng cho báo cáo)"],
    ["HaMi_SV2/Nhom09_SV2_HaMi_Phan_huan_luyen.docx", "Phần huấn luyện viết theo kiểu báo cáo, có nội dung điền báo cáo tuần"],
    ["HaMi_SV2/mo_hinh/ung_vien_thiet_bi_bien/", "Bốn mô hình ứng viên cho SV3 đo trên điện thoại + thong_tin.json"],
    ["HaMi_SV2/ket_qua/thiet_bi_bien/", "Số liệu 36 lần huấn luyện, bảng tổng hợp, hai đồ thị, kết quả chẩn đoán int8"],
    ["HaMi_SV2/ket_qua/chia_theo_qua/, go_loi_int8/, grad_cam/", "Kết quả của mục 8: cách chia theo nhóm quả, gỡ lỗi và sửa int8, Grad-CAM và đổi nền"],
    ["HaMi_SV2/Nhom09_SV2_HaMi_Doi_chieu_bai_bao_va_cai_thien.docx", "Đối chiếu với bài báo và ba cải thiện, có hình"],
    ["HaMi_SV2/01…17_*.py", "Các script để chạy lại từng bước"],
    ["Edge Impulse: project Tomato-Nhom09-CE340", "Dữ liệu, impulse, mô hình đã huấn luyện"],
], [8.2, 8.0], size=10.5)
para("Lưu ý: file HaMi_SV2/.env chứa API key của project Edge Impulse, không gửi file này cho người khác và không đưa lên GitHub.", italic=True)

muc_edge_impulse.them(h, para, lambda t: bullet(t), table, caption, "12. Vai trò của Edge Impulse và đối chiếu với máy tính (bổ sung 09/12)", bang="E")

out = os.path.join(HERE, "Nhom09_SV2_HaMi_Doc_lai_cach_lam_va_ket_qua.docx")
doc.save(out); print("Da luu:", out)
