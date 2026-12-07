"""G06: synthetic score threshold and end-to-end transport sensitivity."""
import math
from random import Random
from sentinel.g_simulation_utils import (PROVENANCE, require, integer, number, values, pct, quantile, write_csv, write_json, svg_lines)


def validate(c):
    integer(c['seed'],'seed',0,2**63-1)
    integer(c['replications'],'replications',1,100)
    integer(c['windows_per_replication'],'windows_per_replication',1,100000)
    require(c['replications']*c['windows_per_replication']<=500000,'Too many synthetic windows')
    number(c['synthetic_positive_prevalence'],'synthetic_positive_prevalence',0,1)
    for k in ('positive_score_beta','negative_score_beta'):
        require(isinstance(c[k],list) and len(c[k])==2,f'{k}: expected [alpha, beta]')
        for v in c[k]: number(v,k,0.01,1000)
    values(c['thresholds'],'thresholds',0,1)
    number(c['processing_s'],'processing_s',0,3600)
    number(c['deadline_s'],'deadline_s',0.000001,3600)
    require(isinstance(c['transport_scenarios'],dict) and 0<len(c['transport_scenarios'])<=4,'Provide 1-4 transport scenarios')
    for s in c['transport_scenarios'].values():
        number(s['delivery_probability'],'delivery_probability',0,1)
        number(s['latency_median_s'],'latency_median_s',0.000001,3600)
        number(s['lognormal_sigma'],'lognormal_sigma',0,3)


def windows(c,rep):
    seed=c['seed']+rep
    rng=Random(seed)
    rows=[]
    for i in range(c['windows_per_replication']):
        label=int(rng.random()<c['synthetic_positive_prevalence'])
        score=rng.betavariate(*(c['positive_score_beta'] if label else c['negative_score_beta']))
        rows.append(dict(replication=rep,seed=seed,window_id=i+1,label=label,score=score,transport_u=rng.random(),latency_z=rng.gauss(0,1)))
    return rows


def counts(c,rows,threshold,scenario):
    result=dict(tp=0,fp=0,tn=0,fn=0,delivered_true=0,delivered_false=0,on_time_true=0,on_time_false=0)
    latencies=[]
    for r in rows:
        positive=r['label']==1
        prediction=r['score']>=threshold
        result['tp' if positive and prediction else 'fp' if prediction else 'fn' if positive else 'tn']+=1
        if prediction and r['transport_u']<scenario['delivery_probability']:
            latency=c['processing_s']+scenario['latency_median_s']*math.exp(scenario['lognormal_sigma']*r['latency_z'])
            suffix='true' if positive else 'false'
            result['delivered_'+suffix]+=1
            if latency<=c['deadline_s']:
                result['on_time_'+suffix]+=1
            if positive:
                latencies.append(latency*1000)
    return result,latencies


def metrics(k,latencies):
    pos=k['tp']+k['fn']; neg=k['tn']+k['fp']
    return dict(**k,windows=pos+neg,positive_windows=pos,negative_windows=neg,
                detector_recall_pct=pct(k['tp'],pos),detector_precision_pct=pct(k['tp'],k['tp']+k['fp']),
                detector_fpr_pct=pct(k['fp'],neg),end_to_end_on_time_recall_pct=pct(k['on_time_true'],pos),
                delivered_false_per_1000_negative=1000*k['delivered_false']/neg if neg else None,
                delivered_true_p95_ms=quantile(latencies,.95),missed_by_threshold=k['fn'],
                missed_by_transport=k['tp']-k['delivered_true'],late_true=k['delivered_true']-k['on_time_true'])


def run(c,out):
    validate(c)
    events=[]; rep_rows=[]; summary=[]
    groups=[]
    for rep in range(c['replications']):
        rows=windows(c,rep); events.extend(rows); groups.append(rows)
    for threshold in c['thresholds']:
        for name,s in c['transport_scenarios'].items():
            pooled=None; delays=[]
            for rep,rows in enumerate(groups):
                k,latencies=counts(c,rows,threshold,s)
                rep_rows.append(dict(threshold=threshold,scenario=name,replication=rep,seed=c['seed']+rep,**metrics(k,latencies)))
                if pooled is None: pooled={key:0 for key in k}
                for key,value in k.items(): pooled[key]+=value
                delays.extend(latencies)
            summary.append(dict(threshold=threshold,scenario=name,replications=c['replications'],**metrics(pooled,delays)))
    write_csv(out/'synthetic_windows.csv',events); write_csv(out/'replications.csv',rep_rows); write_csv(out/'metrics.csv',summary)
    write_json(out/'summary.json',{'provenance':PROVENANCE,'model':'G06_SYNTHETIC_ALERT_CHAIN','metrics':summary})
    svg_lines(out/'on_time_recall.svg','G06 | Sensibilidad de la cadena de alerta','Umbral del puntaje','Recall extremo a extremo en plazo (%)',[(s,[(r['threshold'],r['end_to_end_on_time_recall_pct']) for r in summary if r['scenario']==s]) for s in c['transport_scenarios']])
    ymax=max((r['delivered_false_per_1000_negative'] or 0) for r in summary)*1.1
    svg_lines(out/'false_alerts.svg','G06 | Falsas alertas entregadas','Umbral del puntaje','Falsas entregas / 1000 ventanas negativas',[(s,[(r['threshold'],r['delivered_false_per_1000_negative']) for r in summary if r['scenario']==s]) for s in c['transport_scenarios']],ymax=ymax)
    return summary
