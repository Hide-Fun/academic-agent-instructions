"""Validate scoped global operational rules and isolated installation/rollback."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class GlobalOperationalRulesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.bundle = self.root / 'bundle'
        self.docs = self.bundle / 'academic-agent-instructions' / 'docs'
        shutil.copytree(ROOT / 'global/docs', self.docs)
        self.agents = self.bundle / 'AGENTS.md'
        self.agents.write_text((ROOT / 'global/AGENTS.md.in').read_text())
        for path in self.bundle.rglob('*.md'):
            path.write_text(path.read_text().replace('{{GLOBAL_DOCS_ROOT}}', str(self.docs)))

    def validate(self):
        return subprocess.run(['bash', str(ROOT / 'scripts/validate-global-install.sh'),
                               '--bundle-root', str(self.bundle), '--reference-docs-root', str(self.docs)],
                              capture_output=True, text=True)

    def test_current_rules_pass(self):
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unapproved_rules_still_fail(self):
        original = self.agents.read_text()
        for extra in ['\nquarto render\n', '\n| xlsx/xls形式の表データ更新 | ggplot2 |\n']:
            with self.subTest(extra=extra):
                self.agents.write_text(original + extra)
                self.assertIn('R-project-specific', self.validate().stderr)
        self.agents.write_text(original)
        (self.docs / 'extra.md').write_text('| report/bookの生成・修正 | quarto render |\n')
        self.assertIn('R-project-specific', self.validate().stderr)

    def test_install_and_restore_existing_files(self):
        source = self.root / 'source'
        shutil.copytree(ROOT / 'global', source / 'global')
        (source / 'scripts').mkdir()
        for name in ['manage-global.sh', 'install-global.sh', 'validate-global-install.sh']:
            shutil.copy2(ROOT / 'scripts' / name, source / 'scripts' / name)
        def run(args):
            return subprocess.run(args, cwd=source, check=True, capture_output=True, text=True)
        run(['git', 'init', '-q'])
        run(['git', 'add', '.'])
        run(['git', '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
             '-c', 'commit.gpgsign=false', 'commit', '-qm', 'Test source'])
        home = self.root / 'home'
        library = home / 'academic-agent-instructions'
        library.mkdir(parents=True)
        (home / 'AGENTS.md').write_text('existing instructions\n')
        (library / 'existing.txt').write_text('existing library\n')
        base = ['bash', str(source / 'scripts/manage-global.sh')]
        run(base + ['install', '--codex-home', str(home)])
        run(base + ['validate', '--codex-home', str(home)])
        self.assertIn('readxl::read_excel()', (home / 'AGENTS.md').read_text())
        backups = list((home / 'backups/academic-agent-instructions').iterdir())
        self.assertEqual(len(backups), 1)
        run(base + ['rollback', '--codex-home', str(home), '--backup', str(backups[0])])
        self.assertEqual((home / 'AGENTS.md').read_text(), 'existing instructions\n')
        self.assertEqual((library / 'existing.txt').read_text(), 'existing library\n')


if __name__ == '__main__':
    unittest.main()
