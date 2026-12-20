"""Local fixtures only. No real credentials, workspace data or external hosts."""
from contextlib import ExitStack
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_engine import engine, fixture
import server


class Privacy(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.home = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.db = self.home / "plans.sqlite"
        stack.enter_context(patch.multiple(server, BOUND=None, DATA=self.home, native_keys={}, native_chats={}, shown_views=set()))

    def test_credentials_not_persisted_or_returned(self):
        secret = "fixture" + "Credential987"
        data = fixture()
        data["steps"][0]["tests"][0]["command"] = (
            f'MY_API_KEY="{secret} spaces" runner --password {secret}'
        )
        data["title"] = f"Run https://dev:{secret}@example.invalid"
        engine.apply(self.db, "a", "create", data)
        engine.apply(self.db, "a", "result", dict(
            plan="food", step="a", test="pickup-1", revision=1, run="once",
            status="passed", evidence=f'Authorization: Bearer {secret}\nPASS pickup-1',
        ))
        engine.apply(self.db, "a", "step", dict(
            plan="food", step="b", status="passed",
            evidence=json.dumps({"access_token": secret}),
        ))
        reply = engine.apply(self.db, "a", "planning", {"title": f"token={secret}"})
        self.assertNotIn(secret, json.dumps(reply))
        self.assertNotIn(secret.encode(), self.db.read_bytes())
        check = reply["plans"][0]["steps"][0]["tests"][0]
        self.assertFalse(check["safe"])
        self.assertIn("PASS pickup-1", check["history"][0]["evidence"])
        self.assertTrue(reply["plans"][0]["steps"][0]["tests"][1]["safe"])

        # A different credential can map to the same display text.
        tests = data["steps"][0]["tests"]
        tests[0]["command"] = tests[0]["command"].replace(secret, "replacement")
        revised = engine.apply(self.db, "a", "revise", dict(
            plan="food", step="a", tests=tests,
        ))
        updated = revised["plans"][0]["steps"][0]["tests"][0]
        self.assertEqual(updated["command"], check["command"])
        self.assertGreater(updated["revision"], check["revision"])
        self.assertEqual(updated["status"], "pending")

    def test_masking_cannot_hide_conflicting_test_evidence(self):
        engine.apply(self.db, "a", "create", fixture())
        with self.assertRaisesRegex(ValueError, "named test output"):
            engine.apply(self.db, "a", "result", dict(
                plan="food", step="a", test="pickup-1", revision=1, run="a",
                status="passed", evidence='token="FAIL pickup-1"\nPASS pickup-1',
            ))

    def test_native_only_and_chat_scoped(self):
        def call(name, host=None, **args):
            return server.rpc("tools/call",dict(name=name,arguments=args,_meta={"threadId":host}))

        with patch("socket.socket.bind",side_effect=AssertionError("listener")), patch(
            "socket.socket.connect",side_effect=AssertionError("outbound")
        ):
            views=[]
            for chat in ("a","b"):
                call("progress", host=chat, chat=chat, action="planning",payload={"title":chat})
                reply=call("progress",host=chat,chat=chat,action="create",payload=dict(fixture(),title=chat))
                views.append(json.loads(reply["content"][0]["text"])["showProgress"])
            self.assertNotEqual(*views)
            for chat,view in zip(("a","b"),views):
                for name in ("show_progress","panel_state"):
                    data=call(name,host=chat,**view)["structuredContent"]
                    self.assertEqual([p["title"] for p in data["plans"]],[chat])
            self.assertTrue(call("panel_state",host="a",view="unknown")["isError"])
            self.assertTrue(call("panel_state")["isError"])
            with patch.object(server,"BOUND","a"):
                self.assertTrue(call("panel_state",host="b",**views[1])["isError"])

            for name in ("show_progress", "panel_state", "panel_rerun"):
                args = dict(plan="food",step="a",check="pickup-1") if name=="panel_rerun" else {}
                self.assertTrue(call(name,host="b",**views[0],**args)["isError"])
            for action in ("state","panel","create","step","revise","rerun","result","planning"):
                self.assertTrue(call("progress",host="b",chat="a",action=action)["isError"])
            self.assertTrue(call("progress",chat="a",action="state")["isError"])
            self.assertTrue(server.rpc("tools/call",dict(name="progress",
                arguments=dict(chat="a",action="state")))["isError"])
            self.assertEqual(call("panel_state",host="a",**views[0])["structuredContent"]["requests"],[])
