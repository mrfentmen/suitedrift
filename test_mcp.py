"""End-to-end test of the installed MCP entry point with the official SDK."""
import asyncio
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(find_spec("mcp"), "optional MCP SDK not installed")
class MCPIntegration(unittest.IsolatedAsyncioTestCase):
    async def test_status_tool(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        executable = shutil.which("suitedrift-mcp")
        self.assertIsNotNone(executable, "Install SuiteDrift with the MCP extra")
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["git", "init", "-q"], cwd=directory, check=True)
            source = Path(directory) / "example.txt"
            source.write_text("one")
            params = StdioServerParameters(command=executable, args=[], cwd=directory)
            async with asyncio.timeout(60), stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    self.assertCountEqual([t.name for t in tools.tools],
                                          ["suitedrift_status", "suitedrift_history", "suitedrift_dashboard",
                                           "suitedrift_suggest"])

                    async def call(name, **params):
                        response = await session.call_tool(name, params)
                        self.assertFalse(response.isError, response.content)
                        data = getattr(response, "structuredContent", None)
                        if not data or not ("status" in data or "history" in data or "suites" in data):
                            data = json.loads(response.content[0].text)
                        return data

                    async def check(status, changed, **params):
                        data = await call("suitedrift_status", **params)
                        self.assertEqual(data["status"], status)
                        self.assertEqual(data["changed"], changed)

                    await check("UNKNOWN", [])
                    self.assertTrue((await call("suitedrift_suggest"))["full_suite"])
                    cli = Path(__file__).resolve().with_name("suitedrift.py")
                    await asyncio.to_thread(
                        subprocess.run,
                        [sys.executable, str(cli), "run", sys.executable, "-c", "pass"],
                        cwd=directory, check=True, timeout=20,
                    )
                    await check("MATCH", [])
                    source.write_text("two")
                    await check("STALE", ["example.txt"])
                    self.assertTrue((await call("suitedrift_suggest"))["full_suite"])
                    await check("UNKNOWN", [], suite="lint")
                    await asyncio.to_thread(
                        subprocess.run,
                        [sys.executable, str(cli), "run", "--suite", "lint",
                         sys.executable, "-c", "pass"],
                        cwd=directory, check=True, timeout=20,
                    )
                    await check("MATCH", [], suite="lint")
                    overview = await call("suitedrift_dashboard")
                    self.assertEqual({r["suite"]: r["status"] for r in overview["suites"]},
                                     {"default": "STALE", "lint": "MATCH"})
                    await check("STALE", ["example.txt"])
                    result = await call("suitedrift_history", suite="lint")
                    self.assertEqual(result["suite"], "lint")
                    self.assertEqual([r["status"] for r in result["history"]], ["PASS"])
                    rejected = await session.call_tool("suitedrift_history", {"suite": "../bad"})
                    self.assertTrue(rejected.isError)
                    (Path(directory) / "new.test.ts").write_text("import './new'")
                    (Path(directory) / "new.ts").write_text("export const value = 1")
                    advice = await call("suitedrift_suggest", suite="lint")
                    self.assertEqual(advice["tests"], {"new.test.ts": ["new.test.ts"]})
                    self.assertFalse(advice["full_suite"])
