# RelayCheck

**Did the code change after the last test run?** Check before handing work
from one developer or coding agent to another in the same Git worktree.

## Try it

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

Use plain relaycheck check for human-readable output. A failed command clears
the old result. A run that leaves files changed cannot produce a fresh result.
Older prototype records require one new run after upgrade.

## Concurrent runs

RelayCheck allows one active run per Git worktree. While it holds the lock,
a second `relaycheck run` exits with code 2 without starting its command.
`relaycheck check` reports `UNKNOWN` (exit 2). Wait for the active run to
finish and check again. The operating system releases the lock when the
RelayCheck process exits, even if it crashes.

Each worktree keeps one result. Running a different command replaces the
previous result. For example, a successful lint run after a test run means
`MATCH` now refers to lint.

## What a match covers

RelayCheck reads tracked and nonignored untracked files before and after a run.
It stores paths, SHA-256 hashes, a UTC timestamp and the executable name in the
worktree Git directory. Arguments and command output stay out of the record.
Paths can be sensitive. Review them before sharing reports.

A match alone cannot identify the suite, prove coverage or
authenticate a local record. Ignored files, external dependencies, environment,
permissions, index-only changes and transient edits are outside this check.
Symlinks and submodules are unsupported. Keep independent CI checks enabled.
