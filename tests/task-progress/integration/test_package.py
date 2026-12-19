"""Check the actual files addressed by Codex after a package-only copy."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest


class Package(unittest.TestCase):
    def test_manifest_targets(self):
        with tempfile.TemporaryDirectory() as home:
            source = Path(__file__).resolve().parents[3] / "plugins/task-progress"
            package = Path(home) / "task-progress"
            self.assertFalse(any(entry.is_symlink() for entry in source.rglob("*")))
            shutil.copytree(source, package)
            manifest = json.loads((package / ".codex-plugin/plugin.json").read_text())
            self.assertEqual(manifest["name"], "task-progress")
            for key in ("composerIcon", "logo"):
                self.assertTrue((package / manifest["interface"][key]).is_file())
            self.assertTrue((package / manifest["skills"] / "progress/SKILL.md").is_file())
            mcp = json.loads((package / manifest["mcpServers"]).read_text())["mcpServers"]["progress"]
            self.assertEqual(mcp["command"], "python3")
            self.assertEqual(mcp["args"], ["-B", "server.py"])
            self.assertTrue((package / mcp["cwd"] / mcp["args"][-1]).is_file())
            hooks = json.loads((package / manifest["hooks"]).read_text())["hooks"]
            self.assertEqual(set(hooks), {"UserPromptSubmit"})
            command = hooks["UserPromptSubmit"][0]["hooks"][0]["command"]
            self.assertEqual(command, 'python3 -B "$PLUGIN_ROOT/hook.py"')
            self.assertTrue((package / "hook.py").is_file())
