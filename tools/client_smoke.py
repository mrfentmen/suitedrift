"""Exercise installed MCP clients in an empty runner home. No model prompts."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def codex(env, root, server):
    home = root.parent / "codex"
    home.mkdir()
    env = dict(env, CODEX_HOME=str(home))
    (home / "config.toml").write_text(
        f'[mcp_servers.relaycheck]\ncommand = {json.dumps(server)}\ncwd = {json.dumps(str(root))}\n'
    )
    proc = subprocess.Popen(["codex", "app-server"], cwd=root, env=env, text=True,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    def send(message):
        proc.stdin.write(json.dumps(message) + "\n")
        proc.stdin.flush()

    def request(index, method, params):
        send(dict(id=index, method=method, params=params))
        for line in proc.stdout:
            msg = json.loads(line)
            if msg.get("id") == index:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg["result"]
        raise RuntimeError("Codex disconnected")
    try:
        request(1, "initialize", {"clientInfo": {"name": "relaycheck_smoke", "version": "1"},
                                  "capabilities": {"experimentalApi": True}})
        send({"method": "initialized"})
        status = request(2, "mcpServerStatus/list", {})
        tools = next(s["tools"] for s in status["data"] if s["name"] == "relaycheck")
        assert "relaycheck_status" in tools and "relaycheck_suggest" in tools, list(tools)
        print("Codex discovered", sorted(tools), flush=True)
        thread = request(3, "thread/start", {"cwd": str(root), "ephemeral": True})
        result = request(4, "mcpServer/tool/call", {"threadId": thread["thread"]["id"],
                         "server": "relaycheck", "tool": "relaycheck_status", "arguments": {}})
        assert "STALE" in json.dumps(result) and "score.py" in json.dumps(result), result
        print("Codex verified STALE for score.py")
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        root = home / "work"
        root.mkdir()
        env = dict(HOME=tmp, PATH=os.environ["PATH"], CLAUDE_CONFIG_DIR=str(home / "claude"),
                   CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", CI="true")
        def run(*args):
            return subprocess.check_output(args, cwd=root, env=env, text=True, timeout=45)
        server = shutil.which("relaycheck-mcp")
        assert server
        run("git", "init", "-q")
        source = root / "score.py"
        source.write_text("points = 2")
        run("relaycheck", "run", "python", "-B", "-c", "import score; assert score.points == 2")
        source.write_text("points = 3")
        run("claude", "mcp", "add", "--scope", "local", "relaycheck", "--", server)
        info = run("claude", "mcp", "get", "relaycheck")
        print(info, flush=True)
        assert "Connected" in info
        direct = subprocess.run(["relaycheck", "check", "--json"], cwd=root, env=env,
                                capture_output=True, text=True)
        assert direct.returncode == 1 and json.loads(direct.stdout)["changed"] == ["score.py"], direct
        codex(env, root, server)


if __name__ == "__main__":
    main()
