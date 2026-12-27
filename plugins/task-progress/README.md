# Task Progress · 0.7.2

[繁體中文](README.zh-TW.md)

Track a multi-step task in the current chat’s embedded app. Each row shows its distinct check types. Expand it for evidence and reruns. Failed checks and pending human decisions open automatically. English and Traditional Chinese are supported.

[Try three prompts](../../examples/task-progress/runs.md) · [View the execution flow](../../docs/workflows.md#task-progress) · [Plugin catalog](../../README.md)

[![Three starter prompts for Task Progress](../../examples/task-progress/prompts.png)](../../examples/task-progress/runs.md)

## Live updates in Codex Desktop

New tasks replace the active checklist in the same chat. Expand “Earlier in this chat” to see previous plans. A hidden panel is reused even when polling pauses. After a host teardown notification, the next task can open a fresh view. If the host closes a panel without notifying the plugin, ask “Reopen Task Progress” to recover it. Restarting the MCP server resets the in-memory view registry.

Version 0.7.2 embeds the checklist as an MCP App. Codex Desktop can show it in the right sidebar or inline. While visible, the app checks for updates every two seconds during work and every four seconds when idle. It uses the existing MCP connection, so it opens no localhost port.

In a 0.7.0 macOS Desktop test after restart, the same sidebar updated from **2/3 steps complete** to **3/3 steps verified** without a reload. Earlier plans remained available in the chat.

## Install

Use macOS, Git, Python 3.10+ on PATH and a signed-in Codex Desktop with CLI plugin support. The runtime uses the Python standard library. No separate account, API key or third-party Python dependency is needed. From the root of a trusted checkout containing this package, review the [hook](hook.py), [hook configuration](hooks/hooks.json) and [MCP command](.mcp.json). The hook and server run Python as your local user. MCP uses standard input/output. The app communicates via host MCP calls without an HTTP listener.

```sh
codex plugin marketplace add "$PWD"
codex plugin add task-progress@codex-extensions
```

Keep the checkout available. Avoid registering another marketplace with the same name or enabling two copies of Task Progress. Review the hook in Settings before granting trust and again after updates. Quit and reopen the Codex desktop app and start a new chat.

## Upgrade from 0.6.0

From your existing codex-extensions checkout, run the following commands.

```sh
git pull --ff-only
codex plugin add task-progress@codex-extensions
```

Quit and reopen the Codex desktop app to stop the old HTTP listener and load the embedded app. Close any old browser tracker tab. Check hook trust in Settings if you use automatic tracking.

## Invoke

In a new Desktop chat, type @ and select Task Progress if listed. Ask “Track the README review, link check and summary.” The bundled skill is also available as `$task-progress:progress`. A trusted UserPromptSubmit hook gives automatic guidance for ordinary multi-step work without a mention. The agent decides when to start a plan. Status-only prompts should read the current chat without creating a new task.

To test automatic activation, start a separate conversation and ask “Review the README, run the catalog checks and summarize any failures.” Check the embedded app for live updates. Switch back and confirm each conversation retains only its own plans. No new hook trust is granted by installation.

## First request

> Use Task Progress to plan a sample checklist for reviewing a README. Do not edit files or run commands.

Expect a sample plan in the current chat, with no project changes. This still writes local plan data. Automatic guidance applies to subsequent multi-step prompts when the hook is enabled. If you decline the hook, request the skill explicitly with `$task-progress:progress`.

## Try it

In a disposable project, ask Codex:

> Use Task Progress to inspect the test suite, run a focused test and summarize the results. Record the named output and show any remaining uncertainty.

Expand a step in the app or request details in chat. A required failed check should keep the step open. The MCP service records rerun requests, and the agent evaluates and runs eligible tests. Never treat a stored command as trusted.

## Verify

From the full repository root, use Node.js 22.19+ and Python 3.10+ to run `python3 -B tests/task-progress/run.py`, `python3 -B examples/task-progress/test_examples.py` and `python3 -B tests/check.py`. Tests live outside the installable package. The smoke test copies the runtime to temporary storage, checks hook output, discovers tools over MCP, saves and reads a sample plan, rejects a different chat and checks the status utility. It does not exercise the Desktop UI.

For passive inspection, use `python3 -I -B status.py` in the current session or specify one chat ID in a separate terminal. Only a human should confirm a manual check, in a separate terminal after reviewing the current expectation. From `plugins/task-progress/`, substitute the actual values in `python3 -I -B scripts/confirm.py CHAT PLAN STEP CHECK REVISION`.

## Failure behavior

- If the panel cannot open, keep the checklist in chat. If MCP is unavailable, report the missing persistence and retry after checking the Python command and plugin status. Do not claim a check passed without evidence.
- To exercise safe failure without using a real project, run the smoke test via `python3 -B tests/task-progress/support/smoke.py`. Its final state request uses another chat ID with a bound test session. Expect an MCP error and no disclosure of that chat’s data.
- To stop using the plugin, disable it and its hook in Codex. Removing the plugin does not erase the separate database.

## Privacy

The hook reads prompt events and returns session-specific guidance without saving the prompt. Plans, check commands, evidence and history persist unencrypted in `$CODEX_HOME/task-progress/plans.sqlite` (normally under `~/.codex`). Each chat has its own checklist, history and rerun queue. MCP calls require a host thread ID or a session-bound process. Completed plans and their evidence expire 72 hours after completion and are pruned on the next store access. Open plans persist. Tool results can enter Codex conversations. Keep private data and temporary view identifiers out of shared materials.

The plugin sends no telemetry to an external service. Codex can include tool output in model requests. The embedded app reads state and queues reruns through MCP. The server does not execute queued commands. The MCP server rejects calls without a host thread ID or process binding. Use only within a trusted single-user account.

[Release notes](CHANGELOG.md) · [MIT license](LICENSE) · [Upstream project](https://github.com/CJsGit-tech/task-progress)

## Local compatibility

Codex CLI 0.174.0 discovered the MCP server but omitted the prompt hook when a portable root manifest was present. This local build uses the Codex manifest and .mcp.json so both are discoverable. The repository keeps the portable definitions outside the installable folder for reference. Recheck hook discovery before changing formats. A discovered hook still requires user trust.
