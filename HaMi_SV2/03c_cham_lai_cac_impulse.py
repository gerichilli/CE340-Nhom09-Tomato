"""CE340 - Nhom 09: cham lai tren may cac file .tflite tai tu Edge Impulse cua 4 impulse them ngay 09/12/2026
(impulse 2-5 trong project Tomato-Nhom09-CE340), tren 973 anh kiem tra cua Dataset_clean.
Co anh 224 -> kich thuoc dau vao cua mo hinh bang bilinear, anh chia 255 (0..1) nhu mo hinh Edge Impulse yeu cau.
Chay: ~/.venvs/ce340/bin/python 03c_cham_lai_cac_impulse.py"""
import os, json, importlib.util, numpy as np
from PIL import Image
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b2", os.path.join(HERE, "02_huan_luyen_mobilenetv2.py"))
b2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b2)
EI = os.path.join(HERE, "ket_qua", "edge_impulse"); T = os.path.join(b2.DATA, "test")
TEN = ["v2a035_96", "v2a050_160", "v2a035_128_gandung", "v2a050_96_gandung"]

_anh = {}
def nap(size):
    if size not in _anh:
        xs, ys = [], []
        for ci, c in enumerate(b2.CLASSES):
            for f in sorted(os.listdir(os.path.join(T, c))):
                if f.endswith(".jpg"):
                    xs.append(np.asarray(Image.open(os.path.join(T, c, f)).convert("RGB").resize((size, size), Image.BILINEAR), dtype=np.float32) / 255); ys.append(ci)
        _anh[size] = (np.stack(xs), np.array(ys))
    return _anh[size]

kq = {"ghi_chu": "Accuracy cua file tflite tai tu Edge Impulse, cham tren may: co anh bilinear, lay lop co xac suat lon nhat (argmax). acc_kieu_EI: du doan duoi 0,6 tinh la sai."}
for ten in TEN:
    kq[ten] = {}
    for kind in ("float32", "int8"):
        p = os.path.join(EI, f"ei_{ten}_{kind}.tflite")
        if not os.path.exists(p): continue
        it = tf.lite.Interpreter(model_path=p, num_threads=4); it.allocate_tensors()
        i, o = it.get_input_details()[0], it.get_output_details()[0]; size = int(i["shape"][1]); x, y = nap(size); out = []
        for a in x:
            a = a[None]
            if i["dtype"] != np.float32:
                s, z = i["quantization"]; a = np.clip(np.round(a / s + z), -128, 127).astype(i["dtype"])
            it.set_tensor(i["index"], a); it.invoke(); pr = it.get_tensor(o["index"])[0]
            if o["dtype"] != np.float32:
                s, z = o["quantization"]; pr = (pr.astype(np.float32) - z) * s
            out.append(pr)
        pr = np.stack(out)
        kq[ten][kind] = {"anh": size, "kb": round(os.path.getsize(p) / 1024, 1), "accuracy": round(float((pr.argmax(1) == y).mean()), 4),
                         "acc_kieu_EI": round(float(((pr.argmax(1) == y) & (pr.max(1) >= 0.6)).mean()), 4),
                         "recall": {c: round(float((pr.argmax(1)[y == k] == k).mean()), 4) for k, c in enumerate(b2.CLASSES)}}
        print(ten, kind, kq[ten][kind], flush=True)
json.dump(kq, open(os.path.join(EI, "danh_gia_lai_cac_impulse.json"), "w"), indent=1, ensure_ascii=False)
