"""Validate the catalog using a temporary profile. Run from a trusted checkout."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Catalog(unittest.TestCase):
    def test_links_and_catalog(self):
        for doc in ROOT.rglob("*.md"):
            for url in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
                if "://" in url:
                    continue
                dest = (doc.parent / url.split("#")[0]).resolve()
                self.assertTrue(dest.is_relative_to(ROOT) and dest.exists(), (doc, url))
                if dest.is_dir():
                    self.assertTrue((dest / "README.md").is_file(), dest)
        for kind in ("skills", "plugins"):
            for package in (ROOT / kind).iterdir():
                if package.is_dir():
                    self.assertTrue((package / "README.md").is_file())
                    self.assertIn(f"({kind}/{package.name}/)", (ROOT / "README.md").read_text())

    def test_native_diagram_examples(self):
        gallery = ROOT / "examples/diagram-studio"
        sources = [(gallery / f"{name}.mmd").read_text()
                   for name in ("cloud", "api", "workflow")]
        self.assertEqual([src.splitlines()[0] for src in sources],
                         ["architecture-beta", "sequenceDiagram", "flowchart TD"])
        for folder in (gallery, ROOT / "plugins/diagram-studio"):
            with self.subTest(folder=folder):
                text = (folder / "README.md").read_text()
                blocks = re.findall(r"^```mermaid\n(.*?)^```$", text, re.M | re.S)
                self.assertEqual(blocks, sources)
                self.assertNotIn("-mermaid.png", text)

        for name in ("cloud", "api", "workflow"):
            data = (gallery / "jpg" / (name + ".jpg")).read_bytes()
            self.assertTrue(data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9"))

    def test_scope_guidance_is_packaged(self):
        # Distribution check only. Exercise the README scenarios in fresh contexts.
        for name, markers in {
            "ambition": ("breadth and depth", "illustrations", "subsequent clarifications"),
            "video-scripts": ("廣度與難度", "畫面重心", "內容檢查與技術驗收",
                              "簡短詢問並等待答覆", "不重複詢問", "不需等待"),
        }.items():
            package = ROOT / "plugins" / name
            skill = (package / "skills" / name / "SKILL.md").read_text()
            version = json.loads((package / "plugin.json").read_text())["version"]
            with self.subTest(plugin=name):
                for marker in markers:
                    self.assertIn(marker, skill)
                self.assertIn(version, (package / "README.md").read_text().splitlines()[0])
                self.assertIn(f"plugins/{name}/) · {version}", (ROOT / "README.md").read_text())

    def test_ambition_plugin(self):
        root = ROOT / "plugins/ambition"
        manifest = json.loads((root / "plugin.json").read_text())
        overlay = json.loads((root / ".codex-plugin/plugin.json").read_text())
        ui = manifest["extensions"]["com.openai"]["interface"]
        self.assertEqual(ui, overlay["interface"])
        self.assertEqual(manifest["version"], overlay["version"])
        self.assertEqual(ui["composerIcon"], "./assets/icon.png")
        self.assertEqual(ui["logo"], ui["composerIcon"])
        self.assertEqual((root / ui["logo"]).read_bytes()[:24], bytes.fromhex(
            "89504e470d0a1a0a0000000d494844520000020000000200"))
        skill = Path("skills/ambition/SKILL.md")
        self.assertEqual((root / skill).read_bytes(), (ROOT / skill).read_bytes())

    def test_ambition_prompt_contract(self):
        root = ROOT / "plugins/ambition"
        manifest = json.loads((root / "plugin.json").read_text())
        ui = manifest["extensions"]["com.openai"]["interface"]
        self.assertLessEqual(len(ui["shortDescription"]), 30)
        for doc in [ROOT / "README.md", root / "README.md", ROOT / "skills/ambition/README.md"]:
            self.assertIn("· " + manifest["version"], doc.read_text())
        skill = (root / "skills/ambition/SKILL.md").read_text()
        self.assertEqual(re.findall(r"^- [*][*](.+?)[*][*]", skill, re.M),
                         ["Ambition", "Scope", "Depth", "Range & Speed", "Environment"])
        for phrase in ("one brief question and wait", "ask before switching",
                       "official sources and trusted registries", "free of private data",
                       "one compact prompt", "Rewrite only"):
            with self.subTest(requirement=phrase):
                self.assertIn(phrase, skill)

    def test_imagegen_studio(self):
        root = ROOT / "plugins/imagegen-studio"
        meta = json.loads((root / "plugin.json").read_text())
        native = json.loads((root / ".codex-plugin/plugin.json").read_text())
        for key in ("name", "version", "description"):
            self.assertEqual(meta[key], native[key])
        self.assertEqual(native["interface"], meta["extensions"]["com.openai"]["interface"])
        for key in ("logo", "composerIcon"):
            self.assertTrue((root / native["interface"][key]).is_file())
        skill = (root / native["skills"] / "imagegen-studio/SKILL.md").read_text()
        for rule in ("**Creative**", "**Reference**", "**Precision**",
                     "Never switch to a paid API", "Respect exact call limits"):
            self.assertIn(rule, skill)
        self.assertIn("plugins/imagegen-studio/) · " + meta["version"], (ROOT / "README.md").read_text())

    def test_plugin_icons(self):
        for name in ("deep-research", "diagram-studio", "task-progress", "video-scripts"):
            root = ROOT / "plugins" / name
            native = json.loads((root / ".codex-plugin/plugin.json").read_text())
            portable = ROOT / "portable" / name if name == "task-progress" else root
            meta = json.loads((portable / "plugin.json").read_text())
            self.assertEqual(meta["version"], native["version"])
            for ui in (native["interface"], meta["extensions"]["com.openai"]["interface"]):
                if name in ("deep-research", "video-scripts"):
                    self.assertEqual(ui["composerIcon"], "./assets/icon.svg")
                    self.assertEqual(ui["composerIconDark"], "./assets/icon-dark.svg")
                    self.assertEqual(ui["logoDark"], ui["composerIconDark"])
                    self.assertTrue((root / ui["logoDark"]).is_file())
                else:
                    self.assertEqual(ui["composerIcon"], "./assets/icon.png")
                self.assertEqual(ui["logo"], ui["composerIcon"])
            self.assertEqual((root / "assets/icon.png").read_bytes()[:24], bytes.fromhex(
                "89504e470d0a1a0a0000000d494844520000020000000200"))
            self.assertTrue((root / "assets/icon.svg").is_file())

    def test_clean_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            profile = home / ".codex"
            profile.mkdir()
            env = dict(HOME=tmp, CODEX_HOME=str(profile), PATH=os.environ["PATH"])

            def install(*args):
                subprocess.run(["codex", "plugin", *args], env=env, cwd=home,
                               check=True, timeout=45)

            def check_skill(path, name):
                text = path.read_text()
                self.assertTrue(text.startswith("---\n"))
                header, body = text[4:].split("\n---\n", 1)
                self.assertIn("name: " + name, header.splitlines())
                self.assertIn("description:", header)
                self.assertTrue(body.strip())

            for src in (ROOT / "skills").glob("*/SKILL.md"):
                dest = profile / "skills" / src.parent.name
                shutil.copytree(src.parent, dest)
                check_skill(dest / "SKILL.md", dest.name)
            self.assertTrue((profile / "skills/ambition/SKILL.md").exists())
            install("marketplace", "add", str(ROOT))
            market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
            names = [entry["name"] for entry in market["plugins"]]
            self.assertCountEqual(names, [d.name for d in (ROOT / "plugins").iterdir() if d.is_dir()])
            for name in names:
                src = ROOT / "plugins" / name
                meta = json.loads((src / ".codex-plugin/plugin.json").read_text())
                self.assertEqual(meta["name"], name)
                install("add", name + "@codex-extensions")
                dest = profile / "plugins/cache/codex-extensions" / name / meta["version"]
                for file in src.rglob("*"):
                    if file.is_file() and "__pycache__" not in file.parts:
                        self.assertEqual(file.read_bytes(), (dest / file.relative_to(src)).read_bytes(), file)
                for skill in (dest / "skills").glob("*/SKILL.md"):
                    check_skill(skill, skill.parent.name)
                if name == "task-progress":
                    subprocess.run([sys.executable, "-B", str(ROOT / "tests/task-progress/support/smoke.py"),
                                    str(dest)], cwd=home, env=env, check=True, timeout=45)
            subprocess.run([sys.executable, "-B", str(ROOT / "tests/host.py")],
                           cwd=home, env=env, check=True, timeout=40)


if __name__ == "__main__":
    unittest.main(verbosity=2)
