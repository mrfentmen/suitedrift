![RelayCheck](relaycheck.svg)

[![Test](https://github.com/youssef-ali-elfar/relaycheck/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/youssef-ali-elfar/relaycheck/actions/workflows/test.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![Private beta](https://img.shields.io/badge/status-private%20beta-6741D9)

**Your tests passed. Has the code changed since?**

RelayCheck compares the files in your Git worktree with the ones present
when your tests passed. Hand work to another developer or coding agent with
a list of changed paths and a suggestion for which tests to rerun first.

## Run the demo

From this checkout with Git and Python 3.11+, run the demo without installing
RelayCheck.

    python demo.py

The demo edits a price in a temporary Git repository. Watch one test result
turn stale, then follow the import path to the test worth rerunning. Your
own worktree and saved results stay untouched.

[![RelayCheck demo preview](docs/preview.png)](docs/preview.png)

**Watch the video.** Sign in with repository access and open the latest
successful run on [GitHub Actions](https://github.com/youssef-ali-elfar/relaycheck/actions/workflows/test.yml?query=branch%3Amain+is%3Asuccess).
Under **Artifacts**, download `relaycheck-launch-preview`. Extract the ZIP
and play `demo.mp4` or open `index.html` for the interactive preview.
[View the page source](site/index.html).

[Quick start](#try-it) · [Dashboard](#see-every-suite-at-once) · [Test suggestions](#which-tests-should-i-run-first) · [GitHub Actions](#github-actions) · [MCP](#optional-mcp-integration)

| Last run | Current files | What to do |
| --- | --- | --- |
| Passed | `MATCH` | Continue with the recorded result. |
| Passed | `STALE` | Inspect the edits and rerun tests. |
| Failed, missing or scope changed | `UNKNOWN` | Rerun the original suite command. |

## Try it

**Private beta.** The PyPI project named `relaycheck` belongs to a different
product. Use a fresh virtual environment and install only from this checkout
or the private wheel. The distribution name is `relaycheck-cli`. The command
remains `relaycheck`. Do not install the two projects together.

With Git and Python 3.11+ in a virtual environment, install from this checkout.

    python -m pip install .
    relaycheck run python -m unittest -v
    relaycheck check --json

In your own project, replace the unittest command with your actual test suite.
Commands run from the Git root, even when called in a subdirectory. Only run
trusted commands. Edit a source file, then check again. Example output follows.

    {"status":"STALE","changed":["src/api.py"],"recorded_at":"2026-12-31T09:00:00Z","command":"python"}

| Exit | Result | Next step |
| --- | --- | --- |
| 0 | MATCH | The file contents still match the most recent successful run. |
| 1 | STALE | Review the changed paths and rerun the suite. |
| 2 | UNKNOWN | Check stderr and run the suite to establish a new baseline. |

Use `relaycheck check` for human-readable output.

## See every suite at once

    relaycheck dashboard
    relaycheck dashboard --json

The dashboard reads file contents at most once for all suites combined.
LAST RUN describes what happened then. STATUS compares the saved baseline
with the files now. A passing suite can be STALE after an edit. A failed
run leaves UNKNOWN because it clears that suite's baseline. The default
suite appears even before its first run.

JSON includes changed paths per suite. A generated dashboard exits 0 even
if some results are stale. Use `relaycheck check --suite unit` to gate a job.
Set NO_COLOR to disable terminal colors.

## Named suites and history

Give each command a separate suite so a lint run leaves your test result intact.
Place `--suite NAME` before the command you want to run.

    relaycheck run --suite unit python -m unittest -v
    relaycheck run --suite lint ruff check .
    relaycheck check --suite unit --json
    relaycheck history --suite unit --json

Suite names are case-sensitive and must match `[a-zA-Z0-9_-]{1,48}`. Omitting
`--suite` selects `default`.

### One command per suite

Starting in v0.8.1, the first completed run binds a suite to a digest of
the exact executable and arguments in order, even when the command fails.
For an existing suite without a digest, the first completed run after
upgrading sets that binding. Use the full intended command on that run.

Changing even one flag counts as a different command. For example, after
the `unit` run above, dropping `-v` still runs the tests. If they pass,
RelayCheck reports `SCOPE_CHANGED`, exits 2 and clears the baseline.
`relaycheck check --suite unit` then reports `UNKNOWN`. Rerun the original
command with `-v` to restore the baseline. Give a narrower test selection
or a different command its own suite name.

### Reading run history

`history` lists up to 20 runs per suite, newest first. For example,

    {
      "suite": "unit",
      "history": [
        {"status":"FAIL","command":"python","recorded_at":"2026-12-31T09:10:00Z","exit_code":1},
        {"status":"PASS","command":"python","recorded_at":"2026-12-31T09:00:00Z","exit_code":0}
      ]
    }

`PASS` records a successful command with stable files. `FAIL` records a failed
command. `CHANGED` means files differed between the start and end of a
successful command. Both `FAIL` and `CHANGED` invalidate the suite's baseline.
In the example, `check` returns `UNKNOWN` even though history contains a pass.
Use `check` to see paths that differ from the latest valid successful run.

## Which tests should I run first?

After editing code, use `relaycheck suggest [--suite NAME] [--json]` to
trace Python, JavaScript and TypeScript imports from tests to files changed since the suite's baseline.

    relaycheck suggest
    relaycheck suggest --suite unit --json

For example, after editing `price.py`, a report might include these fields.

    {
      "status": "STALE",
      "tests": {
        "tests/test_cart.py": ["tests/test_cart.py", "cart.py", "price.py"]
      },
      "full_suite": false,
      "reasons": []
    }

Each key in `tests` names a suggested test file. Its array shows one import
path from that test to a changed file. Here the cart test imports the cart
module, which imports the pricing code. If `full_suite` is true, run the
entire suite and check `reasons` for sources of uncertainty.

Suggestions help prioritize tests. Static imports can miss runtime dependencies
and cannot establish coverage. Keep running the full suite in CI. A generated
report exits 0 regardless of `status`. The command does not run tests.

### JavaScript and TypeScript

RelayCheck follows relative imports, re-exports and literal require calls in
.js, .jsx, .ts, .tsx, .mjs, .cjs, .mts and .cts files. It recognizes .test and .spec files
and files under __tests__. A .js import can lead to a TypeScript source.
No Node installation is needed. The scanner uses tokens and can miss runtime
dependencies. Package imports, aliases and dynamic loading can trigger a
full-suite recommendation even when some test paths are known.

### Project rules

Optionally create `relaycheck.toml` in the Git root. For example,

    full_suite_on = ["src/auth/*", "billing/tax.py"]

Patterns are case-sensitive Python fnmatch patterns on repository-relative
paths with forward slashes. A star also matches across directories. These
rules can require more testing, never suppress it. Only full_suite_on is
accepted. A malformed file triggers a full-suite recommendation on changes.
Record a new baseline after adding the configuration.

## GitHub Actions

The composite action compares a base commit with the checked-out `HEAD`.
It writes test suggestions to the GitHub Actions job summary only. It does
not post a PR comment or run your tests. Keep your regular test job enabled.

Replace `<reviewed SHA>` with the full commit SHA of the RelayCheck revision
you reviewed. While RelayCheck is private, the calling repository must have
access to use its actions.

```yaml
name: Test suggestions
on: [pull_request, push]
permissions:
  contents: read
jobs:
  suggest:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
          persist-credentials: false
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - id: relay
        uses: youssef-ali-elfar/relaycheck@<reviewed SHA>
```

Use Python 3.11 or later. The optional `base-sha` input defaults to
`github.event.pull_request.base.sha` on pull requests and
`github.event.before` on pushes. To compare against a different commit,
set `base-sha` under `with` on the RelayCheck step. Fetching full history
keeps the base available when it belongs to the checked-out history.

Later steps can read `steps.relay.outputs.full_suite` for the full-suite
recommendation, `steps.relay.outputs.changed_count` for the changed file
count and `steps.relay.outputs.test_count` for the suggested test file count.

## Optional MCP integration

Install the MCP extra from the RelayCheck checkout in your virtual environment.

    python -m pip install '.[mcp]'

Configure your MCP client to launch a local **stdio** server. Use the absolute
path to `relaycheck-mcp` in the virtual environment (`Scripts\relaycheck-mcp.exe`
on Windows or `bin/relaycheck-mcp` on macOS and Linux). Pass no arguments.
Set the working directory to the repository you want to check. For clients
that support `cwd`, the server entry can look like this.

    {
      "command": "/home/me/.venv/bin/relaycheck-mcp",
      "args": [],
      "cwd": "/home/me/projects/my-app"
    }

Run your trusted test suite with `relaycheck run` in that worktree first.
Ask the agent to call `relaycheck_status` for the current check,
`relaycheck_history` for recent runs or `relaycheck_suggest` for Python and JS/TS
test recommendations. All three tools accept an optional suite
string. Pass `{"suite":"unit"}` for unit tests or `{}` for the default suite.
The reports follow the corresponding CLI JSON formats above. No tool
can run tests, refresh the baseline or select another repository.
If the client inherits its working directory, start it from the target worktree.

The server reads files locally to compare hashes. The client receives the
report, which can include suite names, changed paths, import paths, executable names,
timestamps, outcomes and exit codes.
It may forward these details to a model provider. Use a trusted client and
check its data settings before connecting a private project.

Call `relaycheck_dashboard` with no arguments for the combined report.
It includes changed paths for all suites in the selected worktree.

## Concurrent runs

RelayCheck allows one active run per Git worktree. While it holds the lock,
a second `relaycheck run` exits with code 2 without starting its command.
`relaycheck check` reports `UNKNOWN` (exit 2). Wait for the active run to
finish and check again. The operating system releases the lock when the
RelayCheck process exits, even if it crashes.

## What a match covers

RelayCheck reads tracked and nonignored untracked files before and after a run.
It stores paths, SHA-256 hashes, a UTC timestamp, the executable name and
a command digest in the worktree Git directory. RelayCheck omits raw command
arguments and command output. Someone with the digest could guess likely
arguments and compare their digests. Keep secrets out of command arguments.
Review sensitive paths before sharing reports.

The same command can run different tests under different environments.
A match cannot prove coverage or authenticate a local record.
Ignored files, external dependencies, environment,
permissions, index-only changes and transient edits are outside this check.
Symlinks and submodules are unsupported. Keep independent CI checks enabled.

## Feedback and security

See [Contributing](CONTRIBUTING.md) for bug reports and proposed changes.
Use the [security policy](SECURITY.md) to report a vulnerability privately.
