"""
CE340 - Nhom 09 - SV2 (Vu Thi Ha Mi) - Buoc 6: khao sat chon mo hinh cho THIET BI BIEN.

Cau hoi: cau hinh nao RE NHAT (it phep tinh, file nho, chay nhanh tren CPU) ma ban int8 van dat muc tieu 90%?

Chay:  ~/.venvs/ce340/bin/python 06_khao_sat_thiet_bi_bien.py              (chay het, bo qua lan da co ket qua)
       ~/.venvs/ce340/bin/python 06_khao_sat_thiet_bi_bien.py V2a035_96     (chi vai cau hinh)
       ~/.venvs/ce340/bin/python 06_khao_sat_thiet_bi_bien.py --tong-hop    (chi do do tre + tong hop lai)

Luoi khao sat: 4 kien truc x 3 kich thuoc anh x 3 seed
  MobileNetV2 alpha 0.35 / 0.5, MobileNetV3 Small, MobileNetV3 Small "minimalistic" (bo hard-swish va SE)
  anh 96 / 128 / 160.  Cung du lieu, cung cach chia, cung lop dau ra va tham so nhu buoc 2 (20 epoch, lr 0.0005).

Moi lan chay ghi: accuracy float32 / int8 (kiem dinh, kiem tra), dung luong file, so phep nhan-cong (MAC),
uoc tinh RAM kich hoat lon nhat cua ban int8. Do tre do rieng o cuoi (1 luong CPU) de khong bi anh huong boi viec huan luyen.
"""
import os, sys, json, time, csv, importlib.util
import numpy as np

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b2", os.path.join(HERE, "02_huan_luyen_mobilenetv2.py"))
b2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b2)      # dung lai ham cua buoc 2

OUT = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), os.environ.get("OUT_DIR", "thiet_bi_bien"))
CLASSES = b2.CLASSES
SEEDS = [42, 1, 2]
SIZES = [96, 128, 160]
LR, EPOCHS = 5e-4, 20
QUICK = os.environ.get("QUICK") == "1"
MUC_TIEU = 0.90

ARCH = {
    "V2a035": dict(ten="MobileNetV2 0.35", ho="v2", alpha=0.35),
    "V2a050": dict(ten="MobileNetV2 0.5", ho="v2", alpha=0.5),
    "V3S":    dict(ten="MobileNetV3 Small", ho="v3", alpha=1.0, mini=False),
    "V3Smin": dict(ten="MobileNetV3 Small minimalistic", ho="v3", alpha=1.0, mini=True),
}
CONFIGS = {f"{a}_{s}": dict(arch=a, size=s) for a in ARCH for s in SIZES}


def make_model(arch, size):
    a = ARCH[arch]
    inp = tf.keras.Input((size, size, 3), name="image")              # anh RGB 0..255
    if a["ho"] == "v2":
        base = tf.keras.applications.MobileNetV2(input_shape=(size, size, 3), alpha=a["alpha"],
                                                 include_top=False, weights="imagenet")
        x = tf.keras.layers.Rescaling(1 / 127.5, offset=-1)(inp)
    else:                                                            # MobileNetV3 tu chuan hoa ben trong
        base = tf.keras.applications.MobileNetV3Small(input_shape=(size, size, 3), alpha=a["alpha"],
                                                      minimalistic=a["mini"], include_top=False,
                                                      weights="imagenet", include_preprocessing=True)
        x = inp
    base.trainable = False
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(16, activation="relu")(x)
    x = tf.keras.layers.Dropout(0.1)(x)
    out = tf.keras.layers.Dense(len(CLASSES), activation="softmax")(x)
    return tf.keras.Model(inp, out), base


def count_macs(model):
    """So phep nhan-cong cua cac lop tich chap va Dense (don vi do chi phi tinh toan, khong phu thuoc may)."""
    total = 0
    for l in model.layers:
        if isinstance(l, tf.keras.Model):
            total += count_macs(l)
        elif isinstance(l, tf.keras.layers.DepthwiseConv2D):
            _, h, w, c = l.output.shape
            total += h * w * c * l.kernel_size[0] * l.kernel_size[1]
        elif isinstance(l, tf.keras.layers.Conv2D):
            _, h, w, c = l.output.shape
            cin = l.input.shape[-1]
            total += h * w * c * l.kernel_size[0] * l.kernel_size[1] * cin // l.groups
        elif isinstance(l, tf.keras.layers.Dense):
            total += l.input.shape[-1] * l.units
    return int(total)


def peak_activation_kb(path):
    """Uoc tinh RAM kich hoat lon nhat: max qua cac phep tinh cua (tong kich thuoc dau vao + dau ra).
    Chi la uoc tinh tho (khong tinh nhanh tat, bo dem), dung de so sanh tuong doi giua cac cau hinh."""
    try:
        it = tf.lite.Interpreter(model_path=path); it.allocate_tensors()
        td = {t["index"]: t for t in it.get_tensor_details()}
        ops = it._get_ops_details()
        produced = {o for op in ops for o in op["outputs"]} | {d["index"] for d in it.get_input_details()}
        nbytes = lambda i: int(np.prod(td[i]["shape"])) * np.dtype(td[i]["dtype"]).itemsize if i in td and len(td[i]["shape"]) else 0
        peak = max(sum(nbytes(i) for i in set(op["inputs"]) if i in produced) + sum(nbytes(o) for o in op["outputs"]) for op in ops)
        return round(peak / 1024, 1)
    except Exception as e:                                           # API noi bo, co the doi theo phien ban
        print("  (khong uoc tinh duoc RAM:", e, ")")
        return None


def run(name, seed):
    cfg = CONFIGS[name]
    out = os.path.join(OUT, f"{name}_s{seed}")
    if os.path.exists(os.path.join(out, "metrics.json")):
        return
    os.makedirs(out, exist_ok=True)
    tf.keras.backend.clear_session()
    tf.keras.utils.set_random_seed(seed)
    b2.SEED = seed                                                   # thu tu xao tron du lieu theo seed
    size = cfg["size"]
    xtr, ytr, _ = b2.load_split("train", size)
    xva, yva, _ = b2.load_split("valid", size)
    xte, yte, _ = b2.load_split("test", size)
    if QUICK:
        xtr, ytr = xtr[::10], ytr[::10]
    cw = {i: float(v) for i, v in enumerate(compute_class_weight("balanced", classes=np.arange(3), y=ytr))}
    model, base = make_model(cfg["arch"], size)
    es = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=1000, restore_best_weights=True)
    model.compile(tf.keras.optimizers.Adam(LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    t0 = time.time()
    model.fit(b2.dataset(xtr, ytr, True, cw), validation_data=b2.dataset(xva, yva, False),
              epochs=1 if QUICK else EPOCHS, callbacks=[es], verbose=0)
    res = dict(name=name, seed=seed, arch=cfg["arch"], ten=ARCH[cfg["arch"]]["ten"], size=size,
               params=int(model.count_params()), macs=count_macs(model), train_seconds=round(time.time() - t0, 1))
    x_rep = xtr[np.random.default_rng(seed).choice(len(xtr), min(300, len(xtr)), replace=False)]
    for kind in ("float32", "int8"):
        p = os.path.join(out, f"model_{kind}.tflite")
        open(p, "wb").write(b2.to_tflite(model, x_rep, kind == "int8"))
        pv, _ = b2.run_tflite(p, xva)
        pt, _ = b2.run_tflite(p, xte)
        res[kind] = dict(size_kb=round(os.path.getsize(p) / 1024, 1), ram_kb_uoc_tinh=peak_activation_kb(p),
                         valid=b2.metrics(yva, pv), test=b2.metrics(yte, pt))
    json.dump(res, open(os.path.join(out, "metrics.json"), "w"), indent=2)
    print(f"== {name} seed {seed}: test float {res['float32']['test']['accuracy']:.4f} int8 {res['int8']['test']['accuracy']:.4f} "
          f"| {res['int8']['size_kb']} KB | {res['macs'] / 1e6:.1f} M MAC | {res['train_seconds']:.0f}s", flush=True)


def latency_ms(path, n=300, rounds=3):
    """Trung vi thoi gian 1 lan suy luan, 1 luong CPU. Lay gia tri tot nhat trong vai vong de giam nhieu."""
    it = tf.lite.Interpreter(model_path=path, num_threads=1); it.allocate_tensors()
    i = it.get_input_details()[0]
    rng = np.random.default_rng(0)
    a = rng.integers(0, 256, i["shape"]).astype(np.float32)
    a = (a - 128).astype(np.int8) if i["dtype"] == np.int8 else a
    best = 1e9
    for _ in range(rounds):
        ts = []
        for k in range(n):
            it.set_tensor(i["index"], a)
            t = time.perf_counter(); it.invoke(); ts.append((time.perf_counter() - t) * 1000)
        best = min(best, float(np.median(ts[20:])))
    return round(best, 3)


def tong_hop():
    rows = []
    for name, cfg in CONFIGS.items():
        rs = [json.load(open(os.path.join(OUT, f"{name}_s{s}", "metrics.json"))) for s in SEEDS
              if os.path.exists(os.path.join(OUT, f"{name}_s{s}", "metrics.json"))]
        if not rs:
            continue
        acc = lambda kind, sp: np.array([r[kind][sp]["accuracy"] for r in rs])
        f1 = lambda kind: np.array([r[kind]["test"]["macro_f1"] for r in rs])
        p0 = os.path.join(OUT, f"{name}_s{rs[0]['seed']}")
        row = dict(cau_hinh=name, kien_truc=rs[0]["ten"], anh=cfg["size"], so_seed=len(rs),
                   tham_so=rs[0]["params"], mac_trieu=round(rs[0]["macs"] / 1e6, 1),
                   kb_f32=rs[0]["float32"]["size_kb"], kb_int8=rs[0]["int8"]["size_kb"],
                   ram_kb_f32=rs[0]["float32"]["ram_kb_uoc_tinh"], ram_kb_int8=rs[0]["int8"]["ram_kb_uoc_tinh"],
                   ms_f32=latency_ms(os.path.join(p0, "model_float32.tflite")),
                   ms_int8=latency_ms(os.path.join(p0, "model_int8.tflite")))
        for kind, k in (("float32", "f32"), ("int8", "int8")):
            for sp, s in (("valid", "val"), ("test", "test")):
                a = acc(kind, sp)
                row[f"{s}_{k}_tb"] = round(float(a.mean()), 4); row[f"{s}_{k}_min"] = round(float(a.min()), 4)
                row[f"{s}_{k}_max"] = round(float(a.max()), 4)
            row[f"f1_{k}_tb"] = round(float(f1(kind).mean()), 4)
        row["tut_int8_diem"] = round((row["test_f32_tb"] - row["test_int8_tb"]) * 100, 2)
        # dat = ban int8 dat muc tieu tren tap KIEM DINH o MOI seed (khong nhin tap kiem tra khi chon)
        row["dat_muc_tieu"] = "x" if row["val_int8_min"] >= MUC_TIEU else ""
        rows.append(row)
        print(f"{name:12s} test f32 {row['test_f32_tb']:.4f} int8 {row['test_int8_tb']:.4f} "
              f"[{row['test_int8_min']:.3f}-{row['test_int8_max']:.3f}] {row['kb_int8']} KB {row['ms_int8']} ms {row['mac_trieu']} M MAC", flush=True)
    if not rows:
        return
    # khuyen nghi: trong cac cau hinh dat muc tieu, lay cau hinh int8 nhanh nhat (hoa thi lay file nho hon)
    ok = [r for r in rows if r["dat_muc_tieu"]]
    for r in rows:
        r["khuyen_nghi"] = ""
    if ok:
        min(ok, key=lambda r: (r["ms_int8"], r["kb_int8"]))["khuyen_nghi"] = "nhanh nhat"
        min(ok, key=lambda r: (r["kb_int8"], r["ms_int8"]))["khuyen_nghi"] += " nho nhat"
    with open(os.path.join(OUT, "tong_hop.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    json.dump(rows, open(os.path.join(OUT, "tong_hop.json"), "w"), ensure_ascii=False, indent=2)

    # do thi danh doi: accuracy int8 theo do tre va theo dung luong
    col = {"V2a035": "#1f77b4", "V2a050": "#17becf", "V3S": "#d62728", "V3Smin": "#ff7f0e"}
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for a, xk, xl in ((ax[0], "ms_int8", "Do tre int8, 1 luong CPU may tinh (ms)"), (ax[1], "kb_int8", "Dung luong file int8 (KB)")):
        for arch in ARCH:
            rr = sorted([r for r in rows if r["cau_hinh"].startswith(arch + "_")], key=lambda r: r["anh"])
            if not rr:
                continue
            y = [r["test_int8_tb"] * 100 for r in rr]
            err = [[(r["test_int8_tb"] - r["test_int8_min"]) * 100 for r in rr], [(r["test_int8_max"] - r["test_int8_tb"]) * 100 for r in rr]]
            a.errorbar([r[xk] for r in rr], y, yerr=err, marker="o", capsize=3, color=col[arch], label=ARCH[arch]["ten"])
            for r, yy in zip(rr, y):
                a.annotate(str(r["anh"]), (r[xk], yy), textcoords="offset points", xytext=(5, -11), fontsize=8, color=col[arch])
        a.axhline(MUC_TIEU * 100, color="gray", ls="--", lw=1)
        a.set_xlabel(xl); a.set_ylabel("Accuracy int8 tren tap kiem tra (%)"); a.grid(alpha=0.3)
    ax[0].legend(fontsize=8, loc="lower right")
    fig.suptitle("Danh doi do chinh xac int8 - chi phi (so ben canh diem la kich thuoc anh; thanh doc la min-max qua cac seed)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "danh_doi_int8.png"), dpi=150); plt.close(fig)

    # do thi float32 so voi int8 theo kich thuoc anh
    fig, ax = plt.subplots(1, len(ARCH), figsize=(3.2 * len(ARCH), 3.4), sharey=True)
    for a, arch in zip(ax, ARCH):
        rr = sorted([r for r in rows if r["cau_hinh"].startswith(arch + "_")], key=lambda r: r["anh"])
        if rr:
            xs = [r["anh"] for r in rr]
            a.plot(xs, [r["test_f32_tb"] * 100 for r in rr], marker="o", label="float32")
            a.plot(xs, [r["test_int8_tb"] * 100 for r in rr], marker="s", label="int8")
            a.fill_between(xs, [r["test_int8_min"] * 100 for r in rr], [r["test_int8_max"] * 100 for r in rr], alpha=0.2, color="C1")
        a.axhline(MUC_TIEU * 100, color="gray", ls="--", lw=1)
        a.set_title(ARCH[arch]["ten"], fontsize=9); a.set_xticks(SIZES); a.set_xlabel("Kich thuoc anh"); a.grid(alpha=0.3)
    ax[0].set_ylabel("Accuracy tap kiem tra (%)"); ax[0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "float32_vs_int8.png"), dpi=150); plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    args = sys.argv[1:]
    if "--tong-hop" not in args:
        todo = [a for a in args if a in CONFIGS] or list(CONFIGS)
        for seed in (SEEDS[:1] if QUICK else SEEDS):                 # chay het seed dau truoc de som co ket qua
            for n in todo:
                run(n, seed)
    tong_hop()
