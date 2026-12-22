import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from test_modes import SCRIPT, studio


class Decisions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.history = self.root/'design'/'REVIEW.md'
        self.record = dict(id='lesson-01', date='2026-12-22', problem='跳回第一題',
                           change='同堂續答', reason='避免中斷', scope='school.js',
                           status='passed', result='接續第 4 題', evidence='trial.cjs @ 390px')
        self.plan = dict(mode='Iterate', history='design/REVIEW.md', decisions=[self.record])

    def test_batch_and_dry_run(self):
        self.history.parent.mkdir()
        self.history.write_text('# 原始紀錄\n')
        self.plan['edits']=[dict(path='guide.md', op='create', text='同堂續答')]
        self.plan['decisions'].append(dict(self.record,id='cards-01',problem='提前看到答案',
            change='限定已答範圍',reason='保留回憶機會',scope='cards.js',
            status='unverified',result='待測',blocker='缺手機'))
        for apply in [False,True]:
            cmd=[sys.executable,'-B',str(SCRIPT),'sync',str(self.root)]
            out=subprocess.check_output(cmd+(['--apply'] if apply else []),
                                        input=json.dumps(self.plan),text=True)
            self.assertEqual(json.loads(out)['decisions'],['lesson-01','cards-01'])
            self.assertEqual((self.root/'guide.md').exists(),apply)
            self.assertEqual('lesson-01' in self.history.read_text(),apply)
        text=self.history.read_text()
        for term in ['# 原始紀錄', '未驗證', '缺手機', 'trial.cjs', '避免中斷','cards.js']:
            self.assertIn(term,text)
        self.assertEqual(text.count('### '),2)
        self.assertFalse(studio.sync(self.root,self.plan,True)['paths'])

    def test_invalid_before_write(self):
        self.plan['edits']=[dict(path='guide.md',op='create',text='No')]
        for key in self.record:
            invalid = dict(self.record)
            del invalid[key]
            with self.assertRaises(ValueError,msg=key):
                studio.sync(self.root,dict(self.plan,decisions=[invalid]),True)
        for change in [dict(history='../outside.md'),dict(mode='Review'),dict(mode='Verify'),
                       dict(decisions=[]),dict(decisions=[self.record]*2),
                       dict(decisions=[dict(self.record,status='unverified')])]:
            with self.assertRaises(ValueError):
                studio.sync(self.root,dict(self.plan,**change),True)
        self.assertEqual(list(self.root.iterdir()),[])

    def test_conflict_and_new_revision(self):
        studio.sync(self.root,self.plan,True)
        self.record.update(status='failed',result='重測未通過')
        with self.assertRaises(ValueError):
            studio.sync(self.root,self.plan,True)
        self.record.update(id='lesson-01-r2')
        studio.sync(self.root,self.plan,True)
        self.assertIn('未通過', self.history.read_text())
        self.assertIn('接續第 4 題', self.history.read_text())
        self.assertIn('history',studio.discover(self.root,'審查')['candidates'][0]['roles'])
