# SuiteDrift

Did the code change after your last passing test run? SuiteDrift records file fingerprints locally in Git metadata and shows which paths changed. It requires Git and Python 3.11 or later. The core CLI has no runtime dependencies.

## Try it

Install the wheel in a virtual environment with your project dependencies. In a trusted Git checkout with Python unittest tests, run the following commands.

```sh
suitedrift run python -m unittest -v
suitedrift check --json
```

Edit a source file, then repeat the check. A STALE result means the recorded files changed. MATCH applies only to the recorded scope. UNKNOWN means you need fresh evidence. Rerun the full suite when uncertain. Suggested tests do not guarantee coverage.

SuiteDrift executes the command you supply. Only run commands you trust. The optional MCP integration can expose paths and results to your client.

[Documentation](https://github.com/youssef-ali-elfar/suitedrift#readme) | [Upgrade guide](https://github.com/youssef-ali-elfar/suitedrift/blob/main/UPGRADE.md)
