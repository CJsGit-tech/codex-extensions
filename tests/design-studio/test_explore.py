import tempfile
import unittest
from pathlib import Path

from test_modes import studio


class ExploreTests(unittest.TestCase):
    def test_ideas_and_mood_only(self):
        for brief in (
            "找一些海岸生活的靈感",
            "幫小貓想三種設計方向",
            "幫小貓想三種設計方向, 先不要修改",
            "我想感受日落時窗邊的寂靜",
            "先做氣氛實驗",
            "Explore visual ideas",
        ):
            for existing in (True, False):
                with self.subTest(brief=brief, existing=existing):
                    self.assertEqual(studio.stages(brief, existing=existing), ["Explore"])
                    self.assertEqual(studio.route(brief, existing), "Explore")

    def test_explore_before_explicit_redesign(self):
        brief = "先探索靈感，再重新設計首頁，最後驗證"
        self.assertEqual(studio.stages(brief), ["Explore", "Redesign", "Verify"])

    def test_explore_is_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            edit = dict(path="guide.md", op="create", text="New direction")
            plan = dict(mode="Explore", edits=[edit])
            for apply in (False, True):
                with self.subTest(apply=apply):
                    with self.assertRaisesRegex(ValueError, "read-only"):
                        studio.sync(root, plan, apply=apply)
                    self.assertEqual(list(root.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
