"""
CE340 - Nhom 09 - SV2 - Buoc 13: huan luyen lai cau hinh da chon (C5: MobileNetV2 0.35, anh 160) tren 3 cach chia
  CU = chia ngau nhien theo anh (cach dang dung),  G = chia theo nhom anh gan giong,  K = chia theo cum (kho nhat)
moi cach 3 seed, de biet diem test giam bao nhieu khi train va test khong con chung "qua".
Kem moc so sanh 1-NN tren dac trung ImageNet (khong huan luyen gi): neu 1-NN da cao thi test qua de.

Chay:  ~/.venvs/ce340/bin/python 12_chia_theo_qua.py && ~/.venvs/ce340/bin/python 13_huan_luyen_chia_theo_qua.py
Ket qua: ket_qua/chia_theo_qua/ket_qua_huan_luyen.json, so_sanh_cach_chia.png
"""
import os, sys, csv, json, tempfile, importlib.util
import numpy as np
from PIL import Image
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight

HERE = os.path.dirname(os.path.abspath(__file__))
def nap(ten, f):
    s = importlib.util.spec_from_file_location(ten, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
b2 = nap("b2", "02_huan_luyen_mobilenetv2.py")
OUT = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), "chia_theo_qua")
SIZE, ALPHA, LR, EPOCHS, SEEDS = 160, 0.35, 5e-4, 20, [42, 1, 2]
KQ = os.path.join(OUT, "ket_qua_huan_luyen.json")

rows = list(csv.DictReader(open(os.path.join(OUT, "chia_G.csv"))))
tapK = [r["tap_moi"] for r in csv.DictReader(open(os.path.join(OUT, "chia_K.csv")))]
y = np.array([b2.CLASSES.index(r["lop"]) for r in rows])
TAP = {"CU": np.array([r["tap_cu"] for r in rows]), "G": np.array([r["tap_moi"] for r in rows]), "K": np.array(tapK)}
X = np.stack([np.asarray(Image.open(os.path.join(b2.DATA, r["duong_dan"])).convert("RGB").resize((SIZE, SIZE), Image.BILINEAR)) for r in rows]).astype(np.uint8)
F = np.load(os.path.join(OUT, "dac_trung.npy")).astype(np.float32)
kq = json.load(open(KQ)) if os.path.exists(KQ) else {}

for ten, tap in TAP.items():
    tr, va, te = (tap == "train"), (tap == "val"), (tap == "test")
    kq.setdefault(ten, {})["so_anh"] = dict(train=int(tr.sum()), val=int(va.sum()), test=int(te.sum()))
    kq[ten]["1nn_test"] = float((y[tr][(F[te] @ F[tr].T).argmax(1)] == y[te]).mean())
    for seed in SEEDS:
        if str(seed) in kq[ten].get("seed", {}): continue
        tf.keras.backend.clear_session(); tf.keras.utils.set_random_seed(seed); b2.SEED = seed
        cw = {i: float(v) for i, v in enumerate(compute_class_weight("balanced", classes=np.arange(3), y=y[tr]))}
        model, _ = b2.make_model(SIZE, ALPHA)
        model.compile(tf.keras.optimizers.Adam(LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        model.fit(b2.dataset(X[tr], y[tr], True, cw), validation_data=b2.dataset(X[va], y[va], False), epochs=EPOCHS, verbose=0,
                  callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=1000, restore_best_weights=True)])
        xr = X[tr][np.random.default_rng(seed).choice(int(tr.sum()), 300, replace=False)]; r = {}
        for kind in ("float32", "int8"):
            p = os.path.join(tempfile.gettempdir(), f"c13_{kind}.tflite"); open(p, "wb").write(b2.to_tflite(model, xr, kind == "int8"))
            for sp, m in (("val", va), ("test", te)):
                mt = b2.metrics(y[m], b2.run_tflite(p, X[m])[0])
                r[f"{sp}_{kind}"] = mt["accuracy"]; r[f"{sp}_{kind}_f1"] = mt["macro_f1"]
                if sp == "test": r[f"cm_{kind}"] = mt["confusion_matrix"]
        kq[ten].setdefault("seed", {})[str(seed)] = r
        print(ten, seed, {k: round(v, 4) for k, v in r.items() if not k.startswith("cm")}, flush=True)
        json.dump(kq, open(KQ, "w"), indent=1)
    for k in ("val_float32", "val_int8", "test_float32", "test_int8"):
        v = [kq[ten]["seed"][str(s)][k] for s in SEEDS]; kq[ten][k + "_tb"] = float(np.mean(v)); kq[ten][k + "_min"] = float(min(v)); kq[ten][k + "_max"] = float(max(v))
    json.dump(kq, open(KQ, "w"), indent=1)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
nh = {"CU": "Theo anh\n(cach cu)", "G": "Theo nhom\ngan giong", "K": "Theo cum\n(kho nhat)"}
fig, ax = plt.subplots(figsize=(6.4, 3.8)); w = 0.26
for j, (k, lab, col) in enumerate((("1nn_test", "1-NN (khong huan luyen)", "#bbbbbb"), ("test_float32_tb", "C5 float32", "#3b76af"), ("test_int8_tb", "C5 int8", "#e1812c"))):
    v = [kq[t][k] * 100 for t in nh]; b = ax.bar(np.arange(3) + (j - 1) * w, v, w, label=lab, color=col)
    for xx, vv in zip(b, v): ax.text(xx.get_x() + w / 2, vv + 0.3, f"{vv:.1f}", ha="center", fontsize=8)
ax.set_xticks(range(3), list(nh.values())); ax.set_ylim(80, 101); ax.set_ylabel("Accuracy tren test (%)"); ax.legend(fontsize=8, loc="lower left")
ax.set_title("Diem test theo cach chia du lieu (trung binh 3 seed)", fontsize=10); fig.tight_layout(); fig.savefig(os.path.join(OUT, "so_sanh_cach_chia.png"), dpi=150)
print("XONG-13")
