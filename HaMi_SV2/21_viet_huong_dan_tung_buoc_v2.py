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
ND = J(KQ, "kiem_tra_nen_den", "ket_qua.json")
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
     "Mọi con số lấy từ thư mục ket_qua_v2/ và mo_hinh_v2/. Số trong ngoặc vuông, ví dụ [3], chỉ tài liệu ở mục Nguồn tham khảo cuối file.")

h("Kết quả chính, đọc trong hai phút", 2)
_c5 = {r["cau_hinh"]: r for r in rows}[CC["duoc_chon"]]
bullet(f"{so(NTR + NVA + NTE)} ảnh, ba lớp bằng nhau; train / val / test là {so(NTR)} / {so(NVA)} / {so(NTE)}.", "Dữ liệu v2:")
bullet(f"cấu hình {CC['duoc_chon']} (MobileNetV2, ảnh 160×160, α 0,35, không fine-tune), giống bản v1. Trên test: float32 {pct(_c5['test_acc_f32'])}, int8 {pct(_c5['test_acc_int8'])}, file int8 nặng {_c5['kb_int8'].replace('.', ',')} KB.", "Mô hình chính:")
bullet(f"trên {GB['n_sach']} ảnh mô hình cũ chưa thấy, bản int8 tăng từ {pct(GB['dong'][0]['cu']['acc'], 1)} lên {pct(GB['dong'][0]['moi']['acc'], 1)} (bước 8).", "So với v1:")
bullet(f"khi chia lại dữ liệu để ảnh gần trùng không nằm ở cả train lẫn test, float32 còn {pct(CQ['K']['test_float32_tb'])} (bước 7). Con số 97% vì vậy là con số lạc quan.", "Giới hạn thứ nhất:")
bullet(f"mô hình vẫn dựa một phần vào nền. Quả nhỏ trên nền đen dễ bị đoán thành Rotten; khung đen không có quả cũng ra Rotten {pct(ND['mau/den']['v2_int8'][1], 0)} (bước 6 và 11). Chưa có cách sửa.", "Giới hạn thứ hai:")
bullet("hai bản có đuôi _sua chạy đúng trên máy tính nhưng SV3 báo sai trên Android, chưa rõ nguyên nhân (bước 5). Ứng dụng dùng bản không có đuôi _sua.", "Việc còn treo:")

h("Vài từ dùng trong tài liệu", 2)
bullet("phần MobileNetV2 đã học sẵn trên ImageNet, biến một ảnh thành một dãy số mô tả ảnh. Dãy số đó gọi là đặc trưng.", "Mạng nền, đặc trưng:")
bullet("vài lớp nhỏ đặt sau mạng nền, đọc đặc trưng và cho ra ba xác suất Ripe, Rotten, Unripe. Đây là phần nhóm tự huấn luyện.", "Lớp đầu ra:")
bullet("hệ số độ rộng của MobileNet. α nhỏ thì mạng ít kênh hơn, file nhẹ hơn và thường kém chính xác hơn.", "α (alpha):")
bullet("sau khi huấn luyện lớp đầu ra, mở khoá thêm một phần mạng nền và huấn luyện tiếp với tốc độ học nhỏ.", "Fine-tune:")
bullet("số khởi tạo cho phần ngẫu nhiên (trọng số ban đầu, thứ tự ảnh). Đổi seed là huấn luyện lại một lần khác với cùng cấu hình.", "Seed:")
bullet("float32 lưu mỗi trọng số bằng số thực 32 bit. int8 lưu bằng số nguyên 8 bit, file nhỏ hơn nhiều (ở đây 629 KB so với 1.638 KB) và chạy được trên vi điều khiển, nhưng có thể mất độ chính xác.", "float32, int8:")
bullet("cách tô màu lên ảnh để thấy vùng nào ảnh hưởng nhiều nhất tới dự đoán của mô hình [7].", "Grad-CAM:")
bullet("cách đoán không cần huấn luyện: tìm ảnh train giống ảnh đang xét nhất rồi lấy nhãn của nó.", "1-NN:")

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
    ["11", "Kiểm tra lỗi nền đen trên file bàn giao", "23", "ket_qua_v2/kiem_tra_nen_den/"],
], [1.3, 5.8, 3.0, 6.4], size=10.5, ten="Mười một bước của lần huấn luyện lại (bước 11 làm thêm sau ngày 13/12)")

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
nhan("Làm gì:", "Chạy lại script 02 với đúng 7 cấu hình C1–C7 của bản v1, trên bộ v2. Bảy cấu hình khác nhau ở kích thước ảnh, α, tốc độ học, số epoch và có fine-tune hay không. Kiến trúc là MobileNetV2 [1].")
nhan("Vì sao:", "Giữ nguyên cấu hình thì mới so được v1 với v2: khác biệt về kết quả là do dữ liệu, không phải do đổi cách huấn luyện.")
nhan("Làm thế nào:", "")
code("$P 02_huan_luyen_mobilenetv2.py")
a, b_ = tg("02")
nhan("Kết quả phải thấy:", f"Lần chạy ngày 12/12 bắt đầu {a}, xong {b_}. Trong ket_qua_v2/huan_luyen/ có 7 thư mục C1–C7, file tong_hop.csv và cach_chon.json. "
     "Trong mo_hinh_v2/ có tomato_mobilenetv2_float32.tflite và tomato_mobilenetv2_int8.tflite.")
table(["Cấu hình", "Ảnh", "α", "Tốc độ học", "Epoch", "Fine-tune", "Val float32", "Test float32", "Test int8", "Chọn"],
      [[r["cau_hinh"], r["anh"], r["alpha"].replace(".", ","), r["lr"].replace(".", ","), r["epoch"], "có" if r["fine_tune"] != "0" else "không",
        pct(r["val_acc_f32"]), pct(r["test_acc_f32"]), pct(r["test_acc_int8"]), "✔" if r["chon"] else ""] for r in rows],
      [1.8, 1.1, 1.1, 1.8, 1.3, 1.7, 2.1, 2.1, 1.9, 1.2], size=10, ten=f"Bảy cấu hình trên bộ v2 (tập test {so(NTE)} ảnh)")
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
nhan("Làm gì:", "Chạy lại script 06: MobileNetV2 (α 0,35 và 0,50) và MobileNetV3 (Small, Small-minimalistic), ảnh 96, 128, 160, mỗi cấu hình 3 seed. MobileNetV3 là kiến trúc ra sau, thiết kế cho điện thoại [2].")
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
_c96 = SUA["V2a035_96"]["42"]["cm_truoc"]; _s96 = SUA["V2a035_96"]["42"]["cm_sau"]
nhan("Vì sao:", "Chuyển sang int8 là làm tròn mọi con số trong mạng về 256 mức [3], [4]. Mạng càng nhỏ và ảnh càng nhỏ thì sai số làm tròn càng dễ làm đặc trưng lệch đi [5]. "
     "Lớp đầu ra được huấn luyện trên đặc trưng float32, nên khi nhận đặc trưng đã lệch thì nó đoán sai theo một hướng cố định, không phải sai ngẫu nhiên.")
nhan("", f"Ví dụ với ảnh 96×96 (seed 42): trong {sum(_c96[0])} ảnh Ripe của tập test, bản int8 đoán {_c96[0][1]} ảnh thành Rotten và chỉ đúng {_c96[0][0]} ảnh. "
     f"Cách sửa: giữ nguyên mạng nền int8, cho nó chạy trên ảnh train để lấy đặc trưng đã lệch, rồi huấn luyện lại riêng lớp đầu ra trên chính các đặc trưng đó. "
     f"Sau khi sửa, số ảnh Ripe bị đoán thành Rotten còn {_s96[0][1]} và số đúng là {_s96[0][0]}. Mô hình sau khi sửa vẫn 100% int8, cùng kích thước, cùng tốc độ.")
nhan("", "Hướng sai không giống nhau ở mọi cấu hình: ảnh 96 và 160 sai chủ yếu là Ripe thành Rotten, ảnh 128 thì Rotten thành Ripe nhiều hơn. "
     "Cách sửa này do nhóm ghép từ ý sửa sai lệch sau lượng tử hoá trong [5], [6], không lấy nguyên từ bài nào. Nó không phải là huấn luyện có tính tới lượng tử hoá (QAT) như trong [3], vì mạng nền không được huấn luyện lại.")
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
nhan("Làm gì:", "Chạy script 16: Grad-CAM [7], [8], che viền / che giữa ảnh, và thay nền nhân tạo cho các ảnh test nền trắng. "
     "Chuyện mô hình phân loại ảnh dựa vào nền thay vì vật thể là hiện tượng đã được ghi nhận [9].")
nhan("Vì sao:", "Lý do có bộ v2 là lỗi nền tối. Phải đo xem sau khi thêm dữ liệu, mô hình còn dựa vào nền hay không.")
nhan("Làm thế nào:", "")
code("$P 16_grad_cam_va_nen.py")
nhan("Kết quả phải thấy:", "ket_qua_v2/grad_cam/ket_qua.json và hai ảnh grad_cam_mau.jpg, doi_nen_mau.jpg.")
nhan("Chú ý:", "Script 16 không đo file bàn giao. Nó tự huấn luyện một mô hình riêng cùng cấu hình 160×160, α 0,35 và lấy trọng số ở epoch cuối, rồi đo trên mô hình đó. "
     "Vì vậy các con số của bước này là của mô hình riêng đó, không phải của tomato_mobilenetv2_int8.tflite. Con số đo trên chính file bàn giao nằm ở bước 11.")
dn, dn_cu = GC["doi_nen"]["ket_qua"], GC_CU["doi_nen"]["ket_qua"]
TEN_NEN = {"goc (trang)": "Gốc (trắng)", "den": "Đen", "xam": "Xám", "go nau": "Gỗ nâu", "xanh la": "Xanh lá", "do": "Đỏ"}
table(["Nền", "v1", "v2", "v2: Ripe", "v2: Rotten", "v2: Unripe"],
      [[TEN_NEN.get(k, k), pct(dn_cu[k]["accuracy"], 1) if k in dn_cu else "–", pct(v["accuracy"], 1)] + [pct(v["recall"][c], 0) for c in CLASSES] for k, v in dn.items()],
      [3, 2.4, 2.4, 2.6, 2.6, 2.6], ten=f"Accuracy khi thay nền cho {GC['doi_nen']['so_anh']} ảnh test nền trắng của bộ v2, đo trên mô hình riêng của script 16 (cột v1 đo trên ảnh nền trắng của test cũ)")
figure(os.path.join(KQ, "grad_cam", "doi_nen_mau.jpg"), 15, "Hình 2. Ví dụ ảnh thay nền và dự đoán của mô hình riêng của script 16")
nhan("Đọc kết quả:", f"Trên nền gốc mô hình đúng {pct(dn['goc (trang)']['accuracy'], 1)}. Thay sang nền đen còn {pct(dn['den']['accuracy'], 1)}, nền đỏ còn {pct(dn['do']['accuracy'], 1)}. "
     f"Trên nền đen và nền đỏ, lớp Rotten đúng 100% vì mô hình dồn dự đoán về Rotten. Chỉ dùng màu viền ảnh đã đoán đúng nhãn {pct(GC['chi_mau_vien']['accuracy'], 0)} "
     f"(đoán bừa là {pct(GC['chi_mau_vien']['doan_bua_lop_dong_nhat'], 0)}), tức bản thân dữ liệu vẫn để lộ nhãn qua nền.")
_g = GC["grad_cam"]
nhan("", f"Grad-CAM: trung bình {pct(_g['ti_le_chu_y_o_giua'], 0)} phần chú ý nằm ở vùng giữa ảnh, nơi thường có quả (nếu chú ý trải đều thì con số này là {pct(_g['neu_trai_deu'], 0)}). "
     "Mô hình có nhìn vào quả, nhưng không chỉ nhìn vào quả.")
nhan("", "Kết luận: thêm ảnh nền tối chưa làm mô hình bỏ được thói quen dựa vào nền. Đây là hạn chế chính còn lại và phải ghi rõ trong báo cáo.")
nhan("Lỗi hay gặp:", "Lấy con số nền đen ở bảng trên làm con số của mô hình bàn giao (xem mục Chú ý). "
     "Cột v1 và cột v2 đo trên hai nhóm ảnh khác nhau, nên chỉ đọc là xu hướng, không phải so sánh chặt. "
     "Cách thay nền của script 16 chỉ thay các điểm ảnh trắng tinh, nên quanh quả còn sót mảng nền cũ và bóng đổ; ảnh thay nền vì vậy không giống ảnh chụp thật trên nền đen. "
     "Chưa có bộ ảnh chụp thật trên nền đen để chấm.")
tu_kiem(["ket_qua.json có mục doi_nen với 6 loại nền."])

# ============================================================
h("Bước 7. Kiểm tra cách chia dữ liệu")
nhan("Làm gì:", "Chạy script 12 (gom các ảnh gần giống nhau thành nhóm rồi chia lại theo nhóm) và 13 (huấn luyện trên từng cách chia).")
nhan("Vì sao:", "Bộ dữ liệu có nhiều ảnh gần trùng (cùng một quả, khác góc chụp hoặc đã tăng cường). Nếu ảnh gần trùng rơi vào cả train lẫn test thì điểm test cao giả. "
     "Hiện tượng này gọi là rò rỉ dữ liệu [10]; bài [11] chia tập theo quả để tránh nó. Phép kiểm 1-NN là nhóm tự thêm để đo mức rò rỉ.")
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
nhan("", f"Dòng đầu của bảng ({pct(CQ['CU']['test_float32_tb'])} và {pct(CQ['CU']['test_int8_tb'])}) khác con số của C5 ở bước 3 ({pct(c5['test_acc_f32'])} và {pct(c5['test_acc_int8'])}) "
     "vì bảng này là trung bình 3 lần huấn luyện với 3 seed, còn bước 3 là một lần huấn luyện. Hai con số không mâu thuẫn; chênh lệch cho thấy mức dao động giữa các lần chạy.")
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
nhan("", f"“Nền tối” ở bước này tính theo script 19: trung vị độ sáng của viền ảnh dưới 85 (thang 0–255). Tiêu chí này lỏng nên ra {GB['n_toi']} ảnh Ripe. "
     f"Bước 11 dùng tiêu chí chặt hơn (viền gần như đen hẳn) nên cả tập test chỉ có {ND['dem/Dataset_v2/test']['den'][0]} ảnh Ripe nền đen. Khi đọc hai bước phải nhớ hai con số này đếm theo hai cách.")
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
git add HaMi_SV2
git status          # xem lai truoc khi commit
git commit -m "SV2: huan luyen lai tren bo du lieu v2"
git push -u origin sv2-dataset-v2""")
nhan("Lỗi hay gặp:", "Đẩy nhầm file không nên đẩy. Dùng git add HaMi_SV2 thay cho git add -A để không gom nhầm file ở thư mục khác. Trước khi commit, đọc git status và chắc rằng không có file .env (chứa khoá Edge Impulse), file zip dữ liệu, "
     "thư mục bài báo, và các file .npy, .h5 lớn. Các thứ này đã nằm trong .gitignore. Kho của nhóm phải để ở chế độ riêng tư.")
tu_kiem(["git status sạch sau khi push.", "Trên GitHub thấy nhánh sv2-dataset-v2, nhánh main không đổi."])

# ============================================================
h("Bước 11. Kiểm tra lỗi nền đen trên chính file bàn giao")
nhan("Làm gì:", "Chạy script 23. Nó nạp thẳng các file .tflite trong mo_hinh_v2/ (và mô hình v1 trong mo_hinh/) rồi đo năm việc: đếm ảnh theo kiểu nền, chấm test theo kiểu nền, "
     "đưa vào khung một màu không có quả, thu nhỏ quả trên ảnh nền đen thật, và thay nền trắng sang đen.")
nhan("Vì sao:", "Sau khi bàn giao, SV4 thử APK và thấy quả cà chua trên nền đen vẫn hay bị đoán thành hỏng, dù bước 8 cho thấy lỗi đã giảm. Bước 6 đo trên một mô hình riêng nên không trả lời được cho file bàn giao.")
nhan("Làm thế nào:", "Script này không cần biến môi trường.")
code("$P 23_kiem_tra_nen_den.py")
nhan("Kết quả phải thấy:", "ket_qua_v2/kiem_tra_nen_den/ket_qua.json.")
_d = ND["dem/Dataset_v2/train"]
table(["Kiểu nền (train v2)", "Ripe", "Rotten", "Unripe"], [["Đen", *_d["den"]], ["Trắng", *_d["trang"]], ["Khác", *[so(v) for v in _d["khac"]]]],
      [5, 3, 3, 3], ten="Số ảnh train v2 theo kiểu nền (đen: viền ảnh có trung vị max(R,G,B) dưới 50; trắng: trung vị min(R,G,B) trên 200)")
_tl = [("1.0", "100% (ảnh gốc)"), ("0.8", "80%"), ("0.6", "60%"), ("0.45", "45%"), ("0.3", "30%")]
_nl = ND["thu_nho_den/v2_int8/1.0"]["n_lop"]
table(["Cạnh quả so với khung", "Accuracy", "Ripe đúng", "Rotten đúng", "Unripe đúng", "Số ảnh bị đoán là Rotten"],
      [[t, pct(ND[f"thu_nho_den/v2_int8/{k}"]["acc"], 1)] + [pct(v, 0) for v in ND[f"thu_nho_den/v2_int8/{k}"]["recall"]] + [ND[f"thu_nho_den/v2_int8/{k}"]["du_doan"][1]] for k, t in _tl],
      [4, 2.2, 2.2, 2.4, 2.4, 3.3], size=10.5, ten=f"Thu nhỏ quả trên {sum(_nl)} ảnh test nền đen thật ({_nl[0]} Ripe, {_nl[1]} Rotten, {_nl[2]} Unripe), mô hình chính int8")
_kd = ND["mau/den"]; _dn = ND["doi_nen/v2_int8/den"]; _dg = ND["doi_nen/v2_int8/trang goc"]
nhan("Đọc kết quả:", f"Có ba điều. Một: ảnh nền đen trong train lệch lớp, Ripe chỉ có {_d['den'][0]} ảnh trong khi Rotten có {_d['den'][1]} và Unripe có {_d['den'][2]}, nên mô hình học được rằng nền đen thường đi với quả hỏng. "
     f"Hai: đưa vào một khung đen hoàn toàn không có quả, mô hình chính int8 trả lời Rotten với xác suất {pct(_kd['v2_int8'][1], 0)}. "
     f"Ba: khi quả đầy khung, mô hình đúng {pct(ND['thu_nho_den/v2_int8/1.0']['acc'], 1)}; quả càng nhỏ thì càng sai và sai về phía Rotten, tới mức quả chiếm 30% cạnh khung thì Ripe chỉ còn đúng {pct(ND['thu_nho_den/v2_int8/0.3']['recall'][0], 0)}.")
nhan("", f"Phép thay nền trắng sang đen trên file bàn giao: từ {pct(_dg['acc'], 1)} xuống {pct(_dn['acc'], 1)} (Ripe đúng {pct(_dn['recall'][0], 0)}). Con số này khác 67,5% ở bước 6 vì bước 6 đo một mô hình khác.")
nhan("", "Kết luận: lỗi trên APK có nguyên nhân rõ. Khi chụp bằng điện thoại, quả thường nhỏ hơn trong khung so với ảnh của bộ dữ liệu, và phần nền đen chiếm nhiều diện tích kéo dự đoán về Rotten. Đây là một trường hợp của hiện tượng mô hình dựa vào nền đã nêu trong [9].")
nhan("Lỗi hay gặp:", f"Kết luận quá mạnh từ {_nl[0]} ảnh Ripe nền đen: sai một ảnh đã là 10 điểm phần trăm. Ảnh thu nhỏ là ảnh ghép (thêm viền đen quanh ảnh thật), chưa phải ảnh chụp bằng điện thoại. "
     "Tập test chỉ có rất ít ảnh Ripe nền đen, đó cũng là lý do con số 97% không để lộ lỗi này.")
tu_kiem(["ket_qua.json có các mục dem/, test/, mau/, thu_nho_den/, doi_nen/."])

# ============================================================
h("Chạy lại toàn bộ bằng một lần gõ")
para("Khi SV1 gửi bộ dữ liệu mới nữa, đặt nó vào Project/Dataset_v3 (không ghi đè Dataset_v2), đổi ba biến cho khớp rồi chạy chuỗi dưới đây. Trên máy đã dùng, từ script 02 tới script 13 mất khoảng 3 giờ 15 phút; chưa tính các script 19, 18, 23.")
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
$P 23_kiem_tra_nen_den.py
$P 21_viet_huong_dan_tung_buoc_v2.py""")
para("Script 19 và 23 đang ghi cứng tên Dataset_v2 và ket_qua_v2; với một bộ dữ liệu mới nữa thì phải sửa tên trong các script đó. Các script còn lại đọc ba biến môi trường.", italic=True)

h("Những việc chưa làm trong lần v2")
bullet("chưa đưa mô hình v2 lên Edge Impulse.")
bullet("chưa chạy lại script 01 (thống kê dữ liệu) cho bộ v2; bảng số ảnh ở bước 1 đếm trực tiếp từ thư mục.")
bullet("chưa viết lại các báo cáo của bản v1 (script 04, 05, 10, 17) theo số v2.")
bullet("chưa có bộ ảnh chụp thật trên nền đen để chấm; lỗi hai bản _sua trên điện thoại chưa rõ nguyên nhân.")
bullet("chưa có cách sửa lỗi nền đen. Hướng có thể thử là huấn luyện với ảnh quả ở nhiều kích thước và trên nhiều kiểu nền, để nền không còn giúp đoán nhãn [9]; việc này chưa làm.")
bullet("Grad-CAM ở script 16 tính trên xác suất sau softmax; cách chuẩn trong [7] là tính trên điểm trước softmax. Đã đo lại riêng, kết luận không đổi, nhưng script chưa sửa.")

h("Nguồn tham khảo")
para("Số liệu trong tài liệu là do nhóm tự chạy. Các phương pháp dưới đây lấy từ tài liệu đã công bố. Bài có ghi “thư mục bài báo” là bài nhóm đã lưu trong thư mục Bài báo khoa học; "
     "ba bài [1], [7], [9] chưa có trong thư mục đó, thông tin lấy từ trang arXiv của bài.")
for i, x in enumerate([
    "Sandler M., Howard A., Zhu M., Zhmoginov A., Chen L.-C. (2018). MobileNetV2: Inverted Residuals and Linear Bottlenecks. CVPR, tr. 4510–4520. arXiv:1801.04381. Dùng ở bước 3, 4.",
    "Howard A. và cộng sự (2019). Searching for MobileNetV3. ICCV. Thư mục bài báo, số 12. Dùng ở bước 4.",
    "Jacob B. và cộng sự (2018). Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference. CVPR. Thư mục bài báo, số 11. Dùng ở bước 5.",
    "Krishnamoorthi R. (2018). Quantizing deep convolutional networks for efficient inference: A whitepaper. arXiv:1806.08342. Thư mục bài báo, số 08. Dùng ở bước 5.",
    "Nagel M. và cộng sự (2021). A White Paper on Neural Network Quantization. arXiv:2106.08295. Thư mục bài báo, số 09. Dùng ở bước 5 (quy trình gỡ lỗi từng tầng).",
    "Nagel M. và cộng sự (2019). Data-Free Quantization Through Weight Equalization and Bias Correction. ICCV. Thư mục bài báo, số 10. Dùng ở bước 5.",
    "Selvaraju R. R., Cogswell M., Das A., Vedantam R., Parikh D., Batra D. (2017). Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization. ICCV. arXiv:1610.02391. Dùng ở bước 6.",
    "Quach L.-D. và cộng sự (2023). Explainable Deep Learning Models With Gradient-Weighted Class Activation Mapping for Smart Agriculture. IEEE Access. Thư mục bài báo, số 02. Dùng ở bước 6.",
    "Xiao K., Engstrom L., Ilyas A., Madry A. (2020). Noise or Signal: The Role of Image Backgrounds in Object Recognition. arXiv:2006.09994. Dùng ở bước 6, 11.",
    "Kapoor S., Narayanan A. (2023). Leakage and the Reproducibility Crisis in Machine-Learning-Based Science. Patterns. Thư mục bài báo, số 13. Dùng ở bước 7.",
    "Waseem M. và cộng sự (2025). Automated Tomato Maturity Estimation Using an Optimized Residual Model with Pruning and Quantization Techniques. arXiv:2503.10940. Thư mục bài báo, số 03. Dùng ở bước 7.",
], 1):
    p = doc.add_paragraph(); p.add_run(f"[{i}] ").bold = True; p.add_run(x); p.paragraph_format.space_after = Pt(4); p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.8)
para("Phần mềm: TensorFlow 2.16 và TensorFlow Lite (huấn luyện, chuyển đổi int8), Keras 3, NumPy, SciPy, Pillow, python-docx.", italic=True)

out = os.path.join(HERE, "Nhom09_SV2_HaMi_Huong_dan_tung_buoc_v2.docx")
doc.save(out); print("Da luu:", out)
