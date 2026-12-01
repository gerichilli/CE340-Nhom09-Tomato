"""CE340 - Nhom 09: huan luyen thu cau hinh dang dung (MobileNetV2 0.35, 160x160) tren Dataset_Clean_SV1,
3 seed, de so voi ket qua tren Dataset_clean. Kem: accuracy theo muc do giong anh train, va nen anh theo lop.
Chay: ~/.venvs/ce340/bin/python 09_huan_luyen_thu_tren_sv1.py"""
import os, json, importlib.util, numpy as np
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b6", os.path.join(HERE, "06_khao_sat_thiet_bi_bien.py"))
b6 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b6); b2 = b6.b2
OUT = os.path.join(HERE, "ket_qua", "danh_gia_sv1")
SIZE = 160

def nap(root, ten):
    b2.DATA = os.path.join(HERE, "..", root)
    return {k: b2.load_split(v, SIZE) for k, v in ten.items()}

def nen(x):
    """do sang trung binh cua vien anh 8 px -> trang / den / khac"""
    v = np.concatenate([x[:, :8].reshape(len(x), -1), x[:, -8:].reshape(len(x), -1), x[:, :, :8].reshape(len(x), -1), x[:, :, -8:].reshape(len(x), -1)], 1).mean(1)
    return np.where(v > 225, "trang", np.where(v < 70, "den", "khac"))

# LUU Y: da chay ngay 30/11 truoc khi bo cu cua SV2 bi bo; khong chay lai duoc nguyen ven.
KQ = {}
for ten_bo, root, ten in [("SV1", "Dataset_Clean_SV1", dict(train="train", val="val", test="test")), ("SV2", "Dataset_clean", dict(train="train", val="valid", test="test"))]:
    d = nap(root, ten)
    xtr, ytr, _ = d["train"]; xva, yva, _ = d["val"]; xte, yte, _ = d["test"]
    xa = np.concatenate([xtr, xva, xte]); ya = np.concatenate([ytr, yva, yte]); n = nen(xa)
    KQ[ten_bo] = dict(nen_theo_lop={c: {k: int(((ya == i) & (n == k)).sum()) for k in ("trang", "den", "khac")} for i, c in enumerate(b2.CLASSES)}, seeds=[])
    for seed in (42, 1, 2):
        tf.keras.backend.clear_session(); tf.keras.utils.set_random_seed(seed); b2.SEED = seed
        cw = {i: float(v) for i, v in enumerate(compute_class_weight("balanced", classes=np.arange(3), y=ytr))}
        model, base = b6.make_model("V2a035", SIZE)
        model.compile(tf.keras.optimizers.Adam(b6.LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        es = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=1000, restore_best_weights=True)
        model.fit(b2.dataset(xtr, ytr, True, cw), validation_data=b2.dataset(xva, yva, False), epochs=b6.EPOCHS, callbacks=[es], verbose=0)
        r = dict(seed=seed)
        x_rep = xtr[np.random.default_rng(seed).choice(len(xtr), 300, replace=False)]
        for kind in ("float32", "int8"):
            p = os.path.join(OUT, f"tmp_{kind}.tflite"); open(p, "wb").write(b2.to_tflite(model, x_rep, kind == "int8"))
            pv, _ = b2.run_tflite(p, xva); pt, _ = b2.run_tflite(p, xte)
            r[kind] = dict(val=b2.metrics(yva, pv), test=b2.metrics(yte, pt)); os.remove(p)
            if kind == "int8": dung = pt.argmax(1) == yte
        # do giong anh train: cosine cua dac trung ImageNet (base dong bang), anh test -> anh train gan nhat
        f = tf.keras.Sequential([tf.keras.layers.Rescaling(1 / 127.5, offset=-1), base, tf.keras.layers.GlobalAveragePooling2D()])
        ftr = f.predict(xtr, batch_size=128, verbose=0); fte = f.predict(xte, batch_size=128, verbose=0)
        ftr /= np.linalg.norm(ftr, axis=1, keepdims=True); fte /= np.linalg.norm(fte, axis=1, keepdims=True)
        S = fte @ ftr.T; nn = S.max(1); cung_lop = ytr[S.argmax(1)] == yte
        q = np.quantile(nn, [0.25, 0.5, 0.75])
        nhom = np.digitize(nn, q)
        r["theo_do_giong_train"] = [dict(nhom=["it giong nhat", "kha it", "kha giong", "giong nhat"][g], n=int((nhom == g).sum()), cos_tb=round(float(nn[nhom == g].mean()), 3), acc_int8=round(float(dung[nhom == g].mean()), 4)) for g in range(4)]
        r["cos_trung_vi"] = round(float(np.median(nn)), 3); r["ty_le_cos_tren_0.95"] = round(float((nn > 0.95).mean()), 3); r["ty_le_cos_tren_0.90"] = round(float((nn > 0.90).mean()), 3)
        r["acc_1NN_dac_trung_ImageNet"] = round(float(cung_lop.mean()), 4)
        KQ[ten_bo]["seeds"].append(r)
        print(ten_bo, seed, "f32", round(r["float32"]["test"]["accuracy"], 4), "int8", round(r["int8"]["test"]["accuracy"], 4), r["theo_do_giong_train"], r["cos_trung_vi"], r["ty_le_cos_tren_0.95"], r["acc_1NN_dac_trung_ImageNet"], flush=True)
    for kind in ("float32", "int8"):
        for sp in ("val", "test"):
            a = [s[kind][sp]["accuracy"] for s in KQ[ten_bo]["seeds"]]
            KQ[ten_bo][f"{kind}_{sp}"] = dict(tb=round(float(np.mean(a)), 4), min=round(min(a), 4), max=round(max(a), 4))
    json.dump(KQ, open(os.path.join(OUT, "huan_luyen_thu.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "seeds"} for k, v in KQ.items()}, indent=1, ensure_ascii=False))
