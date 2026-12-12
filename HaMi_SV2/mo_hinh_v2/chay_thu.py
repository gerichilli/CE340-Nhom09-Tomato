"""
CE340 - Nhom 09 - Cong cu chay thu mo hinh .tflite (cho SV3 va SV4).

Cai dat (mot lan):   pip install tensorflow pillow numpy
   (may yeu co the thay tensorflow bang:  pip install ai-edge-litert pillow numpy)

1) Doan mot anh:
   python chay_thu.py --mo_hinh tomato_mobilenetv2_int8.tflite --anh anh.jpg
2) Cham diem ca mot thu muc (ben trong co 3 thu muc con Ripe, Rotten, Unripe):
   python chay_thu.py --mo_hinh tomato_mobilenetv2_int8.tflite --thu_muc ../../Dataset_v2/test
3) Cham moi mo hinh trong thu muc nay tren cung mot bo anh, ghi bang ket qua:
   python chay_thu.py --tat_ca --thu_muc DUONG_DAN_BO_ANH --ghi ket_qua.csv
4) Do do tre tren may dang chay:
   python chay_thu.py --mo_hinh tomato_mobilenetv2_int8.tflite --do_tre

Quy uoc dau vao cua moi mo hinh trong thu muc nay: anh RGB, gia tri 0-255, CAT VUONG O GIUA roi co anh kieu bilinear
ve dung kich thuoc mo hinh can (script tu doc tu file). Khong chia 255. Nhan: Ripe, Rotten, Unripe.
"""
import argparse, csv, glob, os, sys, time
import numpy as np
from PIL import Image

NHAN = ["Ripe", "Rotten", "Unripe"]
DUOI = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
HERE = os.path.dirname(os.path.abspath(__file__))


def tao_interpreter(path, luong=1):
    try:
        from ai_edge_litert.interpreter import Interpreter
    except ImportError:
        try:
            from tflite_runtime.interpreter import Interpreter
        except ImportError:
            import tensorflow as tf
            Interpreter = tf.lite.Interpreter
    it = Interpreter(model_path=path, num_threads=luong)
    it.allocate_tensors()
    return it


class MoHinh:
    def __init__(self, path, luong=1):
        self.path = path; self.it = tao_interpreter(path, luong)
        self.i = self.it.get_input_details()[0]; self.o = self.it.get_output_details()[0]
        self.size = int(self.i["shape"][1]); self.int8 = self.i["dtype"] == np.int8

    def doc_anh(self, duong_dan):
        """Anh -> mang dung kieu dau vao cua mo hinh."""
        im = Image.open(duong_dan).convert("RGB"); w, h = im.size; c = min(w, h); l, t = (w - c) // 2, (h - c) // 2
        im = im.crop((l, t, l + c, t + c)).resize((self.size, self.size), Image.BILINEAR)   # cat vuong o giua roi co
        x = np.asarray(im, dtype=np.float32)[None]                      # 0..255, khong chia 255
        if self.int8:
            s, z = self.i["quantization"]
            x = np.clip(np.round(x / s + z), -128, 127).astype(np.int8)  # thuc te la diem anh - 128
        return x

    def doan(self, x):
        """Tra ve 3 xac suat theo thu tu Ripe, Rotten, Unripe va thoi gian chay (ms)."""
        self.it.set_tensor(self.i["index"], x)
        t = time.perf_counter(); self.it.invoke(); ms = (time.perf_counter() - t) * 1000
        y = self.it.get_tensor(self.o["index"])[0]
        if self.o["dtype"] == np.int8:
            s, z = self.o["quantization"]
            y = (y.astype(np.float32) - z) * s
        return y.astype(np.float32), ms


def liet_ke(thu_muc):
    """Tim anh trong cac thu muc con Ripe / Rotten / Unripe (khong phan biet hoa thuong)."""
    con = {d.lower(): d for d in os.listdir(thu_muc) if os.path.isdir(os.path.join(thu_muc, d))}
    thieu = [n for n in NHAN if n.lower() not in con]
    if thieu:
        sys.exit(f"Thu muc {thu_muc} thieu thu muc con: {', '.join(thieu)}. Can co du 3 thu muc Ripe, Rotten, Unripe.")
    ds = []
    for k, n in enumerate(NHAN):
        d = os.path.join(thu_muc, con[n.lower()])
        ds += [(os.path.join(d, f), k) for f in sorted(os.listdir(d)) if f.lower().endswith(DUOI)]
    if not ds:
        sys.exit("Khong tim thay anh nao.")
    return ds


def cham(mh, ds):
    cm = np.zeros((3, 3), int); sai = []; tg = []
    for p, y in ds:
        pr, ms = mh.doan(mh.doc_anh(p)); d = int(pr.argmax()); cm[y, d] += 1; tg.append(ms)
        if d != y:
            sai.append((p, NHAN[y], NHAN[d], float(pr[d])))
    rec = [cm[k, k] / max(cm[k].sum(), 1) for k in range(3)]
    return dict(n=int(cm.sum()), accuracy=float(np.trace(cm) / cm.sum()), recall=rec, cm=cm, sai=sai, ms=float(np.median(tg)))


def in_ket_qua(ten, r):
    print(f"\n{ten}:  {r['n']} anh, dung {r['accuracy'] * 100:.2f}%, do tre trung vi {r['ms']:.2f} ms/anh (tren may nay)")
    print("   Recall  " + "   ".join(f"{n} {v * 100:.1f}%" for n, v in zip(NHAN, r["recall"])))
    print("   Ma tran nham lan (hang = nhan that, cot = du doan: Ripe, Rotten, Unripe)")
    for n, row in zip(NHAN, r["cm"]):
        print(f"   {n:7s} {row[0]:5d} {row[1]:5d} {row[2]:5d}")


def main():
    ap = argparse.ArgumentParser(description="Chay thu mo hinh phan loai ca chua (.tflite)")
    ap.add_argument("--mo_hinh", help="duong dan file .tflite")
    ap.add_argument("--tat_ca", action="store_true", help="chay moi file .tflite trong thu muc chua script nay")
    ap.add_argument("--anh", help="doan mot anh")
    ap.add_argument("--thu_muc", help="cham diem thu muc co 3 thu muc con Ripe, Rotten, Unripe")
    ap.add_argument("--do_tre", action="store_true", help="do do tre voi anh ngau nhien")
    ap.add_argument("--luot", type=int, default=200, help="so luot chay khi do do tre")
    ap.add_argument("--luong", type=int, default=1, help="so luong CPU")
    ap.add_argument("--ghi", help="ghi bang ket qua ra file .csv; anh doan sai ghi ra <ten>_anh_sai.csv")
    a = ap.parse_args()

    if a.tat_ca:
        ds_mh = sorted(glob.glob(os.path.join(HERE, "*.tflite")) + glob.glob(os.path.join(HERE, "*", "*.tflite")))
    elif a.mo_hinh:
        ds_mh = [a.mo_hinh]
    else:
        ap.error("can --mo_hinh hoac --tat_ca")
    if not (a.anh or a.thu_muc or a.do_tre):
        ap.error("can mot trong ba: --anh, --thu_muc, --do_tre")

    ds = liet_ke(a.thu_muc) if a.thu_muc else None
    bang, sai_tat_ca = [], []
    for p in ds_mh:
        mh = MoHinh(p, a.luong); ten = os.path.relpath(p, HERE) if a.tat_ca else os.path.basename(p)
        dong = dict(mo_hinh=ten, anh_vao=mh.size, kieu="int8" if mh.int8 else "float32", kb=round(os.path.getsize(p) / 1024, 1))
        if a.anh:
            pr, ms = mh.doan(mh.doc_anh(a.anh))
            print(f"{ten}: {NHAN[int(pr.argmax())]}   (" + ", ".join(f"{n} {v:.2f}" for n, v in zip(NHAN, pr)) + ")")
        if ds:
            r = cham(mh, ds); in_ket_qua(ten, r)
            dong.update(so_anh=r["n"], accuracy=round(r["accuracy"], 4), recall_Ripe=round(r["recall"][0], 4),
                        recall_Rotten=round(r["recall"][1], 4), recall_Unripe=round(r["recall"][2], 4))
            sai_tat_ca += [(ten,) + s for s in r["sai"]]
        if a.do_tre:
            x = (np.random.RandomState(0).rand(1, mh.size, mh.size, 3) * 255).astype(np.float32)
            if mh.int8:
                x = (x - 128).astype(np.int8)
            tg = [mh.doan(x)[1] for _ in range(a.luot + 20)][20:]          # bo 20 luot dau de lam nong
            dong.update(ms_trung_vi=round(float(np.median(tg)), 3), ms_p90=round(float(np.percentile(tg, 90)), 3), so_luong=a.luong)
            print(f"{ten}: do tre trung vi {dong['ms_trung_vi']} ms, p90 {dong['ms_p90']} ms ({a.luot} luot, {a.luong} luong)")
        bang.append(dong)

    if a.ghi:
        cot = []
        for d in bang:
            cot += [k for k in d if k not in cot]
        with open(a.ghi, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cot); w.writeheader(); w.writerows(bang)
        print("\nDa ghi", a.ghi)
        if sai_tat_ca:
            p2 = os.path.splitext(a.ghi)[0] + "_anh_sai.csv"
            with open(p2, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(["mo_hinh", "anh", "nhan_that", "du_doan", "xac_suat"]); w.writerows(sai_tat_ca)
            print("Da ghi", p2)


if __name__ == "__main__":
    main()
