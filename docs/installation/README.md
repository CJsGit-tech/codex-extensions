# Install Codex Extensions

[繁體中文](README.zh-TW.md)

## Add the marketplace once

Use a signed-in desktop app with plugin support, Git and the Codex CLI on the same computer. Run the command below in a terminal using the same user and Codex home as Desktop. If **Codex Extensions** already appears in your plugin sources, skip this step.

```sh
codex plugin marketplace add https://github.com/CJsGit-tech/codex-extensions.git
```

The CLI downloads a managed snapshot of this public GitHub repository. You can run the command from any directory. Adding the source makes the plugins discoverable. You choose which ones to install.

## Install in Desktop

1. Fully quit the Codex desktop app (⌘Q on macOS), reopen it and go to **Plugins**. You don’t need to restart your computer.
2. Select **Codex Extensions** in the marketplace source picker. This independent catalog is separate from the default directory.
3. Open **Ambition**, **DeepResearch**, **Design Studio**, **Diagram Studio**, **ImageGen Studio**, **Video Scripts** or **Task Progress** and select **Install**. Repeat for each plugin you want.
4. For Task Progress, follow the hook setup below. Start a fresh chat after installation.

See [OpenAI’s marketplace guide](https://developers.openai.com/codex/plugins/build) for supported sources and client differences.

## Alternative: install from the terminal

After registering the source, run only the lines for the plugins you want. Skip any you already installed in Desktop.

```sh
codex plugin add ambition@codex-extensions
codex plugin add deep-research@codex-extensions
codex plugin add design-studio@codex-extensions
codex plugin add imagegen-studio@codex-extensions
codex plugin add diagram-studio@codex-extensions
codex plugin add video-scripts@codex-extensions
codex plugin add task-progress@codex-extensions
```

## Enable automatic tracking for Task Progress

Use macOS with Python 3.10 or later on PATH. Check with `python3 --version`. Review the [hook configuration](../../plugins/task-progress/hooks/hooks.json), [hook code](../../plugins/task-progress/hook.py) and [MCP server](../../plugins/task-progress/server.py). They run locally as your user. If you trust the code, open **Settings → Hooks**, select **Task Progress** and grant trust. Quit and reopen the Codex desktop app.

## Verify the installation

In a new chat, type `@` and select the plugin before sending a prompt.

[Choose a starter prompt](../../examples/) and compare the result with the recorded run. For example, select **Ambition** and paste the text below.

```text
Help me write a prompt for a dashboard.
```

Look for a question about what the dashboard should help you decide. The wording can vary.

To check automatic tracking, repeat a [Task Progress example](../../examples/task-progress/runs.md) in another fresh chat without an `@` mention. Depending on the client, the panel can appear inline or in the sidebar.

## Update or troubleshoot

- **Missing source** — Run `codex plugin marketplace list`. Look for `codex-extensions`. Check that the CLI and Desktop share the same Codex home and that your workspace allows custom sources.
- **Missing plugin** — Run `codex plugin list`, confirm the plugin is installed and enabled, then quit and reopen the Codex desktop app and try `@` in a new chat. Avoid enabling duplicates from different sources.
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
