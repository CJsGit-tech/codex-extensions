"""Local Design Studio discovery and scoped document updates. Python 3.9+."""
import argparse
import json
import os
import re
import stat
import sys
import tempfile
from datetime import date
from html import escape
from pathlib import Path

SKIP = {'.git', '.venv', 'node_modules', 'dist', 'build', 'vendor', 'coverage',
        'Pods', 'DerivedData', '__pycache__', 'target', 'out'}
DOCS = {'.md', '.mdx', '.rst', '.txt', '.html', '.htm', '.adoc'}
UI = {'.jsx', '.tsx', '.vue', '.svelte', '.css', '.scss', '.swift', '.dart',
      '.html', '.htm', '.astro', '.xib', '.storyboard', '.less', '.sass'}
ROLES = {
    'system': r'design[-_ ]?system|style[-_ ]?guide|brand|components?|storybook|\.stories\.|設計系統|設計規範|樣式|元件|設計手冊',
    'tokens': r'tokens?|theme|palette|色票|色彩',
    'flow': r'flow|journey|流程|旅程',
    'storyboard': r'story[-_ ]?board|interaction|分鏡|互動',
    'direction': r'direction|concept|方向|提案',
    'research': r'research|references?|研究|參考',
    'history': r'change[-_ ]?log|history|decisions?|決策|變更|沿革',
    'review': r'audit|review|評估|審查',
}


# Only product changes may use the documentation writer.
EDITS = ('Create', 'Iterate', 'Redesign')
READ_ONLY = re.compile(
    r'先不要改|不要更新|先不動|請勿(?:修改|更動|寫入)|不做任何修改|只需(?:檢查|審查)|只要建議|不要改(?:$|[，。 ,])|不要(?:動|修改|改動|改程式|改代碼|改檔|寫入)|只給意見|只提供建議|只提出|僅供審查|不要實作|別修改|先不修改|先不改|不動程式|先別改|'
    r'只(?:做|要|想)?(?:看|審|檢|分析|評估|給建議|提建議|規劃)|不改程式|唯讀|只讀|'
    r'等(?:我|我的).*?(?:確認|批准|同意)|read.only|no (?:edits|changes|writes)|'
    r"(?:do not|don.t) (?:change|edit|modify|update|implement|write|touch|make changes)|"
    r'without (?:editing|changing|modifying)|only (?:check|verify|suggest)|no modifications|review only|only review|wait for (?:my )?approval')
REVIEW = re.compile(
    r'\b(?:audit|critique|review|inspect|evaluate|assess|check)\b|健檢|審查|評估|檢視|檢查|'
    r'哪裡可以優化|建議如何|找出問題|給.*建議|哪裡.*問題|盤點|診斷|審視|看看.*問題')
VERIFY = re.compile(r'驗證|驗收|測試|核對|回歸|複查|\b(?:verify|verification|validate|test|retest)\b')
CREATE = re.compile(r'從零|全新(?:產品|專案|網站)|新建專案|from scratch|greenfield|new (?:[\w-]+ ){0,4}(?:app|product|website|site|page)|\bcreate\b')
EXPLORE = re.compile(
    r'靈感|發想|腦力激盪|探索|構想|概念草圖|我想感受|(?:試試|試做|研究|尋找|看看|想).*?(?:風格|氛圍|方向|可能性|點子)|'
    r'(?:光影|氣氛|氛圍|視覺|動態|美術|材質|創意|風格|互動)(?:研究|實驗|探索|試驗)|'
    r'(?:三|3)(?:個|種|套).*方向|情緒板|氛圍板|\b(?:explore|brainstorm|ideate|inspiration|mood[ -]?boards?|ideas?|style studies|art direction studies)\b')
SMALL = re.compile(r'(?:redesign|重新設計|重做)\s*(?:the |this |這個|這顆|這組)?(?:icon|button|logo|圖標|圖示|按鈕)')
REDESIGN = re.compile(
    r'redesign|reimagine|rethink|overhaul|rebuild|rework.*(?:entire|whole)|重新(?:思考|設計|規劃|定義|打造|構思)|'
    r'重做|重設計|重構|重塑|重想|改版|大改|翻新|全新.*風格|換成.*風格|重新安排.*流程|'
    r'整個.*(?:流程|架構)|改成.*氛圍')
ITERATE = re.compile(
    r'優化|改善|調整|修正|修復|修改|更新|迭代|實作|改進|美化|直接改|幫我改|換掉|改成|改為|'
    r'^(?:改|修)|\b(?:iterate|improve|refine|fix|implement|update|optimi[sz]e|adjust|polish|tweak|change)\b')
BOUNDARY = re.compile(
    r'\.(?=\s)|[,，。；;、！!？?\n→]|->|(?:做完|完成|接著|接着|然後|之后|之後|最後|接下來|並且|順便|接續)|'
    r'(?:並|再|且|和|後|及)(?=探索|幫我|直接|優化|檢|重|審|修|改|驗|測|調整|核對|更新|實作|評估|迭代)|'
    r'\b(?:and|then|next|finally|afterwards)\b')


def stages(brief, existing=True):
    """Ordered suggestions, never permission to edit. Ignore context-only fragments."""
    b = brief.casefold().strip()
    b = re.sub(r'(?:先)?不要(?:修改|改動|改|動)(?:原本的?|既有的?)?(?:色調|配色|顏色|字型|品牌|資料庫|資料|功能|導覽)', '', b)
    b = re.sub(r'(?:不要|不用|無需|不需|do not |don.t |no )(?:重新設計|大改|改版|redesign)', '', b)
    read_only = READ_ONLY.search(b) or re.match(r'^(?:mode\s*[:：]\s*)?review\s*[:：]', b)
    b = re.sub(r'(?:不要|不用|無需|do not |don.t )(?:修改|更新|實作|驗證|測試|update|verify|test|implement)', '', b)
    steps = []
    for clause in BOUNDARY.split(b):
        clause = clause.strip(' .')
        if not clause:
            continue
        explicit = re.match(r'^(?:mode\s*[:：]\s*)?(explore|create|review|iterate|redesign|verify)(?:\s*[:：]|$)', clause)
        if explicit:
            step = explicit[1].title()
        elif VERIFY.search(clause):
            step = 'Verify'
        elif REVIEW.search(clause):
            checking_result = re.search(r'是否|有沒有|能否|同步|結果|正確|通過|\b(?:if|whether|that|sync)\b', clause)
            step = 'Verify' if checking_result else 'Review'
        elif EXPLORE.search(clause) and not re.search(r'^(?:請|幫我|please )?(?:實作|建置|更新|調整|新增|重新設計|重做|build |implement |redesign |update )', clause):
            step = 'Explore'
        elif CREATE.search(clause):
            step = 'Create'
        elif existing and SMALL.search(clause):
            step = 'Iterate'
        elif REDESIGN.search(clause):
            step = 'Redesign'
        elif ITERATE.search(clause):
            step = 'Iterate' if existing or 'Create' in steps else 'Create'
        else:
            continue
        if not steps or steps[-1] != step:
            steps.append(step)
    if read_only:
        return [step for step in steps if step not in EDITS] or ['Review']
    return steps or ['Iterate' if existing else 'Create']


def route(brief, existing):
    """Prefer the first product change, then an exploratory brief."""
    steps = stages(brief, existing)
    return next((s for s in steps if s in EDITS), 'Explore' if steps[0] == 'Explore' else 'Review')


DECISION_HEADER = re.compile(r'^### \d{4}-\d{2}-\d{2} · (?:Create|Redesign|Iterate) · ([A-Za-z0-9._-]+)$', re.M)


def discover(root, brief):
    docs, code, assets, warnings = [], [], [], []
    def unavailable(error):
        warnings.append(str(error))
    for folder, dirs, files in os.walk(root, onerror=unavailable):
        here = Path(folder)
        dirs[:] = sorted(d for d in dirs if d not in SKIP and
                         (not d.startswith('.') or d == '.storybook') and not (here/d).is_symlink())
        for name in sorted(files):
            path = here/name
            if name.startswith('.') or path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            ext = path.suffix.lower()
            old = bool(re.search(r'(^|/)(history|archive[s]?|backup|歷史|封存)(/|$)', rel, re.I))
            roles = [key for key, pat in ROLES.items() if re.search(pat, name, re.I)]
            # A project may keep its decision trail in an existing review or guide.
            if ext == '.md' and 'history' not in roles:
                try:
                    with path.open('rb') as source:
                        if any(DECISION_HEADER.match(line.decode('utf-8', 'replace').rstrip()) for line in source):
                            roles.append('history')
                except OSError as error:
                    unavailable(error)
            if ext in DOCS or (ext in {'.json','.yaml','.yml','.css','.scss','.ts','.js','.tsx','.jsx'} and roles):
                docs.append(dict(path=rel, roles=roles, archived=old))
            if not old and (ext in UI or name in ('App.js','main.js','index.js')):
                code.append(rel)
            if not old and ext in {'.svg','.fig','.sketch','.pdf','.png','.webp','.docx','.pptx'}:
                assets.append(rel)
    existing = bool(code or docs or assets)
    # A brief alone cannot establish user approval. Do not infer it from keywords.
    return dict(style_signoff=dict(scope="package_or_new_visual_direction",
                before_approval=["01"], stop_for="explicit_user_style_choice",
                after_approval_if_requested=["02", "03", "04"]),
                root=str(root), recommendation=route(brief, existing), stages=stages(brief, existing),
                candidates=docs, ui_count=len(code), ui_examples=code[:35],
                asset_count=len(assets), asset_examples=assets[:35], warnings=warnings)


def destination(root, rel):
    path = Path(rel)
    if path.is_absolute() or '..' in path.parts or not path.parts or any(
            part.startswith('.') or part in SKIP for part in path.parts):
        raise ValueError('Unsafe document path: '+rel)
    if path.suffix.lower() not in DOCS | {'.json'}:
        raise ValueError('Use the native editor for this format: '+rel)
    target = root
    for part in path.parts:
        target /= part
        if target.is_symlink():
            raise ValueError('Symlink in document path: '+rel)
    if target.exists() and not target.is_file():
        raise ValueError('Not a document: '+rel)
    return target


def field(row, key):
    value = row.get(key) if isinstance(row, dict) else None
    if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1:
        raise ValueError('Expected nonempty single-line '+key)
    return value.strip()


def decision_block(item, mode):
    """Render one durable, human-readable entry. No inferred test results."""
    key = field(item, 'id')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}', key):
        raise ValueError('Invalid decision ID')
    day = date.fromisoformat(field(item, 'date')).isoformat()
    status = field(item, 'status')
    labels = {'passed':'通過', 'failed':'未通過', 'unverified':'未驗證'}
    if status not in labels:
        raise ValueError('Use passed, failed or unverified')
    lines = [f'### {day} · {mode} · {key}', '']
    for title, name in [('問題','problem'), ('修改','change'), ('原因','reason'), ('影響範圍','scope')]:
        lines.append(f'- **{title}**　{escape(field(item, name), quote=False)}')
    detail = escape(field(item, 'result'), quote=False)
    evidence = escape(field(item, 'evidence' if status != 'unverified' else 'blocker'), quote=False)
    lines += [f'- **驗證**　{labels[status]} · {detail}',
              ('- **依據**　' if status != 'unverified' else '- **待驗原因**　') + evidence]
    return key, '\n'.join(lines)


def add_decisions(root, plan, changes):
    entries = plan['decisions']
    if not isinstance(entries, list) or not entries:
        raise ValueError('Supply one decision per design change')
    log = destination(root, field(plan, 'history'))
    if log.suffix.lower() != '.md':
        raise ValueError('Choose a Markdown history or use the native editor')
    if log in changes:
        raise ValueError('Keep decision history separate from document edits')
    original = log.read_bytes() if log.exists() else None
    text = original.decode('utf-8') if original is not None else '# 設計決策\n'
    seen = set()
    for entry in entries:
        key, block = decision_block(entry, plan['mode'])
        if key in seen:
            raise ValueError('Duplicate decision ID: '+key)
        seen.add(key)
        if key in DECISION_HEADER.findall(text):
            if '\n'+block+'\n' in '\n'+text+'\n':
                continue
            raise ValueError('Decision ID already used. Append a new revision: '+key)
        text = text.rstrip('\r\n') + '\n\n' + block + '\n'
    if text.encode('utf-8') != original:
        changes[log] = (original, text)


def sync(root, plan, apply=False):
    """Apply explicit text edits only. Validate every target before writing any."""
    if plan['mode'] not in EDITS:
        raise ValueError('Explore, Review and Verify are read-only for product sync')
    tracked = 'decisions' in plan or 'history' in plan
    if tracked and not ('decisions' in plan and 'history' in plan):
        raise ValueError('Missing history or decisions')
    if not plan.get('edits') and not tracked:
        raise ValueError('Missing document edits')
    changes = {}
    for edit in plan.get('edits', []):
        path = destination(root, edit['path'])
        if path in changes:
            raise ValueError('Use one edit per document')
        original = path.read_bytes() if path.exists() else None
        text = original.decode('utf-8') if original is not None else ''
        value = edit['text']
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Empty update')
        op = edit['op']
        if op == 'create':
            if original is not None and text != value:
                raise ValueError('Document already exists: '+str(path))
            updated = value
        elif op == 'append' and original is not None and path.suffix.lower() in {'.md','.mdx','.txt','.rst','.adoc'}:
            updated = text if value.strip() in text else text.rstrip('\r\n')+'\n\n'+value.strip()+'\n'
        elif op == 'replace' and original is not None:
            old = edit['old']
            if not old or text.count(old) != 1:
                raise ValueError('Anchor missing or ambiguous: '+str(path))
            updated = text.replace(old, value, 1)
        else:
            raise ValueError('Unsupported operation or missing document')
        if path.suffix.lower() == '.json':
            json.loads(updated)
        if original != updated.encode('utf-8'):
            changes[path] = (original,updated)
    if tracked:
        add_decisions(root, plan, changes)
    if apply:
        for path,(original,updated) in changes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
                temp = Path(tmp.name)
            try:
                temp.write_bytes(updated.encode('utf-8'))
                destination(root, str(path.relative_to(root)))
                if original is None:
                    os.link(temp, path)
                else:
                    if path.read_bytes() != original:
                        raise ValueError('Document changed during sync')
                    temp.chmod(stat.S_IMODE(path.stat().st_mode))
                    os.replace(temp, path)
            finally:
                temp.unlink(missing_ok=True)
    return {'applied':apply, 'decisions':[entry['id'] for entry in plan.get('decisions', [])], 'paths':[str(p.relative_to(root)) for p in changes]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest='command', required=True)
    scan = sub.add_parser('inspect')
    scan.add_argument('root', type=Path)
    scan.add_argument('--brief',required=True)
    write = sub.add_parser('sync')
    write.add_argument('root', type=Path)
    write.add_argument('--apply',action='store_true')
    opts = cli.parse_args()
    root = opts.root.resolve(strict=True)
    if not root.is_dir():
        cli.error('Expected a project directory')
    try:
        data = discover(root, opts.brief) if opts.command=='inspect' else sync(root,json.load(sys.stdin),opts.apply)
    except (ValueError, KeyError, OSError, TypeError) as error:
        cli.error(str(error))
    print(json.dumps(data,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
