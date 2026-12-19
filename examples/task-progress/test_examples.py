"""Three disposable Task Progress scenarios. Every request starts a new MCP process."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Examples(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        source = Path(__file__).resolve().parents[2] / "plugins/task-progress"
        self.root = shutil.copytree(source, self.home / "runtime")
        self.ids = dict(plan="order", step="verify", check="value")

    def call(self, name="progress", chat="store", **args):
        packet = dict(jsonrpc="2.0", id=1, method="tools/call",
                      params=dict(name=name, arguments=args))
        result = subprocess.check_output(
            [sys.executable, "-B", "server.py"], cwd=self.root, timeout=10,
            env=dict(HOME=str(self.home), CODEX_HOME=str(self.home),
                     CODEX_THREAD_ID=chat, PATH=os.defpath),
            input=json.dumps(packet) + "\n", text=True)
        reply = json.loads(result)["result"]
        self.assertFalse(reply.get("isError"), reply)
        data = (json.loads(reply["content"][0]["text"]) if name == "progress"
                else reply["structuredContent"])
        self.assertFalse({"url", "tabAction", "openInCodex"} & data.keys())
        return data

    def start(self, title, expected):
        steps = [dict(id=k, title=k.title()) for k in ("read", "verify", "report")]
        steps[1]["checks"] = [dict(id="value", kind="validation", mode="evidence",
                                   title=title, expected=expected)]
        plan = self.call(action="create", payload=dict(id="order", title=title, steps=steps))
        self.assertEqual(plan["display"], "embedded")
        self.advance("read")
        self.call(action="step", payload=dict(plan="order", step="verify", status="running"))

    def advance(self, step):
        for status in ("running", "passed"):
            self.call(action="step", payload=dict(plan="order", step=step, status=status,
                                                  evidence="Fixture processed"))

    def record(self, run, valid, evidence):
        for status in ("running", "passed" if valid else "failed"):
            self.call(action="result", payload=dict(**self.ids, revision=1, run=run,
                      status=status, evidence=evidence, reference="Local order fixture"))

    def snapshot(self):
        return self.call("show_progress")["plans"][0]

    def test_1_order(self):
        self.start("Order total", "420 TWD")
        total = sum(price * qty for price, qty in [(120, 2), (180, 1)])
        self.record("sum", total == 420, f"{total} TWD")
        self.advance("verify")
        self.advance("report")
        self.assertEqual(total, 420)
        self.assertTrue(self.snapshot()["completed"])

    def test_2_stock(self):
        self.start("Stock reservation", "At least 3 in stock")
        for stock in (2, 5):
            self.record(str(stock), stock >= 3, f"{stock} in stock")
            if stock == 2:
                self.assertEqual(self.snapshot()["steps"][1]["status"], "failed")
                for _ in range(2):
                    self.call("panel_rerun", **self.ids)
                self.assertEqual(len(self.call("panel_state")["requests"]), 1)
        self.assertEqual(self.call("panel_state")["requests"], [])
        self.assertEqual(self.snapshot()["steps"][1]["checks"][0]["status"], "passed")

    def test_3_sessions(self):
        self.start("Store-only order", "Isolated")
        self.assertEqual(self.call("show_progress", chat="other")["plans"], [])
        plan = self.snapshot()
        self.assertEqual(plan["title"], "Store-only order")
        self.assertEqual([s["status"] for s in plan["steps"]], ["passed", "running", "pending"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
