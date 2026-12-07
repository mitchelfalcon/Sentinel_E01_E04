"""MOD: graph routing + existing RF-MH kernel, no real network or radio."""
import csv,json,math,random,hashlib
from pathlib import Path
from collections import deque
from lab_sentinel import radio

NODES = {'A':(0,0),'B':(1.25,0.25),'D':(1.25,-0.35),'C':(2.5,0)}
LINKS = [('A','B'),('B','C'),('A','D'),('D','C'),('B','D')]
SEED=8082026
N=500
FAIL_AFTER=250
RECOVERY_MS=80.0
DEADLINE_MS=2500.0

# Equal-cost minimum hop routes; lexical tie break for deterministic choice.
def route(nodes,links,source='A',target='C',failed=()):
    if source in failed or target in failed: return None
    adj={n:[] for n in nodes if n not in failed}
    for a,b in links:
        if a in adj and b in adj: adj[a].append(b);adj[b].append(a)
    q=deque([(source,)]);seen={source}
    while q:
        p=q.popleft()
        if p[-1]==target:return p
        for n in sorted(adj[p[-1]]):
            if n not in seen: seen.add(n);q.append(p+(n,))
    return None

def edge_rng(trial,a,b,condition):
    # Common random numbers per edge/trial across routing and ACK-size variants.
    key=f'{SEED}:{condition}:{trial}:{min(a,b)}:{max(a,b)}'.encode()
    return random.Random(int.from_bytes(hashlib.sha256(key).digest()[:8],'big'))

def simulate_event(c,condition,trial,policy,ack_bytes):
    failed={'B'} if trial>FAIL_AFTER else set()
    p=route(NODES,LINKS,failed=failed) if policy=='adaptive' else ('A','B','C')
    elapsed=RECOVERY_MS if policy=='adaptive' and trial==FAIL_AFTER+1 and p else 0.0
    charge=0.; tx=acks=done=dup=0
    failure=''; actual_path=['A']; payload=False
    if not p: failure='no_route'
    else:
        for a,b in zip(p,p[1:]):
            if a in failed or b in failed:
                failure='node_unavailable';break
            d=math.dist(NODES[a],NODES[b]); r=radio.one_packet(c,condition,d,1,edge_rng(trial,a,b,condition))
            elapsed+=r['elapsed_ms'];tx+=r['tx_attempts'];acks+=r['ack_tx'];dup+=r['duplicate_receptions']
            td=radio.airtime_ms(c,21)*r['tx_attempts']; ta=radio.airtime_ms(c,ack_bytes)*r['ack_tx'];tw=max(0,r['elapsed_ms']-td)
            # Illustrative incremental charge across sender and receiver, no idle lifetime.
            charge+=(100*td+15*tw+15*td+100*ta)/3600000
            if b=='C':payload=bool(r['final_payload_received'])
            if not r['confirmed']:failure='link_not_confirmed';break
            done+=1;actual_path.append(b)
    ok=bool(p and done==len(p)-1)
    return dict(condition=condition,policy=policy,ack_bytes=ack_bytes,trial=trial,phase='post' if failed else 'pre',
                route_planned='>'.join(p or ()),route_confirmed='>'.join(actual_path),confirmed=int(ok),destination_payload=int(payload),
                on_time=int(ok and elapsed<DEADLINE_MS),elapsed_ms=round(elapsed,6),data_tx=tx,ack_tx=acks,duplicates=dup,
                modeled_network_charge_mAh=round(charge,9),failure=failure)

def load_config():
    p=Path(radio.__file__).with_name('radio_config.json'); c=json.loads(p.read_text(encoding='utf-8'))
    if c['payload_bytes']!=21: raise ValueError('Reference payload must be 21 bytes for this model')
    return c

def run(config=None):
    base=load_config() if config is None else dict(config)
    rows=[];metrics=[]
    for condition in ('LOS','NLOS'):
        for policy in ('fixed','adaptive'):
            for ack_bytes in (10,12):
                c={**base,'ack_bytes':ack_bytes}; radio.validate(c)
                batch=[simulate_event(c,condition,i,policy,ack_bytes) for i in range(1,N+1)];rows.extend(batch)
                for phase in ('all','pre','post'):
                    v=[r for r in batch if phase=='all' or r['phase']==phase];n=len(v);k=sum(r['confirmed'] for r in v)
                    low,high=radio.wilson(k,n);lat=[r['elapsed_ms'] for r in v if r['confirmed']]
                    metrics.append(dict(condition=condition,policy=policy,ack_bytes=ack_bytes,phase=phase,n=n,confirmed=k,
                        pdr_pct=100*k/n,wilson_low_pct=low,wilson_high_pct=high,on_time_pct=100*sum(r['on_time'] for r in v)/n,
                        p95_ms=radio.qtile(lat,.95),mean_network_charge_mAh=sum(r['modeled_network_charge_mAh'] for r in v)/n))
    return rows,metrics
