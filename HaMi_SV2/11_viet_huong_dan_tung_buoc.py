"""
CE340 - Nhom 09 - SV2: tao file Word "huong dan tung buoc" - viet kieu cam tay chi viec:
moi buoc gom lam gi, vi sao, lam the nao, ket qua phai thay, cach doc ket qua, loi hay gap.
Chay:  ~/.venvs/ce340/bin/python 11_viet_huong_dan_tung_buoc.py
"""
import os, json, csv
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
KQ = os.path.join(HERE, "ket_qua")
CLASSES = ["Ripe", "Rotten", "Unripe"]
clean = json.load(open(os.path.join(KQ, "du_lieu", "thong_ke.json")))
DG = json.load(open(os.path.join(KQ, "danh_gia_sv1", "kiem_tra.json")))
HT = json.load(open(os.path.join(KQ, "danh_gia_sv1", "huan_luyen_thu.json")))
best = json.load(open(os.path.join(HERE, "mo_hinh", "cau_hinh_duoc_chon.json")))
rows = list(csv.DictReader(open(os.path.join(KQ, "huan_luyen", "tong_hop.csv"))))
CC = json.load(open(os.path.join(KQ, "huan_luyen", "cach_chon.json")))
EI = json.load(open(os.path.join(KQ, "edge_impulse", "ket_qua_edge_impulse.json")))
EIL = json.load(open(os.path.join(KQ, "edge_impulse", "danh_gia_lai_tren_may.json")))
RS = json.load(open(os.path.join(KQ, "edge_impulse", "thu_kieu_co_anh.json")))
TBB = json.load(open(os.path.join(KQ, "thiet_bi_bien", "tong_hop.json")))
CD = json.load(open(os.path.join(KQ, "thiet_bi_bien", "chan_doan_int8.json")))
HIST = list(csv.DictReader(open(os.path.join(KQ, "huan_luyen", best["name"], "history.csv"))))
B = best["name"]; f32, i8 = best["float32"], best["int8"]
R = {r["cau_hinh"]: r for r in rows}
TB = {r["cau_hinh"]: r for r in TBB}
cf, ci = f32["test"]["confusion_matrix"], i8["test"]["confusion_matrix"]
NT = best["n_test"]


def pct(x, d=2):
    return f"{100 * float(x):.{d}f}".replace(".", ",") + "%"


def num(x, d=1):
    return f"{float(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def vn(x):
    return str(x).replace(".", ",")


doc = Document()
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(13)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for s in doc.sections:
    s.left_margin = Cm(3); s.right_margin = Cm(2); s.top_margin = Cm(2); s.bottom_margin = Cm(2)
_n = [0]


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
    """Doan co nhan in dam o dau: Lam gi / Vi sao / ..."""
    p = doc.add_paragraph(); p.add_run(lead + " ").bold = True; p.add_run(text)
    p.paragraph_format.space_after = Pt(5)
    return p


def bullet(text, lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if lead:
        p.add_run(lead + " ").bold = True
    p.add_run(text); p.paragraph_format.space_after = Pt(3)


def step(text, lead=None):
    _n[0] += 1
    p = doc.add_paragraph(); p.add_run(f"{_n[0]}. ").bold = True
    if lead:
        p.add_run(lead + " ").bold = True
    p.add_run(text)
    p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.6); p.paragraph_format.space_after = Pt(3)


def code(text):
    """Khoi lenh / doan ma: chu Courier New, nen xam."""
    for line in text.strip("\n").split("\n"):
        p = doc.add_paragraph(); r = p.add_run(line if line else " ")
        r.font.name = "Courier New"; r.font.size = Pt(10); r._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        p.paragraph_format.left_indent = Cm(0.5); p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
        shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "EDEDED")
        p._p.get_or_add_pPr().append(shd)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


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
            if i and len(str(x)) < 22:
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


def tu_kiem(items):
    p = para("Tự kiểm tra trước khi sang bước sau", bold=True); p.paragraph_format.keep_with_next = True
    for x in items:
        q = doc.add_paragraph(); q.add_run("☐ " + x); q.paragraph_format.left_indent = Cm(0.5); q.paragraph_format.space_after = Pt(2)


tg = {c: sum(clean["goc"][sp][c] for sp in clean["goc"]) for c in CLASSES}
ts = {c: sum(clean["sach"][sp][c] for sp in clean["sach"]) for c in CLASSES}
tr = clean["sach"]["train"]; ntr = sum(tr.values())
cw = best["class_weight"]
_c14 = [R[c] for c in ("C1", "C2", "C3", "C4")]
_i96 = f"{pct(min(float(r['test_acc_int8']) for r in _c14), 0)[:-1]}–{pct(max(float(r['test_acc_int8']) for r in _c14), 0)}"
_f96 = f"{pct(min(float(r['test_acc_f32']) for r in _c14), 0)[:-1]}–{pct(max(float(r['test_acc_f32']) for r in _c14), 0)}"
_dat = [r for r in TBB if r["dat_muc_tieu"]]
_v3 = [r for r in TBB if r["kien_truc"].startswith("MobileNetV3")]
_v3f = f"{pct(min(r['test_f32_tb'] for r in _v3), 0)[:-1]}–{pct(max(r['test_f32_tb'] for r in _v3), 0)}"
_v3i = f"{pct(min(r['test_int8_tb'] for r in _v3), 0)[:-1]}–{pct(max(r['test_int8_tb'] for r in _v3), 0)}"
_sv1 = HT["SV1"]; _nen = _sv1["nen_theo_lop"]
_rs = {k: v for k, v in RS.items() if k != "ghi_chu"}

# ============================================================
para("ĐỒ ÁN CE340 – NHÓM 09 – NHẬN DẠNG VÀ PHÂN LOẠI CÀ CHUA", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
para("HƯỚNG DẪN TỪNG BƯỚC PHẦN HUẤN LUYỆN MÔ HÌNH", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=16)
para("Làm gì, vì sao làm, làm thế nào, đọc kết quả ra sao", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
para("Phần việc của SV2 – Vũ Thị Hà Mi (25210299) · số liệu trên bộ dữ liệu do SV1 làm sạch, cập nhật 01/12/2026", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

h("Cách dùng tài liệu này")
para("Tài liệu này đi lại toàn bộ phần việc của SV2 theo đúng thứ tự đã làm, viết cho người chưa từng huấn luyện mô hình. "
     "Đọc xong, bạn phải tự làm lại được từ đầu, và trả lời được câu hỏi “vì sao làm bước đó” khi giảng viên hỏi.")
para("Mỗi bước có cùng một khuôn:")
bullet("việc cần làm, nói trong một hai câu.", "Làm gì:")
bullet("lý do phải có bước này, và điều gì xảy ra nếu bỏ qua.", "Vì sao:")
bullet("lệnh phải gõ, hoặc nút phải bấm, theo thứ tự.", "Làm thế nào:")
bullet("con số, file hoặc màn hình cho biết bước đó đã chạy đúng.", "Kết quả phải thấy:")
bullet("ý nghĩa của kết quả và điều rút ra.", "Đọc kết quả:")
bullet("những chỗ mình đã vấp khi làm, và cách xử lý.", "Lỗi hay gặp:")
para("Các lệnh trong khung xám gõ trong Terminal. Mọi đường dẫn tính từ thư mục Project/HaMi_SV2, trừ khi ghi khác. "
     "Mọi con số trong tài liệu lấy từ các file trong thư mục ket_qua/, là kết quả thật của lần chạy cuối trên bộ dữ liệu của SV1.")

h("Bản đồ toàn bộ công việc", 2)
table(["Bước", "Làm gì", "Dùng gì", "Sản phẩm"], [
    ["0", "Chuẩn bị máy", "Python, TensorFlow", "Môi trường ~/.venvs/ce340"],
    ["1", "Nhận và kiểm tra dữ liệu", "Script 01, 08", "Bảng số ảnh, danh sách điểm yếu"],
    ["2", "Dựng mô hình MobileNetV2", "Script 02 (hàm make_model)", "Mô hình chưa huấn luyện"],
    ["3", "Huấn luyện", "Script 02", "Đồ thị accuracy, loss"],
    ["4", "Xuất float32 và int8, chấm điểm", "Script 02", "2 file .tflite, ma trận nhầm lẫn"],
    ["5", "Thử 7 cấu hình và chọn 1", "Script 02", "tong_hop.csv, thư mục mo_hinh/"],
    ["6", "Đọc kỹ kết quả mô hình được chọn", "File trong ket_qua/huan_luyen", "Nhận xét cho báo cáo"],
    ["7", "Chạy lại trên Edge Impulse", "Script 03, trang web", "Project Tomato-Nhom09-CE340"],
    ["8", "Chấm lại mô hình Edge Impulse trên máy", "Script 03b", "So sánh hai công cụ"],
    ["9", "Khảo sát cho thiết bị biên", "Script 06, 07", "Bảng 12 cấu hình × 3 seed"],
    ["10", "Bàn giao cho SV3, SV4", "Thư mục mo_hinh/", "File mô hình + hướng dẫn dùng"],
    ["11", "Viết báo cáo", "Script 04, 05, 10, 11", "Các file Word"],
], [1.3, 5.6, 4.6, 5.0], size=10.5)
caption("Bảng 1. Mười hai bước của phần huấn luyện")

# ============================================================
h("Trước khi bắt đầu: hiểu bài toán trong 5 phút")
h("Nhóm đang làm gì", 2)
para("Đầu vào là một ảnh quả cà chua. Đầu ra là một trong ba nhãn: Ripe (chín), Rotten (hỏng), Unripe (xanh). "
     "Mô hình phải chạy được trên thiết bị yếu như điện thoại, không cần gửi ảnh lên máy chủ. Đề cương đặt mục tiêu accuracy khoảng 90%.")
h("Phần của SV2 nằm ở đâu trong cả đồ án", 2)
bullet("thu thập và làm sạch ảnh. Bạn nhận dữ liệu từ SV1.", "SV1:")
bullet("biến dữ liệu thành mô hình đã huấn luyện, ở hai phiên bản float32 và int8. Đây là phần của bạn.", "SV2:")
bullet("đưa mô hình lên điện thoại, đo RAM và độ trễ. SV3 nhận file mô hình từ bạn.", "SV3:")
bullet("đánh giá mô hình trên dữ liệu độc lập. SV4 cũng nhận file mô hình từ bạn.", "SV4:")
para("Vì vậy sản phẩm của bạn không phải là một con số accuracy, mà là hai file mô hình dùng được, kèm bằng chứng rằng chúng dùng được.")
h("Bốn khái niệm phải nắm trước", 2)
bullet("một mạng nơ-ron nhận dạng ảnh được thiết kế cho điện thoại: ít tham số, ít phép tính. Bản nhóm dùng có khoảng "
       f"{num(best['params'], 0)} tham số, file chỉ {num(f32['size_kb'] / 1024)} MB.", "MobileNetV2:")
bullet("không dạy mô hình từ con số 0. Lấy MobileNetV2 đã học sẵn trên 1,2 triệu ảnh ImageNet, giữ nguyên phần “biết nhìn” (cạnh, màu, kết cấu), "
       "chỉ dạy thêm một lớp nhỏ ở cuối để phân biệt ba loại cà chua. Vì chỉ dạy phần nhỏ nên vài nghìn ảnh là đủ và huấn luyện mất vài phút.", "Transfer learning:")
bullet("float32 là mô hình gốc, mỗi trọng số là một số thực 32 bit. int8 là bản đã lượng tử hoá, mỗi trọng số là một số nguyên 8 bit. "
       "Bản int8 nhỏ hơn và chạy nhanh hơn trên thiết bị yếu, nhưng có thể kém chính xác hơn. Đề tài yêu cầu cả hai.", "float32 và int8:")
bullet("dữ liệu chia làm ba phần. Tập huấn luyện để mô hình học. Tập kiểm định để bạn so sánh các cách cài đặt và chọn. "
       "Tập kiểm tra chỉ mở ra một lần cuối để báo kết quả. Nếu dùng tập kiểm tra để chọn, con số báo cáo sẽ đẹp hơn thực tế.", "Ba tập dữ liệu:")

# ============================================================
h("Bước 0 – Chuẩn bị máy")
nhan("Làm gì:", "Tạo một môi trường Python riêng cho đồ án và cài các thư viện cần dùng.")
nhan("Vì sao:", "Mỗi phiên bản TensorFlow cho kết quả hơi khác nhau và đòi phiên bản NumPy khác nhau. Môi trường riêng giữ nguyên phiên bản "
     "trong suốt đồ án, nên số liệu hôm nay và tuần sau so được với nhau, và không làm hỏng các chương trình Python khác trên máy.")
nhan("Làm thế nào:", "")
code("""python3.11 -m venv ~/.venvs/ce340
~/.venvs/ce340/bin/pip install -U pip
~/.venvs/ce340/bin/pip install tensorflow==2.16.2 "numpy<2" pillow \\
    scikit-learn matplotlib requests python-docx ImageHash""")
para("Từ đây, mọi script đều chạy bằng ~/.venvs/ce340/bin/python thay cho python3, để chắc chắn dùng đúng môi trường này.")
nhan("Kết quả phải thấy:", "Lệnh dưới in ra 2.16.2 và không báo lỗi.")
code("""~/.venvs/ce340/bin/python -c "import tensorflow as tf; print(tf.__version__)\"""")
nhan("Thư mục làm việc:", "Sắp xếp như sau. Bộ gốc không bao giờ bị sửa; mọi thứ bạn tạo ra nằm trong HaMi_SV2.")
code("""Project/
  Dataset/          bộ gốc Tomato v4 (7.500 ảnh) - chỉ đọc
  Dataset_clean/    bộ SV1 đã làm sạch: train/ val/ test/ + manifest.csv + summary.json
  HaMi_SV2/
    01_... đến 11_...py   các script, đánh số theo thứ tự chạy
    ket_qua/              mọi số liệu, đồ thị do script sinh ra
    mo_hinh/              mô hình giao cho SV3, SV4
    .env                  API key Edge Impulse - không chia sẻ""")
nhan("Lỗi hay gặp:", "Gõ python3 thay vì đường dẫn đầy đủ thì script báo “No module named tensorflow”, vì python3 của máy không có thư viện đã cài trong môi trường riêng.")
tu_kiem(["In được phiên bản TensorFlow 2.16.2.", "Thư mục Dataset_clean có đủ train, val, test, mỗi thư mục có ba thư mục con Ripe, Rotten, Unripe."])

# ============================================================
h("Bước 1 – Nhận và kiểm tra dữ liệu")
nhan("Làm gì:", "Đếm lại bộ dữ liệu SV1 giao, và tự kiểm tra chất lượng của nó trước khi huấn luyện.")
nhan("Vì sao:", "Mô hình chỉ tốt bằng dữ liệu. Nếu dữ liệu có lỗi mà bạn không biết, bạn sẽ mất nhiều ngày chỉnh mô hình cho một vấn đề nằm ở dữ liệu. "
     "Kiểm tra cũng cho bạn biết con số accuracy sau này đáng tin tới đâu. Bạn kiểm tra độc lập, không chỉ đọc báo cáo của SV1, vì người làm ra dữ liệu khó tự thấy lỗi của mình.")
h("1.1. Hiểu SV1 đã làm gì với dữ liệu", 2)
ld = clean["ly_do_loai"]
para(f"Bộ gốc Tomato v4 có {num(clean['tong_goc'], 0)} ảnh 224×224, mỗi lớp 2.500 ảnh. SV1 bỏ {ld.get('exact_duplicate', 0)} ảnh trùng hoàn toàn và "
     f"{ld.get('near_or_source_duplicate', 0)} ảnh gần trùng, còn {num(clean['tong_sach'], 0)} ảnh, rồi chia lại 70/15/15.")
nhan("Vì sao phải bỏ ảnh trùng:", "Giả sử một ảnh nằm ở tập huấn luyện và bản sao của nó nằm ở tập kiểm tra. Mô hình đã “thấy đáp án” nên trả lời đúng, "
     "nhưng điều đó không chứng minh nó nhận ra được quả cà chua mới. Ảnh trùng làm accuracy cao giả. Hiện tượng này gọi là rò rỉ dữ liệu.")
nhan("Gần trùng là gì:", f"Hai ảnh khác nhau vài điểm ảnh, hoặc là bản xoay, lật của nhau. SV1 coi là gần trùng khi perceptual hash khác không quá "
     f"{clean['nguong']['phash']} bit và SSIM từ {vn(clean['nguong']['ssim'])} trở lên, so ở {clean['so_huong_so_sanh']} hướng xoay và lật. "
     "Perceptual hash là một mã ngắn tóm tắt hình dạng ảnh, hai ảnh giống nhau thì mã gần nhau. SSIM là thang đo độ giống nhau về cấu trúc, 1 là giống hệt.")
h("1.2. Đếm lại số ảnh", 2)
nhan("Làm thế nào:", "")
code("~/.venvs/ce340/bin/python 01_thong_ke_du_lieu.py")
nhan("Kết quả phải thấy:", "File ket_qua/du_lieu/thong_ke.json, với các con số như Bảng 2.")
data = []
for sp, name in (("train", "Huấn luyện"), ("val", "Kiểm định"), ("test", "Kiểm tra")):
    s2 = clean["sach"][sp]
    data.append([name] + [s2[c] for c in CLASSES] + [sum(s2.values())])
data.append(["Tổng sau làm sạch"] + [ts[c] for c in CLASSES] + [sum(ts.values())])
data.append(["Bộ gốc"] + [tg[c] for c in CLASSES] + [sum(tg.values())])
table(["Tập", "Ripe", "Rotten", "Unripe", "Tổng"], data, [4.4, 2.8, 2.8, 2.8, 2.8])
caption("Bảng 2. Số ảnh từng lớp trong bộ SV1 đã làm sạch")
nhan("Đọc kết quả:", f"Lớp Unripe mất {tg['Unripe'] - ts['Unripe']} ảnh, nhiều hơn hẳn hai lớp kia, nên bộ dữ liệu không còn cân bằng. "
     "Ghi nhớ điểm này, ở Bước 3 bạn sẽ phải xử lý bằng trọng số lớp.")
h("1.3. Tự kiểm tra chất lượng", 2)
nhan("Làm thế nào:", "Script 08 làm bốn phép kiểm tra. Script 09 huấn luyện thử 3 lần để xem bộ dữ liệu cho kết quả ra sao.")
code("""~/.venvs/ce340/bin/python 08_danh_gia_dataset_sv1.py
~/.venvs/ce340/bin/python 09_huan_luyen_thu_tren_sv1.py""")
para("Lưu ý: hai script này có phần so sánh với bộ dữ liệu cũ của bạn. Bộ cũ đã bỏ, nên phần so sánh không chạy lại được; kết quả đã lưu trong ket_qua/danh_gia_sv1/.", italic=True)
table(["Kiểm tra gì", "Vì sao", "Kết quả"], [
    ["Mở từng ảnh, xem kích thước và kiểu màu", "Một ảnh hỏng làm script huấn luyện dừng giữa chừng", f"{num(DG['so_anh'], 0)} ảnh, không ảnh hỏng, tất cả 224×224 RGB"],
    ["So file trên đĩa với manifest.csv", "Bảo đảm bộ nhận được đúng là bộ SV1 mô tả", "Khớp 100%"],
    ["Tìm ảnh trùng hoàn toàn giữa các tập (so mã SHA-256)", "Đây là dạng rò rỉ nặng nhất", "Không còn"],
    ["Tìm ảnh giống nhau nhưng khác nhãn", "Có thể là ảnh bị gán nhãn sai", "Đã xem bằng mắt, đều là hai quả khác nhau trên nền trắng"],
    ["Tìm ảnh rất giống nhau nằm ở hai tập", "Dạng rò rỉ nhẹ hơn mà cách lọc trùng không bắt được", "Còn, xem điểm yếu 1"],
    ["Đếm màu nền theo từng lớp", "Mô hình có thể học nền thay vì học quả", "Lệch, xem điểm yếu 2"],
], [5.2, 5.6, 5.4], size=10.5)
caption("Bảng 3. Các phép kiểm tra trên bộ dữ liệu của SV1")
h("1.4. Hai điểm yếu tìm được và ý nghĩa của chúng", 2)
nhan("Điểm yếu 1 – cùng một quả nằm ở cả hai tập.", "Bộ Tomato v4 chụp mỗi quả ở nhiều góc. SV1 đã bỏ ảnh gần trùng, nhưng ảnh chụp cùng quả ở góc khác thì không tính là trùng, "
     "nên vẫn có thể nằm một ảnh ở tập huấn luyện, một ảnh ở tập kiểm tra (Hình 1).")
nhan("Cách mình đo điểm yếu này:", "Không huấn luyện gì cả. Với mỗi ảnh kiểm tra, tìm ảnh huấn luyện giống nó nhất (so bằng đặc trưng của MobileNetV2 gốc) rồi lấy luôn nhãn của ảnh đó. "
     f"Cách “chép bài” này đã đúng {pct(_sv1['seeds'][0]['acc_1NN_dac_trung_ImageNet'], 1)} trên tập kiểm tra. Nghĩa là gần như mọi ảnh kiểm tra đều có một ảnh rất giống trong tập huấn luyện.")
nhan("Hệ quả:", "Accuracy đo trên tập kiểm tra này cao hơn khả năng thật của mô hình với quả cà chua mới. Bạn vẫn dùng bộ này, nhưng phải ghi rõ giới hạn đó trong báo cáo, "
     "và con số đáng tin hơn sẽ là kết quả của SV4 trên dữ liệu độc lập. Sửa triệt để thì phải chia tập theo từng quả, việc này cần bàn với SV1.")
figure(os.path.join(KQ, "danh_gia_sv1", "cap_khac_tap_giong_nhat.jpg"), 15.5, "Hình 1. Các cặp ảnh giống nhau nhất nằm ở hai tập khác nhau (mỗi cặp: trái và phải)")
nhan("Điểm yếu 2 – nền ảnh lệch theo lớp.", f"Ảnh nền trắng: Ripe {_nen['Ripe']['trang']}, Rotten {_nen['Rotten']['trang']}, Unripe {_nen['Unripe']['trang']}. "
     f"Ảnh nền đen: Ripe {_nen['Ripe']['den']}, Rotten {_nen['Rotten']['den']}, Unripe {_nen['Unripe']['den']}.")
nhan("Hệ quả:", "Lớp Ripe không có ảnh nền trắng nào. Mô hình có thể học luật tắt “nền trắng thì không phải Ripe” thay vì nhìn quả. "
     "Khi SV3 và SV4 thử mô hình, quả chín đặt trên nền trắng là trường hợp nên thử đầu tiên.")
tu_kiem(["Nói được vì sao phải bỏ ảnh trùng, bằng lời của mình.", f"Nhớ ba con số: {num(clean['tong_goc'], 0)} ảnh gốc, {num(clean['tong_sach'], 0)} ảnh sạch, chia {ntr} / {sum(clean['sach']['val'].values())} / {sum(clean['sach']['test'].values())}.",
         "Kể được hai điểm yếu của dữ liệu và vì sao chúng làm accuracy kém tin cậy."])

# ============================================================
h("Bước 2 – Dựng mô hình MobileNetV2")
nhan("Làm gì:", "Ghép mô hình gồm hai phần: phần nền MobileNetV2 đã học sẵn, và phần đầu phân loại mới cho ba lớp cà chua.")
nhan("Vì sao:", f"MobileNetV2 gốc phân biệt 1.000 loại vật của ImageNet, không có loại “cà chua hỏng”. Bạn giữ phần trích đặc trưng của nó và thay phần phân loại cuối. "
     "Mô hình được dựng giống khối Transfer Learning (Images) của Edge Impulse, để kết quả trên máy tính và trên Edge Impulse so được với nhau.")
nhan("Làm thế nào:", "Đoạn mã nằm trong hàm make_model của script 02. Bạn không cần gõ lại, nhưng phải hiểu từng dòng:")
code("""base = MobileNetV2(input_shape=(size, size, 3), alpha=alpha,
                   include_top=False, weights="imagenet")
base.trainable = False
inp = Input((size, size, 3))
x = Rescaling(1/127.5, offset=-1)(inp)
x = base(x, training=False)
x = GlobalAveragePooling2D()(x)
x = Dense(16, activation="relu")(x)
x = Dropout(0.1)(x)
out = Dense(3, activation="softmax")(x)""")
table(["Dòng", "Nó làm gì", "Vì sao cần"], [
    ["weights=\"imagenet\"", "Tải trọng số đã học sẵn", "Đây chính là transfer learning; không có dòng này mô hình bắt đầu từ ngẫu nhiên và vài nghìn ảnh là không đủ"],
    ["include_top=False", "Bỏ lớp phân loại 1.000 lớp của ImageNet", "Bài toán của nhóm chỉ có 3 lớp"],
    ["alpha", "Hệ số độ rộng: 0,35 nghĩa là mỗi lớp có 35% số kênh so với bản đầy đủ", "Alpha nhỏ thì mô hình nhỏ và nhanh, hợp với thiết bị biên"],
    ["base.trainable = False", "Đóng băng phần nền, không cho trọng số của nó thay đổi", "Dữ liệu ít mà cho cả mạng học thì dễ học thuộc lòng và phá mất kiến thức có sẵn"],
    ["Rescaling", "Đổi điểm ảnh từ 0–255 về khoảng −1 đến 1", "MobileNetV2 được huấn luyện với khoảng giá trị này. Đặt bước này trong mô hình để người dùng (SV3) chỉ cần đưa ảnh 0–255, không phải nhớ chuẩn hoá"],
    ["training=False", "Giữ các lớp BatchNorm của phần nền ở chế độ suy luận", "Nếu không, thống kê của BatchNorm bị thay đổi trong lúc huấn luyện dù đã đóng băng"],
    ["GlobalAveragePooling2D", "Lấy trung bình mỗi bản đồ đặc trưng, ra một vector 1.280 số", "Gọn hơn nhiều so với duỗi phẳng, ít tham số nên ít học thuộc lòng"],
    ["Dense(16)", "Lớp ẩn 16 nơ-ron", "Cho phần đầu một ít khả năng kết hợp đặc trưng; giống cài đặt mặc định của Edge Impulse"],
    ["Dropout(0.1)", "Khi huấn luyện, tắt ngẫu nhiên 10% nơ-ron", "Giảm học thuộc lòng"],
    ["Dense(3, softmax)", "Ra 3 số có tổng bằng 1", "Mỗi số là xác suất của một lớp, theo thứ tự Ripe, Rotten, Unripe"],
], [4.0, 5.4, 6.8], size=10)
caption("Bảng 4. Giải thích từng dòng của mô hình")
nhan("Kết quả phải thấy:", f"Mô hình có {num(best['params'], 0)} tham số. Trong đó chỉ 20.547 tham số của phần đầu được huấn luyện (1.280 × 16 + 16 của lớp Dense 16, và 16 × 3 + 3 của lớp cuối); "
     "410.208 tham số của phần nền đứng yên. Đây là lý do huấn luyện nhanh.")
tu_kiem(["Giải thích được “đóng băng” là gì và vì sao làm vậy.", "Biết đầu vào của mô hình là ảnh RGB giá trị 0–255, đầu ra là 3 xác suất."])

# ============================================================
h("Bước 3 – Huấn luyện")
nhan("Làm gì:", "Cho mô hình xem ảnh huấn luyện nhiều lượt, mỗi lượt chỉnh trọng số của phần đầu để dự đoán đúng hơn.")
h("3.1. Bốn thứ phải cài đặt trước khi bấm chạy", 2)
nhan("a) Tăng cường dữ liệu.", "Mỗi lần đưa ảnh vào, script lật, xoay nhẹ, phóng to hoặc thu nhỏ, đổi độ sáng một cách ngẫu nhiên.")
nhan("Vì sao:", "Quả cà chua lật ngược vẫn là quả cà chua. Biến đổi ngẫu nhiên làm mô hình thấy nhiều biến thể hơn số ảnh thật có, nên khó học thuộc lòng. "
     "Chỉ làm trên tập huấn luyện. Tập kiểm định và kiểm tra phải giữ nguyên để điểm số đo đúng một thứ qua các lần chạy.")
nhan("b) Trọng số lớp.", f"Tập huấn luyện có Ripe {tr['Ripe']}, Rotten {tr['Rotten']}, Unripe {tr['Unripe']} ảnh. Lớp ít ảnh được tính nặng hơn khi tính lỗi.")
nhan("Vì sao:", "Nếu không bù, mô hình có lợi khi thiên về lớp nhiều ảnh. Cách khác là cắt bớt ảnh của hai lớp kia cho bằng, nhưng như vậy vứt đi dữ liệu thật.")
nhan("Cách tính:", f"trọng số = tổng số ảnh ÷ (số lớp × số ảnh của lớp đó). Ví dụ Unripe: {ntr} ÷ (3 × {tr['Unripe']}) = {vn(cw['Unripe'])}. "
     f"Tương tự Ripe {vn(cw['Ripe'])}, Rotten {vn(cw['Rotten'])}. Trên Edge Impulse, việc này là ô Auto-weight classes.")
nhan("c) Các tham số huấn luyện.", "")
table(["Tham số", "Giá trị", "Nghĩa là gì", "Vì sao chọn vậy"], [
    ["Bộ tối ưu", "Adam", "Thuật toán chỉnh trọng số", "Mặc định của Edge Impulse, ít phải tinh chỉnh"],
    ["Learning rate", "0,0005", "Mỗi lần chỉnh trọng số bước dài bao nhiêu", "Mặc định của Edge Impulse. Lớn quá thì dao động, nhỏ quá thì học chậm"],
    ["Batch", "32", "Số ảnh xem xong mới chỉnh trọng số một lần", "Mặc định của Edge Impulse"],
    ["Epoch", "20", "Số lượt đi hết tập huấn luyện", "Đủ để đường kiểm định đi ngang (xem 3.3)"],
    ["Seed", "42", "Hạt giống cho các phép ngẫu nhiên", "Cố định để chạy lại ra cùng kết quả"],
], [3.0, 2.0, 5.2, 6.0], size=10.5)
caption("Bảng 5. Tham số huấn luyện của cấu hình được chọn")
nhan("d) Giữ lại epoch tốt nhất.", "Sau mỗi epoch script đo loss trên tập kiểm định, và khi huấn luyện xong thì lấy lại trọng số của epoch có loss kiểm định thấp nhất.")
nhan("Vì sao:", "Epoch cuối không chắc là epoch tốt nhất. Về cuối, mô hình có thể bắt đầu học thuộc tập huấn luyện và kém đi trên ảnh chưa thấy.")
h("3.2. Chạy", 2)
code(f"~/.venvs/ce340/bin/python 02_huan_luyen_mobilenetv2.py {B}")
para(f"Lệnh này huấn luyện riêng cấu hình {B} (ảnh {best['size']}×{best['size']}, alpha {vn(best['alpha'])}), mất khoảng {num(best['train_seconds'] / 60)} phút trên máy Mac mini. "
     "Bỏ tên cấu hình đi thì script chạy cả 7 cấu hình (Bước 5).")
nhan("Kết quả phải thấy:", "Mỗi epoch in một dòng dạng:")
code(f"""Epoch 1/20  - accuracy: {HIST[0]['accuracy'][:6]} - loss: {HIST[0]['loss'][:6]} - val_accuracy: {HIST[0]['val_accuracy'][:6]} - val_loss: {HIST[0]['val_loss'][:6]}
...
Epoch 20/20 - accuracy: {HIST[-1]['accuracy'][:6]} - loss: {HIST[-1]['loss'][:6]} - val_accuracy: {HIST[-1]['val_accuracy'][:6]} - val_loss: {HIST[-1]['val_loss'][:6]}""")
bullet("tỉ lệ đoán đúng và mức lỗi trên tập huấn luyện.", "accuracy, loss:")
bullet("cũng hai số đó nhưng trên tập kiểm định, là ảnh mô hình không được học. Đây là hai số cần theo dõi.", "val_accuracy, val_loss:")
h("3.3. Đọc đồ thị huấn luyện", 2)
figure(os.path.join(KQ, "huan_luyen", B, "curves.png"), 15, f"Hình 2. Accuracy và loss theo epoch của {B} (file ket_qua/huan_luyen/{B}/curves.png)")
para("Nhìn vào ba điều:")
step("Hai đường có cùng đi lên (accuracy) và cùng đi xuống (loss) không. Có, nghĩa là mô hình đang học được thứ áp dụng được cho ảnh mới.")
step("Khoảng cách giữa đường train và đường validation. Ở đây khoảng 1 điểm accuracy. Nếu đường train lên rất cao mà đường validation đứng yên hoặc đi xuống, đó là overfitting, tức học thuộc lòng.")
step("Đường validation đã đi ngang chưa. Ở đây nó đi ngang từ khoảng epoch 8–10, nên 20 epoch là đủ, thêm epoch không giúp gì.")
nhan("Lỗi hay gặp:", "Val accuracy đứng ở khoảng 33–40% từ đầu tới cuối nghĩa là mô hình đang đoán bừa; thường do thứ tự thư mục lớp không khớp hoặc ảnh bị chuẩn hoá hai lần.")
tu_kiem(["Chỉ được trên Hình 2 đâu là đường kiểm định và nói được nó cho biết điều gì.", "Tính lại được trọng số lớp của Unripe bằng máy tính cầm tay."])

# ============================================================
h("Bước 4 – Xuất hai phiên bản float32 và int8, rồi chấm điểm")
nhan("Làm gì:", "Chuyển mô hình vừa huấn luyện sang định dạng TensorFlow Lite (.tflite), một bản float32 và một bản int8, rồi chấm cả hai trên tập kiểm định và tập kiểm tra. "
     "Script 02 làm việc này ngay sau khi huấn luyện, bạn không cần chạy thêm lệnh nào.")
nhan("Vì sao phải đổi sang .tflite:", "Mô hình Keras cần cả bộ TensorFlow vài trăm MB để chạy. File .tflite chạy được bằng thư viện nhỏ trên điện thoại và vi điều khiển, và là định dạng SV3 cần.")
h("4.1. Lượng tử hoá int8 là gì", 2)
para("Mỗi số thực trong mô hình được thay bằng một số nguyên từ −128 đến 127, kèm hai hằng số scale và zero_point để đổi ngược lại:")
code("giá trị thật ≈ scale × (số nguyên − zero_point)")
para("Một số 32 bit thành 8 bit nên file nhỏ đi khoảng 4 lần ở phần trọng số, và phép tính số nguyên chạy nhanh hơn trên chip không có bộ xử lý số thực. "
     "Cái giá là sai số làm tròn: 256 mức không biểu diễn chính xác được mọi giá trị. Sai số này có làm hỏng mô hình hay không thì phải đo, không đoán được.")
h("4.2. Vì sao cần ảnh hiệu chỉnh", 2)
para("Để chọn scale và zero_point cho từng lớp, bộ chuyển đổi cần biết giá trị trong lớp đó thường nằm trong khoảng nào. "
     "Nó tìm bằng cách cho mô hình chạy thử trên một số ảnh mẫu, gọi là ảnh hiệu chỉnh. Script dùng 300 ảnh lấy ngẫu nhiên từ tập huấn luyện.")
nhan("Vì sao lấy từ tập huấn luyện:", "Ảnh hiệu chỉnh ảnh hưởng tới mô hình int8. Nếu lấy từ tập kiểm tra thì tập kiểm tra đã tham gia tạo ra mô hình, và điểm trên tập đó không còn khách quan.")
h("4.3. Vì sao chấm điểm trên file .tflite chứ không phải trên mô hình Keras", 2)
para("Thứ SV3 đưa lên điện thoại là file .tflite. Bước chuyển đổi có thể làm accuracy thay đổi, với bản int8 có khi thay đổi rất nhiều (Bước 5 có ví dụ tụt hơn 25 điểm). "
     "Vì vậy mọi con số trong báo cáo đều đo bằng cách nạp lại chính file .tflite và cho nó dự đoán từng ảnh.")
nhan("Chi tiết dễ sai:", "Bản int8 nhận đầu vào kiểu int8. Trước khi đưa ảnh vào phải đổi: số nguyên = làm tròn(điểm ảnh ÷ scale + zero_point). "
     "Với mô hình này scale là 1 và zero_point là −128, nên thực tế chỉ cần lấy điểm ảnh trừ 128. Quên bước này thì bản int8 đoán sai gần hết.")
nhan("Kết quả phải thấy:", f"Trong thư mục ket_qua/huan_luyen/{B}/ có:")
table(["File", "Chứa gì", "Dùng để làm gì"], [
    ["model_float32.tflite, model_int8.tflite", "Hai mô hình", "Giao cho SV3, SV4"],
    ["metrics.json", "Accuracy, precision, recall, F1, ma trận nhầm lẫn của cả hai bản trên hai tập", "Nguồn số liệu cho báo cáo"],
    ["history.csv, curves.png", "Số liệu và đồ thị từng epoch", "Hình 2"],
    ["cm_float32.png, cm_int8.png", "Hình ma trận nhầm lẫn", "Hình 3"],
    ["du_doan_test_float32.csv, du_doan_test_int8.csv", "Dự đoán cho từng ảnh kiểm tra, kèm độ tin cậy", "Mở ra xem cụ thể ảnh nào bị đoán sai"],
], [5.6, 6.0, 4.6], size=10.5)
caption(f"Bảng 6. Các file script 02 sinh ra cho mỗi cấu hình")
para(f"Kích thước file: float32 {num(f32['size_kb'], 0)} KB, int8 {num(i8['size_kb'], 0)} KB, nhỏ hơn {num(f32['size_kb'] / i8['size_kb'])} lần. "
     "Không đủ 4 lần vì file còn chứa cấu trúc mạng và các hằng số lượng tử hoá.")
tu_kiem(["Giải thích được int8 là gì cho một người không học công nghệ.", "Nói được vì sao ảnh hiệu chỉnh không được lấy từ tập kiểm tra."])

# ============================================================
h("Bước 5 – Thử nhiều cấu hình và chọn một")
nhan("Làm gì:", "Huấn luyện 7 cấu hình khác nhau về kích thước ảnh, alpha, learning rate, số epoch và fine-tune, rồi chọn một cấu hình theo một quy tắc đặt ra trước.")
nhan("Vì sao:", "Đề cương yêu cầu điều chỉnh tham số. Quan trọng hơn, bạn không biết trước cấu hình nào tốt cho bộ dữ liệu này. "
     "Muốn nói “160×160 tốt hơn 96×96” thì phải có số đo của cả hai.")
nhan("Nguyên tắc thí nghiệm:", "Mỗi cấu hình chỉ khác cấu hình gốc ở một thứ. Nếu đổi hai thứ cùng lúc mà kết quả khác đi, bạn không biết thứ nào gây ra. "
     "Cấu hình gốc là C2, chính là cài đặt mặc định của Edge Impulse.")
nhan("Làm thế nào:", "")
code("~/.venvs/ce340/bin/python 02_huan_luyen_mobilenetv2.py")
para(f"Mất khoảng {num(sum(float(r['phut_train']) for r in rows), 0)} phút cho cả 7 cấu hình. Kết quả tổng hợp nằm ở ket_qua/huan_luyen/tong_hop.csv.")
ask = {"C1": "Ít epoch hơn (10) có đủ không?", "C2": "Cấu hình gốc, mặc định của Edge Impulse", "C3": "Learning rate lớn gấp 10 thì sao?",
       "C4": "Fine-tune thêm 10 epoch có giúp không?", "C5": "Ảnh to hơn (160×160) có giúp không?", "C6": "Ảnh to hơn cộng fine-tune?", "C7": "Giữ ảnh nhỏ, tăng alpha lên 0,5?"}
data = []
for r in rows:
    data.append([r["cau_hinh"] + (" ✔" if r["chon"] else ""), ask[r["cau_hinh"]], pct(r["val_acc_f32"], 1), pct(r["val_acc_int8"], 1),
                 pct(r["test_acc_f32"], 1), pct(r["test_acc_int8"], 1), num(r["kb_int8"], 0)])
table(["Cấu hình", "Câu hỏi nó trả lời", "Val f32", "Val int8", "Test f32", "Test int8", "KB int8"], data, [1.8, 6.0, 1.7, 1.7, 1.7, 1.7, 1.6], size=10)
caption("Bảng 7. Bảy cấu hình và accuracy trên tập kiểm định (Val), kiểm tra (Test); ✔ là cấu hình được chọn")
nhan("Fine-tune là gì:", "Sau khi phần đầu đã học xong, mở băng 65% số lớp cuối của phần nền và huấn luyện tiếp 10 epoch với learning rate rất nhỏ (0,000045). "
     "Learning rate phải nhỏ để chỉ nắn nhẹ kiến thức có sẵn, không phá nó.")
h("5.1. Đọc bảng theo từng cột", 2)
step(f"Cột Test f32: từ {pct(min(float(r['test_acc_f32']) for r in rows), 1)} đến {pct(max(float(r['test_acc_f32']) for r in rows), 1)}. Mọi cấu hình đều vượt 90%. "
     "Nếu chỉ nhìn float32, bạn sẽ kết luận cấu hình nào cũng được.", "Float32 không kén cấu hình.")
step(f"Cột Test int8 của C1–C4 (ảnh 96×96, alpha 0,35): chỉ {_i96}, tụt hơn 20 điểm so với float32. Bốn cấu hình này khác nhau về epoch, learning rate, fine-tune mà int8 đều hỏng như nhau, "
     "nên lỗi không nằm ở ba tham số đó.", "Int8 thì rất kén.")
step(f"C5 chỉ đổi ảnh lên 160×160: int8 lên {pct(R['C5']['test_acc_int8'], 1)}. C7 giữ ảnh 96×96 nhưng tăng alpha lên 0,5: int8 được {pct(R['C7']['test_acc_int8'], 1)}, "
     f"đổi lại file int8 to hơn ({num(R['C7']['kb_int8'], 0)} so với {num(R['C5']['kb_int8'], 0)} KB).", "Có hai cách cứu int8.")
nhan("Bài học:", "Nếu chỉ huấn luyện với cài đặt mặc định của Edge Impulse (C2) và chỉ nhìn float32, nhóm sẽ báo cáo 97% rồi giao cho SV3 một bản int8 chỉ đúng khoảng 68%. "
     "Đây là lý do phải đo cả hai phiên bản ở mọi cấu hình.")
h("5.2. Quy tắc chọn, và vì sao là quy tắc đó", 2)
step("Chỉ nhìn tập kiểm định, không nhìn tập kiểm tra. Nếu chọn cấu hình có điểm kiểm tra cao nhất, bạn đã dùng tập kiểm tra để ra quyết định, và điểm kiểm tra của cấu hình thắng sẽ cao hơn thực lực của nó.")
step("Điểm của một cấu hình là accuracy kiểm định của phiên bản yếu hơn trong hai bản float32 và int8. Vì đề tài cần cả hai bản dùng được, một cấu hình float32 97% mà int8 68% là không đạt.")
step("Trong các cấu hình cách điểm cao nhất không quá 1 điểm phần trăm, chọn cấu hình đơn giản nhất: không fine-tune, rồi file nhỏ hơn, rồi huấn luyện nhanh hơn. "
     "Vì chênh lệch dưới 1 điểm nhỏ hơn dao động khi chỉ đổi seed (Bước 9), nên không đủ căn cứ nói cấu hình này hơn cấu hình kia.")
para(f"Áp dụng: {CC['diem_cao_nhat']} có điểm cao nhất, {pct(CC['diem'][CC['diem_cao_nhat']], 1)}. {B} được {pct(CC['diem'][B], 1)}, kém {num(100 * (CC['diem'][CC['diem_cao_nhat']] - CC['diem'][B]))} điểm, nằm trong khoảng 1 điểm. "
     f"{B} không fine-tune nên đơn giản hơn và huấn luyện nhanh gấp đôi. Vì vậy {B} được chọn. "
     "Quyết định này được ghi trong ket_qua/huan_luyen/cach_chon.json. Mô hình C6 vẫn còn trong ket_qua/huan_luyen/C6/ nếu nhóm muốn dùng.")
nhan("Kết quả phải thấy:", "Script chép hai file của cấu hình được chọn vào mo_hinh/ với tên tomato_mobilenetv2_float32.tflite và tomato_mobilenetv2_int8.tflite, kèm labels.txt và cau_hinh_duoc_chon.json.")
nhan("Điều mình chưa giải thích được:", "Vì sao ảnh 96×96 với alpha 0,35 lại nhạy với lượng tử hoá đến vậy. Bước 9 thu hẹp được nguyên nhân nhưng chưa tới gốc. Khi bị hỏi, nói thẳng là chưa xác định được.")
tu_kiem(["Nói được vì sao không chọn cấu hình theo điểm trên tập kiểm tra.", f"Giải thích được vì sao chọn {B} mà không phải C6, dù C6 điểm cao hơn.", "Nhớ con số cảnh báo: cài đặt mặc định cho float32 khoảng 97% nhưng int8 chỉ khoảng 68%."])

# ============================================================
h(f"Bước 6 – Đọc kỹ kết quả của mô hình được chọn ({B})")
nhan("Làm gì:", "Không dừng ở một con số accuracy. Xem mô hình sai ở đâu, sai kiểu gì, và bản int8 khác bản float32 chỗ nào.")
nhan("Vì sao:", "Accuracy 97% không cho biết 3% sai là sai gì. Nếu toàn bộ lỗi là quả hỏng bị đoán thành quả chín thì ứng dụng nguy hiểm hơn nhiều so với lỗi rải đều. "
     "Giảng viên cũng thường hỏi vào ma trận nhầm lẫn chứ không hỏi vào accuracy.")
h("6.1. Đọc ma trận nhầm lẫn", 2)
t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, kind in enumerate(("float32", "int8")):
    t.rows[0].cells[i].paragraphs[0].add_run().add_picture(os.path.join(KQ, "huan_luyen", B, f"cm_{kind}.png"), width=Cm(7.5))
caption(f"Hình 3. Ma trận nhầm lẫn trên {NT} ảnh kiểm tra: float32 (trái), int8 (phải)")
para("Cách đọc: mỗi hàng là nhãn thật, mỗi cột là nhãn mô hình đoán. Các ô trên đường chéo là đoán đúng. Mọi ô ngoài đường chéo là một kiểu sai.")
para(f"Ví dụ với bản float32, hàng Ripe là {cf[0][0]}, {cf[0][1]}, {cf[0][2]}: trong {sum(cf[0])} ảnh quả chín thật, {cf[0][0]} ảnh đoán đúng, {cf[0][1]} ảnh bị đoán thành Rotten, {cf[0][2]} ảnh bị đoán thành Unripe.")
h("6.2. Tự tính lại các chỉ số từ ma trận", 2)
para("Làm một lần bằng tay để hiểu, lấy lớp Ripe của bản float32:")
_tp = cf[0][0]; _col = cf[0][0] + cf[1][0] + cf[2][0]; _row = sum(cf[0])
_dung = sum(cf[i][i] for i in range(3))
bullet(f"= tổng đường chéo ÷ tổng số ảnh = ({cf[0][0]} + {cf[1][1]} + {cf[2][2]}) ÷ {NT} = {_dung} ÷ {NT} = {pct(_dung / NT)}. Trong tất cả ảnh, bao nhiêu phần đoán đúng.", "Accuracy")
bullet(f"của Ripe = ảnh Ripe đoán đúng ÷ tổng cột Ripe = {_tp} ÷ ({cf[0][0]} + {cf[1][0]} + {cf[2][0]}) = {_tp} ÷ {_col} = {pct(_tp / _col, 1)}. Khi mô hình nói “chín”, bao nhiêu phần là chín thật.", "Precision")
bullet(f"của Ripe = ảnh Ripe đoán đúng ÷ tổng hàng Ripe = {_tp} ÷ {_row} = {pct(_tp / _row, 1)}. Trong các quả chín thật, mô hình tìm ra được bao nhiêu phần.", "Recall")
bullet("= 2 × precision × recall ÷ (precision + recall). Một con số gộp cả hai; chỉ cao khi cả precision và recall cùng cao.", "F1")
data = []
for c in CLASSES:
    a, b2 = f32["test"]["per_class"][c], i8["test"]["per_class"][c]
    data.append([c] + [pct(a[k], 1) for k in ("precision", "recall", "f1-score")] + [pct(b2[k], 1) for k in ("precision", "recall", "f1-score")])
data.append(["Accuracy chung", "", pct(f32["test"]["accuracy"]), "", "", pct(i8["test"]["accuracy"]), ""])
table(["Lớp", "P f32", "R f32", "F1 f32", "P int8", "R int8", "F1 int8"], data, [3.4, 2.1, 2.1, 2.1, 2.1, 2.1, 2.1])
caption(f"Bảng 8. Precision (P), recall (R), F1 từng lớp trên {NT} ảnh kiểm tra")
h("6.3. Rút ra điều gì", 2)
step(f"float32 sai {NT - _dung} ảnh, int8 sai {NT - sum(ci[i][i] for i in range(3))} ảnh trên {NT} ảnh. Cả hai vượt mục tiêu 90%.")
step(f"Gần hết lỗi là nhầm giữa Ripe và Rotten: float32 {cf[0][1]} + {cf[1][0]} ảnh, int8 {ci[0][1]} + {ci[1][0]} ảnh. "
     "Lý do dễ hiểu: quả hỏng thường vẫn đỏ, chỉ khác ở vết thâm hoặc mốc; khi vết hỏng nhỏ hoặc nằm khuất thì trông như quả chín.")
step(f"Lượng tử hoá làm tăng một kiểu lỗi cụ thể: Ripe bị đoán thành Rotten, từ {cf[0][1]} lên {ci[0][1]} ảnh. Ngược lại, Rotten bị đoán thành Ripe giảm từ {cf[1][0]} xuống {ci[1][0]}. "
     "Tức là bản int8 nghiêng về phía đoán “hỏng”.")
step("Lớp Unripe gần như không bị nhầm dù ít ảnh nhất, vì màu xanh khác hẳn. Điều này cũng cho thấy trọng số lớp đã làm đúng việc.")
nhan("Xem tận mắt ảnh bị sai:", f"Mở ket_qua/huan_luyen/{B}/du_doan_test_int8.csv bằng Excel, lọc các dòng có cột nhan_that khác cột du_doan, rồi mở các ảnh đó trong Dataset_clean/test/. "
     "Việc này mình chưa làm có hệ thống; nên làm trước buổi báo cáo để có ví dụ cụ thể.")
tu_kiem(["Chỉ vào một ô bất kỳ của ma trận nhầm lẫn và nói được nó nghĩa là gì.", "Phân biệt được precision và recall bằng một câu ví dụ về cà chua.", "Nói được kiểu lỗi chính của mô hình và vì sao."])

# ============================================================
h("Bước 7 – Chạy lại trên Edge Impulse")
nhan("Làm gì:", f"Đưa bộ dữ liệu lên Edge Impulse và huấn luyện ở đó đúng cấu hình đã chọn ({best['size']}×{best['size']}, alpha {vn(best['alpha'])}).")
nhan("Vì sao, khi đã có mô hình trên máy tính:", "")
bullet("Edge Impulse là công cụ chính ghi trong đề cương.")
bullet("Nó cho ước tính RAM, bộ nhớ flash và độ trễ trên vi điều khiển, thứ máy tính không cho.")
bullet("Hai công cụ độc lập ra kết quả gần nhau thì kết quả đáng tin hơn. Nếu hai bên lệch nhiều, một bên đang có lỗi.")
nhan("Vì sao không làm hết trên Edge Impulse từ đầu:", "Mỗi lần huấn luyện trên đó phải chờ và bản miễn phí giới hạn thời gian mỗi job. "
     "Thử 7 cấu hình trên máy tính mất hơn mười phút; trên Edge Impulse sẽ mất nhiều hơn nhiều và không lưu được dự đoán từng ảnh.")
h("7.1. Tạo project và lấy API key", 2)
step("Đăng nhập studio.edgeimpulse.com, tạo project mới tên Tomato-Nhom09-CE340, để chế độ riêng tư.")
step("Vào Dashboard → Keys, sao chép API key (bắt đầu bằng ei_).")
step("Tạo file HaMi_SV2/.env có đúng một dòng: EI_API_KEY=ei_… rồi lưu lại.")
nhan("Vì sao để key trong file .env:", "Key cho phép ghi dữ liệu vào project. Để trong file riêng thì script đọc được mà key không nằm trong mã nguồn, không lọt vào báo cáo hay GitHub. Không gửi file .env cho ai.")
h("7.2. Tải dữ liệu lên", 2)
code("~/.venvs/ce340/bin/python 03_tai_len_edge_impulse.py")
para("Edge Impulse chỉ có hai nhóm Training và Testing; tập kiểm định do nó tự tách từ Training. Vì vậy script gộp train và val vào Training, đưa test vào Testing. Nhãn lấy theo tên thư mục.")
nhan("Vì sao dùng script thay vì kéo thả trên web:", "6.493 ảnh chia ba lớp và hai nhóm; kéo thả dễ nhầm nhãn hoặc nhầm nhóm, và không có gì ghi lại bạn đã làm gì.")
nhan("Kết quả phải thấy:", f"Script in “XONG: … anh da tai len, 0 anh loi”. Trên trang Data acquisition: Training {num(EI['du_lieu']['training'], 0)} ảnh, Testing {EI['du_lieu']['testing']} ảnh.")
nhan("Lỗi mình đã gặp:", "Khi đổi sang bộ của SV1, project còn dữ liệu của bộ cũ. API key của project không có quyền xoá, nên ảnh mới bị trộn vào ảnh cũ. "
     "Cách xử lý: vào Dashboard → Danger zone → Delete all data in this project, kiểm tra hai nhóm về 0, rồi mới chạy script. Luôn nhìn lại số ảnh sau khi tải.")
h("7.3. Tạo impulse", 2)
para("Impulse là dây chuyền xử lý của Edge Impulse: ảnh vào → khối xử lý → khối học → kết quả.")
table(["Vào đâu", "Chọn gì", "Vì sao"], [
    ["Create impulse → Image data", "Image width 160, height 160", "Kích thước của cấu hình đã chọn ở Bước 5"],
    ["Resize mode", "Squash", "Ảnh gốc 224×224 đã vuông, co thẳng về 160×160 không cắt mất phần nào của quả"],
    ["Add a processing block", "Image", "Khối chuẩn bị ảnh"],
    ["Add a learning block", "Transfer Learning (Images)", "Dùng mô hình học sẵn, đúng cách làm ở Bước 2"],
    ["", "Bấm Save impulse", ""],
], [5.0, 4.6, 6.6], size=10.5)
caption("Bảng 9. Cài đặt ở trang Create impulse")
h("7.4. Khối Image", 2)
step("Mở trang Image ở cột trái, để Color depth là RGB. Màu là thông tin chính để phân biệt xanh, chín, hỏng, nên không dùng ảnh xám.")
step("Bấm Save parameters, rồi Generate features, chờ job chạy xong.")
h("7.5. Khối Transfer learning", 2)
table(["Ô cài đặt", "Giá trị", "Vì sao"], [
    ["Model (Choose a different model)", "MobileNetV2 160x160 0.35", "Cấu hình đã chọn"],
    ["Neurons in final dense layer", "Không có (no final dense layer), dropout 0,1", "Lựa chọn có sẵn của Edge Impulse cho mô hình này; khác máy tính ở chỗ không có lớp Dense 16"],
    ["Number of training cycles", "20", "Bằng số epoch trên máy tính"],
    ["Learning rate", "0,0005", "Bằng trên máy tính"],
    ["Data augmentation", "Bật", "Như Bước 3"],
    ["Auto-weight classes", "Bật", "Tương đương trọng số lớp, bù cho lớp Unripe ít ảnh"],
    ["Validation set size", "20%", "Edge Impulse tách ngẫu nhiên 20% Training làm tập kiểm định"],
    ["Training processor", "CPU", "Bản miễn phí"],
], [5.0, 4.6, 6.6], size=10.5)
caption("Bảng 10. Cài đặt ở trang Transfer learning")
para("Bấm Save & train và chờ. Khi xong, trang hiện accuracy, loss và ma trận nhầm lẫn trên tập kiểm định. Ô Model version ở góc cho chuyển giữa Unoptimized (float32) và Quantized (int8).")
h("7.6. Model testing", 2)
step("Mở trang Model testing, bấm Classify all. Đây là kết quả float32 trên 973 ảnh Testing.")
step("Trong phần cài đặt của trang Model testing, bật Test “Quantized (int8)” model, rồi bấm Classify all lần nữa. Đây là kết quả int8.")
step("Tải hai file TensorFlow Lite (float32 và int8) về ket_qua/edge_impulse/. Trên web chúng nằm ở Dashboard, mục Download block output; mình tải bằng API của Edge Impulse.")
h("7.7. Kết quả và cách đọc", 2)
od = EI["on_device_uoc_tinh_cortex_m4f_80mhz"]
table(["Phiên bản", "Val accuracy", "Test accuracy", "RAM ước tính", "Flash ước tính", "Độ trễ ước tính"],
      [[k, pct(EI["validation"][k]["accuracy"], 1), pct(EI["testing"][k]["accuracy"]), od[k]["peak_ram"], od[k]["flash"], f"{od[k]['inferencing_ms']} ms"] for k in ("float32", "int8")],
      [2.4, 2.6, 2.8, 2.8, 2.8, 2.8])
caption("Bảng 11. Kết quả trên Edge Impulse")
figure(os.path.join(KQ, "edge_impulse", "ei_model_testing_int8.jpg"), 14.5, "Hình 4. Trang Model testing của Edge Impulse, phiên bản int8")
bullet(f"Con số để báo cáo là Test accuracy: float32 {pct(EI['testing']['float32']['accuracy'])}, int8 {pct(EI['testing']['int8']['accuracy'])}.", "Số nào dùng.")
bullet(f"Val accuracy ({pct(EI['validation']['float32']['accuracy'], 1)} với float32) cao hơn Test vì Edge Impulse tách tập kiểm định ngẫu nhiên từ Training, nên ảnh cùng quả dễ rơi vào cả hai phía. Không dùng số này để kết luận.", "Vì sao Val cao hơn Test.")
bullet("Edge Impulse xếp ảnh có độ tin cậy cao nhất dưới 0,6 vào cột Uncertain và tính là sai. Cách tính thông thường chỉ lấy lớp có xác suất lớn nhất. Vì vậy accuracy của Edge Impulse chặt hơn một chút.", "Cột Uncertain.")
bullet("RAM, flash và độ trễ là ước tính cho vi điều khiển Cortex-M4F 80 MHz, thiết bị mặc định của Edge Impulse, không phải điện thoại. Chúng cho thấy int8 cần khoảng một phần ba RAM và flash so với float32. Số trên điện thoại là phần SV3 đo.", "RAM, flash, độ trễ.")
bullet(f"Bản int8 đoán {vn(EI['testing']['int8']['cm_pct'][0][1])}% ảnh Ripe thành Rotten, cùng kiểu lỗi đã thấy trên máy tính ở Bước 6.", "Kiểu lỗi.")
tu_kiem(["Số ảnh trên trang Data acquisition đúng 5.520 và 973.", "Giải thích được vì sao Val accuracy trên Edge Impulse cao hơn Test accuracy.", "Biết số RAM và độ trễ ở Bảng 11 là ước tính cho thiết bị nào."])

# ============================================================
h("Bước 8 – Chấm lại mô hình Edge Impulse trên máy tính")
nhan("Làm gì:", "Nạp hai file .tflite tải từ Edge Impulse và tự chấm trên 973 ảnh kiểm tra, bằng cùng cách đã chấm mô hình của mình.")
nhan("Vì sao:", "Để so hai mô hình trên cùng một thước đo, và để chắc rằng file tải về chạy được ngoài Edge Impulse trước khi giao cho SV3.")
code("~/.venvs/ce340/bin/python 03b_cham_lai_mo_hinh_edge_impulse.py")
nhan("Chi tiết dễ sai:", "Mô hình của Edge Impulse nhận ảnh đã chia về khoảng 0–1, còn mô hình huấn luyện trên máy tính nhận 0–255. Đưa nhầm khoảng giá trị thì accuracy rơi về mức đoán bừa. "
     "Luôn kiểm tra đầu vào của một file .tflite trước khi dùng.")
nhan("Điều tìm ra:", "Accuracy thay đổi theo thuật toán co ảnh từ 224 về 160:")
table(["Kiểu co ảnh", "float32", "int8"], [[k, pct(v["float32"]), pct(v["int8"])] for k, v in _rs.items()], [4.5, 3.5, 3.5])
caption("Bảng 12. Accuracy của mô hình Edge Impulse trên tập kiểm tra theo kiểu co ảnh")
nhan("Đọc kết quả:", f"Bản float32 gần như không đổi, nhưng bản int8 chênh tới {num(100 * (max(v['int8'] for v in _rs.values()) - min(v['int8'] for v in _rs.values())))} điểm chỉ vì cách co ảnh. "
     "Đây là lời dặn quan trọng cho SV3: ảnh từ camera phải được co theo cùng kiểu với lúc huấn luyện (bilinear), nếu không accuracy trên điện thoại sẽ thấp hơn con số trong báo cáo mà không rõ vì sao.")
table(["", f"Máy tính ({B})", "Edge Impulse"], [
    ["Lớp đầu ra", "Dense 16 + Dropout 0,1", "Không có lớp Dense, Dropout 0,1"],
    ["Ảnh dùng để học", f"{best['n_train']} (kiểm định {best['n_valid']} ảnh riêng)", f"{num(EI['du_lieu']['training'], 0)}, tự tách 20% ngẫu nhiên"],
    ["Test accuracy float32", pct(f32["test"]["accuracy"]), pct(EI["testing"]["float32"]["accuracy"])],
    ["Test accuracy int8", pct(i8["test"]["accuracy"]), pct(EI["testing"]["int8"]["accuracy"])],
    ["Kích thước file float32", f"{num(f32['size_kb'], 0)} KB", f"{num(EIL['float32']['size_kb'], 0)} KB"],
    ["Kích thước file int8", f"{num(i8['size_kb'], 0)} KB", f"{num(EIL['int8']['size_kb'], 0)} KB"],
], [5.6, 5.3, 5.3])
caption("Bảng 13. Hai lần huấn luyện đặt cạnh nhau")
para("Hai bên cho cùng một bức tranh: float32 khoảng 97%, int8 thấp hơn vài điểm, đều trên 90%, và yếu ở cùng một chỗ (Ripe bị đoán thành Rotten).")

# ============================================================
h("Bước 9 – Khảo sát cho thiết bị biên")
nhan("Làm gì:", "Huấn luyện 4 kiến trúc × 3 kích thước ảnh × 3 seed, tổng cộng 36 lần, và với mỗi cấu hình đo cả float32, int8, số phép tính, kích thước file.")
nhan("Vì sao:", "Bước 5 phát hiện bản int8 có thể tụt hơn 25 điểm, nhưng mới thử trên một kiến trúc và một seed. Bước này trả lời ba câu hỏi:")
bullet("Hiện tượng tụt int8 là thật hay do may rủi của một lần chạy? Chạy 3 seed để biết.")
bullet("Có mô hình nào nhẹ hơn cấu hình đang dùng mà int8 vẫn đạt 90% không? Điều này quan trọng với thiết bị yếu.")
bullet("MobileNetV3 mới hơn MobileNetV2, vậy có nên đổi sang không?")
para("Đây cũng là phần mới của đề tài so với các bài báo trong đề cương: các bài đó chỉ báo accuracy float32 trên máy chủ, không báo int8.")
nhan("Seed là gì và vì sao chạy 3 seed:", "Huấn luyện có nhiều chỗ ngẫu nhiên: trọng số khởi đầu của phần đầu, thứ tự ảnh, phép tăng cường. Seed là con số cố định chuỗi ngẫu nhiên đó. "
     "Đổi seed thì kết quả xê dịch một chút. Chạy 3 seed cho biết mức xê dịch, từ đó biết chênh lệch bao nhiêu thì mới đáng gọi là khác nhau.")
nhan("MAC là gì:", "Số phép nhân-cộng mô hình phải làm cho một ảnh. Nó tỉ lệ với thời gian chạy và không phụ thuộc máy nào, nên dùng để so chi phí tính toán giữa các mô hình.")
nhan("Làm thế nào:", "")
code("""~/.venvs/ce340/bin/python 06_khao_sat_thiet_bi_bien.py
~/.venvs/ce340/bin/python 07_chan_doan_int8.py V3Smin_160 V2a035_96""")
para("Script 06 mất khoảng một giờ. Nếu bị ngắt, chạy lại thì nó bỏ qua những lần đã có kết quả. Kết quả nằm ở ket_qua/thiet_bi_bien/tong_hop.csv.")
data = []
for r in TBB:
    data.append([r["kien_truc"].replace(".", ","), f"{r['anh']}×{r['anh']}", num(r["mac_trieu"]), pct(r["test_f32_tb"], 1),
                 f"{pct(r['test_int8_tb'], 1)} ({pct(r['test_int8_min'], 1)[:-1]}–{pct(r['test_int8_max'], 1)[:-1]})", num(r["kb_int8"], 0), "Đạt" if r["dat_muc_tieu"] else "Không"])
table(["Kiến trúc", "Ảnh", "MAC (triệu)", "Test f32", "Test int8, trung bình (thấp nhất–cao nhất)", "KB int8", "int8 ≥ 90% cả 3 seed"],
      data, [3.9, 1.8, 1.7, 1.7, 3.8, 1.5, 2.0], size=10)
caption("Bảng 14. Khảo sát 12 cấu hình, trung bình 3 seed, trên tập kiểm tra")
figure(os.path.join(KQ, "thiet_bi_bien", "float32_vs_int8.png"), 15, "Hình 5. Accuracy float32 và int8 của 12 cấu hình")
h("9.1. Đọc kết quả", 2)
step(f"{len(_dat)} trên 12 cấu hình có int8 đạt 90% ở cả 3 seed, và tất cả là MobileNetV2.")
step(f"MobileNetV3 Small, cả bản thường và bản minimalistic: float32 {_v3f}, tốt ngang MobileNetV2, nhưng int8 chỉ {_v3i}. Trả lời câu hỏi thứ ba: không nên đổi sang MobileNetV3 với cách lượng tử hoá này.")
step(f"MobileNetV2 0,35 ảnh 96×96: int8 từ {pct(TB['V2a035_96']['test_int8_min'], 0)} đến {pct(TB['V2a035_96']['test_int8_max'], 0)} ở cả 3 seed. Trả lời câu hỏi thứ nhất: hiện tượng ở Bước 5 là thật, không phải may rủi.")
step(f"MobileNetV2 0,35 ảnh 128×128: int8 {pct(TB['V2a035_128']['test_int8_tb'], 1)} với {num(TB['V2a035_128']['mac_trieu'])} triệu MAC, so với {num(TB['V2a035_160']['mac_trieu'])} triệu của ảnh 160×160, "
     f"ít hơn {num(100 * (1 - TB['V2a035_128']['mac_trieu'] / TB['V2a035_160']['mac_trieu']), 0)}%. Trả lời câu hỏi thứ hai: có lựa chọn nhẹ hơn, đổi lại accuracy thấp hơn khoảng 1 điểm.")
step(f"Cùng một cấu hình, int8 giữa 3 seed chênh nhau tới khoảng {num(100 * max(r['test_int8_max'] - r['test_int8_min'] for r in _dat))} điểm ở các cấu hình đạt. Đây là căn cứ cho ngưỡng 1 điểm trong quy tắc chọn ở Bước 5.")
figure(os.path.join(KQ, "thiet_bi_bien", "danh_doi_int8.png"), 14, "Hình 6. Đánh đổi giữa chi phí tính toán và accuracy int8")
h("9.2. Chẩn đoán: int8 tụt vì đâu", 2)
para("Script 07 lấy hai cấu hình bị tụt, huấn luyện lại, rồi thử bốn cách lượng tử hoá khác nhau. Mỗi cách kiểm tra một giả thuyết.")
_a, _b = CD["V3Smin_160"], CD["V2a035_96"]
table(["Cách lượng tử hoá", "Giả thuyết được kiểm tra", "MobileNetV3 Small min 160", "MobileNetV2 0,35 96"], [
    ["Không lượng tử hoá (float32)", "Mốc so sánh", pct(_a["float32"], 1), pct(_b["float32"], 1)],
    ["int8, 300 ảnh hiệu chỉnh", "Cách đang dùng", pct(_a["int8_300_anh"], 1), pct(_b["int8_300_anh"], 1)],
    ["int8, 1.500 ảnh hiệu chỉnh", "Có phải do thiếu ảnh hiệu chỉnh?", pct(_a["int8_1500_anh"], 1), pct(_b["int8_1500_anh"], 1)],
    ["Chỉ lượng tử hoá trọng số", "Có phải do trọng số bị làm tròn?", pct(_a["chi_luong_tu_hoa_trong_so"], 1), pct(_b["chi_luong_tu_hoa_trong_so"], 1)],
    ["Kích hoạt 16 bit, trọng số 8 bit", "Có phải do giá trị trung gian bị làm tròn?", pct(_a["kich_hoat_16bit_trong_so_8bit"], 1), pct(_b["kich_hoat_16bit_trong_so_8bit"], 1)],
], [4.6, 5.0, 3.4, 3.2], size=10.5)
caption("Bảng 15. Accuracy trên tập kiểm định với bốn cách lượng tử hoá (seed 42)")
step("Tăng ảnh hiệu chỉnh từ 300 lên 1.500 không cải thiện. Loại giả thuyết thiếu ảnh hiệu chỉnh.")
step("Chỉ lượng tử hoá trọng số thì accuracy gần như giữ nguyên. Vậy lỗi không nằm ở trọng số, mà ở các giá trị trung gian (kích hoạt) giữa các lớp.")
step(f"Cho kích hoạt 16 bit: MobileNetV3 lên lại {pct(_a['kich_hoat_16bit_trong_so_8bit'], 0)}, khớp với giả thuyết trên. Nhưng MobileNetV2 96×96 vẫn chỉ {pct(_b['kich_hoat_16bit_trong_so_8bit'], 0)}, nên với cấu hình này còn nguyên nhân khác; Bước 12 tìm tiếp theo từng tầng và sửa được.")
nhan("Giới hạn của phần này:", "Chẩn đoán chỉ chạy một seed trên hai cấu hình. Đủ để loại hai giả thuyết, chưa đủ để khẳng định nguyên nhân gốc.")
tu_kiem([f"Nhớ kết luận chính: {len(_dat)}/12 cấu hình đạt, đều là MobileNetV2; MobileNetV3 Small int8 chỉ {_v3i}.", "Giải thích được vì sao phải chạy nhiều seed.", "Nói được phần nào của chẩn đoán đã chắc và phần nào chưa."])

# ============================================================
h("Bước 10 – Bàn giao cho SV3 và SV4")
nhan("Làm gì:", "Gom mô hình và thông tin cần thiết vào một chỗ, kèm hướng dẫn dùng đủ để người nhận không phải hỏi lại.")
nhan("Vì sao:", "Phần lớn lỗi khi đưa mô hình lên thiết bị không nằm ở mô hình mà ở cách đưa ảnh vào: sai khoảng giá trị, sai kiểu co ảnh, sai thứ tự nhãn. Viết rõ ra thì tránh được.")
table(["Giao gì", "Ở đâu", "Cho ai"], [
    ["Mô hình chính float32 và int8", "mo_hinh/tomato_mobilenetv2_*.tflite", "SV3, SV4"],
    ["Thứ tự nhãn", "mo_hinh/labels.txt", "SV3, SV4"],
    ["Thông tin cấu hình và kết quả", "mo_hinh/cau_hinh_duoc_chon.json", "SV3, SV4"],
    ["Bốn mô hình ứng viên nhẹ/nặng hơn", "mo_hinh/ung_vien_thiet_bi_bien/ + thong_tin.json", "SV3 đo trên điện thoại"],
    ["Hai mô hình của Edge Impulse", "ket_qua/edge_impulse/*.tflite", "SV3 nếu triển khai qua Edge Impulse"],
], [5.6, 6.6, 4.0], size=10.5)
caption("Bảng 16. Danh sách bàn giao")
para("Năm điều phải dặn người nhận:")
step(f"Ảnh đầu vào là RGB, kích thước {best['size']}×{best['size']}, giá trị 0–255. Không chia cho 255, không trừ trung bình; việc chuẩn hoá đã nằm trong mô hình.")
step("Co ảnh bằng kiểu bilinear, như lúc huấn luyện (xem Bảng 12).")
step("Với bản int8: lấy scale và zero_point từ mô hình rồi đổi ảnh sang int8, thực tế là lấy điểm ảnh trừ 128.")
step("Đầu ra là 3 số theo thứ tự Ripe, Rotten, Unripe. Lấy vị trí của số lớn nhất.")
step("Hai file của Edge Impulse thì khác: đầu vào là ảnh đã chia về khoảng 0–1.")
para("Từ 09/12 có thêm hai file Nhom09_SV2_HaMi_Huong_dan_cho_SV3.docx và Nhom09_SV2_HaMi_Huong_dan_cho_SV4.docx (mỗi bạn một file hướng dẫn), công cụ mo_hinh/chay_thu.py, 12 ảnh mẫu kèm đáp án và các bản int8 đã sửa; script 18 tạo ra các thứ này.", italic=True)
para("Đoạn mã mẫu để chạy bản int8 trên máy tính, SV3 và SV4 dùng làm điểm xuất phát:")
code(f"""import numpy as np, tensorflow as tf
from PIL import Image

it = tf.lite.Interpreter("mo_hinh/tomato_mobilenetv2_int8.tflite")
it.allocate_tensors()
i, o = it.get_input_details()[0], it.get_output_details()[0]

img = Image.open("anh.jpg").convert("RGB").resize(({best['size']}, {best['size']}), Image.BILINEAR)
x = np.asarray(img, dtype=np.float32)[None]          # 0..255
s, z = i["quantization"]
x = np.clip(np.round(x / s + z), -128, 127).astype(np.int8)

it.set_tensor(i["index"], x); it.invoke()
y = it.get_tensor(o["index"])[0]
print(["Ripe", "Rotten", "Unripe"][int(y.argmax())])""")

# ============================================================
h("Bước 11 – Viết báo cáo")
nhan("Làm gì:", "Sinh các file Word bằng script, lấy số trực tiếp từ thư mục ket_qua/.")
nhan("Vì sao dùng script thay vì gõ tay:", "Khi đổi sang bộ dữ liệu của SV1, mọi con số trong báo cáo đều thay đổi. Gõ tay thì dễ sót một con số cũ ở đâu đó. "
     "Script đọc số từ file kết quả nên chạy lại là báo cáo khớp với lần huấn luyện mới nhất.")
code("""~/.venvs/ce340/bin/python 04_viet_bao_cao.py              # phần huấn luyện
~/.venvs/ce340/bin/python 05_viet_file_doc_lai.py         # bản đọc lại
~/.venvs/ce340/bin/python 10_viet_bao_cao_tuan_4_5_6.py   # báo cáo tuần
~/.venvs/ce340/bin/python 11_viet_huong_dan_tung_buoc.py  # file này""")
nhan("Nguyên tắc khi viết phần kết quả:", "")
bullet("Mỗi con số phải chỉ ra được nó nằm trong file nào của ket_qua/.")
bullet("Nói rõ số đo trên tập nào (kiểm định hay kiểm tra) và của phiên bản nào (float32 hay int8).")
bullet("Viết cả phần hạn chế. Một báo cáo nói rõ điểm yếu của dữ liệu đáng tin hơn một báo cáo chỉ có con số đẹp.")

# ============================================================
import muc_cai_thien
muc_cai_thien.them(h, para, bullet, table, caption, "Bước 12 – Kiểm chứng bổ sung sau khi đối chiếu với bài báo", bang=18, muc_con="12.")
nhan("Chạy thế nào:", "Sáu script 12 đến 17, theo thứ tự. Bước 13 và 15 huấn luyện nhiều lần nên mất khoảng một giờ.")
code("""$P 12_chia_theo_qua.py                         # gom nhóm, ghi chia_G.csv và chia_K.csv
$P 13_huan_luyen_chia_theo_qua.py              # C5 trên 3 cách chia x 3 seed
$P 14_go_loi_int8_tung_tang.py V2a035_96       # rồi chạy lại với V2a035_160
$P 15_sua_int8_96.py V2a035_96 V2a035_160      # huấn luyện lại lớp đầu ra
$P 16_grad_cam_va_nen.py                       # Grad-CAM, che ảnh, đổi nền
$P 17_viet_doi_chieu_va_cai_thien.py           # file Word có hình""")
tu_kiem(["Giải thích được vì sao chia theo ảnh cho con số cao hơn chia theo nhóm quả.", "Nói được lỗi int8 ở 96×96 nằm ở đâu và cách sửa là gì.", "Nêu được hai bằng chứng cho thấy mô hình có dùng nền ảnh."])

# ============================================================
import muc_edge_impulse
muc_edge_impulse.them(h, para, bullet, table, caption, "Bước 13 – Huấn luyện lại các cấu hình đã chọn trên Edge Impulse và tải bản int8 đã sửa lên", bang="E")

h("Nếu phải làm lại từ đầu: thứ tự lệnh")
code("""cd Project/HaMi_SV2
P=~/.venvs/ce340/bin/python
$P 01_thong_ke_du_lieu.py                      # vài giây
$P 02_huan_luyen_mobilenetv2.py                # khoảng 13 phút
#  xoá dữ liệu cũ trên Edge Impulse trước, nếu có
$P 03_tai_len_edge_impulse.py                  # rồi Bước 7.3-7.6
$P 03b_cham_lai_mo_hinh_edge_impulse.py
$P 06_khao_sat_thiet_bi_bien.py                # khoảng 1 giờ
$P 07_chan_doan_int8.py V3Smin_160 V2a035_96
$P 04_viet_bao_cao.py
$P 05_viet_file_doc_lai.py
$P 11_viet_huong_dan_tung_buoc.py""")
para("Phần trên Edge Impulse không tự động: sau khi huấn luyện lại ở đó, các con số mới phải được chép tay vào ket_qua/edge_impulse/ket_qua_edge_impulse.json.", italic=True)

h("Bảng tra lỗi thường gặp")
table(["Hiện tượng", "Nguyên nhân thường gặp", "Cách xử lý"], [
    ["No module named tensorflow", "Chạy bằng python3 của máy", "Dùng ~/.venvs/ce340/bin/python"],
    ["Script báo không tìm thấy thư mục valid", "Bộ của SV1 đặt tên thư mục kiểm định là val", "Script 02 đã có dòng SPLIT_DIR đổi valid thành val; đừng đổi tên thư mục"],
    ["Accuracy quanh 33% ở mọi epoch", "Ảnh bị chuẩn hoá hai lần, hoặc nhãn lệch thứ tự", "Đưa ảnh 0–255 vào mô hình; kiểm tra thứ tự Ripe, Rotten, Unripe"],
    ["float32 tốt, int8 chỉ 60–75%", "Cấu hình nhạy với lượng tử hoá (ảnh 96×96 alpha 0,35, hoặc MobileNetV3)", "Dùng ảnh 128 hoặc 160, hoặc alpha 0,5; xem Bảng 14"],
    ["int8 đoán sai gần hết khi tự viết mã chạy", "Quên đổi ảnh sang int8", "Trừ 128, hoặc dùng scale và zero_point của mô hình"],
    ["Mô hình Edge Impulse đoán bừa khi chạy trên máy", "Đưa ảnh 0–255 vào mô hình cần 0–1", "Chia ảnh cho 255 trước khi đưa vào"],
    ["Số ảnh trên Edge Impulse nhiều hơn 5.520 + 973", "Dữ liệu cũ chưa xoá", "Dashboard → Danger zone → Delete all data, rồi tải lại"],
    ["Tải lên Edge Impulse báo lỗi 401", "API key sai hoặc thiếu trong .env", "Lấy lại key ở Dashboard → Keys"],
    ["Chạy lại ra số hơi khác", "Khác phiên bản thư viện hoặc khác máy", "Giữ nguyên môi trường ce340; chênh vài phần mười điểm là bình thường"],
], [4.6, 5.4, 6.2], size=10)
caption("Bảng 17. Lỗi thường gặp và cách xử lý")

h("Từ điển thuật ngữ")
for k, v in [
    ("Accuracy", "tỉ lệ ảnh đoán đúng trên tổng số ảnh."),
    ("Alpha", "hệ số độ rộng của MobileNet; alpha nhỏ thì mô hình nhỏ."),
    ("Augmentation (tăng cường dữ liệu)", "biến đổi ngẫu nhiên ảnh huấn luyện để mô hình thấy nhiều biến thể hơn."),
    ("Batch", "số ảnh xử lý trong một lần cập nhật trọng số."),
    ("Class weight (trọng số lớp)", "hệ số làm lỗi trên lớp ít ảnh được tính nặng hơn."),
    ("Confusion matrix (ma trận nhầm lẫn)", "bảng đếm số ảnh theo nhãn thật và nhãn dự đoán."),
    ("Edge device (thiết bị biên)", "thiết bị chạy mô hình tại chỗ, như điện thoại hay vi điều khiển, không qua máy chủ."),
    ("Epoch", "một lượt đi hết tập huấn luyện."),
    ("Fine-tune", "mở băng một phần mô hình nền và huấn luyện tiếp với learning rate rất nhỏ."),
    ("Freeze (đóng băng)", "giữ nguyên trọng số của một phần mô hình khi huấn luyện."),
    ("Impulse", "dây chuyền xử lý trên Edge Impulse: dữ liệu vào, khối xử lý, khối học."),
    ("Learning rate", "độ dài mỗi bước chỉnh trọng số."),
    ("Loss", "con số đo mức sai của mô hình; huấn luyện là làm nó nhỏ đi."),
    ("MAC", "số phép nhân-cộng cho một lần dự đoán; thước đo chi phí tính toán."),
    ("Overfitting", "mô hình học thuộc tập huấn luyện nên kém trên ảnh mới."),
    ("Precision, recall, F1", "xem cách tính ở Bước 6.2."),
    ("Quantization (lượng tử hoá)", "đổi số thực 32 bit sang số nguyên 8 bit để mô hình nhỏ và nhanh hơn."),
    ("Representative dataset (ảnh hiệu chỉnh)", "ảnh mẫu dùng để chọn khoảng giá trị khi lượng tử hoá."),
    ("Rò rỉ dữ liệu", "thông tin của tập kiểm tra lọt vào lúc huấn luyện, làm điểm số cao giả."),
    ("Seed", "con số cố định chuỗi ngẫu nhiên, để chạy lại ra cùng kết quả."),
    ("TFLite", "định dạng mô hình gọn của TensorFlow cho điện thoại và vi điều khiển."),
    ("Transfer learning", "dùng lại mô hình đã học trên bộ dữ liệu lớn cho bài toán mới."),
]:
    bullet(v, k + ":")

h("Những gì chưa làm và phải nói thật khi báo cáo")
bullet("Các bước 5 đến 9 dùng cách chia theo ảnh; con số thực tế hơn ở Bước 12. Vẫn chưa có kết quả trên một bộ dữ liệu cà chua khác nguồn (chờ SV4).")
bullet("Mô hình có dựa vào nền ảnh (Bước 12); chưa huấn luyện lại với tăng cường nền.")
bullet("Chưa rà toàn bộ nhãn bằng mắt, chưa xem có hệ thống các ảnh bị đoán sai.")
bullet("Chưa đo RAM và độ trễ trên điện thoại (SV3).")
bullet("Bảy cấu hình ở Bước 5 mỗi cấu hình chỉ chạy một seed.")
bullet("Trên Edge Impulse mỗi cấu hình chỉ chạy một lần; hai trong năm cấu hình là gần đúng (Bước 13).")
bullet("Đã khoanh được lỗi int8 ở 96×96 vào các tầng đầu và sửa được (Bước 12), nhưng chưa rõ vì sao riêng kích thước này bị nặng; chưa so với QAT.")

out = os.path.join(HERE, "Nhom09_SV2_HaMi_Huong_dan_tung_buoc.docx")
doc.save(out); print("Da luu:", out)
