"""Exploratory link-budget + stop-and-wait multi-hop Monte Carlo, not a PHY emulator."""
from __future__ import annotations
import math
import random

PROVENANCE = 'SIMULACION_EXPLORATORIA_NO_RF_NO_HARDWARE'

def validate(c):
    limits = {'seed':(0,2**63-1),'trials_per_scenario':(1,10000),'frequency_mhz':(100,10000),
              'bandwidth_hz':(1000,1000000),'spreading_factor':(7,12),'coding_rate_offset':(1,4),
              'preamble_symbols':(6,100),'payload_bytes':(1,255),'ack_bytes':(1,255),
              'tx_dbm':(-30,30),'antenna_gain_db_each':(-20,30),'system_loss_db':(0,50),
              'noise_figure_db':(0,25),'snr_threshold_db':(-30,20),'fast_variation_std_db':(0,30),
              'max_attempts_per_hop':(1,10),'turnaround_ms':(0,10000),'ack_timeout_ms':(0,10000),
              'retry_gap_ms':(0,10000),'deadline_ms':(1,60000)}
    for k,(lo,hi) in limits.items():
        x=c[k]
        if type(x) not in (int,float) or not math.isfinite(x) or not lo<=x<=hi: raise ValueError(k)
    for k in ('seed','trials_per_scenario','spreading_factor','coding_rate_offset','preamble_symbols','payload_bytes','ack_bytes','max_attempts_per_hop'):
        if type(c[k]) is not int: raise ValueError(k)
    for k,lo,hi in [('path_loss_exponent',1,6),('shadow_std_db',0,30)]:
        if set(c[k])!={'LOS','NLOS'} or any(type(x) not in (int,float) or not math.isfinite(x) or not lo<=x<=hi for x in c[k].values()): raise ValueError(k)
    for k,lo,hi in [('distances_km',0.01,100),('hop_counts',1,8)]:
        x=c[k]
        if not isinstance(x,list) or not 1<=len(x)<=20 or any(type(v) not in (int,float) or not math.isfinite(v) or not lo<=v<=hi for v in x) or len(set(x))!=len(x): raise ValueError(k)
    if any(type(v) is not int for v in c['hop_counts']): raise ValueError('hop_counts')
    if c['ack_timeout_ms'] < c['turnaround_ms']+airtime_ms(c,c['ack_bytes']): raise ValueError('ACK timeout shorter than modeled ACK')
    if c['trials_per_scenario']*len(c['distances_km'])*len(c['hop_counts'])*2>500000: raise ValueError('Too many trials')
    return c

def fspl_db(f_mhz,d_km):
    if f_mhz<=0 or d_km<=0: raise ValueError('Positive frequency and distance required')
    return 32.44+20*math.log10(f_mhz)+20*math.log10(d_km)

def path_loss_db(f_mhz,d_km,n):
    # Free-space reference at 1 m, log-distance beyond the reference.
    return fspl_db(f_mhz,0.001)+10*n*math.log10(max(d_km,0.001)/0.001)

def sensitivity_dbm(c):
    return -174+10*math.log10(c['bandwidth_hz'])+c['noise_figure_db']+c['snr_threshold_db']

def airtime_ms(c, payload_bytes):
    """LoRa explicit header, CRC on, DE on if symbol time >=16 ms."""
    sf=c['spreading_factor']; ts=2**sf/c['bandwidth_hz']; de=int(ts>=0.016)
    num=8*payload_bytes-4*sf+28+16
    den=4*(sf-2*de)
    payload_symbols=8+max(math.ceil(num/den)*(c['coding_rate_offset']+4),0)
    return (c['preamble_symbols']+4.25+payload_symbols)*ts*1000

def qtile(values,q):
    if not values: return None
    v=sorted(values); i=(len(v)-1)*q; l=math.floor(i); h=math.ceil(i)
    return v[l]+(v[h]-v[l])*(i-l)

def wilson(k,n):
    z=1.959963984540054; p=k/n; den=1+z*z/n
    mid=(p+z*z/(2*n))/den; half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,mid-half)*100,min(1,mid+half)*100

def one_packet(c,condition,distance,hops,rng):
    # Independent log-normal shadowing per hop, held fixed over retries for this packet.
    # ACK and data share that shadowing. Independent fast variation on each direction.
    rx=c['tx_dbm']+2*c['antenna_gain_db_each']-c['system_loss_db']-path_loss_db(c['frequency_mhz'],distance/hops,c['path_loss_exponent'][condition])
    floor=sensitivity_dbm(c); data=airtime_ms(c,c['payload_bytes']); ack=airtime_ms(c,c['ack_bytes'])
    elapsed=0.0; transmissions=0; acks=0; completed_hops=0; duplicate_receptions=0; final_payload_received=False
    for hop in range(hops):
        shadow=rng.gauss(0,c['shadow_std_db'][condition]); received=False; confirmed=False
        for attempt in range(c['max_attempts_per_hop']):
            transmissions+=1; elapsed+=data
            good=rx+shadow+rng.gauss(0,c['fast_variation_std_db'])>=floor
            if good:
                duplicate_receptions+=int(received); received=True; acks+=1
                if hop==hops-1: final_payload_received=True
                ack_good=rx+shadow+rng.gauss(0,c['fast_variation_std_db'])>=floor
                if ack_good:
                    elapsed+=c['turnaround_ms']+ack; confirmed=True; completed_hops+=1; break
            elapsed+=c['ack_timeout_ms']
            if attempt+1<c['max_attempts_per_hop']: elapsed+=c['retry_gap_ms']
        if not confirmed: break
    delivered=completed_hops==hops
    return {'confirmed':int(delivered),'final_payload_received':int(final_payload_received),
            'elapsed_ms':round(elapsed,6),'tx_attempts':transmissions,'ack_tx':acks,
            'completed_hops':completed_hops,'duplicate_receptions':duplicate_receptions,
            'on_time_confirmed':int(delivered and elapsed<=c['deadline_ms'])}

def run(c):
    validate(c); rows=[]; events=[]
    # Separate stable seeds per scenario; no Python process-randomized hash.
    for i,condition in enumerate(('LOS','NLOS')):
        for j,d in enumerate(c['distances_km']):
            for h in c['hop_counts']:
                seed=c['seed']+i*100000+j*100+h; rng=random.Random(seed)
                batch=[one_packet(c,condition,d,h,rng) for _ in range(c['trials_per_scenario'])]
                for k,r in enumerate(batch,1): events.append({'condition':condition,'distance_km':d,'hops':h,'scenario_seed':seed,'trial':k,**r})
                n=len(batch); k=sum(r['confirmed'] for r in batch); low,high=wilson(k,n)
                lat=[r['elapsed_ms'] for r in batch if r['confirmed']]
                rows.append({'condition':condition,'distance_km':d,'hops':h,'n':n,'confirmed':k,'pdr_confirmed_pct':round(100*k/n,4),
                  'payload_received_pct':round(100*sum(r['final_payload_received'] for r in batch)/n,4),
                  'wilson_low_pct':round(low,4),'wilson_high_pct':round(high,4),
                  'on_time_pct':round(100*sum(r['on_time_confirmed'] for r in batch)/n,4),
                  'p50_ms':qtile(lat,.5),'p95_ms':qtile(lat,.95),'mean_data_tx':sum(r['tx_attempts'] for r in batch)/n,
                  'median_rx_link_dbm':round(c['tx_dbm']+2*c['antenna_gain_db_each']-c['system_loss_db']-path_loss_db(c['frequency_mhz'],d/h,c['path_loss_exponent'][condition]),4),
                  'sensitivity_assumed_dbm':round(sensitivity_dbm(c),4)})
    return rows,events
