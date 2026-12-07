"""G04: finite FIFO queue and ideal failover under synthetic load."""
from collections import deque
from random import Random
from sentinel.g_simulation_utils import (PROVENANCE, require, number, integer, values, pct, quantile, write_csv, write_json, svg_lines)


def validate(c):
    integer(c['seed'], 'seed', 0, 2**63-1)
    integer(c['replications'], 'replications', 1, 100)
    number(c['horizon_s'], 'horizon_s', 0.01, 3600)
    values(c['arrival_rates_per_s'], 'arrival_rates_per_s', 0.001, 100)
    number(c['outage_fraction'], 'outage_fraction', 0, 1)
    number(c['hop_service_s'], 'hop_service_s', 0.000001, 60)
    number(c['failed_ack_wait_s'], 'failed_ack_wait_s', 0, 60)
    for k in ('primary_hop_success_probability','backup_hop_success_probability'):
        number(c[k], k, 0, 1)
    integer(c['max_attempts'], 'max_attempts', 1, 10)
    integer(c['queue_capacity_including_service'], 'queue_capacity_including_service', 1, 100000)
    number(c['deadline_s'], 'deadline_s', 0.000001, 3600)
    require(c['policies'] and len(set(c['policies'])) == len(c['policies']) and set(c['policies']) <= {'fixed_primary','ideal_failover'}, 'Unsupported or repeated policy')
    require(c['replications']*c['horizon_s']*sum(c['arrival_rates_per_s'])*len(c['policies']) <= 300000, 'Too many expected events; reduce scope')


def arrivals(c, rate, seed):
    rng = Random(seed)
    t = 0.0
    packets = []
    while True:
        t += rng.expovariate(rate)
        if t >= c['horizon_s']:
            break
        packets.append((t, [(rng.random(),rng.random()) for _ in range(c['max_attempts'])]))
    return packets


def simulate_packets(c, packets, policy, rate, rep, seed):
    completions = deque()
    available = 0.0
    outage = c['horizon_s'] * c['outage_fraction']
    rows = []
    for pid, (arrival, draws) in enumerate(packets, 1):
        while completions and completions[0] <= arrival:
            completions.popleft()
        queue_before = len(completions)
        delivered = False
        start = end = None
        attempts = 0
        routes = []
        if queue_before >= c['queue_capacity_including_service']:
            status = 'queue_full'
        else:
            start = max(arrival, available)
            end = start
            for u1,u2 in draws:
                primary_down = end >= outage
                backup = primary_down and policy == 'ideal_failover'
                routes.append('A>D>C' if backup else 'A>B>C')
                p = c['backup_hop_success_probability'] if backup else c['primary_hop_success_probability']
                delivered = (backup or not primary_down) and u1 < p and u2 < p
                attempts += 1
                end += 2*c['hop_service_s']
                if delivered:
                    break
                end += c['failed_ack_wait_s']
            available = end
            completions.append(end)
            status = 'delivered' if delivered else 'attempts_exhausted'
        latency = end-arrival if delivered else None
        rows.append(dict(rate_per_s=rate, policy=policy, replication=rep, seed=seed,
                         packet_id=pid, arrival_s=arrival, queue_before=queue_before,
                         service_start_s=start, completed_s=end, attempts=attempts,
                         routes=';'.join(routes), arrival_after_outage=int(arrival>=outage),
                         status=status, delivered=int(delivered),
                         latency_s=latency, on_time=int(delivered and latency<=c['deadline_s'])))
    return rows


def metrics(rows):
    total = len(rows)
    delivered = sum(r['delivered'] for r in rows)
    on_time = sum(r['on_time'] for r in rows)
    after = [r for r in rows if r['arrival_after_outage']]
    p95 = quantile([1000*r['latency_s'] for r in rows if r['delivered']], .95)
    return dict(offered=total, delivered=delivered, on_time=on_time,
                queue_dropped=sum(r['status']=='queue_full' for r in rows),
                exhausted=sum(r['status']=='attempts_exhausted' for r in rows),
                attempts=sum(r['attempts'] for r in rows),
                pdr_pct=pct(delivered,total), on_time_pct=pct(on_time,total),
                post_outage_pdr_pct=pct(sum(r['delivered'] for r in after),len(after)),
                delivered_p95_ms=round(p95,6) if p95 is not None else None,
                max_queue_before=max((r['queue_before'] for r in rows), default=0))


def run(c, out):
    validate(c)
    events, rep_rows, summary = [], [], []
    for i, rate in enumerate(c['arrival_rates_per_s']):
        by_policy = {p: [] for p in c['policies']}
        for rep in range(c['replications']):
            seed = c['seed'] + i*10000 + rep
            packets = arrivals(c, rate, seed)
            for policy in c['policies']:
                rows = simulate_packets(c, packets, policy, rate, rep, seed)
                events.extend(rows)
                by_policy[policy].extend(rows)
                rep_rows.append(dict(rate_per_s=rate,policy=policy,replication=rep,seed=seed,**metrics(rows)))
        for policy, rows in by_policy.items():
            summary.append(dict(rate_per_s=rate,policy=policy,replications=c['replications'],**metrics(rows)))
    require(bool(events), 'No arrivals generated; increase horizon or arrival rate')
    write_csv(out/'events.csv',events)
    write_csv(out/'replications.csv',rep_rows)
    write_csv(out/'metrics.csv',summary)
    write_json(out/'summary.json', {'provenance':PROVENANCE,'model':'G04_FIFO_IDEAL_FAILOVER','metrics':summary})
    for col, name, label in [('pdr_pct','pdr','PDR eventual (%)'),('on_time_pct','on_time','Entregas dentro del plazo (%)')]:
        svg_lines(out/f'{name}.svg', f'G04 | {label}', 'Alertas ofrecidas por segundo',label,[(p,[(r['rate_per_s'],r[col]) for r in summary if r['policy']==p]) for p in c['policies']])
    return summary
