"""Mock payment API that refreshes configuration without a process restart."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from config_client import ConfigClient

CLIENT = ConfigClient(
    os.getenv("CONFIG_PROVIDER_URL", "http://config-provider:8081/v1/config/payment"),
    os.getenv("CONFIG_CACHE_FILE", "/tmp/payment-config.json"),
)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        config = CLIENT.refresh()
        if self.path == "/config":
            self._respond(200 if config else 503, {"config": config, "status": CLIENT.status()})
            return
        if self.path == "/healthz":
            healthy = bool(config) and not config["payment"]["simulate_failure"]
            self._respond(200 if healthy else 503, {"status": "ok" if healthy else "unhealthy", "config": CLIENT.status()})
            return
        if self.path == "/pay":
            if not config:
                self._respond(503, {"error": "no valid configuration is available"})
            elif config["payment"]["simulate_failure"]:
                self._respond(503, {"error": "simulated payment failure", "version": config["version"]})
            else:
                self._respond(200, {"result": "accepted", "timeout_seconds": config["payment"]["timeout_seconds"], "version": config["version"]})
            return
        self._respond(404, {"error": "not found"})

    def log_message(self, format, *args):
        return

    def _respond(self, status, body):
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


ThreadingHTTPServer(("0.0.0.0", int(os.getenv("PORT", "8080"))), Handler).serve_forever()
