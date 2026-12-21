"""Accessible offline charts. Layout is shared by print and interactive reports."""
from html import escape
from math import cos, sin, tau
import re

PALETTE = ('#08695F', '#3876AE', '#D98632', '#8558A5', '#B44657', '#639389')


def text(value):
    return '—' if value is None else escape(str(value))


def table(head, rows, shades=None):
    labels = ''.join(f'<th scope="col">{text(v)}</th>' for v in head)
    cells = []
    for i, row in enumerate(rows):
        cells.append(f'<tr><th scope="row">{text(row[0])}</th>')
        for j, value in enumerate(row[1:]):
            style = ''
            if shades:
                bg, fg = shades[i][j]
                if not all(re.fullmatch(r'#[0-9a-fA-F]{6}', c) for c in (bg, fg)):
                    raise ValueError('invalid heatmap color')
                style = f' style="background:{bg};color:{fg}"'
            cells.append(f'<td{style}>{text(value)}</td>')
        cells.append('</tr>')
    legend = '<div class="scale-key">色塊越深代表數值越高　— 缺值</div>' if shades else ''
    return (f'<div class="dr-scroll" tabindex="0"><table><thead><tr>{labels}</tr></thead>'
            f'<tbody>{"".join(cells)}</tbody></table></div>{legend}')


def pie(head, rows):
    total = sum(float(v) for _, v in rows)
    pieces, labels = [], []
    start = -tau / 4
    for color, (key, value) in zip(PALETTE, rows):
        share = float(value) / total
        end = start + tau * share
        if share == 1:
            pieces.append(f'<circle r="98" fill="{color}"/>')
        elif share > 0:
            path = (f'M0 0 L{98*cos(start)} {98*sin(start)} A98 98 0 {int(share>.5)} 1 '
                    f'{98*cos(end)} {98*sin(end)} Z')
            pieces.append(f'<path d="{path}" fill="{color}"/>')
        percent = '&lt;0.1%' if 0 < share < .0005 else f'{100*share:.1f}%'
        labels.append(f'<tr><th scope="row"><i style="background:{color}"></i>{text(key)}</th>'
                      f'<td>{text(value)}</td><td><b>{percent}</b></td></tr>')
        start = end
    return ('<div class="dr-pie"><svg viewBox="-100 -100 200 200" aria-hidden="true" stroke="white" '
            f'stroke-width="1.25">{"".join(pieces)}</svg><table><thead><tr>'
            f'<th scope="col">{text(head[0])}</th><th scope="col">{text(head[1])}</th>'
            f'<th scope="col">占比</th></tr></thead><tbody>{"".join(labels)}</tbody></table></div>')


def plot(kind, head, rows):
    values = [float(v) for _, v in rows]
    floor, top = min(values), max(values)
    if kind == 'bar' or floor == top:
        floor, top = min(0, floor), max(0, top)
    if top == floor:
        top = 1
    def y(v):
        return 100 * (top - v) / (top - floor)
    def x(i):
        return 100 * (i + .5) / len(rows)
    zero = y(0)
    marks = []
    if 0 <= zero <= 100:
        marks.append(f'<div class="dr-zero" style="top:{zero}%"></div>')
    if kind == 'line':
        points = ' '.join(f'{x(i)},{y(v)}' for i, v in enumerate(values))
        marks.append('<svg viewBox="0 0 100 100" preserveAspectRatio="none">'
                     f'<polyline points="{points}" stroke="var(--accent)" fill="none" '
                     'stroke-width="3" vector-effect="non-scaling-stroke"/></svg>')
    for i, (key, value) in enumerate(rows):
        v = values[i]
        if kind == 'bar':
            marks.append(f'<i style="left:{x(i)}%;top:{min(y(v),zero)}%;height:{abs(y(v)-zero)}%"></i>')
        else:
            marks.append(f'<i style="left:{x(i)}%;top:{y(v)}%"></i>')
        below = ' class="below"' if kind == 'bar' and v < 0 else ''
        marks.append(f'<b{below} style="left:{x(i)}%;top:{y(v)}%">{text(value)}</b>')
    labels = ''.join(f'<span>{text(k)}</span>' for k, _ in rows)
    column = max(56, max(len(str(v)) for _,v in rows)*9 + 12)
    return (f'<div class="dr-scroll" tabindex="0"><div aria-hidden="true" class="dr-plot" '
            f'style="min-width:{column*len(rows)}px;--n:{len(rows)}">'
            f'<div class="dr-grid">{"".join(marks)}</div><div class="dr-labels">{labels}</div></div></div>'
            f'<details><summary>查看數值</summary>{table(head,rows)}</details>')


def flow(rows):
    if len(rows[0]) == 2:
        return '<ol class="dr-steps">' + ''.join(
            f'<li><b>{text(k)}</b><span>{text(v)}</span></li>' for k,v in rows) + '</ol>'
    groups = {}
    for a, label, b in rows:
        groups.setdefault(a, []).append(f'<li><span>{text(label)}</span><b>{text(b)}</b></li>')
    return ''.join(f'<div class="dr-path"><b>{text(a)}</b><ul>{"".join(targets)}</ul></div>'
                   for a, targets in groups.items())


def graphic(p):
    head, *rows = p['rows']
    kind = p['type']
    if kind == 'pie':
        html = pie(head, rows)
    elif kind in ('bar','line'):
        html = plot(kind, head, rows)
    elif kind == 'flow':
        html = flow(rows)
    elif kind in ('table','heatmap'):
        html = table(head, rows, p['shades'] if kind == 'heatmap' else None)
    else:
        raise ValueError('unknown chart')
    return f'<div data-chart="{kind}">{html}</div>'
