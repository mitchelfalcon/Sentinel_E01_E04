from pathlib import Path
import csv, math, statistics, json
ROOT=Path(__file__).resolve().parents[1]
def write_csv(path, rows, fields=None):
    p=ROOT/path; p.parent.mkdir(parents=True,exist_ok=True)
    rows=list(rows); fields=fields or list(rows[0])
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader();w.writerows(rows)
    return p

def read_csv(path):
    with (ROOT/path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def wilson(k,n,z=1.959963984540054):
    if not 0<=k<=n or n<=0: raise ValueError('Se requiere 0 <= k <= n y n > 0')
    p=k/n; den=1+z*z/n; mid=(p+z*z/(2*n))/den; delta=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,mid-delta),min(1,mid+delta)

def percentile(values,q):
    xs=sorted(values)
    if not xs:return None
    i=(len(xs)-1)*q; j=math.floor(i); k=math.ceil(i)
    return xs[j]+(xs[k]-xs[j])*(i-j)

def summary(rows,success='delivered',latency='latency_ms'):
    n=len(rows); k=sum(int(r[success]) for r in rows); lo,hi=wilson(k,n)
    ts=[float(r[latency]) for r in rows if int(r[success]) and r.get(latency) not in ('',None)]
    return dict(n=n,delivered=k,pdr_pct=round(100*k/n,4),wilson_low_pct=round(100*lo,4),wilson_high_pct=round(100*hi,4),p50_ms=round(percentile(ts,.5),4) if ts else '',p95_ms=round(percentile(ts,.95),4) if ts else '')

def dump_json(path,data):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return p
