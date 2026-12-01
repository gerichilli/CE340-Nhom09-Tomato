"""CE340 - Nhom 09: danh gia doc lap bo Dataset_Clean_SV1 (SV1 lam sach).
Chay: ~/.venvs/ce340/bin/python 08_danh_gia_dataset_sv1.py
Ket qua: ket_qua/danh_gia_sv1/kiem_tra.json"""
import os, csv, json, hashlib, collections, re
import numpy as np, imagehash
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "..")
# LUU Y: script nay da chay ngay 30/11 khi bo SV1 con o Dataset_Clean_SV1 va bo cu cua SV2 o Dataset_clean.
# Sau do bo SV1 duoc doi ten thanh Dataset_clean, bo cu da bo -> phan "so voi bo SV2" khong chay lai duoc.
SV1 = os.path.join(P, "Dataset_Clean_SV1"); MINE = os.path.join(P, "Dataset_clean"); GOC = os.path.join(P, "Dataset", "Tomato.v4i.folder")
OUT = os.path.join(HERE, "ket_qua", "danh_gia_sv1"); os.makedirs(OUT, exist_ok=True)
CL = ["Ripe", "Rotten", "Unripe"]
K = {}

def quet(root, splits):
    rows = []
    for sp in splits:
        for c in CL:
            d = os.path.join(root, sp, c)
            for f in sorted(os.listdir(d)):
                if f.startswith("."): continue
                p = os.path.join(d, f); b = open(p, "rb").read()
                try:
                    im = Image.open(p); im.load(); ok = True
                except Exception: ok = False; im = None
                a = np.asarray(im.convert("RGB"), dtype=np.float32) if ok else None
                hs = [imagehash.phash(Image.fromarray(np.rot90(a, k).astype(np.uint8) if not fl else np.rot90(a[:, ::-1], k).astype(np.uint8))).hash.flatten()
                      for fl in (0, 1) for k in range(4)] if ok else None
                g = a.mean(2) if ok else None
                rows.append(dict(split=sp, cls=c, file=f, goc=re.sub(r"^[0-9a-f]{20}_", "", f), ok=ok, size=im.size if ok else None, mode=im.mode if ok else None,
                                 md5=hashlib.md5(b).hexdigest(), sha=hashlib.sha256(b).hexdigest(), h=hs,
                                 sang=float(g.mean()) if ok else None,
                                 net=float(np.var(g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:])) if ok else None))
    return rows

def ham_min(A, B):
    """A: n x 64 (identity), B: m x 8 x 64 -> khoang cach nho nhat qua 8 huong, n x m"""
    A = np.stack(A).astype(np.int16); B = np.stack(B).astype(np.int16)
    out = np.full((len(A), B.shape[0]), 99, dtype=np.int16)
    for o in range(B.shape[1]):
        Bo = B[:, o, :]
        d = A.sum(1)[:, None] + Bo.sum(1)[None, :] - 2 * A @ Bo.T
        out = np.minimum(out, d)
    return out

s = quet(SV1, ["train", "val", "test"])
# 1. toan ven
K["so_anh"] = len(s)
K["anh_hong"] = sum(not r["ok"] for r in s)
K["kich_thuoc"] = dict(collections.Counter(f"{r['size']} {r['mode']}" for r in s))
K["phan_bo"] = {sp: {c: sum(r["split"] == sp and r["cls"] == c for r in s) for c in CL} for sp in ["train", "val", "test"]}
# 2. doi chieu manifest
man = list(csv.DictReader(open(os.path.join(SV1, "manifest.csv"))))
K["manifest_status"] = dict(collections.Counter(m["status"] for m in man))
K["manifest_reason"] = dict(collections.Counter(m["reason"] for m in man))
kept = {m["output_path"]: m for m in man if m["status"] == "kept"}
tren_dia = {f"{r['split']}/{r['cls']}/{r['file']}": r for r in s}
K["manifest_thieu_tren_dia"] = len(set(kept) - set(tren_dia)); K["tren_dia_thieu_manifest"] = len(set(tren_dia) - set(kept))
K["sha_khong_khop"] = sum(kept[k]["sha256"] != tren_dia[k]["sha"] for k in kept if k in tren_dia)
K["nhan_bi_doi"] = sum(m["original_label"] != m["label"] for m in man)
K["nhan_thu_muc_khac_manifest"] = sum(kept[k]["label"] != tren_dia[k]["cls"] for k in kept if k in tren_dia)
# so voi bo goc: file goc co con nguyen khong
gocmd5 = {}
for sp in ["train", "valid", "test"]:
    for c in CL:
        for f in os.listdir(os.path.join(GOC, sp, c)):
            if not f.startswith("."): gocmd5[f] = (hashlib.md5(open(os.path.join(GOC, sp, c, f), "rb").read()).hexdigest(), c, sp)
K["bo_goc_so_anh"] = len(gocmd5)
K["khong_co_trong_bo_goc"] = sum(r["goc"] not in gocmd5 for r in s)
K["noi_dung_khac_bo_goc"] = sum(r["goc"] in gocmd5 and gocmd5[r["goc"]][0] != r["md5"] for r in s)
K["nhan_khac_bo_goc"] = sum(r["goc"] in gocmd5 and gocmd5[r["goc"]][1] != r["cls"] for r in s)
# 3. trung
K["trung_md5"] = len(s) - len({r["md5"] for r in s})
# nhom theo ten nguon Roboflow (cung anh goc, khac ma rf)
key = lambda f: re.sub(r"\.rf\.[0-9a-f]+\.jpg$", "", f).lower()
bykey = collections.defaultdict(set)
for r in s: bykey[key(r["goc"])].add(r["split"])
K["ten_nguon_trung_trong_bo"] = sum(1 for r in collections.Counter(key(r["goc"]) for r in s).values() if r > 1)
K["ten_nguon_nam_o_nhieu_tap"] = sum(len(v) > 1 for v in bykey.values())
gid = collections.defaultdict(set)
for k, m in kept.items(): gid[m["group_id"]].add(m["split"])
K["group_id_nam_o_nhieu_tap"] = sum(len(v) > 1 for v in gid.values())
K["so_group"] = len(gid)
# 4. gan trung (8 huong) trong toan bo va giua cac tap
ok = [r for r in s if r["ok"]]
D = ham_min([r["h"][0] for r in ok], [r["h"] for r in ok])
np.fill_diagonal(D, 99)
sp = np.array([r["split"] for r in ok]); cl = np.array([r["cls"] for r in ok])
khac_tap = sp[:, None] != sp[None, :]; khac_lop = cl[:, None] != cl[None, :]
iu = np.triu(np.ones_like(D, bool), 1)
K["cap_gan_trung"] = {f"<={t}": dict(tat_ca=int(((D <= t) & iu).sum()), khac_tap=int(((D <= t) & iu & khac_tap).sum()), khac_nhan=int(((D <= t) & iu & khac_lop).sum())) for t in (4, 6, 8, 10, 12)}
for tap in ("val", "test"):
    m = D[np.ix_(sp == tap, sp == "train")].min(1)
    K[f"{tap}_co_anh_train_gan"] = {f"<={t}": int((m <= t).sum()) for t in (4, 6, 8, 10, 12)} | {"tong": int((sp == tap).sum())}
pairs = [(int(D[i, j]), f"{ok[i]['split']}/{ok[i]['cls']}/{ok[i]['file']}", f"{ok[j]['split']}/{ok[j]['cls']}/{ok[j]['file']}")
         for i, j in zip(*np.where((D <= 10) & iu & (khac_tap | khac_lop)))]
json.dump(sorted(pairs), open(os.path.join(OUT, "cap_nghi_ngo.json"), "w"), indent=1)
# 5. chat luong anh
for c in CL:
    v = [r for r in ok if r["cls"] == c]
    K[f"chat_luong_{c}"] = dict(sang_tb=round(np.mean([r["sang"] for r in v]), 1), toi_duoi_40=sum(r["sang"] < 40 for r in v), sang_tren_215=sum(r["sang"] > 215 for r in v),
                               net_trung_vi=round(float(np.median([r["net"] for r in v])), 1), mo_duoi_50=sum(r["net"] < 50 for r in v))
# 6. so voi bo cua SV2
m_ = quet(MINE, ["train", "valid", "test"])
a = {r["goc"]: r for r in s}; b = {r["file"]: r for r in m_}
K["so_voi_SV2"] = dict(sv2_so_anh=len(b), chung=len(set(a) & set(b)), chi_sv1=len(set(a) - set(b)), chi_sv2=len(set(b) - set(a)))
ten = {"valid": "val"}
K["so_voi_SV2"]["cung_anh_khac_tap"] = dict(collections.Counter(f"SV1 {a[f]['split']} / SV2 {b[f]['split']}" for f in set(a) & set(b) if a[f]["split"] != ten.get(b[f]["split"], b[f]["split"])))
# bo SV2 do bang cung thuoc do, de so
okm = [r for r in m_ if r["ok"]]
Dm = ham_min([r["h"][0] for r in okm], [r["h"] for r in okm]); np.fill_diagonal(Dm, 99)
spm = np.array([r["split"] for r in okm]); ium = np.triu(np.ones_like(Dm, bool), 1)
K["SV2_cap_gan_trung"] = {f"<={t}": dict(tat_ca=int(((Dm <= t) & ium).sum()), khac_tap=int(((Dm <= t) & ium & (spm[:, None] != spm[None, :])).sum())) for t in (4, 6, 8, 10, 12)}
m = Dm[np.ix_(spm == "test", spm == "train")].min(1)
K["SV2_test_co_anh_train_gan"] = {f"<={t}": int((m <= t).sum()) for t in (4, 6, 8, 10, 12)} | {"tong": int((spm == "test").sum())}
bk = collections.defaultdict(set)
for r in m_: bk[key(r["file"])].add(r["split"])
K["SV2_ten_nguon_nam_o_nhieu_tap"] = sum(len(v) > 1 for v in bk.values())
# test SV1 co nam trong train SV2 va nguoc lai (quan trong neu dung mo hinh cu de danh gia)
K["test_SV1_nam_trong_train_SV2"] = sum(1 for f in a if a[f]["split"] == "test" and f in b and b[f]["split"] == "train")
K["test_SV2_nam_trong_train_SV1"] = sum(1 for f in b if b[f]["split"] == "test" and f in a and a[f]["split"] == "train")
json.dump(K, open(os.path.join(OUT, "kiem_tra.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(K, indent=1, ensure_ascii=False))
