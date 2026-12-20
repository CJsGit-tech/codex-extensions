"""Local MCP stdio service. No test command is ever executed by this process."""

import json, os, re, secrets, sys
from pathlib import Path
import engine
import native

ROOT = Path(__file__).parent
# The host filters CODEX_HOME out of stdio environments. Resolve the installed home.
HOME = next(
    (
        p.parent.parent
        for p in ROOT.parents
        if p.name == "cache" and p.parent.name == "plugins"
    ),
    None,
)
DATA = (
    HOME or Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
) / "task-progress"
BOUND = os.environ.get("CODEX_THREAD_ID")
# Each process can serve multiple chats. An unbound iframe must prove which
# view it belongs to on every read and rerun, including after a tab switch.
native_keys = {}
native_chats = {}
# Same lifetime as native_keys. Hidden panels pause polling, so inactivity
# alone must never cause a second panel to open.
shown_views = set()


def native_key(chat):
    if chat not in native_keys:
        key = secrets.token_urlsafe(32)
        native_keys[chat] = key
        native_chats[key] = chat
    return native_keys[chat]


def dispatch(chat, action, payload):
    if not isinstance(chat, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", chat):
        raise ValueError("Use the current session ID supplied by the local hook.")
    if BOUND and chat != BOUND:
        raise ValueError("Session mismatch")
    DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
    return engine.public_state(engine.apply(DATA / "plans.sqlite", chat, action, payload))


def compact(state, plan_id):
    """Return only the affected plan and pending requests on frequent writes."""
    for plan in state["plans"]:
        if plan_id and plan["id"] != plan_id:
            continue
        steps = []
        for step in plan["steps"]:
            item = {k: step[k] for k in ("id", "title", "status")}
            item["checks"] = [
                {k: check[k] for k in ("id", "status", "revision")}
                for check in step["checks"]
            ]
            steps.append(item)
        state["plans"] = [dict(id=plan["id"], title=plan["title"], steps=steps)]
        state["completedSteps"] = sum(s["status"] == "passed" for s in steps)
        break
    else:
        state["plans"] = []
    return state


TOOL = dict(
    name="progress",
    description="""Track work in this chat. Call planning {title} before every task or follow-up. Call show_progress only when panelAction is open. On reuse, update the existing app without calling show_progress or panel. Use panel only for an explicit reopen. State reads never open a panel. cancel_planning clears abandoned drafts.
create {id,title,steps:[{id,title,checks?:[{id,title,kind,mode,expected,command?,safe?}]}]} 3-7 steps. Select checks per step only when useful. Prefer existing checks. Use exact test IDs for automated checks.
unit, integration, e2e, regression require mode automated and command. visual, performance, security, review, validation, research use evidence or automated. manual requires human. Only mark automated checks safe if repeatable and isolated.
step {plan,step,status,evidence?} requires all checks passed plus evidence. result {plan,step,check,run,revision,status,evidence,reference?} requires named output for automated or actual observation and separate reference for evidence. Human approval only through the user's terminal. Never confirm on their behalf.
Statuses running,passed,failed,blocked,skipped. revise {plan,step,title?,checks?,invalidate?:[check IDs],remove?:[sorted IDs]}. Legacy tests/test are aliases, never count twice.
rerun {plan,step,check} queues only. Consult progress skill.""",
    inputSchema={
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": [
                    "state",
                    "planning",
                    "cancel_planning",
                    "panel",
                    "create",
                    "step",
                    "result",
                    "revise",
                    "rerun",
                ],
            },
            "chat": {
                "type": "string",
                "description": "Session ID from the current prompt hook if needed",
            },
            "payload": {"type": "object", "additionalProperties": True},
        },
        "required": ["action"],
        "additionalProperties": False,
    },
)


def rpc(method, params):
    if method == "initialize":
        return dict(
            protocolVersion=params.get("protocolVersion", "2025-06-18"),
            capabilities={"resources": {}, "tools": {}},
            serverInfo=dict(name="task-progress", version="0.7.2"),
        )
    if method == "ping":
        return {}
    if method == "tools/list":
        return dict(tools=[TOOL] + native.tools)
    if method == "tools/call":
        # Codex shares stdio processes. Only host metadata or a bound process
        # can identify the caller. A chat argument or view key cannot do so.
        meta = params.get("_meta", {})
        thread = meta.get("threadId", BOUND) if isinstance(meta, dict) else None
        if not isinstance(thread, str) or not thread or (BOUND and thread != BOUND):
            return native.error("Missing or conflicting host session.")
    if method == "tools/call" and params.get("name") == "progress":
        args = params.get("arguments", {})
        chat = args.get("chat", thread)
        if chat != thread:
            return native.error("Session mismatch")
        action = args["action"]
        out = dispatch(
            chat, "state" if action == "panel" else action,
            {} if action == "panel" else args.get("payload", {})
        )
        payload = args.get("payload", {})
        if action in ("step", "result", "rerun", "create", "revise"):
            out = compact(out, payload.get("id" if action == "create" else "plan"))
        background = payload.get("background") is True and payload.get("userRequestedBackground") is True
        if action == "panel":
            out = {"requests": out["requests"]}
        if action in ("create", "panel", "revise") and not background:
            key = native_key(chat)
            out["display"] = "embedded"
            if key in shown_views and action != "panel":
                out["panelAction"] = "reuse"
            else:
                out["panelAction"] = "open"
                out["showProgress"] = {"view": key}
        return {
            "content": [dict(type="text", text=json.dumps(out, ensure_ascii=False))]
        }
    def scoped(key, action, payload):
        if native_chats.get(key) != thread:
            raise ValueError("Session mismatch")
        return dispatch(thread, action, payload)

    if method == "tools/call" and params.get("name") == "panel_closed":
        args = params.get("arguments", {})
        key = native_keys.get(thread)
        if not key or args != {"view": key}:
            return native.error("Invalid progress view.")
        shown_views.discard(key)
        del native_chats[key], native_keys[thread]
        return {"content": []}

    result = native.handle(
        method, params, lambda action, payload: dispatch(thread, action, payload),
        scoped,
    )
    if (method == "tools/call" and params.get("name") in ("show_progress", "panel_state")
            and result and not result.get("isError")):
        shown_views.add(native_key(thread))
    return result


def rpc_error(request_id, code, message):
    return dict(jsonrpc="2.0", id=request_id, error=dict(code=code, message=message))


def invalid_constant(_):
    raise ValueError("Non-finite JSON constant")


def handle_line(line):
    """Return one JSON-RPC response. Notifications never mutate progress."""
    try:
        msg = json.loads(line.decode("utf-8"), parse_constant=invalid_constant)
    except (ValueError, RecursionError):
        return rpc_error(None, -32700, "Parse error")

    if (
        not isinstance(msg, dict)
        or msg.get("jsonrpc") != "2.0"
        or not isinstance(msg.get("method"), str)
        or ("id" in msg and type(msg["id"]) not in (str, int))
    ):
        return rpc_error(None, -32600, "Invalid request")
    if "id" not in msg:
        return None

    request_id, method, params = msg["id"], msg["method"], msg.get("params", {})
    if not isinstance(params, dict):
        return rpc_error(request_id, -32602, "Expected object parameters")
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments", {})
        if not isinstance(name, str) or not isinstance(args, dict):
            return rpc_error(
                request_id, -32602, "Expected tool name and object arguments"
            )
        if name == "progress":
            schema = TOOL["inputSchema"]["properties"]
            if (
                args.get("action") not in schema["action"]["enum"]
                or set(args).difference(schema)
                or ("chat" in args and not isinstance(args["chat"], str))
                or not isinstance(args.get("payload", {}), dict)
            ):
                return rpc_error(request_id, -32602, "Invalid progress arguments")
    if method == "resources/read" and not isinstance(params.get("uri"), str):
        return rpc_error(request_id, -32602, "Expected resource URI")
    try:
        result = rpc(method, params)
    except ValueError as error:
        if method != "tools/call":
            return rpc_error(request_id, -32602, "Invalid parameters")
        # Keep actionable validation messages in the MCP tool result.
        result = native.error(str(error))
    except Exception:
        # Local filesystem and database details must stay out of responses.
        return rpc_error(request_id, -32603, "Internal error")

    if result is None:
        if method == "tools/call":
            return rpc_error(request_id, -32602, "Unknown tool")
        if method == "resources/read":
            return rpc_error(request_id, -32002, "Resource not found")
        return rpc_error(request_id, -32601, "Method not found")
    return dict(jsonrpc="2.0", id=request_id, result=result)


if __name__ == "__main__":
    os.umask(0o077)
    for line in sys.stdin.buffer:
        response = handle_line(line)
        if response is not None:
            print(json.dumps(response), flush=True)
