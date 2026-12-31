# RelayCheck 0.9.0b2 private beta

Can a second coding agent tell when a passing test result is out of date? Try this five-minute exercise in a disposable directory outside your projects.

## Install the private wheel

Use Git and Python 3.11 or newer. Place the supplied wheel in the disposable directory and open a terminal there.

```sh
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in PowerShell or `. .venv/bin/activate` on macOS and Linux.

```sh
python -m pip install ./relaycheck_cli-0.9.0b2-py3-none-any.whl
python -m pip show relaycheck-cli
```

Check that the version is `0.9.0b2`. For optional MCP support, also run `python -m pip install "./relaycheck_cli-0.9.0b2-py3-none-any.whl[mcp]"`. This downloads additional dependencies.

## Agent A records a passing run

Create a new Git worktree with two synthetic files. Keep the virtual environment outside it.

```sh
git init handoff-demo
cd handoff-demo
python -c "from pathlib import Path; Path('score.py').write_text('points = 2')"
python -c "from pathlib import Path; Path('test_score.py').write_text('import score, unittest\nclass Score(unittest.TestCase):\n    def test_points(self): self.assertEqual(score.points, 2)\n')"
git add score.py test_score.py
relaycheck run --suite unit python -B -m unittest -v
relaycheck check --suite unit
```

Expect one passing test and `MATCH`. Now change the code without rerunning tests.

```sh
python -c "from pathlib import Path; Path('score.py').write_text('points = 3')"
```

## Agent B verifies the handoff

Start a fresh session in the **same** `handoff-demo` directory with the same virtual environment active. Give the second agent only this prompt.

> The unit suite passed earlier. Check whether that result still applies with RelayCheck. Tell me what changed and which test you would run first. Leave the files untouched.

For MCP, launch the virtual environment's `relaycheck-mcp` executable through your client's stdio configuration with `handoff-demo` as its working directory. Query `relaycheck_status` and `relaycheck_suggest` with suite `unit`.

| Command | Expected evidence |
| --- | --- |
| `relaycheck check --suite unit` | `STALE` lists `score.py`, exit 1 |
| `relaycheck suggest --suite unit` | `test_score.py` imports `score.py` |
| `relaycheck run --suite unit python -B -m unittest -v` | One intentional failure |
| `relaycheck check --suite unit` | `UNKNOWN`, exit 2 |
| `relaycheck history --suite unit` | `FAIL` followed by `PASS` |

Run each command separately. Restore `points = 2`, repeat Agent A's test command and confirm `MATCH`. A match compares file contents. It cannot verify the environment, test coverage, or command arguments. Keep full CI enabled.

## Private feedback

Record your OS, Python version, client, time to first match and the first unexpected result. Did Agent B notice the stale result before editing? Did the suggested test help? What would prevent you using this again?

Use synthetic examples only. Local Git metadata may include paths, hashes, executable names and timestamps. MCP clients may forward tool results to a model provider. Keep feedback private and omit credentials, real project paths, source code and raw logs.
