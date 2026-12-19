# Codex Extensions

A collection of independent skills and plugins for Codex. Start with a rough idea, draw the workflow, or follow the checks as Codex works.

| Extension | Try it | Requirements |
| --- | --- | --- |
| [Ambition](plugins/ambition/) · 0.1.1 | Turn “build a dashboard” into a prompt with a concrete decision and acceptance criteria. | Codex plugins |
| [Diagram Studio](plugins/diagram-studio/) · 0.5.0 | Draw native Mermaid diagrams and export high-resolution JPGs. [See examples](examples/diagram-studio/). | Codex plugins |
| [Task Progress](plugins/task-progress/) · 0.6.0 | Track steps and check types in the right sidebar of the current chat. [Try three examples](examples/task-progress/). | macOS, Codex Desktop, Python 3.10+ |

## Install only what you need

Clone once into a stable location. Review the files before installing, especially the Task Progress hook and local MCP server. Skip any extension you already have under another marketplace.

```sh
git clone https://github.com/CJsGit-tech/codex-extensions.git
cd codex-extensions
```

Register the collection once and run the install commands for the plugins you want.

```sh
codex plugin marketplace add "$PWD"
codex plugin add ambition@codex-extensions
codex plugin add diagram-studio@codex-extensions
codex plugin add task-progress@codex-extensions
```

For prompt rewriting, type `@` and choose **Ambition** with the flame icon. The [standalone Ambition skill](skills/ambition/) remains available for those who prefer `$ambition`.

Restart Codex and try a prompt in a fresh conversation. [Installation and verification](docs/installation/) · [Contributing](CONTRIBUTING.md) · [Release guide](docs/publishing/)

## From idea to evidence

| Ambition · sample exchange | Diagram Studio · sample flow | Task Progress · [panel preview](examples/task-progress/compact.png) |
| --- | --- | --- |
| **You** — Build a dashboard. <br> **Codex** — Which decision should it support? <br> **You** — Choose late orders to expedite. | Checkout → Payment timeout → Retry with the same key | ✓ Read requirements <br> ✓ Build view <br> ✗ Check overdue orders |

Task Progress includes its [MIT license](plugins/task-progress/LICENSE). License terms are per extension. This is an independent collection.
