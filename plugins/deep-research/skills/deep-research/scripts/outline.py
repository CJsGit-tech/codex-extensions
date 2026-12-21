"""Keep the initial brief intact. Only the editor appends research decisions."""
from datetime import datetime, timezone
from pathlib import Path
import json, sys

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def replay(brief, records):
    """Return the current brief plus inactive question IDs, including their history."""
    questions=dict(brief["questions"])
    paused=set()
    for i,e in enumerate(records):
        require(e["rev"]==i+1 and nonempty(e["at"]), "bad outline revision")
        if i==0:
            require(e["initial"]==brief, "initial brief changed, use revise")
            continue
        require(set(e)<=set("rev at why source set pause resume from".split()),"unknown outline field")
        require(nonempty(e.get("why")) and nonempty(e.get("source")), "give a reason and a traceable trigger")
        edits=e.get("set",{})
        require(isinstance(edits,dict) and all(nonempty(k) and nonempty(v) for k,v in edits.items()),"bad questions")
        require(all(isinstance(e.get(k,[]),list) and all(nonempty(x) for x in e.get(k,[]))
                    for k in ("from","pause","resume")),"expected question ID lists")
        origins,off,on=(set(e.get(k,[])) for k in ("from","pause","resume"))
        active=questions.keys()-paused
        require(origins<=questions.keys() and off<=active and on<=paused,"invalid question link or status")
        require(not (edits.keys() & (off | (paused-on))), "cannot edit inactive question")
        require(off or on or any(questions.get(k)!=v for k,v in edits.items()),"no change")
        questions.update(edits)
        paused=(paused|off)-on
        require(questions.keys()-paused,"no active question")
    return dict(brief,questions=questions),sorted(paused)

def load(root,brief):
    file=root/"outline.jsonl"
    rows=[json.loads(line) for line in file.read_text().splitlines()] if file.exists() else []
    if file.exists():
        require(rows,"empty outline")
    current,paused=replay(brief,rows)
    return current,paused,rows

def record(root,change=None):
    brief=json.loads((root/"brief.json").read_text())
    _,_,rows=load(root,brief)
    require(bool(rows)==(change is not None),"init once, then revise")
    entry=dict(initial=brief) if change is None else dict(change)
    entry.update(rev=len(rows)+1,at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    current,paused=replay(brief,rows+[entry])
    with (root/"outline.jsonl").open("a" if rows else "x",encoding="utf8") as f:
        f.write(json.dumps(entry,ensure_ascii=False)+"\n")
    return dict(rev=entry["rev"],active={k:v for k,v in current["questions"].items() if k not in paused},paused=paused)

if __name__=="__main__":
    root=Path(sys.argv[1])
    if sys.argv[2:]==["init"]:
        result=record(root)
    elif sys.argv[2:]==["show"]:
        current,paused,rows=load(root,json.loads((root/"brief.json").read_text()))
        result=dict(current=current,paused=paused,history=rows)
    else:
        require(len(sys.argv)==4 and sys.argv[2]=="revise","RUN init | show | revise CHANGE.json")
        result=record(root,json.loads(Path(sys.argv[3]).read_text()))
    print(json.dumps(result,ensure_ascii=False,indent=2))
