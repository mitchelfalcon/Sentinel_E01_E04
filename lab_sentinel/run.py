"""Standalone offline radio and virtual device models."""
from pathlib import Path
import argparse, json, platform, sys, time
from . import radio,hardware
from .io_utils import dump,csvout,manifest,verify,new_run,svg_plot,digest

ROOT=Path(__file__).resolve().parents[1]

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--config',type=Path,default=Path(__file__).with_name('radio_config.json')); p.add_argument('--output-root',type=Path,default=ROOT/'runs/rf_virtual'); p.add_argument('--verify',type=Path); a=p.parse_args(argv)
    if a.verify:
        v=verify(a.verify); print(json.dumps(v,indent=2)); return int(not v['verified'])
    base=a.output_root.resolve()
    if base.is_relative_to(ROOT) and (base==ROOT or base.relative_to(ROOT).parts[0]!='runs'): raise ValueError('Use runs/ or external output')
    c=radio.validate(json.loads(a.config.read_text(encoding='utf-8'))); out=new_run(base); t=time.perf_counter()
    dump(out/'config.json',c); rows,events=radio.run(c); csvout(out/'radio_metrics.csv',rows); csvout(out/'radio_trials.csv',events)
    hr,tr=hardware.run(); csvout(out/'hardware_cases.csv',hr); dump(out/'hardware_trace.json',tr)
    for cond in ('LOS','NLOS'):
        svg_plot(out/f'pdr_{cond.lower()}.svg',rows,cond,'pdr_confirmed_pct',f'Multihop | {cond}','PDR confirmado (%)')
        svg_plot(out/f'latency_{cond.lower()}.svg',rows,cond,'p95_ms',f'Latencia p95 | {cond}','Latencia (ms)')
    code=int(not all(r['pass'] for r in hr))
    dump(out/'execution_summary.json',{'provenance':radio.PROVENANCE,'exit_code':code,'scenarios':len(rows),'trials':len(events),'virtual_cases':len(hr),'virtual_passed':sum(r['pass'] for r in hr),'elapsed_seconds':time.perf_counter()-t,'environment':{'python':platform.python_version(),'platform':platform.platform()},'airtime_data_ms':radio.airtime_ms(c,c['payload_bytes']),'airtime_ack_ms':radio.airtime_ms(c,c['ack_bytes']),'assumed_sensitivity_dbm':radio.sensitivity_dbm(c),'sources':{p.name:digest(p) for p in Path(__file__).parent.glob('*.py')}})
    manifest(out); result=verify(out); print(json.dumps({'run_directory':str(out),**result,'exit_code':code},indent=2)); return code or int(not result['verified'])

if __name__=='__main__': raise SystemExit(main())
