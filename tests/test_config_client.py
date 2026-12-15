import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from services.config_client import ConfigClient


VALID = {
    "version": "v1",
    "payment": {"timeout_seconds": 5, "retry_count": 3, "circuit_breaker_enabled": True, "simulate_failure": False},
    "cache": {"max_stale_seconds": 300},
}


class Response:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps(VALID).encode("utf-8")


class InvalidResponse(Response):
    def read(self):
        return b'{"version":"broken"}'


class NonMappingResponse(Response):
    def read(self):
        return b'[]'


class ConfigClientTests(unittest.TestCase):
    def test_provider_config_is_cached_and_used_during_outage(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "payment.json"
            client = ConfigClient("http://provider/v1/config/payment", cache)
            with patch("services.config_client.urlopen", return_value=Response()):
                self.assertEqual(client.refresh()["version"], "v1")
            with patch("services.config_client.urlopen", side_effect=URLError("offline")):
                self.assertEqual(client.refresh()["payment"]["timeout_seconds"], 5)
            self.assertEqual(client.status()["source"], "last-known-good-cache")

    def test_invalid_provider_data_does_not_replace_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "payment.json"
            cache.write_text(json.dumps(VALID), encoding="utf-8")
            client = ConfigClient("http://provider/v1/config/payment", cache)
            with patch("services.config_client.urlopen", return_value=InvalidResponse()):
                self.assertEqual(client.refresh()["version"], "v1")
            with patch("services.config_client.urlopen", return_value=NonMappingResponse()):
                self.assertEqual(client.refresh()["version"], "v1")
            self.assertEqual(client.status()["source"], "last-known-good-cache")

    def test_startup_without_provider_or_cache_is_unavailable(self):
        with tempfile.TemporaryDirectory() as directory:
            client = ConfigClient("http://provider/v1/config/payment", Path(directory) / "missing.json")
            with patch("services.config_client.urlopen", side_effect=URLError("offline")):
                self.assertIsNone(client.refresh())
            self.assertFalse(client.status()["available"])
