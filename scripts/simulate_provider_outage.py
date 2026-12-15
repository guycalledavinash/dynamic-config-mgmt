#!/usr/bin/env python3
"""Show the configured startup and outage behavior without Kubernetes."""

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from services.config_client import ConfigClient

config = {
    "version": "v1",
    "payment": {"timeout_seconds": 5, "retry_count": 3, "circuit_breaker_enabled": True, "simulate_failure": False},
    "cache": {"max_stale_seconds": 300},
}
with tempfile.TemporaryDirectory() as directory:
    cache = Path(directory) / "payment.json"
    cache.write_text(json.dumps(config), encoding="utf-8")
    client = ConfigClient("http://unavailable-provider/v1/config/payment", cache)
    with patch("services.config_client.urlopen", side_effect=URLError("provider unavailable")):
        client.refresh()
    print(json.dumps(client.status()))
