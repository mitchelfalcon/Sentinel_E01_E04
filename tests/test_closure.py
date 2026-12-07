import unittest,math
from sentinel_cierre import protocol as p,mesh,detector,measure
class Closure(unittest.TestCase):
 def test_roundtrip(self):
  f=p.Frame(1,2,3,4,0,b'12345');self.assertEqual(p.decode_data(p.encode_data(f)),f)
 def test_length_crc(self):
  f=p.Frame(1,2,3,4);a=p.encode_data(f)
  self.assertEqual(len(a),21)
  for bad in (a[:-1],a[:5]+bytes([a[5]^1])+a[6:]):
   with self.assertRaises(ValueError):p.decode_data(bad)
 def test_ack(self):
  f=p.Frame(1,2,3,1);a=p.encode_ack(1,2);self.assertEqual(len(a),12);self.assertTrue(p.ack_matches(a,f));self.assertFalse(p.ack_matches(a[:10],f));self.assertFalse(p.ack_matches(p.encode_ack(1,3),f))
 def test_ttl(self):
  f=p.relay(p.Frame(1,2,3,2));self.assertEqual(f.ttl,1)
  with self.assertRaises(ValueError):p.relay(f)
 def test_route(self):
  self.assertEqual(mesh.route(mesh.NODES,mesh.LINKS),('A','B','C'));self.assertEqual(mesh.route(mesh.NODES,mesh.LINKS,failed={'B'}),('A','D','C'));self.assertIsNone(mesh.route(mesh.NODES,mesh.LINKS,failed={'B','D'}))
 def test_failure(self):
  c=mesh.load_config();r=mesh.simulate_event(c,'LOS',251,'fixed',10);self.assertEqual(r['confirmed'],0);self.assertEqual(r['failure'],'node_unavailable')
 def test_airtime(self):
  c=mesh.load_config();self.assertAlmostEqual(mesh.radio.airtime_ms(c,10),mesh.radio.airtime_ms(c,12));self.assertAlmostEqual(mesh.radio.airtime_ms(c,21),56.576)
 def test_energy(self):
  r=measure.energy([dict(time_s=0,current_mA=100,voltage_V=3),dict(time_s=3600,current_mA=100,voltage_V=3)])
  self.assertAlmostEqual(r['charge_mAh'],100);self.assertAlmostEqual(r['energy_Wh'],.3)
 def test_energy_order(self):
  with self.assertRaises(ValueError):measure.energy([dict(time_s=1,current_mA=1,voltage_V=3)]*2)
 def test_wilson(self):
  self.assertGreater(mesh.radio.wilson(148,150)[0],95);self.assertLess(mesh.radio.wilson(147,150)[0],95)
 def test_rf(self):
  d=[dict(run_id='SYN',stratum='SYN',attempt_id=str(i),ack_valid='1' if i<148 else '0',destination_received='1' if i<148 else '0',rtt_ms='10' if i<148 else '',rssi_dbm='',snr_db='') for i in range(150)]
  self.assertTrue(measure.rf(d)[0]['illustrative_gate'])
  with self.assertRaises(ValueError):measure.rf(d+[d[0]])
 def test_detector(self):
  d=[dict(group_id='SYN',trial_id=str(i),ground_truth=str(a),score=str(b)) for i,(a,b) in enumerate([(1,.8),(0,.9),(0,.2),(1,.1)])]
  r=measure.detector(d,.5);self.assertEqual([r[k] for k in ('tp','fp','tn','fn')],[1,1,1,1])
 def test_timely_denominator(self):
  d=[dict(truth=1,score=.9,confirmed=0,latency_ms=10),dict(truth=1,score=.2,confirmed=1,latency_ms=10)]
  self.assertEqual(detector.classification(d,.6)['timely_true_recall'],0)
if __name__=='__main__':unittest.main()
