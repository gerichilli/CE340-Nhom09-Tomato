"""
CE340 - Nhom 09 - SV2 - Buoc 18: gom goi ban giao cho SV3 (do tren dien thoai) va SV4 (bo anh doc lap).
- chep cac ban int8 da sua (buoc 15) vao mo_hinh/ung_vien_thiet_bi_bien/
- cham lai MOI file .tflite trong mo_hinh/ bang chinh cong cu mo_hinh/chay_thu.py -> mo_hinh/danh_sach_mo_hinh.csv
- mo_hinh/anh_mau/ + dap_an.csv (de SV3 doi chieu ket qua tren dien thoai), mo_hinh/phieu_do_SV3.csv
- Nhom09_SV2_HaMi_Huong_dan_cho_SV3_SV4.docx
   ~/.venvs/ce340/bin/python 18_ban_giao_sv3_sv4.py
"""
import os, sys, json, csv, shutil
import numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__)); MH = os.path.join(HERE, "mo_hinh"); UV = os.path.join(MH, "ung_vien_thiet_bi_bien")
TEST = os.path.join(HERE, "..", "Dataset_clean", "test"); KQ = os.path.join(HERE, "ket_qua")
sys.path.insert(0, MH); import chay_thu as ct

# ---- 1. chep cac ban da sua
for ten in ("V2a035_96", "V2a035_128", "V2a035_160"):
    src = os.path.join(KQ, "go_loi_int8", ten, "model_int8_sua_lop_dau_ra.tflite")
    if os.path.exists(src): shutil.copy(src, os.path.join(UV, f"{ten}_int8_sua.tflite"))
src = os.path.join(KQ, "thiet_bi_bien", "V2a035_96_s42", "model_float32.tflite")
if os.path.exists(src): shutil.copy(src, os.path.join(UV, "V2a035_96_float32.tflite"))

# ---- 2. cham lai moi mo hinh
TH = {r["cau_hinh"]: r for r in json.load(open(os.path.join(KQ, "thiet_bi_bien", "tong_hop.json")))}
SUA = json.load(open(os.path.join(KQ, "go_loi_int8", "sua_lop_dau_ra.json")))
# (file, cau hinh, uu tien do, vai tro)
DS = [("tomato_mobilenetv2_int8.tflite", "V2a035_160", 1, "Mô hình chính (C5), int8"),
      ("tomato_mobilenetv2_float32.tflite", "V2a035_160", 1, "Mô hình chính (C5), float32"),
      ("ung_vien_thiet_bi_bien/V2a035_96_int8_sua.tflite", "V2a035_96", 1, "Nhẹ nhất, int8 đã sửa lớp đầu ra"),
      ("ung_vien_thiet_bi_bien/V2a035_96_float32.tflite", "V2a035_96", 2, "Nhẹ nhất, float32 (để so với int8)"),
      ("ung_vien_thiet_bi_bien/V2a035_128_int8_sua.tflite", "V2a035_128", 2, "Mức giữa, int8 đã sửa lớp đầu ra"),
      ("ung_vien_thiet_bi_bien/V2a035_128_int8.tflite", "V2a035_128", 2, "Mức giữa, int8"),
      ("ung_vien_thiet_bi_bien/V2a035_128_float32.tflite", "V2a035_128", 3, "Mức giữa, float32"),
      ("ung_vien_thiet_bi_bien/V2a035_160_int8_sua.tflite", "V2a035_160", 1, "Như C5, int8 đã sửa lớp đầu ra"),
      ("ung_vien_thiet_bi_bien/V2a035_160_int8.tflite", "V2a035_160", 3, "Như C5 (lần huấn luyện khác), int8"),
      ("ung_vien_thiet_bi_bien/V2a035_160_float32.tflite", "V2a035_160", 3, "Như C5 (lần huấn luyện khác), float32"),
      ("ung_vien_thiet_bi_bien/V2a050_96_int8.tflite", "V2a050_96", 2, "Alpha 0,50 ảnh nhỏ, int8"),
      ("ung_vien_thiet_bi_bien/V2a050_96_float32.tflite", "V2a050_96", 3, "Alpha 0,50 ảnh nhỏ, float32"),
      ("ung_vien_thiet_bi_bien/V2a050_160_int8.tflite", "V2a050_160", 2, "Chính xác nhất, nặng nhất, int8"),
      ("ung_vien_thiet_bi_bien/V2a050_160_float32.tflite", "V2a050_160", 3, "Chính xác nhất, nặng nhất, float32")]
DS = [d for d in DS if os.path.exists(os.path.join(MH, d[0]))]
anh = ct.liet_ke(TEST); bang = []
for f, cfg, ut, vt in DS:
    mh = ct.MoHinh(os.path.join(MH, f)); r = ct.cham(mh, anh)
    x = (np.random.RandomState(0).rand(1, mh.size, mh.size, 3) * 255 - (128 if mh.int8 else 0)).astype(np.int8 if mh.int8 else np.float32)
    tg = [mh.doan(x)[1] for _ in range(320)][20:]
    bang.append(dict(file=f, cau_hinh=cfg, uu_tien_do=ut, vai_tro=vt, anh_vao=mh.size, kieu="int8" if mh.int8 else "float32",
                     kb=round(os.path.getsize(os.path.join(MH, f)) / 1024, 1), mac_trieu=TH[cfg]["mac_trieu"],
                     ram_kb_uoc_tinh=TH[cfg]["ram_kb_int8" if mh.int8 else "ram_kb_f32"],
                     test_accuracy=round(r["accuracy"], 4), recall_Ripe=round(r["recall"][0], 4), recall_Rotten=round(r["recall"][1], 4), recall_Unripe=round(r["recall"][2], 4),
                     ms_may_tinh_1_luong=round(float(np.median(tg)), 3)))
    print(f, bang[-1]["test_accuracy"], bang[-1]["ms_may_tinh_1_luong"])
with open(os.path.join(MH, "danh_sach_mo_hinh.csv"), "w", newline="", encoding="utf-8") as fo:
    w = csv.DictWriter(fo, fieldnames=list(bang[0])); w.writeheader(); w.writerows(bang)

# ---- 3. anh mau + dap an (de doi chieu tren dien thoai)
AM = os.path.join(MH, "anh_mau"); shutil.rmtree(AM, ignore_errors=True); os.makedirs(AM)
mau = []
for k, n in enumerate(ct.NHAN):
    fs = [p for p, y in anh if y == k]
    for j, p in enumerate(fs[:: max(len(fs) // 4, 1)][:4]):
        d = os.path.join(AM, f"{n}_{j + 1}.jpg"); shutil.copy(p, d); mau.append((d, n))
chinh = [d for d in DS if d[2] == 1]
with open(os.path.join(AM, "dap_an.csv"), "w", newline="", encoding="utf-8") as fo:
    w = csv.writer(fo); w.writerow(["anh", "nhan_that", "mo_hinh", "du_doan", "p_Ripe", "p_Rotten", "p_Unripe"])
    for f, *_ in chinh:
        mh = ct.MoHinh(os.path.join(MH, f))
        for p, n in mau:
            pr, _ = mh.doan(mh.doc_anh(p)); w.writerow([os.path.basename(p), n, f, ct.NHAN[int(pr.argmax())]] + [f"{v:.3f}" for v in pr])

# ---- 4. phieu do cho SV3
with open(os.path.join(MH, "phieu_do_SV3.csv"), "w", newline="", encoding="utf-8-sig") as fo:
    w = csv.writer(fo); w.writerow(["file", "uu_tien_do", "dien_thoai", "chip", "android", "cach_do (benchmark/app)", "so_luong", "ms_trung_vi", "ms_p90", "ram_mb", "khop_dap_an_anh_mau (x/12)", "ghi_chu"])
    for b in sorted(bang, key=lambda b: b["uu_tien_do"]):
        for lu in (1, 4): w.writerow([b["file"], b["uu_tien_do"], "", "", "", "", lu, "", "", "", "", ""])

# ---- 5. thong_tin.json
json.dump({"ghi_chu": "Cham lai bang mo_hinh/chay_thu.py tren Dataset_clean/test (973 anh, cach chia theo anh). Dau vao RGB 0-255, co anh bilinear, chuan hoa nam trong mo hinh. Nhan: Ripe, Rotten, Unripe. Ban *_int8_sua: lop dau ra duoc huan luyen lai tren dac trung cua mang nen int8 (buoc 15). do tre la tren CPU may tinh, chi de xep hang.",
           "mo_hinh": bang}, open(os.path.join(UV, "thong_tin.json"), "w"), ensure_ascii=False, indent=1)

# ================= file Word =================
pct = lambda x, d=1: f"{100 * float(x):.{d}f}".replace(".", ",") + "%"
so = lambda x, d=1: f"{float(x):.{d}f}".replace(".", ",")
doc = Document(); st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(13); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for s in doc.sections: s.left_margin = Cm(3); s.right_margin = Cm(2); s.top_margin = Cm(2); s.bottom_margin = Cm(2)
_b = [0]; _n = [0]
def para(t="", bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph(); r = p.add_run(t); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align is not None: p.alignment = align
    p.paragraph_format.space_after = Pt(6); return p
def h(t, lv=1):
    p = para(t, bold=True, size=14 if lv == 1 else 13); p.paragraph_format.space_before = Pt(12 if lv == 1 else 6); p.paragraph_format.keep_with_next = True; _n[0] = 0
def bullet(t, lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if lead: p.add_run(lead + " ").bold = True
    p.add_run(t); p.paragraph_format.space_after = Pt(3)
def step(t, lead=None):
    _n[0] += 1; p = doc.add_paragraph(); p.add_run(f"{_n[0]}. ").bold = True
    if lead: p.add_run(lead + " ").bold = True
    p.add_run(t); p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.6); p.paragraph_format.space_after = Pt(3)
def code(t):
    for i, line in enumerate(t.split("\n")):
        p = doc.add_paragraph(); r = p.add_run(line); r.font.name = "Courier New"; r.font.size = Pt(8.5); r.element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.left_indent = Cm(0.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
def bang_(ten, dau, dong, rong=None, size=10.5):
    _b[0] += 1; p = para(f"Bảng {_b[0]}. {ten}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12); p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(dau)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, d in enumerate(dau):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(d); r.bold = True; r.font.size = Pt(size)
    for row in dong:
        cs = t.add_row().cells
        for i, v in enumerate(row): cs[i].text = ""; cs[i].paragraphs[0].add_run(str(v)).font.size = Pt(size)
    if rong:
        for row in t.rows:
            for i, w in enumerate(rong): row.cells[i].width = Cm(w)
    para()

B = {b["file"]: b for b in bang}; c5 = B["tomato_mobilenetv2_int8.tflite"]; n96 = B["ung_vien_thiet_bi_bien/V2a035_96_int8_sua.tflite"]
C = json.load(open(os.path.join(KQ, "chia_theo_qua", "ket_qua_huan_luyen.json"))); N = json.load(open(os.path.join(KQ, "grad_cam", "ket_qua.json")))
para("HƯỚNG DẪN DÙNG MÔ HÌNH CHO SV3 VÀ SV4", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=15)
para("Nhóm 09 – CE340 – Nhận dạng và phân loại quả cà chua · SV2 (Hà Mi) bàn giao", align=WD_ALIGN_PARAGRAPH.CENTER)

h("1. Đọc trước: mỗi bạn cần làm gì")
bullet(f"đo độ trễ và RAM của các mô hình trong Bảng 2 trên điện thoại, ghi vào mo_hinh/phieu_do_SV3.csv, rồi chọn một mô hình cho ứng dụng. Đọc mục 2, 3, 4.", "SV3:")
bullet("chụp bộ ảnh cà chua độc lập, chấm các mô hình trên bộ đó bằng một lệnh, gửi lại file kết quả. Đọc mục 2, 3, 5.", "SV4:")
bullet("mọi thứ nằm trong thư mục HaMi_SV2/mo_hinh/ của repo. Không cần huấn luyện lại gì.", "Cả hai:")
bang_("Nội dung thư mục mo_hinh/", ["File hoặc thư mục", "Nội dung"], [
    ["tomato_mobilenetv2_int8.tflite, tomato_mobilenetv2_float32.tflite", "Mô hình chính (C5): MobileNetV2 alpha 0,35, ảnh 160×160"],
    ["ung_vien_thiet_bi_bien/", f"{len(bang) - 2} mô hình khác để so sánh, kèm thong_tin.json"],
    ["labels.txt", "Thứ tự nhãn: Ripe, Rotten, Unripe"],
    ["chay_thu.py", "Công cụ đoán một ảnh, chấm một thư mục ảnh, đo độ trễ trên máy tính"],
    ["danh_sach_mo_hinh.csv", "Bảng 2 ở dạng file"],
    ["anh_mau/ và anh_mau/dap_an.csv", "12 ảnh mẫu và kết quả đúng của từng mô hình ưu tiên 1, để kiểm tra ứng dụng"],
    ["phieu_do_SV3.csv", "Phiếu để SV3 điền số đo"],
], [7.5, 8.5])

h("2. Danh sách mô hình")
para("Tất cả là MobileNetV2 huấn luyện trên bộ dữ liệu SV1 làm sạch. Tên file cho biết cấu hình: a035 là alpha 0,35; số sau là cạnh ảnh; đuôi _sua là bản int8 đã huấn luyện lại lớp đầu ra để hợp với mạng nền int8.")
bang_(f"Các mô hình bàn giao. Accuracy chấm lại bằng chay_thu.py trên {bang[0] and len(anh)} ảnh của Dataset_clean/test", ["Ưu tiên đo", "File", "Ảnh vào", "KB", "Triệu phép nhân", "Accuracy", "ms trên máy tính"],
      [[b["uu_tien_do"], os.path.basename(b["file"]).replace(".tflite", ""), f"{b['anh_vao']}×{b['anh_vao']}", so(b["kb"], 0), so(b["mac_trieu"]), pct(b["test_accuracy"]), so(b["ms_may_tinh_1_luong"], 2)]
       for b in sorted(bang, key=lambda b: (b["uu_tien_do"], b["anh_vao"], b["kb"]))], [1.4, 6.6, 1.8, 1.3, 1.7, 1.8, 1.7], size=9.5)
bullet("Ưu tiên 1 là bắt buộc đo. Ưu tiên 2 đo nếu còn thời gian. Ưu tiên 3 chỉ để đối chiếu.")
bullet("Tên file bỏ đuôi .tflite; hai file tomato_… nằm ngay trong mo_hinh/, các file còn lại nằm trong ung_vien_thiet_bi_bien/. Cột ms là độ trễ trên CPU máy tính với 1 luồng, chỉ dùng để xếp hạng; số trên điện thoại sẽ lớn hơn nhiều.")
bullet(f"Accuracy trong bảng đo trên tập kiểm tra chia theo ảnh nên hơi lạc quan. Khi chia theo nhóm quả, mô hình chính đạt khoảng {pct(C['K']['test_float32_tb'], 0)}–{pct(C['G']['test_float32_tb'], 0)} (float32). Với ảnh tự chụp có thể thấp hơn nữa.")
bullet("Bản _sua và bản float32 cùng tên không dùng chung lớp đầu ra. Đừng lấy trọng số của bản này ghép với bản kia.")

h("3. Quy ước đầu vào và đầu ra (cả hai bạn phải làm đúng)")
step("Ảnh màu RGB (không phải BGR). Nếu ảnh có kênh alpha thì bỏ kênh alpha.", "Màu:")
step("co ảnh về đúng cạnh mô hình cần (96, 128 hoặc 160) bằng kiểu bilinear. Ảnh không vuông thì cắt vuông ở giữa trước khi co.", "Kích thước:")
step("giữ giá trị điểm ảnh 0–255. Không chia cho 255, không trừ trung bình. Việc chuẩn hoá đã nằm trong mô hình.", "Giá trị:")
step("với mô hình float32, đưa vào số thực 0–255. Với mô hình int8, đưa vào (điểm ảnh − 128) kiểu int8, tức khoảng −128…127.", "Kiểu số:")
step("3 số theo thứ tự Ripe, Rotten, Unripe. Với mô hình int8, đầu ra cũng là int8; xác suất = (giá trị + 128) / 256. Nếu chỉ cần nhãn thì lấy vị trí của số lớn nhất, không cần đổi.", "Đầu ra:")
bang_("Lỗi thường gặp và dấu hiệu", ["Làm sai", "Dấu hiệu"], [
    ["Chia ảnh cho 255", "Mô hình gần như luôn đoán một lớp"],
    ["Đưa 0–255 vào mô hình int8 mà không trừ 128", "Kết quả sai nhiều, ảnh sáng bị bão hoà"],
    ["Dùng BGR thay RGB", "Ripe và Unripe bị đoán lẫn lộn"],
    ["Sai thứ tự nhãn", "Accuracy rất thấp nhưng ổn định"],
    ["Co ảnh kiểu nearest", "Accuracy int8 giảm khoảng 3–5 điểm"],
    ["Dùng sai cạnh ảnh", "Lỗi kích thước tensor khi chạy"],
], [7.5, 8.5])

h("4. Chạy thử trên máy tính (cả hai bạn)")
step("Cài Python 3.9 trở lên, rồi cài thư viện:")
code("pip install tensorflow pillow numpy")
step("Lấy repo về (hoặc cập nhật), vào thư mục mô hình:")
code("git pull\ncd HaMi_SV2/mo_hinh")
step("Đoán thử một ảnh mẫu. Kết quả phải là Rotten:")
code("python chay_thu.py --mo_hinh tomato_mobilenetv2_int8.tflite --anh anh_mau/Rotten_1.jpg")
step(f"Chấm mô hình chính trên tập kiểm tra của nhóm. Kết quả phải là {pct(c5['test_accuracy'], 2)} trên {len(anh)} ảnh. Nếu ra số khác, môi trường của bạn có vấn đề, báo SV2:")
code("python chay_thu.py --mo_hinh tomato_mobilenetv2_int8.tflite --thu_muc ../../Dataset_clean/test")
step("Chấm tất cả mô hình trên cùng một bộ ảnh và ghi ra file:")
code("python chay_thu.py --tat_ca --thu_muc ../../Dataset_clean/test --ghi ket_qua.csv")
para("Lệnh cuối ghi hai file: ket_qua.csv (mỗi mô hình một dòng) và ket_qua_anh_sai.csv (danh sách ảnh bị đoán sai của từng mô hình).")

h("5. Phần của SV3: đo trên điện thoại")
h("5.1. Đo gì", 2)
bullet("Độ trễ một lần suy luận: trung vị và phân vị 90, tính bằng mili giây, với 1 luồng và 4 luồng CPU.")
bullet("RAM khi chạy mô hình (MB).")
bullet("Mô hình có cho kết quả đúng trên điện thoại không: chạy 12 ảnh trong anh_mau/ và so với dap_an.csv.")
h("5.2. Cách đo để số so sánh được", 2)
step("Đo mọi mô hình trên cùng một điện thoại, cùng một lần. Ghi tên máy, chip, phiên bản Android.")
step("Tắt các ứng dụng khác, không cắm sạc, để máy nguội. Máy nóng sẽ tự giảm tốc.")
step("Mỗi mô hình chạy 10 lượt làm nóng rồi bỏ, sau đó chạy ít nhất 50 lượt và lấy trung vị.")
step("Chỉ tính thời gian gọi mô hình, không tính thời gian đọc và co ảnh. Nếu muốn, ghi riêng thời gian tiền xử lý.")
step("Đo trên CPU trước. GPU hoặc NNAPI chỉ thử thêm sau khi đã có số CPU.")
h("5.3. Cách A: công cụ benchmark của TensorFlow Lite (nhanh, không cần viết ứng dụng)", 2)
para("TensorFlow Lite (nay gọi là LiteRT) có sẵn công cụ benchmark_model cho Android, tải ở trang tài liệu “Performance measurement” của LiteRT. Cần bật USB debugging và cài adb.")
code("""adb push tomato_mobilenetv2_int8.tflite /data/local/tmp/
adb push android_aarch64_benchmark_model /data/local/tmp/benchmark_model
adb shell chmod +x /data/local/tmp/benchmark_model
adb shell /data/local/tmp/benchmark_model \\
    --graph=/data/local/tmp/tomato_mobilenetv2_int8.tflite \\
    --num_threads=1 --warmup_runs=10 --num_runs=50""")
para("Công cụ in thời gian suy luận trung bình (micro giây) và mức bộ nhớ. Chạy lại với --num_threads=4. Công cụ này dùng dữ liệu ngẫu nhiên nên chỉ đo tốc độ, không kiểm tra được kết quả đúng sai. SV2 chưa chạy được công cụ này vì không có điện thoại Android nối máy; tên file tải về có thể khác tuỳ phiên bản.")
h("5.4. Cách B: đo trong ứng dụng Android", 2)
para("Đoạn mã Kotlin dưới đây dùng thư viện org.tensorflow:tensorflow-lite. Mã viết theo đúng quy ước ở mục 3 nhưng SV2 chưa biên dịch và chạy thử trên điện thoại, SV3 cần kiểm tra bằng 12 ảnh mẫu.")
code("""// build.gradle:  implementation "org.tensorflow:tensorflow-lite:2.16.1"
val opt = Interpreter.Options().apply { setNumThreads(1) }
val tflite = Interpreter(loadModelFile("tomato_mobilenetv2_int8.tflite"), opt)
val size = tflite.getInputTensor(0).shape()[1]   // 96, 128 hoac 160
val laInt8 = tflite.getInputTensor(0).dataType() == DataType.INT8

fun tienXuLy(bmp: Bitmap): ByteBuffer {
    // true = co anh kieu bilinear
    val b = Bitmap.createScaledBitmap(bmp, size, size, true)
    val px = IntArray(size * size)
    b.getPixels(px, 0, size, 0, 0, size, size)
    val soByte = size * size * 3 * (if (laInt8) 1 else 4)
    val buf = ByteBuffer.allocateDirect(soByte)
    buf.order(ByteOrder.nativeOrder())
    for (p in px) {
        val r = (p shr 16) and 0xFF
        val g = (p shr 8) and 0xFF
        val bl = p and 0xFF
        if (laInt8) {
            buf.put((r - 128).toByte())
            buf.put((g - 128).toByte())
            buf.put((bl - 128).toByte())
        } else {
            buf.putFloat(r.toFloat())
            buf.putFloat(g.toFloat())
            buf.putFloat(bl.toFloat())
        }
    }
    buf.rewind(); return buf
}

// tra ve 0 = Ripe, 1 = Rotten, 2 = Unripe
fun doan(bmp: Bitmap): Int {
    val vao = tienXuLy(bmp)
    return if (laInt8) {
        val ra = Array(1) { ByteArray(3) }
        tflite.run(vao, ra)
        ra[0].indices.maxByOrNull { ra[0][it] }!!
    } else {
        val ra = Array(1) { FloatArray(3) }
        tflite.run(vao, ra)
        ra[0].indices.maxByOrNull { ra[0][it] }!!
    }
}

// do do tre: 10 luot lam nong, 50 luot do, lay trung vi
// (voi mo hinh float32 thi doi ByteArray thanh FloatArray)
val vao = tienXuLy(anhBatKy)
val ra = Array(1) { ByteArray(3) }
repeat(10) { vao.rewind(); tflite.run(vao, ra) }
val ms = (1..50).map {
    vao.rewind()
    val t = SystemClock.elapsedRealtimeNanos()
    tflite.run(vao, ra)
    (SystemClock.elapsedRealtimeNanos() - t) / 1e6
}.sorted()
Log.d("DoTre", "trung vi ${ms[25]} ms, p90 ${ms[45]} ms")""")
para("RAM: đọc Debug.getNativeHeapAllocatedSize() trước khi tạo Interpreter và sau khi chạy vài lượt, lấy hiệu; hoặc xem trong Android Studio Profiler.")
h("5.5. Kiểm tra kết quả đúng trước khi tin số đo", 2)
para("Cho ứng dụng đoán 12 ảnh trong anh_mau/ với từng mô hình ưu tiên 1, so cột du_doan trong dap_an.csv. Phải khớp 12/12 hoặc 11/12 (co ảnh trên Android và trên máy tính khác nhau một chút). Nếu khớp ít hơn, xem Bảng 3.")
h("5.6. Gửi lại", 2)
bullet("File phieu_do_SV3.csv đã điền (mỗi mô hình hai dòng: 1 luồng và 4 luồng).")
bullet(f"Mô hình bạn chọn cho ứng dụng và lý do. Gợi ý: bản 96×96 đã sửa ({pct(n96['test_accuracy'])}) cần ít phép tính hơn mô hình chính khoảng {so(c5['mac_trieu'] / n96['mac_trieu'])} lần; nếu trên điện thoại nó nhanh hơn rõ thì đáng chọn.")

h("6. Phần của SV4: bộ ảnh độc lập")
h("6.1. Vì sao cần", 2)
dn = N["doi_nen"]["ket_qua"]
para(f"Tập kiểm tra hiện tại cùng nguồn với tập huấn luyện. SV2 đã thấy mô hình có dùng nền ảnh để đoán: đổi nền sáng thành nền đỏ làm accuracy trên {N['doi_nen']['so_anh']} ảnh thử giảm từ {pct(dn['goc (trang)']['accuracy'])} xuống {pct(dn['do']['accuracy'])}. Bộ ảnh của SV4 là cách duy nhất để biết mô hình chạy thế nào với quả và nền chưa từng thấy.")
h("6.2. Chụp thế nào", 2)
step("Ít nhất 50 ảnh mỗi lớp (Ripe, Rotten, Unripe); nhiều hơn thì tốt hơn. Ghi rõ nếu một lớp khó kiếm.")
step("Nhiều quả khác nhau, mỗi quả tối đa 3–4 ảnh ở góc khác. Ghi lại số quả của mỗi lớp.")
step("Ít nhất ba loại nền: nền sáng (giấy trắng, bàn trắng), nền tối, nền tự nhiên (bàn gỗ, rổ, lá cây). Mỗi lớp đều phải có đủ các loại nền, nếu không thì kết quả theo nền không so được.")
step("Một quả chiếm phần lớn khung hình, đủ sáng, không nhoè. Chụp bằng camera điện thoại bình thường, không chỉnh màu.")
step("Không lấy ảnh từ Tomato v4 hay Roboflow. Ảnh tải trên mạng thì ghi nguồn và để riêng.")
step("Nhãn do người chụp quyết định lúc chụp. Quả nào khó phân biệt giữa chín và hỏng thì để vào thư mục riêng tên kho_phan_biet, không đưa vào ba lớp.")
h("6.3. Xếp thư mục", 2)
code("""bo_anh_SV4/
    tat_ca/      Ripe/  Rotten/  Unripe/      <- moi anh
    nen_sang/    Ripe/  Rotten/  Unripe/      <- ban sao, chia theo nen
    nen_toi/     Ripe/  Rotten/  Unripe/
    nen_tu_nhien/Ripe/  Rotten/  Unripe/""")
para("Mỗi thư mục phải có đủ ba thư mục con Ripe, Rotten, Unripe (để trống cũng được). Ảnh dạng jpg hoặc png, kích thước bất kỳ; công cụ tự co ảnh. Ảnh không vuông nên cắt vuông trước.")
h("6.4. Chấm", 2)
code("""cd HaMi_SV2/mo_hinh
python chay_thu.py --tat_ca --thu_muc DUONG_DAN/bo_anh_SV4/tat_ca      --ghi sv4_tat_ca.csv
python chay_thu.py --tat_ca --thu_muc DUONG_DAN/bo_anh_SV4/nen_sang    --ghi sv4_nen_sang.csv
python chay_thu.py --tat_ca --thu_muc DUONG_DAN/bo_anh_SV4/nen_toi     --ghi sv4_nen_toi.csv
python chay_thu.py --tat_ca --thu_muc DUONG_DAN/bo_anh_SV4/nen_tu_nhien --ghi sv4_nen_tu_nhien.csv""")
h("6.5. Đọc kết quả và gửi lại", 2)
bullet("Cột accuracy và ba cột recall trong mỗi file csv là số cần báo cáo. Với ít ảnh, mỗi ảnh sai làm đổi 1–2 điểm phần trăm, nên ghi kèm số ảnh.")
bullet("Mở file *_anh_sai.csv để xem mô hình sai ở ảnh nào; chọn vài ảnh tiêu biểu đưa vào báo cáo.")
bullet("Gửi lại cho SV2: các file csv, số ảnh và số quả mỗi lớp, mô tả ngắn cách chụp. Nếu được thì gửi cả bộ ảnh.")
bullet("Nếu accuracy trên ảnh tự chụp thấp hơn nhiều so với Bảng 2 thì đó là kết quả thật, cứ báo đúng như vậy. Đừng chọn lại ảnh cho đẹp số.")

h("7. Liên hệ khi gặp lỗi")
bullet("Chạy bước 4 mục 4 không ra đúng con số: gửi SV2 toàn bộ dòng lệnh và phần chữ in ra.")
bullet("Ứng dụng trên điện thoại không khớp ảnh mẫu: gửi kèm đoạn mã tiền xử lý ảnh.")
out = os.path.join(HERE, "Nhom09_SV2_HaMi_Huong_dan_cho_SV3_SV4.docx"); doc.save(out); print(out)
