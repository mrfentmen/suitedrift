# Contributing to SuiteDrift

Use a branch in the private repository. Keep each change focused on one observable behavior. For security concerns, follow [SECURITY.md](SECURITY.md) before opening an issue or pull request.

## Set up

Start at the root of a trusted checkout with Git and Python 3.11 or newer. Create a virtual environment and activate it in your shell.

```sh
python -m venv .venv
```

| Shell | Activation command |
| --- | --- |
| PowerShell on Windows | `.\.venv\Scripts\Activate.ps1` |
| Bash or Zsh | `source .venv/bin/activate` |

Install the editable package with the MCP dependency to cover the server tests.

```sh
python -m pip install -e ".[mcp]"
```

## Test the change

Run a focused test while iterating, for example `python -m unittest -v test_select`. Before opening a pull request, run the main checks from the repository root.

```sh
suitedrift run python -m unittest -v
suitedrift check --json
suitedrift dashboard --json
python demo.py
python tools/pilot_test.py
```

Expect a passing suite and a `MATCH` for the default suite immediately afterward. If files changed during the run, inspect the edits and rerun. Test suggestions only prioritize work. Keep the full suite in CI.

## Submit a pull request

- Reproduce the behavior with a small synthetic fixture. Use a temporary Git repository for worktree tests.
- Include a regression test and update the relevant examples when behavior changes.
- Describe the previous and expected behavior, commands run, platform, and any checks you skipped. Review the [CI workflow](.github/workflows/test.yml) for packaging and platform checks.
- Remove private paths, credentials, customer data, and raw agent transcripts from examples, screenshots, and logs. Keep beta artifacts within the authorized group.
