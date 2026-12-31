"""Private, offline RelayCheck handoff exercise with disposable synthetic data."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import time


def exercise(root, git, relay):
    env = {key: value for key, value in os.environ.items()
           if not key.upper().startswith(("GIT_", "RELAYCHECK_"))}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               PYTHONDONTWRITEBYTECODE="1")

    def run(*args, expected=(0,)):
        result = subprocess.run(
            args, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, errors="replace", timeout=60,
        )
        if result.returncode not in expected:
            raise RuntimeError("An exercise command failed unexpectedly.")
        return result

    run(git, "init", "-q", "--template=")
    source = root / "score.py"
    source.write_text("points = 2\n", encoding="utf-8")
    (root / "test_score.py").write_text(
        "import unittest\nimport score\n\n"
        "class Score(unittest.TestCase):\n"
        "    def test_points(self):\n"
        "        self.assertEqual(score.points, 2)\n", encoding="utf-8",
    )
    run(git, "add", "score.py", "test_score.py")
    tests = (relay, "run", "--suite", "unit", sys.executable, "-B", "-m", "unittest", "-v")
    if "Ran 1 test" not in run(*tests).stderr:
        raise RuntimeError("Could not verify the initial test run.")
    source.write_text("points = 3\n", encoding="utf-8")

    print("A teammate handed you a project after a passing unit test run.")
    print("Find the current result status, the changed source file, and the test to run first.")
    print("Type check, suggest, help, or done. The timer starts now.")
    start = time.monotonic()
    commands = 0
    while True:
        action = input("> ").strip().lower()
        if action == "done":
            break
        if action == "help":
            commands += 1
            print("check compares files with the last successful run.")
            print("suggest traces dependencies. Type done when ready to answer.")
        elif action in ("check", "suggest"):
            commands += 1
            print(run(relay, action, "--suite", "unit", expected=(0, 1, 2)).stdout.strip())
        else:
            print("Available commands: check, suggest, help, done.")
    answers = tuple(input(prompt).strip().lower() for prompt in (
        "Current status? ", "Changed source filename? ", "First test filename? ",
    ))
    seconds = int(time.monotonic() - start)
    while True:
        reuse = input("Would you use RelayCheck again? (yes/no) ").strip().lower()
        if reuse in ("yes", "no", "y", "n"):
            break
    rerun = run(*tests, expected=(1,))
    if "FAIL: test_points" not in rerun.stderr or "AssertionError: 3 != 2" not in rerun.stderr:
        raise RuntimeError("Could not verify the expected assertion failure.")
    print("\nVerified the test now fails. The disposable project will be removed.")
    return dict(seconds=seconds, correct=answers == ("stale", "score.py", "test_score.py"),
                reuse=reuse in ("yes", "y"), commands=commands)


def main():
    git = shutil.which("git")
    relay = shutil.which("relaycheck", path=sysconfig.get_path("scripts"))
    if not git or not relay:
        print("Install Git and use the Python environment containing RelayCheck.", file=sys.stderr)
        return 1
    try:
        with tempfile.TemporaryDirectory(prefix="relaycheck-pilot-") as directory:
            result = exercise(Path(directory), git, relay)
    except (EOFError, KeyboardInterrupt):
        print("\nPilot cancelled. No result collected.", file=sys.stderr)
        return 1
    except (OSError, RuntimeError, subprocess.SubprocessError):
        print("Pilot could not finish. Check Git and the RelayCheck installation.", file=sys.stderr)
        return 1
    print("RESULT", json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
