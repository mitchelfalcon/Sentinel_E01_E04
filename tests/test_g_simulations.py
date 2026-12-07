"""Independent regression checks for new exploratory models."""
import json
import math
import tempfile
import unittest
from pathlib import Path
from scripts import run_g_simulations as runner
from experiments.simulated.g04.src import g04_load_model as g04
from experiments.simulated.g05.src import g05_energy_model as g05
from experiments.simulated.g06.src import g06_alert_chain_model as g06
from sentinel.g_simulation_utils import quantile


def config(g):
    return json.loads((runner.ROOT/'experiments/simulated'/g/'config'/f'{g}_exploratory.json').read_text())


class TestGModels(unittest.TestCase):
    def test_g04_arrivals_reproducible(self):
        c=config('g04')
        self.assertEqual(g04.arrivals(c,4,42),g04.arrivals(c,4,42))

    def test_g04_failover_and_fixed_route(self):
        c=config('g04'); c.update(outage_fraction=0,primary_hop_success_probability=1,backup_hop_success_probability=1,max_attempts=1)
        packets=[(0.1,[(0,0)]),(0.2,[(0,0)])]
        fixed=g04.simulate_packets(c,packets,'fixed_primary',1,0,42)
        failover=g04.simulate_packets(c,packets,'ideal_failover',1,0,42)
        self.assertEqual(g04.metrics(fixed)['delivered'],0)
        self.assertEqual(g04.metrics(failover)['delivered'],2)
        self.assertTrue(all(r['routes']=='A>D>C' for r in failover))

    def test_g04_finite_queue(self):
        c=config('g04'); c.update(queue_capacity_including_service=1,primary_hop_success_probability=1)
        p=[(0.1,[(0,0)]*c['max_attempts']),(0.11,[(0,0)]*c['max_attempts'])]
        rows=g04.simulate_packets(c,p,'fixed_primary',1,0,42)
        m=g04.metrics(rows)
        self.assertEqual(m['offered'],m['delivered']+m['exhausted']+m['queue_dropped'])
        self.assertEqual(m['queue_dropped'],1)
        self.assertLessEqual(m['on_time'],m['delivered'])

    def test_g05_zero_workload(self):
        c=config('g05'); parts,q=g05.charge(c,2,0,0)
        self.assertAlmostEqual(q,144)
        self.assertEqual(parts['tx_mAh'],0)

    def test_g05_nonoverlapping_charge(self):
        c=config('g05'); c.update(horizon_h=1,process_seconds=10,process_current_mA=10,tx_seconds=10,tx_current_mA=20,rx_seconds=10,rx_current_mA=30)
        parts,q=g05.charge(c,1,1,1)
        self.assertAlmostEqual(q,(3570+100+200+300)/3600)
        self.assertAlmostEqual(sum(parts.values()),q)
        with self.assertRaises(ValueError): g05.charge(c,1,1000,1000)

    def test_g05_workload_deterministic(self):
        c=config('g05')
        self.assertEqual(g05.workload(c,120,42),g05.workload(c,120,42))

    def test_g06_confusion_and_transport(self):
        c=config('g06'); c.update(processing_s=0.1,deadline_s=1)
        rows=[{'label':1,'score':.9,'transport_u':.1,'latency_z':0},
              {'label':1,'score':.1,'transport_u':.1,'latency_z':0},
              {'label':0,'score':.9,'transport_u':.9,'latency_z':0},
              {'label':0,'score':.1,'transport_u':.1,'latency_z':0}]
        s={'delivery_probability':.5,'latency_median_s':.2,'lognormal_sigma':0}
        counts,delays=g06.counts(c,rows,.5,s)
        self.assertEqual([counts[x] for x in ['tp','fp','fn','tn']],[1,1,1,1])
        m=g06.metrics(counts,delays)
        self.assertEqual(m['end_to_end_on_time_recall_pct'],50)
        self.assertEqual(m['delivered_false'],0)
        self.assertEqual(m['positive_windows'],m['on_time_true']+m['late_true']+m['missed_by_threshold']+m['missed_by_transport'])

    def test_g06_threshold_and_pairing(self):
        c=config('g06'); c['windows_per_replication']=100
        a=g06.windows(c,0); b=g06.windows(c,0)
        self.assertEqual(a,b)
        scenario=c['transport_scenarios']['nominal']
        low,_=g06.counts(c,a,.3,scenario); high,_=g06.counts(c,a,.8,scenario)
        self.assertGreaterEqual(low['tp'],high['tp'])
        self.assertGreaterEqual(low['fp'],high['fp'])

    def test_invalid_probability(self):
        c=config('g04'); c['primary_hop_success_probability']=1.1
        with self.assertRaises(ValueError): g04.validate(c)

    def test_percentile_interpolation(self):
        self.assertAlmostEqual(quantile([1,2,3,4,5],.95),4.8)
        self.assertIsNone(quantile([],.95))

    def test_manifest_detects_mutation_and_extra(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); (p/'a.txt').write_text('a')
            (p/runner.MANIFEST).write_text(json.dumps(runner.listed_files(p)))
            self.assertTrue(runner.verify(p)['verified'])
            (p/'a.txt').write_text('b'); (p/'extra.txt').write_text('extra')
            self.assertEqual(runner.verify(p)['differences'],['a.txt','extra.txt'])

    def test_protected_output(self):
        with self.assertRaises(ValueError): runner.safe_root(runner.ROOT/'evidence'/'g_models')

    def test_unique_run_and_manifest(self):
        # Use temporary output; verify no overwrite and all generated metadata is covered.
        with tempfile.TemporaryDirectory() as tmp:
            a,code=runner.execute(['G04'],tmp)
            b,code2=runner.execute(['G04'],tmp)
            self.assertEqual((code,code2),(0,0)); self.assertNotEqual(a,b)
            self.assertTrue(runner.verify(a)['verified']); self.assertTrue(runner.verify(b)['verified'])
            a_events=a/'g04/events.csv'; b_events=b/'g04/events.csv'
            self.assertEqual(a_events.read_bytes(),b_events.read_bytes())
            m=json.loads((a/runner.MANIFEST).read_text())
            self.assertIn('g04/execution.json',m)
            self.assertIn('execution_summary.json',m)
            e=json.loads((a/'g04/execution.json').read_text())
            self.assertGreater(len(e['outputs']),0)
            self.assertGreater(e['elapsed_seconds'],0)


if __name__=='__main__': unittest.main()
