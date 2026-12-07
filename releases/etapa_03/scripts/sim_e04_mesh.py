"""Nuevo modelo didáctico discreto; NO es el código/eventos históricos. Semilla 42."""
import random
from common import write_csv, summary, dump_json

def simulate(seed=42):
    rng=random.Random(seed); rows=[]
    # Conmutación planificada tras 50 eventos. Sin inferir tiempo de recuperación RF.
    for seq in range(1,101):
        alt=seq>50; route='A-D-C' if alt else 'A-B-C'
        # Probabilidades por ruta tomadas como supuestos del resumen histórico 49/50,48/50.
        prob=.96 if alt else .98
        ok=int(rng.random()<prob)
        # Dos saltos, tiempos triangulares independientes + procesamiento final hipotético.
        t1=rng.triangular(8,36,17);t2=rng.triangular(8,36,17); proc=rng.uniform(2,9)
        lat=round(t1+t2+proc,4) if ok else ''
        rows.append(dict(seq_id=seq,route=route,phase='alternativa' if alt else 'principal',primary_available=int(not alt),p_assumed=prob,delivered=ok,latency_ms=lat,seed=seed,evidence='MOD',model='nuevo_v1_no_original'))
    return rows

def main():
    rows=simulate(); write_csv('data/simulados/sentinel_02_simulacion_E04_100_paquetes.csv',rows)
    result={'modelo':'nuevo_v1_no_original','global':summary(rows),'por_ruta':{r:summary([x for x in rows if x['route']==r]) for r in ('A-B-C','A-D-C')},'referencia_historica':{'n':100,'delivered':97,'p50_ms':44.96,'p95_ms':67.48,'seed':42}}
    dump_json('evidence/E04_modelo_nuevo.json',result); print('E04 nuevo',result['global'])
if __name__=='__main__':main()
