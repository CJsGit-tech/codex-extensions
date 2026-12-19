# Task Progress · 0.5.2

Track a multi-step task in a single inline MCP App card. Each row shows its distinct check types. Expand it for evidence and reruns. Failed checks and pending human decisions open automatically. English and Traditional Chinese are supported.

The visible card polls the app-only MCP state tool every two seconds during work and every twelve seconds when idle. Rendering and polling require no model call. Creating the plan and recording outcomes still use agent tool calls. If the client cannot display the card, use a compact chat fallback.

## Install

Use macOS, Git, Python 3.10+ on PATH and a signed-in Codex Desktop with CLI plugin support. The runtime uses the Python standard library. No separate account, API key or third-party Python dependency is needed. From the root of a trusted checkout containing this package, review the [hook](hook.py), [hook configuration](hooks/hooks.json) and [MCP command](.mcp.json). The hook and server run Python as your local user. The server uses standard input/output for MCP and serves the embedded view through MCP. It opens no HTTP listener or browser tab.

```sh
codex plugin marketplace add "$PWD"
codex plugin add task-progress@codex-extensions
```

Keep the checkout available. Avoid registering another marketplace with the same name or enabling two copies of Task Progress. Review the hook in Settings before granting trust and again after updates. Restart Codex and start a new chat.

## Invoke

In a new Desktop chat, type @ and select Task Progress if listed. Ask “Track the README review, link check and summary.” The bundled skill is also available as `$task-progress:progress`. A trusted UserPromptSubmit hook gives automatic guidance for ordinary multi-step work without a mention. The agent decides when to start a plan. Status-only prompts should read the current chat without creating a new task.

To test automatic activation, start a separate conversation and ask “Review the README, run the catalog checks and summarize any failures.” Verify progress appears in the conversation without a browser tab. Switch back and confirm each conversation retains only its own plans. No new hook trust is granted by installation.

## First request

> Use Task Progress to plan a sample checklist for reviewing a README. Do not edit files or run commands.

Expect a sample plan in the current chat, with no project changes. This still writes local plan data. Automatic guidance applies to subsequent multi-step prompts when the hook is enabled. If you decline the hook, request the skill explicitly with `$task-progress:progress`.

## Try it

In a disposable project, ask Codex:

> Use Task Progress to inspect the test suite, run a focused test and summarize the results. Record the named output and show any remaining uncertainty.

Expand a step in the MCP card or request details in chat. A required failed check should keep the step open. The MCP service records rerun requests, and the agent evaluates and runs eligible tests. Never treat a stored command as trusted.

## Verify

From the full repository root, use Node.js 22.19+ and Python 3.10+ to run `python3 -B tests/task-progress/run.py`, `python3 -B examples/task-progress/test_examples.py` and `python3 -B tests/check.py`. Tests live outside the installable package. The smoke test copies the runtime to temporary storage, checks hook output, discovers tools over MCP, saves and reads a sample plan, rejects a different chat and checks the status utility. It does not exercise the Desktop UI.

For passive inspection, use `python3 -I -B status.py` in the current session or specify one chat ID in a separate terminal. Only a human should confirm a manual check, in a separate terminal after reviewing the current expectation. From `plugins/task-progress/`, substitute the actual values in `python3 -I -B scripts/confirm.py CHAT PLAN STEP CHECK REVISION`.

## Failure behavior

- If the panel cannot open, keep the checklist in chat. If MCP is unavailable, report the missing persistence and retry after checking the Python command and plugin status. Do not claim a check passed without evidence.
- To exercise safe failure without using a real project, run the smoke test via `python3 -B tests/task-progress/support/smoke.py`. Its final state request uses another chat ID with a bound test session. Expect an MCP error and no disclosure of that chat’s data.
- To stop using the plugin, disable it and its hook in Codex. Removing the plugin does not erase the separate database.

## Privacy

The hook reads prompt events and returns session-specific guidance without saving the prompt. Plans, check commands, evidence and history persist unencrypted in `$CODEX_HOME/task-progress/plans.sqlite` (normally under `~/.codex`). Each chat has its own checklist, history and rerun queue. MCP calls require a host thread ID or a session-bound process. Completed plans and their evidence expire 72 hours after completion and are pruned on the next store access. Open plans persist. Tool results can enter Codex conversations. Keep private data and temporary view identifiers out of shared materials.

The plugin sends no telemetry to an external service. Codex can include tool output in model requests. The embedded view reads state and queues reruns through the host. The server does not execute queued commands. Requests without a host thread ID or a bound process are rejected. Use only within a trusted single-user account.

[Release notes](CHANGELOG.md) · [MIT license](LICENSE) · [Upstream project](https://github.com/CJsGit-tech/task-progress)

## Local compatibility

Codex CLI 0.174.0 discovered the MCP server but omitted the prompt hook when a portable root manifest was present. This local build uses the Codex manifest and .mcp.json so both are discoverable. The repository keeps the portable definitions outside the installable folder for reference. Recheck hook discovery before changing formats. A discovered hook still requires user trust.
