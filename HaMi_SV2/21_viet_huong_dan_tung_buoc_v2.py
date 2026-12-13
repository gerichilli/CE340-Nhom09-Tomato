"""
CE340 - Nhom 09 - SV2 - Buoc 21: tao file Word "huong dan tung buoc" cho lan lam lai tren bo du lieu v2.
Cung khuon voi ban v1 (script 11): moi buoc gom lam gi, vi sao, lam the nao, ket qua phai thay, doc ket qua, loi hay gap.
Ban v1 giai thich khai niem va cach dung mo hinh; ban nay chi noi cach CHAY LAI tren bo v2 va doc so moi.
Moi con so lay tu ket_qua_v2/ va mo_hinh_v2/.
Chay:  ~/.venvs/ce340/bin/python 21_viet_huong_dan_tung_buoc_v2.py
"""
import os, json, csv
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
KQ = os.path.join(HERE, "ket_qua_v2"); MH = os.path.join(HERE, "mo_hinh_v2"); DS = os.path.join(HERE, "..", "Dataset_v2")
CLASSES = ["Ripe", "Rotten", "Unripe"]
J = lambda *p: json.load(open(os.path.join(*p)))
rows = list(csv.DictReader(open(os.path.join(KQ, "huan_luyen", "tong_hop.csv"))))
CC = J(KQ, "huan_luyen", "cach_chon.json")
TBB = J(KQ, "thiet_bi_bien", "tong_hop.json")
SUA = J(KQ, "go_loi_int8", "sua_lop_dau_ra.json")
GC = J(KQ, "grad_cam", "ket_qua.json")
CQ = J(KQ, "chia_theo_qua", "ket_qua_huan_luyen.json")
GB = J(KQ, "so_voi_ban_cu", "goi_ban_giao.json")
DSM = list(csv.DictReader(open(os.path.join(MH, "danh_sach_mo_hinh.csv"))))
GC_CU = J(HERE, "ket_qua", "grad_cam", "ket_qua.json")
SO = {s: {c: len([f for f in os.listdir(os.path.join(DS, s, c)) if not f.startswith(".")]) for c in CLASSES} for s in ("train", "val", "test")}
NTR, NVA, NTE = (sum(SO[s].values()) for s in ("train", "val", "test"))
R = {r["cau_hinh"]: r for r in rows}; B = CC["duoc_chon"]
TG = [l.strip() for l in open(os.path.join(KQ, "tien_do.txt")) if l.strip()]


def pct(x, d=2):
    return f"{100 * float(x):.{d}f}".replace(".", ",") + "%"


def so(n):
    return f"{int(n):,}".replace(",", ".")


doc = Document()
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(13)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for s in doc.sections:
    s.left_margin = Cm(3); s.right_margin = Cm(2); s.top_margin = Cm(2); s.bottom_margin = Cm(2)
_n = [0]; _b = [0]


def para(text="", bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(6)
    return p


def h(text, level=1):
    p = para(text, bold=True, size=14 if level == 1 else 13)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8); p.paragraph_format.keep_with_next = True
    _n[0] = 0


def nhan(lead, text):
    p = doc.add_paragraph(); p.add_run(lead + " ").bold = True; p.add_run(text)
    p.paragraph_format.space_after = Pt(5)
    return p


def bullet(text, lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if lead:
        p.add_run(lead + " ").bold = True
    p.add_run(text); p.paragraph_format.space_after = Pt(3)


def code(text):
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph(); r = p.add_run(line if line else " ")
        r.font.name = "Courier New"; r.font.size = Pt(10); r._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        p.paragraph_format.left_indent = Cm(0.5); p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
        shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "EDEDED")
        p._p.get_or_add_pPr().append(shd)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def table(header, data, widths=None, size=11, ten=None):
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
            if i and len(str(x)) < 22:
                cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    if ten:
        _b[0] += 1; para(f"Bảng {_b[0]}. {ten}", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)


def figure(path, width, text):
    doc.add_picture(path, width=Cm(width)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(text, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)


def tu_kiem(items):
    p = para("Tự kiểm tra trước khi sang bước sau", bold=True); p.paragraph_format.keep_with_next = True
    for x in items:
        q = doc.add_paragraph(); q.add_run("☐ " + x); q.paragraph_format.left_indent = Cm(0.5); q.paragraph_format.space_after = Pt(2)


def tg(buoc):
    """Gio bat dau - ket thuc cua mot buoc, doc tu tien_do.txt."""
    for i, l in enumerate(TG):
        if l.startswith(f"== {buoc} "):
            return l.split()[-1], TG[i + 1].split()[-1]
    return "?", "?"


# ============================================================
para("ĐỒ ÁN CE340 – NHÓM 09 – NHẬN DẠNG VÀ PHÂN LOẠI CÀ CHUA", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
para("HƯỚNG DẪN TỪNG BƯỚC: HUẤN LUYỆN LẠI TRÊN BỘ DỮ LIỆU V2", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=16)
para("Làm gì, vì sao làm, làm thế nào, đọc kết quả ra sao", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
para("Phần việc của SV2 – Vũ Thị Hà Mi (25210299) · số liệu chạy ngày 12/12/2026 trên bộ dữ liệu v2 của SV1", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

h("Cách dùng tài liệu này")
para("Tài liệu này là phần nối tiếp của file Nhom09_SV2_HaMi_Huong_dan_tung_buoc.docx (bản v1). Bản v1 giải thích các khái niệm "
     "(MobileNetV2, float32 và int8, cách đọc ma trận nhầm lẫn) và đi qua từng script lần đầu. Bản này không lặp lại các phần đó. "
     "Nó chỉ trả lời: SV1 gửi bộ dữ liệu mới thì chạy lại những gì, theo thứ tự nào, và các con số mới nói lên điều gì.")
para("Mỗi bước vẫn theo khuôn của bản v1: Làm gì, Vì sao, Làm thế nào, Kết quả phải thấy, Đọc kết quả, Lỗi hay gặp. "
     "Các lệnh trong khung xám gõ trong Terminal, đứng ở thư mục Project/HaMi_SV2. "
     "Mọi con số lấy từ thư mục ket_qua_v2/ và mo_hinh_v2/.")

h("Điều khác bản v1 cần nhớ", 2)
bullet("các script cũ (02, 06, 07, 12–16) không sửa nội dung. Chúng đọc ba biến môi trường DS, KQ, MH để biết lấy dữ liệu ở đâu và ghi kết quả ra đâu. "
       "Không đặt biến thì chúng chạy như bản v1.", "Dùng lại script cũ:")
bullet("kết quả v2 nằm ở ket_qua_v2/, gói bàn giao ở mo_hinh_v2/. Thư mục ket_qua/ và mo_hinh/ của bản v1 giữ nguyên để so sánh.", "Không ghi đè:")
bullet("ảnh v2 có ảnh không vuông. Mọi script cắt vuông ở giữa rồi mới co về kích thước đầu vào. SV3 và SV4 phải làm đúng như vậy trong ứng dụng.", "Cắt vuông ở giữa:")
bullet("các mô hình v2 chưa đưa lên Edge Impulse. Phần Edge Impulse trong bản v1 vẫn là mô hình cũ.", "Edge Impulse:")

h("Bản đồ công việc", 2)
table(["Bước", "Làm gì", "Script", "Sản phẩm"], [
    ["1", "Nhận và kiểm tra bộ v2", "Lệnh đếm ảnh", "Bảng số ảnh"],
    ["2", "Đặt ba biến môi trường", "export", "Script cũ ghi vào thư mục v2"],
    ["3", "Huấn luyện 7 cấu hình, chọn 1", "02", "ket_qua_v2/huan_luyen/, hai file mô hình chính"],
    ["4", "Khảo sát 12 cấu hình × 3 seed", "06", "ket_qua_v2/thiet_bi_bien/"],
    ["5", "Sửa bản int8", "15, 14, 07", "Các file *_int8_sua.tflite"],
    ["6", "Kiểm tra mô hình nhìn quả hay nền", "16", "ket_qua_v2/grad_cam/"],
    ["7", "Kiểm tra cách chia dữ liệu", "12, 13", "ket_qua_v2/chia_theo_qua/"],
    ["8", "So mô hình mới với mô hình cũ", "19", "ket_qua_v2/so_voi_ban_cu/"],
    ["9", "Đóng gói bàn giao, viết hướng dẫn", "18", "mo_hinh_v2/, hai file hướng dẫn SV3, SV4"],
    ["10", "Đưa lên GitHub", "git", "Nhánh sv2-dataset-v2"],
], [1.3, 5.8, 3.0, 6.4], size=10.5, ten="Mười bước của lần huấn luyện lại")

# ============================================================
h("Bước 1. Nhận và kiểm tra bộ dữ liệu v2")
nhan("Làm gì:", "Giải nén bộ SV1 gửi vào thư mục Project/Dataset_v2, rồi đếm ảnh từng lớp trong train, val, test.")
nhan("Vì sao:", "Mô hình v1 đoán quả chín trên nền tối thành quả hỏng. SV1 bổ sung ảnh (nhất là quả chín nền tối) và cân bằng ba lớp. "
     "Phải biết chắc bộ mới có gì trước khi huấn luyện, vì mọi con số sau đó phụ thuộc vào nó.")
nhan("Làm thế nào:", "")
code("""cd ..
for s in train val test; do for c in Ripe Rotten Unripe; do
  echo "$s/$c $(ls Dataset_v2/$s/$c | wc -l)"; done; done
cd HaMi_SV2""")
nhan("Kết quả phải thấy:", "Số ảnh như bảng dưới.")
table(["Tập", "Ripe", "Rotten", "Unripe", "Tổng"],
      [[s] + [so(SO[s][c]) for c in CLASSES] + [so(sum(SO[s].values()))] for s in ("train", "val", "test")]
      + [["Tổng"] + [so(sum(SO[s][c] for s in SO)) for c in CLASSES] + [so(NTR + NVA + NTE)]],
      [3, 3, 3, 3, 3], ten="Số ảnh của bộ dữ liệu v2")
nhan("Đọc kết quả:", f"Ba lớp bằng nhau (mỗi lớp {so(sum(SO[s]['Ripe'] for s in SO))} ảnh), nên không còn lệch lớp như bản v1. "
     "Bộ v2 chứa toàn bộ 6.493 ảnh của bộ cũ và thêm 3.029 ảnh khác. Theo báo cáo của SV1, có 975 ảnh nền tối.")
nhan("Lỗi hay gặp:", "Bộ v2 được chia lại từ đầu. 671 trong 973 ảnh test cũ nay nằm trong train v2, và 831 trong 1.426 ảnh test v2 là ảnh mô hình cũ đã học. "
     "Vì vậy không được chấm mô hình mới trên test cũ, cũng không được chấm mô hình cũ trên toàn bộ test v2. Bước 8 xử lý chuyện này.")
tu_kiem([f"Đếm đúng {so(NTR)} / {so(NVA)} / {so(NTE)} ảnh cho train / val / test.", "Thư mục Dataset_clean (bộ cũ) vẫn còn nguyên."])

# ============================================================
h("Bước 2. Đặt ba biến môi trường")
nhan("Làm gì:", "Báo cho các script cũ biết dùng bộ dữ liệu v2 và ghi kết quả vào thư mục v2.")
nhan("Vì sao:", "Nếu không đặt, script sẽ huấn luyện lại trên Dataset_clean và ghi đè ket_qua/, mo_hinh/ của bản v1.")
nhan("Làm thế nào:", "Gõ một lần ở đầu phiên Terminal. Mở Terminal mới thì phải gõ lại.")
code("""export DS=Dataset_v2 KQ=ket_qua_v2 MH=mo_hinh_v2
P=~/.venvs/ce340/bin/python""")
table(["Biến", "Ý nghĩa", "Mặc định (bản v1)", "Giá trị cho v2"], [
    ["DS", "Thư mục dữ liệu, tính từ Project/", "Dataset_clean", "Dataset_v2"],
    ["KQ", "Thư mục ghi kết quả", "ket_qua", "ket_qua_v2"],
    ["MH", "Thư mục gói bàn giao", "mo_hinh", "mo_hinh_v2"],
], [1.5, 6, 4.2, 4.2], ten="Ba biến môi trường")
nhan("Lỗi hay gặp:", "Quên export rồi chạy script 02: kết quả v1 bị ghi đè. Trước khi chạy, gõ echo $DS $KQ $MH để chắc cả ba đã có giá trị.")
tu_kiem(["Lệnh echo $DS $KQ $MH in ra: Dataset_v2 ket_qua_v2 mo_hinh_v2."])

# ============================================================
h("Bước 3. Huấn luyện 7 cấu hình và chọn 1")
nhan("Làm gì:", "Chạy lại script 02 với đúng 7 cấu hình C1–C7 của bản v1, trên bộ v2.")
nhan("Vì sao:", "Giữ nguyên cấu hình thì mới so được v1 với v2: khác biệt về kết quả là do dữ liệu, không phải do đổi cách huấn luyện.")
nhan("Làm thế nào:", "")
code("$P 02_huan_luyen_mobilenetv2.py")
a, b_ = tg("02")
nhan("Kết quả phải thấy:", f"Lần chạy ngày 12/12 bắt đầu {a}, xong {b_}. Trong ket_qua_v2/huan_luyen/ có 7 thư mục C1–C7, file tong_hop.csv và cach_chon.json. "
     "Trong mo_hinh_v2/ có tomato_mobilenetv2_float32.tflite và tomato_mobilenetv2_int8.tflite.")
table(["Cấu hình", "Ảnh", "α", "Fine-tune", "Val float32", "Test float32", "Test int8", "Chọn"],
      [[r["cau_hinh"], r["anh"], r["alpha"].replace(".", ","), "có" if r["fine_tune"] != "0" else "không",
        pct(r["val_acc_f32"]), pct(r["test_acc_f32"]), pct(r["test_acc_int8"]), "✔" if r["chon"] else ""] for r in rows],
      [2, 1.4, 1.4, 2, 2.6, 2.6, 2.4, 1.4], size=10.5, ten=f"Bảy cấu hình trên bộ v2 (tập test {so(NTE)} ảnh)")
c5, c6 = R[B], R[CC["diem_cao_nhat"]]
_cl = f"{abs(float(CC['diem'][CC['diem_cao_nhat']]) - float(CC['diem'][B])) * 100:.2f}".replace(".", ",")
nhan("Đọc kết quả:", f"Quy tắc chọn giống bản v1: lấy điểm val của bản int8, các cấu hình cách nhau không quá 1 điểm phần trăm thì coi như ngang, và chọn cấu hình đơn giản hơn. "
     f"{CC['diem_cao_nhat']} cao nhất ({pct(CC['diem'][CC['diem_cao_nhat']])}), {B} thấp hơn {_cl}"
     + f" điểm và không cần fine-tune, nên {B} được chọn, giống bản v1. Trên test, {B} đạt {pct(c5['test_acc_f32'])} (float32) và {pct(c5['test_acc_int8'])} (int8).")
nhan("", f"Bốn cấu hình ảnh 96×96 với α 0,35 (C1–C4) vẫn có bản int8 chỉ khoảng {pct(min(float(R[c]['test_acc_int8']) for c in ('C1','C2','C3','C4')), 0)}–{pct(max(float(R[c]['test_acc_int8']) for c in ('C1','C2','C3','C4')), 0)}. "
     "Thêm dữ liệu không sửa được lỗi này; bước 5 sửa nó.")
figure(os.path.join(KQ, "huan_luyen", B, "curves.png"), 14, f"Hình 1. Accuracy và loss theo epoch của {B} trên bộ v2")
nhan("Lỗi hay gặp:", "So thẳng 97,53% (v1) với con số v2 rồi kết luận mô hình kém đi. Hai con số đo trên hai tập test khác nhau (973 và 1.426 ảnh) nên không so được. Phép so đúng ở bước 8.")
tu_kiem([f"tong_hop.csv có 7 dòng, dòng {B} có dấu x ở cột chon.", "mo_hinh_v2/ có hai file tomato_mobilenetv2_*.tflite.", "Thư mục ket_qua/ và mo_hinh/ của bản v1 không đổi (git status không báo sửa)."])

# ============================================================
h("Bước 4. Khảo sát 12 cấu hình cho thiết bị biên")
nhan("Làm gì:", "Chạy lại script 06: MobileNetV2 (α 0,35 và 0,50) và MobileNetV3 (Small, Small-minimalistic), ảnh 96, 128, 160, mỗi cấu hình 3 seed.")
nhan("Vì sao:", "Một lần huấn luyện có thể may rủi. Ba seed cho biết kết quả dao động bao nhiêu, và cho SV3 nhiều mô hình nặng nhẹ khác nhau để đo trên điện thoại.")
nhan("Làm thế nào:", "")
code("$P 06_khao_sat_thiet_bi_bien.py")
a, b_ = tg("06")
nhan("Kết quả phải thấy:", f"Chạy từ {a} đến {b_}. Bị ngắt thì chạy lại, script bỏ qua các lần đã xong. Kết quả ở ket_qua_v2/thiet_bi_bien/tong_hop.csv.")
table(["Cấu hình", "Test float32 (TB 3 seed)", "Test int8 (TB 3 seed)", "Int8 đạt 90%"],
      [[r["cau_hinh"], pct(r["test_f32_tb"]), pct(r["test_int8_tb"]), "đạt" if r["dat_muc_tieu"] else "không"] for r in TBB],
      [3.5, 4.5, 4.5, 3], size=10.5, ten="Mười hai cấu hình trên bộ v2")
_v3 = [r for r in TBB if r["kien_truc"].startswith("MobileNetV3")]
nhan("Đọc kết quả:", f"Bản float32 của mọi cấu hình đều trên 93%. Bản int8 thì chia làm hai nhóm: MobileNetV2 từ ảnh 128 trở lên giữ được trên 93%, "
     f"còn MobileNetV3 chỉ {pct(min(r['test_int8_tb'] for r in _v3), 0)}–{pct(max(r['test_int8_tb'] for r in _v3), 0)} và MobileNetV2 α 0,35 ảnh 96 chỉ {pct(TBB[0]['test_int8_tb'], 0)}. "
     "Kết luận giống bản v1: không dùng bản int8 của MobileNetV3.")
tu_kiem(["tong_hop.csv có 12 dòng, cột so_seed đều là 3."])

# ============================================================
h("Bước 5. Sửa bản int8")
nhan("Làm gì:", "Huấn luyện lại riêng lớp đầu ra trên đặc trưng do chính mạng nền int8 tạo ra (script 15). Script 14 (cho cấu hình ảnh 96) và 07 (cho ảnh 96 và MobileNetV3) chạy kèm để ghi lại lỗi nằm ở đâu.")
nhan("Vì sao:", "Khi chuyển sang int8, đặc trưng của mạng nền bị lệch có hướng: ảnh Ripe bị đoán thành Rotten. Lớp đầu ra học lại trên đặc trưng đã lệch thì bù được sai lệch đó. "
     "Mô hình sau khi sửa vẫn 100% int8, cùng kích thước, cùng tốc độ.")
nhan("Làm thế nào:", "")
code("""$P 15_sua_int8_96.py V2a035_96 V2a035_128 V2a035_160
$P 14_go_loi_int8_tung_tang.py
$P 07_chan_doan_int8.py V2a035_96 V3Smin_160""")
nhan("Kết quả phải thấy:", "File ket_qua_v2/go_loi_int8/sua_lop_dau_ra.json, và trong mỗi thư mục cấu hình có model_int8_sua_lop_dau_ra.tflite.")
table(["Cấu hình", "Float32", "Int8 trước khi sửa", "Int8 sau khi sửa"],
      [[k, pct(v["test_float_tb"]), pct(v["test_int8_truoc_tb"]), pct(v["test_int8_sau_tb"])] for k, v in sorted(SUA.items(), key=lambda kv: int(kv[0].split("_")[1]))],
      [4, 3.5, 4, 4], ten="Sửa lớp đầu ra của bản int8 (test, trung bình 3 seed)")
s96 = SUA["V2a035_96"]
nhan("Đọc kết quả:", f"Ảnh 96×96 hưởng lợi nhiều nhất: từ {pct(s96['test_int8_truoc_tb'])} lên {pct(s96['test_int8_sau_tb'])}, ngang bản float32. "
     "Ảnh 128 và 160 tăng khoảng 2–3 điểm. Các file này được bàn giao với đuôi _int8_sua.tflite.")
nhan("Lỗi hay gặp:", "Các con số trên đo trên máy tính. Ngày 13/12 SV3 báo hai bản có đuôi _sua cho kết quả sai trên điện thoại Android, trong khi các bản khác chạy đúng. "
     "Trên máy tính chưa tái hiện được lỗi này và chưa rõ nguyên nhân. Cho tới khi làm rõ, ứng dụng nên dùng bản không có đuôi _sua.")
tu_kiem(["sua_lop_dau_ra.json có đủ ba cấu hình 96, 128, 160.", "Bản int8 sau khi sửa không thấp hơn trước khi sửa ở cấu hình nào."])

# ============================================================
h("Bước 6. Mô hình nhìn vào quả hay nhìn vào nền")
nhan("Làm gì:", "Chạy script 16: Grad-CAM, che viền / che giữa ảnh, và thay nền nhân tạo cho các ảnh test nền trắng.")
nhan("Vì sao:", "Lý do có bộ v2 là lỗi nền tối. Phải đo xem sau khi thêm dữ liệu, mô hình còn dựa vào nền hay không.")
nhan("Làm thế nào:", "")
code("$P 16_grad_cam_va_nen.py")
nhan("Kết quả phải thấy:", "ket_qua_v2/grad_cam/ket_qua.json và hai ảnh grad_cam_mau.jpg, doi_nen_mau.jpg.")
dn, dn_cu = GC["doi_nen"]["ket_qua"], GC_CU["doi_nen"]["ket_qua"]
TEN_NEN = {"goc (trang)": "Gốc (trắng)", "den": "Đen", "xam": "Xám", "go nau": "Gỗ nâu", "xanh la": "Xanh lá", "do": "Đỏ"}
table(["Nền", "v1", "v2", "v2: Ripe", "v2: Rotten", "v2: Unripe"],
      [[TEN_NEN.get(k, k), pct(dn_cu[k]["accuracy"], 1) if k in dn_cu else "–", pct(v["accuracy"], 1)] + [pct(v["recall"][c], 0) for c in CLASSES] for k, v in dn.items()],
      [3, 2.4, 2.4, 2.6, 2.6, 2.6], ten=f"Accuracy khi thay nền cho {GC['doi_nen']['so_anh']} ảnh test nền trắng của bộ v2 (cột v1 đo trên ảnh nền trắng của test cũ)")
figure(os.path.join(KQ, "grad_cam", "doi_nen_mau.jpg"), 15, "Hình 2. Ví dụ ảnh thay nền và dự đoán của mô hình v2")
nhan("Đọc kết quả:", f"Trên nền gốc mô hình đúng {pct(dn['goc (trang)']['accuracy'], 1)}. Thay sang nền đen còn {pct(dn['den']['accuracy'], 1)}, nền đỏ còn {pct(dn['do']['accuracy'], 1)}. "
     f"Trên nền đen và nền đỏ, lớp Rotten đúng 100% vì mô hình dồn dự đoán về Rotten. Chỉ dùng màu viền ảnh đã đoán đúng nhãn {pct(GC['chi_mau_vien']['accuracy'], 0)} "
     f"(đoán bừa là {pct(GC['chi_mau_vien']['doan_bua_lop_dong_nhat'], 0)}), tức bản thân dữ liệu vẫn để lộ nhãn qua nền.")
nhan("", "Kết luận: thêm ảnh nền tối chưa làm mô hình bỏ được thói quen dựa vào nền. Đây là hạn chế chính còn lại và phải ghi rõ trong báo cáo.")
nhan("Lỗi hay gặp:", "Cột v1 và cột v2 đo trên hai nhóm ảnh khác nhau, nên chỉ đọc là xu hướng, không phải so sánh chặt. "
     "Nền ở đây là nền nhân tạo dán vào; chưa có bộ ảnh chụp thật trên nền đen để chấm.")
tu_kiem(["ket_qua.json có mục doi_nen với 6 loại nền."])

# ============================================================
h("Bước 7. Kiểm tra cách chia dữ liệu")
nhan("Làm gì:", "Chạy script 12 (gom các ảnh gần giống nhau thành nhóm rồi chia lại theo nhóm) và 13 (huấn luyện trên từng cách chia).")
nhan("Vì sao:", "Bộ dữ liệu có nhiều ảnh gần trùng (cùng một quả, khác góc chụp hoặc đã tăng cường). Nếu ảnh gần trùng rơi vào cả train lẫn test thì điểm test cao giả.")
nhan("Làm thế nào:", "")
code("""$P 12_chia_theo_qua.py
$P 13_huan_luyen_chia_theo_qua.py""")
TEN_CHIA = {"CU": "Cách chia của SV1", "G": "Chia theo nhóm gọn", "K": "Chia theo nhóm rộng"}
table(["Cách chia", "Train / val / test", "Test float32", "Test int8", "1-NN trên test"],
      [[TEN_CHIA.get(k, k), " / ".join(so(v["so_anh"][s]) for s in ("train", "val", "test")), pct(v["test_float32_tb"]), pct(v["test_int8_tb"]), pct(v["1nn_test"], 1)] for k, v in CQ.items()],
      [4.2, 4.3, 2.8, 2.6, 2.8], size=10.5, ten="Ba cách chia trên bộ v2 (C5, trung bình 3 seed)")
nhan("Đọc kết quả:", f"Cột 1-NN là điểm của cách đoán thô nhất: tìm ảnh train giống nhất rồi lấy nhãn của nó. Với cách chia của SV1, cách thô này đã đạt {pct(CQ['CU']['1nn_test'], 1)}, "
     f"nghĩa là hầu hết ảnh test có ảnh gần giống trong train. Khi chia theo nhóm rộng, mô hình còn {pct(CQ['K']['test_float32_tb'])} (float32) và {pct(CQ['K']['test_int8_tb'])} (int8). "
     "Con số này gần với khả năng thật trên quả chưa từng thấy hơn con số 97%.")
nhan("Lỗi hay gặp:", "Lấy con số của cách chia theo nhóm thay cho con số chính. Nhóm vẫn báo cáo theo cách chia của SV1 (để cả nhóm dùng chung một tập test), và ghi con số chia theo nhóm như một giới hạn.")
tu_kiem(["ket_qua_huan_luyen.json có ba mục CU, G, K."])

# ============================================================
h("Bước 8. So mô hình mới với mô hình cũ")
nhan("Làm gì:", "Chạy script 19: lọc ra các ảnh test v2 mà mô hình cũ chưa từng thấy, rồi chấm cả mô hình cũ và mới trên đúng các ảnh đó.")
nhan("Vì sao:", "Như bước 1 đã nói, hai tập test chồng lên tập train của nhau. Chỉ trên phần không chồng thì phép so mới công bằng.")
nhan("Làm thế nào:", "Script này không cần biến môi trường; nó tự đọc cả hai bộ dữ liệu.")
code("$P 19_huan_luyen_dataset_v2.py V2a035_96 V2a035_160")
nhan("Kết quả phải thấy:", "ket_qua_v2/so_voi_ban_cu/ket_qua.json và goi_ban_giao.json.")
table(["Mô hình", "Cũ", "Mới", f"Ripe nền tối đúng: cũ → mới (trên {GB['n_toi']})", "Ripe nền tối → Rotten: cũ → mới"],
      [[d["nhan"], pct(d["cu"]["acc"], 1), pct(d["moi"]["acc"], 1), f"{d['cu']['toi']} → {d['moi']['toi']}", f"{d['cu']['toi_thanh_rotten']} → {d['moi']['toi_thanh_rotten']}"] for d in GB["dong"]],
      [4, 2, 2, 4.4, 4.2], size=10.5, ten=f"Mô hình cũ và mới trên {GB['n_sach']} ảnh test v2 mà mô hình cũ chưa thấy")
d0 = GB["dong"][0]
nhan("Đọc kết quả:", f"Mô hình chính int8 tăng từ {pct(d0['cu']['acc'], 1)} lên {pct(d0['moi']['acc'], 1)}. Trong {GB['n_toi']} ảnh quả chín nền tối, số ảnh bị đoán thành Rotten giảm từ {d0['cu']['toi_thanh_rotten']} xuống {d0['moi']['toi_thanh_rotten']}. "
     "Lỗi nền tối trên ảnh của bộ dữ liệu đã giảm rõ.")
nhan("Lỗi hay gặp:", f"Đọc bảng này là “đã hết lỗi nền tối”. Trong {GB['n_sach']} ảnh so sánh có 448 ảnh cùng nguồn với ảnh mới thêm vào train, nên mô hình mới có lợi thế. "
     "Kết hợp với bước 6: mô hình tốt hơn trên kiểu nền tối có trong bộ dữ liệu, nhưng vẫn sai khi gặp nền lạ.")
tu_kiem([f"goi_ban_giao.json ghi n_sach = {GB['n_sach']}, n_toi = {GB['n_toi']}."])

# ============================================================
h("Bước 9. Đóng gói bàn giao và viết hướng dẫn cho SV3, SV4")
nhan("Làm gì:", "Chạy script 18 ở chế độ v2 để gom mô hình vào mo_hinh_v2/ và sinh hai file hướng dẫn.")
nhan("Làm thế nào:", "")
code("""$P 18_ban_giao_sv3_sv4.py
cd mo_hinh_v2
$P chay_thu.py --anh anh_mau/Rotten_1.png
$P chay_thu.py --thu_muc ../../Dataset_v2/test
cd ..""")
nhan("Kết quả phải thấy:", f"mo_hinh_v2/ có {len(DSM)} file .tflite ({sum(1 for r in DSM if '/' not in r['file'])} mô hình chính và {sum(1 for r in DSM if '/' in r['file'])} ứng viên), chay_thu.py, labels.txt, "
     "danh_sach_mo_hinh.csv, phieu_do_SV3.csv, thư mục anh_mau/ (12 ảnh kèm dap_an.csv). Ở thư mục HaMi_SV2 có Nhom09_SV2_HaMi_Huong_dan_cho_SV3_v2.docx và ..._cho_SV4_v2.docx. "
     f"Lệnh chấm cả thư mục test phải in ra {pct(c5['test_acc_int8'])} cho mô hình chính int8.")
table(["File", "Ảnh", "Kiểu", "KB", "Test"],
      [[r["file"].split("/")[-1], r["anh_vao"], r["kieu"], r["kb"].replace(".", ","), pct(r["test_accuracy"])] for r in DSM],
      [7.2, 1.5, 2, 2, 2.4], size=10, ten=f"Các mô hình trong gói mo_hinh_v2 (test {so(NTE)} ảnh, đo trên máy tính)")
nhan("Lỗi hay gặp:", "Sửa tay file trong mo_hinh_v2/. Lần chạy script 18 sau sẽ ghi đè; muốn đổi gì thì sửa script.")
tu_kiem(["chay_thu.py đoán Rotten_1.png là Rotten.", "Điểm chấm lại trên thư mục test khớp với danh_sach_mo_hinh.csv."])

# ============================================================
h("Bước 10. Đưa lên GitHub")
nhan("Làm gì:", "Commit kết quả v2 lên một nhánh riêng, không đụng nhánh main.")
nhan("Làm thế nào:", "")
code("""git checkout -b sv2-dataset-v2
git add -A
git status          # xem lai truoc khi commit
git commit -m "SV2: huan luyen lai tren bo du lieu v2"
git push -u origin sv2-dataset-v2""")
nhan("Lỗi hay gặp:", "Đẩy nhầm file không nên đẩy. Trước khi commit, đọc git status và chắc rằng không có file .env (chứa khoá Edge Impulse), file zip dữ liệu, "
     "thư mục bài báo, và các file .npy, .h5 lớn. Các thứ này đã nằm trong .gitignore. Kho của nhóm phải để ở chế độ riêng tư.")
tu_kiem(["git status sạch sau khi push.", "Trên GitHub thấy nhánh sv2-dataset-v2, nhánh main không đổi."])

# ============================================================
h("Chạy lại toàn bộ bằng một lần gõ")
para("Khi SV1 gửi bộ dữ liệu mới nữa, đặt nó vào Project/Dataset_v3 (không ghi đè Dataset_v2), đổi ba biến cho khớp rồi chạy chuỗi dưới đây. Trên máy đã dùng, cả chuỗi mất khoảng 3 giờ 15 phút.")
code("""export DS=Dataset_v2 KQ=ket_qua_v2 MH=mo_hinh_v2
P=~/.venvs/ce340/bin/python
$P 02_huan_luyen_mobilenetv2.py
$P 06_khao_sat_thiet_bi_bien.py
$P 15_sua_int8_96.py V2a035_96 V2a035_128 V2a035_160
$P 14_go_loi_int8_tung_tang.py
$P 16_grad_cam_va_nen.py
$P 07_chan_doan_int8.py V2a035_96 V3Smin_160
$P 12_chia_theo_qua.py
$P 13_huan_luyen_chia_theo_qua.py
$P 19_huan_luyen_dataset_v2.py V2a035_96 V2a035_160
$P 18_ban_giao_sv3_sv4.py
$P 21_viet_huong_dan_tung_buoc_v2.py""")
para("Script 19 đang ghi cứng tên Dataset_v2 và ket_qua_v2; với một bộ dữ liệu mới nữa thì phải sửa tên trong script đó. Các script còn lại đọc ba biến môi trường.", italic=True)

h("Những việc chưa làm trong lần v2")
bullet("chưa đưa mô hình v2 lên Edge Impulse.")
bullet("chưa chạy lại script 01 (thống kê dữ liệu) cho bộ v2; bảng số ảnh ở bước 1 đếm trực tiếp từ thư mục.")
bullet("chưa viết lại các báo cáo của bản v1 (script 04, 05, 10, 17) theo số v2.")
bullet("chưa có bộ ảnh chụp thật trên nền đen để chấm; lỗi hai bản _sua trên điện thoại chưa rõ nguyên nhân.")

out = os.path.join(HERE, "Nhom09_SV2_HaMi_Huong_dan_tung_buoc_v2.docx")
doc.save(out); print("Da luu:", out)
