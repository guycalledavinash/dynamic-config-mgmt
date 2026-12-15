#!/usr/bin/env python3
"""Lightweight guard against accidentally committed credential assignments."""

import re
from pathlib import Path

pattern = re.compile(r"(?i)(password|api[_-]?key|token)\s*[:=]\s*['\"]?(?!REPLACE_|\$\{|your-|invalid|None|\")([A-Za-z0-9+/=]{12,})")
for path in Path(".").rglob("*"):
    if not path.is_file() or ".git" in path.parts or path.suffix in {".pyc"}:
        continue
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    if pattern.search(content):
        raise SystemExit(f"Possible secret found in {path}")
print("No likely committed secrets found.")
