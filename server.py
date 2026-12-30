#!/usr/bin/env python3
"""
Manhattan 5 lb. GRE Timed Test Taker — Local Web Server
Serves the web UI, chapter JSON data, per-user email & progress repository,
Admin Analytics API, and fast Retina PDF slices via warm macOS PDFKit renderer.
"""

import hashlib
import json
import mimetypes
import os
import re
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = ROOT_DIR / "public"
DATA_DIR = ROOT_DIR / "data"
CACHE_DIR = ROOT_DIR / ".cache" / "slices"
USERS_DB_FILE = DATA_DIR / "users_db.json"
LEGACY_PROGRESS_FILE = DATA_DIR / "user_progress.json"
BOOK_PDF = ROOT_DIR / "book.pdf"
RENDERER_BIN = ROOT_DIR / "bin" / "pdf_renderer"
ADMIN_SECRET = os.environ.get("ADMIN_SECRET", "gre2026")

SPANS_RE = re.compile(r"^\d+:\d+(?:\.\d+)?:\d+(?:\.\d+)?(?:,\d+:\d+(?:\.\d+)?:\d+(?:\.\d+)?)*$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class SwiftPDFRenderer:
    def __init__(self, bin_path: Path, pdf_path: Path):
        self.bin_path = bin_path
        self.pdf_path = pdf_path
        self.lock = threading.Lock()
        self.proc = None
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self._start()

    def _start(self):
        if self.proc is not None:
            try:
                self.proc.kill()
            except Exception:
                pass
        self.proc = subprocess.Popen(
            [str(self.bin_path), str(self.pdf_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        banner = self.proc.stdout.readline().strip()
        if not banner.startswith("READY"):
            raise RuntimeError(f"PDF renderer failed to start: {banner}")

    def render_slice(self, spans_str: str, scale: float = 2.25) -> Path:
        scale = max(1.0, min(3.5, round(scale, 2)))
        key = hashlib.sha1(f"{spans_str}@{scale}".encode("utf-8")).hexdigest()[:24]
        out_path = CACHE_DIR / f"{key}.png"
        if out_path.exists() and out_path.stat().st_size > 0:
            return out_path

        with self.lock:
            if out_path.exists() and out_path.stat().st_size > 0:
                return out_path
            tmp_path = CACHE_DIR / f"{key}.{threading.get_ident()}.tmp.png"
            cmd = f"RENDER|{tmp_path}|{scale}|{spans_str}\n"
            try:
                if self.proc is None or self.proc.poll() is not None:
                    self._start()
                self.proc.stdin.write(cmd)
                self.proc.stdin.flush()
                resp = self.proc.stdout.readline().strip()
            except Exception:
                self._start()
                self.proc.stdin.write(cmd)
                self.proc.stdin.flush()
                resp = self.proc.stdout.readline().strip()

            if resp.startswith("OK") and tmp_path.exists():
                tmp_path.replace(out_path)
                return out_path
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise RuntimeError(f"Render failed for {spans_str}: {resp}")


renderer = None
db_lock = threading.Lock()


def default_progress():
    return {"attempts": {}, "flagged": {}, "settings": {"defaultTimeSec": 45}}


def load_users_db() -> dict:
    if not USERS_DB_FILE.exists():
        return {"users": {}}
    try:
        data = json.loads(USERS_DB_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("users"), dict):
            return data
    except Exception:
        pass
    return {"users": {}}


def save_users_db(db: dict):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp = USERS_DB_FILE.with_suffix(".tmp.json")
    tmp.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(USERS_DB_FILE)


def load_legacy_progress() -> dict:
    if not LEGACY_PROGRESS_FILE.exists():
        return default_progress()
    try:
        return json.loads(LEGACY_PROGRESS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return default_progress()


def summarize_user(u: dict) -> dict:
    prog = u.get("progress") or default_progress()
    attempts = (prog.get("attempts") or {})
    flagged = (prog.get("flagged") or {})
    att_vals = list(attempts.values())
    solved = len(att_vals)
    graded = [a for a in att_vals if a.get("correct") is not None]
    correct = sum(1 for a in graded if a.get("correct") is True)
    timed = [a for a in att_vals if (a.get("limitSec") or 0) > 0]
    on_time = sum(1 for a in timed if a.get("onTime"))
    total_ms = sum(a.get("timeMs") or 0 for a in att_vals)

    # Per-chapter mini summary
    by_chapter = {}
    for key, att in attempts.items():
        sec_id = key.split(":")[0]
        c = by_chapter.setdefault(sec_id, {"solved": 0, "correct": 0, "graded": 0, "timeMs": 0})
        c["solved"] += 1
        c["timeMs"] += att.get("timeMs") or 0
        if att.get("correct") is not None:
            c["graded"] += 1
            if att.get("correct") is True:
                c["correct"] += 1

    return {
        "name": u.get("name", ""),
        "email": u.get("email", ""),
        "createdAt": u.get("createdAt"),
        "lastActiveAt": u.get("lastActiveAt"),
        "solved": solved,
        "graded": len(graded),
        "correct": correct,
        "accuracyPct": round((correct / len(graded)) * 100, 1) if graded else None,
        "avgSec": round((total_ms / solved) / 1000.0, 1) if solved else None,
        "onTimePct": round((on_time / len(timed)) * 100, 1) if timed else None,
        "totalStudyMs": total_ms,
        "flaggedCount": sum(1 for v in flagged.values() if v),
        "chapters": by_chapter,
    }


class GREHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send_json(self, data, status=200):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_bytes(self, raw: bytes, content_type: str, cache_control: str = "no-cache", status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", cache_control)
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(body.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/api/health":
            return self._send_json({"ok": True, "mode": "local", "hasServerSlice": True})

        if path == "/api/manifest":
            mf = DATA_DIR / "manifest.json"
            if not mf.exists():
                return self._send_json({"error": "Manifest not found"}, 404)
            return self._send_bytes(mf.read_bytes(), "application/json; charset=utf-8", "no-cache")

        if path == "/api/builtin/manifest":
            mf = DATA_DIR / "builtin" / "manifest.json"
            if not mf.exists():
                return self._send_json({"error": "Built-in manifest not found"}, 404)
            return self._send_bytes(mf.read_bytes(), "application/json; charset=utf-8", "no-cache")

        if path.startswith("/api/builtin/chapter/"):
            sec_id = path[len("/api/builtin/chapter/"):].strip("/")
            if not re.match(r"^[a-z0-9\-]+$", sec_id):
                return self._send_json({"error": "Invalid chapter id"}, 400)
            cf = DATA_DIR / "builtin" / "chapters" / f"{sec_id}.json"
            if not cf.exists():
                return self._send_json({"error": "Chapter not found"}, 404)
            return self._send_bytes(cf.read_bytes(), "application/json; charset=utf-8", "no-cache")

        if path.startswith("/api/chapter/"):
            sec_id = path[len("/api/chapter/"):].strip("/")
            if not re.match(r"^[a-z0-9\-]+$", sec_id):
                return self._send_json({"error": "Invalid chapter id"}, 400)
            cf = DATA_DIR / "chapters" / f"{sec_id}.json"
            if not cf.exists():
                return self._send_json({"error": "Chapter not found"}, 404)
            return self._send_bytes(cf.read_bytes(), "application/json; charset=utf-8", "no-cache")

        if path == "/api/progress":
            email = ((qs.get("email") or [""])[0]).strip().lower()
            with db_lock:
                db = load_users_db()
                if email and email in db["users"]:
                    return self._send_json(db["users"][email].get("progress") or default_progress())
            return self._send_json(load_legacy_progress())

        if path == "/api/admin/users":
            key = ((qs.get("key") or [""])[0]).strip()
            if key != ADMIN_SECRET:
                return self._send_json({"error": "Invalid admin passcode"}, 401)
            with db_lock:
                db = load_users_db()
                users = [summarize_user(u) for u in db["users"].values()]
            users.sort(key=lambda x: x.get("lastActiveAt") or 0, reverse=True)
            return self._send_json({"users": users, "totalUsers": len(users)})

        if path == "/api/slice":
            spans = (qs.get("spans") or [""])[0].strip()
            scale_str = (qs.get("scale") or ["2.25"])[0]
            if not spans or not SPANS_RE.match(spans):
                return self._send_json({"error": "Invalid spans parameter"}, 400)
            try:
                scale = float(scale_str)
                img_path = renderer.render_slice(spans, scale=scale)
                return self._send_bytes(
                    img_path.read_bytes(),
                    "image/png",
                    "public, max-age=31536000, immutable",
                )
            except Exception as exc:
                return self._send_json({"error": str(exc)}, 500)

        rel = "index.html" if path in ("", "/") else path.lstrip("/")
        target = (PUBLIC_DIR / rel).resolve()
        if not str(target).startswith(str(PUBLIC_DIR.resolve())) or not target.is_file():
            return self._send_json({"error": "Not found"}, 404)

        ctype, _ = mimetypes.guess_type(str(target))
        return self._send_bytes(target.read_bytes(), ctype or "application/octet-stream", "no-cache")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/login":
            try:
                payload = self._read_json_body()
                name = str(payload.get("name") or "").strip()[:100]
                email = str(payload.get("email") or "").strip().lower()[:160]
                if not name or not EMAIL_RE.match(email):
                    return self._send_json({"error": "Please enter a valid name and email address."}, 400)

                now_ms = int(time.time() * 1000)
                with db_lock:
                    db = load_users_db()
                    is_first_user = len(db["users"]) == 0
                    if email not in db["users"]:
                        initial_prog = load_legacy_progress() if is_first_user else default_progress()
                        db["users"][email] = {
                            "name": name,
                            "email": email,
                            "createdAt": now_ms,
                            "lastActiveAt": now_ms,
                            "progress": initial_prog,
                        }
                    else:
                        db["users"][email]["name"] = name
                        db["users"][email]["lastActiveAt"] = now_ms
                    user = db["users"][email]
                    save_users_db(db)
                return self._send_json({
                    "ok": True,
                    "user": {"name": user["name"], "email": user["email"]},
                    "progress": user.get("progress") or default_progress(),
                })
            except Exception as exc:
                return self._send_json({"error": str(exc)}, 400)

        if path == "/api/progress":
            try:
                payload = self._read_json_body()
                if not isinstance(payload, dict):
                    raise ValueError("Expected JSON object")
                email = str(payload.get("email") or "").strip().lower()
                progress_data = payload.get("progress") if "progress" in payload else payload
                now_ms = int(time.time() * 1000)

                with db_lock:
                    db = load_users_db()
                    if email and email in db["users"]:
                        db["users"][email]["progress"] = progress_data
                        db["users"][email]["lastActiveAt"] = now_ms
                        save_users_db(db)
                    else:
                        tmp = LEGACY_PROGRESS_FILE.with_suffix(".tmp.json")
                        tmp.write_text(json.dumps(progress_data, ensure_ascii=False, indent=2), encoding="utf-8")
                        tmp.replace(LEGACY_PROGRESS_FILE)
                return self._send_json({"ok": True})
            except Exception as exc:
                return self._send_json({"error": str(exc)}, 400)

        return self._send_json({"error": "Not found"}, 404)


def main():
    global renderer
    port = int(os.environ.get("PORT", "8765"))
    renderer = SwiftPDFRenderer(RENDERER_BIN, BOOK_PDF)
    server = ThreadingHTTPServer(("127.0.0.1", port), GREHandler)
    print(f"Manhattan 5 lb. GRE Test Taker running at http://127.0.0.1:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
