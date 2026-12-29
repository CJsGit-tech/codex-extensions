import tempfile
import unittest
from pathlib import Path
from test_modes import studio, SCRIPT


class SignoffTests(unittest.TestCase):
    def test_discovery_never_claims_optical_alignment(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "P01.png").touch()
            for brief in ("@Design Studio narrative", "Create a wireframe",
                          "我已經核准風格", "Verify this screen", "Review only"):
                with self.subTest(brief=brief):
                    result = studio.discover(root, brief)
                    self.assertEqual(result["optical_alignment"], {
                        "required_before": "visual_completion",
                        "evidence": "current_renders",
                        "initial_status": "pending",
                    })
            self.assertEqual(list(root.iterdir()), [root / "P01.png"])

    def test_optical_review_is_required_before_visual_completion(self):
        skill = SCRIPT.parents[1]
        core = (skill / "SKILL.md").read_text()
        self.assertIn("## Mandatory optical alignment", core)
        self.assertIn("](REVIEW.md#optical-alignment)", core)
        review = (skill / "REVIEW.md").read_text().split("## Optical alignment\n")[1].split("\n## ")[0]
        for cue in ("latest render", "visible glyphs", "actual size", "render again",
                    "通過", "待修", "待驗", "Only Passed", "read-only", "narrative-only"):
            self.assertIn(cue, review)
        self.assertIn("視覺對齊待驗", (skill / "NARRATIVE.md").read_text())

    def test_discovery_never_infers_user_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            for brief in ('完整四份文件一次產出', '我喜歡 C', '試試 A 加 C', 'Redesign the app'):
                with self.subTest(brief=brief):
                    gate = studio.discover(Path(folder), brief)['style_signoff']
                    self.assertEqual(gate['before_approval'], ['01'])
                    self.assertEqual(gate['stop_for'], 'explicit_user_style_choice')
                    self.assertEqual(gate['after_approval_if_requested'], ['02', '03', '04'])
            self.assertFalse(list(Path(folder).iterdir()))

    def test_core_and_package_include_stop(self):
        skill = SCRIPT.parents[1]
        for name in ('SKILL.md', 'DELIVERABLES.md'):
            text = (skill / name).read_text()
            self.assertIn('Mandatory style sign-off', text)
            self.assertIn('02–04', text)
