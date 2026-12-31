"""Exercise existing worktrees across the RelayCheck rename."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import suitedrift


class Upgrade(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git = self.root / ".git"
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

    def cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, str(Path(suitedrift.__file__).resolve()), *args],
            cwd=self.root, text=True, capture_output=True, timeout=30,
        )
        self.assertEqual(result.returncode, code, result)
        if "--json" in args:
            return json.loads(result.stdout)

    def legacy(self, suite):
        self.cli("run", "--suite", suite, sys.executable, "-c", "pass")
        suffix = "" if suite == "default" else "-" + suite.encode().hex()
        for path in self.git.glob(f"suitedrift{suffix}.*json"):
            path.rename(path.with_name(path.name.replace("suitedrift", "relaycheck")))
        self.assertTrue((self.git / f"relaycheck{suffix}.json").exists())

    def test_existing_default_and_new_suite(self):
        self.legacy("default")
        self.assertEqual(self.cli("check", "--json")["status"], "MATCH")
        self.cli("run", "--suite", "api", sys.executable, "-c", "pass")
        self.assertTrue((self.git / "suitedrift-617069.json").exists())
        rows = self.cli("dashboard", "--json")["suites"]
        self.assertEqual([(r["suite"], r["status"]) for r in rows],
                         [("api", "MATCH"), ("default", "MATCH")])

    def test_legacy_scope_survives_invalidation(self):
        self.legacy("api")
        self.cli("run", "--suite", "api", sys.executable, "-c", "x=1", code=2)
        rows = self.cli("dashboard", "--json")["suites"]
        self.assertEqual(rows[0]["last_result"], "SCOPE_CHANGED")
        self.cli("run", "--suite", "api", sys.executable, "-c", "pass")
        history = self.cli("history", "--suite", "api", "--json")["history"]
        self.assertEqual([r["status"] for r in history], ["PASS", "SCOPE_CHANGED", "PASS"])
        self.assertTrue((self.git / "relaycheck-617069.json").exists())
        self.assertFalse(list(self.git.glob("suitedrift-617069.*")))

    def test_legacy_lock_blocks_new_runner(self):
        with (self.git / "relaycheck.lock").open("a+b") as stream:
            suitedrift.acquire_lock(stream)
            self.cli("run", sys.executable, "-c", "pass", code=2)
        self.assertFalse((self.git / "suitedrift.json").exists())
