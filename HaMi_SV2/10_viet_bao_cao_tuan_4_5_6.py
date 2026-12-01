"""CE340 - Nhom 09: tao 3 file bao cao tuan 4, 5, 6 (moi tuan 1 file) theo mau bao cao tuan 3 (giu nguyen dinh dang, danh so).
Tien do thuc te: xong viec cua tuan 4 va khoang mot nua viec cua tuan 5 trong de cuong.
Phan cua SV1, SV2 lay tu so lieu that; phan cua SV3, SV4 la noi dung de xuat, to vang de cac ban xac nhan.
Chay: ~/.venvs/ce340/bin/python 10_viet_bao_cao_tuan_4_5_6.py"""
import os, json, csv, copy, glob
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_COLOR_INDEX, WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, ".."); KQ = os.path.join(HERE, "ket_qua")
MAU = [f for f in glob.glob(os.path.join(P, "*.docx")) if "tu" in os.path.basename(f) and "_3_" in os.path.basename(f)][0]
clean = json.load(open(os.path.join(KQ, "du_lieu", "thong_ke.json")))
best = json.load(open(os.path.join(HERE, "mo_hinh", "cau_hinh_duoc_chon.json")))
rows = {r["cau_hinh"]: r for r in csv.DictReader(open(os.path.join(KQ, "huan_luyen", "tong_hop.csv")))}
CC = json.load(open(os.path.join(KQ, "huan_luyen", "cach_chon.json")))
EI = json.load(open(os.path.join(KQ, "edge_impulse", "ket_qua_edge_impulse.json")))
RS = json.load(open(os.path.join(KQ, "edge_impulse", "thu_kieu_co_anh.json")))
HT = json.load(open(os.path.join(KQ, "danh_gia_sv1", "huan_luyen_thu.json")))
TB = os.path.join(KQ, "thiet_bi_bien", "tong_hop.json"); TB = json.load(open(TB)) if os.path.exists(TB) else None
f32, i8 = best["float32"], best["int8"]; CL = ["Ripe", "Rotten", "Unripe"]
pct = lambda x, d=1: f"{100 * float(x):.{d}f}".replace(".", ",") + "%"
num = lambda x, d=0: f"{float(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

class Chen:
    def __init__(self, sau): self.cur = sau._p
    def p(self, kieu, text, lead=None, vang=False):
        e = copy.deepcopy(M[kieu]); rs = e.findall(qn("w:r")); rpr = copy.deepcopy(rs[-1].find(qn("w:rPr"))) if rs else None
        for r in rs: e.remove(r)
        self.cur.addnext(e); self.cur = e
        from docx.text.paragraph import Paragraph
        para = Paragraph(e, doc._body)
        for t, b in ([(lead + " ", True)] if lead else []) + [(text, False)]:
            r = para.add_run(t); r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True if b else None
            r._r.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Times New Roman")
            if vang: r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        return para
    def bang(self, header, data, widths):
        t = copy.deepcopy(bang_tv._tbl); self.cur.addnext(t); self.cur = t
        from docx.table import Table
        tb = Table(t, doc._body)
        while len(tb.rows) > 1 + len(data): tb._tbl.remove(tb.rows[-1]._tr)
        while len(tb.rows) < 1 + len(data): tb._tbl.append(copy.deepcopy(tb.rows[-1]._tr))
        for ri, row in enumerate([header] + data):
            for ci, c in enumerate(tb.rows[ri].cells):
                for extra in c.paragraphs[1:]: extra._p.getparent().remove(extra._p)
                q = c.paragraphs[0]
                for r in q.runs[1:]: r._r.getparent().remove(r._r)
                for h in q._p.findall(qn("w:hyperlink")): q._p.remove(h)
                r = q.runs[0] if q.runs else q.add_run()
                r.text = str(row[ci]); r.bold = ri == 0; r.font.size = Pt(12); r.font.name = "Times New Roman"
                q.alignment = WD_ALIGN_PARAGRAPH.CENTER if (ri == 0 or ci) else WD_ALIGN_PARAGRAPH.LEFT
                c.width = Cm(widths[ci])
        for g, w in zip(t.find(qn("w:tblGrid")).findall(qn("w:gridCol")), widths):
            g.set(qn("w:w"), str(int(w * 567)))
        tw = t.find(qn("w:tblPr")).find(qn("w:tblW"))
        if tw is not None: tw.set(qn("w:w"), str(int(sum(widths) * 567))); tw.set(qn("w:type"), "dxa")
        e = copy.deepcopy(M["l0"])                                    # dong trong sau bang
        for r in e.findall(qn("w:r")): e.remove(r)
        ppr = e.find(qn("w:pPr")); n = ppr.find(qn("w:numPr"))
        if n is not None: ppr.remove(n)
        self.cur.addnext(e); self.cur = e


def mo(tuan):
    global doc, M, bang_tv, heads
    doc = Document(MAU); ps = doc.paragraphs
    M = dict(h=ps[3], viec=ps[4], pc=ps[11], l0=ps[17], l1=ps[19], l2=ps[25], tiep=ps[68])
    M = {k: copy.deepcopy(v._p) for k, v in M.items()}
    heads = [ps[3], ps[10], ps[16], ps[67]]; bang_tv = doc.tables[0]
    for p in ps[4:]:
        if p not in heads: p._p.getparent().remove(p._p)
    ps[0].runs[0].text = f"BÁO CÁO TUẦN {tuan} ĐỒ ÁN"
    for r in ps[0].runs[1:]: r.text = ""

def luu(tuan):
    out = os.path.join(P, f"Nhom09_Báo_cáo_tuần_{tuan}_điền_sẵn.docx"); doc.save(out); print("Da luu:", out)

def khung(viec, phan_cong, du_kien):
    c = Chen(heads[0])
    for v in viec: c.p("viec", v)
    c = Chen(heads[1])
    for v in phan_cong: c.p("pc", v)
    c = Chen(heads[3])
    for lead, v in du_kien: c.p("tiep", v, lead)
    return Chen(heads[2])

V = dict(vang=True)
ld = clean["ly_do_loai"]; ts = {k: sum(clean["sach"][sp][k] for sp in clean["sach"]) for k in CL}
_c14 = [rows[k] for k in ("C1", "C2", "C3", "C4")]; _rs = [v for k, v in RS.items() if k != "ghi_chu"]
cf, ci = f32["test"]["confusion_matrix"], i8["test"]["confusion_matrix"]
GHI_SV3 = "[Phần tô vàng là nội dung đề xuất, SV3 xác nhận hoặc sửa theo việc đã làm.]"
GHI_SV4 = "[Phần tô vàng là nội dung đề xuất, SV4 xác nhận hoặc sửa theo việc đã làm.]"

# ======================= TUAN 4 =======================
mo(4)
c = khung(
    ["Kiểm tra bộ Tomato v4 đã tải về, tìm ảnh lỗi, ảnh trùng và gần trùng; chọn cách làm sạch.",
     "Chạy thử quy trình trên Edge Impulse để hiểu cách làm.",
     "Thử chạy một mô hình mẫu trên điện thoại; tìm hiểu cách đo kích thước, RAM, độ trễ.",
     "Tìm bộ dữ liệu độc lập và chuẩn bị quy trình đánh giá."],
    ["SV1: kiểm tra bộ Tomato v4, làm sạch, quy nhãn về 3 lớp, chia tập huấn luyện, kiểm định, kiểm tra.",
     "SV2: chạy thử quy trình trên Edge Impulse.",
     "SV3: thử chạy một mô hình mẫu trên điện thoại, chốt phương án và cách đo kích thước, RAM, độ trễ.",
     "SV4: chuẩn bị bộ dữ liệu độc lập và quy trình đánh giá."],
    [("SV1:", "hoàn tất làm sạch bộ dữ liệu, chia tập huấn luyện, kiểm định, kiểm tra, thống kê số ảnh theo lớp."),
     ("SV2:", "kiểm tra lại bộ dữ liệu đã làm sạch, tải lên Edge Impulse, chuẩn bị các cấu hình huấn luyện."),
     ("SV3:", "chốt phương án chạy trên điện thoại và cách đo kích thước, RAM, độ trễ."),
     ("SV4:", "chốt bộ dữ liệu độc lập và quy trình đánh giá.")])
c.p("l0", "Tiến độ so với đề cương: các việc của tuần 4 đã bắt đầu nhưng chưa xong trong tuần; phần còn lại chuyển sang tuần 5.")
c.p("l0", "SV1: kiểm tra bộ Tomato v4")
c.p("l1", f"bản xuất dạng thư mục có {num(clean['tong_goc'])} ảnh 224×224 với 3 nhãn Ripe, Rotten, Unripe, mỗi lớp 2.500 ảnh. Bản này không có nhãn Unlabeled nên không cần quy nhãn. Không có ảnh hỏng file.", "Bộ gốc:")
c.p("l1", "bộ gốc có nhiều ảnh trùng và gần trùng (cùng một ảnh nguồn được nhân bản, hoặc cùng một quả chụp liên tiếp), nằm rải ở cả ba tập train, valid, test có sẵn. Nếu giữ cách chia gốc, tập kiểm tra chứa ảnh gần giống ảnh đã học và kết quả sẽ cao hơn thực tế.", "Vấn đề phát hiện:")
c.p("l1", f"tìm ảnh trùng hoàn toàn bằng mã băm của file; tìm ảnh gần trùng bằng perceptual hash (khác không quá {clean['nguong']['phash']} bit) kết hợp SSIM (từ {str(clean['nguong']['ssim']).replace('.', ',')} trở lên), so ở {clean['so_huong_so_sanh']} hướng xoay và lật; sau đó chia lại tập.", "Cách làm sạch đã chọn:")
c.p("l0", "SV2: chạy thử quy trình trên Edge Impulse")
c.p("l1", "tạo project Tomato-Nhom09-CE340 (Images, Classify a single object); tải ảnh theo từng nhãn vào hai nhóm Training và Testing; dựng impulse gồm Image data → khối Image (RGB) → khối Transfer Learning (Images); chạy Generate features, Save & train, Model testing và Deployment.", "Các bước đã chạy:")
c.p("l1", "Edge Impulse chỉ có hai nhóm Training và Testing, tập kiểm định do nền tảng tự tách 20% từ Training. Khối Transfer Learning cho chọn MobileNetV2 theo kích thước ảnh (96, 160) và hệ số alpha (0,35 trở lên), có sẵn hai phiên bản Unoptimized (float32) và Quantized (int8), kèm ước tính RAM, flash, độ trễ cho vi điều khiển.", "Điều rút ra:")
c.p("l1", "mỗi lần huấn luyện trên Edge Impulse mất nhiều phút và bị giới hạn thời gian. Nhóm sẽ thử nhiều cấu hình trên máy tính bằng TensorFlow với cấu trúc giống khối Transfer Learning, rồi chạy lại cấu hình tốt nhất trên Edge Impulse.", "Hướng làm cho tuần sau:")
c.p("l0", "SV3: thử chạy mô hình mẫu trên điện thoại")
c.p("l1", GHI_SV3, **V)
c.p("l1", "mở mô hình mẫu bằng Edge Impulse mobile client (mã QR trên trình duyệt điện thoại) để xem cách nhận ảnh từ camera và hiển thị nhãn.", "Việc đề xuất ghi:", **V)
c.p("l0", "SV4: bộ dữ liệu độc lập và quy trình đánh giá")
c.p("l1", GHI_SV4, **V)
c.p("l1", "xem lại hai bộ đã khảo sát ở tuần 3 (Tomato Fruits Dataset trên Mendeley Data, Tomatoes Dataset trên Kaggle) để chọn bộ dữ liệu độc lập; liệt kê các chỉ số cần tính.", "Việc đề xuất ghi:", **V)
luu(4)

# ======================= TUAN 5 =======================
mo(5)
c = khung(
    ["Hoàn tất làm sạch bộ Tomato v4 và chia tập huấn luyện, kiểm định, kiểm tra.",
     "Kiểm tra lại bộ dữ liệu đã làm sạch, tải lên Edge Impulse, chuẩn bị huấn luyện.",
     "Chốt phương án chạy mô hình trên điện thoại và cách đo kích thước, RAM, độ trễ.",
     "Chốt bộ dữ liệu độc lập và quy trình đánh giá."],
    ["SV1: hoàn tất làm sạch, chia tập, thống kê số ảnh theo lớp.",
     "SV2: kiểm tra lại bộ dữ liệu, tải lên Edge Impulse, dựng quy trình huấn luyện trên máy tính.",
     "SV3: chốt phương án chạy trên điện thoại và cách đo.",
     "SV4: chốt bộ dữ liệu độc lập và quy trình đánh giá."],
    [("SV1:", "hỗ trợ bổ sung hoặc cân bằng dữ liệu khi cần."),
     ("SV2:", "huấn luyện MobileNetV2 trên bộ dữ liệu đã làm sạch, điều chỉnh tham số, xuất hai phiên bản float32 và int8."),
     ("SV3:", "đưa hai phiên bản lên điện thoại, đo kích thước, RAM, độ trễ."),
     ("SV4:", "chạy đánh giá sơ bộ trên tập kiểm tra.")])
c.p("l0", "Tiến độ so với đề cương: tuần này nhóm hoàn thành các việc của tuần 4 trong bảng tiến độ, tức chậm khoảng một tuần. Việc của tuần 5 (huấn luyện và chạy thử trên điện thoại) chuyển sang tuần 6.")
c.p("l0", "SV1: làm sạch bộ Tomato v4 và chia tập")
c.p("l1", f"bỏ {ld.get('exact_duplicate', 0)} ảnh trùng hoàn toàn và {ld.get('near_or_source_duplicate', 0)} ảnh gần trùng hoặc cùng ảnh nguồn. Không ảnh nào bị đổi nhãn.", "Làm sạch:")
c.p("l1", f"còn {num(clean['tong_sach'])} trên {num(clean['tong_goc'])} ảnh, chia 70/15/15 với seed 42. Mỗi ảnh có một dòng trong manifest.csv ghi giữ hay loại, lý do và mã SHA-256.", "Kết quả:")
c.bang(["Tập", "Ripe", "Rotten", "Unripe", "Tổng"],
       [[n] + [clean["sach"][sp][k] for k in CL] + [sum(clean["sach"][sp].values())] for sp, n in (("train", "Huấn luyện"), ("val", "Kiểm định"), ("test", "Kiểm tra"))] +
       [["Tổng"] + [ts[k] for k in CL] + [sum(ts.values())]], [3.6, 2.8, 2.8, 2.8, 2.8])
c.p("l1", f"lớp Unripe bị loại {clean['loai_theo_lop']['Unripe']} ảnh (nhiều chuỗi ảnh gần giống nhau) nên ít hơn hai lớp còn lại. Nhóm không cắt bớt hai lớp kia mà sẽ dùng trọng số lớp khi huấn luyện.", "Lệch lớp:")
c.p("l0", "SV2: kiểm tra lại dữ liệu và chuẩn bị huấn luyện")
c.p("l1", f"{num(clean['tong_sach'])} ảnh đều đọc được, đúng 224×224, khớp manifest, không còn ảnh trùng hoàn toàn, không ảnh nguồn nào nằm ở hai tập. Các cặp ảnh giống nhau nhưng khác nhãn đã xem bằng mắt, đều là hai quả khác nhau.", "Kiểm tra độc lập bộ đã làm sạch:")
c.p("l1", f"cùng một quả chụp ở góc khác vẫn có thể nằm ở cả tập huấn luyện và tập kiểm tra, nên accuracy trên tập kiểm tra có thể cao hơn khả năng thật với quả mới. Nền ảnh lệch theo lớp: ảnh nền trắng có {HT['SV1']['nen_theo_lop']['Ripe']['trang']} ở lớp Ripe, {HT['SV1']['nen_theo_lop']['Rotten']['trang']} ở Rotten, {HT['SV1']['nen_theo_lop']['Unripe']['trang']} ở Unripe.", "Hai điểm yếu còn lại:")
c.p("l1", f"tải bộ đã làm sạch bằng API: tập huấn luyện và kiểm định vào Training ({num(EI['du_lieu']['training'])} ảnh), tập kiểm tra vào Testing ({EI['du_lieu']['testing']} ảnh).", "Tải lên Edge Impulse:")
c.p("l1", "dựng quy trình huấn luyện trên máy tính bằng TensorFlow, cấu trúc giống khối Transfer Learning của Edge Impulse (MobileNetV2 ImageNet đóng băng, Dense 16, Dropout 0,1, softmax 3 lớp); tăng cường dữ liệu chỉ trên tập huấn luyện (lật, xoay, phóng to/thu nhỏ, đổi độ sáng); lập danh sách 7 cấu hình sẽ thử (ảnh 96 và 160, alpha 0,35 và 0,5, learning rate 0,0005 và 0,005, 10 và 20 epoch, có và không fine-tune).", "Chuẩn bị huấn luyện:")
c.p("l0", "SV3: chốt phương án chạy trên điện thoại và cách đo")
c.p("l1", GHI_SV3, **V)
c.p("l1", "dùng Edge Impulse mobile client (mở bằng mã QR trên trình duyệt điện thoại) để chạy thử nhanh với camera; dùng ứng dụng Android với TensorFlow Lite để đo đạc, vì phương án này cho phép đo RAM và độ trễ của từng phiên bản.", "Phương án đề xuất:", **V)
c.p("l1", "kích thước là dung lượng file .tflite; RAM lấy mức cao nhất khi ứng dụng đang suy luận (Android Studio Profiler hoặc adb shell dumpsys meminfo); độ trễ là thời gian trung bình một lần suy luận trên nhiều khung hình, bỏ các lần chạy đầu.", "Cách đo đề xuất:", **V)
c.p("l0", "SV4: chốt bộ dữ liệu độc lập và quy trình đánh giá")
c.p("l1", GHI_SV4, **V)
c.p("l1", "Tomato Fruits Dataset (Mendeley Data, đã khảo sát ở tuần 3): 2.400 ảnh từ 600 quả, nhãn Ripe, Unripe, Reject. Cần rà lớp Reject trước khi coi là Rotten. Phương án bổ sung: ảnh tự chụp bằng điện thoại.", "Bộ dữ liệu độc lập đề xuất:", **V)
c.p("l1", "dùng script Python (scikit-learn) tính accuracy, precision, recall, F1-score và ma trận nhầm lẫn cho cả float32 và int8, trên tập kiểm tra và trên bộ độc lập; so sánh hai bộ số liệu và xem lớp nào hay bị nhầm.", "Quy trình đánh giá đề xuất:", **V)
luu(5)

# ======================= TUAN 6 =======================
mo(6)
c = khung(
    ["Huấn luyện MobileNetV2 bằng transfer learning trên bộ dữ liệu đã làm sạch, điều chỉnh tham số.",
     "Xuất hai phiên bản float32 và int8, chạy lại cấu hình được chọn trên Edge Impulse.",
     "Đưa hai phiên bản lên điện thoại, đo kích thước, RAM, độ trễ (chưa xong).",
     "Đánh giá sơ bộ trên tập kiểm tra (chưa xong)."],
    ["SV1: tăng cường dữ liệu trên tập huấn luyện, hỗ trợ bổ sung hoặc cân bằng dữ liệu khi cần.",
     "SV2: huấn luyện MobileNetV2, tạo hai phiên bản float32 và int8.",
     "SV3: đưa hai phiên bản lên điện thoại, đo kích thước, RAM, độ trễ.",
     "SV4: chạy đánh giá sơ bộ trên tập kiểm tra."],
    [("SV1:", "hỗ trợ bổ sung hoặc cân bằng dữ liệu khi cần; xem xét chia tập theo từng quả để tập kiểm tra không chứa quả đã có trong tập huấn luyện; hỗ trợ SV3 chụp ảnh cà chua thật."),
     ("SV2:", "hỗ trợ SV3 đưa mô hình lên điện thoại; huấn luyện lại hoặc tinh chỉnh mô hình khi có kết quả trên bộ dữ liệu độc lập; hoàn thiện phần huấn luyện trong báo cáo."),
     ("SV3:", "đưa hai phiên bản float32 và int8 lên điện thoại, đo kích thước, RAM, độ trễ; chạy thử nhận diện từ camera."),
     ("SV4:", "chạy đánh giá trên tập kiểm tra và bộ dữ liệu độc lập cho cả hai phiên bản; phân tích các trường hợp nhầm lẫn; lập bảng so sánh float32 và int8.")])
c.p("l0", "Tiến độ so với đề cương: tuần này nhóm làm việc của tuần 5 trong bảng tiến độ và xong khoảng một nửa: đã có hai mô hình float32 và int8; chưa có kết quả chạy thử trên điện thoại và đánh giá sơ bộ của SV4. Việc của tuần 6 (đánh giá và tinh chỉnh) chưa bắt đầu.")
c.p("l0", "SV1: tăng cường dữ liệu")
c.p("l1", "tăng cường dữ liệu được áp dụng trong bước huấn luyện, chỉ trên tập huấn luyện: lật, xoay, phóng to/thu nhỏ, đổi độ sáng. Chưa cần bổ sung hay cân bằng thêm dữ liệu; lệch lớp được bù bằng trọng số lớp.")
c.p("l0", "SV2: huấn luyện MobileNetV2 (float32 và int8)")
c.p("l1", "huấn luyện 7 cấu hình trên máy tính, chọn cấu hình theo tập kiểm định (cả hai phiên bản đều phải tốt), rồi chạy lại cấu hình được chọn trên Edge Impulse. Bản int8 tạo bằng lượng tử hoá sau huấn luyện, dùng 300 ảnh huấn luyện để hiệu chỉnh.", "Cách làm:")
c.p("l1", f"MobileNetV2 alpha {str(best['alpha']).replace('.', ',')}, ảnh {best['size']}×{best['size']}, {best['epochs']} epoch, learning rate 0,0005, không fine-tune. Cấu hình có fine-tune ({CC['diem_cao_nhat']}) cao hơn {num(100 * (CC['diem'][CC['diem_cao_nhat']] - CC['diem'][best['name']]), 1)} điểm trên tập kiểm định, nằm trong dao động giữa các lần chạy, nên nhóm chọn cấu hình đơn giản hơn.", "Cấu hình được chọn:")
c.bang(["Phiên bản", "Test accuracy (máy tính)", "Macro F1 (máy tính)", "Test accuracy (Edge Impulse)", "Kích thước file"],
       [["float32", pct(f32["test"]["accuracy"], 2), pct(f32["test"]["macro_f1"], 2), pct(EI["testing"]["float32"]["accuracy"], 2), f"{num(f32['size_kb'])} KB"],
        ["int8", pct(i8["test"]["accuracy"], 2), pct(i8["test"]["macro_f1"], 2), pct(EI["testing"]["int8"]["accuracy"], 2), f"{num(i8['size_kb'])} KB"]], [2.4, 3.3, 3.0, 3.6, 2.6])
c.p("l1", f"cả hai phiên bản vượt mục tiêu khoảng 90% của đề cương trên {best['n_test']} ảnh kiểm tra. Bản int8 nhỏ hơn float32 {num(f32['size_kb'] / i8['size_kb'], 1)} lần.", "Kết quả:")
c.p("l1", f"lỗi tập trung ở cặp Ripe và Rotten. Bản float32 nhầm {cf[0][1]} ảnh Ripe thành Rotten và {cf[1][0]} ảnh Rotten thành Ripe; bản int8 là {ci[0][1]} và {ci[1][0]}. Lớp Unripe gần như không bị nhầm.", "Lỗi còn lại:")
c.p("l1", f"với ảnh 96×96 và alpha 0,35 (mặc định của Edge Impulse), float32 vẫn đạt {pct(min(float(r['test_acc_f32']) for r in _c14), 0)[:-1]}–{pct(max(float(r['test_acc_f32']) for r in _c14), 0)} nhưng int8 chỉ còn {pct(min(float(r['test_acc_int8']) for r in _c14), 0)[:-1]}–{pct(max(float(r['test_acc_int8']) for r in _c14), 0)}; đổi số epoch, learning rate hay fine-tune không khắc phục được. Tăng ảnh lên 160×160 thì int8 đạt {pct(rows['C5']['test_acc_int8'])}. Đây là lý do chọn ảnh 160×160.", "Phát hiện về int8:")
if TB:
    dat = [r for r in TB if r["dat_muc_tieu"]]; v3 = [r for r in TB if r["kien_truc"].startswith("MobileNetV3")]
    c.p("l1", f"thử thêm 12 cấu hình (MobileNetV2 alpha 0,35 và 0,5; MobileNetV3 Small bản thường và minimalistic; ảnh 96, 128, 160), mỗi cấu hình 3 seed. {len(dat)} trên {len(TB)} cấu hình có bản int8 đạt 90% ở cả 3 seed"
        + (", tất cả là MobileNetV2" if all(r["kien_truc"].startswith("MobileNetV2") for r in dat) else "")
        + f". MobileNetV3 Small đạt {pct(min(r['test_f32_tb'] for r in v3), 0)[:-1]}–{pct(max(r['test_f32_tb'] for r in v3), 0)} ở float32 nhưng chỉ {pct(min(r['test_int8_tb'] for r in v3), 0)[:-1]}–{pct(max(r['test_int8_tb'] for r in v3), 0)} ở int8.", "Khảo sát bổ sung cho thiết bị biên:")
c.p("l1", f"chấm lại hai file .tflite của Edge Impulse trên máy tính cho thấy accuracy int8 thay đổi từ {pct(min(v['int8'] for v in _rs))} đến {pct(max(v['int8'] for v in _rs))} chỉ do cách co ảnh từ 224 về 160. Ứng dụng trên điện thoại cần co ảnh cùng kiểu với lúc huấn luyện.", "Lưu ý cho SV3:")
c.p("l1", "hai file .tflite (float32, int8) và labels.txt cho SV3; file dự đoán từng ảnh của tập kiểm tra cho SV4. Phần huấn luyện trong báo cáo đã có bản nháp.", "Bàn giao:")
c.p("l0", "SV3: đưa mô hình lên điện thoại")
c.p("l1", "chưa có số đo kích thước, RAM, độ trễ trên điện thoại cho hai phiên bản float32 và int8; việc này chuyển sang tuần tiếp theo.", "Tình trạng:")
c.p("l1", "[SV3 bổ sung phần đã làm trong tuần, nếu có.]", **V)
c.p("l0", "SV4: đánh giá sơ bộ trên tập kiểm tra")
c.p("l1", "số liệu trên tập kiểm tra hiện có là do SV2 tính khi huấn luyện; chưa có kết quả đánh giá theo quy trình của SV4 và chưa có kết quả trên bộ dữ liệu độc lập.", "Tình trạng:")
c.p("l1", "[SV4 bổ sung phần đã làm trong tuần, nếu có.]", **V)
luu(6)
