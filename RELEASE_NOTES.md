# SuiteDrift 0.9.0b3

SuiteDrift is the new name for RelayCheck. This beta detects changes since a passing run, tracks suites independently and suggests which tests to rerun first. Suggestions are advisory. A matching snapshot cannot verify external services or changes outside your recorded scope.

## Install from release files

Use Git and Python 3.11 or newer. Download the wheel and SHA256SUMS from the same release. Compare the wheel digest with its entry using PowerShell or Linux.

```powershell
Get-FileHash .\suitedrift-0.9.0b3-py3-none-any.whl -Algorithm SHA256
```

```sh
sha256sum suitedrift-0.9.0b3-py3-none-any.whl
```

In a fresh virtual environment, from the download folder, run

```sh
python -m pip install --no-index ./suitedrift-0.9.0b3-py3-none-any.whl
suitedrift --help
```

Previous beta users should follow the [migration guide](https://github.com/youssef-ali-elfar/suitedrift/blob/main/UPGRADE.md). Update scripts, GitHub Actions and MCP clients to the new names. Existing RelayCheck records remain readable.
