import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from test_modes import SCRIPT, studio


class StudioTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.guide = self.root/'guide.md'
        self.guide.write_text('Before\nGap 8\nAfter\n')
        self.change = dict(path='guide.md',op='replace',old='Gap 8',text='Gap 12')
        self.history = dict(path='history.md',op='create',text='Changed gap')

    def invoke(self,*args,data=None):
        return subprocess.run([sys.executable,'-B',str(SCRIPT),args[0],str(self.root),*args[1:]],
                              input=json.dumps(data),capture_output=True,text=True)

    def test_inspect_existing(self):
        for file in ['history/v1/flow.html','docs/教室設計手冊.html','ui/theme.tokens.json','src/Panel.tsx','node_modules/x.md']:
            path = self.root/file
            path.parent.mkdir(exist_ok=True,parents=True)
            path.touch()
        data = json.loads(self.invoke('inspect','--brief','只調整間距').stdout)
        entries = {x['path']:x for x in data['candidates']}
        self.assertEqual(data['recommendation'],'Iterate')
        self.assertTrue(entries['history/v1/flow.html']['archived'])
        self.assertIn('system',entries['docs/教室設計手冊.html']['roles'])
        self.assertIn('tokens',entries['ui/theme.tokens.json']['roles'])
        self.assertIn('src/Panel.tsx',data['ui_examples'])
        self.assertNotIn('node_modules/x.md',entries)

    def test_review_read_only(self):
        self.assertEqual(self.invoke('inspect','--brief','Review only').returncode,0)
        result = self.invoke('sync','--apply',data=dict(mode='Review',edits=[self.change]))
        self.assertNotEqual(result.returncode,0)
        self.assertIn('read-only',result.stderr)
        self.assertEqual(list(self.root.iterdir()),[self.guide])
        self.assertIn('Gap 8',self.guide.read_text())

    def test_dry_run_apply_revise(self):
        plan = dict(mode='Iterate',edits=[self.change,self.history])
        result = self.invoke('sync',data=plan)
        self.assertFalse(json.loads(result.stdout)['applied'])
        self.assertFalse((self.root/'history.md').exists())
        self.assertIn('Gap 8',self.guide.read_text())
        self.assertEqual(self.invoke('sync','--apply',data=plan).returncode,0)
        self.assertEqual(self.guide.read_text(),'Before\nGap 12\nAfter\n')
        edit = dict(path='history.md',op='append',text='Second revision')
        plan = dict(mode='Redesign',edits=[edit,dict(self.change,old='Gap 12',text='Gap 16')])
        studio.sync(self.root,plan,True)
        self.assertIn('Gap 16',self.guide.read_text())
        self.assertFalse(studio.sync(self.root,dict(mode='Redesign',edits=[edit]),True)['paths'])
        self.assertEqual((self.root/'history.md').read_text(),'Changed gap\n\nSecond revision\n')

    def test_conflict_before_write(self):
        for invalid in [dict(self.change,old='Missing'),dict(self.change,old='e'),
                        dict(self.history,path='guide.md'),dict(self.history,path='tokens.json')]:
            with self.assertRaises(ValueError):
                studio.sync(self.root,dict(mode='Create',edits=[self.history,invalid]),True)
            self.assertFalse((self.root/'history.md').exists())

    def test_path_limits(self):
        (self.root/'alias').symlink_to(self.root,target_is_directory=True)
        for path in ['../outside.md','alias/file.md','script.py','.git/config.md','/tmp/out.md']:
            with self.assertRaises(ValueError):
                studio.sync(self.root,dict(mode='Iterate',edits=[dict(self.history,path=path)]),True)

    def test_creative_scope(self):
        for brief,expected in [('不要改配色, 重新規劃整個學習流程','Redesign'),
                ('重新設計這個圖標','Iterate'),('Redesign: keep color','Redesign'),
                ('Create: student portal','Create'),('Iterate: adjust preview','Iterate'),
                ('先不要改，重新設計要怎麼做？','Review'),('調整 preview 的字級','Iterate')]:
            self.assertEqual(studio.route(brief,True),expected,brief)

    def test_empty_project(self):
        bare = self.root/'new'
        bare.mkdir()
        self.assertEqual(studio.discover(bare,'做一個日文教室')['recommendation'],'Create')
        studio.sync(bare,dict(mode='Create',edits=[dict(self.history,path='design/README.md')]),True)
        self.assertEqual((bare/'design/README.md').read_text(),'Changed gap')
