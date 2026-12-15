#!/usr/bin/env python3
"""Validate payment configuration before it is published."""

import argparse
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services"))
from config_client import validate_config


parser = argparse.ArgumentParser()
parser.add_argument("config_file", type=Path)
args = parser.parse_args()

try:
    document = yaml.safe_load(args.config_file.read_text(encoding="utf-8"))
    validate_config(document)
except (OSError, ValueError, yaml.YAMLError) as error:
    print(f"Configuration validation failed: {error}", file=sys.stderr)
    raise SystemExit(1)

print(f"Configuration {document['version']} is valid.")
