import re
import unittest
from test_modes import SCRIPT


class VisualizationTests(unittest.TestCase):
    def test_guide_is_reachable(self):
        skill = SCRIPT.parents[1]
        for name in ("SKILL.md", "REVIEW.md"):
            self.assertIn("](VISUALIZATION.md", (skill / name).read_text())
        self.assertIn("## Verify the answer", (skill / "VISUALIZATION.md").read_text())

    def test_store_example_distinguishes_three_questions(self):
        text = (SCRIPT.parents[1] / "VISUALIZATION.md").read_text()
        rows = {key: tuple(map(int, values)) for key, *values in re.findall(
            r"^\| ([A-D]|Total) \| (\d+) \| (\d+) \| ([+-]\d+) \|$", text, re.M)}
        total = rows.pop("Total")
        self.assertEqual(total, tuple(map(sum, zip(*rows.values()))))
        for before, after, delta in rows.values():
            self.assertEqual(after - before, delta)
        self.assertEqual(sorted(rows, key=lambda k: -rows[k][1]), list("ABCD"))
        self.assertEqual(max(rows, key=lambda k: rows[k][2]), "B")
        rates = {k: round(100 * d / a, 2) for k, (a, _, d) in rows.items()}
        self.assertEqual(rates, {"A": 10, "B": 40, "C": -33.33, "D": 100})
        self.assertIn("200 + 10 + 20 − 15 + 5 = 220", text)
