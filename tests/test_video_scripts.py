"""Exercise the shipped checker through its public command line."""
from pathlib import Path
import json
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

    def test_sound_first_keeps_source_checks(self):
        cue = SHOT.replace("畫面", "聲音")
        self.run_check(cue, code=1)
        self.run_check(cue, "--timing-only")
        self.run_check(cue + "- 來源：事實 F9", "--timing-only", facts="", code=1)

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



class Production(unittest.TestCase):
    def compile_plan(self, path, *args, code=0):
        result = subprocess.run([sys.executable, "-B", CHECK.with_name("build_timeline.py"),
                                 path, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stderr if code else json.loads(result.stdout)

    def test_timing_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sound.md"
            path.write_text(SHOT.replace("畫面", "聲音"), encoding="utf-8")
            self.compile_plan(path, code=2)
            plan = self.compile_plan(path, "--timing-only")
            self.assertEqual(plan["durationInFrames"], 60)
            self.assertEqual(plan["shots"][0]["notes"], {"聲音": "雨滴落在窗框上"})
            self.compile_plan(path, "--timing-only", "--seconds", "3", code=2)
            path.write_text(SHOT + SHOT, encoding="utf-8")
            self.compile_plan(path, "--timing-only", code=2)

    def test_two_modes(self):
        examples = CHECK.parents[1] / "examples"
        for mode, cuts in (("educational", [0, 70, 123, 238]),
                           ("cinematic", [0, 48, 120, 192, 288])):
            plan = self.compile_plan(examples / f"wafer-{mode}.md", "--seconds", "15")
            self.assertEqual(plan["durationInFrames"], 360)
            shots = plan["shots"]
            self.assertEqual([shot["from"] for shot in shots], cuts)
            self.assertEqual(sum(s["durationInFrames"] for s in shots), 360)
            self.assertTrue(all("畫面" in s["notes"] for s in shots))
            self.assertTrue(all(("旁白" in s["notes"]) == (mode == "educational")
                                for s in shots))

    def test_round_boundaries_and_reject_bad_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "shots.md"
            path.write_text("".join(SHOT.replace("2.5", "0.1").replace("01", str(i))
                                    for i in range(10)), encoding="utf-8")
            plan = self.compile_plan(path, "--seconds", "1")
            self.assertEqual(sum(s["durationInFrames"] for s in plan["shots"]), 24)
            self.compile_plan(path, "--seconds", "2", code=2)
            self.compile_plan(path, "--fps", "0", code=2)
            self.compile_plan(path, "--video", path.with_suffix(".mp4"), code=2)
            path.write_text(SHOT.replace("2.5", "0.001"), encoding="utf-8")
            self.compile_plan(path, code=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
