from __future__ import annotations

import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
BATCH = REPOSITORY_ROOT / "scripts" / "batch-generate-atomic-analysis-skills.py"
GENERATOR_TEST = Path(__file__).with_name("test_generate_atomic_analysis_skill.py")


def load_valid_manifest() -> dict:
    spec = importlib.util.spec_from_file_location("generator_test_fixture", GENERATOR_TEST)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load generator fixture")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.valid_manifest()


class BatchGenerateAtomicAnalysisSkillsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root_a = self.base / "root-a"
        self.root_b = self.base / "root-b"
        self.root_a.mkdir()
        self.root_b.mkdir()
        self.manifest = load_valid_manifest()
        self.manifest_path = self.base / "manifest.json"
        self.manifest_path.write_text(
            json.dumps(self.manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def batch_data(self) -> dict:
        return {
            "schema_version": "1.0",
            "bindings": self.manifest["bindings"],
            "create_new_families": [self.manifest["name"]],
            "manifests": [{"family_id": self.manifest["name"], "manifest": "manifest.json"}],
        }

    def run_batch(self, data: dict | None = None) -> subprocess.CompletedProcess[str]:
        batch_path = self.base / "batch.json"
        batch_path.write_text(
            json.dumps(data or self.batch_data(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return subprocess.run(
            [
                "python3", str(BATCH), "--batch", str(batch_path),
                "--output-root-a", str(self.root_a), "--output-root-b", str(self.root_b),
            ],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_two_roots_are_byte_equivalent_and_indexed(self) -> None:
        result = self.run_batch()
        self.assertEqual(result.returncode, 0, result.stderr)
        files_a = {
            path.relative_to(self.root_a): path.read_bytes()
            for path in self.root_a.rglob("*") if path.is_file()
        }
        files_b = {
            path.relative_to(self.root_b): path.read_bytes()
            for path in self.root_b.rglob("*") if path.is_file()
        }
        self.assertEqual(files_a, files_b)
        self.assertIn(Path("atomic-analysis-acceptance-index.json"), files_a)
        self.assertIn(Path("atomic-analysis-acceptance-report.md"), files_a)

    def test_preflight_collision_prevents_partial_generation_and_double_generation(self) -> None:
        target = self.root_b / self.manifest["name"]
        target.mkdir()
        sentinel = target / "sentinel"
        sentinel.write_text("preserve\n", encoding="utf-8")
        collision = self.run_batch()
        self.assertEqual(collision.returncode, 2)
        self.assertIn("target collision", collision.stderr)
        self.assertFalse((self.root_a / self.manifest["name"]).exists())
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "preserve\n")

        sentinel.unlink()
        target.rmdir()
        first = self.run_batch()
        self.assertEqual(first.returncode, 0, first.stderr)
        before = {
            path.relative_to(self.root_a): path.read_bytes()
            for path in self.root_a.rglob("*") if path.is_file()
        }
        second = self.run_batch()
        self.assertEqual(second.returncode, 2)
        self.assertIn("target collision", second.stderr)
        after = {
            path.relative_to(self.root_a): path.read_bytes()
            for path in self.root_a.rglob("*") if path.is_file()
        }
        self.assertEqual(before, after)

    def test_create_new_set_must_be_complete(self) -> None:
        data = self.batch_data()
        data["create_new_families"] = []
        result = self.run_batch(data)
        self.assertEqual(result.returncode, 2)
        self.assertIn("exactly equal", result.stderr)
        self.assertEqual(list(self.root_a.iterdir()), [])
        self.assertEqual(list(self.root_b.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
