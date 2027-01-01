"""Guard instruction routing and coverage. See behavior-cases.md for live evaluations."""
import unittest

from test_modes import SCRIPT


def read(name):
    return (SCRIPT.parents[1] / (name + ".md")).read_text(encoding="utf-8")


class BehaviorTests(unittest.TestCase):
    def test_default_path_before_signoff(self):
        core = read("SKILL")
        self.assertLessEqual(len(core.split()), 400)
        default = core.split("## Mandatory style sign-off")[0]
        for cue in ("even when unasked", "](INTERACTION.md)", "](MOTION.md)",
                    "reversibility", "recovery", "instant change"):
            with self.subTest(cue=cue):
                self.assertIn(cue, default)

    def test_distinct_risk_and_failure_paths(self):
        guide = read("INTERACTION")
        for cue in ("Undo", "modal", "safe exit", "duplicate submissions",
                    "unknown outcome", "retry"):
            with self.subTest(cue=cue):
                self.assertIn(cue, guide)

    def test_motion_and_verification(self):
        for doc, cues in {
            "MOTION": ("interrupt", "reduced motion", "duration", "easing"),
            "REVIEW": ("twice quickly", "reduced motion", "still image"),
            "DELIVERABLES": ("static previews", "untested motion"),
            "VISUALIZATION": ("matching identities", "intermediate observations"),
        }.items():
            for cue in cues:
                with self.subTest(doc=doc, cue=cue):
                    self.assertIn(cue, read(doc))

    def test_context_guides_are_reachable_and_self_contained(self):
        core = read("SKILL")
        for doc, section, examples in (
            ("CREATIVE", "Visual judgment", ("industry", "Keep what fits the brief",
                                             "weight and width", "tracking", "Chinese")),
            ("INTERACTION", "Words in context", ("Restore draft", "Clear filters", "Retry upload")),
            ("DATA-NAVIGATION", "", ("On return", "zero results", "hidden results")),
        ):
            with self.subTest(doc=doc):
                guide = read(doc)
                anchor = "#" + section.lower().replace(" ", "-") if section else ""
                self.assertIn(f"]({doc}.md{anchor})", core)
                if section:
                    guide = guide.split("## " + section, 1)[1]
                for example in examples:
                    self.assertIn(example, guide)
                self.assertNotIn("frontend-design/", guide)
