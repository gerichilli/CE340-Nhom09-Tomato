"""
CE340 - Nhom 09 - SV2: tai bo du lieu da lam sach len Edge Impulse (ingestion API).

Chuan bi: tao file .env canh file nay, 1 dong:   EI_API_KEY=ei_xxxxxxxx
          (lay o trang Dashboard > Keys cua project tren Edge Impulse)
Chay:     ~/.venvs/ce340/bin/python 03_tai_len_edge_impulse.py

Edge Impulse chi co 2 nhom Training / Testing (tap kiem dinh duoc tu tach 20% tu Training):
  train + val -> Training ; test -> Testing.
"""
import os, sys, requests
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Dataset_clean")
key = None
for line in open(os.path.join(HERE, ".env")):
    if line.startswith("EI_API_KEY="):
        key = line.split("=", 1)[1].strip().strip('"')
if not key or not key.startswith("ei_"):
    sys.exit("Thieu EI_API_KEY trong file .env")

jobs = []
for cls in ("Ripe", "Rotten", "Unripe"):
    for sp, cat in (("train", "training"), ("val", "training"), ("test", "testing")):
        d = os.path.join(DATA, sp, cls)
        fs = sorted(f for f in os.listdir(d) if f.endswith(".jpg"))
        for i in range(0, len(fs), 50):
            jobs.append((cat, cls, d, fs[i:i + 50]))


def send(job):
    cat, cls, d, fs = job
    files = [("data", (f, open(os.path.join(d, f), "rb"), "image/jpeg")) for f in fs]
    for attempt in range(3):
        try:
            r = requests.post(f"https://ingestion.edgeimpulse.com/api/{cat}/files", files=files, timeout=300,
                              headers={"x-api-key": key, "x-label": cls, "x-disallow-duplicates": "1"})
            if r.ok:
                return len(fs), 0
            err = r.text[:200]
        except Exception as e:
            err = str(e)[:200]
        for _, (_, fh, _) in files:
            fh.seek(0)
    print("LOI", cat, cls, err, flush=True)
    return 0, len(fs)


ok = bad = 0
with ThreadPoolExecutor(4) as ex:
    for n, (a, b) in enumerate(ex.map(send, jobs), 1):
        ok += a; bad += b
        if n % 20 == 0:
            print(f"{n}/{len(jobs)} lo, {ok} anh xong, {bad} loi", flush=True)
print(f"XONG: {ok} anh da tai len, {bad} anh loi")
