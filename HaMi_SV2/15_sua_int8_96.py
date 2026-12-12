"""
CE340 - Nhom 09 - SV2 - Buoc 15: thu SUA ban int8 cua MobileNetV2 0.35 anh 96x96 (va so voi 160x160).

Buoc 14 cho thay: (1) loi nam o khoang 10 tang DAU cua mang nen, (2) loi co HUONG: anh Ripe bi doan thanh Rotten,
tuc dac trung sau luong tu hoa bi LECH chu khong chi nhieu ngau nhien.
=> Cach sua thu o day: giu nguyen mang nen, HUAN LUYEN LAI LOP DAU RA tren dac trung do chinh mang nen int8 tao ra
   (lop dau ra "nhin thay" sai lech cua int8 khi hoc). Mo hinh cuoi van 100% int8, cung kich thuoc, cung toc do.
   Day la dang don gian cua huan luyen co tinh den luong tu hoa (QAT, Jacob 2018) - chi ap dung cho lop dau ra,
   vi thu vien QAT day du (tensorflow-model-optimization) khong chay voi Keras 3 / TF 2.16 dang dung.

Chay:  ~/.venvs/ce340/bin/python 15_sua_int8_96.py [V2a035_96 V2a035_160]
Ket qua: ket_qua/go_loi_int8/sua_lop_dau_ra.json
"""
import os, sys, json, tempfile, importlib.util
import numpy as np
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight

HERE = os.path.dirname(os.path.abspath(__file__))
def nap(ten, f):
    s = importlib.util.spec_from_file_location(ten, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
k6 = nap("k6", "06_khao_sat_thiet_bi_bien.py"); b2 = k6.b2
KQ = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), "go_loi_int8", "sua_lop_dau_ra.json")
SEEDS = [42, 1, 2]; SO_BAN_TANG_CUONG = 2


def tflite(model, x_rep):
    return b2.to_tflite(model, x_rep, True)

def dac_trung_int8(data, x):
    """Chay mang nen int8 (dau ra la vector sau GlobalAveragePooling), tra ve dac trung da doi lai ve so thuc."""
    p = os.path.join(tempfile.gettempdir(), "nen15.tflite"); open(p, "wb").write(data)
    return b2.run_tflite(p, x)[0]

def cham(data, x, y):
    p = os.path.join(tempfile.gettempdir(), "full15.tflite"); open(p, "wb").write(data)
    m = b2.metrics(y, b2.run_tflite(p, x)[0]); return m["accuracy"], m["confusion_matrix"]


kq = json.load(open(KQ)) if os.path.exists(KQ) else {}
for ten in (sys.argv[1:] or ["V2a035_96", "V2a035_160"]):
    cfg = k6.CONFIGS[ten]; size = cfg["size"]
    xtr, ytr, _ = b2.load_split("train", size); xva, yva, _ = b2.load_split("valid", size); xte, yte, _ = b2.load_split("test", size)
    cw = {i: float(v) for i, v in enumerate(compute_class_weight("balanced", classes=np.arange(3), y=ytr))}
    for seed in SEEDS:
        if str(seed) in kq.get(ten, {}): continue
        tf.keras.backend.clear_session(); tf.keras.utils.set_random_seed(seed); b2.SEED = seed
        model, base = k6.make_model(cfg["arch"], size)
        model.compile(tf.keras.optimizers.Adam(k6.LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        model.fit(b2.dataset(xtr, ytr, True, cw), validation_data=b2.dataset(xva, yva, False), epochs=k6.EPOCHS, verbose=0,
                  callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=1000, restore_best_weights=True)])   # giong buoc 6
        x_rep = xtr[np.random.default_rng(seed).choice(len(xtr), 300, replace=False)]
        r = {}
        d = tflite(model, x_rep)
        r["val_int8_truoc"], _ = cham(d, xva, yva); r["test_int8_truoc"], r["cm_truoc"] = cham(d, xte, yte)
        r["val_float"] = float((model.predict(xva.astype(np.float32), verbose=0).argmax(1) == yva).mean())
        r["test_float"] = float((model.predict(xte.astype(np.float32), verbose=0).argmax(1) == yte).mean())

        # mang nen int8 -> dac trung (train goc + vai ban tang cuong, val)
        gap = [l for l in model.layers if isinstance(l, tf.keras.layers.GlobalAveragePooling2D)][0]
        nen = tflite(tf.keras.Model(model.input, gap.output), x_rep)
        ftr = [dac_trung_int8(nen, xtr)]; yy = [ytr]
        for _ in range(SO_BAN_TANG_CUONG):
            xa = np.concatenate([b2.augment(xtr[i:i + 256].astype(np.float32), training=True).numpy() for i in range(0, len(xtr), 256)])
            ftr.append(dac_trung_int8(nen, np.clip(xa, 0, 255))); yy.append(ytr)
        ftr = np.concatenate(ftr); yy = np.concatenate(yy); fva = dac_trung_int8(nen, xva)

        # lop dau ra moi, khoi tao tu lop dau ra cu, hoc tren dac trung int8
        d16, d3 = [l for l in model.layers if isinstance(l, tf.keras.layers.Dense)]
        inp = tf.keras.Input((ftr.shape[1],)); h1 = tf.keras.layers.Dense(16, activation="relu"); h2 = tf.keras.layers.Dense(3, activation="softmax")
        dau = tf.keras.Model(inp, h2(tf.keras.layers.Dropout(0.1)(h1(inp))))
        h1.set_weights(d16.get_weights()); h2.set_weights(d3.get_weights())
        dau.compile(tf.keras.optimizers.Adam(k6.LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        dau.fit(ftr, yy, sample_weight=np.array([cw[int(v)] for v in yy]), validation_data=(fva, yva), epochs=40, batch_size=32, verbose=0,
                callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=1000, restore_best_weights=True)])
        d16.set_weights(h1.get_weights()); d3.set_weights(h2.get_weights())
        d = tflite(model, x_rep)
        r["val_int8_sau"], _ = cham(d, xva, yva); r["test_int8_sau"], r["cm_sau"] = cham(d, xte, yte)
        r["val_float_sau"] = float((model.predict(xva.astype(np.float32), verbose=0).argmax(1) == yva).mean())
        r["kb"] = round(len(d) / 1024, 1)
        if seed == 42:
            out = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), "go_loi_int8", ten); os.makedirs(out, exist_ok=True)
            open(os.path.join(out, "model_int8_sua_lop_dau_ra.tflite"), "wb").write(d)
        kq.setdefault(ten, {})[str(seed)] = r
        print(ten, seed, {k: round(v, 4) for k, v in r.items() if not k.startswith("cm")}, flush=True)
        json.dump(kq, open(KQ, "w"), indent=1)
    for k in ("val_float", "test_float", "val_int8_truoc", "test_int8_truoc", "val_int8_sau", "test_int8_sau"):
        kq[ten][k + "_tb"] = float(np.mean([kq[ten][str(s)][k] for s in SEEDS]))
    json.dump(kq, open(KQ, "w"), indent=1)
print("XONG-15")
