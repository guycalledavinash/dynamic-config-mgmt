#!/usr/bin/env python3
"""Render validated YAML configuration as JSON for the provider ConfigMap."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("config_file", type=Path)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()

subprocess.run([sys.executable, str(Path(__file__).with_name("validate_config.py")), str(args.config_file)], check=True)
import yaml

args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(json.dumps(yaml.safe_load(args.config_file.read_text(encoding="utf-8"))), encoding="utf-8")
