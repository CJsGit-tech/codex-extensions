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
                               native_keys={}, native_chats={})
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
