"""Nuevo barrido Bernoulli. Probabilidades asumidas del resumen E04-S histórico."""
import random
from common import write_csv, summary
PARAMS={0.1:(1,.95),.5:(.99,.93),1:(.98,.82),2.5:(.925,.64),5:(.84,.355)}
def simulate(seed=20261123):
    rng=random.Random(seed);rows=[]
    for d,ps in PARAMS.items():
        for condition,p in zip(('LOS','NLOS'),ps):
            for i in range(1,201):
                rows.append(dict(distance_km=d,condition=condition,seq_id=i,p_assumed=p,delivered=int(rng.random()<p),seed=seed,evidence='MOD',model='nuevo_Bernoulli_no_original'))
    return rows

def main():
    rows=simulate();write_csv('data/simulados/sentinel_03_sensibilidad_E04S_2000_eventos.csv',rows)
    groups=[]
    for d in PARAMS:
        for condition in ('LOS','NLOS'):
            sub=[r for r in rows if r['distance_km']==d and r['condition']==condition];groups.append(dict(distance_km=d,condition=condition,p_assumed=sub[0]['p_assumed'],**summary(sub)))
    write_csv('data/simulados/E04S_resumen_nuevo.csv',groups);print('E04-S nuevo:',len(rows),'eventos')
if __name__=='__main__':main()
