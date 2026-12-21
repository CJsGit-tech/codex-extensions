"""Add source lines and matching typography to Artifact Tool chart worksheets."""
import json, zipfile, sys, io, re, math
from xml.etree import ElementTree as ET
from copy import copy
from openpyxl import load_workbook
from pathlib import Path
path=Path(sys.argv[1])
notes=json.load(sys.stdin)
draft=path.with_suffix('.new')
with zipfile.ZipFile(path) as z,zipfile.ZipFile(draft,'w',zipfile.ZIP_DEFLATED) as out:
    for name in z.namelist():
        data=z.read(name)
        m=re.search(r'charts/embeddings/package(\d*)\.xlsx$',name)
        if m:
            wb=load_workbook(io.BytesIO(data))
            ws=wb.active
            ws.cell(ws.max_row+2,1).value="Source: "+notes[int(m[1] or 1)-1]
            for row in ws:
                for c in row:
                    if c.value is None: continue
                    f=copy(c.font); f.name=sys.argv[2];f.scheme=None;c.font=f
            ws.column_dimensions["A"].width=32
            ws.column_dimensions["B"].width=48
            buf=io.BytesIO();wb.save(buf)
            chart=int(m[1] or 1)
            raw=z.read('ppt/slides/charts/chart%d.xml'%chart)
            vals=[v.text for v in ET.fromstring(raw).findall('.//{*}val/{*}numRef/{*}numCache/{*}pt/{*}v')]
            if not vals: raise ValueError("missing native values")
            fixed=io.BytesIO()
            with zipfile.ZipFile(buf) as src,zipfile.ZipFile(fixed,'w',zipfile.ZIP_DEFLATED) as dst:
                for part in src.namelist():
                    blob=src.read(part)
                    if part=='xl/worksheets/sheet1.xml':
                        # Match Excel XML to the chart's original decimal literals.
                        for j,v in enumerate(vals,2):
                            pat=rb'(<c r="B'+str(j).encode()+rb'"[^>]*><v>)([^<]+)(</v>)'
                            hit=re.search(pat,blob)
                            if not hit or not math.isclose(float(hit[2]),float(v),rel_tol=1e-14):
                                raise ValueError("worksheet and chart disagree")
                            blob=blob[:hit.start(2)]+v.encode()+blob[hit.end(2):]
                    dst.writestr(part,blob)
            data=fixed.getvalue()
        out.writestr(name,data)
draft.replace(path)
