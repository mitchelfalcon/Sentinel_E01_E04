"""Create a curated ZIP candidate; no Git history, credentials or institutional packages."""
import argparse, json, zipfile, sys
from pathlib import Path
from .io_utils import digest
ROOT=Path(__file__).resolve().parents[1]
# Explicit known paths from the user's inventory, not a recursive archive of the repository.
GROUPS={
'sentinel':['__init__.py','analyze.py','distance_model.py','mesh_sim.py','uart_mesh.py','verify_rf.py','g_simulation_utils.py'],
'scripts':['__init__.py','benchmark_e03_local.py','e01_loopback.sh','generate_figures.py','merge_rf_logs.py','prepare_offline.ps1','prepare_offline.sh','run_all_offline.ps1','run_all_offline.sh','validate_budget.py','verify_data_integrity.py','run_experiments.py','run_g_simulations.py'],
 'tests':['test_distance_model.py','test_finances.py','test_suite.py','test_uart_mesh.py','test_run_experiments.py','test_g_simulations.py'],
 'data/observados':['e01_loopback_50.csv','e02_hot_50_conciliados.csv','e02_iphone_180_etiquetas.csv','metricas_originales.csv','SHA256SUMS.txt'],
 'data/modelos':['SENTINEL_CAPEX_OPEX_2026.csv'],'data/plantillas':['e04_rf_log_template.csv'],
 'legacy/e01_e02':['client.py','server.py','tests/test_lab.py','scripts/collect_environment.sh','web/index.html'],
 'legacy/e03/code':['analyze_e03.py','gea_node.py','selftest_e03_v2.py','send_probe.py'],
 'evidence/ejecucion_reproducida_2026':['e03_120_intentos_http_local.csv','e03_resumen_repeticion.json','e04_eventos_semilla42.csv','e04_resumen_semilla42.json','e04s_eventos_2000.csv','e04s_parametros_modelo.json','e04s_pdr_por_distancia.csv','estadisticas_e01_e02.json','validacion_presupuesto.json']}
G=['experiments/simulated/g04/src/g04_load_model.py','experiments/simulated/g04/config/g04_exploratory.json','experiments/simulated/g05/src/g05_energy_model.py','experiments/simulated/g05/config/g05_exploratory.json','experiments/simulated/g06/src/g06_alert_chain_model.py','experiments/simulated/g06/config/g06_exploratory.json']
README='''# SENTINEL - Laboratorio reproducible (candidato)\nRequiere Python 3.13 o 3.14 instalado. No requiere cuenta, API, radio ni paquetes pip para el nucleo.\nDesde la carpeta extraida, ejecutar `python -m lab_sentinel.jury --full` (Windows) o `python3 -m lab_sentinel.jury --full` (Linux).\nLos resultados nuevos se guardan en runs/jury/. El benchmark E03 usa localhost. El resto son analisis retrospectivos y simulaciones.\nEsta seleccion es un candidato: la exportacion no demuestra que esten todas las dependencias ni autoriza publicar datos. Validar en una copia limpia sin Internet y revisar privacidad y licencias. El manifiesto de evidence historico completo no se incluye porque no se han seleccionado todos sus archivos. El manifiesto observado original se conserva.\n'''

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--output',required=True,type=Path); p.add_argument('--apply',action='store_true'); a=p.parse_args()
    target=a.output.resolve()
    if target.suffix.lower()!='.zip' or target.exists() or target.is_relative_to(ROOT): p.error('Choose a new external ZIP path')
    rels=[f'{d}/{name}' for d,names in GROUPS.items() for name in names]+G+['LICENSE','CITATION.cff']
    rels += ['lab_sentinel/'+p.name for p in sorted((ROOT/'lab_sentinel').iterdir()) if p.is_file() and p.suffix in ('.py','.json','.md')]
    if len(set(x.casefold() for x in rels))!=len(rels): p.error('Case collision')
    records={}
    for rel in rels:
        src=ROOT/rel
        if not src.is_file() or any(q.is_symlink() for q in [src,*[par for par in src.parents if par!=ROOT and par.is_relative_to(ROOT)]]): p.error('Missing or symlink: '+rel)
        if src.stat().st_size>20*1024*1024: p.error('Unexpected large file: '+rel)
        records[rel]={'sha256':digest(src),'bytes':src.stat().st_size}; print(rel)
    print(f'{len(records)} source files. Review contents/privacy before --apply. No Git history.')
    if not a.apply: return 0
    # Exclusive ZIP creation; verify every archived byte against plan. Never overwrite.
    import hashlib
    target.parent.mkdir(parents=True,exist_ok=True)
    readme=README.encode('utf-8'); records['LEEME_JURADO.md']={'sha256':hashlib.sha256(readme).hexdigest(),'bytes':len(readme)}
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for rel in rels: z.write(ROOT/rel,rel)
        z.writestr('LEEME_JURADO.md',readme); z.writestr('PACKAGE_SHA256SUMS.json',json.dumps(records,indent=2)+'\n')
    with zipfile.ZipFile(target) as z:
        for rel,r in records.items():
            b=z.read(rel)
            if len(b)!=r['bytes'] or hashlib.sha256(b).hexdigest()!=r['sha256']: raise ValueError('Source changed or ZIP mismatch: '+rel)
    print(f'ZIP CANDIDATE VERIFIED: {target}; test extracted copy offline before distribution'); return 0
if __name__=='__main__': raise SystemExit(main())
