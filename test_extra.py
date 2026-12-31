"""Exercise the machine-readable handoff contract in real Git worktrees."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


CLI = Path(__file__).resolve().with_name("suitedrift.py")


class JsonHandoff(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.record = self.root / ".git" / "suitedrift.json"
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

    def invoke(self, *args, cwd=None, expected=0):
        result = subprocess.run(
            [sys.executable, str(CLI), *args], cwd=cwd or self.root,
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, expected, result)
        return result.stdout

    def check(self, status, *paths, cwd=None):
        code = {"UNKNOWN": 2, "MATCH": 0, "STALE": 1}[status]
        output = self.invoke("check", "--json", expected=code, cwd=cwd)
        data = json.loads(output)
        self.assertEqual(data["status"], status)
        self.assertEqual(data["changed"], list(paths))
        return output

    def test_missing_result(self):
        self.check("UNKNOWN")

    def test_overlapping_runs(self):
        ready = self.root / ".git" / "ready"
        worker = """
from pathlib import Path
import time
Path('.git/ready').touch()
deadline = time.monotonic() + 45
while not Path('.git/release').exists():
    if time.monotonic() > deadline:
        raise TimeoutError('No release signal')
    time.sleep(0.05)
"""
        release = self.root / ".git" / "release"
        release.touch()
        self.invoke("run", sys.executable, "-c", worker)
        release.unlink()
        ready.unlink()
        with subprocess.Popen(
            [sys.executable, str(CLI), "run", sys.executable, "-c", worker],
            cwd=self.root,
        ) as first:
            try:
                deadline = time.monotonic() + 20
                while not ready.exists():
                    self.assertIsNone(first.poll())
                    self.assertLess(time.monotonic(), deadline, "Worker never started")
                    time.sleep(0.05)
                self.invoke("run", sys.executable, "-c", "pass", expected=2)
                self.check("UNKNOWN")
            finally:
                (self.root / ".git" / "release").touch()
            self.assertEqual(first.wait(timeout=20), 0)
        self.check("MATCH")

    def test_corrupt_result(self):
        for content in ("{", "{}"):
            with self.subTest(content=content):
                self.record.write_text(content, encoding="utf-8")
                self.check("UNKNOWN")

    def test_private_arguments_and_contents(self):
        (self.root / "config.txt").write_text("private-file-value")
        self.invoke("run", sys.executable, "-c", "pass", "private-argument")
        for text in (self.check("MATCH"), self.record.read_text(encoding="utf-8")):
            self.assertNotIn("private-file-value", text)
            self.assertNotIn("private-argument", text)

    def test_ignored_output(self):
        (self.root / ".gitignore").write_text("out.log\n")
        self.invoke("run", sys.executable, "-c", "open('out.log', 'w').close()")
        self.check("MATCH")

    def test_subdirectory_checks_entire_worktree(self):
        nested = self.root / "nested"
        nested.mkdir()
        original = self.root / "old.txt"
        original.touch()
        self.invoke("run", sys.executable, "-c", "pass", cwd=nested)
        original.unlink()
        (nested / "two words.txt").touch()
        self.check("STALE", "nested/two words.txt", "old.txt", cwd=nested)
