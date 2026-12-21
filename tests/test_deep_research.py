"""Run a disposable offline example against the source or an installed plugin."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--pdf', action='store_true')
parser.add_argument('--plugin', type=Path, default=Path(__file__).resolve().parents[1] / 'plugins/deep-research')
args = parser.parse_args()
scripts = args.plugin.resolve() / 'skills/deep-research/scripts'
sys.path.insert(0, str(scripts))
from ledger import compile_run
from outline import record
from publish import check


def write(file, data):
    file.write_text(json.dumps(data), encoding='utf8')


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    write(root / 'brief.json', dict(objective='Returns', questions={'A': 'How many?'}))
    record(root)
    record(root, {'from': ['A'], 'set': {'B': 'What rate?'}, 'why': 'Volume doubled', 'source': 'Sample'})
    (root / 'notes').mkdir()
    source = dict(title='Sample', url='#local-input')
    notes = [dict(id=k, qid=k, question=q, why='Compare months', finding=v, limit='Two months',
                  queries=[], sources=[source]) for k, q, v in [('A', 'Count?', '4 to 6'), ('B', 'Rate?', '4% to 3%')]]
    write(root / 'notes/demo.json', notes)
    run = compile_run(root)
    assert len(run['outline']) == 2 and len(run['open']) == 2
    write(root / 'review.json', {k: dict(version=n['version'], reviewer='demo', self_check=True,
          reason='Recomputed', status='accept') for k, n in run['notes'].items()})
    run = compile_run(root, True)
    page = dict(title='Rates fell', sub='Monthly returns', exhibit='Returns (%)',
                intent='comparison', rows=[['Month', '%'], ['Jan', 4], ['Feb', 3]],
                body='4/100 vs 6/200 [1]', evidence=['A', 'B'], focus='Caution', take='Check cohorts.')
    paper = dict(title='Returns', subtitle='Sample', edition='Demo', date='2026', summary='Rates fell [1]',
                 sources=[['Sample', 'Input', '#local-input']], exhibits={'input': '4/100, 6/200'},
                 method='Self-check', snapshot=run['digest'], pages=[page], show_outline=True)
    write(root / 'paper.json', paper)
    check(paper, run)
    assert page['type'] == 'bar'
    print('PASS outline revision, review, chart selection')
    if args.pdf:
        out = root / 'example'
        subprocess.run([sys.executable, '-B', scripts / 'publish.py', root, root / 'paper.json', out], check=True)
        assert list(root.glob('example.*')) == [out.with_suffix('.pdf')]
        assert out.with_suffix('.pdf').read_bytes().startswith(b'%PDF-')
        print('PASS default PDF only')
