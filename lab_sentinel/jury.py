"""Run the standalone models, or the integrated offline laboratory with --full."""
from __future__ import annotations
import argparse,json,os,platform,subprocess,sys,time
from pathlib import Path
from .io_utils import new_run,dump,manifest,verify,digest
ROOT=Path(__file__).resolve().parents[1]

def read_json(path): return json.loads(path.read_text(encoding='utf-8-sig'))

def verify_e_outputs(base):
    manifests=list(base.rglob('SHA256SUMS.json')); results=[]
    if not manifests: raise ValueError('No E-run manifests found')
    for p in manifests:
        entries=read_json(p)
        if not isinstance(entries,dict) or not entries: raise ValueError(f'Empty or invalid manifest: {p}')
        for rel,record in entries.items():
            f=(p.parent/rel).resolve(); expected=record if isinstance(record,str) else record['sha256']
            if not f.is_relative_to(p.parent.resolve()) or not f.is_file() or digest(f).lower()!=expected.lower(): raise ValueError(f'Invalid manifest entry: {p}: {rel}')
            results.append(str(f.relative_to(base)))
    return {'manifests':len(manifests),'listed_entries_verified':len(results),'coverage':'listed files; outer jury manifest covers all generated files'}

def report_e(base,out):
    sums=list(base.rglob('execution_summary.json'))
    if len(sums)!=1: raise ValueError(f'Expected one E execution summary, found {len(sums)}')
    obj=read_json(sums[0]); entries=obj['experimentos']
    names=[r['experiment'] for r in entries]
    if sorted(names)!=sorted(['E01','E02','E03','E04','E04-S']) or any(r.get('exit_code')!=0 for r in entries): raise ValueError('E execution did not complete all 5 successfully')
    lines=['# Cierre E01-E03','', 'Resultados generados por el ejecutor existente; verificar su procedencia y no confundir tiempo de ejecucion con RTT.','']
    for e in ('E01','E02','E03'):
        r=next(r for r in entries if r['experiment']==e)
        lines+=['## '+e,'', 'Procedencia declarada: '+str(r.get('procedencia','NO DECLARADA')), '', '```json',json.dumps(r.get('resultados',r.get('summary',{})),ensure_ascii=False,indent=2),'```','']
        if e in ('E01','E02'): lines+=['Interpretacion: analisis retrospectivo de registros observados; no una nueva medicion RF.','']
        else: lines+=['Interpretacion: benchmark HTTP local. Revisar intentos, ACK, PDR y RTT en los archivos de salida; el codigo de salida y la duracion del proceso no demuestran latencia de red.','']
    hist=ROOT/'evidence/ejecucion_reproducida_2026/e03_resumen_repeticion.json'
    if hist.is_file(): lines+=['## Referencia historica E03','',f'Fuente: `{hist.relative_to(ROOT).as_posix()}`; SHA-256 `{digest(hist)}`.','', '```json',json.dumps(read_json(hist),ensure_ascii=False,indent=2),'```','']
    else: lines+=['Referencia historica E03 no disponible en esta copia.','']
    lines+=['## Limites','', 'El analisis de E01/E02 y la retransmision HTTP local no validan alcance RF, hardware SX1262, conexion institucional ni operacion en una emergencia.','']
    (out/'e01_e03_conclusiones.md').write_text('\n'.join(lines),encoding='utf-8')
    return verify_e_outputs(base)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--full',action='store_true',help='Also execute reviewed E/G code in repository; E03 uses localhost'); p.add_argument('--output-root',type=Path,default=ROOT/'runs/jury'); p.add_argument('--verify',type=Path); a=p.parse_args(argv)
    if a.verify:
        v=verify(a.verify); print(json.dumps(v,indent=2)); return int(not v['verified'])
    base=a.output_root.resolve()
    if base.is_relative_to(ROOT) and (base==ROOT or base.relative_to(ROOT).parts[0]!='runs'): p.error('Use runs/ or external output')
    if a.full:
        required=['scripts/run_experiments.py','scripts/run_g_simulations.py','scripts/verify_data_integrity.py','tests/test_g_simulations.py','legacy/e01_e02/tests/test_lab.py','sentinel/mesh_sim.py']
        missing=[x for x in required if not (ROOT/x).is_file()]
        if missing: p.error('Missing integrated files: '+', '.join(missing))
    out=new_run(base); env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONIOENCODING='utf-8'); steps=[]; py=sys.executable
    cmds=[('rf_tests',[py,'-m','unittest','lab_sentinel.test_models','-v'],env),('rf_virtual',[py,'-m','lab_sentinel.run','--output-root',str(out/'rf')],env)]
    if a.full:
        legacy_env=dict(env,PYTHONPATH=str(ROOT/'legacy/e01_e02'))
        cmds += [('main_tests',[py,'-m','unittest','discover','-s','tests','-v'],env),('legacy_tests',[py,'-m','unittest','discover','-s','legacy/e01_e02/tests','-v'],legacy_env),('observed_integrity',[py,'-m','scripts.verify_data_integrity'],env),('e_experiments',[py,'scripts/run_experiments.py','E01','E02','E03','E04','E04-S','--seed','42','--seed-e04-s','20261123','--count','100','--n','200','--output-root',str(out/'e')],env),('g_experiments',[py,'scripts/run_g_simulations.py','all','--output-root',str(out/'g')],env)]
    error=None; verification={}; start=time.perf_counter()
    for name,cmd,step_env in cmds:
        print(f'=== {name} ===',flush=True); t=time.perf_counter(); log=out/(name+'.log')
        try:
            with log.open('wb') as f: code=subprocess.run(cmd,cwd=ROOT,env=step_env,stdout=f,stderr=subprocess.STDOUT,timeout=300).returncode
        except (subprocess.TimeoutExpired,OSError) as e:
            code=1; error=str(e)
        steps.append({'name':name,'command':cmd,'exit_code':code,'elapsed_seconds':time.perf_counter()-t,'log':log.name})
        print(f'{name}: exit={code}',flush=True)
        if code!=0: error=error or f'{name} failed; see {log.name}'; break
    if error is None:
        try:
            for kind in ('rf','g') if a.full else ('rf',):
                found=list((out/kind).glob('*/SHA256SUMS.json'))
                if len(found)!=1: raise ValueError(f'Expected exactly one {kind} run manifest')
                verification[kind]=verify(found[0].parent)
                if not verification[kind]['verified']: raise ValueError(f'{kind} manifest failed')
            if a.full: verification['e']=report_e(out/'e',out)
        except (OSError,ValueError,KeyError,TypeError) as exc: error=str(exc)
    dump(out/'jury_summary.json',{'scope':'FULL_INTEGRATED' if a.full else 'STANDALONE_RF_VIRTUAL','environment':{'python':platform.python_version(),'platform':platform.platform()},'elapsed_seconds':time.perf_counter()-start,'steps':steps,'verification':verification,'error':error,'exit_code':int(error is not None)})
    manifest(out); v=verify(out); print(json.dumps({'run_directory':str(out),'exit_code':int(error is not None or not v['verified']),'error':error,**v},indent=2)); return int(error is not None or not v['verified'])

if __name__=='__main__': raise SystemExit(main())
