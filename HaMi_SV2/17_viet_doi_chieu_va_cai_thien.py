"""
CE340 - Nhom 09 - SV2 - Buoc 17: tao file Word "Doi chieu voi bai bao khoa hoc va ba cai thien".
Doc so tu ket_qua/{chia_theo_qua, go_loi_int8, grad_cam}.  Chay sau cac buoc 12-16:
   ~/.venvs/ce340/bin/python 17_viet_doi_chieu_va_cai_thien.py
"""
import os, json, csv
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__)); KQ = os.path.join(HERE, "ket_qua")
C = json.load(open(os.path.join(KQ, "chia_theo_qua", "ket_qua_huan_luyen.json")))
S = json.load(open(os.path.join(KQ, "go_loi_int8", "sua_lop_dau_ra.json")))
G96 = json.load(open(os.path.join(KQ, "go_loi_int8", "V2a035_96", "giu_float.json")))
G160 = json.load(open(os.path.join(KQ, "go_loi_int8", "V2a035_160", "giu_float.json")))
N = json.load(open(os.path.join(KQ, "grad_cam", "ket_qua.json")))
pct = lambda x, d=1: f"{100 * float(x):.{d}f}".replace(".", ",") + "%"

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(13); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for s in doc.sections: s.left_margin = Cm(3); s.right_margin = Cm(2); s.top_margin = Cm(2); s.bottom_margin = Cm(2)
_b = [0]; _h = [0]
def para(t="", bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align is not None: p.alignment = align
    p.paragraph_format.space_after = Pt(6); return p
def h(t):
    p = para(t, bold=True, size=14); p.paragraph_format.space_before = Pt(12); p.paragraph_format.keep_with_next = True
def bullet(t, lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if lead: p.add_run(lead + " ").bold = True
    p.add_run(t); p.paragraph_format.space_after = Pt(3)
def bang(ten, dau, dong, rong=None):
    _b[0] += 1; p = para(f"Bảng {_b[0]}. {ten}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12); p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(dau)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, d in enumerate(dau):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(d); r.bold = True; r.font.size = Pt(11)
    for row in dong:
        cs = t.add_row().cells
        for i, v in enumerate(row):
            cs[i].text = ""; cs[i].paragraphs[0].add_run(str(v)).font.size = Pt(11)
    if rong:
        for row in t.rows:
            for i, w in enumerate(rong): row.cells[i].width = Cm(w)
    para()
def hinh(path, ten, w=15):
    _h[0] += 1; doc.add_picture(path, width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(f"Hình {_h[0]}. {ten}", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)

para("ĐỐI CHIẾU VỚI BÀI BÁO KHOA HỌC VÀ BA CẢI THIỆN", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=15)
para("Nhóm 09 – CE340 – Nhận dạng và phân loại quả cà chua – Phần của SV2 (Hà Mi)", align=WD_ALIGN_PARAGRAPH.CENTER)

cu, g, k = C["CU"], C["G"], C["K"]; s96, s160 = S["V2a035_96"], S["V2a035_160"]; gc = N["grad_cam"]; dn = N["doi_nen"]["ket_qua"]
h("1. Tóm tắt")
bullet(f"Khi chia dữ liệu theo nhóm quả thay vì theo ảnh, độ chính xác test của cấu hình đã chọn (C5) từ {pct(cu['test_float32_tb'])} còn {pct(g['test_float32_tb'])} (chia theo nhóm ảnh gần giống) và {pct(k['test_float32_tb'])} (chia theo cụm, khó nhất) ở bản float32; bản int8 từ {pct(cu['test_int8_tb'])} còn {pct(g['test_int8_tb'])} và {pct(k['test_int8_tb'])}.", "Chia lại dữ liệu.")
bullet(f"Lỗi int8 của MobileNetV2 0.35 ở ảnh 96×96 nằm ở khoảng 10 tầng đầu và có hướng rõ: ảnh Ripe bị đoán thành Rotten. Huấn luyện lại riêng lớp đầu ra trên đặc trưng do chính mạng nền int8 tạo ra đưa bản int8 từ {pct(s96['test_int8_truoc_tb'])} lên {pct(s96['test_int8_sau_tb'])} trên test (trung bình 3 seed), mô hình vẫn 100% int8 và cùng dung lượng.", "Sửa int8.")
bullet(f"Grad-CAM cho thấy {pct(gc['ti_le_chu_y_o_giua'], 0)} sự chú ý nằm ở vùng giữa ảnh (nếu trải đều là 36%), nhưng mô hình vẫn phụ thuộc nền: chỉ riêng màu viền ảnh đã đoán đúng nhãn {pct(N['chi_mau_vien']['accuracy'], 0)}, và đổi nền trắng sang nền đỏ làm độ chính xác trên nhóm ảnh thử từ {pct(dn['goc (trang)']['accuracy'])} còn {pct(dn['do']['accuracy'])}.", "Mô hình nhìn vào đâu.")

h("2. Đối chiếu với các bài báo")
bang("Việc nhóm đã làm so với các bài báo", ["Việc nhóm làm", "Bài báo đối chiếu", "Nhận xét"], [
    ["MobileNetV2, transfer learning, đóng băng mạng nền", "Quach 2023; Quach 2024", "Cách làm phổ biến. Họ báo 95,16–98% trên bộ dữ liệu khác; không so trực tiếp được."],
    ["Lọc ảnh trùng trước khi chia tập", "Kapoor và Narayanan 2023", "Ảnh trùng giữa train và test là một dạng rò rỉ họ liệt kê."],
    ["Chia tập theo ảnh", "Waseem 2025", "Waseem chia theo quả. Đây là điểm nhóm làm chưa chặt; mục 3 đo ảnh hưởng."],
    ["Chọn mô hình bằng tập val, báo cáo trên test", "Kapoor và Narayanan 2023", "Đúng chuẩn."],
    ["Báo cả float32 và int8, nhiều seed", "Waseem 2025", "Waseem báo một lần chạy; chênh lệch 0,03 điểm của họ không đủ để kết luận."],
    ["Tách lỗi do trọng số và do kích hoạt, rồi tìm theo từng tầng", "Nagel 2021, mục 3.7", "Đúng quy trình gỡ lỗi họ khuyến nghị; mục 4 làm tiếp bước theo tầng."],
    ["Kiểm tra mô hình nhìn vào đâu", "Quach 2023", "Trước đây nhóm chưa làm; mục 5 bổ sung."],
], [5, 4, 7])
para("Về tính mới: việc MobileNet dễ mất độ chính xác khi lượng tử hóa sau huấn luyện đã được biết (Krishnamoorthi 2018; Nagel 2019, 2021). Phần riêng của nhóm là chỉ ra lỗi ở ảnh 96×96 có hướng (Ripe thành Rotten), khoanh được vùng tầng gây lỗi, và sửa được bằng cách chỉ huấn luyện lại lớp đầu ra. Kết quả mới kiểm trên một bộ dữ liệu và một kiến trúc.")

h("3. Cải thiện 1: chia dữ liệu theo nhóm quả")
para("Bộ dữ liệu không có mã quả. Nhóm gom ảnh cùng lớp thành nhóm bằng đặc trưng ImageNet của MobileNetV2 rồi chia 70/15/15 theo nhóm. Cách G dùng gom cụm phân cấp liên kết trung bình (khoảng cách cosine 0,20), cho các nhóm nhỏ gồm ảnh của cùng một quả ở góc khác. Cách K dùng KMeans 60 cụm mỗi lớp và đưa cả cụm vào một tập, nên test gồm những kiểu ảnh mô hình chưa thấy. Mỗi cách huấn luyện lại C5 với 3 seed.")
bang("Độ chính xác test của C5 theo cách chia (trung bình 3 seed, trong ngoặc là thấp nhất–cao nhất)", ["Cách chia", "1-NN không huấn luyện", "float32", "int8"],
     [[n, pct(v["1nn_test"]), f"{pct(v['test_float32_tb'])} ({pct(v['test_float32_min'])[:-1]}–{pct(v['test_float32_max'])})", f"{pct(v['test_int8_tb'])} ({pct(v['test_int8_min'])[:-1]}–{pct(v['test_int8_max'])})"]
      for n, v in (("Theo ảnh (cách đang dùng)", cu), ("G: theo nhóm ảnh gần giống", g), ("K: theo cụm (khó nhất)", k))], [5.5, 3.5, 3.5, 3.5])
hinh(os.path.join(KQ, "chia_theo_qua", "so_sanh_cach_chia.png"), "Độ chính xác test theo cách chia dữ liệu", 12)
hinh(os.path.join(KQ, "chia_theo_qua", "nhom_mau.jpg"), "Tám nhóm ảnh mẫu của cách G: mỗi hàng là một nhóm, cùng một quả ở góc khác", 9)
para("Cách đọc: con số theo cách chia cũ là cận trên. Con số theo cách G và K gần với tình huống gặp quả chưa từng thấy hơn. Việc gom nhóm dựa trên độ giống của ảnh nên không chắc tách đúng từng quả; muốn chắc cần tập test do nhóm tự chụp.")

h("4. Cải thiện 2: gỡ lỗi int8 theo từng tầng và sửa")
para("Bước 1 (đã có từ trước): lượng tử hóa riêng trọng số thì độ chính xác giữ nguyên, nên lỗi đến từ kích hoạt. Bước 2 (mới): dùng QuantizationDebugger của TensorFlow Lite để giữ lại dạng số thực một số tầng rồi đo lại trên tập val.")
def gf(G, n): return pct(G["giu_float"][n]["val"])
bang("Độ chính xác val khi giữ một số tầng ở dạng số thực (seed 42)", ["Tầng giữ số thực", "96×96", "160×160"],
     [["Không giữ tầng nào (int8 hết)", pct(G96["val_int8_het"]), pct(G160["val_int8_het"])]] +
     [[n.replace("tang dau", "tầng đầu").replace("tang cuoi", "tầng cuối"), gf(G96, n), gf(G160, n)] for n in ("3 tang dau", "5 tang dau", "10 tang dau", "20 tang dau", "10 tang cuoi", "20 tang cuoi")] +
     [["Mô hình số thực", pct(G96["val_float"]), pct(G160["val_float"])]], [7, 4, 4])
para("Mô hình dùng trong bảng này lấy trọng số ở epoch cuối (không chọn epoch tốt nhất) nên mức số thực thấp hơn bảng sau một chút. Giữ 10 tầng đầu ở dạng số thực thì độ chính xác trở lại ngang mức số thực; giữ 20 tầng cuối không có tác dụng. Lỗi vì vậy sinh ra ở phần đầu mạng nền. Khoảng giá trị kích hoạt theo từng kênh của ba bộ trọng số 96, 128, 160 gần như nhau, nên giả thuyết một kênh lệch hẳn (Nagel 2019) không giải thích được trường hợp này. Ma trận nhầm lẫn cho thấy lỗi có hướng: phần lớn ảnh Ripe bị đoán thành Rotten.")
para("Cách sửa: giữ nguyên mạng nền, chạy mạng nền int8 trên tập huấn luyện (ảnh gốc và hai bản tăng cường) để lấy đặc trưng, rồi huấn luyện lại lớp đầu ra trên các đặc trưng đó. Lớp đầu ra nhờ vậy học trên đúng dữ liệu mà nó sẽ gặp khi chạy int8. Mô hình cuối vẫn lượng tử hóa int8 toàn bộ.")
bang("Bản int8 trước và sau khi huấn luyện lại lớp đầu ra (trung bình 3 seed)", ["Cấu hình", "float32 test", "int8 test trước", "int8 test sau", "int8 val trước", "int8 val sau"],
     [[n, pct(v["test_float_tb"]), pct(v["test_int8_truoc_tb"]), pct(v["test_int8_sau_tb"]), pct(v["val_int8_truoc_tb"]), pct(v["val_int8_sau_tb"])]
      for n, v in (("MobileNetV2 0.35, 96×96", s96), ("MobileNetV2 0.35, 128×128", S.get("V2a035_128")), ("MobileNetV2 0.35, 160×160", s160)) if v and "test_int8_sau_tb" in v], [4.5, 2.3, 2.5, 2.3, 2.5, 2.3])
c1, c2 = s96["42"]["cm_truoc"], s96["42"]["cm_sau"]
para(f"Ở 96×96, seed 42: trước khi sửa có {c1[0][1]} trong {sum(c1[0])} ảnh Ripe bị đoán thành Rotten, sau khi sửa còn {c2[0][1]}. Bản 96×96 int8 sau sửa có dung lượng {str(s96['42']['kb']).replace('.', ',')} KB và ít phép tính hơn bản 160×160 khoảng 2,8 lần. Lớp đầu ra mới được chọn theo tập val nên cột val có thể hơi lạc quan; cột test không tham gia vào việc chọn. Sau khi sửa, lớp đầu ra chỉ hợp với mạng nền int8: nếu chạy cùng trọng số ở dạng số thực thì độ chính xác val giảm còn khoảng 91–93%. Giới hạn: thư viện huấn luyện có lượng tử hóa đầy đủ (QAT, Jacob 2018) không chạy được với Keras 3 đang dùng nên chưa so được với QAT; nguyên nhân vì sao sai lệch ở các tầng đầu lớn hơn ở 96×96 vẫn chưa rõ.")

h("5. Cải thiện 3: mô hình nhìn vào quả hay nhìn vào nền")
cv = N["chi_mau_vien"]; che = N["che"]
bang("Các phép kiểm tra trên tập test (C5, 160×160, bản số thực)", ["Phép kiểm tra", "Kết quả", "Ý nghĩa"], [
    ["Ảnh gốc", pct(N["test_goc"]["accuracy"]), "Mốc so sánh"],
    ["Chỉ dùng màu viền ảnh (hồi quy logistic, không dùng mô hình)", pct(cv["accuracy"]), f"Đoán bừa theo lớp đông nhất là {pct(cv['doan_bua_lop_dong_nhat'])}. Nền ảnh đã làm lộ nhãn."],
    ["Grad-CAM: phần chú ý ở vùng giữa ảnh", pct(gc["ti_le_chu_y_o_giua"]), f"Trải đều là 36%. Ảnh đoán sai: {pct(gc['anh_sai'])}."],
    ["Che viền ảnh bằng màu xám (giữ quả)", pct(che["che_vien_xam"]["accuracy"]), "Mô hình tốt thì gần như không đổi."],
    ["Che giữa ảnh bằng màu xám (chỉ còn nền)", pct(che["che_giua_xam"]["accuracy"]), f"Recall lớp Unripe vẫn {pct(che['che_giua_xam']['recall']['Unripe'], 0)}: mô hình đoán Unripe từ nền."],
], [6.5, 2.5, 7])
bang(f"Đổi màu nền cho {N['doi_nen']['so_anh']} ảnh test có nền sáng", ["Nền thay vào", "Độ chính xác", "Recall Ripe", "Recall Rotten", "Recall Unripe"],
     [[n.replace("goc (trang)", "Giữ nguyên").replace("den", "Đen").replace("xam", "Xám").replace("go nau", "Nâu gỗ").replace("xanh la", "Xanh lá").replace("do", "Đỏ"), pct(v["accuracy"])] + [pct(v["recall"].get(c, 0)) for c in ("Ripe", "Rotten", "Unripe")] for n, v in dn.items()], [4, 3, 3, 3, 3])
hinh(os.path.join(KQ, "grad_cam", "grad_cam_mau.jpg"), "Grad-CAM trên ảnh test: hai hàng mỗi lớp (Ripe, Rotten, Unripe), hàng dưới là bản đồ chú ý", 14)
hinh(os.path.join(KQ, "grad_cam", "doi_nen_mau.jpg"), "Ví dụ đổi nền: hàng đầu là ảnh gốc, các hàng sau là nền đen, xám, nâu gỗ, xanh lá, đỏ", 14)
para("Giới hạn của phép thử: mặt nạ nền được tách bằng ngưỡng màu nên chỉ thay được một phần nền và để lại bóng đổ; che viền cũng cắt mất một phần của quả to. Các con số vì vậy cho biết mô hình có phụ thuộc nền, chưa cho biết chính xác phụ thuộc bao nhiêu.")

h("6. Việc còn lại")
bullet("Chấm các mô hình trên một bộ dữ liệu cà chua khác nguồn làm tập kiểm tra độc lập (SV4 làm, có file hướng dẫn riêng).")
bullet("Huấn luyện có tăng cường nền (thay nền ngẫu nhiên) rồi lặp lại mục 5.")
bullet("Đo độ trễ trên thiết bị thật; hiện chỉ có ước lượng của Edge Impulse.")
bullet("Chạy lại bảy cấu hình C1–C7 với 3 seed; thử cách sửa lớp đầu ra cho MobileNetV3.")

h("Tài liệu")
for t in ["Jacob B. và cộng sự (2018). Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference. CVPR.",
          "Kapoor S., Narayanan A. (2023). Leakage and the Reproducibility Crisis in Machine-Learning-Based Science. Patterns.",
          "Krishnamoorthi R. (2018). Quantizing deep convolutional networks for efficient inference: A whitepaper. arXiv:1806.08342.",
          "Nagel M. và cộng sự (2019). Data-Free Quantization Through Weight Equalization and Bias Correction. ICCV.",
          "Nagel M. và cộng sự (2021). A White Paper on Neural Network Quantization. arXiv:2106.08295.",
          "Quach L.-D. và cộng sự (2023). Explainable Deep Learning Models With Gradient-Weighted Class Activation Mapping for Smart Agriculture. IEEE Access.",
          "Quach L.-D. và cộng sự (2024). Tomato Health Monitoring System. IEEE Access.",
          "Waseem M. và cộng sự (2025). Automated Tomato Maturity Estimation Using an Optimized Residual Model with Pruning and Quantization Techniques. arXiv:2503.10940."]:
    bullet(t)
out = os.path.join(HERE, "Nhom09_SV2_HaMi_Doi_chieu_bai_bao_va_cai_thien.docx"); doc.save(out); print(out)
