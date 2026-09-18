import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

try:
    import yaml
except ImportError:
    yaml = None

spec = importlib.util.spec_from_file_location(
    "installed_audit", Path(__file__).resolve().parents[1] / "inspect-installed-skills.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


@unittest.skipUnless(yaml, "optional audit requires PyYAML")
class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.home = self.root / "home"
        self.repo = self.root / "repo"
        self.repo.mkdir()
        (self.repo / "skills.lock.json").write_text(json.dumps(
            {"sources": [{"skills": [{"name": "same"}]}]}))

    def skill(self, path, name="same", description="description: >-\n  first line\n  second line"):
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text(
            "---\nname: " + name + "\n" + description + "\n---\nbody\n")
        return path

    def test_origins_duplicates_counts_and_runtime(self):
        personal = self.skill(self.repo / ".agents/skills/personal", "personal")
        self.skill(self.home / "skills/.system/same")
        standalone = self.skill(self.home / "skills/same")
        (self.home / "skills/personal").symlink_to(personal, target_is_directory=True)
        for version in ("1", "2"):
            self.skill(self.home / ("plugins/cache/test/pdf/" + version + "/skills/pdf"))
        (self.home / "config.toml").write_text('[plugins."pdf@test"]\nenabled = true\n')
        before = (standalone / "SKILL.md").read_bytes()
        report = audit.inventory(self.home, self.repo, [str(standalone / "SKILL.md")])
        self.assertEqual(report["counts_by_origin"],
                         {"system": 1, "personal": 1, "locked_candidate": 1, "plugin_cache": 2})
        self.assertEqual(len(report["duplicates"]["same"]), 4)
        self.assertEqual(sum(r["runtime_observed"] for r in report["skills"]), 1)
        self.assertEqual(report["configured_enabled_plugins"], ["pdf@test"])
        self.assertEqual(report["errors"], [])
        self.assertEqual(before, (standalone / "SKILL.md").read_bytes())
        self.assertEqual(report["characters_by_origin"]["personal"]["description_chars"],
                         len("first line second line"))

    def test_invalid_yaml_dangling_and_cycle_do_not_hang(self):
        self.skill(self.home / "skills/bad", description="description: [broken")
        duplicate = self.skill(self.home / "skills/duplicate")
        (duplicate / "SKILL.md").write_text("---\nname: a\nname: b\ndescription: x\n---")
        (self.home / "skills/dangling").symlink_to(self.root / "missing")
        (self.home / "skills/cycle").symlink_to(self.home / "skills/cycle")
        result = audit.inventory(self.home, self.repo)
        self.assertEqual(len(result["errors"]), 4)
        self.assertFalse(result["skills"])
        self.assertEqual(result["runtime_evidence"], "not_supplied")

    def test_skill_file_link_is_not_read(self):
        outside = self.root / "secret"
        outside.write_text("not a skill")
        entry = self.home / "skills/filelink"
        entry.mkdir(parents=True)
        (entry / "SKILL.md").symlink_to(outside)
        result = audit.inventory(self.home, self.repo)
        self.assertEqual(len(result["errors"]), 1)
        self.assertNotIn("not a skill", json.dumps(result))

    def test_other_checkout_requires_explicit_personal_root(self):
        source = self.root / "other/.agents/skills"
        target = self.skill(source / "p", "p")
        (self.home / "skills").mkdir(parents=True)
        (self.home / "skills/p").symlink_to(target, target_is_directory=True)
        self.assertEqual(audit.inventory(self.home, self.repo)["skills"][0]["origin"], "unknown")
        result = audit.inventory(self.home, self.repo, personal_roots=[source])
        self.assertEqual(result["skills"][0]["origin"], "personal")

    def test_absent_home_is_not_an_empty_success(self):
        with self.assertRaises(ValueError):
            audit.inventory(self.home, self.repo)

    def test_invalid_plugin_table_and_unmatched_runtime(self):
        self.home.mkdir()
        (self.home / "config.toml").write_text('plugins = []')
        missing = str(self.root / "not-scanned/SKILL.md")
        result = audit.inventory(self.home, self.repo, [missing])
        self.assertEqual(result["errors"][0]["error_type"], "invalid_config")
        self.assertEqual(result["unmatched_runtime_paths"], [str(Path(missing).resolve())])


if __name__ == "__main__":
    unittest.main()
