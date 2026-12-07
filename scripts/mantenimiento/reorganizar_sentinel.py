#!/usr/bin/env python3
"""Organize SENTINEL imports without overwriting files or publishing anything.
Run from Kali/WSL. Default: preview. --apply: verify backup, then move.
"""
import argparse
import csv
import filecmp
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from datetime import datetime

DEFAULT_REPO = Path('/mnt/c/Users/naile/source/repos/sentinel_integrado')
BRANCH = 'integration/sentinel-completo'
SKIP = {'.git', '.venv', 'venv', '__pycache__', 'node_modules', '.vs'}
ROOT_MAP = {
    'Cartas': 'local_review/letters',
    'Cartel': 'docs/posters',
    'Codigos Completos': 'src/imported',
    'Documentos Anteriores': 'local_review/archive',
    'Foro Investigación': 'local_review/research_forum',
    'Graficos Whitepaper': 'assets/whitepaper_graphics',
    'Html': 'web',
    'Imagenes': 'assets/images',
    'Pendiente Diseño Whitepaper': 'docs/whitepaper/drafts',
    'PowerPoint': 'docs/presentations',
    'Prewhitepaper': 'docs/whitepaper/preliminary',
    'Videos': 'assets/videos',
    'Vinculacion': 'local_review/partnerships',
}
GITHUB_MAP = {
    'Docs': 'docs/whitepaper/final',
    'SENTINEL_Cartel_y_Anexos_UHD8K': 'assets/posters_8k',
    'Sentinel_E01_E04': 'archive/versions/e01_e04',
    'Sentinel_E01_E04_Etapa3_Completo': 'releases/etapa_03_package',
    'Sentinel_E01_E04_Etapa3_Completo (1)': 'archive/versions/etapa_03_copy_01',
    'SENTINEL_Fase_IV_Expediente_Institucional_Completo': 'local_review/institutional/etapa_04',
    'SENTINEL_Formulario_LaTeX_PNG': 'assets/formulas',
    'SENTINEL_Laminas_Graficas_PNG_I_VII': 'assets/whitepaper_sheets',
    'SENTINEL_Sistema_Completo_Universal_2026': 'releases/sistema_universal',
    'Zip': 'archive/packages/zip_01',
    'ZIP 2': 'archive/packages/zip_02',
    'Sentinel-Completo.zip': 'archive/packages/sentinel-completo.zip',
}
PHASES = {
    'phase_01_research': ('Investigacion y fundamentos', 'Documentacion preliminar, contexto, metodologia y fuentes.\n\n- [Whitepaper](../../docs/whitepaper/)\n- Material de foro: `local_review/research_forum/` (solo local).'),
    'phase_02_engineering': ('Desarrollo e ingenieria', 'Codigo, arquitectura, firmware e interfaces.\n\n- [Codigo importado](../../src/)\n- [Interfaces](../../web/)\n- [Versiones](../../releases/)'),
    'phase_03_validation': ('Validacion experimental y simulacion', 'Distinguir resultados observados, simulados y pendientes.\n\n- [Experimentos](../../experiments/)\n- [Entrega de etapa 3](../../releases/etapa_03/)'),
    'phase_04_institutional_pilot': ('Vinculacion y preparacion del piloto', 'Expediente institucional en `local_review/institutional/etapa_04/` (solo local hasta revision).\n\nLos ensayos fisicos E05/E06 y el piloto comunitario no se consideran completados.'),
}
EXPERIMENTS = {
    'observed': ['e01', 'e02', 'e03'],
    'simulated': ['e04', 'e04_s', 'g04', 'g05', 'g06'],
    'pending_physical': ['e05', 'e06'],
}


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, text=True, check=True, stdout=subprocess.PIPE).stdout.strip()


def exists(p):
    return p.exists() or p.is_symlink()


def identical(a, b):
    if a.is_symlink() or b.is_symlink():
        return a.is_symlink() and b.is_symlink() and os.readlink(a) == os.readlink(b)
    if a.is_dir() and b.is_dir():
        return subprocess.run(['diff', '-qr', '--no-dereference', '--', str(a), str(b)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if a.is_file() and b.is_file():
        return filecmp.cmp(a, b, shallow=False)
    return False


def safe_name(s, separator='_'):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', s)
    s = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s)
    s = re.sub(r'[^a-zA-Z0-9]+', separator, s).strip(separator).lower()
    if not s or s in {'con','prn','aux','nul',*(f'com{i}' for i in range(1,10)),*(f'lpt{i}' for i in range(1,10))}:
        s = 'item' + (separator + s if s else '')
    return s


def choose_name(p, is_dir):
    name = p.name
    if name.startswith('.') or name.casefold() in {'readme.md','license','license.md','citation.cff','changelog.md','makefile','cmakelists.txt','dockerfile','package.json','package-lock.json','pyproject.toml','requirements.txt','setup.py','setup.cfg','__init__.py','__main__.py','conftest.py','index.html','tsconfig.json'}:
        return name
    if is_dir:
        return safe_name(name)
    suffix = ''.join(p.suffixes[-2:]) if name.lower().endswith(('.tar.gz','.tar.bz2','.tar.xz')) else p.suffix
    stem = name[:-len(suffix)] if suffix else name
    sep = '-' if suffix.lower() == '.md' else '_'
    return safe_name(stem, sep) + suffix.lower()


def rename_report(repo, output):
    count = 0
    with output.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f, delimiter='\t')
        writer.writerow(['ruta_actual','nombre_propuesto','tipo','estado'])
        for current, dirs, files in os.walk(repo, followlinks=False):
            dirs[:] = sorted(d for d in dirs if d not in SKIP)
            names = [(n, True) for n in dirs] + [(n, False) for n in sorted(files) if n != '.git']
            proposals = [(n, is_dir, choose_name(Path(n), is_dir)) for n, is_dir in names]
            by_target = {}
            for n, is_dir, proposed in proposals:
                by_target.setdefault(proposed.casefold(), []).append(n)
            existing = {n.casefold() for n, _ in names}
            for n, is_dir, proposed in proposals:
                if n == proposed:
                    continue
                collision = len(by_target[proposed.casefold()]) > 1 or (proposed.casefold() in existing and proposed.casefold() != n.casefold())
                writer.writerow([(Path(current)/n).relative_to(repo).as_posix(), proposed, 'carpeta' if is_dir else 'archivo', 'COLISION: resolver manualmente' if collision else 'REVISAR REFERENCIAS ANTES DE RENOMBRAR'])
                count += 1
    return count


def create_if_missing(p, content):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not exists(p):
        p.write_text(content, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--plan', action='store_true')
    mode.add_argument('--apply', action='store_true')
    parser.add_argument('--repo', type=Path, default=DEFAULT_REPO)
    parser.add_argument('--backup-dir', type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    root = repo/'sentinel_completo'
    if not repo.is_dir() or not root.is_dir():
        raise SystemExit('ERROR: No se encuentra el repositorio o sentinel_completo.')
    if Path(run(['git','rev-parse','--show-toplevel'], repo)).resolve() != repo:
        raise SystemExit('ERROR: La ruta no es la raiz del repositorio.')
    if run(['git','branch','--show-current'], repo) != BRANCH:
        raise SystemExit('ERROR: Cambia a integration/sentinel-completo antes de continuar.')
    if subprocess.run(['git','diff','--cached','--quiet'], cwd=repo).returncode != 0:
        raise SystemExit('ERROR: Hay cambios preparados en el indice. Revisalos antes de mover archivos.')
    # Do not accidentally move independent repositories or submodule metadata.
    nested = run(['find', '.', '-path', './.git', '-prune', '-o', '-name', '.git', '-print', '-prune'], repo)
    if nested:
        raise SystemExit('ERROR: Repositorios Git internos detectados. Revisar antes de mover:\n'+nested)
    if root.is_symlink():
        raise SystemExit('ERROR: sentinel_completo es un enlace simbolico.')
    planned = []
    reserved = set()

    def put(src, target):
        if not exists(src):
            return
        dst = root/target
        reason = 'organizar'
        if exists(dst):
            if identical(src, dst):
                dst = root/'local_review'/'duplicate_copies'/src.relative_to(repo)
                reason = 'copia identica conservada localmente'
            else:
                # Never merge two different trees automatically.
                dst = dst.with_name(dst.stem+'_imported_root'+dst.suffix) if dst.is_file() else dst.with_name(dst.name+'_imported_root')
                reason = 'version diferente conservada por separado'
        base = dst
        counter = 2
        while exists(dst) or str(dst).casefold() in reserved:
            dst = base.with_name(base.stem+f'_{counter:02d}'+base.suffix) if src.is_file() else base.with_name(base.name+f'_{counter:02d}')
            counter += 1
        # Prevent traversing a symlink when creating the destination.
        if any(p.is_symlink() for p in dst.parents if p != repo and repo in p.parents):
            raise SystemExit('ERROR: Destino con enlace simbolico: '+str(dst))
        reserved.add(str(dst).casefold())
        planned.append((src,dst,reason))

    for name, target in ROOT_MAP.items():
        put(repo/name, target)
    gh = repo/'Github'
    if gh.is_symlink():
        raise SystemExit('ERROR: Github es un enlace simbolico.')
    if gh.is_dir():
        for name, target in GITHUB_MAP.items():
            put(gh/name, target)
        for item in sorted(gh.iterdir()):
            if item.name not in GITHUB_MAP:
                put(item, 'local_review/github_unclassified/'+choose_name(item, item.is_dir()))

    print('REPOSITORIO:', repo)
    print('RAMA:', BRANCH)
    print('MODO:', 'APLICAR' if args.apply else 'VISTA PREVIA')
    for src,dst,reason in planned:
        print(f'{src.relative_to(repo)} -> {dst.relative_to(repo)} [{reason}]')
    print(f'\n{len(planned)} movimientos propuestos. El codigo historico de la raiz queda intacto.')
    print('Se prepararan cuatro indices de fase y carpetas experimentales por tipo de evidencia.')
    if not args.apply:
        print('Vista previa terminada. No se modifico ningun archivo.')
        return

    backup_parent = (args.backup_dir or repo.parent.parent/'backups').resolve()
    if backup_parent == repo or repo in backup_parent.parents:
        raise SystemExit('ERROR: El respaldo debe estar fuera del repositorio.')
    backup_parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    backup = backup_parent/f'sentinel_integrado_{stamp}'
    backup.mkdir()
    print('\nCreando respaldo completo, incluidos los metadatos Git:', backup, flush=True)
    subprocess.run(['rsync','-rlt','--',str(repo)+'/',str(backup)+'/'], check=True)
    verify = run(['rsync','-rlcn','--itemize-changes','--',str(repo)+'/',str(backup)+'/'])
    if verify:
        raise SystemExit('ERROR: La verificacion del respaldo detecto diferencias. No se movieron archivos.\n'+verify)
    print('Respaldo verificado por contenido.', flush=True)
    manifest = backup_parent/f'sentinel_movimientos_{stamp}.tsv'
    with manifest.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['origen','destino','motivo'])
        for src,dst,reason in planned:
            if exists(dst):
                raise SystemExit('ERROR: El destino aparecio durante la ejecucion: '+str(dst))
            dst.parent.mkdir(parents=True, exist_ok=True)
            src.rename(dst)
            w.writerow([str(src.relative_to(repo)),str(dst.relative_to(repo)),reason])
            f.flush()
    if gh.is_dir() and not any(gh.iterdir()):
        gh.rmdir()

    # Additional exclusions appended without overwriting existing rules.
    ignore = root/'.gitignore'
    rules = ['# SENTINEL - revision previa a publicacion', '/local_review/', '/archive/packages/', 'cartas_institucionales/', '.env', '.env.*', '*.pem', '*.key', 'credentials.json', 'secrets.json', 'hosts.yml', '__pycache__/', '.venv/', 'venv/', 'node_modules/']
    existing = ignore.read_text(encoding='utf-8', errors='replace') if ignore.is_file() else ''
    if '# SENTINEL - revision previa a publicacion' not in existing:
        with ignore.open('a', encoding='utf-8') as f:
            f.write('\n'+'\n'.join(rules)+'\n')
    for phase,(title,description) in PHASES.items():
        create_if_missing(root/'phases'/phase/'README.md',f'# {title}\n\n{description}\n')
    create_if_missing(root/'phases'/'README.md','# Fases de organizacion propuestas\n\n'+''.join(f'- [{v[0]}]({k}/README.md)\n' for k,v in PHASES.items())+'\nEste indice organiza el material; no certifica que una fase historica haya concluido.\n')
    for group, ids in EXPERIMENTS.items():
        for exp in ids:
            folder = root/'experiments'/group/exp
            status = 'Observado segun la directriz; revisar evidencia original.' if group == 'observed' else ('Pendiente de validacion fisica.' if group == 'pending_physical' else ('Simulado/modelado segun la directriz; revisar evidencia original.' if exp.startswith('e') else 'Simulacion propuesta; resultados no certificados.'))
            create_if_missing(folder/'README.md',f'# SENTINEL {exp.upper()}\n\nTipo: {group}.\n\nEstado: {status}\n\nNo inventar datos ni resultados.\n')
            for sub in ('src','config','docs','tests','data','results'):
                d = folder/sub
                d.mkdir(parents=True, exist_ok=True)
                if not any(d.iterdir()):
                    create_if_missing(d/'.gitkeep','')
    create_if_missing(root/'PROJECT_INDEX.md','# SENTINEL - indice de integracion\n\n- [Fases](phases/README.md)\n- [Experimentos](experiments/)\n- [Documentacion](docs/)\n- [Recursos visuales](assets/)\n- [Versiones](releases/)\n\n`local_review/` y `archive/packages/` quedan excluidos inicialmente de Git. El contenido historico de la raiz se conserva para no romper dependencias.\n')
    report = backup_parent/f'sentinel_nombres_propuestos_{stamp}.tsv'
    count = rename_report(repo, report)
    print('\nORGANIZACION LOCAL COMPLETADA')
    print('Respaldo:', backup)
    print('Registro de movimientos:', manifest)
    print(f'Propuestas de nombres ({count}, no aplicadas):', report)
    print('No se ejecuto git add, commit, push ni merge.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as e:
        print('ERROR:', e, file=sys.stderr)
        print('Si ya se iniciaron movimientos, conserva el respaldo y el registro; no repitas a ciegas.', file=sys.stderr)
        sys.exit(1)
