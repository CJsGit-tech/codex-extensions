# Task Progress changelog

[繁體中文](CHANGELOG.zh-TW.md)

## 0.7.2

- Use a teal progress ring and checkmark in the marketplace and @ menu.

## 0.7.1

- Reuse the embedded panel across tasks in one chat. Keep prior plans in history and release the view on host teardown.

## 0.7.0

- Display the live checklist in an embedded MCP App with sidebar and inline support.
- Read progress and queue rechecks through MCP. Remove the localhost listener and browser tab management.

## 0.6.0

- Check the in-app sidebar before each foreground task. Reuse this chat’s tracker or reconnect it after a restart. Keep the inline view as a fallback.

## 0.5.2

- Bind reads, updates and panel actions to the host chat. Scope history and terminal tools to one chat. Expire completed plans after 72 hours.

## 0.5.1

- Show check types alongside each step. Collapse prior plans and routine details. Refresh the inline card without repeated chat checklists.

## 0.5.0

- Track tasks in the current conversation with an inline MCP App and compact chat fallback. Remove the HTTP server and tab inventory.
- Keep the existing database, automatic prompt hook, chat isolation and check history. Pause polling while hidden and return smaller responses for updates.

## 0.4.1

- Add Agent Plugins 1.0 metadata and portable local MCP configuration. Keep the 0.4.0 runtime.
## 0.4.0

- First release in this catalog. The [upstream runtime](https://github.com/CJsGit-tech/task-progress/tree/f01aad1699eec92830e0b1c0be3db17d73f209b6/plugins/task-progress) supports eleven check types and automated, evidence-based and manual verification.
- Include the upstream status utility and manual confirmation script with its engine import adjusted for this directory. Add an isolated MCP smoke test.
