"""Analiza CSV real sin alterar originales. Una fila por intento, duplicados idénticos se deduplican."""
import argparse,csv,sys,math
from collections import defaultdict
from common import ROOT,write_csv,summary

def analyze(rows):
    unique={}
    for r in rows:
        keys=('campaign_id','site_id','condition','distance_m','route','config_id','tx_node','seq_id')
        if any(not r.get(k,'').strip() for k in keys):raise ValueError('Campos de identificación incompletos')
        if r.get('delivered') not in ('0','1'):raise ValueError('delivered debe ser 0 o 1 (ACK final válido)')
        if not math.isfinite(float(r['distance_m'])) or float(r['distance_m'])<=0:raise ValueError('Distancia positiva')
        if r['delivered']=='1' and (not r.get('ack_rtt_ms') or not math.isfinite(float(r['ack_rtt_ms'])) or float(r['ack_rtt_ms'])<0):raise ValueError('ACK entregado requiere RTT final válido')
        key=tuple(r[k] for k in keys)
        if key in unique and unique[key]!=r:raise ValueError('Duplicado conflictivo: conciliar antes del análisis')
        unique[key]=r
    groups=defaultdict(list)
    for r in unique.values():groups[tuple(r[k] for k in ('campaign_id','site_id','condition','distance_m','route','config_id'))].append(dict(delivered=int(r['delivered']),latency_ms=r.get('ack_rtt_ms','')))
    out=[]
    for key,rs in groups.items():
        s=summary(rs);out.append(dict(zip(('campaign_id','site_id','condition','distance_m','route','config_id'),key),**s,n_suficiente=s['n']>=150,meta_pdr_ic=s['wilson_low_pct']>=95,meta_p95=bool(s['p95_ms']!='' and s['p95_ms']<2500),evidence='OBS_RF_APORTADO_NO_AUDITADO'))
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('csv');a=p.parse_args()
    with open(a.csv,encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    if not rows:print('PEND: CSV sin mediciones. No se calculan resultados.');return
    out=analyze(rows);write_csv('evidence/E05_resumen_aportado.csv',out);print('Condiciones:',len(out),'(requiere revisión independiente)')
if __name__=='__main__':main()
