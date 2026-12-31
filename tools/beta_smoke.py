"""Verify the installed wheel from a disposable Git checkout, without activation."""
import json
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile


def main():
    scripts = Path(sysconfig.get_path("scripts"))
    cli = scripts / ("relaycheck.exe" if os.name == "nt" else "relaycheck")
    if not cli.is_file():
        raise RuntimeError(f"Install the wheel into this environment first: {cli}")
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("GIT_", "PYTHONPATH", "PYTHONHOME"))}
    env["PYTHONNOUSERSITE"] = "1"
    with tempfile.TemporaryDirectory(prefix="relaycheck-beta-") as tmp:
        root = Path(tmp)

        def run(*args, expected=0):
            result = subprocess.run(args, cwd=root, env=env, text=True,
                                    capture_output=True, timeout=30)
            if result.returncode != expected:
                raise RuntimeError(f"{args!r}: expected {expected}, got {result.returncode}"
                                   f"\n{result.stdout}{result.stderr}")
            return result.stdout

        def report(action, expected=0):
            return json.loads(run(cli, action, "--suite", "unit", "--json", expected=expected))

        run("git", "init", "-q")
        price = root / "price.py"
        price.write_text("price = 10\n", encoding="utf-8")
        (root / "test_price.py").write_text(
            "import unittest\nfrom price import price\n"
            "class Price(unittest.TestCase):\n"
            "    def test_price(self): self.assertEqual(price, 10)\n", encoding="utf-8")
        run("git", "add", "-f", "price.py", "test_price.py")
        command = (cli, "run", "--suite", "unit", sys.executable, "-B")
        run(*command, "-m", "unittest")
        match = report("check")
        if match["status"] != "MATCH" or match["changed"] != []:
            raise RuntimeError(match)
        price.write_text("price = 12\n", encoding="utf-8")
        stale = report("check", expected=1)
        if stale["status"] != "STALE" or stale["changed"] != ["price.py"]:
            raise RuntimeError(stale)
        advice = report("suggest")
        if (advice["status"] != "STALE" or advice["full_suite"]
                or advice["tests"] != {"test_price.py": ["test_price.py", "price.py"]}):
            raise RuntimeError(advice)
        print("MATCH -> STALE: test_price.py -> price.py")
        run(*command, "-c", "pass", expected=2)
        history = report("history")["history"]
        if history[0]["status"] != "SCOPE_CHANGED" or report("check", 2)["status"] != "UNKNOWN":
            raise RuntimeError(history)
        print("SCOPE_CHANGED -> UNKNOWN: installed CLI smoke test passed")


if __name__ == "__main__":
    main()
