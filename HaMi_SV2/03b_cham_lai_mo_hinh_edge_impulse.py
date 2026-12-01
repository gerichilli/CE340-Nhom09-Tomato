"""CE340 - Nhom 09: cham lai tren may hai file .tflite tai tu Edge Impulse (ket_qua/edge_impulse/),
tren tap kiem tra cua Dataset_clean, voi 5 kieu co anh 224 -> 160.
Chay: ~/.venvs/ce340/bin/python 03b_cham_lai_mo_hinh_edge_impulse.py"""
import os, json, importlib.util, numpy as np
from PIL import Image
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b2", os.path.join(HERE, "02_huan_luyen_mobilenetv2.py"))
b2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b2)
EI = os.path.join(HERE, "ket_qua", "edge_impulse"); T = os.path.join(b2.DATA, "test")
KIEU = dict(nearest=Image.NEAREST, bilinear=Image.BILINEAR, bicubic=Image.BICUBIC, lanczos=Image.LANCZOS, box=Image.BOX)

def nap(kieu):
    xs, ys = [], []
    for ci, c in enumerate(b2.CLASSES):
        for f in sorted(os.listdir(os.path.join(T, c))):
            if f.endswith(".jpg"):
                xs.append(np.asarray(Image.open(os.path.join(T, c, f)).convert("RGB").resize((160, 160), kieu), dtype=np.float32) / 255); ys.append(ci)
    return np.stack(xs), np.array(ys)

def chay(path, x):                       # mo hinh Edge Impulse nhan anh da chia 255 (0..1)
    it = tf.lite.Interpreter(model_path=path, num_threads=4); it.allocate_tensors()
    i, o = it.get_input_details()[0], it.get_output_details()[0]; out = []
    for a in x:
        a = a[None]
        if i["dtype"] != np.float32:
            s, z = i["quantization"]; a = np.clip(np.round(a / s + z), -128, 127).astype(i["dtype"])
        it.set_tensor(i["index"], a); it.invoke(); p = it.get_tensor(o["index"])[0]
        if o["dtype"] != np.float32:
            s, z = o["quantization"]; p = (p.astype(np.float32) - z) * s
        out.append(p)
    return np.stack(out)

thu = {"ghi_chu": "Accuracy (argmax) cua 2 file tflite tai tu Edge Impulse tren tap kiem tra, khi co anh 224->160 bang cac kieu noi suy khac nhau (PIL)"}
chi_tiet = {}
for ten, kieu in KIEU.items():
    x, y = nap(kieu); thu[ten] = {}
    for kind in ("float32", "int8"):
        p = os.path.join(EI, f"ei_mobilenetv2_160_{kind}.tflite"); pr = chay(p, x)
        thu[ten][kind] = round(float((pr.argmax(1) == y).mean()), 4)
        if ten == "bilinear":
            m = b2.metrics(y, pr); m["size_kb"] = round(os.path.getsize(p) / 1024, 1)
            m["uncertain_duoi_0.6"] = int((pr.max(1) < 0.6).sum()); m["acc_kieu_EI"] = float(((pr.argmax(1) == y) & (pr.max(1) >= 0.6)).mean())
            m["n_test"] = int(len(y)); chi_tiet[kind] = m
    print(ten, thu[ten], flush=True)
json.dump(thu, open(os.path.join(EI, "thu_kieu_co_anh.json"), "w"), indent=1)
json.dump(chi_tiet, open(os.path.join(EI, "danh_gia_lai_tren_may.json"), "w"), indent=1)
