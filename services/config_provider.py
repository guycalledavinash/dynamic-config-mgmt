"""Small file-backed HTTP provider for local dynamic-configuration demonstrations."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from config_client import validate_config

CONFIG_FILE = Path(os.getenv("CONFIG_FILE", "/config/payment.json"))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            self._respond(200, {"status": "ok"})
            return
        if self.path != "/v1/config/payment":
            self._respond(404, {"error": "not found"})
            return
        try:
            config = validate_config(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
            self._respond(200, config)
        except (OSError, ValueError, json.JSONDecodeError):
            self._respond(503, {"error": "configuration unavailable"})

    def log_message(self, format, *args):
        return

    def _respond(self, status, body):
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


ThreadingHTTPServer(("0.0.0.0", int(os.getenv("PORT", "8081"))), Handler).serve_forever()
