"""Giao dien demo De C: bam nut de chay run_c.py va xem ket qua cung anh.

Chay:  python demo\\app.py        (mo http://localhost:8765)
Ket qua demo ghi vao demo_out/, khong de len cac tep nop bai.
Dat bien moi truong VRTSD_DIR neu bo du lieu VR-TSD nam o cho khac.
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
OUTS = {"full": ROOT / "demo_out", "curated": ROOT / "demo_out_curated"}  # moi kho ghi vao thu muc rieng
DATA = Path(os.environ.get("VRTSD_DIR", r"V:\VinUni\L-m-xi-n-Hackathon\data\VR-TSD Computer Vision Dataset"))
IMAGES = DATA / "valid" / "images"
INDEX = Path(__file__).resolve().parent / "index.html"
# Ten tep khong co dau phan cach thu muc, nen khong the thoat ra ngoai thu muc anh.
IMG_NAME = re.compile(r"^[0-9A-Za-z_\-.]+\.jpg$")

state = {"status": "idle", "pool": None, "k": None, "log": [], "started": None, "ended": None, "returncode": None}
lock = threading.Lock()


def run_job(k, pool):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    with lock:
        state.update(status="running", pool=pool, k=k, log=[], started=time.time(), ended=None, returncode=None)
    try:
        p = subprocess.Popen(
            [sys.executable, "-u", str(ROOT / "run_c.py"), "--out", str(OUTS[pool]), "--data", str(DATA), "--k", str(k), "--pool", pool],
            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        )
        for line in p.stdout:
            line = line.rstrip()
            if not line:
                continue
            with lock:
                state["log"].append(line[:300])
                del state["log"][:-300]
        p.wait()
        rc = p.returncode
    except Exception as e:  # noqa: BLE001
        with lock:
            state["log"].append(f"Loi khoi dong: {e}")
        rc = -1
    with lock:
        state.update(status="done" if rc == 0 else "error", ended=time.time(), returncode=rc)


def read_csv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def results(pool):
    OUT = OUTS[pool]
    ev = OUT / "evidence"
    need = [ev / "metrics.json", ev / "multiseed.json", ev / "selected.csv", ev / "pairs.csv", OUT / "data_manifest.csv"]
    if not all(p.exists() for p in need):
        return None
    return {
        "metrics": json.loads(need[0].read_text(encoding="utf-8")),
        "multiseed": json.loads(need[1].read_text(encoding="utf-8")),
        "selected": read_csv(need[2]),
        "pairs": read_csv(need[3]),
        "files": {r["sample_id"]: r["source_item_id"] for r in read_csv(need[4])},
        "finished_at": time.strftime("%H:%M:%S %d/%m/%Y", time.localtime(need[0].stat().st_mtime)),
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self):
        u = urlparse(self.path)
        path = u.path
        pool = parse_qs(u.query).get("pool", ["full"])[0]
        if pool not in OUTS:
            pool = "full"
        if path in ("/", "/index.html"):
            self._send(200, INDEX.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif path == "/api/status":
            with lock:
                snap = dict(state, log=list(state["log"][-60:]))
            self._json(snap)
        elif path == "/api/results":
            self._json(results(pool))
        elif path.startswith("/img/"):
            name = path[len("/img/"):]
            f = IMAGES / name
            if IMG_NAME.match(name) and ".." not in name and f.is_file():
                self._send(200, f.read_bytes(), "image/jpeg")
            else:
                self._send(404, "not found", "text/plain")
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != "/api/run":
            return self._send(404, "not found", "text/plain")
        try:
            k = int(parse_qs(u.query).get("k", ["15"])[0])
        except ValueError:
            k = 0
        pool = parse_qs(u.query).get("pool", ["full"])[0]
        if pool not in OUTS:
            return self._json({"started": False, "reason": "kho khong hop le"}, 400)
        if not 5 <= k <= 200:
            return self._json({"started": False, "reason": "K phai trong khoang 5 den 200"}, 400)
        with lock:
            if state["status"] == "running":
                return self._json({"started": False, "reason": "dang chay"}, 409)
        threading.Thread(target=run_job, args=(k, pool), daemon=True).start()
        self._json({"started": True})

    def log_message(self, *a):  # bot ghi log moi request
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)  # chi nhan ket noi tu may nay
    url = f"http://localhost:{a.port}"
    print("Demo dang chay tai", url, "- nhan Ctrl+C de dung")
    if not a.no_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
