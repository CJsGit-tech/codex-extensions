"""Exercise the shipped checker through its public command line."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = (Path(__file__).resolve().parents[1] /
         "plugins/video-scripts/skills/video-scripts/scripts/check_storyboard.py")
SHOT = "### 分鏡 01｜雨｜2.5 秒\n- 畫面：雨滴落在窗框上\n"


class Storyboard(unittest.TestCase):
    def run_check(self, text, *args, facts=None, code=0):
        with tempfile.TemporaryDirectory() as tmp:
            board = Path(tmp) / "分鏡.md"
            board.write_text(text, encoding="utf-8")
            if facts is not None:
                table = board.with_name("事實表.md")
                table.write_text(facts, encoding="utf-8")
                args = (*args, "--facts", table)
            result = subprocess.run([sys.executable, CHECK, board, *args],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, code, result.stdout + result.stderr)
            return result.stdout + result.stderr

    def test_flexible_shots(self):
        out = self.run_check(SHOT + "- 旁白：這一段話很長很長要在非常短的時間內說完\n"
                             + SHOT.replace("01", "02"), "--seconds", "5")
        self.assertIn("語速", out)
        self.assertIn("2 鏡", out)

    def test_signal_example(self):
        shot = CHECK.parents[1] / "examples/signal.md"
        self.assertIn("3 鏡", self.run_check(shot.read_text(encoding="utf-8"), "--seconds", "15"))

    def test_structure(self):
        for text in ("", SHOT + SHOT, SHOT.replace("2.5", "0"),
                     SHOT.replace("2.5", "八"), SHOT.split("-")[0]):
            with self.subTest(text=text):
                self.assertIn("錯誤", self.run_check(text, code=1))

    def test_duration(self):
        self.run_check(SHOT, "--seconds", "abc", code=2)
        self.run_check(SHOT.replace("2.5", "9"), "--seconds", "10")
        self.assertIn("總長", self.run_check(SHOT, "--seconds", "10", code=1))

    def test_sources(self):
        facts = "| F3 | 示例 |\n| L2 | 聲明 |"
        self.run_check(SHOT + "- 來源：事實F3、公司說法 L2、舉例\n", facts=facts)
        self.run_check(SHOT + "- 來源：虛構", facts="")
        for source in ("", "事實F4", "事實", "舉例、公司說法", "L2", "事實F3、L9"):
            with self.subTest(source=source):
                self.assertIn("錯誤", self.run_check(SHOT + "- 來源：" + source,
                                                   facts=facts, code=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
