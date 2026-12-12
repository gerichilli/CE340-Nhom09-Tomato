"""
CE340 - Nhom 09 - SV2 - Buoc 18: gom goi ban giao cho SV3 (do tren dien thoai) va SV4 (cham tren bo du lieu ca chua khac).
- chep cac ban int8 da sua (buoc 15) vao mo_hinh/ung_vien_thiet_bi_bien/
- cham lai MOI file .tflite trong mo_hinh/ bang chinh cong cu mo_hinh/chay_thu.py -> mo_hinh/danh_sach_mo_hinh.csv
- mo_hinh/anh_mau/ + dap_an.csv (de SV3 doi chieu ket qua tren dien thoai), mo_hinh/phieu_do_SV3.csv
- Nhom09_SV2_HaMi_Huong_dan_cho_SV3.docx va ..._cho_SV4.docx (moi ban mot file)
   ~/.venvs/ce340/bin/python 18_ban_giao_sv3_sv4.py
"""
import os, sys, json, csv, shutil
import numpy as np
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__)); MH = os.path.join(HERE, os.environ.get("MH", "mo_hinh")); UV = os.path.join(MH, "ung_vien_thiet_bi_bien")
TEST = os.path.join(HERE, "..", os.environ.get("DS", "Dataset_clean"), "test"); KQ = os.path.join(HERE, os.environ.get("KQ", "ket_qua"))
V2 = os.environ.get("MH", "mo_hinh") != "mo_hinh"          # goi ban giao cho bo du lieu v2: MH=mo_hinh_v2 KQ=ket_qua_v2 DS=Dataset_v2
TEN_MH = os.path.basename(MH); TEN_DS = os.environ.get("DS", "Dataset_clean"); DUOI_V2 = "_v2" if V2 else ""
os.makedirs(UV, exist_ok=True)
if V2:   # cong cu chay_thu.py cua goi v2: cat vuong o giua truoc khi co (bo v2 co anh khong vuong)
    c = open(os.path.join(HERE, "mo_hinh", "chay_thu.py"), encoding="utf-8").read()
    a = 'im = Image.open(duong_dan).convert("RGB").resize((self.size, self.size), Image.BILINEAR)'
    assert a in c
    c = c.replace(a, 'im = Image.open(duong_dan).convert("RGB"); w, h = im.size; c = min(w, h); l, t = (w - c) // 2, (h - c) // 2\n'
                     '        im = im.crop((l, t, l + c, t + c)).resize((self.size, self.size), Image.BILINEAR)   # cat vuong o giua roi co')
    c = c.replace("Dataset_clean", TEN_DS).replace("anh RGB, gia tri 0-255, co anh kieu bilinear", "anh RGB, gia tri 0-255, CAT VUONG O GIUA roi co anh kieu bilinear")
    open(os.path.join(MH, "chay_thu.py"), "w", encoding="utf-8").write(c)
    for cfg in ("V2a035_96", "V2a035_128", "V2a035_160", "V2a050_96", "V2a050_160"):
        for kieu in ("float32", "int8"):
            if (cfg, kieu) == ("V2a035_96", "int8"): continue          # ban int8 chua sua cua 96x96 khong dung duoc, khong giao
            shutil.copy(os.path.join(KQ, "thiet_bi_bien", f"{cfg}_s42", f"model_{kieu}.tflite"), os.path.join(UV, f"{cfg}_{kieu}.tflite"))
sys.path.insert(0, MH); import chay_thu as ct
CHON = json.load(open(os.path.join(MH, "cau_hinh_duoc_chon.json"))); CH_TEN = CHON["name"]
CH_CFG = f"V2a{int(round(CHON['alpha'] * 100)):03d}_{CHON['size']}"; CH_FT = CHON.get("ft", 0)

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
DS = [("tomato_mobilenetv2_int8.tflite", CH_CFG, 1, f"Mô hình chính ({CH_TEN}), int8"),
      ("tomato_mobilenetv2_float32.tflite", CH_CFG, 1, f"Mô hình chính ({CH_TEN}), float32"),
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
        if V2:
            from PIL import Image
            im = Image.open(p).convert("RGB"); w_, h_ = im.size; c_ = min(w_, h_)
            d = os.path.join(AM, f"{n}_{j + 1}.png"); im.crop(((w_ - c_) // 2, (h_ - c_) // 2, (w_ - c_) // 2 + c_, (h_ - c_) // 2 + c_)).save(d)
        else:
            d = os.path.join(AM, f"{n}_{j + 1}.jpg"); shutil.copy(p, d)
        mau.append((d, n))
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
json.dump({"ghi_chu": f"Cham lai bang {TEN_MH}/chay_thu.py tren {TEN_DS}/test ({len(anh)} anh). Dau vao RGB 0-255, co anh bilinear, chuan hoa nam trong mo hinh. Nhan: Ripe, Rotten, Unripe. Ban *_int8_sua: lop dau ra duoc huan luyen lai tren dac trung cua mang nen int8 (buoc 15). do tre la tren CPU may tinh, chi de xep hang.",
           "mo_hinh": bang}, open(os.path.join(UV, "thong_tin.json"), "w"), ensure_ascii=False, indent=1)

# ================= file Word =================
pct = lambda x, d=1: f"{100 * float(x):.{d}f}".replace(".", ",") + "%"
so = lambda x, d=1: f"{float(x):.{d}f}".replace(".", ",")
doc = None; _b = [0]; _n = [0]
def tai_lieu_moi():
    global doc
    doc = Document(); st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(13); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for s in doc.sections: s.left_margin = Cm(3); s.right_margin = Cm(2); s.top_margin = Cm(2); s.bottom_margin = Cm(2)
    _b[0] = 0; _n[0] = 0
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
        t.autofit = False
        for i, w in enumerate(rong): t.columns[i].width = Cm(w)
        for row in t.rows:
            for i, w in enumerate(rong): row.cells[i].width = Cm(w)
    para()

B = {b["file"]: b for b in bang}; c5 = B["tomato_mobilenetv2_int8.tflite"]; n96 = B["ung_vien_thiet_bi_bien/V2a035_96_int8_sua.tflite"]
C = json.load(open(os.path.join(KQ, "chia_theo_qua", "ket_qua_huan_luyen.json"))); N = json.load(open(os.path.join(KQ, "grad_cam", "ket_qua.json")))
SS = None
if V2:   # so mo hinh moi (goi nay) voi mo hinh cu (mo_hinh/) tren anh kiem tra v2 ma mo hinh cu CHUA thay (cot "sach" cua buoc 19)
    co = {r["file"]: r for r in csv.DictReader(open(os.path.join(KQ, "so_voi_ban_cu", "du_doan_test_V2a035_160.csv")))}
    ten_ = lambda p: os.path.basename(os.path.dirname(p)) + "/" + os.path.basename(p)
    sach = [(p, y) for p, y in anh if co[ten_(p)]["sach"] == "1"]; toi = [(p, y) for p, y in sach if y == 0 and co[ten_(p)]["nen_toi"] == "1"]
    SS = dict(n_sach=len(sach), n_toi=len(toi), dong=[])
    CU = os.path.join(HERE, "mo_hinh")
    for f, nhan in (("tomato_mobilenetv2_int8.tflite", "Mô hình chính, int8"), ("ung_vien_thiet_bi_bien/V2a035_160_int8_sua.tflite", "160×160, int8 đã sửa"),
                    ("ung_vien_thiet_bi_bien/V2a035_96_int8_sua.tflite", "96×96, int8 đã sửa")):
        r = {}
        for ai, goc in (("cu", CU), ("moi", MH)):
            mh = ct.MoHinh(os.path.join(goc, f)); a = ct.cham(mh, sach); b = ct.cham(mh, toi)
            r[ai] = dict(acc=a["accuracy"], toi=int(b["cm"][0, 0]), toi_thanh_rotten=int(b["cm"][0, 1]))
        SS["dong"].append(dict(file=f, nhan=nhan, **r)); print("so sanh", f, r)
    json.dump(SS, open(os.path.join(KQ, "so_voi_ban_cu", "goi_ban_giao.json"), "w"), ensure_ascii=False, indent=1)

def viet(AI):
    tai_lieu_moi(); d = 1 if AI == "SV3" else 0   # SV3 co them mot bang o muc 1
    if V2: d += 1                                  # goi v2 co them bang so sanh voi ban cu
    para(f"HƯỚNG DẪN DÙNG MÔ HÌNH CHO {AI}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=15)
    para("Nhóm 09 – CE340 – Nhận dạng và phân loại quả cà chua · SV2 (Hà Mi) bàn giao", align=WD_ALIGN_PARAGRAPH.CENTER)
    if V2:
        para("Bản v2: mô hình huấn luyện lại trên bộ dữ liệu SV1 bổ sung ngày 11/12", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        h("0. Bản v2 khác bản cũ ở đâu")
        para(f"Mô hình cũ hay đoán quả chín trên nền tối thành quả hỏng. SV1 đã bổ sung ảnh (bộ {TEN_DS}, {len(anh)} ảnh kiểm tra, ba lớp bằng nhau) và SV2 huấn luyện lại toàn bộ theo đúng quy trình cũ. "
             f"Bảng 1 so mô hình cũ và mới trên {SS['n_sach']} ảnh kiểm tra mà mô hình cũ chưa từng thấy, trong đó có {SS['n_toi']} ảnh quả chín nền tối.")
        bang_(f"Mô hình cũ và mô hình mới trên {SS['n_sach']} ảnh mô hình cũ chưa thấy", ["Mô hình", "Cũ: đúng chung", "Mới: đúng chung", f"Cũ: quả chín nền tối (trên {SS['n_toi']})", f"Mới: quả chín nền tối (trên {SS['n_toi']})"],
              [[x["nhan"], pct(x["cu"]["acc"]), pct(x["moi"]["acc"]), x["cu"]["toi"], x["moi"]["toi"]] for x in SS["dong"]], [4.6, 2.6, 2.6, 3.1, 3.1])
        bullet(f"Gói v2 nằm ở HaMi_SV2/{TEN_MH}/, tên file giống hệt gói cũ ở HaMi_SV2/mo_hinh/. Gói cũ vẫn giữ nguyên để đối chiếu. Đừng trộn file của hai gói.")
        if AI == "SV4":
            bullet("Nếu bạn đã chấm một bộ dữ liệu khác bằng gói cũ thì chấm lại đúng bộ ảnh đó bằng gói v2 (lệnh ở mục 5.5) và giữ cả hai kết quả. So hai kết quả trên cùng bộ ảnh lạ là cách kiểm tra công bằng nhất xem bản v2 có tốt hơn thật không.")
            bullet(f"Bộ v2 gom ảnh từ nhiều bộ công khai (xem báo cáo của SV1 trong {TEN_DS}/). Bộ dữ liệu bạn chọn để chấm không được nằm trong các nguồn đó; nếu bộ đang dùng bị trùng nguồn thì đổi bộ khác.")
            bullet("Công cụ chay_thu.py của gói v2 cắt vuông ở giữa ảnh trước khi thu nhỏ, gói cũ thì thu nhỏ thẳng. Với ảnh vuông hai cách cho kết quả như nhau.")
        else:
          bullet("Cách đưa ảnh vào và đọc kết quả không đổi. Nếu ứng dụng đã chạy được với gói cũ thì chỉ cần thay file .tflite.")
          bullet("Nếu bạn đã đo độ trễ và RAM với gói cũ thì các số đó vẫn dùng được: mô hình mới cùng kiến trúc và cùng kích thước. Phần cần làm lại là kiểm tra 12 ảnh mẫu (bước 5), vì đáp án đã đổi.")
        bullet("Số trong Bảng 1 hơi lạc quan cho mô hình mới: phần lớn ảnh trong đó cùng nguồn với ảnh mới thêm vào tập huấn luyện. Mô hình vẫn chỉ có ba lớp, nên vật không phải cà chua (ví dụ táo xanh) vẫn bị xếp vào một trong ba lớp.")

    h("1. Đọc trước: bạn cần làm gì")
    if AI == "SV3":
        para(f"Việc của SV3: cho mô hình chạy trên điện thoại Android, đo nó nhanh và tốn bộ nhớ bao nhiêu, rồi chọn một mô hình cho ứng dụng. Làm lần lượt sáu bước trong Bảng {d}; mỗi bước ghi rõ xem mục nào và thế nào là xong.")
        bang_("Sáu bước SV3 cần làm, theo thứ tự", ["Bước", "Làm gì", "Xem mục", "Xong khi"], [
            ["1", "Lấy repo về, chạy thử mô hình trên máy tính", "4", "Lệnh đoán ảnh mẫu ra Rotten và lệnh chấm ra đúng accuracy ghi ở mục 4"],
            ["2", "Thử nhanh bằng camera điện thoại qua mã QR (không bắt buộc, không cần cài gì)", "5.5", "Trang trên điện thoại hiện nhãn khi đưa camera vào quả cà chua"],
            ["3", "Đo độ trễ và RAM của 4 mô hình ưu tiên 1 bằng công cụ benchmark, với 1 luồng và 4 luồng", "5.2, 5.3", "8 dòng ưu tiên 1 trong phieu_do_SV3.csv có số"],
            ["4", "Đưa mô hình vào ứng dụng Android của nhóm", "3, 5.4", "Ứng dụng đoán được một ảnh bất kỳ"],
            ["5", "Cho ứng dụng đoán 12 ảnh mẫu, so với đáp án", "5.6", "Khớp 11/12 hoặc 12/12 với mỗi mô hình ưu tiên 1"],
            ["6", "Chọn một mô hình cho ứng dụng và gửi kết quả cho SV2", "5.7", "Đã gửi phiếu đo và tên mô hình được chọn"],
        ], [1.3, 7.2, 1.8, 5.7])
        bullet("Bước 3 chỉ đo tốc độ, dùng số ngẫu nhiên thay ảnh nên chưa cần quan tâm cách đưa ảnh vào. Bước 4 và 5 mới cần mục 3.")
        bullet(f"4 mô hình ưu tiên 1 là các dòng có số 1 ở cột đầu Bảng {2 + d}. Các mô hình ưu tiên 2 và 3 chỉ đo khi còn thời gian.")
        bullet("Kẹt ở bước nào thì chụp màn hình lỗi gửi SV2, đừng tự sửa file mô hình.")
    else:
        bullet("lấy một bộ dữ liệu cà chua khác với bộ nhóm đã dùng để huấn luyện, xếp ảnh về ba lớp Ripe, Rotten, Unripe, chấm các mô hình trên bộ đó bằng một lệnh, rồi gửi lại file kết quả.", "Việc của SV4:")
        bullet("mục 2 để biết có những mô hình nào; mục 4 để chạy thử trên máy tính; mục 5 là phần chấm trên bộ dữ liệu khác. Mục 3 chỉ cần khi bạn tự viết mã đọc ảnh.", "Thứ tự đọc:")
    bullet(f"Mọi thứ nằm trong thư mục HaMi_SV2/{TEN_MH}/ của repo. Không cần huấn luyện lại gì.")
    bang_(f"Nội dung thư mục {TEN_MH}/", ["File hoặc thư mục", "Nội dung"], [
        ["tomato_mobilenetv2_int8.tflite, tomato_mobilenetv2_float32.tflite", f"Mô hình chính ({CH_TEN}): MobileNetV2 alpha {so(CHON['alpha'], 2)}, ảnh {CHON['size']}×{CHON['size']}" + (", có fine-tune" if CH_FT else "")],
        ["ung_vien_thiet_bi_bien/", f"{len(bang) - 2} mô hình khác để so sánh, kèm thong_tin.json"],
        ["labels.txt", "Thứ tự nhãn: Ripe, Rotten, Unripe"],
        ["chay_thu.py", "Công cụ đoán một ảnh, chấm một thư mục ảnh, đo độ trễ trên máy tính"],
        ["danh_sach_mo_hinh.csv", f"Bảng {2 + d} ở dạng file"],
        ["anh_mau/ và anh_mau/dap_an.csv", "12 ảnh mẫu và kết quả đúng của từng mô hình ưu tiên 1, để kiểm tra ứng dụng"],
        ["phieu_do_SV3.csv", "Phiếu để SV3 điền số đo trên điện thoại"],
    ], [7.5, 8.5])

    h("2. Danh sách mô hình")
    para(("Tất cả là MobileNetV2 huấn luyện trên bộ dữ liệu v2 của SV1." if V2 else "Tất cả là MobileNetV2 huấn luyện trên bộ dữ liệu SV1 làm sạch.") + " Tên file cho biết cấu hình: a035 là alpha 0,35; số sau là cạnh ảnh; đuôi _sua là bản int8 đã huấn luyện lại lớp đầu ra để hợp với mạng nền int8.")
    bang_(f"Các mô hình bàn giao. Accuracy chấm lại bằng chay_thu.py trên {bang[0] and len(anh)} ảnh của {TEN_DS}/test", ["Ưu tiên đo", "File", "Ảnh vào", "KB", "Triệu phép nhân", "Accuracy", "ms trên máy tính"],
          [[b["uu_tien_do"], os.path.basename(b["file"]).replace(".tflite", ""), f"{b['anh_vao']}×{b['anh_vao']}", so(b["kb"], 0), so(b["mac_trieu"]), pct(b["test_accuracy"]), so(b["ms_may_tinh_1_luong"], 2)]
           for b in sorted(bang, key=lambda b: (b["uu_tien_do"], b["anh_vao"], b["kb"]))], [1.4, 6.6, 1.8, 1.3, 1.7, 1.8, 1.7], size=9.5)
    bullet("Ưu tiên 1 là bắt buộc đo. Ưu tiên 2 đo nếu còn thời gian. Ưu tiên 3 chỉ để đối chiếu.")
    bullet("Tên file bỏ đuôi .tflite; hai file tomato_… nằm ngay trong " + TEN_MH + "/, các file còn lại nằm trong ung_vien_thiet_bi_bien/. Cột ms là độ trễ trên CPU máy tính với 1 luồng, chỉ dùng để xếp hạng; số trên điện thoại sẽ lớn hơn nhiều.")
    bullet(f"Accuracy trong bảng đo trên tập kiểm tra chia theo ảnh nên hơi lạc quan. Khi chia theo nhóm quả, mô hình chính đạt khoảng {pct(C['K']['test_float32_tb'], 0)}–{pct(C['G']['test_float32_tb'], 0)} (float32). Với ảnh từ nguồn khác có thể thấp hơn nữa.")
    bullet("Bản _sua và bản float32 cùng tên không dùng chung lớp đầu ra. Đừng lấy trọng số của bản này ghép với bản kia.")

    h("3. Quy ước đầu vào và đầu ra")
    if AI == "SV4": para("Công cụ chay_thu.py đã làm sẵn mọi bước dưới đây. Bạn chỉ cần đọc mục này nếu tự viết mã để chạy mô hình.")
    else:
        para("Mô hình nào cũng cần ảnh được chuẩn bị đúng như mục này. Khác nhau là ai làm việc đó:")
        bullet("chay_thu.py tự chuẩn bị ảnh, bạn không phải làm gì.", "Chạy trên máy tính (bước 1):")
        bullet("trang web của Edge Impulse tự chuẩn bị ảnh từ camera.", "Quét mã QR (bước 2):")
        bullet("công cụ không dùng ảnh thật, nên không có gì để chuẩn bị.", "Đo bằng benchmark (bước 3):")
        bullet("ứng dụng phải tự chuẩn bị ảnh, cho cả ảnh mẫu lẫn ảnh từ camera. Đây là chỗ bạn cần mục này. Đoạn mã mẫu ở 5.4 đã viết theo đúng quy ước dưới đây; đọc mục này để hiểu nó làm gì và biết tìm lỗi ở đâu khi kết quả sai.", "Ứng dụng Android (bước 4 và 5):")
    para(f"Tóm tắt: đưa vào một ảnh RGB vuông, giá trị 0–255, đúng cạnh của mô hình; nhận về 3 số ứng với Ripe, Rotten, Unripe. Chỗ duy nhất khác nhau giữa mô hình float32 và int8 là kiểu số, xem Bảng {3 + d}.")
    h("3.1. Chuẩn bị ảnh (giống nhau cho mọi mô hình)", 2)
    step("dùng ảnh RGB, không phải BGR. Ảnh có kênh alpha thì bỏ kênh alpha.", "Màu:")
    step("ảnh không vuông thì cắt một hình vuông ở giữa.", "Cắt:")
    step(f"co về đúng cạnh mô hình cần (96, 128 hoặc 160, xem cột “Ảnh vào” ở Bảng {2 + d}) bằng kiểu bilinear.", "Co:")
    step("giữ nguyên giá trị điểm ảnh 0–255. Không chia cho 255, không trừ trung bình, vì phần chuẩn hoá đã nằm trong mô hình.", "Giá trị:")
    h("3.2. Kiểu số đưa vào và nhận ra", 2)
    bang_("Khác nhau giữa mô hình float32 và mô hình int8", ["", "Mô hình float32", "Mô hình int8 (kể cả bản _sua)"], [
        ["Đưa vào", "Số thực, giữ nguyên 0–255", "Số nguyên int8 = điểm ảnh − 128 (khoảng −128…127)"],
        ["Ví dụ điểm ảnh 200", "200.0", "72"],
        ["Nhận ra", "3 số thực, là xác suất, tổng bằng 1", "3 số nguyên int8"],
        ["Đổi ra xác suất", "Không cần đổi", "(giá trị + 128) / 256"],
        ["Ví dụ đầu ra", "0,00 · 0,88 · 0,12", "−128 · 97 · −98, đổi ra 0,00 · 0,88 · 0,12"],
    ], [3.4, 5.0, 7.6], size=10.5)
    h("3.3. Đọc kết quả", 2)
    bullet("3 số theo đúng thứ tự Ripe, Rotten, Unripe (giống labels.txt). Số lớn nhất là lớp mô hình chọn. Ở ví dụ trên, số thứ hai lớn nhất nên kết quả là Rotten.")
    bullet("Nếu chỉ cần nhãn thì lấy vị trí của số lớn nhất, không cần đổi ra xác suất.")
    bullet("Mô hình không có lớp “không phải cà chua”: đưa vật gì vào nó cũng chọn một trong ba lớp. Nếu ứng dụng cần, có thể không hiện nhãn khi xác suất lớn nhất dưới một ngưỡng, ví dụ 0,6.")
    h("3.4. Làm sai thì thấy gì", 2)
    bang_("Lỗi thường gặp và dấu hiệu", ["Làm sai", "Dấu hiệu"], [
        ["Chia ảnh cho 255", "Mô hình gần như luôn đoán một lớp"],
        ["Đưa 0–255 vào mô hình int8 mà không trừ 128", "Kết quả sai nhiều, ảnh sáng bị bão hoà"],
        ["Dùng BGR thay RGB", "Ripe và Unripe bị đoán lẫn lộn"],
        ["Sai thứ tự nhãn", "Accuracy rất thấp nhưng ổn định"],
        ["Co ảnh kiểu nearest", "Accuracy int8 giảm khoảng 3–5 điểm"],
        ["Dùng sai cạnh ảnh", "Lỗi kích thước tensor khi chạy"],
    ], [7.5, 8.5])

    h("4. Chạy thử trên máy tính")
    step("Cài Python 3.9 trở lên, rồi cài thư viện:")
    code("pip install tensorflow pillow numpy")
    step("Lấy repo về (hoặc cập nhật), vào thư mục mô hình:")
    code(f"git pull\ncd HaMi_SV2/{TEN_MH}")
    step("Đoán thử một ảnh mẫu. Kết quả phải là Rotten:")
    code("python chay_thu.py --mo_hinh tomato_mobilenetv2_int8.tflite --anh anh_mau/Rotten_1." + ("png" if V2 else "jpg"))
    step(f"Chấm mô hình chính trên tập kiểm tra của nhóm. Kết quả phải là {pct(c5['test_accuracy'], 2)} trên {len(anh)} ảnh. Nếu ra số khác, môi trường của bạn có vấn đề, báo SV2:")
    code(f"python chay_thu.py --mo_hinh tomato_mobilenetv2_int8.tflite --thu_muc ../../{TEN_DS}/test")
    step("Chấm tất cả mô hình trên cùng một bộ ảnh và ghi ra file:")
    code(f"python chay_thu.py --tat_ca --thu_muc ../../{TEN_DS}/test --ghi ket_qua.csv")
    para("Lệnh cuối ghi hai file: ket_qua.csv (mỗi mô hình một dòng) và ket_qua_anh_sai.csv (danh sách ảnh bị đoán sai của từng mô hình).")

    if AI == "SV3":
        h("5. Đo trên điện thoại")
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
        code('adb push tomato_mobilenetv2_int8.tflite /data/local/tmp/\nadb push android_aarch64_benchmark_model /data/local/tmp/benchmark_model\nadb shell chmod +x /data/local/tmp/benchmark_model\nadb shell /data/local/tmp/benchmark_model \\\n    --graph=/data/local/tmp/tomato_mobilenetv2_int8.tflite \\\n    --num_threads=1 --warmup_runs=10 --num_runs=50')
        para("Công cụ in thời gian suy luận trung bình (micro giây) và mức bộ nhớ. Chạy lại với --num_threads=4. Công cụ này dùng dữ liệu ngẫu nhiên nên chỉ đo tốc độ, không kiểm tra được kết quả đúng sai. SV2 chưa chạy được công cụ này vì không có điện thoại Android nối máy; tên file tải về có thể khác tuỳ phiên bản.")
        h("5.4. Cách B: đo trong ứng dụng Android", 2)
        para("Đoạn mã Kotlin dưới đây dùng thư viện org.tensorflow:tensorflow-lite. Mã viết theo đúng quy ước ở mục 3 nhưng SV2 chưa biên dịch và chạy thử trên điện thoại, SV3 cần kiểm tra bằng 12 ảnh mẫu.")
        code('// build.gradle:  implementation "org.tensorflow:tensorflow-lite:2.16.1"\nval opt = Interpreter.Options().apply { setNumThreads(1) }\nval tflite = Interpreter(loadModelFile("tomato_mobilenetv2_int8.tflite"), opt)\nval size = tflite.getInputTensor(0).shape()[1]   // 96, 128 hoac 160\nval laInt8 = tflite.getInputTensor(0).dataType() == DataType.INT8\n\nfun tienXuLy(bmp: Bitmap): ByteBuffer {\n    // cat vuong o giua, roi co anh kieu bilinear (true)\n    val c = minOf(bmp.width, bmp.height)\n    val vuong = Bitmap.createBitmap(bmp, (bmp.width - c) / 2, (bmp.height - c) / 2, c, c)\n    val b = Bitmap.createScaledBitmap(vuong, size, size, true)\n    val px = IntArray(size * size)\n    b.getPixels(px, 0, size, 0, 0, size, size)\n    val soByte = size * size * 3 * (if (laInt8) 1 else 4)\n    val buf = ByteBuffer.allocateDirect(soByte)\n    buf.order(ByteOrder.nativeOrder())\n    for (p in px) {\n        val r = (p shr 16) and 0xFF\n        val g = (p shr 8) and 0xFF\n        val bl = p and 0xFF\n        if (laInt8) {\n            buf.put((r - 128).toByte())\n            buf.put((g - 128).toByte())\n            buf.put((bl - 128).toByte())\n        } else {\n            buf.putFloat(r.toFloat())\n            buf.putFloat(g.toFloat())\n            buf.putFloat(bl.toFloat())\n        }\n    }\n    buf.rewind(); return buf\n}\n\n// tra ve 0 = Ripe, 1 = Rotten, 2 = Unripe\nfun doan(bmp: Bitmap): Int {\n    val vao = tienXuLy(bmp)\n    return if (laInt8) {\n        val ra = Array(1) { ByteArray(3) }\n        tflite.run(vao, ra)\n        ra[0].indices.maxByOrNull { ra[0][it] }!!\n    } else {\n        val ra = Array(1) { FloatArray(3) }\n        tflite.run(vao, ra)\n        ra[0].indices.maxByOrNull { ra[0][it] }!!\n    }\n}\n\n// do do tre: 10 luot lam nong, 50 luot do, lay trung vi\n// (voi mo hinh float32 thi doi ByteArray thanh FloatArray)\nval vao = tienXuLy(anhBatKy)\nval ra = Array(1) { ByteArray(3) }\nrepeat(10) { vao.rewind(); tflite.run(vao, ra) }\nval ms = (1..50).map {\n    vao.rewind()\n    val t = SystemClock.elapsedRealtimeNanos()\n    tflite.run(vao, ra)\n    (SystemClock.elapsedRealtimeNanos() - t) / 1e6\n}.sorted()\nLog.d("DoTre", "trung vi ${ms[25]} ms, p90 ${ms[45]} ms")')
        para("RAM: đọc Debug.getNativeHeapAllocatedSize() trước khi tạo Interpreter và sau khi chạy vài lượt, lấy hiệu; hoặc xem trong Android Studio Profiler.")
        h("5.5. Cách C: thử nhanh bằng camera qua Edge Impulse (không cần cài gì)", 2)
        if V2: para("Lưu ý cho bản v2: các mô hình trên Edge Impulse là mô hình CŨ (huấn luyện trên bộ dữ liệu trước khi bổ sung). Mô hình v2 chưa được đưa lên. Cách C vì vậy chỉ để xem mô hình cũ chạy bằng camera; muốn thử mô hình v2 bằng camera thì dùng ứng dụng Android ở Cách B.", bold=True)
        para("SV2 đã đưa các mô hình lên Edge Impulse. Cách này cho chạy mô hình bằng camera điện thoại ngay trong trình duyệt, dùng để thử nhanh và làm bản demo dự phòng. Nó không thay cho Cách A và B: không báo RAM, và độ trễ là của trình duyệt chứ không phải của ứng dụng Android.")
        bang_("Hai project trên Edge Impulse", ["Project", "Có gì", "Dùng khi nào"], [
            ["Tomato-Nhom09-int8-sua", "Ba impulse, mỗi impulse là một bản int8 đã sửa lớp đầu ra: 96×96, 128×128, 160×160 (đúng các file _int8_sua trong Bảng " + str(2 + d) + ")", "Thử camera với mô hình bạn định chọn"],
            ["Tomato-Nhom09-CE340", "Năm impulse do Edge Impulse huấn luyện: impulse đầu là cấu hình chính 160×160; bốn impulse còn lại là 96×96, 128×128 và hai cấu hình alpha 0,50", "So sánh, hoặc khi cần mô hình do chính Edge Impulse tạo"],
        ], [4.0, 7.5, 4.5])
        step("Xin SV2 mã QR của mô hình muốn thử (mỗi mô hình một mã). Không cần tài khoản Edge Impulse.")
        step("Mở camera điện thoại, quét mã, mở đường link hiện ra bằng trình duyệt.")
        step("Chờ trang tải mô hình, cho phép dùng camera, rồi đưa camera vào quả cà chua. Trang hiện nhãn, độ tin cậy và thời gian mỗi lần đoán.")
        step("Muốn thử mô hình khác thì quét mã của mô hình đó.")
        bullet("Trang đoán liên tục theo từng khung hình, không có nút chụp rồi dừng. Muốn giữ kết quả thì chụp màn hình.")
        bullet("Mô hình chỉ biết ba lớp nên đưa vật gì vào nó cũng trả về một trong ba nhãn, kể cả khi không có cà chua. Đây là giới hạn của mô hình, không phải lỗi của trang.")
        bullet("Mã QR chứa khoá của project. Không đưa mã vào báo cáo, slide hay nhóm chat chung.")
        bullet("Nếu SV3 muốn tự đổi mô hình và xem số liệu trên Edge Impulse thì tạo tài khoản miễn phí, gửi tên tài khoản cho SV2 để được thêm vào project. Khi đó chỉ xem và chạy thử: không bấm Retrain model, Save impulse, Delete, không tải thêm dữ liệu lên, vì sẽ ghi đè kết quả SV2 đã báo cáo.")
        bullet("Mỗi lần chỉ chạy được một mô hình và cần mạng để tải trang lần đầu.")
        bullet("SV2 đã kiểm tra trên trang web rằng Edge Impulse chạy đúng ba file đã sửa (chấm 973 ảnh kiểm tra, kết quả sát với máy tính), và đã quét thử một mã trên một điện thoại: trang chạy được mà không cần đăng nhập. Nếu trang không chạy trên máy bạn, chụp màn hình gửi SV2.")
        bullet("Ảnh từ camera khác ảnh trong bộ dữ liệu (nền, ánh sáng, khoảng cách). Nên thử với quả thật trên nền sáng, một quả một lần, quả chiếm phần lớn khung hình, giống cách chụp trong bộ dữ liệu; rồi thử thêm nền khác để biết giới hạn.")
        h("5.6. Kiểm tra kết quả đúng trước khi tin số đo", 2)
        para(f"Cho ứng dụng đoán 12 ảnh trong anh_mau/ với từng mô hình ưu tiên 1, so cột du_doan trong dap_an.csv. " + ("Ảnh mẫu của gói v2 đã được cắt vuông sẵn. " if V2 else "") + "Phải khớp 12/12 hoặc 11/12 (co ảnh trên Android và trên máy tính khác nhau một chút). Nếu khớp ít hơn, xem Bảng {4 + d} (làm sai thì thấy gì).")
        h("5.7. Gửi lại", 2)
        bullet("File phieu_do_SV3.csv đã điền (mỗi mô hình hai dòng: 1 luồng và 4 luồng).")
        bullet("Nếu đã thử Cách C: vài ảnh chụp màn hình điện thoại khi nhận dạng quả thật, ghi kèm mô hình nào và nền gì.")
        bullet(f"Mô hình bạn chọn cho ứng dụng và lý do. Gợi ý: bản 96×96 đã sửa ({pct(n96['test_accuracy'])}) cần ít phép tính hơn mô hình chính khoảng {so(c5['mac_trieu'] / n96['mac_trieu'])} lần; nếu trên điện thoại nó nhanh hơn rõ thì đáng chọn.")

    else:
        h("5. Chấm mô hình trên một bộ dữ liệu cà chua khác")
        h("5.1. Vì sao cần", 2)
        dn = N["doi_nen"]["ket_qua"]
        para(f"Tập kiểm tra hiện tại cùng nguồn với tập huấn luyện, nên điểm trên đó chưa nói được mô hình chạy thế nào với ảnh lạ. SV2 đã thấy mô hình có dùng nền ảnh để đoán: đổi nền sáng thành nền đỏ làm accuracy trên {N['doi_nen']['so_anh']} ảnh thử giảm từ {pct(dn['goc (trang)']['accuracy'])} xuống {pct(dn['do']['accuracy'])}. Chấm trên một bộ dữ liệu cà chua do người khác thu thập cho biết mô hình còn đúng bao nhiêu khi quả, nền và máy ảnh đều khác.")
        h("5.2. Chọn bộ dữ liệu", 2)
        step("Là một bộ ảnh cà chua công khai khác với bộ nhóm đang dùng (" + ("Tomato v4 trên Roboflow và các nguồn SV1 bổ sung ở bản v2" if V2 else "Tomato v4 trên Roboflow") + "). Nhóm đã đề xuất ở báo cáo tuần 5: Tomato Fruits Dataset trên Mendeley Data, 2.400 ảnh từ 600 quả, nhãn Ripe, Unripe, Reject. Nếu bộ đó không dùng được thì tìm bộ khác trên Kaggle, Mendeley Data, Roboflow Universe.")
        step("Không phải bản sao của bộ nhóm đang dùng. Nhiều bộ trên mạng là ảnh cũ được đăng lại dưới tên khác: đọc phần mô tả nguồn và mở vài chục ảnh so với " + TEN_DS + "/. Nếu thấy ảnh giống hệt thì chọn bộ khác.")
        step("Có ảnh của cả ba trạng thái chín, hỏng, xanh. Nếu bộ chỉ có hai trạng thái thì vẫn dùng được, nhưng phải ghi rõ lớp nào thiếu; có thể lấy thêm một bộ thứ hai cho lớp thiếu và ghi riêng nguồn.")
        step("Mỗi ảnh là một quả (bộ dữ liệu phân loại). Nếu bộ thuộc loại phát hiện vật thể, tức một ảnh có nhiều quả kèm khung, thì phải cắt từng quả theo khung trước khi chấm; báo SV2 nếu cần công cụ cắt.")
        step("Ít nhất 50 ảnh mỗi lớp. Nếu bộ lớn thì dùng hết, hoặc lấy ngẫu nhiên một phần. Không chọn ảnh bằng tay.")
        step("Ghi lại: tên bộ, đường dẫn, tác giả, giấy phép, ngày tải, số ảnh mỗi lớp. Báo cáo cần các thông tin này.")
        h("5.3. Đổi nhãn về ba lớp của nhóm", 2)
        para(f"Bộ dữ liệu khác thường đặt tên lớp khác. Đổi về ba lớp của nhóm theo Bảng {5 + d}. Trường hợp không có trong bảng thì mở ảnh xem rồi quyết định, và ghi lại cách đổi. Nếu bộ dữ liệu có nhiều ảnh của cùng một quả, ghi thêm số quả của mỗi lớp.")
        bang_("Đổi nhãn của bộ dữ liệu khác về ba lớp của nhóm", ["Nhãn trong bộ dữ liệu khác", "Xếp vào"], [
            ["ripe, red, mature, fully ripe", "Ripe"],
            ["unripe, green, immature", "Unripe"],
            ["rotten, spoiled, damaged, old, bad", "Rotten (xem ảnh trước: quả chỉ trầy nhẹ thì không tính là hỏng)"],
            ["reject", "Xem từng ảnh: quả thối, mốc, dập nát thì vào Rotten; quả chỉ bị loại vì nhỏ, méo, trầy nhẹ thì để vào kho_phan_biet"],
            ["half-ripe, turning, breaker, pink, orange", "Không thuộc ba lớp. Để riêng trong thư mục kho_phan_biet, không chấm"],
            ["Ảnh lá, cây, bệnh trên lá, loại quả khác", "Bỏ"],
        ], [7.5, 8.5])
        para("Mô hình chỉ biết ba lớp, nên quả đang chuyển màu không có đáp án đúng. Đưa các ảnh đó vào ba lớp sẽ làm điểm thấp đi vì lý do không liên quan đến mô hình.")
        h("5.4. Xếp thư mục", 2)
        code("bo_du_lieu_khac/\n    Ripe/\n    Rotten/\n    Unripe/\nkho_phan_biet/          <- de ngoai, khong cham")
        para("Tên ba thư mục con phải viết đúng như trên, kể cả chữ hoa. Lớp nào không có ảnh thì để thư mục trống. Ảnh dạng jpg hoặc png, kích thước bất kỳ; công cụ tự co ảnh về cạnh mô hình cần. " + ("Ảnh không vuông sẽ bị cắt vuông ở giữa, nên nếu quả nằm lệch khỏi giữa ảnh thì cắt vuông quanh quả trước." if V2 else "Ảnh không vuông sẽ bị co méo, nên nếu ảnh dài hẳn một chiều thì cắt vuông quanh quả trước."))
        para("Nếu bộ dữ liệu có nhiều kiểu nền rõ rệt (nền trắng trong phòng, ảnh ngoài vườn), nên chia thêm bản sao theo nền thành nen_sang/ và nen_tu_nhien/, mỗi thư mục cũng có ba thư mục con, rồi chấm riêng. Phần này không bắt buộc.")
        h("5.5. Chấm", 2)
        code(f"cd HaMi_SV2/{TEN_MH}\npython chay_thu.py --tat_ca --thu_muc DUONG_DAN/bo_du_lieu_khac --ghi sv4.csv")
        para("Lệnh chấm tất cả mô hình và ghi hai file: sv4.csv (mỗi mô hình một dòng, có accuracy và recall từng lớp) và sv4_anh_sai.csv (ảnh bị đoán sai của từng mô hình). Nếu chỉ muốn chấm mô hình chính thì thay --tat_ca bằng --mo_hinh tomato_mobilenetv2_int8.tflite.")
        h("5.6. Đọc kết quả và gửi lại", 2)
        bullet("Cột accuracy và ba cột recall là số cần báo cáo, kèm số ảnh mỗi lớp. Với ít ảnh, mỗi ảnh sai làm đổi 1–2 điểm phần trăm.")
        bullet("Mở sv4_anh_sai.csv để xem mô hình sai ở ảnh nào; chọn vài ảnh tiêu biểu đưa vào báo cáo.")
        bullet("Gửi lại cho SV2: hai file csv, thông tin bộ dữ liệu ở bước 6 mục 5.2, cách đổi nhãn đã dùng và số ảnh bị để vào kho_phan_biet.")
        bullet("Bộ dữ liệu này chỉ dùng để chấm. Không đưa ảnh của nó vào huấn luyện hay dùng nó để chỉnh mô hình, vì khi đó nó không còn độc lập.")
        bullet(f"Nếu accuracy thấp hơn nhiều so với Bảng {2 + d} thì đó là kết quả thật, cứ báo đúng như vậy. Đừng lọc lại ảnh cho đẹp số.")
        h("5.7. Về Edge Impulse", 2)
        para("SV2 có hai project trên Edge Impulse (Tomato-Nhom09-CE340 và Tomato-Nhom09-int8-sua) chứa các mô hình và 973 ảnh kiểm tra của nhóm" + (" (bản cũ; mô hình v2 chưa đưa lên)" if V2 else "") + ". Phần của SV4 không cần đến chúng: lệnh ở mục 5.5 chấm đúng các file mô hình đó trên máy tính. "
             "Không tải bộ dữ liệu khác vào hai project này, vì mục Testing ở đó đang giữ kết quả đã báo cáo. Nếu nhóm muốn có thêm con số do Edge Impulse chấm trên bộ dữ liệu khác, báo SV2 để tạo một project riêng.")
    h("6. Liên hệ khi gặp lỗi")
    bullet("Chạy bước 4 mục 4 không ra đúng con số: gửi SV2 toàn bộ dòng lệnh và phần chữ in ra.")
    if AI == "SV3": bullet("Ứng dụng trên điện thoại không khớp ảnh mẫu: gửi kèm đoạn mã tiền xử lý ảnh.")
    else: bullet("Không chắc một nhãn của bộ dữ liệu khác nên xếp vào lớp nào: gửi SV2 tên nhãn và vài ảnh ví dụ.")
    out = os.path.join(HERE, f"Nhom09_SV2_HaMi_Huong_dan_cho_{AI}{DUOI_V2}.docx"); doc.save(out); print(out)

for AI in ("SV3", "SV4"): viet(AI)
cu = os.path.join(HERE, "Nhom09_SV2_HaMi_Huong_dan_cho_SV3_SV4.docx")
if os.path.exists(cu): os.remove(cu)
