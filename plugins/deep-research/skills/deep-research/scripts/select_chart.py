"""Choose the display from the author's analytical intent and actual data."""
from math import isclose, isfinite
import re

def numeric(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and isfinite(x)

def shade(x,low,high):
    if x is None:return ['#F0F2F3','#485564']
    t=(x-low)/(high-low)
    i=round(5*t)
    return [['#E9F5F4','#153440'],['#CEE9E4','#153440'],['#9ED7CB','#143435'],
            ['#62B6A9','#0C2C30'],['#227E76','#FFFFFF'],['#095951','#FFFFFF']][i]

def select(p):
    head,*rows=p['rows']
    if not rows or not head or any(len(row)!=len(head) for row in rows):
        raise ValueError('expected a header and aligned rows')
    width=len(head)
    labels=[str(r[0]) for r in rows]
    values=[v for row in rows for v in row[1:]]
    numbers=[v for v in values if numeric(v)]
    series=width==2 and len(set(labels))==len(labels) and len(numbers)==len(rows)
    intent=p.get('intent')
    kind=p.get('type','auto')
    if kind=='auto':
        kind={'composition':'pie','trend':'line','matrix':'heatmap','comparison':'bar',
              'process':'flow','summary':'table'}.get(intent,'table')
        if not intent and series and len(rows)>1:
            kind='line' if p.get('regular') is True else 'bar'
    if kind not in ('pie','line','heatmap','bar','table','flow'):
        raise ValueError('unknown chart type')
    if kind=='pie':
        total=p.get('total')
        if not (series and min(numbers)>=0 and numeric(total) and total>0 and
                isclose(sum(numbers),total,rel_tol=1e-6) and 2<=len(rows)<=6):
            kind='bar' if series else 'table'
    if kind=='line':
        if not series or len(rows)<2 or p.get('regular') is not True:kind='table'
        # Prevent chronologically reversed or missing monthly/quarterly periods.
        parts=[re.fullmatch(r'(\d{4})(?:[-/](\d{1,2})|[ -]?Q([1-4]))?',s,re.I) for s in labels]
        if all(parts):
            stamps=[(int(m[1])*12+int(m[2]),12) if m[2] else
                    (int(m[1])*4+int(m[3]),4) if m[3] else (int(m[1]),1) for m in parts]
            if any(a[1]!=b[1] or b[0]-a[0]!=1 for a,b in zip(stamps,stamps[1:])):kind='table'
    if kind=='bar' and not series:kind='table'
    if kind=='heatmap':
        if (width<3 or len(rows)<2 or any(v is not None and not numeric(v) for v in values)
                or len(set(numbers))<2):
            kind='table'
        else:
            low,high=min(numbers),max(numbers)
            p['shades']=[[shade(x,low,high) for x in r[1:]] for r in rows]
    if kind=='flow' and width not in (2,3):kind='table'
    p['type']=kind
    return kind
