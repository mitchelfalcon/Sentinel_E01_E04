import argparse,csv,hashlib,json,platform,sys,uuid
from pathlib import Path
from datetime import datetime,timezone
from . import mesh,detector,protocol

def dump(path,data):path.write_text(json.dumps(data,indent=2,allow_nan=False,ensure_ascii=False)+'\n',encoding='utf-8')
def write_csv(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def hashes(root):return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json'}

def verify(path):
    expected=json.loads((path/'SHA256SUMS.json').read_text(encoding='utf-8'));actual=hashes(path)
    if expected!=actual:raise SystemExit('MANIFEST_MISMATCH')
    print('VERIFIED',len(actual),'files')

def main():
    p=argparse.ArgumentParser();p.add_argument('--output-root',type=Path);p.add_argument('--verify',type=Path);a=p.parse_args()
    if a.verify:verify(a.verify);return
    if not a.output_root:p.error('--output-root required; choose an external directory')
    root=a.output_root.resolve();root.mkdir(parents=True,exist_ok=True);out=root/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'_'+uuid.uuid4().hex[:8]);out.mkdir()
    config=mesh.load_config(); events,m=mesh.run(config);d=detector.run(events)
    write_csv(out/'mesh_events.csv',events);write_csv(out/'mesh_metrics.csv',m);write_csv(out/'detector_mesh_metrics.csv',d)
    f=protocol.Frame(0x1234,0x01020304,0x5678,3,0,bytes(range(1,6)))
    dump(out/'protocol_vectors.json',dict(provenance='PROP_OFFLINE_NEW_FORMAT_NOT_LEGACY',data_hex=protocol.encode_data(f).hex(),ack_hex=protocol.encode_ack(f.origin,f.seq).hex(),data_bytes=21,ack_bytes=12))
    dump(out/'config.json',dict(provenance='MOD_EXPLORATORY_NO_RF',radio_reference=config,nodes_km=mesh.NODES,links=mesh.LINKS,mesh_seed=mesh.SEED,events_per_scenario=mesh.N,fail_after=mesh.FAIL_AFTER,recovery_ms=mesh.RECOVERY_MS,deadline_ms=mesh.DEADLINE_MS,detector_seed=detector.SEED,windows=detector.N,positive_prevalence=detector.PREVALENCE,score_beta_positive=[5,2],score_beta_negative=[2,5],processing_ms=detector.PROCESS_MS,assumed_tx_mA=100,assumed_rx_mA=15))
    dump(out/'summary.json',dict(provenance='MOD_EXPLORATORY_NO_RF_NO_PEOPLE',platform=platform.platform(),python=sys.version,mesh_events=len(events),mesh_scenarios=8,detector_windows=detector.N,detector_scenarios=len(d),data_toa_ms=mesh.radio.airtime_ms(config,21),ack10_toa_ms=mesh.radio.airtime_ms(config,10),ack12_toa_ms=mesh.radio.airtime_ms(config,12),source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')},reference_radio_sha256=hashlib.sha256(Path(mesh.radio.__file__).read_bytes()).hexdigest(),physical_validations=False))
    dump(out/'SHA256SUMS.json',hashes(out));verify(out);print(out)
if __name__=='__main__':main()
