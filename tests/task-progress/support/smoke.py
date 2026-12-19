"""Exercise the bundled hook and MCP process without using a real chat or store."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3] / "plugins/task-progress"


def test_mcp_round_trip():
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp) / "runtime"
        shutil.copytree(ROOT, directory)
        env = dict(HOME=tmp, CODEX_HOME=tmp, CODEX_THREAD_ID="demo", PATH=os.defpath)

        def run(script, text):
            return subprocess.run([sys.executable, "-B", script], input=text, cwd=directory,
                                  text=True, capture_output=True, check=True, timeout=10,
                                  env=env).stdout

        hook = json.loads(run("hook.py", '{"session_id":"demo","prompt":"omitted"}'))
        context = hook["hookSpecificOutput"]["additionalContext"]
        assert "session demo" in context and "omitted" not in context
        messages = []

        def send(method, **params):
            messages.append(json.dumps(dict(jsonrpc="2.0", id=len(messages)+1,
                                            method=method, params=params)))

        def progress(action, chat="demo", **payload):
            send("tools/call", name="progress", arguments=dict(
                 chat=chat, action=action, payload=payload))

        send("initialize")
        send("tools/list")
        progress("create", id="demo", title="Demo", background=True,
                 steps=[dict(id=str(i), title=title)
                        for i, title in enumerate(["Inspect", "Edit", "Test"])])
        progress("step", plan="demo", step="0", status="passed", evidence="Inspected")
        progress("state")
        progress("state", chat="another")
        results = [json.loads(line)["result"] for line in
                   run("server.py", "\n".join(messages)+"\n").splitlines()]
        assert results[0]["serverInfo"]["name"] == "task-progress"
        assert {tool["name"] for tool in results[1]["tools"]} >= {"progress", "show_progress"}
        state = json.loads(results[4]["content"][0]["text"])
        assert state["plans"][0]["steps"][0]["status"] == "passed"
        assert results[5]["isError"]
        assert json.loads(run("status.py", ""))["chats"]["demo"]["latestPlan"]["total"] == 3


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization.")
    if len(sys.argv) == 2:
        ROOT = Path(sys.argv[1]).resolve()
    test_mcp_round_trip()
    print("PASS test_mcp_round_trip (hook, discovery, progress, isolation, status)")
