"""Thread-scoped diagram storage and MCP stdio entry point. Standard library only."""

import json
import os
import re
import secrets
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import native
from native import Conflict

# The Codex stdio host may omit CODEX_HOME from the installed plugin environment.
HOME = next((p.parent.parent for p in native.ROOT.parents
             if p.name == "cache" and p.parent.name == "plugins"), None)
DATA = (HOME or Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")) / "diagram-studio"
BOUND = os.environ.get("CODEX_THREAD_ID")
VIEWS = {}
ID = {"type": "string", "pattern": "^[a-zA-Z0-9_-]{1,128}$"}
REVISION = {"type": "integer", "minimum": 1}
TEXT = {"type": "string"}
POSITION = {"type": "number", "minimum": -1e7, "maximum": 1e7}
COLORS = ["blue", "green", "amber", "violet", "cyan", "gray", "red"]
SHAPES = ["rect", "diamond", "pill"]


def record(**fields):
    return {"type": "object", "properties": fields, "required": list(fields),
            "additionalProperties": False}


FONT = record(family={"type": "string", "enum": ["sans", "serif", "mono", "rounded", "kai"]},
              size={"type": "integer", "minimum": 10, "maximum": 32},
              weight={"type": "integer", "enum": [400, 500, 600, 700, 800]},
              italic={"type": "boolean"}, color={"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"})
DIMENSION = {"type": "number", "minimum": 60, "maximum": 10000}
NODE = record(id=ID, label=TEXT, x=POSITION, y=POSITION,
              color={"type": "string", "enum": COLORS}, shape={"type": "string", "enum": SHAPES})
NODE["properties"].update(font=FONT, width=DIMENSION, height=DIMENSION,
                          module=dict(TEXT, maxLength=524288, description="Editor module JSON object. Preserve on edits."))
EDGE = record(id=ID, label=TEXT, **{"from": ID, "to": ID})
EDGE["properties"].update(font=FONT, wire=dict(TEXT, maxLength=65536,
                          description="Editor wire JSON object. Preserve on edits."))
GROUP = record(id=ID, label={"type": "string", "pattern": r"\S"}, x=POSITION, y=POSITION,
               width={"type": "number", "minimum": 80}, height={"type": "number", "minimum": 56},
               color={"type": "string", "enum": COLORS})
GRAPH = record(title=TEXT, nodes={"type": "array", "items": NODE}, edges={"type": "array", "items": EDGE})
GRAPH["properties"]["library"] = dict(TEXT, maxLength=1048576,
                                      description="Editor template JSON array. Preserve on edits.")
GRAPH["properties"]["groups"] = {"type": "array", "items": GROUP,
    "description": "Named background rectangles. x,y are top-left coordinates. No node membership."}
LEGEND = record(label=TEXT, color={"type": "string", "enum": COLORS}, shape={"type": "string", "enum": SHAPES})
GRAPH["properties"]["legend"] = {"type": "array", "items": LEGEND,
    "description": "Name each distinct color and shape pair used as a category."}
GRAPH["properties"]["document"] = TEXT
GRAPH["properties"]["batch"] = dict(ID, description="One fresh ID shared by all workflows in this answer.")
GRAPH["description"] = "Node x,y are centers in pixels. Use stable IDs. Edge label may be empty."


def tool(name, description, fields, required, ui=None):
    return {
        "name": name,
        "description": description,
        "inputSchema": {"type": "object", "properties": fields,
                        "required": required, "additionalProperties": False},
        "annotations": {"readOnlyHint": name in ("preview_diagram", "show_diagram", "diagram_read", "diagram_list"),
                        "openWorldHint": False, "destructiveHint": False},
        **({"_meta": ui} if ui else {}),
    }


VIEW = {"view": {"type": "string", "minLength": 1}}
APP = {"ui": {"visibility": ["app"]}}
TOOLS = [
    tool("diagram", "Create with graph, read by id, update with the full edited graph and latest "
         "revision. Group independent workflows with a shared fresh graph.batch. Call show_diagram once after saving all workflows.",
         {"chat": ID, "id": ID, "action": {"type": "string", "enum": ["create", "read", "update"]},
          "graph": GRAPH, "revision": REVISION}, ["id", "action"]),
    dict(tool("preview_diagram", "Display an inline edit button without opening the sidebar.",
              VIEW, ["view"], {
        "ui": {"resourceUri": native.LAUNCHER["uri"], "visibility": ["model", "app"]},
    }), title="Diagram Studio"),
    dict(tool("show_diagram", "Open the workflow picker for this answer in the native sidebar.", VIEW, [], {
        "ui": {"resourceUri": native.RESOURCE["uri"], "visibility": ["model", "app"]},
        "openai/ui": {"entrypoints": [{"type": "thread"}]},
    }), title="Diagram Studio"),
    tool("diagram_list", "List workflow titles in this thread. Pass chat for model use or view for the editor.",
         {**VIEW, "chat": ID}, []),
    tool("diagram_read", "Read this diagram.", VIEW, ["view"], APP),
    tool("diagram_save", "Save this diagram.", {**VIEW, "graph": GRAPH, "revision": REVISION},
         ["view", "graph", "revision"], APP),
]


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(ID["pattern"], value)


def validate_font(font):
    spec = FONT["properties"]
    if (not isinstance(font, dict) or set(font) != set(FONT["required"])
            or font["family"] not in spec["family"]["enum"]
            or type(font["size"]) is not int
            or not spec["size"]["minimum"] <= font["size"] <= spec["size"]["maximum"]
            or type(font["weight"]) is not int or font["weight"] not in spec["weight"]["enum"]
            or type(font["italic"]) is not bool or not isinstance(font["color"], str)
            or not re.fullmatch(spec["color"]["pattern"], font["color"])):
        raise ValueError("Invalid label font.")


def validate_metadata(item, schema, key, container):
    if key not in item:
        return
    raw = item[key]
    if not isinstance(raw, str) or len(raw) > schema["properties"][key]["maxLength"]:
        raise ValueError(f"Invalid or oversized {key} metadata.")
    def reject_constant(token):
        raise ValueError(f"Non-standard JSON constant: {token}")

    try:
        decoded = json.loads(raw, parse_constant=reject_constant)
    except (ValueError, RecursionError) as error:
        raise ValueError(f"Invalid {key} JSON.") from error
    if not isinstance(decoded, container):
        raise ValueError(f"Unexpected {key} JSON container.")


def validate(graph):
    if (not isinstance(graph, dict) or not set(GRAPH["required"]) <= graph.keys() <= GRAPH["properties"].keys()
            or not isinstance(graph.get("document", ""), str)
            or ("batch" in graph and not valid_id(graph["batch"]))
            or not isinstance(graph["title"], str)
            or not isinstance(graph["nodes"], list) or not isinstance(graph["edges"], list)):
        raise ValueError("Expected title, nodes and edges.")
    validate_metadata(graph, GRAPH, "library", list)
    legend = graph.get("legend", [])
    if not isinstance(legend, list):
        raise ValueError("Expected a legend list.")
    pairs = set()
    for item in legend:
        if (not isinstance(item, dict) or set(item) != set(LEGEND["required"])
                or not isinstance(item["label"], str) or not item["label"].strip()
                or item["color"] not in COLORS or item["shape"] not in SHAPES
                or (item["color"], item["shape"]) in pairs):
            raise ValueError("Each legend entry needs a name and unique color/shape pair.")
        pairs.add((item["color"], item["shape"]))
    groups = graph.get("groups", [])
    if not isinstance(groups, list):
        raise ValueError("Expected a list of background groups.")
    group_ids = set()
    for group in groups:
        if (not isinstance(group, dict) or set(group) != set(GROUP["required"])
                or not valid_id(group["id"]) or group["id"] in group_ids
                or not isinstance(group["label"], str) or not group["label"].strip()
                or group["color"] not in COLORS):
            raise ValueError("Each background group needs a unique ID, name and palette color.")
        for field in ("x", "y", "width", "height"):
            limits = GROUP["properties"][field]
            value = group[field]
            if (type(value) not in (int, float)
                    or not limits["minimum"] <= value <= limits.get("maximum", sys.float_info.max)):
                raise ValueError(f"Invalid background group {field}.")
        group_ids.add(group["id"])
    ids = set()
    for node in graph["nodes"]:
        if (not isinstance(node, dict) or not set(NODE["required"]) <= node.keys() <= NODE["properties"].keys()
                or not valid_id(node["id"]) or node["id"] in ids or not isinstance(node["label"], str)
                or node["color"] not in COLORS
                or node["shape"] not in SHAPES
                or not all(type(node[k]) in (int, float) and abs(node[k]) <= 1e7 for k in ("x", "y"))):
            raise ValueError("Invalid node or duplicate node id.")
        for key in ("width", "height"):
            if key in node and (type(node[key]) not in (int, float)
                                or not DIMENSION["minimum"] <= node[key] <= DIMENSION["maximum"]):
                raise ValueError(f"Invalid node {key}.")
        if "font" in node:
            validate_font(node["font"])
        validate_metadata(node, NODE, "module", dict)
        ids.add(node["id"])
    edges = set()
    for edge in graph["edges"]:
        if (not isinstance(edge, dict) or not set(EDGE["required"]) <= edge.keys() <= EDGE["properties"].keys()
                or not valid_id(edge["id"]) or edge["id"] in edges or not isinstance(edge["label"], str)
                or not all(valid_id(edge[k]) and edge[k] in ids for k in ("from", "to"))):
            raise ValueError("Invalid edge, duplicate edge id or missing endpoint.")
        if "font" in edge:
            validate_font(edge["font"])
        validate_metadata(edge, EDGE, "wire", dict)
        edges.add(edge["id"])


def store(chat, key, action, args):
    expected = {"read": set(), "create": {"graph"}, "update": {"graph", "revision"}}
    if not isinstance(action, str) or expected.get(action) != set(args):
        raise ValueError("Use read, create with graph, or update with graph and revision.")
    if action != "read":
        validate(args["graph"])
        data = json.dumps(args["graph"], allow_nan=False)
    revision = args.get("revision", 0)
    if type(revision) is not int or not 0 <= revision < 2**53 or (action == "update" and not revision):
        raise ValueError("Invalid revision.")
    DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
    with closing(sqlite3.connect(DATA / "diagrams.sqlite")) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS diagrams(chat TEXT, id TEXT, graph TEXT, "
                   "revision INTEGER, PRIMARY KEY(chat, id))")
        if action == "create":
            if not db.execute("INSERT OR IGNORE INTO diagrams VALUES(?,?,?,1)", (chat, key, data)).rowcount:
                raise Conflict("Diagram exists. Read the latest revision.")
        if action == "update":
            if not db.execute("UPDATE diagrams SET graph=?, revision=revision+1 "
                              "WHERE chat=? AND id=? AND revision=?", (data, chat, key, revision)).rowcount:
                raise Conflict("Diagram changed. Read the latest revision.")
        row = db.execute("SELECT graph,revision FROM diagrams WHERE chat=? AND id=?", (chat, key)).fetchone()
        if not row:
            raise ValueError("Diagram not found in this conversation.")
        return {"graph": json.loads(row[0]), "revision": row[1]}


def workflow_list(chat, panel):
    items = []
    if (DATA / "diagrams.sqlite").exists():
        with closing(sqlite3.connect(DATA / "diagrams.sqlite")) as db:
            rows = db.execute("SELECT id,graph,revision FROM diagrams WHERE chat=? ORDER BY rowid", (chat,))
            for key, raw, revision in rows:
                graph = json.loads(raw)
                item = dict(id=key, title=graph["title"], document=graph.get("document", ""),
                            batch=graph.get("batch", ""), revision=revision,
                            nodes=len(graph["nodes"]), edges=len(graph["edges"]))
                if panel:
                    item["view"] = VIEWS.setdefault((chat, key), secrets.token_urlsafe(32))
                items.append(item)
    return items


def call(params):
    meta = params.get("_meta", {})
    chat = meta.get("threadId", BOUND) if isinstance(meta, dict) else None
    if not valid_id(chat) or (BOUND and BOUND != chat):
        raise ValueError("Missing or conflicting host session.")
    name = params.get("name")
    args = params.get("arguments", {})
    if not isinstance(args, dict):
        raise ValueError("Expected object arguments.")
    args = args.copy()
    if name == "diagram":
        key = args.pop("id", None)
        if not valid_id(key) or args.pop("chat", chat) != chat:
            raise ValueError("Invalid diagram ID or session.")
        action = args.pop("action", None)
        state = store(chat, key, action, args)
        view = VIEWS.setdefault((chat, key), secrets.token_urlsafe(32))
        state.update(id=key, showDiagram={"view": view})
        return {"content": [{"type": "text", "text": json.dumps(state, ensure_ascii=False)}]}
    if name == "diagram_list" and args == {"chat": chat}:
        return {"content": [{"type": "text", "text": json.dumps(workflow_list(chat, False), ensure_ascii=False)}]}
    view = args.pop("view", None)
    key = next((k for (thread, k), token in VIEWS.items() if thread == chat and token == view), None)
    # A thread entry point opened directly by the host has no model-supplied view.
    # Use only the trusted host thread above. Never fall back for an unknown token.
    if view is None and not args and name in ("show_diagram", "diagram_list"):
        items = workflow_list(chat, True)
        latest = items[-1] if items else {}
        if name == "show_diagram":
            return {"content": [{"type": "text", "text": "Diagram Studio"}],
                    "structuredContent": {"source": latest.get("id")},
                    "_meta": {"view": latest["view"]} if latest else {}}
        return {"content": [{"type": "text", "text": "Workflows"}],
                "structuredContent": {"source": latest.get("id"), "items": items}}
    if key and name == "diagram_list" and not args:
        return {"content": [{"type": "text", "text": "Workflows"}],
                "structuredContent": {"source": key, "items": workflow_list(chat, True)}}
    if not key or name not in ("preview_diagram", "show_diagram", "diagram_read", "diagram_save"):
        raise ValueError("Invalid view. Reopen the diagram in this conversation.")
    state = store(chat, key, "update" if name == "diagram_save" else "read", args)
    return {"content": [{"type": "text", "text": "Diagram Studio"}],
            "structuredContent": state, "_meta": {"view": view}}


def rpc(method, params):
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                "capabilities": {"resources": {}, "tools": {}},
                "serverInfo": {"name": "diagram-studio", "version": native.VERSION}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        try:
            return call(params)
        except ValueError as error:
            return {"isError": True, "content": [{"type": "text", "text": str(error)}],
                    "structuredContent": {"code": "conflict" if isinstance(error, Conflict) else "invalid"}}
    return native.resource(method, params)


def respond(line):
    reply = {"jsonrpc": "2.0", "id": None}
    try:
        msg = json.loads(line)
    except (ValueError, RecursionError):
        return dict(reply, error={"code": -32700, "message": "Parse error"})
    if (not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0"
            or not isinstance(msg.get("method"), str) or type(msg.get("id", 0)) not in (str, int)):
        return dict(reply, error={"code": -32600, "message": "Invalid request"})
    if "id" not in msg:
        return None
    reply["id"] = msg["id"]
    if not isinstance(msg.get("params", {}), dict):
        return dict(reply, error={"code": -32602, "message": "Invalid parameters"})
    try:
        result = rpc(msg["method"], msg.get("params", {}))
        if result is None:
            return dict(reply, error={"code": -32601, "message": "Unknown method or resource"})
        return dict(reply, result=result)
    except Exception:
        return dict(reply, error={"code": -32603, "message": "Internal error"})


if __name__ == "__main__":
    os.umask(0o077)
    for line in sys.stdin.buffer:
        response = respond(line)
        if response is not None:
            print(json.dumps(response), flush=True)
