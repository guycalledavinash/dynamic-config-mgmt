#!/usr/bin/env python3
"""Parse Kubernetes and Ansible YAML documents without contacting a cluster."""

from pathlib import Path

import yaml

for path in list(Path("kubernetes").rglob("*.yml")) + list(Path("playbooks").glob("*.yml")):
    documents = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
    if not all(document is not None for document in documents):
        raise SystemExit(f"Empty YAML document found in {path}")
    if str(path).startswith("kubernetes"):
        for document in documents:
            if not document.get("apiVersion") or not document.get("kind"):
                raise SystemExit(f"Kubernetes manifest missing apiVersion or kind: {path}")
print("YAML manifest validation passed.")
