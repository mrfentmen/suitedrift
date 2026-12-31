"""Smoke-test the pilot with the active virtual environment's installed wheel."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


PILOT = Path(__file__).resolve().with_name("pilot.py")
SECRET = "private-pilot-canary-4127"


def exercise(answers, correct, reuse):
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("GIT_", "PYTHONPATH", "PYTHONHOME"))}
    env["PILOT_PRIVATE_VALUE"] = SECRET
    env["PYTHONIOENCODING"] = "utf-8"
    with tempfile.TemporaryDirectory(prefix="relaycheck-pilot-test-") as tmp:
        proc = subprocess.run(
            [sys.executable, "-I", str(PILOT)], cwd=tmp, env=env,
            input="check\nsuggest\ndone\n" + answers, capture_output=True,
            text=True, encoding="utf-8", timeout=60,
        )
    if SECRET in proc.stdout or SECRET in proc.stderr:
        raise RuntimeError("Pilot exposed private input")
    if proc.returncode:
        raise RuntimeError(f"Pilot exited {proc.returncode}: {proc.stderr}")
    # Piped input may leave the last prompt on the result line.
    records = [line.partition("RESULT ")[2] for line in proc.stdout.splitlines()
               if "RESULT " in line]
    if len(records) != 1:
        raise RuntimeError(f"Expected one RESULT, got {len(records)}")
    result = json.loads(records[0])
    if (set(result) != {"seconds", "correct", "reuse", "commands"}
            or type(result["seconds"]) is not int or result["seconds"] < 0
            or type(result["commands"]) is not int or result["commands"] != 2
            or result["correct"] is not correct or result["reuse"] is not reuse):
        raise RuntimeError(f"Unexpected pilot result: {result!r}")


if __name__ == "__main__":
    exercise("STALE\nscore.py\ntest_score.py\nyes\n", True, True)
    exercise(f"MATCH\n{SECRET}.py\ntest_wrong.py\nno\n", False, False)
    print("Pilot smoke passed: correct and incorrect answers, privacy, result format")
