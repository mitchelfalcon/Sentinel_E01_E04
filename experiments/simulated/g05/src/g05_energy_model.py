"""G05: Monte Carlo charge budget; not a measured battery/discharge model."""
from random import Random
from statistics import mean
from sentinel.g_simulation_utils import (PROVENANCE, require, integer, number, values, pct, quantile, write_csv, write_json, svg_lines)


def validate(c):
    integer(c['seed'],'seed',0,2**63-1)
    integer(c['replications'],'replications',1,1000)
    number(c['horizon_h'],'horizon_h',0.01,720)
    values(c['nominal_capacity_mAh'],'nominal_capacity_mAh',1,100000)
    values(c['events_per_day'],'events_per_day',0,2000)
    require(isinstance(c['profiles'],dict) and 0<len(c['profiles'])<=4,'Provide 1-4 idle profiles')
    for p,v in c['profiles'].items():
        require(isinstance(p,str) and p,'Invalid profile name')
        number(v,p,0.001,1000)
    for k,lo,hi in [('usable_capacity_fraction_range',0.001,1),('idle_current_factor_range',0.001,10)]:
        v=c[k]
        require(isinstance(v,list) and len(v)==2,f'{k}: expected [low, high]')
        number(v[0],k,lo,hi); number(v[1],k,v[0],hi)
    for state in ('process','tx','rx'):
        number(c[f'{state}_current_mA'],f'{state}_current_mA',0,10000)
        number(c[f'{state}_seconds'],f'{state}_seconds',0,3600)
    number(c['attempt_success_probability'],'attempt_success_probability',0,1)
    integer(c['max_attempts'],'max_attempts',1,10)
    require(c['replications']*c['horizon_h']/24*sum(c['events_per_day'])<=2000000,'Too many expected events')


def workload(c, rate, seed):
    rng=Random(seed)
    fraction=rng.uniform(*c['usable_capacity_fraction_range'])
    idle_factor=rng.uniform(*c['idle_current_factor_range'])
    t=0.0; count=attempts=success=0
    if rate>0:
        while True:
            t += rng.expovariate(rate/86400)
            if t >= c['horizon_h']*3600:
                break
            count += 1
            for _ in range(c['max_attempts']):
                attempts += 1
                if rng.random()<c['attempt_success_probability']:
                    success+=1
                    break
    return fraction,idle_factor,count,attempts,success


def charge(c, idle, events, attempts):
    proc_s=events*c['process_seconds']
    tx_s=attempts*c['tx_seconds']
    rx_s=attempts*c['rx_seconds']
    idle_s=c['horizon_h']*3600-proc_s-tx_s-rx_s
    require(idle_s>=0,'Active state time exceeds horizon; model nonoverlap assumption violated')
    parts={'idle_mAh':idle*idle_s/3600,'process_mAh':c['process_current_mA']*proc_s/3600,
           'tx_mAh':c['tx_current_mA']*tx_s/3600,'rx_mAh':c['rx_current_mA']*rx_s/3600}
    return parts,sum(parts.values())


def run(c,out):
    validate(c)
    rows=[]; summary=[]
    for i, rate in enumerate(c['events_per_day']):
        workloads=[workload(c,rate,c['seed']+i*10000+r) for r in range(c['replications'])]
        for capacity in c['nominal_capacity_mAh']:
            for profile,idle in c['profiles'].items():
                group=[]
                for rep,(fraction,factor,count,attempts,success) in enumerate(workloads):
                    parts,used=charge(c,idle*factor,count,attempts)
                    usable=capacity*fraction
                    lifetime=c['horizon_h']*usable/used if used>0 else None
                    row=dict(events_per_day=rate,nominal_capacity_mAh=capacity,profile=profile,replication=rep,seed=c['seed']+i*10000+rep,
                             usable_fraction=fraction,idle_factor=factor,events=count,attempts=attempts,successful_events=success,
                             usable_capacity_mAh=usable,**parts,charge_used_mAh=used,budget_sufficient=int(used<=usable),
                             autonomy_extrapolated_h=lifetime)
                    group.append(row); rows.append(row)
                lives=[r['autonomy_extrapolated_h'] for r in group if r['autonomy_extrapolated_h'] is not None]
                summary.append(dict(events_per_day=rate,nominal_capacity_mAh=capacity,profile=profile,replications=len(group),horizon_h=c['horizon_h'],
                    budget_sufficient_pct=pct(sum(r['budget_sufficient'] for r in group),len(group)),
                    mean_charge_mAh=mean(r['charge_used_mAh'] for r in group),
                    autonomy_p05_h=quantile(lives,.05),autonomy_p50_h=quantile(lives,.5),autonomy_p95_h=quantile(lives,.95),
                    success_pct=pct(sum(r['successful_events'] for r in group),sum(r['events'] for r in group))))
    write_csv(out/'replications.csv',rows); write_csv(out/'metrics.csv',summary)
    write_json(out/'summary.json',{'provenance':PROVENANCE,'model':'G05_CHARGE_BUDGET','metrics':summary})
    high=max(c['events_per_day'])
    svg_lines(out/'charge_budget.svg',f'G05 | Suficiencia de carga ({high:g} eventos/dia)', 'Capacidad nominal (mAh)','Replicas con carga suficiente (%)',[(p,[(r['nominal_capacity_mAh'],r['budget_sufficient_pct']) for r in summary if r['profile']==p and r['events_per_day']==high]) for p in c['profiles']])
    ymax=max(r['autonomy_p50_h'] or 0 for r in summary)*1.1
    svg_lines(out/'autonomy.svg',f'G05 | Autonomia extrapolada ({high:g} eventos/dia)','Capacidad nominal (mAh)','Mediana extrapolada (h)',[(p,[(r['nominal_capacity_mAh'],r['autonomy_p50_h']) for r in summary if r['profile']==p and r['events_per_day']==high]) for p in c['profiles']],ymax=ymax)
    return summary
