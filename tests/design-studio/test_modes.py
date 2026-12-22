import importlib.util
from pathlib import Path
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[2] / "plugins/design-studio/skills/design-studio/scripts/studio.py"
spec = importlib.util.spec_from_file_location("design_studio", SCRIPT)
studio = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = studio
spec.loader.exec_module(studio)


class RouteTests(unittest.TestCase):
    def test_briefs(self):
        cases = [
            ("Review", True, "幫我看看結帳流程哪裡容易卡住, 先不要改"),
            ("Review", True, "Review the dashboard layout and flag usability issues. No edits yet."),
            ("Iterate", True, "不要重新設計，只調整字級"),
            ("Iterate", True, "只把搜尋按鈕往右移 8px, 其他都保留"),
            ("Iterate", True, "Increase the spacing between form fields and keep the layout intact."),
            ("Redesign", True, "重新設計整個後台, 重整導覽架構和訂單處理流程"),
            ("Redesign", True, "Reimagine the entire dashboard around a timeline and rebuild the navigation."),
            ("Create", False, "從零開始設計一個給自由工作者用的記帳網站"),
            ("Create", False, "Build a new booking app for independent yoga studios."),
        ]
        for expected, existing, brief in cases:
            with self.subTest(brief=brief):
                self.assertEqual(studio.route(brief, existing), expected)


if __name__ == "__main__":
    unittest.main()
