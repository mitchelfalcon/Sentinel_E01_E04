import json, math, random, tempfile, unittest
from pathlib import Path
from . import radio,hardware
from .io_utils import manifest,verify

class TestModels(unittest.TestCase):
    def setUp(self): self.c=json.loads(Path(radio.__file__).with_name('radio_config.json').read_text())
    def test_fspl(self): self.assertAlmostEqual(radio.fspl_db(915,1),91.66842,places=4)
    def test_log_reference(self): self.assertAlmostEqual(radio.path_loss_db(915,1,2),radio.fspl_db(915,1))
    def test_airtime(self): self.assertAlmostEqual(radio.airtime_ms(self.c,21),56.576); self.assertAlmostEqual(radio.airtime_ms(self.c,10),41.216)
    def test_sensitivity(self): self.assertAlmostEqual(radio.sensitivity_dbm(self.c),-124.53089987)
    def test_perfect_link(self):
        self.c['shadow_std_db']={'LOS':0,'NLOS':0}; self.c['fast_variation_std_db']=0
        r=radio.one_packet(self.c,'LOS',.1,3,random.Random(1)); self.assertEqual(r['confirmed'],1); self.assertEqual(r['tx_attempts'],3)
    def test_failed_link(self):
        self.c['tx_dbm']=-30; self.c['shadow_std_db']={'LOS':0,'NLOS':0}; self.c['fast_variation_std_db']=0
        r=radio.one_packet(self.c,'NLOS',10,3,random.Random(1)); self.assertEqual(r['confirmed'],0); self.assertEqual(r['tx_attempts'],3)
    def test_determinism(self):
        self.c['trials_per_scenario']=5; self.assertEqual(radio.run(self.c),radio.run(self.c))
    def test_wilson(self):
        a,b=radio.wilson(0,100); self.assertAlmostEqual(a,0); self.assertGreater(b,0)
    def test_virtual(self): self.assertTrue(all(r['pass'] for r in hardware.run()[0]))
    def test_bad_ack(self): self.assertEqual(hardware.VirtualDevice().alert(['bad_ack']*3)[-1]['state'],'FAILED')
    def test_validation(self):
        self.c['ack_timeout_ms']=1
        with self.assertRaises(ValueError): radio.validate(self.c)
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'a').write_text('a'); manifest(p); self.assertTrue(verify(p)['verified']); (p/'a').write_text('b'); self.assertFalse(verify(p)['verified']); (p/'a').write_text('a'); (p/'extra').touch(); self.assertFalse(verify(p)['verified'])

if __name__=='__main__': unittest.main()
