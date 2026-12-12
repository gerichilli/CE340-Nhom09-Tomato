"""
CE340 - Nhom 09 - SV2 (Vu Thi Ha Mi) - Buoc 2: huan luyen MobileNetV2 (transfer learning),
xuat hai phien ban float32 va int8 (TFLite), danh gia tren tap kiem dinh va kiem tra.

Chay:  ~/.venvs/ce340/bin/python 02_huan_luyen_mobilenetv2.py            (chay het cac cau hinh)
       ~/.venvs/ce340/bin/python 02_huan_luyen_mobilenetv2.py C2 C5      (chi chay vai cau hinh)

Cau hinh mo phong khoi "Transfer Learning (Images)" cua Edge Impulse:
  MobileNetV2 (trong so ImageNet) -> lop Dense 16 no-ron -> Dropout 0.1 -> Softmax 3 lop,
  Adam, batch 32, tang cuong du lieu chi tren tap huan luyen, co the fine-tune 65% lop cuoi
  voi learning rate 0.000045 (giong ma "expert mode" cua Edge Impulse).
"""
import os, sys, json, time, csv, shutil, tempfile
import numpy as np
from PIL import Image

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
from sklearn.utils.class_weight import compute_class_weight
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", os.environ.get("DS", "Dataset_clean"))
OUT = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), "huan_luyen")
CLASSES = ["Ripe", "Rotten", "Unripe"]
SPLIT_DIR = {"valid": "val"}      # bo du lieu SV1 lam sach dat ten thu muc kiem dinh la "val"
SEED = 42
BATCH = 32
QUICK = os.environ.get("QUICK") == "1"

# ten: (kich thuoc anh, alpha, learning rate, so epoch, so epoch fine-tune)
CONFIGS = {
    "C1": dict(size=96,  alpha=0.35, lr=5e-4, epochs=10, ft=0),
    "C2": dict(size=96,  alpha=0.35, lr=5e-4, epochs=20, ft=0),    # mac dinh cua Edge Impulse
    "C3": dict(size=96,  alpha=0.35, lr=5e-3, epochs=20, ft=0),
    "C4": dict(size=96,  alpha=0.35, lr=5e-4, epochs=20, ft=10),
    "C5": dict(size=160, alpha=0.35, lr=5e-4, epochs=20, ft=0),
    "C6": dict(size=160, alpha=0.35, lr=5e-4, epochs=20, ft=10),
    "C7": dict(size=96,  alpha=0.5,  lr=5e-4, epochs=20, ft=0),
}


def load_split(split, size):
    xs, ys, names = [], [], []
    for ci, cl in enumerate(CLASSES):
        d = os.path.join(DATA, SPLIT_DIR.get(split, split), cl)
        for f in sorted(os.listdir(d)):
            if f.startswith("."):
                continue
            im = Image.open(os.path.join(d, f)).convert("RGB")
            w, h = im.size; c = min(w, h); l, t = (w - c) // 2, (h - c) // 2      # cat vuong o giua (anh vuong thi khong doi)
            xs.append(np.asarray(im.crop((l, t, l + c, t + c)).resize((size, size), Image.BILINEAR)))
            ys.append(ci); names.append(f"{cl}/{f}")
    return np.stack(xs).astype(np.uint8), np.array(ys), names


def make_model(size, alpha):
    base = tf.keras.applications.MobileNetV2(input_shape=(size, size, 3), alpha=alpha,
                                             include_top=False, weights="imagenet")
    base.trainable = False
    inp = tf.keras.Input((size, size, 3), name="image")           # anh RGB 0..255
    x = tf.keras.layers.Rescaling(1 / 127.5, offset=-1)(inp)       # chuan hoa ve [-1, 1]
    x = base(x, training=False)                                    # BatchNorm luon o che do suy luan
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(16, activation="relu")(x)
    x = tf.keras.layers.Dropout(0.1)(x)
    out = tf.keras.layers.Dense(len(CLASSES), activation="softmax")(x)
    return tf.keras.Model(inp, out), base


augment = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal_and_vertical"),
    tf.keras.layers.RandomRotation(0.1),
    tf.keras.layers.RandomZoom(0.15),
    tf.keras.layers.RandomBrightness(0.15, value_range=(0, 255)),
])


def dataset(x, y, train, cw=None):
    y = y.astype(np.int32)
    w = np.array([cw[int(v)] for v in y], dtype=np.float32) if cw else np.ones(len(y), np.float32)
    ds = tf.data.Dataset.from_tensor_slices((x, y, w))
    if train:
        ds = ds.shuffle(len(x), seed=SEED, reshuffle_each_iteration=True)
    ds = ds.batch(BATCH).map(lambda a, b, c: (tf.cast(a, tf.float32), b, c))
    if train:
        ds = ds.map(lambda a, b, c: (augment(a, training=True), b, c), num_parallel_calls=tf.data.AUTOTUNE)
    return ds.prefetch(tf.data.AUTOTUNE)


def to_tflite(model, x_rep, int8):
    sm = tempfile.mkdtemp()                       # xuat SavedModel roi chuyen sang TFLite
    model.export(sm, verbose=False)
    conv = tf.lite.TFLiteConverter.from_saved_model(sm)
    if int8:
        def rep():
            for i in range(len(x_rep)):
                yield [x_rep[i:i + 1].astype(np.float32)]
        conv.optimizations = [tf.lite.Optimize.DEFAULT]
        conv.representative_dataset = rep
        conv.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
        conv.inference_input_type = tf.int8
        conv.inference_output_type = tf.int8
    data = conv.convert()
    shutil.rmtree(sm, ignore_errors=True)
    return data


def run_tflite(path, x):
    it = tf.lite.Interpreter(model_path=path, num_threads=1)
    it.allocate_tensors()
    i, o = it.get_input_details()[0], it.get_output_details()[0]
    probs, times = [], []
    for k in range(len(x)):
        a = x[k:k + 1].astype(np.float32)
        if i["dtype"] == np.int8:
            s, z = i["quantization"]
            a = np.clip(np.round(a / s + z), -128, 127).astype(np.int8)
        it.set_tensor(i["index"], a)
        t = time.perf_counter(); it.invoke(); times.append((time.perf_counter() - t) * 1000)
        p = it.get_tensor(o["index"])[0]
        if o["dtype"] == np.int8:
            s, z = o["quantization"]
            p = (p.astype(np.float32) - z) * s
        probs.append(p)
    return np.array(probs), float(np.median(times[5:]))


def metrics(y, probs):
    pred = probs.argmax(1)
    rep = classification_report(y, pred, target_names=CLASSES, output_dict=True, zero_division=0)
    return dict(accuracy=float(accuracy_score(y, pred)), macro_f1=float(f1_score(y, pred, average="macro")),
                per_class={c: {m: float(rep[c][m]) for m in ("precision", "recall", "f1-score")} for c in CLASSES},
                confusion_matrix=confusion_matrix(y, pred).tolist())


def plot_cm(cm, title, path):
    cm = np.array(cm)
    fig, ax = plt.subplots(figsize=(4.2, 3.8))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(3), CLASSES); ax.set_yticks(range(3), CLASSES)
    ax.set_xlabel("Du doan"); ax.set_ylabel("Nhan that"); ax.set_title(title, fontsize=10)
    for a in range(3):
        for b in range(3):
            ax.text(b, a, cm[a, b], ha="center", va="center", color="white" if cm[a, b] > cm.max() / 2 else "black")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def run(name, cfg):
    tf.keras.utils.set_random_seed(SEED)
    out = os.path.join(OUT, name); os.makedirs(out, exist_ok=True)
    size = cfg["size"]
    xtr, ytr, _ = load_split("train", size)
    xva, yva, _ = load_split("valid", size)
    xte, yte, nte = load_split("test", size)
    if QUICK:
        xtr, ytr = xtr[::10], ytr[::10]
    cw = {i: float(v) for i, v in enumerate(compute_class_weight("balanced", classes=np.arange(3), y=ytr))}
    model, base = make_model(size, cfg["alpha"])
    dtr, dva = dataset(xtr, ytr, True, cw), dataset(xva, yva, False)
    keep_best = lambda: tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=1000, restore_best_weights=True)

    t0 = time.time()
    model.compile(tf.keras.optimizers.Adam(cfg["lr"]), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    ep = 1 if QUICK else cfg["epochs"]
    h = model.fit(dtr, validation_data=dva, epochs=ep, callbacks=[keep_best()], verbose=2)
    hist = {k: list(v) for k, v in h.history.items()}
    if cfg["ft"]:
        base.trainable = True
        cut = int(np.ceil(len(base.layers) * 0.35))                 # fine-tune 65% lop cuoi
        for layer in base.layers[:cut]:
            layer.trainable = False
        model.compile(tf.keras.optimizers.Adam(4.5e-5), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
        h2 = model.fit(dtr, validation_data=dva, epochs=1 if QUICK else cfg["ft"],
                       callbacks=[keep_best()], verbose=2)
        for k, v in h2.history.items():
            hist[k] += list(v)
    train_s = time.time() - t0

    with open(os.path.join(out, "history.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["epoch"] + list(hist))
        for e in range(len(hist["loss"])):
            w.writerow([e + 1] + [round(hist[k][e], 5) for k in hist])
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    for a, k, t in ((ax[0], "accuracy", "Accuracy"), (ax[1], "loss", "Loss")):
        a.plot(range(1, len(hist[k]) + 1), hist[k], label="train"); a.plot(range(1, len(hist[k]) + 1), hist["val_" + k], label="validation")
        if cfg["ft"]:
            a.axvline(ep + 0.5, color="gray", ls="--", lw=1)
        a.set_title(f"{t} - {name}"); a.set_xlabel("epoch"); a.legend()
    fig.tight_layout(); fig.savefig(os.path.join(out, "curves.png"), dpi=150); plt.close(fig)

    res = dict(name=name, **cfg, params=int(model.count_params()), train_seconds=round(train_s, 1),
               n_train=int(len(xtr)), n_valid=int(len(xva)), n_test=int(len(xte)), class_weight={CLASSES[k]: round(float(v), 3) for k, v in cw.items()})
    rng = np.random.default_rng(SEED)
    x_rep = xtr[rng.choice(len(xtr), min(300, len(xtr)), replace=False)]
    for kind in ("float32", "int8"):
        p = os.path.join(out, f"model_{kind}.tflite")
        open(p, "wb").write(to_tflite(model, x_rep, kind == "int8"))
        pv, _ = run_tflite(p, xva)
        pt, lat = run_tflite(p, xte)
        res[kind] = dict(size_kb=round(os.path.getsize(p) / 1024, 1), latency_ms_mac_1thread=round(lat, 2),
                         valid=metrics(yva, pv), test=metrics(yte, pt))
        plot_cm(res[kind]["test"]["confusion_matrix"], f"{name} {kind} - tap kiem tra", os.path.join(out, f"cm_{kind}.png"))
        with open(os.path.join(out, f"du_doan_test_{kind}.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["file", "nhan_that", "du_doan", "do_tin_cay"] + CLASSES)
            for n, y, pr in zip(nte, yte, pt):
                w.writerow([n, CLASSES[y], CLASSES[pr.argmax()], round(float(pr.max()), 4)] + [round(float(v), 4) for v in pr])
    json.dump(res, open(os.path.join(out, "metrics.json"), "w"), indent=2)
    print(f"== {name}: val float {res['float32']['valid']['accuracy']:.4f} | test float {res['float32']['test']['accuracy']:.4f} "
          f"int8 {res['int8']['test']['accuracy']:.4f} | {res['float32']['size_kb']} / {res['int8']['size_kb']} KB", flush=True)
    return res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    todo = [a for a in sys.argv[1:] if a in CONFIGS] or list(CONFIGS)
    for n in ([] if os.environ.get("CHI_TONG_HOP") == "1" else todo):
        run(n, CONFIGS[n])
    # tong hop tat ca cau hinh da chay, chon cau hinh theo TAP KIEM DINH (khong nhin tap kiem tra)
    allr = [json.load(open(os.path.join(OUT, n, "metrics.json"))) for n in CONFIGS if os.path.exists(os.path.join(OUT, n, "metrics.json"))]
    # ca hai phien ban deu phai dung duoc -> lay accuracy kiem dinh THAP HON trong hai ban float32 / int8
    diem = lambda r: min(r["float32"]["valid"]["accuracy"], r["int8"]["valid"]["accuracy"])
    # Chenh lech duoi 1 diem phan tram nam trong dao dong giua cac seed (xem khao sat 3 seed, buoc 6),
    # nen trong cac cau hinh cach diem cao nhat khong qua 0.01 thi chon cau hinh don gian nhat:
    # khong fine-tune truoc, roi file nho hon, roi huan luyen nhanh hon.
    DUNG_SAI = 0.01
    top = max(diem(r) for r in allr)
    best = min((r for r in allr if diem(r) >= top - DUNG_SAI), key=lambda r: (r["ft"] > 0, r["float32"]["size_kb"], r["train_seconds"]))
    json.dump(dict(dung_sai=DUNG_SAI, diem_cao_nhat=max(allr, key=diem)["name"], duoc_chon=best["name"],
                   diem={r["name"]: round(diem(r), 4) for r in allr}), open(os.path.join(OUT, "cach_chon.json"), "w"), indent=1)
    with open(os.path.join(OUT, "tong_hop.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cau_hinh", "anh", "alpha", "lr", "epoch", "fine_tune", "val_acc_f32", "val_acc_int8", "test_acc_f32", "test_acc_int8",
                    "test_f1_f32", "test_f1_int8", "kb_f32", "kb_int8", "ms_f32", "ms_int8", "phut_train", "chon"])
        for r in allr:
            w.writerow([r["name"], r["size"], r["alpha"], r["lr"], r["epochs"], r["ft"]] +
                       [round(r[k][s]["accuracy"], 4) for s in ("valid", "test") for k in ("float32", "int8")] +
                       [round(r[k]["test"]["macro_f1"], 4) for k in ("float32", "int8")] +
                       [r[k]["size_kb"] for k in ("float32", "int8")] + [r[k]["latency_ms_mac_1thread"] for k in ("float32", "int8")] +
                       [round(r["train_seconds"] / 60, 1), "x" if r is best else ""])
    md = os.path.join(HERE, os.environ.get("MH", "mo_hinh")); os.makedirs(md, exist_ok=True)
    for kind in ("float32", "int8"):
        shutil.copy2(os.path.join(OUT, best["name"], f"model_{kind}.tflite"), os.path.join(md, f"tomato_mobilenetv2_{kind}.tflite"))
    open(os.path.join(md, "labels.txt"), "w").write("\n".join(CLASSES) + "\n")
    json.dump(best, open(os.path.join(md, "cau_hinh_duoc_chon.json"), "w"), indent=2)
    print("Cau hinh duoc chon:", best["name"])
