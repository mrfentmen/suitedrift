"""Run on Windows with the beta wheel path as the only argument."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main(wheel):
    if os.name != "nt":
        raise SystemExit("Windows is required for the .bat launcher smoke test.")
    here = Path(__file__).resolve().parent
    env = dict(os.environ, RELAYCHECK_NO_PAUSE="1", PIP_NO_INDEX="1")
    env.pop("VIRTUAL_ENV", None)
    with tempfile.TemporaryDirectory(prefix="RelayCheck pilot test ") as tmp:
        root = Path(tmp)
        launcher = "Start-RelayCheck.bat"
        for name in (launcher, "pilot.py"):
            shutil.copyfile(here / name, root / name)

        def launch(success=True):
            result = subprocess.run(
                ["cmd.exe", "/d", "/c", launcher], cwd=root, env=env,
                input="check\nsuggest\ndone\nSTALE\nscore.py\ntest_score.py\nyes\n",
                capture_output=True, text=True, errors="replace", timeout=180,
            )
            if (result.returncode == 0) != success:
                raise RuntimeError(result.stdout + result.stderr)
            if success:
                records = [json.loads(line[7:]) for line in result.stdout.splitlines()
                           if line.startswith("RESULT ")]
                if len(records) != 1 or not records[0]["correct"] or records[0]["commands"] != 2:
                    raise RuntimeError(result.stdout)
            return result.stdout

        if "Missing or damaged" not in launch(False) or (root / ".venv").exists():
            raise RuntimeError("A missing wheel must stop setup")
        destination = root / wheel.name
        shutil.copyfile(wheel, destination)
        launch()
        cli = root / ".venv" / "Scripts" / "relaycheck.exe"
        before = cli.stat().st_mtime_ns
        if "Installing RelayCheck offline" in launch() or cli.stat().st_mtime_ns != before:
            raise RuntimeError("The second run reinstalled RelayCheck")
        destination.write_bytes(b"damaged wheel")
        if "Missing or damaged" not in launch(False):
            raise RuntimeError("Cached installation hid a damaged wheel")
    print("Launcher passed: spaces, offline setup, reuse, missing and damaged wheels")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/launcher_smoke.py path/to/relaycheck-wheel.whl")
    main(Path(sys.argv[1]).resolve(strict=True))
