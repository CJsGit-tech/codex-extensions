# Task Progress · 0.4.0

Track a multi-step Codex task in a sidebar. Expand each step to see evidence, review failed checks and request eligible reruns. The panel supports English and Traditional Chinese.

![Example task checklist from the upstream project](assets/panel-light.png)

## Install

Use macOS, Git, Python 3.10+ on PATH and a signed-in Codex Desktop with CLI plugin support. The runtime uses the Python standard library. Register the [repository marketplace](../../README.md) first. Avoid enabling two copies of Task Progress in the same profile.

```sh
codex plugin add task-progress@codex-extensions
```

Review [the prompt hook](hook.py), [its configuration](hooks/hooks.json) and [MCP settings](.mcp.json) before granting trust. Review again if an update changes the hook or installation path. Start a new chat.

## Try it

In a disposable project, ask Codex:

> Use Task Progress to inspect the test suite, run a focused test and summarize the results. Record the named output and show any remaining uncertainty.

Open the step in the sidebar. A required failed check should keep the step open. The MCP service records rerun requests, and the agent evaluates and runs eligible tests. Never treat a stored command as trusted.

## Verify

From this plugin directory in a trusted checkout, run `python3 -B smoke.py`. It copies the runtime to temporary storage, checks hook output, discovers tools over MCP, saves and reads a sample plan, rejects a different chat and checks the status utility. It does not exercise the Desktop UI.

For passive inspection, use `python3 -I -B status.py CHAT_ID`. Only a human should confirm a manual check, in a separate terminal after reviewing the current expectation. From this directory, substitute the actual values in `python3 -I -B scripts/confirm.py CHAT PLAN STEP CHECK REVISION`.

## Privacy

The hook reads prompt events and returns session-specific guidance without saving the prompt. Plans, check commands, evidence and history persist unencrypted in `$CODEX_HOME/task-progress/plans.sqlite` (normally under `~/.codex`). Completed plans expire after 14 days and are pruned on later activity. Open plans persist. Tool results can enter Codex conversations. Keep private data and local panel URLs out of shared materials.

[Release notes](CHANGELOG.md) · [MIT license](LICENSE) · [Upstream project](https://github.com/CJsGit-tech/task-progress)
