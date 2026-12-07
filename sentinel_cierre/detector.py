"""MOD: synthetic scores coupled to draws from virtual mesh transport."""
import random

SEED=9082026
N=40000
PREVALENCE=.02
PROCESS_MS=150
DEADLINE_MS=2500

def ratio(a,b): return a/b if b else None

def classification(items,threshold):
    tp=fp=tn=fn=0; timely=delivered_true=delivered_false=0
    for r in items:
        positive=r['truth']==1; predicted=r['score']>=threshold
        if positive and predicted:
            tp+=1;delivered_true+=r['confirmed'];timely+=int(r['confirmed'] and r['latency_ms']+PROCESS_MS<DEADLINE_MS)
        elif not positive and predicted:fp+=1;delivered_false+=r['confirmed']
        elif positive:fn+=1
        else:tn+=1
    return dict(n=len(items),tp=tp,fp=fp,tn=tn,fn=fn,sensitivity=ratio(tp,tp+fn),specificity=ratio(tn,tn+fp),
                precision=ratio(tp,tp+fp),f1=ratio(2*tp,2*tp+fp+fn),fpr=ratio(fp,fp+tn),
                timely_true_recall=ratio(timely,tp+fn),delivered_true=delivered_true,delivered_false=delivered_false)

def run(mesh_rows):
    rng=random.Random(SEED); windows=[]
    for _ in range(N):
        truth=int(rng.random()<PREVALENCE); score=rng.betavariate(5,2) if truth else rng.betavariate(2,5)
        windows.append((truth,score,rng.random()))
    metrics=[]
    for condition in ('LOS','NLOS'):
        for policy in ('fixed','adaptive'):
            v=[r for r in mesh_rows if r['condition']==condition and r['policy']==policy and r['ack_bytes']==12 and r['phase']=='post']
            items=[]
            for truth,score,u in windows:
                r=v[int(u*len(v))];items.append(dict(truth=truth,score=score,confirmed=r['confirmed'],latency_ms=r['elapsed_ms']))
            for threshold in (.3,.4,.5,.6,.7,.8):
                metrics.append(dict(condition=condition,policy=policy,phase='post',ack_bytes=12,threshold=threshold,**classification(items,threshold)))
    return metrics
