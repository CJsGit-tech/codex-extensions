"""Offline question map. Only project the notes cited in this manuscript."""
from html import escape


KINDS = {"fact": "事實", "observation": "觀察", "estimate": "估算",
         "relationship": "關係", "hypothesis": "假設", "conflict": "矛盾",
         "question": "待解問題"}


def trail(run):
    from ledger import public
    entries=run['outline']
    qs=dict(entries[0]['initial']['questions'])
    def item(key,value):
        return f'<li><b>{escape(key)}</b>　{escape(value)}</li>'
    parts=['<div class="trail"><h3>研究大綱與修訂</h3>',
           f'<b>第 1 版 · 起始 {len(qs)} 題</b><ul>',
           *(item(k,v) for k,v in qs.items()),'</ul>']
    for e in entries[1:]:
        changes=[]
        for k,v in e.get('set',{}).items():
            if k not in qs or qs[k]!=v:
                changes.append(item(('調整 ' if k in qs else '新增 ')+k,v))
                qs[k]=v
        for field,label in [('pause','擱置 '),('resume','恢復 ')]:
            changes.extend(item(label+k,qs[k]) for k in e.get(field,[]))
        origin=' · 源自 '+escape('、'.join(e['from'])) if e.get('from') else ''
        src=escape(e['source'])
        trigger=f'<a href="{src}" rel="noreferrer">查看依據</a>' if public(e['source']) else src
        parts.append(f'<b>第 {e["rev"]} 版{origin}</b><ul>{"".join(changes)}</ul>'
                     f'<p>{escape(e["why"])}　{trigger}</p>')
    count=len(qs)-len(run['paused'])
    parts.append(f'<small>現行 {count} 題 · 擱置 {len(run["paused"])} 題</small></div>')
    return ''.join(parts)


def knowledge(d, run):
    chapters = {}
    for i, page in enumerate(d["pages"], 1):
        for key in dict.fromkeys(page["evidence"]):
            chapters.setdefault(key, []).append(
                f'<a href="#sec{i}">{i:02} {escape(page["title"])}</a>')

    notes = {k: run["notes"][k] for k in chapters}
    anchors = {k: f"kn-{i}" for i, k in enumerate(notes, 1)}
    groups, children = {}, {}
    for k, note in notes.items():
        groups.setdefault(note["qid"], []).append(k)
        if note.get("parent") in notes:
            children.setdefault(note["parent"], []).append(k)

    def links(label, keys):
        targets = [f'<a href="#{anchors[k]}">{escape(notes[k]["question"])}</a>'
                   for k in dict.fromkeys(keys) if k in notes]
        return f'<p><b>{label}</b> {"　".join(targets)}</p>' if targets else ""

    options, blocks = [], []
    for i, (qid, keys) in enumerate(groups.items(), 1):
        name = escape(str(qid) + "　" + run["brief"]["questions"][qid])
        if qid in run.get("paused",[]): name+=" (已擱置)"
        options.append(f'<option value="{i}">{name}</option>')
        blocks.append(f'<div data-group="{i}"><h3>{name}</h3>')
        for k in keys:
            n = notes[k]
            kind = KINDS.get(n.get("kind"), "筆記")
            if run.get("reviews",{}).get(k,{}).get("self_check"):
                kind+=" · 自查"
            if n.get("status")=="qualify":
                kind+=" · 限定採用"
            blocks.append(
                f'<details id="{anchors[k]}"><summary><small>{kind}</small>　{escape(n["question"])}</summary>'
                + links("源自", [n.get("parent")])
                + f'<p><b>追問原因</b>　{escape(n["why"])}</p>'
                + f'<p><b>發現</b>　{escape(n["finding"])}</p>'
                + f'<p><b>限制</b>　{escape(n["limit"])}</p>'
                + links("延伸", children.get(k, []))
                + links("相關", n.get("related", []))
                + f'<p><b>章節</b>　{"　".join(chapters[k])}</p></details>')
        blocks.append('</div>')

    if d.get("followups"):
        blocks.append('<h3>後續值得追問</h3><ol>')
        for item in d["followups"]:
            blocks.append(f'<li><b>{escape(item["question"])}</b>　{escape(item["why"])}</li>')
        blocks.append('</ol>')

    intro = trail(run) if d.get("show_outline") else ""
    intro += (f'<p>正文引用 {len(groups)} 組問題、{len(notes)} 筆筆記. '
              '依主題整理, 不代表搜尋次數或先後順序.</p>')
    return ('<section id="map"><h2>知識地圖</h2>' + intro +
            '<div class="kn-tools" hidden><select aria-label="切換問題"><option value="">全部問題</option>'
            + ''.join(options) + '</select><input type="search" aria-label="搜尋筆記" placeholder="搜尋筆記">'
            '<output aria-live="polite"></output></div>' + ''.join(blocks) + TOOLS + '</section>')


TOOLS = """
<style>
#map .kn-tools:not([hidden]){display:flex;align-items:center;gap:10px;flex-wrap:wrap}
#map :is(input,select){font:inherit;color:inherit;padding:7px;max-width:100%;min-width:0;flex:1 1 230px}
#map h3{margin:24px 0 10px}
#map details{border-left:2px solid #cbd9dd;padding-left:14px}
#map details[open]{border-left-color:var(--accent)}
#map details p{margin:8px 0}
#map a{text-decoration:underline;text-underline-offset:3px}
@media print{#map .kn-tools:not([hidden]){display:none}}
</style>
<script>
(()=>{
  const root=document.getElementById('map');
  const tools=root.querySelector('.kn-tools'), select=tools.querySelector('select'), input=tools.querySelector('input');
  function filter(){
    const term=input.value.trim().toLowerCase();
    let count=0;
    for(const group of root.querySelectorAll('[data-group]')){
      const active=!select.value || select.value===group.dataset.group;
      const before=count;
      for(const note of group.querySelectorAll('details')){
        note.hidden=!active || !note.textContent.toLowerCase().includes(term);
        if(!note.hidden) count++;
      }
      group.hidden=count===before;
    }
    tools.querySelector('output').textContent=count+' 筆';
  }
  function reveal(){
    const note=document.getElementById(location.hash.slice(1));
    if(!note || !root.contains(note) || !note.matches('details')) return;
    input.value=select.value='';
    filter();
    note.open=true;
    note.querySelector('summary').focus({preventScroll:true});
    note.scrollIntoView();
  }
  tools.hidden=false;
  input.addEventListener('input',filter);
  select.addEventListener('change',filter);
  window.addEventListener('hashchange',reveal);
  filter();
  reveal();
})();
</script>
"""
