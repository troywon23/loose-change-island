#!/usr/bin/env python3
"""Local interactive HTTP server for Loose Change Island.

Serves `island/` on http://127.0.0.1:8765 and exposes local REST endpoints so
the Mailbox, CEO notes, and Idea greenhouse work interactively without Claude.

Usage:
  python tools/island_server.py [--port 8765]
"""
import argparse
import functools
import http.server
import json
import pathlib
import sys
import time
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import island_records as R  # noqa: E402

ISLAND_DIR = HERE.parent / "island"


class IslandHandler(http.server.SimpleHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/status":
            self._send_json(200, {"ok": True, "local": True})
            return
        if parsed.path == "/api/records":
            db = R.load_records()
            cols = {c: db["collections"].get(c, []) for c in R.COLLECTIONS}
            self._send_json(200, {"exportedAt": db.get("updatedAt"), "collections": cols})
            return
        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        try:
            body = self._read_json()
        except ValueError:
            self._send_json(400, {"ok": False, "error": "invalid json"})
            return

        if parsed.path == "/api/bus":
            to_id = str(body.get("to") or "ceo")[:30]
            kind = str(body.get("kind") or "note")[:20]
            text = str(body.get("text") or "").strip()[:3000]
            if not text:
                self._send_json(400, {"ok": False, "error": "empty text"})
                return
            doc = R.post_bus("owner", to_id, kind, text)
            self._send_json(200, {"ok": True, "doc": doc})
            return

        if parsed.path.startswith("/api/asks/") and parsed.path.endswith("/answer"):
            ask_id = parsed.path[len("/api/asks/") : -len("/answer")].strip("/")
            answer = str(body.get("answer") or "").strip()[:3000]
            if not ask_id or not answer:
                self._send_json(400, {"ok": False, "error": "missing ask id or answer"})
                return
            db = R.load_records()
            doc = R.upsert_doc(
                db,
                "asks",
                ask_id,
                {"answer": answer, "answeredAt": int(time.time() * 1000), "status": "answered"},
                merge=True,
            )
            R.save_records(db, export=True)
            self._send_json(200, {"ok": True, "doc": doc})
            return

        self._send_json(404, {"ok": False, "error": "not found"})

    def log_message(self, fmt, *args):
        sys.stderr.write(f"[island_server] {fmt % args}\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    R.load_records()
    handler = functools.partial(IslandHandler, directory=str(ISLAND_DIR))
    srv = http.server.ThreadingHTTPServer((args.host, args.port), handler)
    print(f"Loose Change Island live at http://{args.host}:{args.port}/", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
