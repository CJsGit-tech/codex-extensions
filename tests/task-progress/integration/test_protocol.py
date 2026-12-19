"""Exercise the real stdio service, isolated from the user's Codex installation."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SERVER = Path(__file__).resolve().parents[3] / "plugins/task-progress/server.py"


def request(identifier, method, **params):
    return dict(jsonrpc="2.0", id=identifier, method=method, params=params)


def progress(identifier, action, **arguments):
    return request(
        identifier,
        "tools/call",
        name="progress",
        arguments=dict(action=action, **arguments),
    )


class Protocol(unittest.TestCase):
    def exchange(self, *messages):
        payload = b"".join(
            (msg if isinstance(msg, bytes) else json.dumps(msg).encode()) + b"\n"
            for msg in messages
        )
        with tempfile.TemporaryDirectory() as home:
            run = subprocess.run(
                [sys.executable, "-B", str(SERVER)],
                cwd=home,
                env=dict(os.environ, CODEX_HOME=home, CODEX_THREAD_ID="thread-a"),
                input=payload,
                capture_output=True,
                timeout=10,
                check=True,
            )
            self.assertEqual(run.stderr, b"")
            return [json.loads(line) for line in run.stdout.splitlines()]

    def test_initialize_create_and_read(self):
        plan = dict(
            id="work",
            title="配送",
            steps=[dict(id=k, title=k) for k in ("Inspect", "Fix", "Verify")],
        )
        hello, tools, created, state = self.exchange(
            request(0, "initialize", protocolVersion="2025-06-18"),
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            request(1, "tools/list"),
            progress("new", "create", payload=plan),
            progress(3, "state", chat="thread-a"),
        )
        self.assertEqual(hello["result"]["serverInfo"]["name"], "task-progress")
        self.assertIn("progress", [t["name"] for t in tools["result"]["tools"]])
        self.assertEqual(created["id"], "new")
        saved = json.loads(created["result"]["content"][0]["text"])
        self.assertTrue(saved.pop("showProgress")["view"])
        self.assertEqual(saved["display"], "embedded")
        self.assertEqual(saved["completedSteps"], 0)
        self.assertNotIn("url", saved)
        data = json.loads(state["result"]["content"][0]["text"])
        self.assertEqual(data["plans"][0]["title"], plan["title"])

    def test_writes_are_compact_and_panel_is_live(self):
        plan = dict(id="new", title="Ship", steps=[dict(id=k,title=k) for k in "abc"])
        replies = self.exchange(
            progress(1, "planning", payload={"title":"Ship"}),
            progress(2, "create", payload=dict(plan,id="older")),
            progress(3, "create", payload=plan),
            progress(4, "step", payload=dict(plan="new",step="a",status="passed",evidence="verified")),
            request(5, "tools/call", name="show_progress", arguments={}),
            progress(6, "panel"),
        )
        def data(i):
            return json.loads(replies[i]["result"]["content"][0]["text"])
        for i in (0,1,2,3,5):
            for key in ("url","openInCodex"):
                self.assertNotIn(key,data(i))
        self.assertEqual(data(1)["showProgress"],data(5)["showProgress"])
        self.assertEqual(data(3)["completedSteps"],1)
        self.assertEqual(len(data(3)["plans"]),1)
        self.assertNotIn("evidence",data(3)["plans"][0]["steps"][0])
        state=replies[4]["result"]["structuredContent"]
        self.assertEqual(len(state["plans"]),2)
        self.assertEqual(state["plans"][0]["steps"][0]["evidence"],"verified")

    def test_background_has_no_view(self):
        plan = dict(id="new", title="Ship", steps=[dict(id=k,title=k) for k in "abc"])
        reply, = self.exchange(progress(1, "create", payload=dict(plan,background=True,userRequestedBackground=True)))
        self.assertNotIn("showProgress",reply["result"]["content"][0]["text"])

    def test_session_mismatch_stays_a_tool_error(self):
        rejected, valid = self.exchange(
            progress(1, "state", chat="thread-b"), progress(2, "state")
        )
        self.assertTrue(rejected["result"]["isError"])
        self.assertIn("Session mismatch", rejected["result"]["content"][0]["text"])
        self.assertEqual(json.loads(valid["result"]["content"][0]["text"])["plans"], [])

    def test_bad_requests_do_not_end_session(self):
        replies = self.exchange(
            b"{",
            b"\xff",
            b"null",
            [],
            request(True, "ping"),
            dict(id=5, method="ping"),
            request(6, "unknown"),
            request(7, "tools/call", name="missing"),
            request(8, "tools/call", name="progress", arguments=[]),
            progress(9, "state", payload=[]),
            progress(10, "unknown"),
            request(11, "resources/read", uri="ui://missing"),
            request(12, "ping"),
        )
        self.assertEqual(
            [(r["id"], r["error"]["code"]) for r in replies[:-1]],
            [(None, -32700)] * 2
            + [(None, -32600)] * 4
            + [(6, -32601)]
            + [(n, -32602) for n in range(7, 11)]
            + [(11, -32002)],
        )
        self.assertEqual(replies[-1], dict(jsonrpc="2.0", id=12, result={}))
