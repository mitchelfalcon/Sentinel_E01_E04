"""Banco sintético de métricas, no IA entrenada ni señales humanas; 100 + 100."""
import random
from common import write_csv, dump_json, wilson

def simulate(seed=20261204):
    rng=random.Random(seed);rows=[]
    for y in (0,1):
        for i in range(100):
            # Puntuaciones arbitrarias que se solapan; NO estimación de eficacia.
            score=min(1,max(0,rng.gauss(.72 if y else .28,.22)))
            pred=int(score>=.5);rows.append(dict(event_id=len(rows)+1,label=y,score=round(score,8),predicted=pred,threshold=.5,seed=seed,evidence='MOD',source='puntajes_artificiales_sin_personas'))
    return rows

def metrics(rows):
    tp=sum(r['label']==1 and r['predicted']==1 for r in rows);fn=sum(r['label']==1 and r['predicted']==0 for r in rows);fp=sum(r['label']==0 and r['predicted']==1 for r in rows);tn=sum(r['label']==0 and r['predicted']==0 for r in rows)
    return dict(TP=tp,FN=fn,FP=fp,TN=tn,sensitivity=tp/(tp+fn),specificity=tn/(tn+fp),fpr=fp/(fp+tn),precision=tp/(tp+fp) if tp+fp else None,fpr_wilson=wilson(fp,fp+tn),warning='SOLO SINTETICO; E06 real PEND')

def main():
    rows=simulate();write_csv('data/simulados/sentinel_07_detector_E06_sintetico_200.csv',rows);dump_json('evidence/E06_sintetico.json',metrics(rows))
if __name__=='__main__':main()
