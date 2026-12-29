"""Run only inside the disposable profile created by check.py."""
import json
import os
from pathlib import Path
import subprocess

if Path(os.environ["CODEX_HOME"]).resolve() != Path.cwd() / ".codex" or Path.home().resolve() != Path.cwd():
    raise SystemExit("Use python3 -B tests/check.py")

with subprocess.Popen(["codex", "app-server"], stdin=subprocess.PIPE,
                      stdout=subprocess.PIPE, text=True) as host:
    def call(method, params, request_id):
        packet = dict(method=method, params=params)
        if request_id:
            packet["id"] = request_id
        print(json.dumps(packet), file=host.stdin, flush=True)
        if request_id:
            for line in host.stdout:
                reply = json.loads(line)
                if reply.get("id") == request_id:
                    return reply["result"]
            raise RuntimeError(method)

    try:
        call("initialize", {"clientInfo": {"name": "catalog-qa", "version": "1"},
                            "capabilities": {"experimentalApi": True}}, 1)
        call("initialized", {}, None)
        scope = {"cwds": [os.getcwd()]}
        skills = call("skills/list", dict(scope, forceReload=True), 2)["data"]
        names = {x["name"] for row in skills for x in row["skills"]
                 if "codex-extensions" in Path(x["path"]).parts}
        if names != {"ambition:ambition", "deep-research:deep-research", "design-studio:design-studio", "diagram-studio:diagram-studio",
                     "imagegen-studio:imagegen-studio", "task-progress:progress",
                     "video-scripts:video-scripts"}:
            raise RuntimeError(names)
        hooks = call("hooks/list", scope, 3)["data"]
        matches = [h for row in hooks for h in row["hooks"]
                   if h.get("pluginId") == "task-progress@codex-extensions"
                   and h["eventName"] == "userPromptSubmit"]
        if len(matches) != 1:
            raise RuntimeError("Expected one Task Progress hook")
        print("Discovered", sorted(names), "hook trust:", matches[0]["trustStatus"])
        thread = call("thread/start", dict(cwd=os.getcwd(), ephemeral=True,
                      approvalPolicy="never", sandbox="read-only"), 4)["thread"]["id"]
        servers = call("mcpServerStatus/list", {"threadId": thread}, 5)["data"]
        tools = next(s["tools"] for s in servers if s["name"] == "progress")
        if not {"progress", "panel_state", "panel_rerun", "show_progress"} <= set(tools):
            raise RuntimeError("Missing MCP tools")
        response = call("mcpServer/tool/call", dict(threadId=thread, server="progress",
                        tool="progress", arguments=dict(chat=thread, action="state")), 6)
        if response.get("isError") or json.loads(response["content"][0]["text"])["plans"] != []:
            raise RuntimeError("Expected fresh state")
        def invoke(i, tool, **arguments):
            reply = call("mcpServer/tool/call", dict(threadId=thread, server="progress",
                         tool=tool, arguments=arguments), i)
            if reply.get("isError"):
                raise RuntimeError(tool)
            return reply

        def diagram(i, name, **arguments):
            reply = call("mcpServer/tool/call", dict(threadId=thread, server="diagram_studio",
                         tool=name, arguments=arguments), i)
            if reply.get("isError"):
                raise RuntimeError(reply["content"])
            return reply

        if not any(s["name"] == "diagram_studio" for s in servers):
            raise RuntimeError("Diagram Studio MCP server not discovered")
        studio = next(s["tools"] for s in servers if s["name"] == "diagram_studio")
        if not {"diagram", "diagram_list", "preview_diagram", "show_diagram", "diagram_save", "diagram_read"} <= set(studio):
            raise RuntimeError("Missing Diagram Studio tools")
        sample = dict(title="Example", nodes=[dict(id="a", label="A", color="green",
                      shape="pill", x=10, y=10)], edges=[],
                      legend=[dict(label="Process", color="green", shape="pill")])
        initial = diagram(81, "diagram", chat=thread, action="create", id="qa", graph=sample)
        handle = json.loads(initial["content"][0]["text"])["showDiagram"]
        for i, name in enumerate(("preview_diagram", "show_diagram"), 82):
            if diagram(i, name, **handle)["structuredContent"]["graph"] != sample:
                raise RuntimeError("Wrong diagram")
        sample["nodes"][0]["x"] = 150
        diagram(84, "diagram_save", graph=sample, revision=1, **handle)
        latest = diagram(85, "diagram", chat=thread, action="read", id="qa")
        if json.loads(latest["content"][0]["text"])["graph"] != sample:
            raise RuntimeError("Diagram edit lost")
        diagram(86, "diagram", chat=thread, action="create", id="part-b",
                graph=dict(sample, title="B", batch="new", document="Spec"))
        diagram(87, "diagram", chat=thread, action="create", id="part-c",
                graph=dict(sample, title="C", batch="new", document="Spec"))
        entry = diagram(88, "show_diagram")
        index = diagram(89, "diagram_list", **entry["_meta"])["structuredContent"]
        if index["source"] != "part-c" or [t["title"] for t in index["items"] if t["batch"]=="new"] != ["B", "C"]:
            raise RuntimeError("Wrong thread entry or batch")
        print("PASS diagram_thread_picker (no input, current batch, isolated canvases)")
        print("PASS diagram_host_roundtrip (create, preview, show, save, read with legend)")

        def track(i, action, **payload):
            result = invoke(i, "progress", chat=thread, action=action, payload=payload)
            data = json.loads(result["content"][0]["text"])
            if {"url", "openInCodex"}.intersection(data):
                raise RuntimeError("Browser tracking requested")
            return data

        start = track(7, "planning", title="Inline trial")
        if track(70, "panel")["display"] != "embedded":
            raise RuntimeError("Missing embedded view")
        plan = track(8, "create", id="qa", title="Inline trial",
                     steps=[dict(id=k, title=k) for k in ("Inspect", "Edit", "Test")])
        view = plan["showProgress"]
        card = invoke(9, "show_progress", **view)["structuredContent"]
        if card["plans"][0]["title"] != "Inline trial":
            raise RuntimeError("Wrong inline plan")
        track(10, "step", plan="qa", step="Inspect", status="passed", evidence="Read")
        current = invoke(11, "panel_state", **view)["structuredContent"]
        if current["plans"][0]["steps"][0]["status"] != "passed":
            raise RuntimeError("Stale inline plan")
        print("PASS inline_host_roundtrip (create, show_progress, step, panel_state)")
        other = call("thread/start", dict(cwd=os.getcwd(), ephemeral=True,
                     approvalPolicy="never", sandbox="read-only"), 12)["thread"]["id"]
        def second(i, tool, **arguments):
            return call("mcpServer/tool/call", dict(threadId=other, server="progress",
                        tool=tool, arguments=arguments), i)

        if not second(13, "progress", chat=thread, action="state").get("isError"):
            raise RuntimeError("Foreign chat ID accepted")
        if not second(14, "panel_state", **view).get("isError"):
            raise RuntimeError("Foreign panel accepted")
        trial = second(15, "progress", chat=other, action="create", payload=dict(
            id="qa", title="Second trial", steps=[dict(id=k, title=k) for k in ("Inspect","Edit","Test")]))
        second_view = json.loads(trial["content"][0]["text"])["showProgress"]
        second_data = second(16, "panel_state", **second_view)["structuredContent"]
        first_data = invoke(17, "panel_state", **view)["structuredContent"]
        for data, title, status in [(first_data, "Inline trial", "passed"),
                                    (second_data, "Second trial", "pending")]:
            if ([p["title"] for p in data["plans"]] != [title] or
                    data["plans"][0]["steps"][0]["status"] != status):
                raise RuntimeError("Cross-session plan collision")
        print("PASS two_host_threads (foreign ID and view rejected, same plan ID isolated)")
        track(18, "planning", title="Next task")
        replacement = track(19, "create", id="next", title="Next task",
                            steps=[dict(id=k, title=k) for k in ("Read","Write","Check")])
        revision = track(20, "revise", plan="next", step="Read", title="Read inputs")
        for update in (replacement, revision):
            if update.get("panelAction") != "reuse" or "showProgress" in update:
                raise RuntimeError("Repeated open request")
        plans = invoke(21, "panel_state", **view)["structuredContent"]["plans"]
        if [p["id"] for p in plans] != ["next", "qa"] or plans[0]["steps"][0]["title"] != "Read inputs":
            raise RuntimeError("Original panel did not switch plans")
        print("PASS same_view_replacement (one show, new plan, revision, preserved history)")
    finally:
        host.terminate()
