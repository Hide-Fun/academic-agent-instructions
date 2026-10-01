import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest import mock
from test_manage_locked_skills import LockedSkillManagementTests, MODULE


class SystemCoexistenceTests(unittest.TestCase):
    make_skill = LockedSkillManagementTests.make_skill
    def test_preference_retirement_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve() / "home"
            target = self.make_skill(home / "skills", "same", "standalone")
            system = self.make_skill(home / "skills/.system", "same", "system")
            system_hash = MODULE.tree_hash(system)
            lock = {"system_skills": ["same"], "sources": [{
                "classification": "official", "commit": "1"*40, "id": "test",
                "skills": [{"name": "same", "sha256": MODULE.tree_hash(target)}]}]}
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                MODULE.inspect_or_dry_run(lock, home, True)
                MODULE.retirement(lock, home, "same", False)
            self.assertIn("system-conflict-retire-explicitly", output.getvalue())
            self.assertTrue(target.exists())
            with mock.patch.object(MODULE, "require_clean_repository", return_value="2"*40):
                MODULE.retirement(lock, home, "same", True)
            backup = next((home / "backups/retired-locked-skills").iterdir())
            self.assertFalse(target.exists())
            MODULE.validate_installed(lock, home)
            with mock.patch.object(MODULE, "require_clean_repository", return_value="2"*40):
                MODULE.install_locked_skills(lock, home, None, True)
            self.assertFalse(target.exists())
            MODULE.rollback_retirement(home, str(backup))
            self.assertTrue(target.exists())
            self.assertEqual(MODULE.tree_hash(system), system_hash)
            with self.assertRaises(MODULE.SkillManagementError):
                MODULE.rollback_retirement(home, str(backup))

    def test_modified_and_occupied_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve() / "home"
            target = self.make_skill(home / "skills", "same", "standalone")
            self.make_skill(home / "skills/.system", "same", "system")
            expected = MODULE.tree_hash(target)
            lock = {"sources": [{"skills": [{"name": "same", "sha256": expected}]}]}
            original = (target / "SKILL.md").read_text()
            (target / "SKILL.md").write_text(original + "modified")
            with self.assertRaises(MODULE.SkillManagementError):
                MODULE.retirement(lock, home, "same", True)
            (target / "SKILL.md").write_text(original)
            with mock.patch.object(MODULE, "require_clean_repository", return_value="2"*40):
                MODULE.retirement(lock, home, "same", True)
            backup = next((home / "backups/retired-locked-skills").iterdir())
            target.mkdir()
            with self.assertRaises(MODULE.SkillManagementError):
                MODULE.rollback_retirement(home, str(backup))
            self.assertEqual(MODULE.tree_hash(backup / "same"), expected)

    def test_absent_system_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve() / "home"
            target = self.make_skill(home / "skills", "same", "standalone")
            lock = {"system_skills": ["same"], "sources": [{
                "classification": "official", "commit": "1"*40,
                "skills": [{"name": "same", "sha256": MODULE.tree_hash(target)}]}]}
            MODULE.validate_installed(lock, home)
            self.assertFalse(MODULE.system_supplies(home, {"name": "same"}))
            with self.assertRaises(MODULE.SkillManagementError):
                MODULE.retirement(lock, home, "same", False)


class SkillSelectionCliTests(unittest.TestCase):
    def test_regular_mode_accepts_multiple_skills(self):
        with mock.patch("sys.argv", ["manage-locked-skills.py", "verify-lock", "--skill", "openai-docs", "--skill", "i-have-adhd"]), contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(MODULE.main(), 0)
        self.assertIn("locked_skills=2", output.getvalue())

    def test_retirement_receives_one_name(self):
        with mock.patch("sys.argv", ["manage-locked-skills.py", "retire-inspect", "--skill", "openai-docs"]), mock.patch.object(MODULE, "resolve_codex_home", return_value=Path("/tmp/fixture")), mock.patch.object(MODULE, "retirement") as retire:
            self.assertEqual(MODULE.main(), 0)
        self.assertEqual(retire.call_args.args[2:], ("openai-docs", False))

    def test_retirement_rejects_multiple_names(self):
        with mock.patch("sys.argv", ["manage-locked-skills.py", "retire", "--skill", "openai-docs", "--skill", "i-have-adhd"]):
            with self.assertRaisesRegex(MODULE.SkillManagementError, "exactly one"):
                MODULE.main()

    def test_retirement_rollback_rejects_selection(self):
        with mock.patch("sys.argv", ["manage-locked-skills.py", "retire-rollback", "--skill", "openai-docs"]):
            with self.assertRaisesRegex(MODULE.SkillManagementError, "not valid"):
                MODULE.main()
