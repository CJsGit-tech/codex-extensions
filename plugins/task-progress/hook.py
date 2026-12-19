"""Supply only session identity and instructions. Never persist prompt text."""

import json, sys, re

event = json.load(sys.stdin)
chat = event.get("session_id", "")
if re.fullmatch("[a-zA-Z0-9_-]{1,128}", chat) and not event.get("agent_id"):
    context = (
        f'Task Progress session {chat}. For multi-step tasks, follow-ups or explicit Task Progress '
        f'mentions use the progress skill with chat="{chat}". Track in this conversation only. '
        'Call planning before work. After create or revise call show_progress with showProgress once unless the embedded app is already open. Never open a browser. '
        'Skip trivial tasks. If unavailable keep a compact checklist and evidence in chat.'
    )
    print(
        json.dumps(
            {
                "hookSpecificOutput": dict(
                    hookEventName="UserPromptSubmit", additionalContext=context
                )
            }
        )
    )
