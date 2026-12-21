"""Run a disposable offline example against the source or an installed plugin."""
import argparse
import os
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


def rejected(fn, *values):
    try:
        fn(*values)
    except ValueError:
        return
    raise AssertionError('expected invalid graph data to be rejected')


def review(root):
    draft = compile_run(root)
    write(root / 'review.json', {
        key: dict(version=n['version'], reviewer='demo', self_check=True,
                  reason='Checked sample', status='qualify' if key == 'B' else 'accept')
        for key, n in draft['notes'].items()
    })
    return compile_run(root, True)


def graph_example(root):
    import relationships as graph
    from publish import article
    from copy import deepcopy

    write(root / 'brief.json', dict(objective='星河的供應商', questions={'Q': '誰有出貨紀錄？'}))
    (root / 'notes').mkdir()
    claims = []
    for key, origin, dest, state, limit in [
        ('A', '甲公司', '星河', 'confirmed', '本季出貨，未披露合約金額'),
        ('B', '乙公司', '星河', 'reported', '媒體報導，尚無客戶確認'),
        ('C', '甲公司', '海港', 'historical', '去年供貨，未確認續約'),
        ('D', '甲公司', '晨光', 'expired', '舊約到期'),
        ('E', '甲公司', '銀河', 'hypothesis', '尚待驗證'),
        ('F', '甲公司', '遠山', 'conflict', '雙方公告不一致'),
        ('G', '未公開', 'SECRET', 'confirmed', '不可公開'),
    ]:
        url = '#local-' + key
        edge = {'from': origin, 'label': '供貨', 'to': dest, 'state': state,
                'as_of': '2026-06-01', 'source': url}
        claims.append(dict(id=key, qid='Q', question=origin + '與' + dest, kind='relationship',
                           why='查證供應商', finding=limit, limit=limit, queries=[], relation=edge,
                           sources=[dict(title='示範紀錄', url=url)]))
    file = root / 'notes/demo.json'
    rejected(graph.validate, dict(claims[0], kind='hypothesis'))
    write(file, claims)
    old = review(root)
    view = graph.explore(old)
    assert view['junctions']['星河'] == {'甲公司': ['A'], '乙公司': ['B']}
    assert [x['id'] for x in view['leads']] == ['B', 'E', 'F']
    assert graph.changes(old, old) == {}
    for attr, val in [('state', 'certain'), ('source', '#local-G'), ('as_of', '2026-02-30'),
                      ('from', '星河'), ('label', '')]:
        bad = deepcopy(claims)
        bad[0]['relation'][attr] = val
        write(file, bad)
        rejected(compile_run, root)
    write(file, claims)
    ids = list('ABCDEF')
    manuscript = dict(title='供應關係與證據', subtitle='虛構案例', edition='示範', date='2026-06-01',
                      graph=ids, snapshot=old['digest'], summary='甲有出貨紀錄 [1]，乙仍待查證 [2]。',
                      method='僅查核示範材料。', sources=[[k, '示範紀錄 '+k, '#local-'+k] for k in ids],
                      exhibits={n['id']: n['finding'] for n in claims[:-1]},
                      pages=[dict(title='誰供貨給星河？', body='不同公司證據強度有別。[1][2]', evidence=ids)])
    check(manuscript, old)
    html = article(manuscript, old)
    assert 'SECRET' not in html and '限定採用' in html and 'data-state="reported"' in html
    assert html.count('data-to="') == 6 and 'href="#s6"' in html
    assert 'id="relations"' not in article(dict(manuscript, graph=[]), old)
    for invalid in [['G'], ['A', 'A'], 'ABC', ['Z']]:
        rejected(check, dict(manuscript, graph=invalid), old)
    rejected(check, dict(manuscript, sources=manuscript['sources'][:-1]), old)
    unsafe = deepcopy(old)
    unsafe['notes']['A']['relation']['label'] = '<script>bad()</script>'
    assert '&lt;script&gt;' in graph.render(manuscript, unsafe)
    for state in ('pending', 'recheck', 'exclude'):
        unsafe['notes']['A']['status'] = state
        rejected(check, manuscript, unsafe)
    write(root / 'paper.json', manuscript)
    if args.pdf:
        out = root / 'graph'
        subprocess.run([sys.executable, '-B', scripts / 'publish.py', root, root / 'paper.json',
                        out, '--formats', 'pdf', 'html'], check=True)
        assert out.with_suffix('.pdf').read_bytes().startswith(b'%PDF-')
        assert out.with_suffix('.html').read_text() == html
        runtime = Path(os.environ.get('DR_RUNTIME', Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies'))
        subprocess.run([runtime / 'node/bin/node', Path(__file__).with_name('relationships.cjs'),
                        out.with_suffix('.html')], check=True, timeout=60,
                       env=dict(os.environ, NODE_PATH=str(runtime / 'node/node_modules')))
        print('PASS graph PDF and HTML')
    claims[1]['relation']['state'] = 'conflict'
    claims[1]['limit'] = '新增反證'
    claims[2]['finding'] = '修訂說明'
    write(file, claims[:-1])
    rejected(compile_run, root, True)
    newer = review(root)
    rejected(check, manuscript, newer)
    diff = graph.changes(old, newer)
    assert diff['B']['before']['state'] == 'reported' and diff['B']['after']['state'] == 'conflict'
    assert diff['C']['change'] == 'evidence_revised'
    assert diff['G']['change'] == 'no_longer_reviewed'
    assert graph.changes(newer, old)['G']['change'] == 'added'
    before = root / 'versions' / (old['digest'] + '.json')
    result = subprocess.check_output([sys.executable, '-B', scripts / 'relationships.py',
                                      before, root / 'current.json'])
    assert json.loads(result) == diff
    print('PASS relationship evidence, selection, escaping, junctions, review and snapshot diff')


with tempfile.TemporaryDirectory() as tmp:
    graph_example(Path(tmp))
