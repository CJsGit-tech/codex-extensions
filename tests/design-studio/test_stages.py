import unittest

from test_modes import studio


class StageTests(unittest.TestCase):
    def test_isolated_design_studio_trial(self):
        brief = (
            "在示範教室自動選擇模式，"
            "優化設計，做完再檢查文件是否同步。使用隔離副本。"
        )
        self.assertEqual(studio.stages(brief), ["Iterate", "Verify"])

    def test_explicit_review_before_changes(self):
        for brief in (
            "先審查結帳頁，再優化表單間距，最後檢查設計文件是否同步更新。",
            "Review the checkout page, then optimize field spacing and verify the design docs are in sync.",
        ):
            with self.subTest(brief=brief):
                self.assertEqual(studio.stages(brief), ["Review", "Iterate", "Verify"])

    def test_review_does_not_authorize_changes(self):
        for brief in (
            "幫我看看結帳流程哪裡可以優化，先不要改。",
            "請審查這份重新設計提案，只提供建議。",
            "Review the redesign proposal and suggest improvements. No edits yet.",
            "Review the dashboard for opportunities to optimize the layout.",
        ):
            with self.subTest(brief=brief):
                self.assertEqual(studio.stages(brief), ["Review"])

    def test_document_sync_check_is_read_only(self):
        for brief in (
            "只檢查設計文檔有沒有同步更新，不要修改任何檔案。",
            "Verify the design docs are in sync. Do not update them.",
        ):
            with self.subTest(brief=brief):
                self.assertEqual(studio.stages(brief), ["Verify"])

    def test_multiple_actions_and_stops(self):
        for brief, expected in [
            ('先優化，再審查，最後驗證', ['Iterate','Review','Verify']),
            ('先審查再改善字距並驗證', ['Review','Iterate','Verify']),
            ('先驗證，再修正，再驗證', ['Verify','Iterate','Verify']),
            ('先審查，等我確認後再修改', ['Review']),
            ('Review: suggest how to improve the design and adjust the typography', ['Review']),
            ('Review navigation. Improve the labels. Validate the result.', ['Review','Iterate','Verify']),
        ]:
            self.assertEqual(studio.stages(brief),expected,brief)

    def test_preserve_primary_mode_before_verification(self):
        cases = [
            ("不要重新設計，只調整字級，做完再驗證。", True, "Iterate"),
            ("重新設計整個後台，完成後檢查設計文件是否同步。", True, "Redesign"),
            ("Build a new booking app, then verify the design docs are in sync.", False, "Create"),
        ]
        for brief, existing, mode in cases:
            with self.subTest(brief=brief):
                self.assertEqual(studio.stages(brief, existing=existing), [mode, "Verify"])


if __name__ == "__main__":
    unittest.main()
