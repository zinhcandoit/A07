import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import starter
import v2
DEFAULT_INPUT = BASE_DIR / "db" / "sample_v2.json"


class TestBai3V2(unittest.TestCase):
    def setUp(self):
        self.input_path = Path(os.environ.get("TEST_INPUT_JSON", DEFAULT_INPUT))
        with open(self.input_path, "r", encoding="utf-8") as f:
            self.rows = json.load(f)

    def test_process_orders_and_v1_parity(self):
        results = v2.process_orders(self.rows)
        self.assertEqual(len(results), len(self.rows))
        for item, res in zip(self.rows, results):
            self.assertEqual(res["id"], item["id"])
            if item.get("eligible") == item.get("subtotal"):
                self.assertEqual(res, starter.solve(item))

    def test_cli_file_and_stdin(self):
        file_run = subprocess.run(
            [sys.executable, str(SRC_DIR / "v2.py"), str(self.input_path)],
            capture_output=True,
            text=True,
            check=True,
        )
        stdin_run = subprocess.run(
            [sys.executable, str(SRC_DIR / "v2.py")],
            input=self.input_path.read_text(encoding="utf-8"),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(file_run.stdout), json.loads(stdin_run.stdout))


if __name__ == "__main__":
    unittest.main()
