# SuiteDrift for VS Code

**What changed since your tests passed?** See each suite's status in Explorer, inspect changed files and review which test to run first.

![SuiteDrift in a disposable VS Code project](https://youssef-ali-elfar.github.io/suitedrift/explorer.png)

## First run

1. Install Git and Python 3.11 or newer. SuiteDrift includes its own CLI for the editor. No separate pip install is needed.
2. Open a trusted local Git project. Run **SuiteDrift: Get Started** from the Command Palette. For a virtual environment, set **SuiteDrift: Python Path** to the full path of its Python executable in user settings.
3. Choose **SuiteDrift: Record Test Run**. Select unittest, pytest or Node's built-in test runner. Review the project root and command before approving. Install your project's own dependencies first.
4. After a passing run, edit an imported source file and save. In **Explorer → SuiteDrift**, expand the stale suite and **Suggested tests**. Hover over a suggestion to see its import path. Use the play icon to review and run one file.

## Reading results

- **MATCH** means saved files in scope still match. Environment and coverage are outside this check.
- **STALE** means the files changed. A single-file rerun does not refresh the suite baseline. Record another full run to do that.
- **UNKNOWN** means no usable passing result. The default suite may be unused alongside the named suites.
- **Unavailable** means the scan failed. Check Git, Python and any custom CLI path.

Full runs use the Git root and a separate name for each runner. Failures clear that suite's passing result. Suggestions are advisory. Respect full-suite warnings. The Node runner requires Node.js and compatible tests. For custom runners or TypeScript projects needing a loader, use your normal command in the terminal.

## Settings and privacy

The extension scans saved files locally on startup and after saves in trusted workspaces. It never runs tests automatically. Disable `suitedrift.refreshOnSave` for large repositories. Refresh manually after terminal commands, branch switches or external edits. Each folder has a 30-second scan limit and a 4 MiB output limit.

Set `suitedrift.executable` only to override the bundled CLI with a trusted absolute path. The bundle does not add a command to your terminal. [Standalone CLI instructions](https://github.com/youssef-ali-elfar/suitedrift#try-it) · [Report a problem](https://github.com/youssef-ali-elfar/suitedrift/issues)
