"""Kiem tra nhanh bai nop Day 16 - De C: dinh dang tep, tinh nhat quan giua cac bang, va nhung muc con trong.

Chay:  python check_submission.py
Thoat 1 neu co LOI (bai nop sai dinh dang); CANH BAO la viec can nhom dien them.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


MANIFEST_COLS = "sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id".split(",")
SELECTED_COLS = ["method", "rank", "sample_id", "verified", "reference", "scene_id"]
PAIRS_COLS = ["method", "left_id", "right_id", "near_duplicate", "reference"]


def read_csv(path, cols):
    if not path.exists():
        err(f"Thieu tep {path.relative_to(ROOT)}")
        return []
    with open(path, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        if rd.fieldnames != cols:
            err(f"{path.name}: tieu de cot sai, can {cols}")
        return list(rd)


# ---- submission.json ----
sub = {}
try:
    sub = json.loads((ROOT / "submission.json").read_text(encoding="utf-8"))
except Exception as e:  # noqa: BLE001
    err(f"submission.json khong doc duoc: {e}")
if sub:
    if sub.get("schema") != "day16-codex-v1":
        err("submission.json: schema phai la day16-codex-v1")
    if sub.get("track") != "C":
        err("submission.json: track phai la C")
    if not sub.get("group_id"):
        err("submission.json: thieu group_id")
    if sub.get("status") not in ("draft", "partial", "completed"):
        err("submission.json: status phai la draft, partial hoac completed")
    elif sub["status"] != "completed":
        warn(f"submission.json: status dang la '{sub['status']}', doi thanh 'completed' khi da xong")
    proto = sub.get("protocol", {})
    for key in ("pool", "split_rule", "verification_rule", "pair_review_rule", "hard_sample_rule"):
        if not proto.get(key):
            err(f"submission.json: protocol.{key} dang trong")
    for side in ("baseline", "proposed"):
        if not proto.get(side, {}).get("name"):
            err(f"submission.json: protocol.{side}.name dang trong")
    k = proto.get("k")
    if not isinstance(k, int) or not 15 <= k <= 25:
        err(f"submission.json: protocol.k phai nam trong khoang 15-25, dang la {k}")
else:
    k = None

# ---- cac bang ----
manifest = read_csv(ROOT / "data_manifest.csv", MANIFEST_COLS)
selected = read_csv(ROOT / "evidence" / "selected.csv", SELECTED_COLS)
pairs = read_csv(ROOT / "evidence" / "pairs.csv", PAIRS_COLS)

man_ids = {r["sample_id"] for r in manifest}
if len(man_ids) != len(manifest):
    err("data_manifest.csv: sample_id bi trung")
for r in manifest:
    if r["rights_status"] not in ("allowed", "review", "blocked"):
        err(f"manifest {r['sample_id']}: rights_status khong hop le")
    if r["share_allowed"] not in ("yes", "no", "review"):
        err(f"manifest {r['sample_id']}: share_allowed khong hop le")
    if r["role"] not in ("train", "dev", "pool", "test", "excluded"):
        err(f"manifest {r['sample_id']}: role khong hop le")
    if r["rights_status"] == "blocked" or r["role"] == "excluded":
        err(f"manifest {r['sample_id']}: mau bi chan/loai nhung van co trong bang")

by_method = {"baseline": [], "proposed": []}
for r in selected:
    if r["method"] not in by_method:
        err(f"selected.csv: method '{r['method']}' khong hop le")
        continue
    by_method[r["method"]].append(r)
    if r["verified"] not in ("true", "false"):
        err(f"selected.csv: verified phai la true hoac false ({r['sample_id']})")
    if r["sample_id"] not in man_ids:
        err(f"selected.csv: {r['sample_id']} khong co trong data_manifest.csv")
    row = next((m for m in manifest if m["sample_id"] == r["sample_id"]), None)
    if row and row["role"] != "pool":
        err(f"selected.csv: {r['sample_id']} phai co role=pool")
for method, rows in by_method.items():
    ranks = sorted(int(r["rank"]) for r in rows) if rows else []
    if k and ranks != list(range(1, k + 1)):
        err(f"selected.csv: {method} can du hang 1..{k}, dang co {len(rows)} dong")
    if len({r["sample_id"] for r in rows}) != len(rows):
        err(f"selected.csv: {method} co sample_id bi trung")

sel_ids = {m: {r["sample_id"] for r in rows} for m, rows in by_method.items()}
seen = set()
per_method = {"baseline": 0, "proposed": 0}
for r in pairs:
    m = r["method"]
    if m not in sel_ids:
        err(f"pairs.csv: method '{m}' khong hop le")
        continue
    per_method[m] += 1
    if r["left_id"] not in sel_ids[m] or r["right_id"] not in sel_ids[m]:
        err(f"pairs.csv: cap {r['left_id']}-{r['right_id']} khong nam trong selected.csv cua {m}")
    key = (m, frozenset((r["left_id"], r["right_id"])))
    if key in seen:
        err(f"pairs.csv: cap {r['left_id']}-{r['right_id']} bi ghi hai lan")
    seen.add(key)
    if r["near_duplicate"] not in ("true", "false"):
        err(f"pairs.csv: near_duplicate phai la true hoac false ({r['left_id']}-{r['right_id']})")
if per_method["baseline"] != per_method["proposed"]:
    err(f"pairs.csv: hai cach phai kiem cung so cap, dang la {per_method}")

# ---- cac muc con trong ----
if manifest and not all(r["rights_checked_by"] and r["rights_checked_on"] for r in manifest):
    warn("data_manifest.csv: rights_checked_by / rights_checked_on con trong, nhom can dien nguoi va ngay kiem quyen")
readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""
if "(điền phần việc)" in readme:
    warn("README.md: muc 'Demo va dong gop' con thanh vien chua dien phan viec")
for name in ("metrics.json", "multiseed.json"):
    if not (ROOT / "evidence" / name).exists():
        err(f"Thieu evidence/{name}")

for w in warnings:
    print("CANH BAO:", w)
for e in errors:
    print("LOI:", e)
print(f"\nKet qua: {len(errors)} loi, {len(warnings)} canh bao")
sys.exit(1 if errors else 0)
