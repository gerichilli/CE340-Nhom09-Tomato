"""CE340 - Nhom 09: thong ke bo du lieu da lam sach (SV1 lam, thu muc ../Dataset_clean) de dua vao bao cao.
Doc summary.json va manifest.csv cua SV1, ghi ket_qua/du_lieu/thong_ke.json.
Chay: ~/.venvs/ce340/bin/python 01_thong_ke_du_lieu.py"""
import os, csv, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "Dataset_clean"); OUT = os.path.join(HERE, "ket_qua", "du_lieu"); os.makedirs(OUT, exist_ok=True)
CL = ["Ripe", "Rotten", "Unripe"]
s = json.load(open(os.path.join(D, "summary.json")))
man = list(csv.DictReader(open(os.path.join(D, "manifest.csv"))))
goc = {sp: {c: sum(m["source_split"] == sp and m["original_label"] == c for m in man) for c in CL} for sp in ("train", "valid", "test")}
sach = {sp: {c: len([f for f in os.listdir(os.path.join(D, sp, c)) if f.endswith(".jpg")]) for c in CL} for sp in ("train", "val", "test")}
assert sach == {k: {c: s["split_counts"][k][c] for c in CL} for k in sach}, "so anh tren dia khac summary.json"
loai = {c: sum(m["status"] != "kept" and m["original_label"] == c for m in man) for c in CL}
K = dict(tong_goc=len(man), tong_sach=sum(sum(v.values()) for v in sach.values()), goc=goc, sach=sach, loai_theo_lop=loai,
         ly_do_loai=dict(collections.Counter(m["reason"] for m in man if m["status"] != "kept")),
         nguong=dict(phash=s["phash_distance"], ssim=s["min_ssim"], mae=s["max_rgb_mae"]), ti_le=s["ratios"], seed=s["seed"],
         so_huong_so_sanh=len(s["compared_orientations"]))
json.dump(K, open(os.path.join(OUT, "thong_ke.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(K, ensure_ascii=False))
