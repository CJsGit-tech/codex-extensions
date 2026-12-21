"""One checked manuscript, independently composed paper and editable slides."""
from pathlib import Path
import re,sys,subprocess,os,tempfile,math,argparse
from html import escape as h
from ledger import compile_run,read,public,need,local
from knowledge import knowledge
import relationships
from figures import graphic
from select_chart import select
here=Path(__file__).resolve().parent
cite=re.compile(r'\[(\d+)\]')
def check(d,run):
    need(run['digest']==d['snapshot'],'evidence changed, recheck paper')
    need(d['pages'] and d['sources'] and d['title'].strip(),'missing content')
    need(re.fullmatch('#[0-9a-fA-F]{6}',d.get('color','#006D66')),'invalid color')
    for short,title,url in d['sources']:need(short.strip() and title.strip() and (public(url) or (local(url) and d.get('exhibits',{}).get(url[7:]))),'invalid source')
    if d.get("show_outline"):
        need(d["show_outline"] is True and run.get("outline"),"no recorded outline")
    for item in d.get('highlights',[]):
        need(type(item["page"]) is int and 1<=item["page"]<=len(d['pages']) and
             all(item[k].strip() for k in ('label','value','note')),"invalid highlight")
    used={ref for _, _, ref in relationships.selection(d,run)}
    pages=d["pages"]
    if "slides" in d:
        need(d["slides"],"empty slide selection")
        pages=pages+d["slides"]
    for p in pages:
        need(p['evidence'] and all(run['notes'][k]['status'] in ('accept','qualify') for k in p['evidence']),'unreviewed chapter')
        if "rows" in p: select(p)
        if 'figure_sources' in p:
            refs=p['figure_sources']
            need(isinstance(refs,list) and refs and all(type(i) is int and 1<=i<=len(d['sources']) for i in refs),"bad figure reference")
            used.update(refs)
        need(cite.search(p['body']),p['title']+' needs citations')
    for key in [d['summary'],d['method']]+[p['body'] for p in pages]:
        used.update(map(int,cite.findall(key)))
    need(used==set(range(1,len(d['sources'])+1)),'missing or unused references '+str(used^set(range(1,len(d['sources'])+1))))
def model(p):
    if not p.get("model"):return ""
    m=p["model"]
    parts="".join(f'<div>{h(t)}　<strong data-a="{float(a)}" data-b="{float(b)}"></strong> {h(u)}</div>' for t,a,b,u in m["outputs"])
    return f"""<div class="lab"><label>{h(m['label'])} <output></output> {h(m['unit'])}
    <input type="range" min="{float(m['min'])}" max="{float(m['max'])}" step="{float(m['step'])}" value="{float(m['initial'])}"></label>{parts}</div>"""
def article(d,run):
    back={i:[] for i in range(1,len(d['sources'])+1)}
    def prose(t):
        def sub(m):
            n=int(m[1]); sid=f'ref{n}-{len(back[n])+1}';back[n].append(sid)
            return f'<a class="cite" id="{sid}" href="#s{n}" title="{h(d["sources"][n-1][0])}">[{n}]</a>'
        return ''.join('<p>'+cite.sub(sub,h(v))+'</p>' for v in t.splitlines() if v.strip())
    highlights=''.join(f'<a href="#sec{x["page"]}"><span>{h(x["label"])} ↘</span><strong>{h(x["value"])}</strong>{h(x["note"])}</a>'
                       for x in d.get("highlights",[]))
    if highlights:
        highlights=f'<nav class="highlights" aria-label="摘要重點">{highlights}</nav>'
    color=d.get('color','#006D66')
    title=h(d['title']);src=d['sources']
    contents='<a href="#abstract">摘要</a>'
    body=f'<section id="abstract"><h2>摘要</h2>{prose(d["summary"])}</section>'
    for i,p in enumerate(d['pages'],1):
        label=h(p['title']); sec=f'sec{i}'
        contents+=f'<a href="#{sec}"><small>{i:02}</small>{label}</a>'
        ids=list(dict.fromkeys(cite.findall(p['body'])))
        caption=h(p.get('caption',''))+' '+ ' '.join(f'<a href="#s{j}">[{j}]</a>' for j in p.get("figure_sources",ids))
        basis=f'<div class="basis">{h(p["basis"])}</div>' if p.get("basis") else ""
        alt=f' aria-label="{h(p["alt"])}"' if p.get("alt") else ""
        if "rows" not in p:
            body+=f'<section id="{sec}"><small>{i:02}</small><h2>{label}</h2>{prose(p["body"])}</section>'
            continue
        body+=f'''<section id="{sec}"><small>{i:02} / {len(d["pages"]):02}</small><h2>{label}</h2>
        <p class="sub">{h(p["sub"])}</p><figure{alt}><h3>{h(p["exhibit"])}</h3>{basis}{graphic(p)}{model(p)}
        <figcaption>圖表 {i}. {caption}</figcaption></figure>{prose(p["body"])}
        <blockquote><b>{h(p["focus"])}</b>{h(p["take"])}</blockquote></section>'''
    body+=f'<section id="method"><h2>研究方法與限制</h2>{prose(d["method"])}</section>'
    contents+='<a href="#method">研究方法與限制</a>'
    if d.get("graph"):
        contents+='<a href="#relations">關係圖譜</a>'
        body+=relationships.render(d,run)
    body+=knowledge(d,run)
    refs=''
    for key,txt in d.get('exhibits',{}).items():
        need(re.fullmatch(r'[a-zA-Z0-9-]+',key),'bad local ID')
        body+=f'<section id="local-{key}"><h3>實驗紀錄 / {key}</h3><pre style="white-space:pre-wrap">{h(txt)}</pre></section>'
    for j,(short,t,url) in enumerate(src,1):
        ret=' '.join(f'<a href="#{sid}">↩ {z}</a>' for z,sid in enumerate(back[j],1))
        refs+=f'<li id="s{j}"><a rel="noreferrer" href="{h(url)}">{h(t)}</a><div>{ret}</div></li>'
    contents+='<a href="#map">知識地圖</a><a href="#sources">引用文獻</a>'
    return f'''<!DOCTYPE html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>:root{{--accent:{color}}}{(here/'paper.css').read_text()}{(here/'figures.css').read_text()}</style>
    <header><div><small>{h(d['edition'])}　 /　 {h(d['date'])}</small><h1>{title}</h1><p>{h(d['subtitle'])}</p>{highlights}</div></header>
    <div class="shell"><aside><nav><strong>研究目錄</strong>{contents}</nav></aside>
    <main><nav class="tabs"><a id="rt" href="#abstract">研究全文</a><a id="st" href="#sources">引用文獻 ({len(src)})</a></nav>
    <article>{body}</article><section id="sources"><h2>引用文獻</h2><ol>{refs}</ol></section></main></div>
    <script>
    document.querySelectorAll('.lab').forEach(l=>{{let r=l.querySelector('input');r.oninput=()=>{{l.querySelector('output').textContent=(+r.value).toFixed(2);l.querySelectorAll('strong').forEach(o=>o.textContent=(r.value*o.dataset.a+Number(o.dataset.b)).toFixed(2))}};r.oninput()}})
    function view(){{let id=location.hash.slice(1),s=/^s(ources|[0-9]+)$/.test(id);
    document.querySelector('article').hidden=s;document.getElementById('sources').hidden=!s;
    document.querySelector('#rt').setAttribute('aria-current',String(!s));document.querySelector('#st').setAttribute('aria-current',String(s));
    if(id)requestAnimationFrame(()=>document.getElementById(id)?.scrollIntoView())}}
    window.addEventListener('hashchange',view);view()
    </script></html>'''
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ['run','paper','out']:a.add_argument(k,type=Path)
    g=a.add_mutually_exclusive_group()
    for k in ('html','pptx'):g.add_argument('--'+k+'-only',action='store_true')
    g.add_argument('--formats',nargs='+',choices=['pdf','html','pptx'])
    a.add_argument('--print-css',type=Path)
    args=a.parse_args();d=read(args.paper);r=compile_run(args.run,True);check(d,r)
    out=args.out.resolve();out.parent.mkdir(exist_ok=True,parents=True)
    formats=args.formats or (['html'] if args.html_only else ['pptx'] if args.pptx_only else ['pdf'])
    if 'pptx' in formats:
        need(all('rows' in p for p in d.get('slides',d['pages'])),'provide illustrated slides for the PPTX renderer')
    for ext in ['.'+k for k in formats]:
        need(not Path(str(out)+ext).exists(),"choose an unused output name: "+str(out)+ext)
    if 'pdf' in formats:
        import json
        runtime=Path(os.environ.get('DR_RUNTIME',Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies'))
        payload=dict(markup=article(d,r),css=args.print_css.read_text() if args.print_css else '',
                     layouts=[p.get('layout') for p in d['pages']])
        data=subprocess.run([runtime/'node/bin/node',here/'print.cjs'],env=dict(os.environ,NODE_PATH=str(runtime/'node/node_modules')),
                            input=json.dumps(payload).encode(),stdout=subprocess.PIPE,check=True).stdout
        need(data.startswith(b'%PDF-') and data.rstrip().endswith(b'%%EOF'),'invalid PDF')
        with Path(str(out)+'.pdf').open('xb') as f:f.write(data)
    if 'html' in formats:
        with Path(str(out)+'.html').open('x',encoding='utf8') as f:f.write(article(d,r))
    if 'pptx' in formats:
        base=Path.home()/'.codex'
        runtime=Path(os.environ.get('DR_RUNTIME',Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies'))
        paths=sorted((base/'plugins/cache/openai-primary-runtime/presentations').glob('*/skills/presentations'))
        tool=os.environ.get('DR_SLIDES',str(paths[-1]) if paths else '')
        need(tool and (Path(tool)/'container_tools/artifact_tool_utils.mjs').is_file(),'DR_SLIDES must point to the Presentations skill')
        stage=Path(tempfile.mkdtemp(prefix='.proof-',dir=out.parent.parent))
        node=runtime/'node/bin/node'
        subprocess.run([node,'--check',here/'deck.mjs'],check=True)
        import json
        resolved=stage/'layout.json'
        resolved.write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
        subprocess.run([node,here/'deck.mjs',resolved,str(out)+'.pptx',stage,runtime,tool],check=True)
