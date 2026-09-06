"""Exercise the real hook in isolated repositories; no source hooks are changed."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
HOOK = REPO_ROOT / "templates/research-r/hooks/pre-commit"


def small_pdf(text="Original", created="20260101000000", font="Helvetica"):
    """Build a valid, dependency-free one-page PDF fixture with separate metadata."""
    stream = f"BT /F1 12 Tf 20 100 Td ({text}) Tj ET\n".encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        f"<< /Type /Font /Subtype /Type1 /BaseFont /{font} >>".encode("ascii"),
        f"<< /Length {len(stream)} >>\nstream\n".encode("ascii")
        + stream + b"endstream",
        f"<< /CreationDate (D:{created}) >>".encode("ascii"),
    ]
    result = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, content in enumerate(objects, 1):
        offsets.append(len(result))
        result.extend(f"{number} 0 obj\n".encode("ascii") + content + b"\nendobj\n")
    start = len(result)
    result.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets[1:]:
        result.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    result.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R /Info 6 0 R >>\n"
        f"startxref\n{start}\n%%EOF\n".encode("ascii")
    )
    return bytes(result)


@unittest.skipUnless(shutil.which("git") and shutil.which("bash"), "Git and Bash required")
class PDFSVGHookCommitContentTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="pdf-svg-hook-test-")
        self.addCleanup(self.temporary.cleanup)
        self.repo = Path(self.temporary.name)
        self.env = os.environ.copy()
        self.env.update({
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "Hook Test",
            "GIT_AUTHOR_EMAIL": "hook-test@example.invalid",
            "GIT_COMMITTER_NAME": "Hook Test",
            "GIT_COMMITTER_EMAIL": "hook-test@example.invalid",
        })
        self.git("init", "--quiet")
        hook = self.repo / ".git/hooks/pre-commit"
        shutil.copyfile(HOOK, hook)
        hook.chmod(0o755)
        self.original = small_pdf()
        (self.repo / "figure.pdf").write_bytes(self.original)
        (self.repo / "figure.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>\n')
        (self.repo / "notes.txt").write_text("Original note\n")
        self.git("add", "figure.pdf", "figure.svg", "notes.txt")
        self.git("commit", "--quiet", "-m", "Baseline fixture")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo, env=self.env,
            capture_output=True, check=True,
        ).stdout

    def names(self, *args):
        return set(self.git(*args).decode().splitlines())

    def assert_pdf_excluded_but_commit_succeeds(self, changed):
        (self.repo / "figure.pdf").write_bytes(changed)
        (self.repo / "notes.txt").write_text("Updated note\n")
        self.git("add", "figure.pdf", "notes.txt")
        intended = self.names("diff", "--cached", "--name-only")
        staged_pdf = self.git("rev-parse", ":figure.pdf")
        self.assertEqual(intended, {"figure.pdf", "notes.txt"})
        self.git("commit", "--quiet", "-m", "Update fixture outputs")
        committed = self.names("show", "--format=", "--name-only", "HEAD")
        self.assertEqual(committed, {"notes.txt"})
        self.assertEqual(intended - committed, {"figure.pdf"})
        self.assertNotEqual(staged_pdf, self.git("rev-parse", "HEAD:figure.pdf"))
        self.assertEqual(self.git("show", "HEAD:figure.pdf"), self.original)
        self.assertEqual((self.repo / "figure.pdf").read_bytes(), changed)
        self.assertEqual(self.git("status", "--porcelain").decode().strip(), "M figure.pdf")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), b"")

    def test_metadata_only_change_is_preserved_but_not_committed(self):
        changed = small_pdf(created="20260102000000")
        self.assertNotEqual(changed, self.original)
        self.assert_pdf_excluded_but_commit_succeeds(changed)

    def test_visible_text_and_font_change_is_also_excluded(self):
        self.assert_pdf_excluded_but_commit_succeeds(
            small_pdf(text="Revised", font="Times-Roman")
        )

    def test_changed_svg_keeps_corresponding_pdf(self):
        changed = small_pdf(text="Revised")
        (self.repo / "figure.pdf").write_bytes(changed)
        (self.repo / "figure.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"><text>Revised</text></svg>\n'
        )
        self.git("add", "figure.pdf", "figure.svg")
        self.git("commit", "--quiet", "-m", "Update both formats")
        self.assertEqual(self.names("show", "--format=", "--name-only", "HEAD"),
                         {"figure.pdf", "figure.svg"})
        self.assertEqual(self.git("show", "HEAD:figure.pdf"), changed)
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_standalone_pdf_stays_in_commit(self):
        changed = small_pdf(text="Standalone")
        (self.repo / "standalone.pdf").write_bytes(changed)
        self.git("add", "standalone.pdf")
        self.git("commit", "--quiet", "-m", "Add standalone fixture")
        self.assertEqual(self.git("show", "HEAD:standalone.pdf"), changed)
        self.assertEqual(self.git("status", "--porcelain"), b"")


if __name__ == "__main__":
    unittest.main()
