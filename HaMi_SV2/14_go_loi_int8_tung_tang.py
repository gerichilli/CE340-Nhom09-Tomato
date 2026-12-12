"""
CE340 - Nhom 09 - SV2 - Buoc 14: go loi int8 THEO TUNG TANG cho MobileNetV2 0.35 anh 96x96
(lam theo quy trinh go loi PTQ cua Nagel va cong su 2021, muc 3.7: sau khi biet loi do kich hoat,
 di tim tang nao gay loi roi sua dung cho do).

Buoc A: huan luyen lai mo hinh (seed 42) va luu ban Keras de cac buoc sau dung chung.
Buoc B: tf.lite.experimental.QuantizationDebugger -> sai so luong tu hoa cua TUNG tang (rmse / scale) tren 100 anh val.
Buoc C: giu lai dang so thuc (float) mot so tang nghi ngo, do lai accuracy val -> tang nao "chua" duoc loi.

Chay:  ~/.venvs/ce340/bin/python 14_go_loi_int8_tung_tang.py [V2a035_96]
Ket qua: ket_qua/go_loi_int8/<ten>/{mo_hinh.keras, sai_so_tung_tang.csv, giu_float.json}
"""
import os, sys, csv, json, tempfile, shutil, importlib.util
import numpy as np
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight

HERE = os.path.dirname(os.path.abspath(__file__))
def nap(ten, f):
    s = importlib.util.spec_from_file_location(ten, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
k6 = nap("k6", "06_khao_sat_thiet_bi_bien.py"); b2 = k6.b2
SEED = 42


def mo_hinh(ten):
    """Huan luyen (hoac nap lai) mo hinh Keras cua cau hinh `ten`. Tra ve model, du lieu."""
    cfg = k6.CONFIGS[ten]; size = cfg["size"]; out = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), "go_loi_int8", ten); os.makedirs(out, exist_ok=True)
    xtr, ytr, _ = b2.load_split("train", size); xva, yva, _ = b2.load_split("valid", size)
    p = os.path.join(out, "mo_hinh.weights.h5")
    tf.keras.backend.clear_session(); tf.keras.utils.set_random_seed(SEED); b2.SEED = SEED
    model, base = k6.make_model(cfg["arch"], size)
    if os.path.exists(p):
        model.load_weights(p)
    else:
        cw = {i: float(v) for i, v in enumerate(compute_class_weight("balanced", classes=np.arange(3), y=ytr))}
        model.compile(tf.keras.optimizers.Adam(k6.LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        model.fit(b2.dataset(xtr, ytr, True, cw), validation_data=b2.dataset(xva, yva, False), epochs=k6.EPOCHS, verbose=0)
        model.save_weights(p)
    return model, base, (xtr, ytr, xva, yva), out


def converter(model, x_rep):
    sm = tempfile.mkdtemp(); model.export(sm, verbose=False)
    c = tf.lite.TFLiteConverter.from_saved_model(sm)
    def rep():
        for i in range(len(x_rep)): yield [x_rep[i:i + 1].astype(np.float32)]
    c.optimizations = [tf.lite.Optimize.DEFAULT]; c.representative_dataset = rep
    return c, sm, rep


def acc_tflite(data, x, y):
    p = os.path.join(tempfile.gettempdir(), "gl14.tflite"); open(p, "wb").write(data)
    return float(b2.metrics(y, b2.run_tflite(p, x)[0])["accuracy"])


if __name__ == "__main__":
    ten = sys.argv[1] if len(sys.argv) > 1 else "V2a035_96"
    model, base, (xtr, ytr, xva, yva), out = mo_hinh(ten)
    x_rep = xtr[np.random.default_rng(SEED).choice(len(xtr), 300, replace=False)]
    acc_f = float((model.predict(xva.astype(np.float32), verbose=0).argmax(1) == yva).mean())
    c, sm, rep = converter(model, x_rep)
    def dbg_data():
        for i in range(100): yield [xva[i * 9:i * 9 + 1].astype(np.float32)]
    dbg = tf.lite.experimental.QuantizationDebugger(converter=c, debug_dataset=dbg_data)
    dbg.run()
    acc_q = acc_tflite(dbg.get_nondebug_quantized_model(), xva, yva)
    print(ten, "val float:", round(acc_f, 4), "| val luong tu hoa het:", round(acc_q, 4), flush=True)

    # B: sai so tung tang
    rows = []
    for name, st in dbg.layer_statistics.items():
        rows.append(dict(tang=name, **{k: float(v) for k, v in st.items()}))
    import io
    buf = io.StringIO(); dbg.layer_statistics_dump(buf); buf.seek(0)
    tab = list(csv.DictReader(buf))
    for r in tab:
        r["rmse_tren_scale"] = (float(r["mean_squared_error"]) ** 0.5) / float(r["scale"]) if float(r["scale"]) else 0.0
        r["khoang"] = 255 * float(r["scale"])
    with open(os.path.join(out, "sai_so_tung_tang.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tab[0].keys())); w.writeheader(); w.writerows(tab)
    print("so tang:", len(tab))
    for r in sorted(tab, key=lambda r: -r["rmse_tren_scale"])[:12]:
        print(f'  {r["op_name"]:18s} rmse/scale={r["rmse_tren_scale"]:.2f}  khoang={r["khoang"]:.1f}  {r["tensor_name"][-70:]}')
    print("  -- khoang gia tri lon nhat --")
    for r in sorted(tab, key=lambda r: -r["khoang"])[:8]:
        print(f'  {r["op_name"]:18s} khoang={r["khoang"]:.1f} rmse/scale={r["rmse_tren_scale"]:.2f}  {r["tensor_name"][-70:]}')

    # C: giu float lan luot: k tang dau / k tang cuoi / tung nhom nghi ngo
    ten_tang = [r["tensor_name"] for r in tab]; kq = dict(val_float=acc_f, val_int8_het=acc_q, so_tang=len(tab), giu_float={})
    def thu(nhan, ds):
        o = tf.lite.experimental.QuantizationDebugOptions(denylisted_nodes=ds)
        d = tf.lite.experimental.QuantizationDebugger(converter=c, debug_dataset=dbg_data, debug_options=o)
        a = acc_tflite(d.get_nondebug_quantized_model(), xva, yva); kq["giu_float"][nhan] = dict(so_tang=len(ds), val=a)
        print(f"  giu float {nhan:28s} ({len(ds):3d} tang) -> val {a:.4f}", flush=True)
        json.dump(kq, open(os.path.join(out, "giu_float.json"), "w"), indent=1)
    n = len(ten_tang)
    for k in (1, 2, 3, 5, 10, 20):
        thu(f"{k} tang dau", ten_tang[:k])
    for k in (1, 2, 3, 5, 10, 20):
        thu(f"{k} tang cuoi", ten_tang[-k:])
    top = [r["tensor_name"] for r in sorted(tab, key=lambda r: -r["rmse_tren_scale"])]
    for k in (1, 3, 5, 10):
        thu(f"{k} tang sai so lon nhat", top[:k])
    shutil.rmtree(sm, ignore_errors=True); print("XONG-14")
