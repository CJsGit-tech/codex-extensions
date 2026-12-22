# Install Codex Extensions

## Add the marketplace once

Use a signed-in desktop app with plugin support, Git and the Codex CLI on the same computer. Run the command below in a terminal using the same user and Codex home as Desktop. If **Codex Extensions** already appears in your plugin sources, skip this step.

```sh
codex plugin marketplace add https://github.com/CJsGit-tech/codex-extensions.git
```

The CLI downloads a managed snapshot of this public GitHub repository. You can run the command from any directory. Adding the source makes the plugins discoverable. You choose which ones to install.

## Install in Desktop

1. Restart the desktop app and open the **Plugins** directory.
2. Select **Codex Extensions** in the marketplace source picker. This independent catalog is separate from the default directory.
3. Open **Ambition**, **Design Studio**, **Diagram Studio**, **ImageGen Studio**, **Video Scripts** or **Task Progress** and select **Install**. Repeat for each plugin you want.
4. For Task Progress, follow the hook setup below. Start a fresh chat after installation.

See [OpenAI’s marketplace guide](https://developers.openai.com/codex/plugins/build) for supported sources and client differences.

## Alternative: install from the terminal

After registering the source, run only the lines for the plugins you want. Skip any you already installed in Desktop.

```sh
codex plugin add ambition@codex-extensions
codex plugin add design-studio@codex-extensions
codex plugin add imagegen-studio@codex-extensions
codex plugin add diagram-studio@codex-extensions
codex plugin add video-scripts@codex-extensions
codex plugin add task-progress@codex-extensions
```

## Enable automatic tracking for Task Progress

Use macOS with Python 3.10 or later on PATH. Check with `python3 --version`. Review the [hook configuration](../../plugins/task-progress/hooks/hooks.json), [hook code](../../plugins/task-progress/hook.py) and [MCP server](../../plugins/task-progress/server.py). They run locally as your user. If you trust the code, open **Settings → Hooks**, select **Task Progress** and grant trust. Restart Desktop.

## Verify the installation

In a new chat, type `@` and select the plugin before sending a prompt.

| Plugin | Example prompt | What to look for |
| --- | --- | --- |
| Ambition | Improve my prompt for building a sales dashboard. | Clarifying questions or a revised prompt. |
| Diagram Studio | Show an API timeout and retry as a Mermaid sequence diagram. | A sequence diagram in chat. |
| ImageGen Studio | 只給我三種海洋探測機設計提示詞, 造型要不同. | Three distinct silhouettes and no render. |
| Design Studio | 請為海邊小屋 App 做完整四份設計提案. | Only 01 Creative Directions until you select a style. |
| Video Scripts | 用 15 秒解釋訊號放大, 只要分鏡. | A timed storyboard showing the input and output. |
| Task Progress | Track three steps: review the README, check its links and summarize findings. | An embedded plan with progress updates. |

To check automatic tracking, repeat the Task Progress example in another fresh chat without an `@` mention. Depending on the client, the panel can appear inline or in the sidebar.

## Update or troubleshoot

- **Missing source** — Run `codex plugin marketplace list`. Look for `codex-extensions`. Check that the CLI and Desktop share the same Codex home and that your workspace allows custom sources.
- **Missing plugin** — Run `codex plugin list`, confirm the plugin is installed and enabled, then restart Desktop and try `@` in a new chat. Avoid enabling duplicates from different sources.
- **GitHub updates** — Run `codex plugin marketplace upgrade codex-extensions`, then repeat the install commands above for the plugins you use. Review any changed Task Progress hook before renewing trust.
- **Existing local checkout** — If you registered a directory instead of the GitHub URL, keep it in place. Run `git pull --ff-only` in that checkout before reinstalling. Avoid registering the same marketplace name twice.

## Optional standalone Ambition skill

For the independent `$ambition` shortcut, run this from a local clone of the repository on macOS or Linux. It refuses to replace an existing skill directory. The plugin already provides `@Ambition`.

```sh
dest="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$dest" && mkdir "$dest/ambition" && cp skills/ambition/SKILL.md "$dest/ambition/"
```

## Contributor checks

To check a disposable installation of all plugins from this checkout, run `python3 -B tests/check.py` with Python 3.10+ and the Codex CLI. This checks packaging and local behavior. Use the example conversations to assess model output separately.
