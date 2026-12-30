"""Exercise Diagram Studio through its actual stdio transport and a disposable profile."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "plugins" / "diagram-studio"
GROUP = dict(id="bg", label="驗證", x=-100.25, y=90, width=280, height=122.5, color="violet")
FONT = dict(family="kai", size=32, weight=800, italic=True, color="#faB012")
GRAPH = {
    "title": "Order review",
    "nodes": [
        {"id": "a", "x": 30, "y": 10, "label": "輸入", "color": "blue", "shape": "rect"},
        {"id": "b", "x": 30, "y": 150, "label": "Review", "color": "green", "shape": "pill"},
    ],
    "edges": [{"id": "ab", "from": "a", "to": "b", "label": "Items < 10"}],
}


class DiagramTest(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.TemporaryDirectory()
        self.addCleanup(self.home.cleanup)
        self.start()

    def start(self, bound=""):
        self.process = subprocess.Popen(
            [sys.executable, "-B", "server.py"], cwd=ROOT, text=True,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            env=dict(os.environ, CODEX_HOME=self.home.name, CODEX_THREAD_ID=bound),
        )
        self.addCleanup(self.process.communicate, timeout=5)

    def rpc(self, method, **params):
        request = {"jsonrpc": "2.0", "method": method, "params": params, "id": 7}
        print(json.dumps(request), file=self.process.stdin, flush=True)
        response = json.loads(self.process.stdout.readline())
        self.assertEqual(response["id"], 7)
        self.assertNotIn("error", response)
        return response["result"]

    def call(self, name="diagram", thread="one", **args):
        return self.rpc("tools/call", name=name, arguments=args, _meta={"threadId": thread})

    def model(self, action, **args):
        result = self.call(action=action, id="example", **args)
        self.assertFalse(result.get("isError"), result)
        return json.loads(result["content"][0]["text"])

    def test_panel_resource(self):
        self.assertIn("resources", self.rpc("initialize")["capabilities"])
        tools = {t["name"]: t for t in self.rpc("tools/list")["tools"]}
        self.assertEqual(tools["diagram_save"]["_meta"]["ui"]["visibility"], ["app"])
        meta = tools["show_diagram"]["_meta"]
        self.assertEqual(meta["openai/ui"]["entrypoints"], [{"type": "thread"}])
        uri = meta["ui"]["resourceUri"]
        self.assertEqual(self.rpc("resources/list")["resources"][0]["uri"], uri)
        doc = self.rpc("resources/read", uri=uri)["contents"][0]
        self.assertIn("window.diagramHost=", doc["text"])
        self.assertIn("ui/initialize", doc["text"])
        self.assertEqual(doc["mimeType"], "text/html;profile=mcp-app")

    def test_preview_and_sidebar_without_http(self):
        initial = self.model("create", graph=GRAPH)
        self.assertNotIn("url", initial)
        self.assertTrue(self.call(action="link", id="example")["isError"])
        tools = {t["name"]: t for t in self.rpc("tools/list")["tools"]}
        for name, mode in (("preview_diagram", "inline"), ("show_diagram", "fullscreen")):
            uri = tools[name]["_meta"]["ui"]["resourceUri"]
            doc = self.rpc("resources/read", uri=uri)["contents"][0]
            self.assertEqual(doc["_meta"]["openai/ui"]["preferredDisplayMode"], mode)
            self.assertNotIn("fetch(", doc["text"])
            self.assertNotIn("localhost", doc["text"])
            self.assertEqual('id="launch"' in doc["text"], mode == "inline")
            self.assertEqual(self.call(name, **initial["showDiagram"])["structuredContent"]["graph"], GRAPH)

    def test_thread_entry_without_view(self):
        self.assertEqual(self.call("diagram_list")["structuredContent"]["items"], [])
        self.model("create", graph=GRAPH)
        self.assertEqual(self.call("show_diagram")["structuredContent"]["source"], "example")
        self.assertTrue(self.call("show_diagram", view="bogus")["isError"])
        self.assertFalse(self.call("diagram_list", thread="two")["structuredContent"]["items"])
        self.assertTrue(self.call("diagram_list", thread=None)["isError"])

    def test_workflow_list(self):
        a = self.model("create", graph=dict(GRAPH, batch="first"))["showDiagram"]
        for key in ("B", "C"):
            graph = dict(GRAPH, batch="next", document="Spec", title=key)
            self.call(id=key, action="create", graph=graph)
        self.model("create", graph=GRAPH, thread="two")
        self.assertTrue(self.call("diagram_list", thread="two", **a)["isError"])
        self.assertTrue(self.call("diagram_list", chat="two")["isError"])
        model = json.loads(self.call("diagram_list", chat="one")["content"][0]["text"])
        self.assertEqual([i["id"] for i in model], ["example", "B", "C"])
        self.assertFalse(any("view" in i or "graph" in i for i in model))
        items = self.call("diagram_list", **a)["structuredContent"]["items"]
        self.assertEqual([i["batch"] for i in items], ["first", "next", "next"])
        self.assertEqual(len(set(i["view"] for i in items)), 3)
        self.call("diagram_save", view=items[1]["view"], graph=dict(GRAPH, title="edited", batch="next"), revision=1)
        self.assertEqual(self.call("diagram_read", view=items[2]["view"])["structuredContent"]["revision"], 1)

    def test_legend(self):
        item = dict(color="green", shape="pill", label="檢查")
        graph = dict(GRAPH, legend=[item])
        view = self.model("create", graph=graph)["showDiagram"]
        self.assertEqual(self.call("diagram_read", **view)["structuredContent"]["graph"], graph)
        for bad in [[item, item], [dict(item, label=" ")], [dict(item, shape="unknown")]]:
            self.assertTrue(self.call("diagram_save", **view, graph=dict(graph, legend=bad), revision=1)["isError"])

    def test_groups_round_trip(self):
        tools = {t["name"]: t for t in self.rpc("tools/list")["tools"]}
        for name in ("diagram", "diagram_save"):
            schema = tools[name]["inputSchema"]["properties"]["graph"]
            self.assertNotIn("groups", schema["required"])
            group = schema["properties"]["groups"]["items"]
            self.assertEqual(set(group["required"]), set(GROUP))
            self.assertEqual(group["properties"]["width"]["minimum"], 80)
            self.assertEqual(group["properties"]["height"]["minimum"], 56)
        graph = dict(GRAPH, groups=[GROUP], document="Spec", batch="one")
        view = self.model("create", graph=graph)["showDiagram"]
        self.assertEqual(self.call("diagram_read", **view)["structuredContent"]["graph"], graph)
        moved = dict(graph, groups=[dict(GROUP, x=500, y=600, width=80, height=56),
                                    dict(GROUP, id="bg2", label="輸入")])
        self.call("diagram_save", **view, graph=moved, revision=1)
        self.assertEqual(self.model("read")["graph"], moved)
        self.model("update", graph=dict(graph, groups=[]), revision=2)
        self.assertEqual(self.call("diagram_read", **view)["structuredContent"]["graph"]["groups"], [])

    def test_groups_optional_and_validated(self):
        view = self.model("create", graph=GRAPH)["showDiagram"]
        self.assertNotIn("groups", self.model("read")["graph"])
        for bad in (None, {}, [None], [{}], [GROUP, GROUP], [dict(GROUP, id="")],
                    [dict(GROUP, color="pink")], [dict(GROUP, label=" ")], [dict(GROUP, label=2)],
                    [dict(GROUP, x=False)], [dict(GROUP, y="0")], [dict(GROUP, width=79.9)],
                    [dict(GROUP, height=55.99)], [dict(GROUP, x=float("nan"))],
                    [dict(GROUP, width=float("inf"))], [dict(GROUP, nodes=["a"])]):
            with self.subTest(groups=bad):
                result = self.call("diagram_save", **view, graph=dict(GRAPH, groups=bad), revision=1)
                self.assertEqual(result["structuredContent"]["code"], "invalid")
        self.assertEqual(self.call("diagram_read", **view)["structuredContent"], dict(graph=GRAPH, revision=1))
        self.model("update", graph=dict(GRAPH, groups=[GROUP]), revision=1)
        self.assertEqual(self.model("read")["graph"]["groups"], [GROUP])

    def test_font_size_and_module_round_trip(self):
        tools = {t["name"]: t for t in self.rpc("tools/list")["tools"]}
        for name in ("diagram", "diagram_save"):
            schema = tools[name]["inputSchema"]["properties"]["graph"]
            self.assertNotIn("library", schema["required"])
            for key in ("nodes", "edges"):
                item = schema["properties"][key]["items"]
                self.assertEqual(set(item["required"]), set(GRAPH[key][0]))
                self.assertEqual(set(item["properties"]["font"]["required"]), set(FONT))
        view = self.model("create", graph=GRAPH)["showDiagram"]
        self.assertEqual(self.model("read")["graph"], GRAPH)
        node = dict(GRAPH["nodes"][0], font=FONT, width=232.5, height=60,
                    module=json.dumps({"ports": [{"name": "輸入"}]}, ensure_ascii=False))
        edge = dict(GRAPH["edges"][0], font=dict(FONT, family="mono", size=10, weight=400, italic=False),
                    wire=json.dumps({"dir": "both", "optional": True}))
        graph = dict(GRAPH, nodes=[node, GRAPH["nodes"][1]], edges=[edge],
                     groups=[GROUP], library=json.dumps([{"name": "Template"}]))
        result = self.call("diagram_save", **view, graph=graph, revision=1)
        self.assertEqual(result["structuredContent"]["revision"], 2)
        self.assertEqual(self.model("read")["graph"], graph)
        self.process.communicate(timeout=5)
        self.start()
        self.assertEqual(self.model("read")["graph"], graph)
        self.model("update", graph=GRAPH, revision=2)
        self.assertEqual(self.model("read")["graph"], GRAPH)

    def test_font_size_and_module_validation(self):
        view = self.model("create", graph=GRAPH)["showDiagram"]

        def reject(graph):
            result = self.call("diagram_save", **view, graph=graph, revision=1)
            self.assertEqual(result["structuredContent"]["code"], "invalid")

        for bad in (None, {}, dict(FONT, extra=1), dict(FONT, family="invalid"),
                    dict(FONT, size=9), dict(FONT, size=33), dict(FONT, size=12.5),
                    dict(FONT, weight=401), dict(FONT, weight=400.0), dict(FONT, italic=1),
                    dict(FONT, color="#123"), dict(FONT, color="#112233\n")):
            for key in ("nodes", "edges"):
                with self.subTest(key=key, font=bad):
                    reject(dict(GRAPH, **{key: [dict(GRAPH[key][0], font=bad)] + GRAPH[key][1:]}))
        for changes in (dict(width=59.9), dict(height=10001), dict(width=False),
                        dict(height=float("nan")), dict(module=None), dict(module="[]"),
                        dict(module='{"x":NaN}'), dict(unexpected=1)):
            with self.subTest(node=changes):
                reject(dict(GRAPH, nodes=[dict(GRAPH["nodes"][0], **changes), GRAPH["nodes"][1]]))
        for changes in (dict(wire={}), dict(wire="["), dict(wire="null"), dict(unexpected=1),
                        dict(wire="{}" + " " * 65535)):
            reject(dict(GRAPH, edges=[dict(GRAPH["edges"][0], **changes)]))
        for library in ([], "{}", "[] trailing", "[Infinity]"):
            reject(dict(GRAPH, library=library))
        self.assertEqual(self.call("diagram_read", **view)["structuredContent"], dict(graph=GRAPH, revision=1))

    def test_edit_conflict_restart(self):
        initial = self.model("create", graph=GRAPH)
        view = initial["showDiagram"]
        self.assertEqual(initial["revision"], 1)
        self.assertEqual(self.call("show_diagram", **view)["_meta"], view)
        self.assertTrue(self.call(action="create", id="example", graph=GRAPH)["isError"])
        moved = initial["graph"]
        moved["nodes"][0].update(x=104.5, y=-11, label="設計")
        saved = self.call("diagram_save", **view, graph=moved, revision=1)
        self.assertEqual(saved["structuredContent"]["revision"], 2)
        self.assertEqual(self.model("read")["graph"], moved)
        stale = self.call(action="update", id="example", graph=GRAPH, revision=1)
        self.assertEqual(stale["structuredContent"]["code"], "conflict")
        changed = dict(moved, title="Flow")
        self.model("update", revision=2, graph=changed)
        panel = self.call("diagram_read", **view)
        self.assertEqual(panel["structuredContent"], {"revision": 3, "graph": changed})
        stale = self.call("diagram_save", **view, graph=moved, revision=2)
        self.assertEqual(stale["structuredContent"]["code"], "conflict")
        self.process.communicate(timeout=5)
        self.start()
        self.assertEqual(self.model("read")["graph"], changed)
        self.assertTrue(self.call("diagram_read", **view)["isError"])

    def test_scope_and_validation(self):
        view = self.model("create", graph=GRAPH)["showDiagram"]
        self.assertTrue(self.call("diagram_read", thread="two", **view)["isError"])
        self.assertTrue(self.call(action="read", id="example", thread="two")["isError"])
        self.assertTrue(self.call("diagram_save", thread="two", **view, graph=GRAPH, revision=1)["isError"])
        self.assertTrue(self.call(action="read", id="example", chat="two")["isError"])
        self.assertTrue(self.call(action="read", id="example", thread="two")["isError"])
        self.assertTrue(self.call("diagram_read", **view, id="other")["isError"])
        self.assertTrue(self.call("diagram_read", thread=None, **view)["isError"])
        self.model("create", thread="two", graph=dict(GRAPH, title="different"))
        for bad in [dict(GRAPH, nodes=[]), dict(GRAPH, nodes=GRAPH["nodes"] * 2),
                    dict(GRAPH, edges=[{}]), dict(GRAPH, title=123)]:
            self.assertTrue(self.call("diagram_save", **view, graph=bad, revision=1)["isError"])
        self.assertEqual(self.model("read")["graph"], GRAPH)
        request = dict(action="read", id="example", chat="two")
        self.assertTrue(self.rpc("tools/call", name="diagram", arguments=request)["isError"])
        self.start(bound="two")
        bound = self.rpc("tools/call", name="diagram", arguments=request)
        self.assertEqual(json.loads(bound["content"][0]["text"])["graph"]["title"], "different")
        self.assertTrue(self.call(action="read", id="example", thread="one")["isError"])


if __name__ == "__main__":
    unittest.main()
