# SuiteDrift for VS Code

See which local test results still match your saved files. This preview uses the SuiteDrift Beta 3 CLI. It never launches tests or updates baselines.

## Explore results

Open **Explorer → SuiteDrift** or run **View: Open View...** and choose SuiteDrift.
Expand a suite to inspect the last recorded run. For stale suites, expand
**Changed files** or **Suggested tests**. Hover over a test for the import path.
Suggestions are loaded on demand and cached until the next refresh. Use the
refresh icon after a terminal run. If the changed paths differ between scans,
refresh before using suggestions.

Suggestions use static imports in Python, JavaScript and TypeScript. Follow
any full-suite warning even when tests are listed. Suggestions help prioritize
reruns and cannot establish coverage.

## Install

1. Install Git and the [SuiteDrift CLI](https://github.com/youssef-ali-elfar/suitedrift#try-it) with Python 3.11+.
2. From a successful [extension build](https://github.com/youssef-ali-elfar/suitedrift/actions/workflows/editor.yml), download the suitedrift-vsix artifact while signed in to GitHub and unzip it. In VS Code run **Extensions: Install from VSIX** and select the .vsix file.
3. Open a trusted local Git project. If the bar says Setup, click it and set **SuiteDrift: Executable** in user settings to the absolute path returned by `(Get-Command suitedrift).Source` in PowerShell or `command -v suitedrift` in a POSIX shell. Use a trusted installation outside the project.

## Try it

In a Python unittest project run `suitedrift run --suite unit python -m unittest` in the terminal. Run **SuiteDrift: Refresh Results**. After a passing run, edit and save a tracked source file. Click the status bar and select the STALE suite to filter changed paths.

- MATCH means the files in scope still match. It does not verify environment or coverage.
- STALE means at least one path changed.
- UNKNOWN means no usable passing baseline. An unused default suite can show UNKNOWN alongside a named suite.
- Unavailable means the CLI could not produce a dashboard. Check Git, the executable and the output of `suitedrift dashboard --json`.

Each trusted workspace folder is scanned on startup and after saves, with a 900 ms delay. Unsaved buffers are excluded. Refresh manually after terminal runs, external edits or branch switches. Disable `suitedrift.refreshOnSave` for large repositories. Scans time out after 30 seconds per folder and allow up to 4 MiB of output. No telemetry or network access is added by the extension.
