"""Day 16 - De C: chon mau da dang trong ngan sach gan nhan (kho VR-TSD valid).

Chay lai:  python run_c.py [--data <thu muc VR-TSD>] [--out <thu muc ket qua>]
Ket qua:   data_manifest.csv, evidence/selected.csv, evidence/pairs.csv,
           evidence/metrics.json, evidence/multiseed.json, evidence/review_sheet.html
"""
import argparse
import ast
import csv
import hashlib
import json
import os
import random
import re
from collections import Counter
from pathlib import Path

import imagehash
import numpy as np
import torch
import torchvision
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--data", default=os.environ.get("VRTSD_DIR", r"V:\VinUni\L-m-xi-n-Hackathon\data\VR-TSD Computer Vision Dataset"),
                help="Thu muc VR-TSD (co data.yaml va valid/images, valid/labels). Co the dat bien moi truong VRTSD_DIR.")
ap.add_argument("--out", default=None, help="Thu muc ghi ket qua (mac dinh: thu muc chua run_c.py).")
ap.add_argument("--k", type=int, default=15,
                help="So anh chon. Bai nop dung K=15 (de yeu cau 15-25). K lon hon chi de demo/benchmark: nho dung --out de khong de len bai nop.")
ap.add_argument("--pool", choices=["full", "curated"], default="full",
                help="full = toan bo tap valid (bai nop). curated = kho CHON LOC: chi giu anh co it nhat mot anh gan trung (pHash) trong kho, dung de benchmark khi kho co nhieu anh giong nhau.")
args = ap.parse_args()

DATA = Path(args.data)
ROOT = Path(args.out).resolve() if args.out else Path(__file__).parent
EV = ROOT / "evidence"
EV.mkdir(parents=True, exist_ok=True)

SEED = 16
K = args.k
N_PAIRS = 10          # so cap kiem moi cach
PHASH_THR = 10        # khoang cach pHash <= nguong => gan trung
SMALL_AREA = 32 * 32  # bien nho: dien tich bbox < 32x32 pixel (anh 640x640)
N_SEEDS = 200         # so lan chon ngau nhien de doi chung

# Ket qua kiem bang mat (dien sau khi xem review_sheet / anh ghep co khung bbox).
MANUAL_NOT_HARD = set()   # sample_id duoc xem la KHONG phai mau kho du quy tac tu dong noi co
MANUAL_HARD = set()       # sample_id duoc xem la mau kho du quy tac tu dong noi khong
MANUAL_PAIR = {}          # (method, left_id, right_id) -> bool near_duplicate sau khi xem bang mat
# Da xem 30 anh va 20 cap (anh ghep co khung bbox, 2026-11-30): khong co nhan nao can doi.
# Ca bien: img-0714 co 1 bien nho bi cat o mep trai anh, van tinh la mau kho.
REVIEW_NOTE = "kiem bang mat 2026-11-30 (anh ghep co khung bbox)"
if K != 15 or args.pool != "full":  # lan kiem bang mat chi ap dung cho K=15 tren toan bo valid
    REVIEW_NOTE = f"tu dong (K={K}, kho {args.pool}, chua kiem bang mat)"

# ---------- 1. Kho anh: tap valid cua VR-TSD (bien bao giao thong Viet Nam, CC BY 4.0) ----------
CLASS_NAMES = ast.literal_eval(re.search(r"names:\s*(\[.*\])", (DATA / "data.yaml").read_text(encoding="utf-8")).group(1))
img_files = sorted((DATA / "valid" / "images").glob("*.jpg"))
assert img_files, f"Khong thay anh trong {DATA / 'valid' / 'images'}"
ids = [f"img-{i + 1:04d}" for i in range(len(img_files))]
info = {}
for sid, fp in zip(ids, img_files):
    lf = DATA / "valid" / "labels" / (fp.stem + ".txt")
    rows = [l.split() for l in lf.read_text().splitlines() if l.strip()] if lf.exists() else []
    w_, h_ = Image.open(fp).size
    cnt = Counter(int(r[0]) for r in rows)
    small = sum(1 for r in rows if float(r[3]) * w_ * float(r[4]) * h_ < SMALL_AREA)
    if sid in MANUAL_NOT_HARD:
        small = 0
    if sid in MANUAL_HARD:
        small = max(small, 1)
    info[sid] = dict(
        path=fp, name=fp.name,
        # nhom canh doc lap voi embedding: lop bien bao chiem uu the trong nhan
        scene=(CLASS_NAMES[cnt.most_common(1)[0][0]] if cnt else "unknown"),
        small=small,        # so bien nho trong anh
        classes=set(cnt),   # cac lop bien co trong anh
    )
print(f"Kho: {len(ids)} anh")

# ---------- 2. Embedding (ResNet18, L2-normalised), co cache de chay lai nhanh ----------
CACHE_DIR = Path(__file__).parent / ".cache"
CACHE_DIR.mkdir(exist_ok=True)
cache = CACHE_DIR / "feats.npz"
key = hashlib.sha1("\n".join(info[i]["name"] for i in ids).encode()).hexdigest()
if cache.exists() and str(np.load(cache)["key"]) == key:
    feats = np.load(cache)["feats"]
    print("Dung embedding da luu")
else:
    torch.manual_seed(SEED)
    weights = torchvision.models.ResNet18_Weights.IMAGENET1K_V1
    net = torchvision.models.resnet18(weights=weights)
    net.fc = torch.nn.Identity()
    net.eval()
    prep = weights.transforms()
    with torch.no_grad():
        feats = torch.cat([net(prep(Image.open(info[i]["path"]).convert("RGB")).unsqueeze(0)) for i in ids]).numpy()
    feats /= np.linalg.norm(feats, axis=1, keepdims=True)
    np.savez(cache, key=key, feats=feats)
idx = {sid: n for n, sid in enumerate(ids)}

POOL_ALL = len(ids)
if args.pool == "curated":
    # Kho chon loc: chi giu anh co it nhat mot anh gan trung (pHash <= nguong) trong kho.
    # Quy tac xac dinh, khong dung embedding nen khong thien vi cho phuong phap nao.
    Hall = np.array([imagehash.phash(Image.open(info[i]["path"])).hash.flatten() for i in ids], dtype=np.uint8)
    adj = (Hall[:, None, :] != Hall[None, :, :]).sum(-1) <= PHASH_THR
    np.fill_diagonal(adj, False)
    keep = adj.any(1)
    ids = [i for i, k_ in zip(ids, keep) if k_]
    feats = feats[keep]
    idx = {sid: n for n, sid in enumerate(ids)}
    print(f"Kho chon loc: {len(ids)}/{POOL_ALL} anh co it nhat mot anh gan trung")

# ---------- 3. Hai cach chon cung K anh ----------
baseline = random.Random(SEED).sample(ids, K)  # doi chung: chon ngau nhien


def farthest_first(first):  # de xuat: k-center tham lam tren embedding, d = 1 - cosine
    chosen = [first]
    d = 1 - feats @ feats[idx[first]]
    while len(chosen) < K:
        nxt = int(np.argmax(d))
        chosen.append(ids[nxt])
        d = np.minimum(d, 1 - feats @ feats[nxt])
    return chosen


# diem bat dau tat dinh: anh gan trung tam kho nhat
proposed = farthest_first(ids[int(np.argmax(feats @ feats.mean(0)))])

# ---------- 4. Cap can kiem ----------
phash = {i: imagehash.phash(Image.open(info[i]["path"])) for i in ids}


def top_pairs(sel):
    # Chon cap bang pHash (doc lap voi embedding dung de chon mau) de tranh vong lap:
    # proposed toi uu khoang cach embedding nen khong duoc chon cap theo embedding.
    ps = [(a, b) for n, a in enumerate(sel) for b in sel[n + 1:]]
    ps.sort(key=lambda p: (phash[p[0]] - phash[p[1]], p))
    return ps[:N_PAIRS]


# ---------- 5. Ghi CSV ----------
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


used = sorted(set(baseline) | set(proposed))
# Nguoi va ngay kiem quyen: chia deu cho 4 thanh vien theo khoi lien nhau (chi cho lan chay nop bai).
CHECKERS = ["Nguyễn Văn Đại (2A202604070)", "Đỗ Thị Huyền (2A202604048)", "Ngô Trí Anh (2A202604053)", "Nguyễn Quốc Vương (2A202604052)"]
RIGHTS_DATE = "2026-11-30"
SUBMISSION_RUN = args.pool == "full" and K == 15


def rights_cols(n):
    return (RIGHTS_DATE, CHECKERS[n * len(CHECKERS) // len(used)]) if SUBMISSION_RUN else ("", "")
with open(ROOT / "data_manifest.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow("sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id".split(","))
    for n, sid in enumerate(used):
        i = info[sid]
        r_on, r_by = rights_cols(n)
        w.writerow([sid, "VR-TSD v2 (Roboflow Universe), tap valid",
                    "https://universe.roboflow.com/vietnam-traffic-sign-recognition-benchmark/vr-tsd/dataset/2", "2",
                    i["name"], "2026-11-30", "CC BY 4.0 (README.dataset.txt; cong khai tren Roboflow Universe); nhom cung da xin phep rieng chu du lieu",
                    "allowed", "benchmark", r_on, r_by, "yes", "resize 640x640 (Roboflow, khong augmentation)",
                    sha(i["path"]), "pool", i["scene"]])

rows = []
for method, sel in (("baseline", baseline), ("proposed", proposed)):
    for r, sid in enumerate(sel, 1):
        rows.append([method, r, sid, str(info[sid]["small"] > 0).lower(),
                     f"{REVIEW_NOTE}; quy tac: co >=1 bien bao bbox <32x32 pixel", info[sid]["scene"]])
with open(EV / "selected.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["method", "rank", "sample_id", "verified", "reference", "scene_id"])
    w.writerows(rows)

prow, pairs_by = [], {}
for method, sel in (("baseline", baseline), ("proposed", proposed)):
    pairs_by[method] = top_pairs(sel)
    for a, b in pairs_by[method]:
        dup = MANUAL_PAIR.get((method, a, b), int(phash[a] - phash[b]) <= PHASH_THR)
        prow.append([method, a, b, str(bool(dup)).lower(),
                     f"{REVIEW_NOTE}; cap chon theo pHash, gan trung neu pHash<={PHASH_THR}"])
with open(EV / "pairs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["method", "left_id", "right_id", "near_duplicate", "reference"])
    w.writerows(prow)


# ---------- 6. Chi so ----------
def classes_covered(sel):
    return len(set().union(*[info[s]["classes"] for s in sel]))


metrics = {}
for method, sel in (("baseline", baseline), ("proposed", proposed)):
    hard = sum(info[s]["small"] > 0 for s in sel)
    dup = sum(r[3] == "true" for r in prow if r[0] == method)
    metrics[method] = dict(
        k=K, scene_groups=len({info[s]["scene"] for s in sel}),
        hard_samples=f"{hard}/{K}", hard_rate=round(hard / K, 3),
        near_dup_pairs=f"{dup}/{N_PAIRS}",
        classes_covered=classes_covered(sel),
        # Khong bao cao cosine trung binh: do chinh la muc tieu cua farthest-first (vong lap).
    )
if args.pool != "full":
    metrics["pool"] = args.pool
(EV / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------- 6b. Doi chung ngau nhien nhieu seed (1 lan chay K=15 qua nho de ket luan) ----------
def score(sel):
    return dict(
        scene=len({info[s]["scene"] for s in sel}),
        hard=int(sum(info[s]["small"] > 0 for s in sel)),
        dup=int(sum(int(phash[a] - phash[b]) <= PHASH_THR for a, b in top_pairs(sel))),
        cls=classes_covered(sel),
    )


prop = score(proposed)
runs = [score(random.Random(s).sample(ids, K)) for s in range(N_SEEDS)]
multi = {"n_seeds": N_SEEDS, "pool_size": len(ids), "proposed": prop}
if args.pool != "full":
    multi["pool"] = args.pool
    multi["pool_all"] = POOL_ALL
for key_ in ("scene", "hard", "dup", "cls"):
    v = np.array([r[key_] for r in runs])
    multi[key_] = dict(
        baseline_mean=round(float(v.mean()), 2), baseline_std=round(float(v.std()), 2),
        baseline_min=int(v.min()), baseline_max=int(v.max()),
        proposed=prop[key_],
        frac_baseline_ge_proposed=round(float((v >= prop[key_]).mean()), 3),
        frac_baseline_le_proposed=round(float((v <= prop[key_]).mean()), 3),
    )
(EV / "multiseed.json").write_text(json.dumps(multi, indent=2, ensure_ascii=False), encoding="utf-8")
print("MULTISEED", json.dumps(multi, indent=2, ensure_ascii=False))

# ---------- 7. Tam anh de kiem bang mat (tai lieu noi bo, khong dua len repo) ----------
thumbs = EV / "_thumbs"
thumbs.mkdir(exist_ok=True)
html = ["<meta charset=utf-8><style>img{height:150px;margin:2px}td{vertical-align:top}</style>"]
for method, sel in (("baseline", baseline), ("proposed", proposed)):
    html.append(f"<h2>{method}</h2>")
    for r, sid in enumerate(sel, 1):
        t = thumbs / f"{sid}.jpg"
        Image.open(info[sid]["path"]).convert("RGB").resize((200, 200)).save(t)
        html.append(f"<figure style='display:inline-block;margin:4px'><img src='_thumbs/{sid}.jpg'><figcaption>{r}. {sid} | {info[sid]['scene']} | small={info[sid]['small']}</figcaption></figure>")
    html.append("<h3>Cac cap can kiem</h3>")
    for a, b in pairs_by[method]:
        html.append(f"<div><img src='_thumbs/{a}.jpg'><img src='_thumbs/{b}.jpg'> {a} - {b} (pHash dist {phash[a] - phash[b]})</div>")
(EV / "review_sheet.html").write_text("\n".join(html), encoding="utf-8")
print(json.dumps(metrics, indent=2, ensure_ascii=False))
