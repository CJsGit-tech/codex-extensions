"""Exercise isolated local panels without controlling any Desktop tabs."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


import server


class Sidebar(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        scope = patch.multiple(server, DATA=Path(tmp.name), BOUND=None,
                               native_keys={}, native_chats={}, shown_views=set())
        scope.start()
        self.addCleanup(scope.stop)
    def call(self, action, chat="a", **payload):
        result = server.rpc("tools/call", dict(name="progress", _meta=dict(threadId=chat),
                            arguments=dict(action=action, payload=payload)))
        return json.loads(result["content"][0]["text"])

    @patch("socket.socket.bind", side_effect=AssertionError("Unexpected listener"))
    def test_embedded_only(self, bind):
        self.call("planning", title="Trial")
        panel = self.call("panel", tabs=[], pending=False)
        self.assertEqual(panel["display"], "embedded")
        self.assertNotIn("openInCodex", panel)
        self.assertEqual(panel, self.call("panel", reopen=True))
        self.assertNotEqual(panel["showProgress"], self.call("panel", "b")["showProgress"])
        bind.assert_not_called()

    def app(self, name, view, chat="a"):
        return server.rpc("tools/call", dict(name=name, _meta=dict(threadId=chat), arguments=view))

    def create(self, pid, chat="a", **options):
        return self.call("create", chat, id=pid, title=pid,
                         steps=[dict(id=k, title=k) for k in "abc"], **options)

    def test_reuse_until_teardown(self):
        first = self.create("first")
        self.assertEqual(first["panelAction"], "open")
        view = first["showProgress"]
        self.app("show_progress", view)
        self.assertTrue(self.app("panel_closed", view, "b")["isError"])
        self.assertEqual(self.create("other", "b")["panelAction"], "open")
        self.call("planning", title="second")
        for update in (self.create("second"), self.call("revise", plan="second", step="b", title="B")):
            self.assertEqual(update["panelAction"], "reuse")
            self.assertNotIn("showProgress", update)
        data = self.app("panel_state", view)["structuredContent"]
        self.assertEqual([p["id"] for p in data["plans"]], ["second","first"])
        self.assertNotIn("isError", self.app("panel_closed", view))
        third = self.create("third")
        self.assertEqual(third["panelAction"], "open")
        self.assertNotEqual(third["showProgress"], view)
        self.assertTrue(self.app("panel_state", view)["isError"])

    def test_failed_show_and_background_do_not_suppress_open(self):
        self.assertNotIn("showProgress", self.create("silent", background=True, userRequestedBackground=True))
        self.assertTrue(self.app("show_progress", {"view":"invalid"})["isError"])
        view = self.create("first")["showProgress"]
        self.app("show_progress", view)
        self.assertEqual(self.call("panel")["panelAction"], "open")
        self.assertNotIn("showProgress", self.create("next"))
