"""Exercise the isolated action against committed changes in temporary repos."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ACTION = Path(__file__).resolve().with_name("relaycheck_action.py")


class ActionIntegration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        (self.repo / "model.py").write_text("value = 1\n")
        (self.repo / "test_model.py").write_text("from model import value\n")
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "commit.gpgsign=false", *args], cwd=self.repo, text=True,
        ).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "Fixture")
        return self.git("rev-parse", "HEAD")

    def action(self, *, full, changed=None, tests=None):
        summary = self.root / "summary.md"
        output = self.root / "output"
        env = dict(os.environ, RELAYCHECK_BASE=self.base,
                   GITHUB_STEP_SUMMARY=str(summary), GITHUB_OUTPUT=str(output))
        result = subprocess.run(
            [sys.executable, "-I", "-S", str(ACTION)], cwd=self.repo, env=env,
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result)
        values = dict(line.split("=", 1) for line in output.read_text().splitlines())
        self.assertEqual(values["full_suite"], str(full).lower())
        if changed is not None:
            self.assertEqual(values["changed_count"], str(changed))
        if tests is not None:
            self.assertEqual(values["test_count"], str(tests))
        report = summary.read_text(encoding="utf-8")
        self.assertTrue(report.strip())
        return report

    def test_linked_python_test(self):
        (self.repo / "model.py").write_text("value = 2\n")
        self.commit()
        report = self.action(full=False, changed=1, tests=1)
        self.assertIn("test_model.py", report)

    def test_deleted_file(self):
        (self.repo / "model.py").unlink()
        self.commit()
        self.action(full=True, changed=1)

    def test_missing_base(self):
        self.base = "f" * 40
        self.action(full=True)

    def test_unsupported_file_cannot_inject_markdown(self):
        (self.repo / "x`[click](evil)`.txt").write_text("fixture")
        self.commit()
        report = self.action(full=True, changed=1, tests=0)
        self.assertNotIn("`[click](evil)`", report)
