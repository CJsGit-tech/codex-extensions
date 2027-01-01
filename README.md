# Codex Extensions

[繁體中文](README.zh-TW.md)

Choose a plugin for the result you need. Each runs independently in Codex. Follow the workflow links to see what happens after your prompt, when Codex waits for input and what you get back.

[Install in Codex Desktop](#install-in-codex-desktop) · [Try 21 prompts](examples/) · [Compare all seven workflows](docs/workflows.md)

## Try a prompt

Once you’ve installed a plugin, type `@` in a new chat and select its name. Copy just the request from a [worked example](examples/). The example shows what Codex did and what it returned.

[![Three starter prompts for Diagram Studio](examples/diagram-studio/prompts.png)](examples/diagram-studio/runs.md)

## Choose a plugin

| Extension | What you can do | Requirements | Guides |
| --- | --- | --- | --- |
| [Ambition](plugins/ambition/) · 0.4.0 | Clarify your goal one question at a time, check assumptions and find suitable tools before drafting a prompt. | Codex plugins | [Examples](examples/ambition/runs.md) · [Stages](docs/workflows.md#ambition) |
| [DeepResearch](plugins/deep-research/) · 2.4.0 | Trace evidence, map relationships and compare findings across research updates. | Codex plugins, Python 3.10+, Chrome and Playwright for PDF | [Examples](examples/deep-research/runs.md) · [Stages](docs/workflows.md#deepresearch) |
| [Design Studio](plugins/design-studio/) · 0.10.0 | Write a Markdown narrative for each screen, link it to wireframes, explore styles and choose BI charts. | Codex plugins, optional Python 3.9+ | [Examples](examples/design-studio/runs.md) · [Stages](docs/workflows.md#design-studio) |
| [Diagram Studio](plugins/diagram-studio/) · 0.7.0 | Preview Mermaid, edit module ports, wires and fonts, and export PNG or JPG. [See examples](examples/diagram-studio/). | Codex Desktop with MCP Apps, Python 3 | [Examples](examples/diagram-studio/runs.md) · [Stages](docs/workflows.md#diagram-studio) |
| [ImageGen Studio](plugins/imagegen-studio/) · 0.1.0 | Explore original silhouettes, refine references and prepare Blender turnarounds. | Codex plugins and built-in image generation | [Examples](examples/imagegen-studio/runs.md) · [Stages](docs/workflows.md#imagegen-studio) |
| [Task Progress](plugins/task-progress/) · 0.7.2 | Follow live checks in the Codex sidebar without a localhost server. [Try three examples](examples/task-progress/). | macOS, Codex Desktop, Python 3.10+ | [Examples](examples/task-progress/runs.md) · [Stages](docs/workflows.md#task-progress) |
| [Video Scripts](plugins/video-scripts/) · 1.4.0 | Plan educational videos or cinematic edits from brief to finished cut. | Codex plugins, optional Python 3.10+ | [Examples](examples/video-scripts/runs.md) · [Stages](docs/workflows.md#video-scripts) |

## Install in Codex Desktop

Add the public **Codex Extensions** marketplace once, then choose the plugins you need. No manual clone is needed.

1. On the computer running Desktop, open a terminal with Git and the Codex CLI installed. Run this once from any directory.

   ```sh
   codex plugin marketplace add https://github.com/CJsGit-tech/codex-extensions.git
   ```

2. Quit and reopen the Codex desktop app. You don’t need to restart your computer. Open **Plugins**, choose **Codex Extensions** in the source picker, then select **Install** for each plugin you want.
3. For **Task Progress** on macOS, check that Python 3.10+ is available. Review the [hook](plugins/task-progress/hook.py) and [local MCP server](plugins/task-progress/server.py) before granting trust in **Settings → Hooks** for automatic tracking.
4. Start a new chat, type `@`, and select **Ambition**, **DeepResearch**, **Design Studio**, **Diagram Studio**, **ImageGen Studio**, **Video Scripts**, or **Task Progress**.

[Installation, example prompts, updates and troubleshooting](docs/installation/) · [Standalone Ambition skill](skills/ambition/) · [Contributing](CONTRIBUTING.md) · [Release guide](docs/publishing/)

## Licensing

Task Progress includes its [MIT license](plugins/task-progress/LICENSE). License terms are per extension. This is an independent collection.
