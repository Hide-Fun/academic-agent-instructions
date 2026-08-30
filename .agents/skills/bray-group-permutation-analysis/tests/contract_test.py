#!/usr/bin/env python3
"""Package-local static contract test; no research analysis is executed."""

from __future__ import annotations

import subprocess
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


class PackageContractTest(unittest.TestCase):
    def test_quick_validator_accepts_package(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, str(root / "scripts" / "quick_validate.py")],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_quick_validator_rejects_step_parity_failure(self) -> None:
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / source.name
            shutil.copytree(source, root)
            params = root / "references" / "data_preprocessing_params.json"
            data = json.loads(params.read_text(encoding="utf-8"))
            data["step_order"] = ["PREP-99"] if data["step_order"] else ["PREP-99"]
            params.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(root / "scripts" / "quick_validate.py")],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(":step-parity:", result.stdout)


if __name__ == "__main__":
    unittest.main()
