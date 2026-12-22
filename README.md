# Codex Extensions

A collection of independent skills and plugins for Codex. Start with a rough idea, draw the workflow, or follow the checks as Codex works.

| Extension | Try it | Requirements |
| --- | --- | --- |
| [Ambition](plugins/ambition/) · 0.4.0 | Clarify your goal one question at a time, check assumptions and find suitable tools before drafting a prompt. | Codex plugins |
| [DeepResearch](plugins/deep-research/) · 2.4.0 | Trace evidence, map relationships and compare findings across research updates. | Codex plugins, Python 3.10+, Chrome and Playwright for PDF |
| [Design Studio](plugins/design-studio/) · 0.6.1 | Explore visual directions and approve a style before developing flows, storyboards and design systems. | Codex plugins, optional Python 3.9+ |
| [Diagram Studio](plugins/diagram-studio/) · 0.5.1 | Draw native Mermaid diagrams and export high-resolution JPGs. [See examples](examples/diagram-studio/). | Codex plugins |
| [ImageGen Studio](plugins/imagegen-studio/) · 0.1.0 | Explore original silhouettes, refine references and prepare Blender turnarounds. | Codex plugins and built-in image generation |
| [Task Progress](plugins/task-progress/) · 0.7.2 | Follow live checks in the Codex sidebar without a localhost server. [Try three examples](examples/task-progress/). | macOS, Codex Desktop, Python 3.10+ |
| [Video Scripts](plugins/video-scripts/) · 1.4.0 | Plan educational videos or cinematic edits from brief to finished cut. | Codex plugins, optional Python 3.10+ |

## Install in Codex Desktop

Add the public **Codex Extensions** marketplace once, then choose the plugins you need. No manual clone is needed.

1. On the computer running Desktop, open a terminal with Git and the Codex CLI installed. Run this once from any directory.

   ```sh
   codex plugin marketplace add https://github.com/CJsGit-tech/codex-extensions.git
   ```

2. Restart Desktop. Open **Plugins**, choose **Codex Extensions** in the source picker, then select **Install** for each plugin you want.
3. For **Task Progress** on macOS, check that Python 3.10+ is available. Review the [hook](plugins/task-progress/hook.py) and [local MCP server](plugins/task-progress/server.py) before granting trust in **Settings → Hooks** for automatic tracking.
4. Start a new chat, type `@`, and select **Ambition**, **DeepResearch**, **Design Studio**, **Diagram Studio**, **ImageGen Studio**, **Video Scripts**, or **Task Progress**.

[Installation, example prompts, updates and troubleshooting](docs/installation/) · [Standalone Ambition skill](skills/ambition/) · [Contributing](CONTRIBUTING.md) · [Release guide](docs/publishing/)

## From idea to evidence

| Ambition · sample exchange | Diagram Studio · sample flow | Task Progress · [panel preview](examples/task-progress/compact.png) |
| --- | --- | --- |
| **You** — Build a dashboard. <br> **Codex** — Which decision should it support? <br> **You** — Choose late orders to expedite. | Checkout → Payment timeout → Retry with the same key | ✓ Read requirements <br> ✓ Build view <br> ✗ Check overdue orders |

Task Progress includes its [MIT license](plugins/task-progress/LICENSE). License terms are per extension. This is an independent collection.
