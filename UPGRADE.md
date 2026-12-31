# Moving from RelayCheck to SuiteDrift 0.9.0b3

Use Python 3.11 or newer and Git. From the folder containing the new wheel,
create a fresh environment. Keep it outside the Git worktree you want to check.

**Windows PowerShell**

```powershell
py -3 -m venv .venv-suitedrift
.\.venv-suitedrift\Scripts\python.exe -m pip install --no-index .\suitedrift-0.9.0b3-py3-none-any.whl
.\.venv-suitedrift\Scripts\Activate.ps1
```

**macOS or Linux**

```sh
python3 -m venv .venv-suitedrift
.venv-suitedrift/bin/python -m pip install --no-index ./suitedrift-0.9.0b3-py3-none-any.whl
. .venv-suitedrift/bin/activate
```

## Update your project

1. In your Git root, copy `relaycheck.toml` to `suitedrift.toml` if the new
   file does not already exist. SuiteDrift reads the old name only when the
   new file is absent. It never merges the two files.
2. Replace `relaycheck` with `suitedrift` in scripts. Old worktree metadata
   stays in place. Rerun each suite to establish fresh evidence. For example,
   in a project using Python unittest, run the following after installing
   the project's test dependencies.

   ```sh
   suitedrift run --suite unit python -m unittest
   suitedrift check --suite unit --json
   ```

3. Replace `youssef-ali-elfar/relaycheck@…` in GitHub Actions workflows with
   `youssef-ali-elfar/suitedrift@<reviewed SHA>`. Pin a full commit SHA from
   the renamed project. Update links to [SuiteDrift](https://github.com/youssef-ali-elfar/suitedrift).
4. For MCP, install the optional dependencies with
   `python -m pip install "suitedrift-0.9.0b3-py3-none-any.whl[mcp]"` from the
   wheel folder. This may require network access. Point your client at the
   new environment's `suitedrift-mcp` executable and replace the `relaycheck_`
   prefix in tool IDs with `suitedrift_` for `status`, `history`, `dashboard`
   and `suggest`. Restart the client to refresh its tool list.
