"""
CE340 - Nhom 09 - SV2 - Buoc 16: mo hinh nhin vao QUA hay nhin vao NEN?
(Quach va cong su 2023 dung Grad-CAM va thay nhieu mo hinh nhin ca vao nen. Bo du lieu cua nhom lai lech nen:
 lop Ripe khong co anh nen trang.)

Ba phep kiem tra tren tap test, mo hinh MobileNetV2 0.35 anh 160 (cau hinh C5, seed 42, ban Keras float):
 1. Chi nhin MAU NEN co doan duoc nhan khong?  Hoi quy logistic tren 6 so (trung binh + do lech mau cua vien anh).
    Neu cao hon han 38% (doan bua theo lop dong nhat) thi ban than du lieu da lo nhan qua nen.
 2. Grad-CAM: bao nhieu % "su chu y" nam o vung giua anh (noi co qua).
 3. Che / doi nen:  a) che vien anh (giu qua)   b) che giua anh (chi con nen)   c) anh nen trang: doi nen sang mau khac.
    Mo hinh tot: (a) gan nhu khong doi, (b) roi ve muc doan bua, (c) khong doi.

Chay:  ~/.venvs/ce340/bin/python 16_grad_cam_va_nen.py
Ket qua: ket_qua/grad_cam/{ket_qua.json, grad_cam_mau.jpg, doi_nen_mau.jpg}
"""
import os, json, importlib.util
import numpy as np
from PIL import Image
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import tensorflow as tf
from scipy import ndimage
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

HERE = os.path.dirname(os.path.abspath(__file__))
def nap(ten, f):
    s = importlib.util.spec_from_file_location(ten, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
g14 = nap("g14", "14_go_loi_int8_tung_tang.py"); b2 = g14.b2
OUT = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), "grad_cam"); os.makedirs(OUT, exist_ok=True)
CL = b2.CLASSES; S = 160; V = int(S * 0.2)          # vien = 20% moi canh -> vung giua chiem 36% dien tich
K = {}

model, base, (xtr, ytr, xva, yva), _ = g14.mo_hinh("V2a035_160")
xte, yte, nte = b2.load_split("test", S)
du_doan = lambda x: model.predict(x.astype(np.float32), verbose=0, batch_size=64)
acc = lambda x, y: float((du_doan(x).argmax(1) == y).mean())
theo_lop = lambda p, y: {CL[c]: float((p[y == c] == c).mean()) for c in range(3)}
p0 = du_doan(xte).argmax(1); K["test_goc"] = dict(accuracy=float((p0 == yte).mean()), recall=theo_lop(p0, yte))

# ---- 1. chi mau nen
def vien(x):
    m = np.ones((S, S), bool); m[V:-V, V:-V] = False; px = x[:, m, :].astype(np.float32)
    return np.concatenate([px.mean(1), px.std(1)], 1)
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(vien(xtr), ytr)
pb = lr.predict(vien(xte))
K["chi_mau_vien"] = dict(accuracy=float((pb == yte).mean()), recall=theo_lop(pb, yte), doan_bua_lop_dong_nhat=float(np.bincount(yte).max() / len(yte)))
print("1. chi mau vien:", K["chi_mau_vien"], flush=True)

# ---- 2. Grad-CAM
lop = {type(l).__name__: l for l in model.layers}; tang = model.layers
resc = [l for l in tang if isinstance(l, tf.keras.layers.Rescaling)][0]
dense = [l for l in tang if isinstance(l, tf.keras.layers.Dense)]
def grad_cam(x):
    x = tf.constant(x.astype(np.float32))
    with tf.GradientTape() as t:
        A = base(resc(x), training=False); t.watch(A)
        p = dense[1](dense[0](tf.reduce_mean(A, [1, 2])))
        s = tf.reduce_max(p, 1)
    g = t.gradient(s, A); w = tf.reduce_mean(g, [1, 2], keepdims=True)
    cam = tf.nn.relu(tf.reduce_sum(w * A, -1))
    return tf.image.resize(cam[..., None], (S, S), "bilinear")[..., 0].numpy(), p.numpy().argmax(1)
cams = np.concatenate([grad_cam(xte[i:i + 64])[0] for i in range(0, len(xte), 64)])
tong = cams.sum((1, 2)) + 1e-9; giua = cams[:, V:-V, V:-V].sum((1, 2)) / tong
K["grad_cam"] = dict(ti_le_chu_y_o_giua=float(giua.mean()), neu_trai_deu=0.36,
                     theo_lop={CL[c]: float(giua[yte == c].mean()) for c in range(3)},
                     ti_le_anh_chu_y_chu_yeu_o_vien=float((giua < 0.36).mean()),
                     anh_sai=float(giua[p0 != yte].mean()), anh_dung=float(giua[p0 == yte].mean()))
print("2. grad-cam:", K["grad_cam"], flush=True)
rng = np.random.default_rng(42); tam = Image.new("RGB", (8 * (S + 2), 6 * (S + 2)), "white")
for c in range(3):
    ids = rng.choice(np.where(yte == c)[0], 8, replace=False)
    for j, i in enumerate(ids):
        h = cams[i] / (cams[i].max() + 1e-9); mau = np.stack([h * 255, np.zeros_like(h), (1 - h) * 90], -1)
        tam.paste(Image.fromarray(xte[i]), (j * (S + 2), (2 * c) * (S + 2)))
        tam.paste(Image.fromarray((0.5 * xte[i] + 0.5 * mau).astype(np.uint8)), (j * (S + 2), (2 * c + 1) * (S + 2)))
tam.save(os.path.join(OUT, "grad_cam_mau.jpg"), quality=88)

# ---- 3a/3b. che vien / che giua
K["che"] = {}
for ten, mau in (("trang", 255), ("den", 0), ("xam", 128)):
    a = xte.copy(); m = np.ones((S, S), bool); m[V:-V, V:-V] = False; a[:, m, :] = mau
    p = du_doan(a).argmax(1); K["che"][f"che_vien_{ten}"] = dict(accuracy=float((p == yte).mean()), recall=theo_lop(p, yte))
    b = xte.copy(); b[:, V:-V, V:-V, :] = mau
    p = du_doan(b).argmax(1); K["che"][f"che_giua_{ten}"] = dict(accuracy=float((p == yte).mean()), recall=theo_lop(p, yte),
                                                               du_doan=dict(zip(CL, np.bincount(p, minlength=3).tolist())))
    print("3.", ten, "che vien:", round(K["che"][f"che_vien_{ten}"]["accuracy"], 4), "| che giua:", K["che"][f"che_giua_{ten}"], flush=True)

# ---- 3c. doi nen cho anh nen trang
def mat_na_nen_trang(im):
    sang = (im.min(-1) > 200) & ((im.max(-1).astype(int) - im.min(-1)) < 30)
    nh, _ = ndimage.label(sang); cham = set(np.unique(np.concatenate([nh[0], nh[-1], nh[:, 0], nh[:, -1]]))) - {0}
    m = np.isin(nh, list(cham)); return m
masks = np.stack([mat_na_nen_trang(im) for im in xte]); ti = masks.mean((1, 2))
chon = (ti > 0.25) & (ti < 0.9)                       # nen trang ro rang, van con qua
K["doi_nen"] = dict(so_anh=int(chon.sum()), theo_lop=dict(zip(CL, [int((chon & (yte == c)).sum()) for c in range(3)])), ket_qua={})
xs, ys, ms = xte[chon], yte[chon], masks[chon]
mau_nen = {"goc (trang)": None, "den": (0, 0, 0), "xam": (128, 128, 128), "go nau": (181, 140, 99), "xanh la": (90, 140, 80), "do": (170, 40, 35)}
luu = []
for ten, mau in mau_nen.items():
    a = xs.copy()
    if mau is not None: a[ms] = mau
    p = du_doan(a).argmax(1); luu.append(a[:8])
    K["doi_nen"]["ket_qua"][ten] = dict(accuracy=float((p == ys).mean()), recall={CL[c]: float((p[ys == c] == c).mean()) for c in range(3) if (ys == c).any()},
                                        du_doan=dict(zip(CL, np.bincount(p, minlength=3).tolist())))
    print("3c.", ten, K["doi_nen"]["ket_qua"][ten], flush=True)
tam = Image.new("RGB", (8 * (S + 2), len(luu) * (S + 2)), "white")
for r, a in enumerate(luu):
    for j in range(len(a)): tam.paste(Image.fromarray(a[j]), (j * (S + 2), r * (S + 2)))
tam.save(os.path.join(OUT, "doi_nen_mau.jpg"), quality=88)
json.dump(K, open(os.path.join(OUT, "ket_qua.json"), "w"), indent=1, ensure_ascii=False)
print("XONG-16")
