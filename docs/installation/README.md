# Install and verify

Use Git and a signed-in Codex client. For plugins, check that `codex plugin marketplace add --help` is available. These instructions use the CLI and a local clone registered by absolute path. Keep that clone in place.

Follow the [quick start](../../README.md). For `@Ambition`, install the plugin with `codex plugin add ambition@codex-extensions` after registering the marketplace. To install only the standalone `$ambition` skill manually from the clone on macOS or Linux, run this from the root. It refuses to replace an existing directory.

```sh
dest="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$dest" && mkdir "$dest/ambition" && cp skills/ambition/SKILL.md "$dest/ambition/"
```

Check `codex plugin marketplace list --json` and `codex plugin list`. If a plugin is missing, confirm that the CLI and Desktop use the same Codex home. Avoid enabling the same plugin twice. For Task Progress, inspect the hook before approving it in Settings. After upgrading Task Progress, check whether the hook needs renewed trust. Restart the client and run the example in the relevant extension README. Confirm the sidebar opens once, remains in the same chat on follow-ups and reopens on the next task after dismissal. Keep the local panel URL private.

To check a disposable installation of all three packages from this checkout, run `python3 -B tests/check.py` with Python 3.10+ and the Codex CLI. This checks packaging and local behavior. Use the example conversations to assess model output separately.
