"""Exercise isolated local panels without controlling any Desktop tabs."""
import http.client
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

import server


class Sidebar(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        scope = patch.multiple(server, DATA=Path(tmp.name), BOUND=None,
                               views={}, preflight=set(), native_keys={}, native_chats={})
        scope.start()
        self.addCleanup(scope.stop)
        self.addCleanup(self.close_views)

    def close_views(self):
        for http, _ in server.views.values():
            http.shutdown()
            http.server_close()

    def call(self, action, chat="a", **payload):
        result = server.rpc("tools/call", dict(name="progress", _meta=dict(threadId=chat),
                            arguments=dict(action=action, payload=payload)))
        return json.loads(result["content"][0]["text"])

    def begin(self, chat="a"):
        plan = self.call("planning", chat, title="trial " + chat)
        self.assertEqual(plan["tabAction"], "inspect")
        return plan["tabPath"]

    def test_once_per_task(self):
        self.begin()
        self.assertEqual(self.call("panel")["tabAction"], "inspect")
        self.assertFalse(server.views)
        self.assertEqual(self.call("panel", tabs=[], pending=True)["tabAction"], "update")
        self.assertFalse(server.views)
        self.begin()
        with patch.object(server, "open_view", return_value="http://127.0.0.1:8400"+server.tab_path("a")+"x"*43+"/"):
            first = self.call("panel", tabs=[])
            self.assertEqual(first["tabAction"], "open")
            self.assertEqual(first["openInCodex"]["placement"], "right")
            self.assertNotIn("openInCodex", self.call("panel", tabs=[]))
            url = first["openInCodex"]["target"]["url"]
            tab = dict(providerTabId="qa", url=url)
            self.begin()
            reuse = self.call("panel", tabs=[tab])
            self.assertEqual(reuse["tabAction"], "reuse")
            self.assertEqual(reuse["openInCodex"]["target"], dict(type="browser", tabId="qa"))
            self.begin()
            stale = dict(tab, url=url.replace(":8400", ":8401"))
            retry = self.call("panel", tabs=[stale])
            self.assertEqual(retry["tabAction"], "reconnect")
            self.assertEqual(retry["openInCodex"]["target"], dict(type="browser", tabId="qa", url=url))
            self.begin()
            self.assertEqual(self.call("panel", tabs=[])["tabAction"], "open")
            self.assertNotIn("openInCodex", self.call("state"))

    def test_no_cross_session_reuse(self):
        self.begin()
        with patch.object(server, "open_view", return_value="http://127.0.0.1:8400"+server.tab_path("a")+"x"*43+"/"):
            other = dict(providerTabId="b",url="http://127.0.0.1:8400"+server.tab_path("b")+"y"*43+"/")
            self.assertEqual(self.call("panel", tabs=[other])["tabAction"], "open")
        self.call("planning", title="quiet", background=True, userRequestedBackground=True)
        self.assertNotIn("openInCodex",self.call("panel",tabs=[]))
        self.begin()
        with patch.object(server, "open_view", side_effect=OSError):
            self.assertEqual(self.call("panel", tabs=[])["tabAction"], "unavailable")

    def test_local_panel_and_isolation(self):
        self.begin()
        self.begin("b")
        url = urlsplit(self.call("panel",tabs=[])["openInCodex"]["target"]["url"])
        self.assertEqual(url.hostname, "127.0.0.1")
        def get(path, **headers):
            conn = http.client.HTTPConnection(url.hostname, url.port, timeout=3)
            try:
                conn.request("GET",path,headers=headers)
                r=conn.getresponse()
                return r.status,r.read()
            finally:
                conn.close()
        self.assertIn(b"127.0.0.1",get(url.path)[1])
        self.assertEqual(json.loads(get(url.path+"state")[1])["planning"]["title"],"trial a")
        self.assertEqual(get(url.path+"state", Origin="https://example.invalid")[0],403)
        self.assertEqual(get(url.path+"state", Host="example.invalid")[0],403)
        self.assertEqual(get(server.tab_path("b")+"state")[0],404)
        self.call("create",id="trial",title="A",steps=[dict(id=i,title=i) for i in "abc"])
        self.call("step",plan="trial",step="a",status="running")
        self.assertEqual(json.loads(get(url.path+"state")[1])["plans"][0]["steps"][0]["status"], "running")
