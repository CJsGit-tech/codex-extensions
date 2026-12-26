import json
import re
import unittest

from test_modes import SCRIPT


class GuidanceTests(unittest.TestCase):
    def test_packaged_links_resolve_inside_skill(self):
        skill = SCRIPT.parents[1]
        for doc in skill.glob("*.md"):
            for relative in re.findall(r"\]\(([^):#]+\.md)(?:#[^)]*)?\)", doc.read_text()):
                with self.subTest(doc=doc.name, target=relative):
                    target = (doc.parent / relative).resolve()
                    self.assertIn(skill, target.parents)
                    self.assertTrue(target.is_file())

    def test_research_before_wireframe(self):
        text = (SCRIPT.parents[1] / "SKILL.md").read_text()
        research = text[:text.index("**Wireframe.")]
        for term in ("gpt-6.3-astra", "reasoning_effort: high", "Wait for findings",
                     "](CREATIVE.md)", "](VISUALIZATION.md)"):
            self.assertIn(term, research)

    def test_published_version_matches_catalog_and_native_plugin(self):
        plugin = SCRIPT.parents[3]
        portable = json.loads((plugin / "plugin.json").read_text())
        native = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
        for field in ("name", "version", "description"):
            self.assertEqual(native[field], portable[field])
        version = native["version"]
        self.assertIn("Design Studio · " + version, (plugin / "README.md").read_text())
        catalog = (plugin.parents[1] / "README.md").read_text()
        self.assertIn("plugins/design-studio/) · " + version, catalog)
