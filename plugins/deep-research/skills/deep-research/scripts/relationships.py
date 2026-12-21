"""Directional claims, keyed by stable note ID. No inferred or transitive edges."""
from datetime import date
from html import escape
from pathlib import Path
import json
import sys

STATES = {
    "confirmed": "已證實", "historical": "歷史紀錄", "reported": "報導待核",
    "hypothesis": "研究假設", "conflict": "證據衝突", "expired": "已失效",
}


def validate(note):
    if "relation" not in note:
        return
    edge = note["relation"]
    fields = {"from", "label", "to", "state", "as_of", "source"}
    if not isinstance(edge, dict) or set(edge) != fields or not all(
        isinstance(v, str) and v.strip() and v == v.strip() for v in edge.values()
    ):
        raise ValueError(f"{note['id']} invalid relation fields")
    if edge["state"] not in STATES or edge["from"] == edge["to"]:
        raise ValueError(f"{note['id']} invalid relation state or endpoints")
    if date.fromisoformat(edge["as_of"]).isoformat() != edge["as_of"]:
        raise ValueError("use YYYY-MM-DD for relation as_of")
    if edge["state"] == "confirmed" and note.get("kind") in ("hypothesis", "conflict", "question"):
        raise ValueError("unresolved note cannot confirm a relation")
    if edge["source"] not in [s["url"] for s in note["sources"]]:
        raise ValueError(f"{note['id']} relation needs its own cited source")


def reviewed(run):
    for key, note in run["notes"].items():
        if "relation" in note and note["status"] in ("accept", "qualify"):
            validate(note)
            yield key, dict(note["relation"], review=note["status"])


def changes(before, after):
    old, new = dict(reviewed(before)), dict(reviewed(after))
    result = {}
    for key in sorted(old.keys() | new.keys()):
        if key not in old:
            kind = "added"
        elif key not in new:
            kind = "no_longer_reviewed"
        elif old[key] != new[key]:
            kind = "changed"
        elif before["notes"][key]["version"] != after["notes"][key]["version"]:
            kind = "evidence_revised"
        else:
            continue
        result[key] = dict(change=kind, before=old.get(key), after=new.get(key))
    return result


def explore(run):
    edges = dict(reviewed(run))
    neighbors = {}
    leads = []
    for key, edge in edges.items():
        for a, b in (("from", "to"), ("to", "from")):
            neighbors.setdefault(edge[a], {}).setdefault(edge[b], []).append(key)
        if edge["review"] == "qualify" or edge["state"] in ("conflict", "hypothesis", "reported"):
            leads.append(dict(id=key, limit=run["notes"][key]["limit"]))
    return dict(edges=edges, junctions={k: v for k, v in neighbors.items() if len(v) > 1},
                leads=leads)


def selection(paper, run):
    """Project only explicitly selected relationships cited in the paper."""
    ids = paper.get("graph", [])
    if not isinstance(ids, list) or not all(isinstance(k, str) for k in ids) or len(set(ids)) != len(ids):
        raise ValueError("graph must list unique note IDs")
    if not ids:
        return []
    cited = {k for p in paper["pages"] for k in p["evidence"]}
    sources = {s[2]: i for i, s in enumerate(paper["sources"], 1)}
    edges = dict(reviewed(run))
    selected = []
    for key in ids:
        if key not in cited or key not in edges:
            raise ValueError("graph needs a reviewed relationship cited in a chapter")
        edge = edges[key]
        if edge["source"] not in sources:
            raise ValueError("graph source missing from bibliography")
        selected.append((key, edge, sources[edge["source"]]))
    return selected


def render(paper, run):
    edges = selection(paper, run)
    if not edges:
        return ""
    chapters = {}
    for i, page in enumerate(paper["pages"], 1):
        for key in page["evidence"]:
            chapters.setdefault(key, i)
    groups, names = {}, {}
    for key, edge, ref in edges:
        origin, dest = edge["from"], edge["to"]
        for name in (origin, dest):
            names.setdefault(name, len(names) + 1)
        state = edge["state"]
        label = STATES[state]
        if edge["review"] == "qualify":
            label += " · 限定採用"
        groups.setdefault(origin, []).append(
            f'<li data-to="{names[dest]}" data-state="{state}">'
            f'<div class="rel-link"><b>{escape(edge["label"])}</b>'
            f'<span>{label}</span></div>'
            f'<div class="rel-target"><strong>{escape(dest)}</strong>'
            f'<div>{edge["as_of"]}　<a href="#s{ref}">來源 [{ref}]</a>　'
            f'<a href="#sec{chapters[key]}">正文</a></div>'
            f'<div>{escape(run["notes"][key]["limit"])}</div></div></li>')
    options = "".join(f'<option value="{n}">{escape(name)}</option>' for name, n in names.items())
    parts = []
    for name, links in groups.items():
        # Repeat the origin for large groups so a printed branch fits on a page.
        for start in range(0, len(links), 4):
            parts.append(f'<div class="rel-tree" data-from="{names[name]}">'
                         f'<strong>{escape(name)}</strong><ul>{"".join(links[start:start+4])}</ul></div>')
    style = Path(__file__).with_name("relationships.css").read_text(encoding="utf8")
    return f'''<section id="relations"><style>{style}</style><h2>關係圖譜</h2>
    <div class="rel-tools" hidden><label>查看關聯 <select><option value="">全部節點</option>
    {options}</select></label><output aria-live="polite"></output></div>
    <p>箭頭表示關係方向。日期為查核日，虛線表示待核、假設或衝突。</p>
    {"".join(parts)}{FILTER}</section>'''


FILTER = """
<script>
(() => {
  const root = document.getElementById('relations');
  const select = root.querySelector('select');
  const tools = root.querySelector('.rel-tools');
  function update() {
    let count = 0;
    for (const group of root.querySelectorAll('[data-from]')) {
      const before = count;
      for (const row of group.querySelectorAll('[data-to]')) {
        row.hidden = Boolean(select.value && ![group.dataset.from, row.dataset.to].includes(select.value));
        if (!row.hidden) count++;
      }
      group.hidden = count === before;
    }
    tools.querySelector('output').textContent = count + ' 條關係';
  }
  tools.hidden = false;
  select.addEventListener('change', update);
  update();
})();
</script>
"""


if __name__ == "__main__":
    from ledger import read
    if len(sys.argv) not in (2, 3):
        raise SystemExit("relationships.py SNAPSHOT [NEW_SNAPSHOT]")
    data = [read(Path(name)) for name in sys.argv[1:]]
    print(json.dumps(explore(*data) if len(data) == 1 else changes(*data),
                     indent=2, ensure_ascii=False))
