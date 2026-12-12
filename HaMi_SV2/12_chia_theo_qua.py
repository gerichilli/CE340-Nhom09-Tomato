"""
CE340 - Nhom 09 - SV2 - Buoc 12: chia lai du lieu THEO QUA (theo nhom anh giong nhau) thay vi theo tung anh.

Vi sao: bo du lieu khong co ma qua. Cach chia cu (ngau nhien theo anh) de cung mot qua chup o goc khac
nam ca o train lan test -> diem test cao gia tao (Waseem 2025 chia theo qua; Kapoor & Narayanan 2023 goi la
"train va test khong doc lap"). O day gom anh thanh nhom bang dac trung ImageNet roi chia theo nhom.

Hai cach chia moi (deu 70/15/15, giu ti le lop, seed 42):
  G  = "theo nhom gan giong": gom cum phan cap lien ket trung binh trong tung lop, dung khi khoang cach cosine
       trung binh giua hai nhom > KHOANG_CACH. (Noi chuoi don gian "giong >= nguong" khong dung duoc: anh chup cung
       mot bo canh noi thanh mot nhom khong lo, xem thong_ke_nguong.json.)
  K  = "theo cum" (kho hon): KMeans moi lop thanh nhieu cum, ca cum nam chung mot tap -> test gom nhung kieu anh
       (nen, anh sang, giong qua) mo hinh chua thay khi huan luyen.

Chay:  ~/.venvs/ce340/bin/python 12_chia_theo_qua.py            (trich dac trung, thong ke cac nguong, ghi 2 cach chia)
Ket qua: ket_qua/chia_theo_qua/{dac_trung.npy, thong_ke_nguong.json, chia_G.csv, chia_K.csv, nhom_mau.jpg}
"""
import os, sys, json, csv, collections
import numpy as np
from PIL import Image
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", os.environ.get("DS", "Dataset_clean"))
OUT = os.path.join(HERE, os.environ.get("KQ", "ket_qua"), "chia_theo_qua"); os.makedirs(OUT, exist_ok=True)
CLASSES = ["Ripe", "Rotten", "Unripe"]
SEED = 42
KHOANG_CACH = float(os.environ.get("KHOANG_CACH", "0.20"))   # nhom gon: anh trong nhom giong nhau trung binh >= 0.80
SO_CUM = 60                                           # so cum KMeans moi lop cho cach chia K


def danh_sach():
    rows = []
    for sp in ("train", "val", "test"):
        for ci, c in enumerate(CLASSES):
            d = os.path.join(DATA, sp, c)
            for f in sorted(os.listdir(d)):
                if not f.startswith("."):
                    rows.append((f"{sp}/{c}/{f}", sp, ci))
    return rows


def dac_trung(rows):
    p = os.path.join(OUT, "dac_trung.npy")
    if os.path.exists(p):
        return np.load(p).astype(np.float32)
    import tensorflow as tf
    net = tf.keras.applications.MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights="imagenet", pooling="avg")
    fs = []
    for i in range(0, len(rows), 64):
        x = np.stack([np.asarray(Image.open(os.path.join(DATA, r[0])).convert("RGB").resize((224, 224), Image.BILINEAR)) for r in rows[i:i + 64]])
        fs.append(net(tf.keras.applications.mobilenet_v2.preprocess_input(x.astype(np.float32)), training=False).numpy())
    f = np.concatenate(fs); f /= np.linalg.norm(f, axis=1, keepdims=True)
    np.save(p, f.astype(np.float16))
    return f


def thanh_phan(sim, t):
    """Thanh phan lien thong cua do thi 'sim >= t' (union-find)."""
    n = len(sim); cha = list(range(n))
    def tim(a):
        while cha[a] != a:
            cha[a] = cha[cha[a]]; a = cha[a]
        return a
    ii, jj = np.where(np.triu(sim >= t, 1))
    for a, b in zip(ii, jj):
        ra, rb = tim(a), tim(b)
        if ra != rb: cha[ra] = rb
    return np.array([tim(a) for a in range(n)])


def chia_theo_nhom(y, nhom, seed=SEED):
    """Chia 70/15/15 theo nhom, giu ti le lop: trong moi lop, xao nhom roi do lan luot vao tap dang thieu nhat."""
    rng = np.random.default_rng(seed); tap = np.empty(len(y), dtype=object)
    for c in range(len(CLASSES)):
        idx = np.where(y == c)[0]; g = collections.defaultdict(list)
        for i in idx: g[nhom[i]].append(i)
        ds = list(g.values()); rng.shuffle(ds); ds.sort(key=len, reverse=True)     # nhom lon truoc de de can
        dich = {"train": 0.70 * len(idx), "val": 0.15 * len(idx), "test": 0.15 * len(idx)}; co = dict.fromkeys(dich, 0)
        for d in ds:
            s = max(dich, key=lambda k: (dich[k] - co[k]) / dich[k])
            for i in d: tap[i] = s
            co[s] += len(d)
    return tap


if __name__ == "__main__":
    rows = danh_sach(); y = np.array([r[2] for r in rows]); cu = np.array([r[1] for r in rows])
    f = dac_trung(rows); print("anh:", len(rows), "dac trung:", f.shape, flush=True)
    nhom_id = lambda c, lab: np.array([f"{CLASSES[c]}_{v}" for v in lab])

    # 1) thong ke noi chuoi theo nguong (de thay vi sao khong dung duoc): so nhom, nhom lon nhat, so anh val/test (cach chia CU) co "ban" trong train
    tk = {}
    sims = {c: f[y == c] @ f[y == c].T for c in range(3)}
    for t in (0.90, 0.85, 0.80, 0.75, 0.70, 0.65):
        r = {}
        for c in range(3):
            lab = thanh_phan(sims[c], t); kt = np.bincount(np.unique(lab, return_inverse=True)[1])
            cc = cu[y == c]; ro = 0
            for g in np.unique(lab):
                m = lab == g
                if (cc[m] == "train").any(): ro += int((cc[m] != "train").sum())
            r[CLASSES[c]] = dict(so_nhom=int(len(kt)), nhom_1_anh=int((kt == 1).sum()), nhom_lon_nhat=int(kt.max()),
                                 val_test_co_ban_trong_train=ro, val_test_tong=int((cc != "train").sum()))
        tk[str(t)] = r; print(t, r, flush=True)
    json.dump(tk, open(os.path.join(OUT, "thong_ke_nguong.json"), "w"), indent=1)

    # 2) cach chia G: gom cum lien ket trung binh
    from sklearn.cluster import AgglomerativeClustering
    nhom = np.empty(len(y), dtype=object)
    for c in range(3):
        nhom[y == c] = nhom_id(c, AgglomerativeClustering(None, metric="cosine", linkage="average",
                                                          distance_threshold=KHOANG_CACH).fit_predict(f[y == c]))
    tapG = chia_theo_nhom(y, nhom)

    # 3) cach chia K: KMeans tung lop
    from sklearn.cluster import KMeans
    cum = np.empty(len(y), dtype=object)
    for c in range(3): cum[y == c] = nhom_id(c, KMeans(SO_CUM, n_init=4, random_state=SEED).fit_predict(f[y == c]))
    tapK = chia_theo_nhom(y, cum)

    for ten, tap, g in (("G", tapG, nhom), ("K", tapK, cum)):
        with open(os.path.join(OUT, f"chia_{ten}.csv"), "w", newline="") as fo:
            w = csv.writer(fo); w.writerow(["duong_dan", "lop", "tap_cu", "tap_moi", "nhom"])
            for r, s, gg in zip(rows, tap, g): w.writerow([r[0], CLASSES[r[2]], r[1], s, gg])
        print(ten, {s: {CLASSES[c]: int(((tap == s) & (y == c)).sum()) for c in range(3)} for s in ("train", "val", "test")},
              "| so nhom:", len(set(g)), flush=True)
        # do giong lon nhat giua moi anh test va train cung lop (kiem tra da tach duoc chua)
        mx = [float((f[(tap == "test") & (y == c)] @ f[(tap == "train") & (y == c)].T).max(1).mean()) for c in range(3)]
        print("   do giong TB cua anh test voi anh train gan nhat:", [round(v, 3) for v in mx])
    mx = [float((f[(cu == "test") & (y == c)] @ f[(cu == "train") & (y == c)].T).max(1).mean()) for c in range(3)]
    print("cach chia CU: do giong TB test-train gan nhat:", [round(v, 3) for v in mx])

    # 4) anh minh hoa: 8 nhom (kich thuoc 3..6) cua cach G
    kt = collections.Counter(nhom); chon = [g for g in sorted(kt) if 3 <= kt[g] <= 6]
    rng = np.random.default_rng(SEED); rng.shuffle(chon); tam = Image.new("RGB", (6 * 114, 8 * 114), "white")
    for a, g in enumerate(chon[:8]):
        for b, i in enumerate(np.where(nhom == g)[0][:6]):
            tam.paste(Image.open(os.path.join(DATA, rows[i][0])).convert("RGB").resize((112, 112)), (b * 114, a * 114))
    tam.save(os.path.join(OUT, "nhom_mau.jpg"), quality=88)
