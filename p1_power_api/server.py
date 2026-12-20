"""Stdlib HTTP wrapper for the refinery telemetry snapshot."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from service import snapshot


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            body, code = {"status": "ok"}, 200
        elif self.path == "/telemetry":
            body, code = snapshot(), 200
        else:
            body, code = {"error": "not found"}, 404
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        return


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
