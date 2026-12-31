#!/usr/bin/env python3
"""POC-only credential preflight; it deliberately does not contact a database."""

import os
import sys

username = os.getenv("DB_USERNAME", "")
password = os.getenv("DB_PASSWORD", "")
if len(username) < 3 or len(password) < 12:
    print("Mock database credential preflight failed.", file=sys.stderr)
    raise SystemExit(1)
print("Mock database credential preflight passed.")
