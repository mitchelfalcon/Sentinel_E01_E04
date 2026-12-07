#!/usr/bin/env python3
"""Run new G04-G06 models without altering the historical SENTINEL executor."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import shutil
import sys
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sentinel.g_simulation_utils import PROVENANCE, sha256, write_json, require
from experiments.simulated.g04.src import g04_load_model
from experiments.simulated.g05.src import g05_energy_model
from experiments.simulated.g06.src import g06_alert_chain_model

MODELS = {'G04': g04_load_model, 'G05': g05_energy_model, 'G06': g06_alert_chain_model}
MANIFEST = 'SHA256SUMS.json'
PROTECTED = {'.git','archive','local_review','releases','data','evidence','experiments','docs','sentinel','scripts','tests','src','assets','figures','web','reports','legacy','phases'}


def utc():
    return datetime.now(timezone.utc).isoformat()


def listed_files(base):
    files = {}
    for p in sorted(base.rglob('*')):
        require(not p.is_symlink(), f'Symlink in result directory: {p}')
        if p.is_file() and p != base/MANIFEST:
            files[p.relative_to(base).as_posix()] = {'bytes':p.stat().st_size,'sha256':sha256(p)}
    return files


def verify(base):
    base=Path(base).resolve()
    expected=json.loads((base/MANIFEST).read_text(encoding='utf-8'))
    actual=listed_files(base)
    require(isinstance(expected,dict) and bool(expected),'Empty or malformed manifest')
    differences=[]
    for key in sorted(set(expected)|set(actual)):
        if expected.get(key)!=actual.get(key): differences.append(key)
    return {'run':str(base),'listed_files':len(expected),'actual_files':len(actual),'differences':differences,'verified':not differences}


def safe_root(output_root):
    base=Path(output_root).expanduser().resolve()
    require(base!=ROOT, 'Do not write runs in project root itself')
    if base.is_relative_to(ROOT):
        require(base.relative_to(ROOT).parts[0] not in PROTECTED,'Output root is inside a protected project area')
    return base


def execute(names, output_root):
    require(names and len(names)==len(set(names)) and set(names)<=set(MODELS),'Select distinct experiments G04 G05 G06')
    # All configs validated before creating a run.
    configs={}
    for name in names:
        path=ROOT/'experiments'/'simulated'/name.lower()/'config'/f'{name.lower()}_exploratory.json'
        c=json.loads(path.read_text(encoding='utf-8'))
        MODELS[name].validate(c)
        configs[name]=(path,c)
    base=safe_root(output_root)
    base.mkdir(parents=True,exist_ok=True)
    run=base/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'_'+uuid4().hex[:8])
    run.mkdir(exist_ok=False)
    started=utc(); tick=time.perf_counter()
    executions=[]; failed=False
    for name in names:
        out=run/name.lower(); out.mkdir(exist_ok=False)
        path,c=configs[name]
        shutil.copyfile(path,out/'config.json')
        begin=utc(); t0=time.perf_counter()
        record={'experiment':name,'started_at_utc':begin,'provenance':PROVENANCE,
                'configuration_sha256':sha256(out/'config.json'),
                'source_sha256':{str(p.relative_to(ROOT).as_posix()):sha256(p) for p in [Path(__file__).resolve(),ROOT/'sentinel/g_simulation_utils.py',Path(MODELS[name].__file__).resolve()]}}
        try:
            summary=MODELS[name].run(c,out)
            record.update(status='completed',exit_code=0,scenario_rows=len(summary))
        except Exception as exc:
            failed=True
            record.update(status='failed',exit_code=1,error=f'{type(exc).__name__}: {exc}')
        record.update(elapsed_seconds=time.perf_counter()-t0,finished_at_utc=utc(),outputs=listed_files(out))
        write_json(out/'execution.json',record)
        executions.append(record)
        print(f'{name}: {record["status"]} ({record["elapsed_seconds"]:.3f} s)',flush=True)
    summary={'provenance':PROVENANCE,'status':'failed' if failed else 'completed',
             'exit_code':int(failed),'started_at_utc':started,'finished_at_utc':utc(),
             'elapsed_seconds':time.perf_counter()-tick,'environment':{'python':platform.python_version(),'platform':platform.platform()},'experiments':executions}
    write_json(run/'execution_summary.json',summary)
    write_json(run/MANIFEST,listed_files(run))
    check=verify(run)
    require(check['verified'],'Run manifest did not verify')
    print(json.dumps({'run_directory':str(run),'exit_code':int(failed),'verified_files':check['listed_files']},ensure_ascii=False,indent=2))
    return run,int(failed)


def main(argv=None):
    parser=argparse.ArgumentParser(description='Exploratory software-only G04 G05 G06, separate from E01-E06')
    parser.add_argument('experiments',nargs='*',metavar='{G04,G05,G06,all}')
    parser.add_argument('--output-root',type=Path,default=ROOT/'runs/g_simulations')
    parser.add_argument('--verify',type=Path,help='Verify an existing run against its manifest without changing it')
    args=parser.parse_args(argv)
    if args.verify and args.experiments:
        parser.error('--verify cannot be combined with experiments')
    if args.verify:
        try:
            result=verify(args.verify)
            print(json.dumps(result,ensure_ascii=False,indent=2))
            return int(not result['verified'])
        except (ValueError,OSError,TypeError) as exc:
            print(f'Verification error: {exc}',file=sys.stderr); return 1
    if not args.experiments:
        parser.error('Select G04, G05, G06 or all')
    if 'all' in args.experiments and len(args.experiments)!=1:
        parser.error('Use all alone')
    names=list(MODELS) if args.experiments==['all'] else args.experiments
    try:
        _, code=execute(names,args.output_root)
        return code
    except (ValueError,OSError,KeyError,TypeError) as exc:
        print(f'Run error: {exc}',file=sys.stderr); return 1


if __name__=='__main__':
    raise SystemExit(main())
