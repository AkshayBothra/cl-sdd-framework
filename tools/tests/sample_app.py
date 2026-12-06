"""Test helper: tiny stdlib HTTP app. Usage: sample_app.py --port N [--db PATH]"""
import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/health":
            self._send(200, b"ok", "text/plain")
        elif u.path == "/add":
            q = parse_qs(u.query)
            try:
                total = float(q["a"][0]) + float(q["b"][0])
            except (KeyError, ValueError, IndexError):
                self._send(400, b"bad request", "text/plain")
                return
            total = int(total) if total == int(total) else total
            self._send(200, json.dumps({"sum": total}).encode(), "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--db", default="")
    args = ap.parse_args()
    HTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
