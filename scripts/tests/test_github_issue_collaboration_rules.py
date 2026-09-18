"""Evaluate distributed and installed policies with Codex, without executing Git."""
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / '.agents/skills/github-issue-collaboration/assets/github-issue-collaboration.rules'
ACTIVE = ROOT / '.codex/rules/github-issue-collaboration.rules'


class CollaborationRulesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.codex = shutil.which('codex')
        if not cls.codex:
            raise unittest.SkipTest('Codex CLI is needed to evaluate execution rules')

    def decision(self, rules, argv):
        command = [self.codex, 'execpolicy', 'check']
        for path in rules:
            command.extend(['--rules', str(path)])
        result = subprocess.run(command + ['--'] + argv, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)['decision']

    def test_reviewed_integration_has_approval_path_without_relaxing_recovery(self):
        cases = [
            ('prompt', ['git', 'merge', '--ff-only', 'codex/reviewed-change']),
            ('prompt', ['git', 'merge', 'feature']),
            ('allow', ['git', 'merge-base', '--is-ancestor', 'main', 'feature']),
            ('allow', ['git', 'status', '--short']),
            ('allow', ['git', 'pull', '--ff-only', '--no-rebase', '--no-autostash', 'origin', 'main']),
            ('forbidden', ['git', 'reset', '--hard']),
            ('forbidden', ['git', 'restore', '.']),
            ('forbidden', ['git', 'clean', '-fd']),
            ('forbidden', ['git', 'rebase', 'main']),
            ('forbidden', ['git', 'cherry-pick', 'HEAD']),
            ('forbidden', ['git', 'push', '--force', 'origin', 'main']),
            ('forbidden', ['git', 'push', '--porcelain', '--force', 'origin', 'main']),
            ('forbidden', ['gh', 'pr', 'merge', '--admin', '12']),
            ('allow', ['gh', 'pr', 'merge', '--match-head-commit', 'a' * 40, '--squash', '12']),
        ]
        for policy in (TEMPLATE, ACTIVE):
            for expected, argv in cases:
                with self.subTest(policy=policy, argv=argv):
                    self.assertEqual(self.decision([policy], argv), expected)

    def test_old_forbidden_layer_still_blocks_new_approval_path(self):
        with tempfile.TemporaryDirectory() as directory:
            old = Path(directory) / 'old.rules'
            old.write_text('prefix_rule(pattern=["git", "merge"], decision="forbidden")\n')
            self.assertEqual(self.decision([TEMPLATE, old], ['git', 'merge', '--ff-only', 'feature']), 'forbidden')

    def test_installed_rules_hash_matches_manifest(self):
        manifest = json.loads((ROOT / '.github/github-issue-collaboration.json').read_text())
        self.assertEqual(manifest['rules_sha256'], hashlib.sha256(ACTIVE.read_bytes()).hexdigest())


if __name__ == '__main__':
    unittest.main()
