"""
CE340 - Nhom 09 - SV2: tao file Word "phan huan luyen" tu so lieu trong ket_qua/.
Chay:  ~/.venvs/ce340/bin/python 04_viet_bao_cao.py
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
VN = {"Ripe": "Ripe (chín)", "Rotten": "Rotten (hỏng)", "Unripe": "Unripe (xanh)"}

clean = json.load(open(os.path.join(KQ, "du_lieu", "thong_ke.json")))
DG = json.load(open(os.path.join(KQ, "danh_gia_sv1", "kiem_tra.json")))
HT = json.load(open(os.path.join(KQ, "danh_gia_sv1", "huan_luyen_thu.json")))
best = json.load(open(os.path.join(HERE, "mo_hinh", "cau_hinh_duoc_chon.json")))
rows = list(csv.DictReader(open(os.path.join(KQ, "huan_luyen", "tong_hop.csv"))))
allm = {r["cau_hinh"]: json.load(open(os.path.join(KQ, "huan_luyen", r["cau_hinh"], "metrics.json"))) for r in rows}
B = best["name"]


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
st = doc.styles["Normal"]
st.font.name = "Times New Roman"; st.font.size = Pt(13)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for s in doc.sections:
    s.left_margin = Cm(3); s.right_margin = Cm(2); s.top_margin = Cm(2); s.bottom_margin = Cm(2)


def para(text="", bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.italic = italic
    if size:
        r.font.size = Pt(size)
    if align:
        p.alignment = align
    p.paragraph_format.space_after = Pt(6)
    return p


def h(text, level=1):
    p = para(text, bold=True, size=14 if level == 1 else 13)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.keep_with_next = True


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text); p.paragraph_format.space_after = Pt(3)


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
            if i:
                cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def caption(text):
    para(text, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)


def figure(path, width, text):
    doc.add_picture(path, width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption(text)


# ================= noi dung =================
para("ĐỒ ÁN CE340 – NHÓM 09", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
para("PHẦN HUẤN LUYỆN MÔ HÌNH MOBILENETV2 (FLOAT32 VÀ INT8)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=15)
para("Người thực hiện: SV2 – Vũ Thị Hà Mi (25210299) · Nội dung 3 trong đề cương", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

f32, i8 = best["float32"], best["int8"]
h("1. Tóm tắt kết quả")
bullet(f"Bộ dữ liệu Tomato v4 do SV1 làm sạch còn {num(clean['tong_sach'], 0)} ảnh (gốc {num(clean['tong_goc'], 0)} ảnh), chia thành "
       f"{best['n_train']} ảnh huấn luyện, {best['n_valid']} ảnh kiểm định và {best['n_test']} ảnh kiểm tra.")
bullet(f"Đã thử {len(rows)} cấu hình MobileNetV2 (đổi kích thước ảnh, alpha, learning rate, số epoch, có hoặc không fine-tune). "
       f"Cấu hình được chọn theo tập kiểm định (cả hai phiên bản đều phải tốt, ưu tiên cấu hình đơn giản khi chênh dưới 1 điểm) là {B}: ảnh {best['size']}×{best['size']}, alpha {str(best['alpha']).replace('.', ',')}, "
       f"{best['epochs']} epoch" + (f" + {best['ft']} epoch fine-tune." if best["ft"] else "."))
bullet(f"Trên tập kiểm tra: bản float32 đạt accuracy {pct(f32['test']['accuracy'])}, macro F1 {pct(f32['test']['macro_f1'])}; "
       f"bản int8 đạt accuracy {pct(i8['test']['accuracy'])}, macro F1 {pct(i8['test']['macro_f1'])}. Cả hai vượt mục tiêu khoảng 90% của đề cương."
       if min(f32['test']['accuracy'], i8['test']['accuracy']) >= 0.9 else
       f"Trên tập kiểm tra: bản float32 đạt accuracy {pct(f32['test']['accuracy'])}, bản int8 đạt {pct(i8['test']['accuracy'])}.")
bullet(f"Kích thước file: float32 {num(f32['size_kb'])} KB, int8 {num(i8['size_kb'])} KB (nhỏ hơn {num(f32['size_kb'] / i8['size_kb'])} lần).")
EI = json.load(open(os.path.join(KQ, "edge_impulse", "ket_qua_edge_impulse.json")))
RS = json.load(open(os.path.join(KQ, "edge_impulse", "thu_kieu_co_anh.json")))
bullet(f"Cấu hình được chọn đã chạy lại trên Edge Impulse (project Tomato-Nhom09-CE340): tập Testing đạt {pct(EI['testing']['float32']['accuracy'])} với float32 và {pct(EI['testing']['int8']['accuracy'])} với int8 (mục 6).")
import muc_cai_thien, muc_edge_impulse
bullet(muc_edge_impulse.tom_tat() + " (Phụ lục C)")
for _t in muc_cai_thien.tom_tat():
    bullet(_t + " (mục 8)")


h("2. Dữ liệu dùng để huấn luyện")
para(f"Bộ Tomato v4 (Roboflow Universe, CC BY 4.0) ở dạng thư mục gồm {num(clean['tong_goc'], 0)} ảnh 224×224 với 3 nhãn Ripe, Rotten, Unripe, mỗi lớp 2.500 ảnh. "
     "Bộ gốc có nhiều ảnh trùng và gần trùng (cùng một ảnh nguồn được Roboflow nhân bản, hoặc cùng một quả chụp liên tiếp), nằm rải ở cả ba tập gốc. "
     "Phần làm sạch và chia tập do SV1 thực hiện; SV2 dùng nguyên bộ đã làm sạch (thư mục Dataset_clean) và kiểm tra lại độc lập trước khi huấn luyện.")
para("Cách SV1 làm sạch (theo summary.json và manifest.csv đi kèm bộ dữ liệu):")
ld = clean["ly_do_loai"]
bullet(f"Bỏ ảnh trùng hoàn toàn: {ld.get('exact_duplicate', 0)} ảnh.")
bullet(f"Bỏ ảnh gần trùng hoặc cùng ảnh nguồn: {ld.get('near_or_source_duplicate', 0)} ảnh. Hai ảnh được coi là gần trùng khi perceptual hash khác nhau không quá {clean['nguong']['phash']} bit "
       f"và SSIM từ {str(clean['nguong']['ssim']).replace('.', ',')} trở lên, so ở {clean['so_huong_so_sanh']} hướng xoay và lật.")
bullet("Không ảnh nào bị đổi nhãn. Chia lại 70/15/15, giữ tỉ lệ ba lớp ở mỗi tập, seed 42.")
data = []
for sp, sp2, name in (("train", "train", "Huấn luyện"), ("valid", "val", "Kiểm định"), ("test", "test", "Kiểm tra")):
    g, s = clean["goc"][sp], clean["sach"][sp2]
    data.append([name] + [f"{g[c]} → {s[c]}" for c in CLASSES] + [f"{sum(g.values())} → {sum(s.values())}"])
tg = {c: sum(clean["goc"][sp][c] for sp in clean["goc"]) for c in CLASSES}
ts = {c: sum(clean["sach"][sp][c] for sp in clean["sach"]) for c in CLASSES}
data.append(["Tổng"] + [f"{tg[c]} → {ts[c]}" for c in CLASSES] + [f"{sum(tg.values())} → {sum(ts.values())}"])
table(["Tập", "Ripe", "Rotten", "Unripe", "Tổng"], data, [3, 3.2, 3.2, 3.2, 3.4])
caption("Bảng 1. Số ảnh theo lớp trong bộ gốc → trong bộ đã làm sạch (hai bộ chia tập khác nhau)")
para(f"Lớp Unripe bị loại nhiều nhất ({tg['Unripe'] - ts['Unripe']} ảnh) vì chứa nhiều chuỗi ảnh gần giống nhau. "
     f"Sau làm sạch, Unripe ít hơn hai lớp còn lại (tỉ lệ khoảng 1 : {num(ts['Ripe'] / ts['Unripe'])}" +
     "). Nhóm không cắt bớt ảnh của hai lớp kia mà dùng trọng số lớp khi huấn luyện để bù.")
para("Kết quả SV2 kiểm tra lại bộ đã làm sạch (script 08_danh_gia_dataset_sv1.py):")
bullet(f"{num(DG['so_anh'], 0)} ảnh, không ảnh hỏng, tất cả 224×224 RGB; file trên đĩa khớp manifest; không còn ảnh trùng hoàn toàn; không ảnh nguồn nào nằm ở hai tập.")
bullet("Các cặp ảnh giống nhau nhưng khác nhãn đã được xem bằng mắt: đều là hai quả khác nhau trên nền trắng, không phải lỗi nhãn.")
_n1 = HT["SV1"]["seeds"][0]["acc_1NN_dac_trung_ImageNet"]
bullet(f"Còn một điểm yếu: cùng một quả chụp ở góc khác, hoặc bản lật/xoay, vẫn có thể nằm ở cả tập huấn luyện và tập kiểm tra. "
       f"Chỉ lấy nhãn của ảnh huấn luyện giống nhất (đặc trưng ImageNet, không huấn luyện) đã đúng {pct(_n1, 1)} trên tập kiểm tra, nên accuracy đo trên tập kiểm tra này cao hơn khả năng thật với quả mới.")
_nen = HT["SV1"]["nen_theo_lop"]
bullet(f"Nền ảnh lệch theo lớp: ảnh nền trắng có {_nen['Ripe']['trang']} ở lớp Ripe, {_nen['Rotten']['trang']} ở Rotten, {_nen['Unripe']['trang']} ở Unripe. Mô hình có thể dựa một phần vào nền.")

h("3. Mô hình và cách huấn luyện")
bullet("Mô hình nền: MobileNetV2 với trọng số đã huấn luyện trên ImageNet, bỏ lớp phân loại gốc, đóng băng toàn bộ phần nền.")
bullet("Phần đầu ra mới: Global Average Pooling → Dense 16 nơ-ron (ReLU) → Dropout 0,1 → Dense 3 nơ-ron (softmax). Cấu trúc này làm theo khối Transfer Learning (Images) trên Edge Impulse (16 nơ-ron, dropout 0,1).")
bullet("Đầu vào: ảnh RGB 0–255, co về 96×96 hoặc 160×160; bước chuẩn hoá về [-1, 1] nằm trong mô hình nên file .tflite nhận thẳng ảnh gốc.")
bullet("Huấn luyện: Adam, batch 32, hàm mất mát cross-entropy, giữ lại trọng số ở epoch có val_loss thấp nhất.")
bullet("Tăng cường dữ liệu chỉ trên tập huấn luyện: lật ngang/dọc, xoay ±36°, phóng to/thu nhỏ ±15%, đổi độ sáng ±15%.")
cw = best["class_weight"]
bullet("Trọng số lớp (balanced): " + ", ".join(f"{c} {str(cw[c]).replace('.', ',')}" for c in CLASSES) + ".")
bullet("Fine-tune (tuỳ cấu hình): mở 65% lớp cuối của phần nền, huấn luyện thêm với learning rate 0,000045, các lớp BatchNorm giữ ở chế độ suy luận.")
bullet("Lượng tử hoá int8: post-training quantization toàn bộ số nguyên, dùng 300 ảnh của tập huấn luyện làm dữ liệu hiệu chỉnh; đầu vào và đầu ra đều là int8.")
bullet("Môi trường: TensorFlow 2.16.2, Mac mini M4 (CPU), seed 42.")

h("4. Các cấu hình đã thử")
data = []
for r in rows:
    data.append([r["cau_hinh"] + (" ✔" if r["chon"] else ""), f"{r['anh']}×{r['anh']}", r["alpha"].replace(".", ","), str(float(r["lr"])).replace(".", ","), r["epoch"],
                 r["fine_tune"] if r["fine_tune"] != "0" else "–", pct(r["val_acc_f32"], 1), pct(r["val_acc_int8"], 1), pct(r["test_acc_f32"], 1), pct(r["test_acc_int8"], 1),
                 num(r["kb_f32"], 0), num(r["kb_int8"], 0)])
table(["Cấu hình", "Ảnh", "Alpha", "LR", "Epoch", "Fine-tune", "Val f32", "Val int8", "Test f32", "Test int8", "KB f32", "KB int8"],
      data, [1.7, 1.6, 1.2, 1.4, 1.2, 1.3, 1.4, 1.4, 1.4, 1.4, 1.3, 1.2], size=10)
caption("Bảng 2. Accuracy của các cấu hình trên tập kiểm định (Val) và kiểm tra (Test); ✔ là cấu hình được chọn")
R = {r["cau_hinh"]: r for r in rows}
CC = json.load(open(os.path.join(KQ, "huan_luyen", "cach_chon.json")))
NHAN_XET_CAU_HINH = [
    f"Bản float32: mọi cấu hình đều đạt từ {pct(min(float(r['test_acc_f32']) for r in rows), 1)} đến {pct(max(float(r['test_acc_f32']) for r in rows), 1)} trên tập kiểm tra. Tăng epoch từ 10 lên 20 (C1 → C2) thêm {num(100 * (float(R['C2']['test_acc_f32']) - float(R['C1']['test_acc_f32'])))} điểm phần trăm; fine-tune thêm {num(100 * (float(R['C4']['test_acc_f32']) - float(R['C2']['test_acc_f32'])))} điểm (C2 → C4) và {num(100 * (float(R['C6']['test_acc_f32']) - float(R['C5']['test_acc_f32'])))} điểm (C5 → C6); learning rate 0,005 (C3) không tốt hơn 0,0005.",
    f"Bản int8: với ảnh 96×96 và alpha 0,35 (C1–C4), accuracy tụt xuống còn {pct(min(float(R[c]['test_acc_int8']) for c in ('C1','C2','C3','C4')), 1)}–{pct(max(float(R[c]['test_acc_int8']) for c in ('C1','C2','C3','C4')), 1)}, phần lớn do ảnh Ripe bị đoán thành Rotten. Đổi số epoch, learning rate hay fine-tune đều không khắc phục được.",
    f"Tăng kích thước ảnh lên 160×160 (C5, C6) thì int8 chỉ còn kém float32 {num(100 * (float(R['C5']['test_acc_f32']) - float(R['C5']['test_acc_int8'])))} và {num(100 * (float(R['C6']['test_acc_f32']) - float(R['C6']['test_acc_int8'])))} điểm phần trăm. Tăng alpha lên 0,5 ở ảnh 96×96 (C7) cũng giữ được int8 ở {pct(R['C7']['test_acc_int8'], 1)} nhưng file lớn hơn khoảng 1,5 lần.",
    "Kích thước ảnh đầu vào vì vậy là tham số quyết định với bản int8 trên bộ dữ liệu này. Nguyên nhân chính xác chưa được kiểm chứng; nhóm đã loại trừ lỗi công cụ (các phép tích chập đã lượng tử theo kênh, BatchNorm đã gộp, đổi cách chuẩn hoá đầu vào, số ảnh hiệu chỉnh và kiểu lớp đầu ra đều cho kết quả tương tự).",
    f"Tiêu chí chọn là accuracy kiểm định của phiên bản yếu hơn (int8). {CC['diem_cao_nhat']} có điểm cao nhất ({pct(CC['diem'][CC['diem_cao_nhat']], 1)}), {B} thấp hơn {num(100 * (CC['diem'][CC['diem_cao_nhat']] - CC['diem'][B]))} điểm ({pct(CC['diem'][B], 1)}). "
    f"Chênh lệch dưới 1 điểm nằm trong dao động giữa các seed (mục 7), nên trong các cấu hình cách điểm cao nhất không quá 1 điểm, nhóm chọn cấu hình đơn giản nhất là {B}: không cần fine-tune và huấn luyện nhanh gấp đôi. Mô hình C6 vẫn được lưu trong ket_qua/huan_luyen/C6.",
]
for s in NHAN_XET_CAU_HINH:
    bullet(s)

h(f"5. Kết quả của cấu hình được chọn ({B})")
figure(os.path.join(KQ, "huan_luyen", B, "curves.png"), 15, f"Hình 1. Accuracy và loss theo epoch của cấu hình {B}" +
       (" (đường đứt: bắt đầu fine-tune)" if best["ft"] else ""))
data = []
for kind, m in (("float32", f32), ("int8", i8)):
    data.append([kind, pct(m["valid"]["accuracy"]), pct(m["test"]["accuracy"]), pct(m["test"]["macro_f1"]),
                 num(m["size_kb"]), str(m["latency_ms_mac_1thread"]).replace(".", ",")])
table(["Phiên bản", "Val accuracy", "Test accuracy", "Test macro F1", "Kích thước (KB)", "Độ trễ trên Mac (ms/ảnh)"], data, [2.3, 2.6, 2.6, 2.6, 2.8, 3.1])
caption("Bảng 3. So sánh float32 và int8 (độ trễ đo trên CPU Mac mini M4, 1 luồng, chỉ để tham khảo)")
data = []
for c in CLASSES:
    a, b = f32["test"]["per_class"][c], i8["test"]["per_class"][c]
    data.append([VN[c]] + [pct(a[k]) for k in ("precision", "recall", "f1-score")] + [pct(b[k]) for k in ("precision", "recall", "f1-score")])
table(["Lớp", "P f32", "R f32", "F1 f32", "P int8", "R int8", "F1 int8"], data, [3.4, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1])
caption("Bảng 4. Precision (P), recall (R), F1 từng lớp trên tập kiểm tra")
t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, kind in enumerate(("float32", "int8")):
    t.rows[0].cells[i].paragraphs[0].add_run().add_picture(os.path.join(KQ, "huan_luyen", B, f"cm_{kind}.png"), width=Cm(7.5))
caption("Hình 2. Ma trận nhầm lẫn trên tập kiểm tra: float32 (trái) và int8 (phải)")
cf, ci = f32["test"]["confusion_matrix"], i8["test"]["confusion_matrix"]
NHAN_XET_KET_QUA = [
    f"Lượng tử hoá int8 giảm kích thước file {num(f32['size_kb'] / i8['size_kb'])} lần, accuracy trên tập kiểm tra giảm {num(100 * (f32['test']['accuracy'] - i8['test']['accuracy']), 2)} điểm phần trăm ({sum(cf[i][i] for i in range(3))} → {sum(ci[i][i] for i in range(3))} ảnh đúng trên {best['n_test']} ảnh).",
    f"Lỗi tập trung ở cặp Ripe và Rotten: float32 nhầm {cf[0][1]} ảnh Ripe thành Rotten và {cf[1][0]} ảnh Rotten thành Ripe; int8 là {ci[0][1]} và {ci[1][0]}. Kết quả này khớp với nhận xét của Phan và cs. (2023) rằng quả hỏng dễ lẫn với quả chín vì màu gần nhau.",
    f"Lớp Unripe gần như không bị nhầm (recall {pct(f32['test']['per_class']['Unripe']['recall'], 1)} ở float32, {pct(i8['test']['per_class']['Unripe']['recall'], 1)} ở int8) dù có ít ảnh nhất.",
    "Accuracy trên tập kiểm định và tập kiểm tra chênh nhau dưới 1 điểm phần trăm, chưa thấy dấu hiệu overfitting vào tập kiểm định.",
]
for s in NHAN_XET_KET_QUA:
    bullet(s)

h("6. Kết quả trên Edge Impulse")
para(f"Cùng bộ dữ liệu sạch được tải lên Edge Impulse ({num(EI['du_lieu']['training'], 0)} ảnh Training gồm tập huấn luyện và kiểm định, {EI['du_lieu']['testing']} ảnh Testing). "
     "Impulse: ảnh 160×160 (Squash) → khối Image (RGB) → khối Transfer Learning (Images) với MobileNetV2 160x160 0.35 "
     "(no final dense layer, 0.1 dropout), 20 training cycles, learning rate 0,0005, bật Data augmentation và Auto-weight classes, "
     "Edge Impulse tự tách 20% Training làm tập kiểm định.")
od = EI["on_device_uoc_tinh_cortex_m4f_80mhz"]
table(["Phiên bản", "Val accuracy", "Val loss", "Test accuracy", "RAM ước tính", "Flash ước tính", "Độ trễ ước tính"],
      [["float32", pct(EI["validation"]["float32"]["accuracy"], 1), num(EI["validation"]["float32"]["loss"], 2), pct(EI["testing"]["float32"]["accuracy"]), od["float32"]["peak_ram"], od["float32"]["flash"], f"{od['float32']['inferencing_ms']} ms"],
       ["int8", pct(EI["validation"]["int8"]["accuracy"], 1), num(EI["validation"]["int8"]["loss"], 2), pct(EI["testing"]["int8"]["accuracy"]), od["int8"]["peak_ram"], od["int8"]["flash"], f"{od['int8']['inferencing_ms']} ms"]],
      [2.1, 2.2, 1.8, 2.4, 2.4, 2.4, 2.7])
caption("Bảng 5. Kết quả do Edge Impulse báo (RAM, flash, độ trễ là ước tính cho vi điều khiển Cortex-M4F 80 MHz, không phải điện thoại)")
bullet(f"Kết quả Testing của Edge Impulse khớp với kết quả trên máy tính ở bản float32 (khoảng 97%). Bản int8 thấp hơn float32 {num(100 * (EI['testing']['float32']['accuracy'] - EI['testing']['int8']['accuracy']))} điểm phần trăm, lỗi chủ yếu là Ripe bị đoán thành Rotten ({str(EI['testing']['int8']['cm_pct'][0][1]).replace('.', ',')}% ảnh Ripe).")
bullet(f"Val accuracy của Edge Impulse ({pct(EI['validation']['float32']['accuracy'], 1)} với float32) cao hơn Test accuracy vì Edge Impulse tách ngẫu nhiên 20% Training làm tập kiểm định. Con số dùng để so sánh là Test accuracy.")
bullet("Edge Impulse tính ảnh có độ tin cậy dưới 0,6 là uncertain và coi là sai, nên accuracy của Edge Impulse hơi thấp hơn cách tính lấy lớp có xác suất cao nhất.")
_rs = [v for k, v in RS.items() if k != "ghi_chu"]
bullet(f"Khi chấm lại hai file .tflite tải từ Edge Impulse trên máy (script 03b), accuracy thay đổi theo cách co ảnh 224 → 160: float32 từ {pct(min(v['float32'] for v in _rs), 1)} đến {pct(max(v['float32'] for v in _rs), 1)}, int8 từ {pct(min(v['int8'] for v in _rs), 1)} đến {pct(max(v['int8'] for v in _rs), 1)}. Ứng dụng trên điện thoại cần co ảnh cùng kiểu với lúc huấn luyện.")
figure(os.path.join(KQ, "edge_impulse", "ei_model_testing_int8.jpg"), 14, "Hình 3. Trang Model testing của Edge Impulse (phiên bản int8)")

import muc_thiet_bi_bien
muc_thiet_bi_bien.them(h, para, bullet, table, caption, figure, muc=7, bang=6, hinh=4)

muc_cai_thien.them(h, para, bullet, table, caption, "8. Kiểm chứng bổ sung: chia theo nhóm quả, sửa int8 96×96, kiểm tra nền ảnh", bang=8, muc_con="8.")

h("9. Hạn chế và việc còn lại")
bullet("Tập kiểm tra vẫn cùng nguồn với tập huấn luyện (Tomato v4). Khả năng tổng quát hoá phải chờ kết quả trên bộ dữ liệu độc lập của SV4.")
bullet("Các bảng ở mục 5 đến 7 dùng cách chia theo ảnh, trong đó cùng một quả chụp ở góc khác có thể nằm ở cả hai tập; con số thực tế hơn nằm ở mục 8. Mô hình có phụ thuộc nền ảnh (mục 8.3). Chưa rà bằng mắt toàn bộ nhãn.")
bullet("Cách sửa int8 ở mục 8.2 không làm được trong luồng huấn luyện của Edge Impulse; ba file đã sửa được tải lên đó để chấm lại (Phụ lục C). Mô hình chính đã bàn giao vẫn là bản chưa sửa.")
bullet("RAM và độ trễ trên điện thoại chưa đo (phần của SV3). Độ trễ trong Bảng 3 đo trên máy tính nên không dùng để kết luận cho điện thoại.")
bullet("Bảy cấu hình ở Bảng 2 mới chạy một seed; khảo sát ở mục 7 chạy 3 seed nhưng chênh lệch dưới 1 điểm vẫn chưa chắc chắn.")

h("Phụ lục A. Các bước đã làm trên Edge Impulse")
for s in [
    "Đăng nhập studio.edgeimpulse.com, tạo project mới, chọn Images → Classify a single object.",
    "Tải dữ liệu: dùng script 03_tai_len_edge_impulse.py (cần API key ở Dashboard → Keys), hoặc vào Data acquisition → Upload data, chọn từng thư mục lớp trong Dataset_clean, nhập nhãn tương ứng. Thư mục train và val đưa vào Training, thư mục test đưa vào Testing (Edge Impulse tự tách 20% Training làm tập kiểm định).",
    f"Create impulse: Image data {best['size']}×{best['size']}, Resize mode: Squash → khối Image → khối Transfer Learning (Images) → Save impulse.",
    "Tab Image: Color depth RGB → Save parameters → Generate features.",
    f"Tab Transfer learning: chọn MobileNetV2 {best['size']}x{best['size']} {best['alpha']}; Number of training cycles {best['epochs']}; Learning rate {best['lr']}; bật Data augmentation; "
    "giữ mặc định no final dense layer, dropout 0.1; trong Advanced training settings bật Auto-weight classes" + ("; bật Fine-tuning (10 epoch)." if best["ft"] else "."),
    "Bấm Save & train. Ghi lại accuracy, loss, ma trận nhầm lẫn của hai phiên bản Quantized (int8) và Unoptimized (float32) trong ô Model version, cùng ước tính RAM, flash, độ trễ (On-device performance).",
    "Tab Model testing: Classify all cho float32; muốn có int8 thì bấm biểu tượng bánh răng, bật Test 'Quantized (int8)' model rồi Classify all lại.",
    "Tab Deployment: tải TensorFlow Lite (float32) và TensorFlow Lite (int8 quantized) cho SV3; hoặc Launch in browser / quét mã QR để chạy thử trên điện thoại.",
]:
    doc.add_paragraph(s, style="List Number").paragraph_format.space_after = Pt(3)

h("Phụ lục B. Nội dung điền báo cáo tuần (phần SV2)")
bullet(f"Chuyển sang bộ dữ liệu do SV1 làm sạch ({num(clean['tong_sach'], 0)} ảnh, chia 70/15/15); kiểm tra lại độc lập bộ này rồi huấn luyện lại toàn bộ mô hình trên bộ mới.")
bullet(f"Huấn luyện thử {len(rows)} cấu hình MobileNetV2 (ảnh 96 và 160, alpha 0,35 và 0,5, learning rate 0,0005 và 0,005, 10 và 20 epoch, có và không fine-tune).")
bullet(f"Chọn cấu hình {B}; xuất hai phiên bản float32 ({num(f32['size_kb'], 0)} KB) và int8 ({num(i8['size_kb'], 0)} KB); "
       f"accuracy trên tập kiểm tra {pct(f32['test']['accuracy'])} và {pct(i8['test']['accuracy'])}.")
bullet("Bàn giao: hai file .tflite và labels.txt cho SV3 (chạy trên điện thoại), file dự đoán từng ảnh của tập kiểm tra cho SV4 (đánh giá).")
bullet(f"Khảo sát bổ sung cho thiết bị biên: 12 cấu hình (MobileNetV2, MobileNetV3 Small; ảnh 96, 128, 160) × 3 seed. Chỉ MobileNetV2 giữ được accuracy sau khi lượng tử hoá int8; MobileNetV3 Small int8 tụt còn {_v3i}. Đã giao 4 mô hình ứng viên cho SV3 đo trên điện thoại.")
bullet(f"Đã chạy lại cấu hình này trên Edge Impulse với bộ dữ liệu mới: Testing đạt {pct(EI['testing']['float32']['accuracy'])} (float32) và {pct(EI['testing']['int8']['accuracy'])} (int8).")

import muc_edge_impulse
muc_edge_impulse.them(h, para, bullet, table, caption, "Phụ lục C. Vai trò của Edge Impulse và đối chiếu với máy tính", bang="C")

out = os.path.join(HERE, "Nhom09_SV2_HaMi_Phan_huan_luyen.docx")
doc.save(out)
print("Da luu:", out)
