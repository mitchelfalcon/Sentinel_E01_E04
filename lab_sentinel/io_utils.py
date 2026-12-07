import csv, hashlib, json, math
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4
import html

MANIFEST='SHA256SUMS.json'

def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()

def dump(p,obj):
    Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def csvout(p,rows):
    with Path(p).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def files(root):
    out={}
    for p in sorted(root.rglob('*')):
        if p.is_symlink(): raise ValueError(f'Symlink: {p}')
        if p.is_file() and p!=root/MANIFEST:
            out[p.relative_to(root).as_posix()]={'sha256':digest(p),'bytes':p.stat().st_size}
    return out

def manifest(root): dump(root/MANIFEST,files(root))
def verify(root):
    root=Path(root); expected=json.loads((root/MANIFEST).read_text(encoding='utf-8')); actual=files(root)
    diff=sorted(k for k in set(expected)|set(actual) if expected.get(k)!=actual.get(k))
    return {'files':len(actual),'verified':bool(expected) and not diff,'differences':diff}

def new_run(base):
    base=Path(base); base.mkdir(parents=True,exist_ok=True)
    root=base/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'_'+uuid4().hex[:8]); root.mkdir(); return root

def svg_plot(path,rows,condition,key,title,ylabel):
    rs=[r for r in rows if r['condition']==condition]
    xs=sorted({r['distance_km'] for r in rs}); hs=sorted({r['hops'] for r in rs})
    xmin,xmax=min(xs),max(xs); xmax=max(xmin+0.001,xmax)
    vals=[r[key] for r in rs if r[key] is not None]
    ymax=100 if key.endswith('_pct') else max(1,math.ceil(max(vals,default=1)/100)*100)
    l,t,w,h=96,106,780,330
    sx=lambda v:l+w*(v-xmin)/(xmax-xmin); sy=lambda v:t+h-h*v/ymax
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 560" width="960" height="560">','<rect width="960" height="560" fill="#fcfafb"/>','<g font-family="Arial,sans-serif" fill="#253d60">',f'<text x="32" y="40" font-weight="bold" font-size="25">{html.escape(title)}</text>','<text x="32" y="68" fill="#873b63" font-size="15">SENTINEL | Modelo exploratorio, no RF / no hardware</text>']
    for i in range(6):
        y=ymax*i/5; py=sy(y); out.append(f'<path d="M{l} {py} H{l+w}" stroke="#ded8df"/><text x="{l-12}" y="{py+4}" font-size="13" text-anchor="end">{y:g}</text>')
    for x in xs: out.append(f'<text x="{sx(x)}" y="{t+h+24}" text-anchor="middle" font-size="13">{x:g}</text>')
    out.append(f'<text x="{l+w/2}" y="{t+h+51}" text-anchor="middle" font-size="14">Distancia total (km)</text><text transform="translate(25 {t+h/2}) rotate(-90)" text-anchor="middle" font-size="14">{html.escape(ylabel)}</text>')
    colors=['#873b63','#253d60','#477d79','#b29663']
    for i,hop in enumerate(hs):
        c=colors[i%len(colors)]; points=[(sx(r['distance_km']),sy(r[key])) for r in sorted(rs,key=lambda r:r['distance_km']) if r['hops']==hop and r[key] is not None]
        # Do not bridge missing latency points.
        if len(points)==len(xs): out.append(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in points)}" fill="none" stroke="{c}" stroke-width="3"/>')
        for x,y in points: out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"/>')
        out.append(f'<text x="{l+i*150}" y="535" font-size="14" fill="{c}">{hop} salto(s)</text>')
    out.append('</g></svg>'); Path(path).write_text('\n'.join(out),encoding='utf-8')
