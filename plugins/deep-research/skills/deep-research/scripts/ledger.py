"""Build a new, review-bound evidence snapshot. Never run commands from notes."""
from pathlib import Path
from urllib.parse import urlsplit
from relationships import validate as validate_relation
from outline import load as load_outline
import hashlib,json,sys,re
def digest(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def read(file):
    return json.loads(file.read_text(encoding="utf8"))
def need(ok,reason):
    if not ok: raise ValueError(reason)
def public(s):
    link=urlsplit(s)
    return link.scheme in ("http","https") and link.hostname and not link.username and not link.password
def local(s):
    return bool(re.fullmatch(r"#local-[a-zA-Z0-9-]+",s))

def lookup(term,roots):
    """Read explicitly selected snapshots, without modifying or trusting old claims."""
    for root in roots:
        data=read(root/"current.json")
        for key,n in data["notes"].items():
            if n["status"] not in ("accept","qualify"): continue
            if term.casefold() in " ".join([n["question"],n["finding"],n["limit"]]).casefold():
                yield dict(run=str(root),date=data["brief"].get("date"),id=key,
                           status=n["status"],version=n["version"],question=n["question"],
                           finding=n["finding"],limit=n["limit"],sources=n["sources"])

def compile_run(root,release=False):
    plan=read(root/"brief.json")
    plan,paused,history=load_outline(root,plan)
    qs=plan["questions"]
    need(isinstance(qs,dict) and qs and plan["objective"].strip(),"empty brief")
    review=read(root/"review.json") if (root/"review.json").exists() else {}
    nodes={}; tree={k:[] for k in qs}; families={}; querylog=[]
    for file in sorted((root/"notes").glob("*.json")):
        for n in read(file):
            key=n["id"]; q=n["qid"]
            need(key and key not in nodes and q in qs, f"bad ID {key} or question {q}")
            need(all(n[k].strip() for k in ["why","finding","question","limit"]),key)
            need(isinstance(n["queries"],list) and isinstance(n["sources"],list),key)
            for query in n["queries"]:
                need(isinstance(query,str) and query.strip(),key)
                querylog.append([key,query])
            for src in n["sources"]:
                need(src["title"].strip() and (public(src["url"]) or local(src["url"])),key+" bad source")
                family=src.get("family") or urlsplit(src["url"]).hostname or src["url"]
                families.setdefault(family,[]).append(key)
            validate_relation(n)
            ver=digest([dict(plan,questions={q:qs[q]}),file.stem,n])
            rev=review.get(key,{})
            if rev.get("version")==digest([plan,file.stem,n]):
                ver=rev["version"]
            state=rev.get("status") if rev.get("version")==ver else "pending"
            need(state in ["pending","accept","qualify","exclude","recheck"],key)
            if state!="pending":
                reviewer=rev["reviewer"].strip()
                self_check=rev.get("self_check") is True
                need(reviewer and (reviewer==file.stem)==self_check and rev["reason"].strip(),key+" reviewer")
            if state=="accept": need(n["sources"],key+" no evidence")
            need(isinstance(n.get("related",[]),list),key+" related")
            nodes[key]=dict(n,author=file.stem,version=ver,status=state)
            tree[q].append(key)
    for k in nodes:
        need(all(t in nodes and t!=k for t in nodes[k].get("related",[])),k+" unknown relation")
        seen=set()
        while k:
            need(k in nodes and k not in seen,"broken or cyclic parent")
            seen.add(k); k=nodes[k].get("parent")
    openitems=[k for k,n in nodes.items() if n["status"] in ["pending","recheck"]]
    gaps=[q for q,ids in tree.items() if q not in paused and not any(nodes[k]["status"] in ["accept","qualify"] for k in ids)]
    leads=[dict(id=k,trigger=n["why"],limit=n["limit"]) for k,n in nodes.items()
           if n["status"] in ["qualify","recheck"] or n.get("unused")]
    obj=dict(brief=plan,tree=tree,notes=nodes,queries=querylog,families=families,open=openitems,missing=gaps,leads=leads,reviews=review)
    if history:
        obj.update(outline=history,paused=paused)
    log=root/"events.jsonl"
    if log.exists():
        events=[json.loads(line) for line in log.read_text().splitlines() if line.strip()]
        for event in events:
            need("qid" not in event or event["qid"] in qs,"unknown event question")
            need(event["action"] in ["search","open","test"] and all(event[k].strip() for k in ("at","target","result")),"invalid event")
        obj["events"]=events
    obj["digest"]=digest(obj)
    hist=root/"versions"; hist.mkdir(exist_ok=True)
    f=hist/(obj["digest"]+".json")
    if not f.exists(): f.write_text(json.dumps(obj,ensure_ascii=False,indent=2))
    if release: need(not gaps and not openitems,"unresolved: "+str(gaps+openitems))
    tmp=root/"current.tmp";tmp.write_bytes(f.read_bytes());tmp.replace(root/"current.json")
    return obj
if __name__=="__main__":
    if len(sys.argv)>=4 and sys.argv[1]=="find":
        for hit in lookup(sys.argv[2],map(Path,sys.argv[3:])):
            print(json.dumps(hit,ensure_ascii=False))
        sys.exit()
    need(len(sys.argv)==3 and sys.argv[2] in ["collect","release"],"ledger.py RUN collect|release")
    r=compile_run(Path(sys.argv[1]),sys.argv[2]=="release")
    print({k:r[k] for k in ["digest","tree","open","missing"]})
