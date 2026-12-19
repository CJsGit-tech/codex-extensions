"""Supply only session identity and instructions. Never persist prompt text."""

import json, sys, re

event = json.load(sys.stdin)
chat = event.get("session_id", "")
if re.fullmatch("[a-zA-Z0-9_-]{1,128}", chat) and not event.get("agent_id"):
    context = (
        f'Task Progress session {chat}. For multi-step tasks, follow-ups or explicit Task Progress '
        f'mentions use the progress skill with chat="{chat}". Track in this conversation only. '
        'Before work call planning, check this chat’s in-app sidebar, then call panel. Reuse the tracker or open it once on the right if absent. '
        'Then create or revise. Never duplicate a pending open or use an external browser. For status only read state. '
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
