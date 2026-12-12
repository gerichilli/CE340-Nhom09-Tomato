"""
CE340 - Nhom 09 - SV2 - Buoc 19: huan luyen lai tren bo du lieu v2 (../Dataset_v2, SV1 bo sung ngay 11/12)
va so voi mo hinh cu (huan luyen tren ../Dataset_clean).

Ly do co bo v2: mo hinh cu doan qua CHIN tren NEN TOI thanh qua HONG. Bo v2 them anh (dac biet Ripe nen toi), can bang 3 lop.

KHONG ghi de ket qua cu: buoc nay ghi vao ket_qua_v2/so_voi_ban_cu/ (mo_hinh_v2/ la goi ban giao, do buoc 18 tao).

Luu y ve tap kiem tra: bo v2 CHIA LAI tu dau, nen
  - 671 / 973 anh kiem tra cu nam trong tap huan luyen v2  -> KHONG cham mo hinh moi tren tap kiem tra cu;
  - 831 / 1426 anh kiem tra v2 la anh mo hinh cu da hoc     -> KHONG so mo hinh cu tren ca tap kiem tra v2.
  So sanh cu - moi chi lam tren "tap sach": anh kiem tra v2 ma KHONG nam trong train / val cua bo cu (595 anh).

Cach huan luyen giong buoc 6 va 15 (MobileNetV2 0.35, mang nen dong bang, 20 epoch, lr 0.0005), xuat 3 ban:
float32, int8, int8 da huan luyen lai lop dau ra (int8_sua). Anh khong vuong duoc CAT VUONG O GIUA roi moi co
(dung quy uoc dau vao da giao cho SV3); voi anh vuong 224x224 cua bo cu thi khong khac gi.

Chay:  ~/.venvs/ce340/bin/python 19_huan_luyen_dataset_v2.py [V2a035_96 V2a035_160]
"""
import os, sys, json, csv, hashlib, tempfile, importlib.util
import numpy as np
from PIL import Image
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight

HERE = os.path.dirname(os.path.abspath(__file__))
def nap(ten, f):
    s = importlib.util.spec_from_file_location(ten, os.path.join(HERE, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
k6 = nap("k6", "06_khao_sat_thiet_bi_bien.py"); b2 = k6.b2
V2 = os.path.join(HERE, "..", "Dataset_v2"); CU = os.path.join(HERE, "..", "Dataset_clean")
OUT = os.path.join(HERE, "ket_qua_v2", "so_voi_ban_cu"); MD = os.path.join(OUT, "mo_hinh"); MD_CU = os.path.join(HERE, "mo_hinh", "ung_vien_thiet_bi_bien")
os.makedirs(OUT, exist_ok=True); os.makedirs(MD, exist_ok=True)
CL = b2.CLASSES; SEED = 42; SO_BAN_TANG_CUONG = 2; NGUONG_TOI = 85
QUICK = os.environ.get("QUICK") == "1"


def liet_ke(goc, split):
    r = []
    for ci, cl in enumerate(CL):
        d = os.path.join(goc, split, cl)
        r += [(os.path.join(d, f), ci, f"{cl}/{f}") for f in sorted(os.listdir(d)) if not f.startswith(".")]
    return r

def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

def cat_vuong(im):
    w, h = im.size; c = min(w, h); l, t = (w - c) // 2, (h - c) // 2
    return im.crop((l, t, l + c, t + c))

def vien_toi(im):
    """Nen toi = trung vi do sang cua vien anh (8/64 moi canh) duoi NGUONG_TOI. Cach do tho, chi de chia nhom."""
    a = np.asarray(im.resize((64, 64)), dtype=np.float32) @ np.array([.299, .587, .114], dtype=np.float32)
    v = np.concatenate([a[:8].ravel(), a[-8:].ravel(), a[:, :8].ravel(), a[:, -8:].ravel()])
    return bool(np.median(v) < NGUONG_TOI)

def doc(ds, size):
    xs = [np.asarray(cat_vuong(Image.open(p).convert("RGB")).resize((size, size), Image.BILINEAR)) for p, _, _ in ds]
    return np.stack(xs).astype(np.uint8), np.array([y for _, y, _ in ds])


def tflite(model, x_rep, int8):
    return b2.to_tflite(model, x_rep, int8)

def chay(data_hoac_path, x):
    if isinstance(data_hoac_path, bytes):
        p = os.path.join(tempfile.gettempdir(), "m19.tflite"); open(p, "wb").write(data_hoac_path)
    else:
        p = data_hoac_path
    return b2.run_tflite(p, x)[0]

def diem(y, pred, chon):
    """accuracy + recall tung lop tren nhom anh duoc chon (mask)."""
    y, pred = y[chon], pred[chon]
    r = dict(n=int(len(y)), accuracy=float((y == pred).mean()) if len(y) else None)
    for ci, cl in enumerate(CL):
        m = y == ci
        r[cl] = dict(n=int(m.sum()), dung=int((pred[m] == ci).sum()),
                     doan_thanh={CL[k]: int((pred[m] == k).sum()) for k in range(3)})
    return r


# ---- nhom anh trong tap kiem tra v2 ----
tr, va, te = liet_ke(V2, "train"), liet_ke(V2, "val"), liet_ke(V2, "test")
if QUICK: tr, va, te = tr[::20], va[::10], te[::4]
cu_hoc = {md5(p) for s in ("train", "val") for p, _, _ in liet_ke(CU, s)}       # anh mo hinh cu da thay khi hoc / chon
cu_test = {md5(p) for p, _, _ in liet_ke(CU, "test")}
h_te = [md5(p) for p, _, _ in te]
toi = np.array([vien_toi(Image.open(p).convert("RGB")) for p, _, _ in te])
sach = np.array([h not in cu_hoc for h in h_te])                                # mo hinh cu chua thay
moi = np.array([h not in cu_hoc and h not in cu_test for h in h_te])            # anh SV1 moi bo sung
NHOM = {"tat_ca_test_v2": np.ones(len(te), bool), "sach": sach, "sach_nen_toi": sach & toi, "sach_nen_khong_toi": sach & ~toi,
        "sach_anh_moi_bo_sung": moi, "sach_anh_test_cu": sach & ~moi}
print({k: int(v.sum()) for k, v in NHOM.items()}, flush=True)

KQF = os.path.join(OUT, "ket_qua.json"); kq = json.load(open(KQF)) if os.path.exists(KQF) and not QUICK else {}
for ten in ([a for a in sys.argv[1:] if a in k6.CONFIGS] or ["V2a035_96", "V2a035_160"]):
    cfg = k6.CONFIGS[ten]; size = cfg["size"]
    xtr, ytr = doc(tr, size); xva, yva = doc(va, size); xte, yte = doc(te, size)
    cw = {i: float(v) for i, v in enumerate(compute_class_weight("balanced", classes=np.arange(3), y=ytr))}
    tf.keras.backend.clear_session(); tf.keras.utils.set_random_seed(SEED); b2.SEED = SEED
    model, base = k6.make_model(cfg["arch"], size)
    model.compile(tf.keras.optimizers.Adam(k6.LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    h = model.fit(b2.dataset(xtr, ytr, True, cw), validation_data=b2.dataset(xva, yva, False), epochs=1 if QUICK else k6.EPOCHS, verbose=2,
                  callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=1000, restore_best_weights=True)])
    x_rep = xtr[np.random.default_rng(SEED).choice(len(xtr), min(300, len(xtr)), replace=False)]
    ban = {"float32": tflite(model, x_rep, False), "int8": tflite(model, x_rep, True)}

    # --- int8_sua: huan luyen lai lop dau ra tren dac trung cua mang nen int8 (giong buoc 15) ---
    gap = [l for l in model.layers if isinstance(l, tf.keras.layers.GlobalAveragePooling2D)][0]
    nen = tflite(tf.keras.Model(model.input, gap.output), x_rep, True)
    ftr = [chay(nen, xtr)]; yy = [ytr]
    for _ in range(SO_BAN_TANG_CUONG):
        xa = np.concatenate([b2.augment(xtr[i:i + 256].astype(np.float32), training=True).numpy() for i in range(0, len(xtr), 256)])
        ftr.append(chay(nen, np.clip(xa, 0, 255))); yy.append(ytr)
    ftr = np.concatenate(ftr); yy = np.concatenate(yy); fva = chay(nen, xva)
    d16, d3 = [l for l in model.layers if isinstance(l, tf.keras.layers.Dense)]
    inp = tf.keras.Input((ftr.shape[1],)); h1 = tf.keras.layers.Dense(16, activation="relu"); h2 = tf.keras.layers.Dense(3, activation="softmax")
    dau = tf.keras.Model(inp, h2(tf.keras.layers.Dropout(0.1)(h1(inp))))
    h1.set_weights(d16.get_weights()); h2.set_weights(d3.get_weights())
    dau.compile(tf.keras.optimizers.Adam(k6.LR), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    dau.fit(ftr, yy, sample_weight=np.array([cw[int(v)] for v in yy]), validation_data=(fva, yva), epochs=2 if QUICK else 40, batch_size=32, verbose=0,
            callbacks=[tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=1000, restore_best_weights=True)])
    d16.set_weights(h1.get_weights()); d3.set_weights(h2.get_weights())
    ban["int8_sua"] = tflite(model, x_rep, True)

    r = dict(size=size, n_train=len(tr), n_val=len(va), n_test=len(te), val_loss_tot_nhat=float(min(h.history["val_loss"])), moi={}, cu={})
    du_doan = {}
    for kieu, d in ban.items():
        if not QUICK: open(os.path.join(MD, f"{ten}_v2_{kieu}.tflite"), "wb").write(d)
        pv = chay(d, xva).argmax(1); pt = chay(d, xte).argmax(1); du_doan[f"moi_{kieu}"] = pt
        r["moi"][kieu] = dict(kb=round(len(d) / 1024, 1), val_accuracy=float((pv == yva).mean()), **{k: diem(yte, pt, m) for k, m in NHOM.items()})
    for kieu in ("float32", "int8", "int8_sua"):                                   # mo hinh cu cung cau hinh, cham tren cung anh
        p = os.path.join(MD_CU, f"{ten}_{kieu}.tflite")
        if not os.path.exists(p): continue
        pt = chay(p, xte).argmax(1); du_doan[f"cu_{kieu}"] = pt
        r["cu"][kieu] = {k: diem(yte, pt, m) for k, m in NHOM.items() if k != "tat_ca_test_v2"}   # tat_ca: mo hinh cu da hoc 831 anh -> khong tinh
    kq[ten] = r
    with open(os.path.join(OUT, f"du_doan_test_{ten}.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["file", "nhan_that", "sach", "anh_moi_bo_sung", "nen_toi"] + list(du_doan))
        for i, (_, y, n) in enumerate(te):
            w.writerow([n, CL[y], int(sach[i]), int(moi[i]), int(toi[i])] + [CL[du_doan[k][i]] for k in du_doan])
    if not QUICK: json.dump(kq, open(KQF, "w"), indent=1, ensure_ascii=False)
    for nguon in ("cu", "moi"):
        for kieu, v in r[nguon].items():
            print(f"{ten} {nguon:>3} {kieu:<9} sach {v['sach']['accuracy']:.4f} | Ripe nen toi {v['sach_nen_toi']['Ripe']['dung']}/{v['sach_nen_toi']['Ripe']['n']}"
                  f" {v['sach_nen_toi']['Ripe']['doan_thanh']} | nen toi {v['sach_nen_toi']['accuracy']:.4f}" + (f" | test v2 {v['tat_ca_test_v2']['accuracy']:.4f} val {v['val_accuracy']:.4f}" if nguon == "moi" else ""), flush=True)
if not QUICK: open(os.path.join(MD, "labels.txt"), "w").write("\n".join(CL) + "\n")
print("XONG-19")
