"""Run the bundled Markdown helper and verify the narrative-to-frame handoff."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_modes import SCRIPT, studio


def page(key):
    return dict(id=key, title='自選清單', visual='高對比報價。', layout='標題下方是報價。', interaction='點選展開。')


class NarrativeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / 'design/00-design-narrative.md'

    def invoke(self, plan, *args):
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), 'narrative', str(self.root), *args],
                                input=json.dumps(plan), capture_output=True, text=True, check=True)
        return json.loads(result.stdout)

    def test_standalone_route(self):
        for prompt in ('narrative', '@Design Studio narrative', '@Design Studio + narrative',
                       'Narrative: redesign a booking app', '文字初稿', '設計敘事', 'narrative 首頁，先不要實作', 'narrative 首頁和個股頁'):
            with self.subTest(prompt=prompt):
                info = studio.discover(self.root, prompt)
                self.assertEqual(info['stages'], ['Narrative'])
                self.assertEqual(info['recommendation'], 'Narrative')
                self.assertTrue(info['narrative']['standalone'])
        self.assertEqual(studio.stages('Review the narrative, no edits'), ['Review'])
        self.assertEqual(studio.stages('narrative 只檢查，不要改檔'), ['Review'])
        with self.assertRaisesRegex(ValueError, 'read-only'):
            studio.sync(self.root, {'mode':'Narrative'}, apply=True)
        self.assertFalse(list(self.root.iterdir()))

    def test_concept_precedes_wireframes_and_style_gate(self):
        info = studio.discover(self.root, 'Design a checkout page and wireframe')
        self.assertEqual(info['narrative']['before'], 'wireframe')
        self.assertEqual(info['narrative']['stop_for'], 'concept_confirmation')
        self.assertEqual(info['style_signoff']['stop_for'], 'explicit_user_style_choice')
        text = (SCRIPT.parents[1] / 'SKILL.md').read_text()
        self.assertLess(text.index('**00 Design Narrative.'), text.index('**Wireframe.'))
        self.assertLess(text.index('**Research first.'), text.index('**00 Design Narrative.'))

    def test_only_markdown_then_bind_one_frame_preserving_manual_edits(self):
        plan = dict(pages=[page('P01'), dict(page('P02'), title='明細')])
        preview = self.invoke(plan)
        self.assertFalse(list(self.root.iterdir()))
        self.invoke(plan, '--apply')
        self.assertEqual([x for x in self.root.rglob('*') if x.is_file()], [self.path])
        self.assertFalse(self.invoke(plan, '--apply')['changed'])
        text = self.path.read_text()
        self.assertEqual(text, preview['markdown'])
        for heading in ('### 視覺方向','### 版面構想','### 互動方式','Wireframe · 待製作'):
            self.assertEqual(text.count(heading), 2)
        self.path.write_text(text.replace('自選清單', '我的清單'))
        frame = self.path.parent / 'P02 frame.md'
        frame.write_text('[P02](00-design-narrative.md#p02)')
        links = dict(links={'P02':'design/P02 frame.md'})
        result = self.invoke(links, '--apply')
        self.assertIn('(00-design-narrative.md#p02)', result['backlinks']['P02'])
        after = self.path.read_text()
        self.assertIn('[Wireframe](P02%20frame.md)', after)
        self.assertIn('<a id="p02"></a>', after)
        self.assertIn('我的清單', after)
        self.assertEqual(after.count('待製作'), 1)
        self.assertFalse(self.invoke(links, '--apply')['changed'])
        self.assertEqual(frame.read_text(), '[P02](00-design-narrative.md#p02)')
        with self.assertRaises(ValueError):
            studio.narrative(self.root, plan, True)
        self.assertEqual(self.path.read_text(), after)

    def test_inspect_reuses_existing_path_and_skips_archives(self):
        for name in ('docs/文字初稿.md', 'archive/00-design-narrative.md'):
            path = self.root / name
            path.parent.mkdir()
            path.touch()
        self.assertEqual(studio.discover(self.root,'narrative')['narrative']['path'], 'docs/文字初稿.md')

    def test_validation_before_write(self):
        for plan in (dict(pages=[]), dict(pages=[page('P01')]*2),
                     dict(pages=[page('P01'),dict(page('P02'),interaction='')]),
                     dict(path='../x.md',pages=[page('P01')]),dict(path='x.html',pages=[page('P01')]),
                     dict(pages=[dict(page('P01'),wireframe='missing.png')])):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                studio.narrative(self.root,plan,True)
        self.assertFalse(list(self.root.iterdir()))

    def test_link_validation_and_english(self):
        frame = self.root / 'P01.svg'
        frame.touch()
        studio.narrative(self.root,dict(pages=[page('P01')],language='en'),True)
        saved = self.path.read_text()
        self.assertIn('### Interaction design',saved)
        for links in ({'P01':'P01.svg','P02':'P01.svg'}, {'P01':'../P01.svg'},
                      {'P01':'design/00-design-narrative.md'}):
            with self.assertRaises(ValueError):
                studio.narrative(self.root,dict(links=links), True)
            self.assertEqual(self.path.read_text(), saved)
        studio.narrative(self.root,dict(links={'P01':'P01.svg'}),True)
        self.assertIn('[Wireframe](../P01.svg)',self.path.read_text())
