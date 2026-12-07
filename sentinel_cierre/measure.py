"""Analyze supplied measurements without certifying their provenance. No instrument IO."""
import argparse,csv,json,math,hashlib
from collections import defaultdict
from pathlib import Path
from lab_sentinel.radio import wilson,qtile

def rows(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def number(value):
    v=float(value)
    if not math.isfinite(v):raise ValueError('non-finite number')
    return v

def bit(v):
    if v not in ('0','1'):raise ValueError('expected 0/1')
    return int(v)

def rf(data):
    groups=defaultdict(list);ids=set()
    for r in data:
        key=(r['run_id'],r['stratum'],r['attempt_id'])
        if not all(key) or key in ids:raise ValueError('empty or duplicate attempt ID')
        ids.add(key);ok=bit(r['ack_valid']);rx=bit(r['destination_received'])
        if ok and not rx:raise ValueError('ACK without destination receipt')
        if ok:
            if not r['rtt_ms']:raise ValueError('valid ACK needs same-clock RTT')
            t=number(r['rtt_ms']);
            if t<0:raise ValueError('negative RTT')
        else:
            if r['rtt_ms']:raise ValueError('RTT only for confirmed ACK')
            t=None
        for col in ('rssi_dbm','snr_db'):
            if r[col]:number(r[col])
        groups[key[:2]].append((ok,rx,t,r))
    out=[]
    for (run_id,stratum),v in groups.items():
        n=len(v);k=sum(a[0] for a in v);lo,hi=wilson(k,n);times=[a[2] for a in v if a[2] is not None];p95=qtile(times,.95)
        rss=[number(a[3]['rssi_dbm']) for a in v if a[3]['rssi_dbm']];snr=[number(a[3]['snr_db']) for a in v if a[3]['snr_db']]
        out.append(dict(run_id=run_id,stratum=stratum,n=n,confirmed=k,received=sum(a[1] for a in v),pdr_pct=k/n*100,
            wilson_low_pct=lo,wilson_high_pct=hi,p95_ms=p95,on_time_pct=100*sum(t<2500 for t in times)/n,
            median_rssi_dbm=qtile(rss,.5),median_snr_db=qtile(snr,.5),illustrative_gate=bool(n>=150 and lo>=95 and p95 is not None and p95<2500)))
    return out

def energy(data):
    if len(data)<2:raise ValueError('at least two time samples')
    samples=[]
    for r in data:
        t,i,v=(number(r[k]) for k in ('time_s','current_mA','voltage_V'))
        if t<0 or i<0 or v<0:raise ValueError('negative input')
        if samples and t<=samples[-1][0]:raise ValueError('timestamps must strictly increase')
        samples.append((t,i,v))
    q=e=0.
    for (t0,i0,v0),(t1,i1,v1) in zip(samples,samples[1:]):
        dt=t1-t0;q+=(i0+i1)/2*dt/3600;e+=(i0*v0+i1*v1)/2*dt/3600000
    duration=samples[-1][0]-samples[0][0]
    return dict(samples=len(samples),duration_s=duration,charge_mAh=q,energy_Wh=e,average_current_mA=q*3600/duration,
                min_voltage_V=min(a[2] for a in samples),complete_discharge_not_verified=True)

def detector(data,threshold):
    if not 0<=threshold<=1:raise ValueError('threshold outside [0,1]')
    ids=set();tp=fp=tn=fn=0
    for r in data:
        key=(r['group_id'],r['trial_id'])
        if not all(key) or key in ids:raise ValueError('empty or duplicate trial ID')
        ids.add(key);gt=bit(r['ground_truth']);s=number(r['score'])
        if not 0<=s<=1:raise ValueError('score outside [0,1]')
        pred=s>=threshold
        if gt and pred:tp+=1
        elif not gt and pred:fp+=1
        elif gt:fn+=1
        else:tn+=1
    div=lambda a,b:a/b if b else None
    return dict(n=len(data),groups=len(set(k[0] for k in ids)),threshold=threshold,tp=tp,fp=fp,tn=tn,fn=fn,
                sensitivity=div(tp,tp+fn),specificity=div(tn,tn+fp),precision=div(tp,tp+fp),f1=div(2*tp,2*tp+fp+fn))

def main():
    p=argparse.ArgumentParser();p.add_argument('experiment',choices=['E05','S01','E06']);p.add_argument('csv',type=Path);p.add_argument('--threshold',type=float);p.add_argument('--source',choices=['synthetic','supplied'],required=True);p.add_argument('--authorization-ref');a=p.parse_args()
    if a.experiment=='E06' and a.source=='supplied' and not a.authorization_ref: p.error('E06 supplied data require a local approval reference; tool cannot verify approval')
    if a.experiment=='E06' and a.threshold is None:p.error('threshold required; preregister on separate validation set')
    d=rows(a.csv)
    if not d:raise SystemExit('No records: template remains PEND')
    results=rf(d) if a.experiment=='E05' else energy(d) if a.experiment=='S01' else detector(d,a.threshold)
    print(json.dumps(dict(experiment=a.experiment,source='SYNTHETIC' if a.source=='synthetic' else 'SUPPLIED_NOT_INDEPENDENTLY_VERIFIED',
      source_sha256=hashlib.sha256(a.csv.read_bytes()).hexdigest(),results=results),indent=2,allow_nan=False))
if __name__=='__main__':main()
