import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("meta", Path(__file__).resolve().parents[1] / "close-completed-meta-issues.py")
META = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(META)


class MetaIssueTests(unittest.TestCase):
    def test_all_children_close_only_parent_and_verify(self):
        states = {58: "open", 59: "closed", 60: "closed"}
        calls = []
        def close(repo, n):
            calls.append((repo, n))
            states[n] = "closed"
        result = META.reconcile("owner/repo", {"58": [59, 60]}, lambda r, n: {"state": states[n]}, close)
        self.assertEqual(calls, [("owner/repo", 58)])
        self.assertEqual(result[0]["result"], "closed")

    def test_open_child_and_dry_run_do_not_write(self):
        for child_state, expected in [("open", "children_open"), ("closed", "would_close")]:
            result = META.reconcile("o/r", {"58": [59]}, lambda r, n: {"state": "open" if n == 58 else child_state})
            self.assertEqual(result[0]["result"], expected)

    def test_failed_read_never_closes(self):
        writes = []
        def read(repo, n):
            if n == 60:
                raise RuntimeError("unavailable")
            return {"state": "closed" if n == 59 else "open"}
        with self.assertRaises(RuntimeError):
            META.reconcile("o/r", {"58": [59, 60]}, read, lambda r, n: writes.append(n))
        self.assertEqual(writes, [])

    def test_reopened_child_prevents_write(self):
        reads = []
        def read(repo, n):
            reads.append(n)
            return {"state": "open" if n == 58 or reads.count(59) > 1 else "closed"}
        result = META.reconcile("o/r", {"58": [59]}, read, lambda r, n: self.fail("unexpected write"))
        self.assertEqual(result[0]["result"], "children_changed")

    def test_invalid_registry_is_rejected(self):
        for children in [[], [58], [59, 59], [True], [-1], ["59"]]:
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "registry.json"
                path.write_text(json.dumps({"repository": "o/r", "parents": {"58": children}}))
                with self.assertRaises(ValueError):
                    META.load_registry(path)

    def test_write_failure_not_retried(self):
        calls = []
        def close(repo, n):
            calls.append(n)
            raise RuntimeError("uncertain")
        with self.assertRaises(RuntimeError):
            META.reconcile("o/r", {"58": [59]}, lambda r, n: {"state": "open" if n == 58 else "closed"}, close)
        self.assertEqual(calls, [58])


if __name__ == "__main__":
    unittest.main()
