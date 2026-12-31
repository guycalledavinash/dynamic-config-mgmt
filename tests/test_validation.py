import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ValidationTests(unittest.TestCase):
    def test_valid_configuration_is_accepted(self):
        result = subprocess.run([sys.executable, "scripts/validate_config.py", "config/payment-service.yml"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_configuration_is_rejected(self):
        result = subprocess.run([sys.executable, "scripts/validate_config.py", "config/invalid-payment-service.yml"], cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("validation failed", result.stderr)
