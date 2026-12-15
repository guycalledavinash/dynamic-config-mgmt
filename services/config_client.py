"""Validated configuration retrieval with a disk-backed last-known-good cache."""

import json
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


def validate_config(config):
    if not isinstance(config, dict):
        raise ValueError("configuration must be a mapping")
    payment = config.get("payment", {})
    cache = config.get("cache", {})
    if not isinstance(config.get("version"), str) or not config["version"]:
        raise ValueError("configuration version is required")
    if not isinstance(payment.get("timeout_seconds"), int) or not 1 <= payment["timeout_seconds"] <= 60:
        raise ValueError("payment.timeout_seconds must be an integer from 1 to 60")
    if not isinstance(payment.get("retry_count"), int) or not 0 <= payment["retry_count"] <= 10:
        raise ValueError("payment.retry_count must be an integer from 0 to 10")
    if not isinstance(payment.get("circuit_breaker_enabled"), bool):
        raise ValueError("payment.circuit_breaker_enabled must be a boolean")
    if not isinstance(payment.get("simulate_failure"), bool):
        raise ValueError("payment.simulate_failure must be a boolean")
    if not isinstance(cache.get("max_stale_seconds"), int) or not 1 <= cache["max_stale_seconds"] <= 3600:
        raise ValueError("cache.max_stale_seconds must be an integer from 1 to 3600")
    return config


class ConfigClient:
    def __init__(self, url, cache_file, timeout=2):
        self.url = url
        self.cache_file = Path(cache_file)
        self.timeout = timeout
        self.config = self._read_cache()
        self.last_provider_error = None

    def _read_cache(self):
        try:
            return validate_config(json.loads(self.cache_file.read_text(encoding="utf-8")))
        except (OSError, ValueError, json.JSONDecodeError):
            return None

    def refresh(self):
        try:
            with urlopen(self.url, timeout=self.timeout) as response:
                candidate = validate_config(json.loads(response.read().decode("utf-8")))
            self.cache_file.parent.mkdir(parents=True, exist_ok=True)
            self.cache_file.write_text(json.dumps(candidate), encoding="utf-8")
            self.config = candidate
            self.last_provider_error = None
        except (URLError, OSError, ValueError, json.JSONDecodeError) as error:
            self.last_provider_error = str(error)
        return self.config

    def status(self):
        if not self.config:
            return {"available": False, "source": "none", "reason": "no valid cached configuration"}
        cached_at = self.cache_file.stat().st_mtime if self.cache_file.exists() else time.time()
        age_seconds = int(time.time() - cached_at)
        return {
            "available": True,
            "version": self.config["version"],
            "source": "provider" if not self.last_provider_error else "last-known-good-cache",
            "age_seconds": age_seconds,
            "stale": age_seconds > self.config["cache"]["max_stale_seconds"],
        }
