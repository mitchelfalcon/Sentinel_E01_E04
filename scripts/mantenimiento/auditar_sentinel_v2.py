#!/usr/bin/env python3
"""SENTINEL: compare files, promote explicitly chosen files, create reference indexes.
Default mode is read-only with respect to the repository. Never deletes, stages or pushes.
Python standard library only. Run inside the unified repository in Kali/WSL.
"""
import argparse
import collections
import csv
import datetime
import difflib
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
from urllib.parse import quote

SKIP_DIRS = {'.git', '.venv', 'venv', '__pycache__', 'node_modules', '.vs', '.pytest_cache'}
TEXT = {'.py', '.cpp', '.h', '.hpp', '.ino', '.md', '.txt', '.csv', '.tsv', '.json', '.yaml', '.yml', '.sh', '.ps1', '.bat', '.cmd', '.html', '.css', '.js', '.tex', '.svg', '.cff', '.toml', '.ini'}
OLD = 'SENTINEL_E01_E04'
PRIVATE = ('local_review/', 'archive/packages/')


def die(message):
    raise SystemExit('ERROR: ' + message)


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()


def scope(p):
    if p.startswith(OLD + '/'):
        return 'historico_origen'
    if p.startswith(PRIVATE):
        return 'local_privado_o_paquetes'
    if p.startswith(('archive/', 'releases/')):
        return 'version_o_archivo'
    return 'raiz_activa'


def context_sensitive(p):
    name = PurePosixPath(p).name.lower()
    return (name in {'.gitignore', '.gitkeep', '__init__.py', 'sha256sums.txt', 'readme.md', 'index.html', 'license', 'citation.cff'}
            or name.startswith(('requirements', '.env')) or '/.github/' in '/' + p
            or name in {'manifest.json', 'tokens.json'})


def list_files(root, include_local=False, signatures=None):
    result = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        b = Path(base)
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not (b / d).is_symlink()
                         and (include_local or not ((b / d).relative_to(root).as_posix() + '/').startswith(PRIVATE)))
        for f in sorted(files):
            p = b / f
            if f == '.git' or p.is_symlink() or not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
            st = p.stat()
            result[rel] = st.st_size
            if signatures is not None:
                signatures[rel] = (st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino, st.st_dev)
    return result


def sha(path):
    h = hashlib.sha256()
    before = path.stat()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        die('Un archivo cambio durante la lectura: ' + str(path))
    return h.hexdigest()


def identical(a, b):
    # Compare bytes as well as digest; never compare only name, size or timestamp.
    if a.stat().st_size != b.stat().st_size:
        return False
    with a.open('rb') as fa, b.open('rb') as fb:
        while True:
            x, y = fa.read(1024 * 1024), fb.read(1024 * 1024)
            if x != y:
                return False
            if not x:
                return True


def read_text(p):
    if p.suffix.lower() not in TEXT and p.name != '.gitignore':
        return None
    if p.stat().st_size > 2 * 1024 * 1024:
        return None
    try:
        return p.read_bytes().decode('utf-8-sig')
    except UnicodeDecodeError:
        return None


def normalized(t):
    return t.replace('\r\n', '\n').replace('\r', '\n')


def tsv(path, headers, rows):
    with path.open('x', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(headers)
        w.writerows(rows)


def audit(root, args):
    signatures = {}
    files = list_files(root, args.incluir_local, signatures)
    sources = sorted(p for p in files if p.startswith(OLD + '/'))
    if not sources:
        die('No hay archivos ordinarios en ' + OLD)
    print(f'Inventario: {len(files)} archivos; {len(sources)} en {OLD}.', flush=True)
    print('Calculando SHA-256 de los candidatos por tamano...', flush=True)
    by_size, by_name = collections.defaultdict(list), collections.defaultdict(list)
    for p, size in files.items():
        by_size[size].append(p)
        by_name[PurePosixPath(p).name.casefold()].append(p)
    source_sizes = {files[p] for p in sources}
    hash_targets = set(sources)
    for size, paths in by_size.items():
        if size in source_sizes or (args.todo and len(paths) > 1):
            hash_targets.update(paths)
    hashes = {}
    groups = collections.defaultdict(list)
    for i, p in enumerate(sorted(hash_targets), 1):
        h = sha(root / p)
        hashes[p] = h
        groups[(files[p], h)].append(p)
        if i % 100 == 0:
            print(f'  {i}/{len(hash_targets)} archivos leidos', flush=True)
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    out = Path(args.salida).expanduser().resolve() if args.salida else root.parent.parent / 'backups' / ('sentinel_auditoria_' + stamp)
    if out == root or root in out.parents:
        die('El informe debe quedar fuera del repositorio.')
    final_out = out
    if final_out.exists():
        die('El directorio de informes ya existe: ' + str(final_out))
    out = final_out.with_name('.' + final_out.name + '.incompleto')
    out.mkdir(parents=True, exist_ok=False)
    print('Informes provisionales (no utilizar hasta finalizar):', out, flush=True)
    summary = collections.Counter()
    rows, pairs, name_rows, diffs = [], [], [], []
    for p in sources:
        rel = p[len(OLD)+1:]
        h = hashes[p]
        exact = [q for q in groups[(files[p], h)] if q != p and identical(root/p, root/q)]
        exact.sort(key=lambda q: (scope(q) != 'raiz_activa', q != rel, scope(q), q.casefold()))
        other_exact = [q for q in exact if not q.startswith(OLD + '/')]
        names = [q for q in by_name[PurePosixPath(p).name.casefold()] if q != p and q not in exact]
        direct_hash = ''
        if rel in files:
            direct_hash = hashes[rel] if rel in hashes else sha(root/rel)
            if rel in exact:
                status = 'IDENTICO_MISMA_RUTA'
            else:
                a, b = read_text(root/rel), read_text(root/p)
                if a is not None and b is not None and normalized(a) == normalized(b):
                    status = 'SOLO_EOL_O_BOM_REVISAR'
                else:
                    status = 'DIFERENTE_MISMA_RUTA'
                if a is not None and b is not None:
                    d = list(difflib.unified_diff(normalized(a).splitlines(keepends=True), normalized(b).splitlines(keepends=True), fromfile=rel, tofile=p, n=3))
                    diffs.append((p, status, d))
        elif other_exact:
            status = 'IDENTICO_OTRA_RUTA'
        elif names:
            status = 'MISMO_NOMBRE_OTRA_RUTA_REVISAR'
        else:
            status = 'SIN_COPIA_DETECTADA_EN_ALCANCE'
        summary[status] += 1
        recommendation = ('REVISAR_CONTEXTO_Y_REFERENCIAS' if context_sensitive(p) else
                          'CONSERVAR_RAIZ_Y_REVISAR_REFERENCIAS' if status == 'IDENTICO_MISMA_RUTA' else
                          'REVISAR_VERSIONES_Y_FUSIONAR' if status in {'DIFERENTE_MISMA_RUTA', 'SOLO_EOL_O_BOM_REVISAR', 'MISMO_NOMBRE_OTRA_RUTA_REVISAR'} else
                          'ELEGIR_RUTA_CANONICA' if status == 'IDENTICO_OTRA_RUTA' else 'INCORPORAR_SI_CORRESPONDE')
        rows.append((status, p, rel, files[p], h, direct_hash, len(other_exact), recommendation, 'PENDIENTE'))
        for q in exact:
            pairs.append((p, q, scope(q), h, files[p], 'SI' if context_sensitive(p) or context_sensitive(q) else 'NO'))
        for q in names:
            if not context_sensitive(p) or q == rel:
                name_rows.append((p, q, scope(q), files[p], files[q], 'REVISAR; no es duplicado exacto'))
    tsv(out/'01_comparacion_e01_e04.tsv', ['estado','historico','ruta_equivalente_propuesta','bytes','sha256_historico','sha256_raiz','copias_fuera_del_historico','recomendacion','decision'], rows)
    tsv(out/'02_duplicados_exactos.tsv', ['historico','copia','ambito','sha256','bytes','contexto_sensible'], pairs)
    tsv(out/'03_nombres_coincidentes_no_identicos.tsv', ['historico','candidato','ambito','bytes_historico','bytes_candidato','estado'], name_rows)
    if args.diffs:
        with (out/'04_diferencias_texto_PRIVADO.txt').open('x', encoding='utf-8') as f:
            f.write('INFORME LOCAL. Puede contener informacion sensible. No publicar ni compartir sin revisar.\n')
            for p, status, d in diffs:
                f.write(f'\n=== {p} ({status}) ===\n')
                f.writelines(d[:600])
                if len(d)>600:
                    f.write('\n[Vista truncada a 600 lineas; usar git diff --no-index para la comparacion completa.]\n')
    if args.todo:
        global_rows = []
        for (size, h), paths in sorted(groups.items(), key=lambda item: (-item[0][0], item[0][1])):
            if len(paths)<2:
                continue
            # Verify against first file. A group of empty files may be deliberate placeholders.
            first = root/paths[0]
            checked = [p for p in paths if identical(first, root/p)]
            if len(checked)<2:
                continue
            for p in checked:
                global_rows.append((h,size,len(checked),p,scope(p),'SI' if size==0 or context_sensitive(p) else 'NO'))
        tsv(out/'05_duplicados_globales.tsv', ['sha256','bytes','cantidad_grupo','ruta','ambito','contexto_sensible'], global_rows)
    final_signatures = {}
    list_files(root, args.incluir_local, final_signatures)
    changed = sorted(p for p in signatures.keys() | final_signatures.keys()
                     if signatures.get(p) != final_signatures.get(p))
    if changed:
        for p in changed[:20]:
            print('CAMBIO DURANTE AUDITORIA:', p, flush=True)
        die(f'{len(changed)} rutas cambiaron. Pausa Copilot y otros procesos de escritura y repite. No usar informes provisionales.')
    with (out/'00_resumen.txt').open('x',encoding='utf-8') as f:
        f.write(f'Archivos revisados en el inventario: {len(files)}\nArchivos historicos comparados: {len(sources)}\n')
        for k,v in sorted(summary.items()):
            f.write(f'{k}: {v}\n')
        f.write('Archivos ignorados por el recorrido: .git, caches, entornos, enlaces simbolicos' + ('.\n' if args.incluir_local else ', local_review y archive/packages.\n'))
        f.write('Una igualdad de bytes no autoriza retirar archivos de contexto diferente. Las copias en releases pueden ser necesarias para reproducibilidad.\nNo se inspecciona la semantica de PDF, imagenes, binarios ni filas de datos. No se ha modificado el repositorio.\n')
    if final_out.exists():
        die('El destino final aparecio durante la auditoria; no se sobrescribe.')
    out.rename(final_out)
    print((final_out/'00_resumen.txt').read_text(encoding='utf-8'))
    print('INFORMES:', final_out)


def check_path(root, p):
    # Reject links along the path so a user-supplied relative path cannot escape the repository.
    cur = root
    for part in p.parts:
        cur = cur / part
        if cur.is_symlink():
            die('Ruta con enlace simbolico: ' + str(cur))
    return cur


def incorporate(root, paths):
    if git(root, 'branch', '--show-current') != 'integration/sentinel-completo':
        die('Cambiar a integration/sentinel-completo antes de incorporar.')
    selected = []
    for name in paths:
        p = PurePosixPath(name)
        if not p.parts or p.is_absolute() or '..' in p.parts or any(x.startswith('.') for x in p.parts) or p.parts[0] not in {'data','docs','figures','legacy','reports','scripts','sentinel','tests'}:
            die('Ruta no permitida para copia automatica: ' + name)
        src, dst = check_path(root, PurePosixPath(OLD)/p), check_path(root, p)
        if not src.is_file():
            die('No existe el archivo de origen: ' + name)
        if dst.exists():
            if dst.is_file() and identical(src, dst):
                print('YA IDENTICO: ' + name)
                continue
            die('Destino ocupado y diferente; fusion manual: ' + name)
        selected.append((src,dst))
    for src,dst in dict.fromkeys(selected):
        dst.parent.mkdir(parents=True, exist_ok=True)
        with src.open('rb') as a, dst.open('xb') as b:
            shutil.copyfileobj(a,b)
        if not identical(src,dst):
            die('Copia no verificada; se conserva el original: ' + str(dst))
        print('COPIA VERIFICADA:', dst.relative_to(root))
    print('Los originales se conservaron. No se ejecuto git add, commit, push ni merge.')


# Paths known from the supplied inventory. Association is a navigation proposal, not a scientific result.
LINKS = {
    'observed/e01': ['data/observados/e01_loopback_50.csv','data/observados/metricas_originales.csv','figures/E01_loopback.png','figures/E01_E02_RTT_reales.svg','scripts/e01_loopback.sh','legacy/e01_e02/README.md','legacy/e01_e02/client.py','legacy/e01_e02/server.py','legacy/e01_e02/tests/test_lab.py'],
    'observed/e02': ['data/observados/e02_hot_50_conciliados.csv','data/observados/e02_iphone_180_etiquetas.csv','data/observados/metricas_originales.csv','figures/E02_hot_cold.svg','figures/E01_E02_RTT_reales.svg','legacy/e01_e02/README.md','legacy/e01_e02/client.py','legacy/e01_e02/server.py','legacy/e01_e02/tests/test_lab.py','docs/referencias/GEA_E02_COLD_Guia_Restauracion_Steren.pdf'],
    'observed/e03': ['evidence/ejecucion_reproducida_2026/e03_120_intentos_http_local.csv','evidence/ejecucion_reproducida_2026/e03_resumen_repeticion.json','legacy/e03/GUIA_E03_DETALLADA.md','legacy/e03/code/analyze_e03.py','legacy/e03/code/gea_node.py','legacy/e03/code/send_probe.py','scripts/benchmark_e03_local.py','figures/E03_ORIGINAL_Y_REPETICION.png','figures/E03_relay.svg'],
    'simulated/e04': ['sentinel/mesh_sim.py','sentinel/uart_mesh.py','tests/test_uart_mesh.py','evidence/ejecucion_reproducida_2026/e04_eventos_semilla42.csv','evidence/ejecucion_reproducida_2026/e04_resumen_semilla42.json','figures/E04_cuatro_estados.svg','figures/E04_mesh_topologia.svg','figures/E04_FSPL_915MHz.svg','data/plantillas/e04_rf_log_template.csv'],
    'simulated/e04_s': ['sentinel/distance_model.py','tests/test_distance_model.py','evidence/ejecucion_reproducida_2026/e04s_eventos_2000.csv','evidence/ejecucion_reproducida_2026/e04s_parametros_modelo.json','evidence/ejecucion_reproducida_2026/e04s_pdr_por_distancia.csv','figures/E04S_PDR_DISTANCIA_MODELO.png','figures/E04_PDR_distancia_plan.svg'],
    'pending_physical/e05': ['docs/PROTOCOLO_CAMPO_FUTURO.md','releases/etapa_03/docs/PROTOCOLOS_E05_E06.md','releases/etapa_03/data/campo_plantillas/sentinel_05_campo_E05_LaPaz_P01_P06.csv'],
    'pending_physical/e06': ['docs/PROTOCOLO_CAMPO_FUTURO.md','releases/etapa_03/docs/PROTOCOLOS_E05_E06.md','releases/etapa_03/data/campo_plantillas/E06_real_vacio.csv'],
}
SHARED = ['data/observados/SHA256SUMS.txt','evidence/ejecucion_reproducida_2026/SHA256SUMS.txt','docs/COMANDOS_DE_LABORATORIO_E01_E04.md','docs/PROTOCOLO_EXPERIMENTAL.md','docs/RESULTADOS_Y_PROCEDENCIA.md','docs/REPRODUCIR_EJECUCIONES.md','docs/PRIVACIDAD_ETICA.md','docs/FINANZAS_MODELO_PILOTO.md','docs/INFORME_CIENTIFICO_FINAL_2026.md','docs/OBSERVACIONES_01_12_CORREGIDAS.md','data/modelos/SENTINEL_CAPEX_OPEX_2026.csv','scripts/validate_budget.py','tests/test_finances.py','reports/SENTINEL_Informe_General_Final_2026.docx','reports/SENTINEL_Informe_General_Final_2026.pdf','SENTINEL_Informe_General_Final_2026.pdf']


def index(root):
    if git(root, 'branch', '--show-current') != 'integration/sentinel-completo':
        die('Rama incorrecta.')
    def link(parent, path):
        rel = os.path.relpath(path, parent).replace(os.sep, '/')
        return '[' + path.relative_to(root).as_posix() + '](' + quote(rel, safe='/') + ')'
    for sub, paths in [('', SHARED)] + list(LINKS.items()):
        base = root/'experiments'/sub
        if not base.is_dir():
            print('NO EXISTE, revisar:', base)
            continue
        target = base/'indice_fuentes.md'
        if target.exists():
            print('YA EXISTE, no se sobrescribe:', target.relative_to(root))
            continue
        lines = ['# Fuentes y trazabilidad - ' + (sub or 'referencias compartidas'), '', 'Indice de rutas basado en el inventario. Revisar contenido y dependencias antes de retirar versiones. No constituye una validacion cientifica.', '']
        for rel in paths:
            a, b = root/rel, root/OLD/rel
            if a.is_file() and not a.is_symlink():
                lines.append('- ' + link(base,a) + (' (igualdad de bytes con la copia historica verificada)' if b.is_file() and not b.is_symlink() and identical(a,b) else ''))
                if b.is_file() and not b.is_symlink() and not identical(a,b):
                    lines.append('  - Variante historica diferente; revisar: ' + link(base,b))
            elif b.is_file() and not b.is_symlink():
                lines.append('- Pendiente de incorporacion: ' + link(base,b))
            else:
                lines.append('- Ruta no encontrada en las ubicaciones previstas: `' + rel + '`')
        if not sub:
            lines += ['', '## Nuevas simulaciones', '', 'G04, G05 y G06: consultar los README existentes. No se generan datos ni resultados.']
        with target.open('x',encoding='utf-8') as f:
            f.write('\n'.join(lines)+'\n')
        print('INDICE:',target.relative_to(root))
    print('Indices creados sin duplicar archivos de datos, codigo o documentos.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', default='.', help='Ruta del repositorio unificado (por defecto: directorio actual)')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--auditar', action='store_true', help='Generar informes; modo por defecto')
    mode.add_argument('--incorporar', nargs='+', metavar='RUTA', help='Copiar archivos elegidos a su ruta relativa de raiz; no sobrescribe')
    mode.add_argument('--vincular', action='store_true', help='Crear indices de fuentes en experiments sin copiar datos')
    parser.add_argument('--todo', action='store_true', help='Generar adicionalmente grupos de duplicados globales')
    parser.add_argument('--incluir-local', action='store_true', help='Incluir local_review y archive/packages en la auditoria local')
    parser.add_argument('--diffs', action='store_true', help='Guardar diferencias textuales privadas de archivos con la misma ruta')
    parser.add_argument('--salida', help='Directorio nuevo de informes fuera del repositorio')
    args=parser.parse_args()
    root=Path(args.repo).expanduser().resolve()
    try:
        if Path(git(root,'rev-parse','--show-toplevel')).resolve()!=root:
            die('Ejecutar desde la raiz del repositorio.')
    except (subprocess.CalledProcessError, FileNotFoundError):
        die('No se encontro un repositorio Git valido.')
    if not (root/OLD).is_dir() or (root/OLD).is_symlink() or not (root/'experiments').is_dir():
        die('Se requieren las carpetas SENTINEL_E01_E04 y experiments en la raiz unificada.')
    if args.incorporar:
        incorporate(root,args.incorporar)
    elif args.vincular:
        index(root)
    else:
        try:
            audit(root,args)
        except OSError as exc:
            die(f'No se pudo completar la auditoria: {exc}. No usar informes provisionales. Comprueba la ruta y pausa Copilot u otros procesos que modifiquen archivos antes de repetir.')

if __name__=='__main__':
    main()
