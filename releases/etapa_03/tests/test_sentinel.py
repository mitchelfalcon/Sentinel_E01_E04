import unittest,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from common import wilson,read_csv,summary
from trama_sos import encode,decode,sha256_externo,crc8
from sim_enlace_915mhz import fspl
from sim_e04_mesh import simulate
from sim_e04s_sensibilidad import simulate as sim_s
from sim_e06_detector_sintetico import simulate as sim_d,metrics
from analizar_campo_e05 import analyze
class TestSentinel(unittest.TestCase):
    def test_wilson(self):
        self.assertAlmostEqual(wilson(50,50)[0],.9286524,places=6);self.assertLess(wilson(97,100)[0],.95);self.assertGreaterEqual(wilson(148,150)[0],.95)
    def test_frame(self):
        v=(1,1,3,8,0,128,90,4,0,1);m=encode(*v);self.assertEqual(len(m),21);self.assertEqual(decode(m),v);self.assertEqual(len(sha256_externo(m)),64);self.assertEqual(crc8(b'123456789'),0xf4)
        with self.assertRaises(ValueError):decode(bytes([m[0]^1])+m[1:])
    def test_models(self):
        a=simulate();self.assertEqual(a,simulate());self.assertEqual(len(a),100);self.assertEqual(len(sim_s()),2000);self.assertEqual(len(sim_d()),200);self.assertEqual(sum(metrics(sim_d())[k] for k in ('TP','TN','FP','FN')),200)
    def test_fspl(self):
        for d,v in [(1,91.7),(2.5,99.6),(5,105.6),(15,115.2)]:self.assertAlmostEqual(fspl(d),v,delta=.06)
    def test_finance(self):
        r=read_csv('data/financiero/CAPEX_base_desglose.csv');self.assertEqual(sum(int(x['monto_mxn']) for x in r),66800);self.assertEqual(66800+36*2140,143840)
    def test_empty_field(self):self.assertEqual(analyze([]),[])
    def test_duplicate(self):
        r=dict(campaign_id='demo',site_id='P00',condition='LOS',distance_m='100',route='direct',config_id='x',tx_node='1',seq_id='1',delivered='1',ack_rtt_ms='30');self.assertEqual(analyze([r,r])[0]['n'],1)
        with self.assertRaises(ValueError):analyze([r,dict(r,ack_rtt_ms='31')])
if __name__=='__main__':unittest.main()
