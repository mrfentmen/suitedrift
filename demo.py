"""Run a real SuiteDrift handoff in a disposable Git repository."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    cli = Path(__file__).resolve().with_name("suitedrift.py")
    # Avoid inheriting a caller's repository or index from a Git hook.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    with tempfile.TemporaryDirectory(prefix="suitedrift-demo-") as temp:
        root = Path(temp)

        def run(*args, expected=0):
            result = subprocess.run(args, cwd=root, env=env, capture_output=True, text=True)
            if result.returncode != expected:
                raise RuntimeError(
                    f"Expected exit {expected}, got {result.returncode} for {args!r}\n"
                    f"{result.stdout}{result.stderr}"
                )
            return result.stdout

        run("git", "init", "-q")
        source = root / "price.py"
        source.write_text("price = 10\n", encoding="utf-8")
        run("git", "add", "-f", "price.py")
        (root / "test_price.py").write_text(
            "from price import price\n\ndef test_price():\n    assert price == 10\n", encoding="utf-8")
        run("git", "add", "-f", "test_price.py")

        def test(price, *options, expected=0):
            code = f"from price import price; raise SystemExit(int(price != {price}))"
            run(sys.executable, cli, "run", *options, sys.executable, "-B", "-c", code,
                expected=expected)

        test(10, "--suite", "unit")
        source.write_text("price = 12\n", encoding="utf-8")
        test(12)
        test(10, "--suite", "integration", expected=1)
        report = json.loads(run(sys.executable, cli, "dashboard", "--json"))
        rows = report["suites"]
        expected = {
            "default": ("MATCH", [], "PASS"),
            "unit": ("STALE", ["price.py"], "PASS"),
            "integration": ("UNKNOWN", [], "FAIL"),
        }
        if not isinstance(rows, list) or len(rows) != len(expected):
            raise ValueError(f"Unexpected dashboard: {report}")
        for row in rows:
            suite = row["suite"]
            last = row["last_result"]
            outcome = last["status"] if isinstance(last, dict) else last
            if not {"recorded_at", "command"} <= row.keys() or (
                row["status"], row["changed"], outcome
            ) != expected.pop(suite):
                raise ValueError(f"Unexpected suite: {row}")

        print("Changed price.py from 10 to 12 after the unit run.")
        print("The default suite expects 12. The integration test still expects 10.")
        print(run(sys.executable, cli, "dashboard"), end="")
        advice = json.loads(run(sys.executable, cli, "suggest", "--suite", "unit", "--json"))
        if advice["tests"] != {"test_price.py": ["test_price.py", "price.py"]} or advice["full_suite"]:
            raise ValueError(f"Unexpected recommendation: {advice}")
        print(run(sys.executable, cli, "suggest", "--suite", "unit"), end="")


if __name__ == "__main__":
    main()
