import tempfile
import unittest
from pathlib import Path
from test_modes import studio, SCRIPT


class SignoffTests(unittest.TestCase):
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
