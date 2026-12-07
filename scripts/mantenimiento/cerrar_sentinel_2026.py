#!/usr/bin/env python3
"""Organize verified SENTINEL deliverables and prepare a reviewable Git worktree.
Never pushes, commits, overwrites source files, or deletes original files.
"""
import argparse, csv, datetime as dt, hashlib, json, os, re, stat, subprocess, sys, tempfile, zipfile
from pathlib import Path, PurePosixPath

EDITORIAL = '3403ab7d92f4debdc556fafb038b5dff80c1ca5c676ca15bd3e9ef5519873717'
FIRMWARE = '445930479b0ade2cdca28ef2dc8e74ed5464eb9baf02b8642cba56b508adbca6'
EDITION = 'docs/whitepaper/final/edicion_2026-12-05'
FW_EVIDENCE = 'evidence/firmware/compile_only_2026-12-05'
RUNS = ('20261205T080514958651Z_cbb797d9', '20261205T073635430720Z_262f3acd')
P0_RUN = '20261205T091010384030Z_fbb36c36'
LIMIT = 90 * 1024**2
ROOT_FILES = {'README.md','README_INTEGRATION.md','PROJECT_INDEX.md','README_G04_G06.md','LICENSE','CITATION.cff','.gitignore','.gitattributes','pyproject.toml','requirements.txt','requirements-analysis.txt','requirements-dev.txt','setup.py','setup.cfg'}
ROOTS = {'sentinel','sentinel_cierre','lab_sentinel','scripts','tests','legacy','experiments','src','notebooks','data','evidence','firmware','figures','docs','web','phases','reports','assets','videos','.github','.devcontainer'}
SKIP = {'.git','__pycache__','.venv','venv','node_modules','.pio','.platformio','.pytest_cache','.mypy_cache','.ipynb_checkpoints','build','dist','local_review','archive','packages','drafts','backup','backups','github-mcp-server','kali-mcp-server','sentinel_cierre_p0','sentinel_completo','sentinel_e01_e04','credentials','secrets'}
PRIVATE_WORDS = ('carta','oficio','convenio','cotizacion','cotización','acuse','acta_','actas','consentimiento_firmado','signed','privado','confidencial','credencial','credential','secret','token')
ALLOWED = {'.py','.cpp','.c','.h','.hpp','.ino','.sh','.ps1','.bat','.cmd','.md','.rst','.txt','.json','.csv','.tsv','.yaml','.yml','.toml','.ini','.cfg','.cff','.tex','.html','.css','.js','.ipynb','.svg','.png','.jpg','.jpeg','.webp','.pdf','.pptx','.docx','.xlsx','.mp4','.webm','.wav','.mp3','.bib','.m','.r','.gitignore','.gitkeep'}
MANUAL = {'.pdf','.pptx','.docx','.xlsx','.png','.jpg','.jpeg','.webp','.mp4','.webm','.wav','.mp3','.ipynb','.html','.svg'}
PATTERNS = [re.compile(p) for p in (rb'\bsk-[A-Za-z0-9_-]{20,}', rb'\bgh[pousr]_[A-Za-z0-9_]{20,}',rb'\bgithub_pat_[A-Za-z0-9_]{20,}',rb'\bAKIA[A-Z0-9]{16}\b',rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----',rb'\bxox[baprs]-[A-Za-z0-9-]{15,}')]

def fail(msg): raise SystemExit('DETENIDO: '+str(msg))
def check(cond,msg):
    if not cond: fail(msg)
def digest(data): return hashlib.sha256(data).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
def git(root,*args): return subprocess.check_output(['git','-C',str(root),*args])
def git_text(root,*args): return git(root,*args).decode('utf-8','replace').strip()
def run_git(root,*args): subprocess.run(['git','-C',str(root),*args],check=True)
def safe_rel(name):
    p=PurePosixPath(name)
    check(bool(p.parts) and not p.is_absolute() and '..' not in p.parts and '\\' not in name and ':' not in name and all(x not in ('','.','..') for x in p.parts),f'Ruta no permitida: {name}')
    return p.as_posix()
def safe(root,name):
    rel=safe_rel(name); p=root
    for part in PurePosixPath(rel).parts:
        p=p/part; check(not p.is_symlink(),f'Enlace simbolico: {p}')
    return p

def find_zip(repo,base,prefix,expected,explicit):
    if explicit: matches=[Path(explicit).expanduser()]
    else:
        # Windows source/repos/sentinel_integrado -> Windows user directory.
        home=repo.parent.parent.parent
        matches=sorted(set([* (home/'Downloads').glob(prefix+'*.zip'),*base.glob(prefix+'*.zip')]))
    good=[p for p in matches if p.is_file() and sha(p)==expected]
    check(good,f'No se encontro ZIP exacto {prefix}; indica su ruta con --editorial o --firmware. No se acepta una version distinta.')
    print('ZIP VERIFICADO:',good[0]); return good[0]

def zip_files(path,expected_count):
    with zipfile.ZipFile(path) as z:
        files={}; seen=set(); root=None
        for info in z.infolist():
            if info.is_dir(): continue
            n=safe_rel(info.filename); p=PurePosixPath(n)
            check(len(p.parts)>=2,'ZIP sin carpeta superior')
            if root is None: root=p.parts[0]
            check(root==p.parts[0],'ZIP con varias raices')
            rel=PurePosixPath(*p.parts[1:]).as_posix()
            check(rel.casefold() not in seen and not stat.S_ISLNK(info.external_attr>>16),'ZIP con colision/enlace: '+rel)
            seen.add(rel.casefold()); files[rel]=z.read(info)
    manifest=files.get('SHA256SUMS.txt'); check(manifest is not None,'ZIP sin manifiesto')
    declared={}
    for line in manifest.decode('utf-8-sig').splitlines():
        if not line.strip(): continue
        m=re.fullmatch(r'([0-9a-fA-F]{64})  (.+)',line); check(m,'Manifiesto no reconocido')
        rel=safe_rel(m.group(2)); check(rel not in declared,'Entrada repetida: '+rel); declared[rel]=m.group(1).lower()
    check(len(declared)==expected_count and set(files)==set(declared)|{'SHA256SUMS.txt'},'Numero o cobertura del manifiesto incorrecto')
    for n,h in declared.items(): check(digest(files[n])==h,'Hash incorrecto: '+n)
    print('MANIFIESTO:',len(declared),'archivos correctos');return files

def organize(repo,base,args):
    ed=zip_files(find_zip(repo,base,'SENTINEL_Whitepaper_Final_2026_Expediente_Editorial',EDITORIAL,args.editorial),94)
    fw=zip_files(find_zip(repo,base,'SENTINEL_CIERRE_P0_FIRMWARE_',FIRMWARE,args.firmware),57)
    entries={EDITION+'/'+n:b for n,b in ed.items()}
    for role in ('tx_original_29_10','rx_original_29_10'):
        for n in ('platformio.ini','src/main.cpp'):
            entries[f'firmware/compile_only/{role}/{n}']=fw[f'firmware/{role}/{n}']
    # Preserve all original compiler records and binaries privately, including original manifest.
    private='local_review/cierre_firmware_2026-12-05/'
    private_manifest=[]
    for n,b in fw.items():
        if not n.startswith('repositorio/') and n!='SHA256SUMS.txt':
            entries[private+n]=b;private_manifest.append(digest(b)+'  '+n+'\n')
    entries[private+'SHA256SUMS.txt']=''.join(sorted(private_manifest)).encode()
    entries[private+'ORIGINAL_ZIP_MANIFEST.txt']=fw['SHA256SUMS.txt']
    entries[private+'README.md']=b'Local subset. SHA256SUMS.txt verifies this subset; ORIGINAL_ZIP_MANIFEST.txt refers to the complete original ZIP. Do not publish these raw records automatically.\n'
    # The complete ZIP remains outside the repo. The subset manifest below is explicitly a new manifest.
    orig='firmware/tx_original_29_10/build/esp32s3_compile/'
    report=('# Firmware de cierre: bancos COMPILE_ONLY\n\n'
            'Corte: 05-12-2026. TX: compilacion ESP32-S3 DevKitC-1 completada; RX: incompleta. '
            'Los bancos incluyen RadioLib, pero no inicializan ni operan SX1262. No se valida firmware RF, placa fisica, ni compatibilidad de protocolo.\n\n'
            'Fuentes: `firmware/compile_only/tx_original_29_10/` y `firmware/compile_only/rx_original_29_10/`. '
            'El candidato 21/12 se conserva en `firmware/p0_candidate/`. Los logs, ELF, BIN y mapa originales '
            'se conservan localmente para revision, no se publican automaticamente.\n\n'
            'SHA-256 del ZIP fuente: `'+FIRMWARE+'`.\n\n'
            'SHA-256 de los binarios TX archivados:\n\n'+''.join(f'- `{n}`: `{digest(fw[orig+n])}`\n' for n in ('firmware.bin','firmware.elf','firmware.map'))+
            '\nNo cargar firmware ni irradiar RF. E05, E06, S-01, S11 y malla fisica: PEND.\n')
    entries[FW_EVIDENCE+'/README.md']=report.encode()
    public_manifest=[]
    for n,b in sorted(entries.items()):
        if n.startswith('firmware/compile_only/') or n==FW_EVIDENCE+'/README.md': public_manifest.append(digest(b)+'  '+n+'\n')
    # Relative paths here are relative to root and named accordingly.
    entries[FW_EVIDENCE+'/SHA256SUMS_FROM_REPO_ROOT.txt']=''.join(public_manifest).encode()
    note=('# SENTINEL 2026 - cierre documental\n\n'
          '- [Whitepaper definitivo (99 paginas)](../'+EDITION+'/SENTINEL_Whitepaper_Final_2026.pdf)\n'
          '- [HTML imprimible](../'+EDITION+'/SENTINEL_Whitepaper_Final_2026.html)\n'
          '- [Formulario LaTeX](../'+EDITION+'/SENTINEL_Formulario_Final_2026.tex)\n'
          '- [Matriz de indicadores](../'+EDITION+'/SENTINEL_Matriz_Final_Indicadores_2026.csv)\n'
          '- [Observaciones de ambos carteles](../'+EDITION+'/matriz_observaciones_carteles.csv)\n'
          '- [Estado del firmware](../'+FW_EVIDENCE+'/README.md)\n\n'
          'Nivel 2; E01-E03 son banco local, E04/E04-S/G04-G06/RF-MH/P0 son modelos. '
          'Windows y WSL: 44/44 pruebas historicas por entorno; P0: 13/13 separadas y 6 archivos de corrida verificados. '
          'No afirmar 57 pruebas integradas hasta una corrida nueva. Pruebas fisicas y autorizaciones: PEND. '
          'Validacion offline definitiva y CI/Codespaces deben comprobarse por separado.\n\n'
          'Ejecutar desde la raiz:\n\n```bash\npython3 -m lab_sentinel.jury --full\npython3 -m sentinel_cierre --output-root runs/p0\n```\n')
    entries['docs/CIERRE_2026.md']=note.encode()
    # Preflight all writes before creating anything.
    pending=[]
    for n,b in sorted(entries.items()):
        p=safe(repo,n)
        if p.exists(): check(p.is_file() and sha(p)==digest(b),'Colision: '+n+' (no se sobreescribe)')
        else: pending.append((p,b))
    print('Archivos nuevos:',len(pending),'identicos:',len(entries)-len(pending))
    if not args.apply:
        print('PLAN: no se modifico nada.');return
    for p,b in pending:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f: f.write(b)
    for n,b in entries.items(): check(sha(safe(repo,n))==digest(b),'Verificacion posterior fallo: '+n)
    print('ORGANIZACION VERIFICADA:',len(entries),'archivos. Originales intactos.')

def reason(rel):
    p=PurePosixPath(rel); parts=[x.casefold() for x in p.parts]; name=parts[-1]
    if any(x in SKIP for x in parts): return 'historico/local/cache'
    if name.startswith('.env') or name in ('hosts.yml','settings.local.json','mcp.json','credentials.json','secrets.json','tokens.json','id_rsa','id_ed25519') or p.suffix.lower() in ('.pem','.key','.p12','.pfx','.jks','.zip','.7z','.rar','.exe','.dll','.elf','.bin','.map','.log'): return 'credencial/binario/paquete/log: revisar aparte'
    if any(w in x for x in parts for w in PRIVATE_WORDS): return 'nombre potencialmente privado: revisar aparte'
    if len(parts)==1:
        return '' if p.name in ROOT_FILES or p.name.startswith('requirements') and p.suffix=='.txt' else 'raiz no aprobada'
    if p.parts[0] not in ROOTS: return 'fuera de alcance activo'
    if p.parts[0]=='.github' and len(parts)>1 and parts[1] not in ('workflows','issue_template','pull_request_template'): return 'configuracion local/instrucciones de agente'
    # Keep the historical run directories only in their curated evidence copy.
    if p.parts[0]=='docs' and 'whitepaper' in parts and not rel.startswith(EDITION+'/') and p.suffix.lower() not in ('.md','.tex'): return 'version documental anterior; conservar local'
    if p.parts[0]=='docs' and 'referencias' in parts and p.suffix.lower() in ('.pdf','.docx'): return 'fuente externa; revisar licencia antes de redistribuir'
    if p.suffix.lower() not in ALLOWED and name not in ('.gitkeep','.gitignore','license','makefile'): return 'extension no seleccionada'
    return ''

def scan(root,rel):
    p=safe(root,rel)
    if p.stat().st_size>LIMIT: return 'supera limite conservador de 90 MiB'
    # Text and XML/JSON/HTML scan, no printing secrets. Binary contents require human review.
    if p.suffix.lower() not in {'.pdf','.png','.jpg','.jpeg','.webp','.pptx','.docx','.xlsx','.mp4','.webm','.wav','.mp3'}:
        data=p.read_bytes()
        if any(rx.search(data) for rx in PATTERNS): return 'patron de credencial; inspeccion privada necesaria'
    return ''

def verified_run(root):
    p=root/'SHA256SUMS.json'; check(p.is_file(),'Falta manifiesto: '+str(root))
    items=json.loads(p.read_bytes()); check(isinstance(items,dict) and items,'Manifiesto invalido')
    for rel,rec in items.items():
        expected=rec if isinstance(rec,str) else rec['sha256']
        check(sha(safe(root,rel))==expected,'Hash incorrecto: '+str(root/rel))
    found={q.relative_to(root).as_posix() for q in root.rglob('*') if q.is_file()}
    check(found==set(items)|{'SHA256SUMS.json'},'Archivos extra o faltantes: '+str(root))
    return found

def prepare(repo,base,args):
    check(git_text(repo,'branch','--show-current')=='integration/sentinel-completo','Rama de origen inesperada')
    url=git_text(repo,'remote','get-url','origin')
    check(url.rstrip('/').removesuffix('.git') in ('https://github.com/mitchelfalcon/Sentinel_E01_E04','git@github.com:mitchelfalcon/Sentinel_E01_E04','ssh://git@github.com/mitchelfalcon/Sentinel_E01_E04'),'origin no es el repositorio esperado')
    check(subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor','origin/main','HEAD']).returncode==0,'origin/main avanzo o divergio; revisar cambios remotos antes de crear la publicacion')
    for n in (EDITION+'/SENTINEL_Whitepaper_Final_2026.pdf','docs/CIERRE_2026.md','sentinel_cierre/__main__.py','tests/test_closure.py','lab_sentinel/jury.py',FW_EVIDENCE+'/README.md'):
        check(safe(repo,n).is_file(),'Falta archivo necesario: '+n)
    picks={}; omitted=[]
    user_excluded=[]
    if args.excluir:
        user_excluded=[safe_rel(x.strip().rstrip('/')) for x in Path(args.excluir).read_text(encoding='utf-8-sig').splitlines() if x.strip() and not x.lstrip().startswith('#')]
    # Walk selected roots; do not trust .gitignore as a privacy boundary.
    for item in repo.iterdir():
        if item.is_symlink(): omitted.append((item.name,'enlace simbolico'));continue
        if item.is_file(): candidates=[item]
        elif item.name in ROOTS:
            candidates=[]
            for current,dirs,files in os.walk(item,followlinks=False):
                cur=Path(current)
                keep=[]
                for d in sorted(dirs):
                    r=(cur/d).relative_to(repo).as_posix()
                    if (cur/d).is_symlink() or d.casefold() in SKIP or any(w in d.casefold() for w in PRIVATE_WORDS): omitted.append((r+'/','directorio privado/local/cache'))
                    else: keep.append(d)
                dirs[:]=keep
                candidates.extend(cur/f for f in files)
        else: omitted.append((item.name+'/','directorio fuera del alcance'));continue
        for p in candidates:
            rel=p.relative_to(repo).as_posix()
            if p.is_symlink() or not p.is_file(): omitted.append((rel,'no es archivo ordinario'));continue
            why=('exclusion manual' if any(rel==x or rel.startswith(x+'/') for x in user_excluded) else '') or reason(rel) or scan(repo,rel)
            if why: omitted.append((rel,why));continue
            picks[rel]=p
    # Preserve curated verified runs; their logs/manifests must remain intact. Do not silently filter them.
    for run_id in RUNS:
        root=repo/'runs/jury'/run_id
        files=verified_run(root)
        for n in sorted(files):
            p=safe(root,n); rel=f'evidence/jury/{run_id}/{n}'
            check(not any(rel==x or rel.startswith(x+'/') for x in user_excluded),'No excluir archivos de una corrida verificada de forma aislada: '+rel)
            check(not scan(root,n),'Corrida contiene archivo sensible/grande: '+n)
            if rel in picks: check(sha(picks[rel])==sha(p),'Colision de corrida: '+rel)
            picks[rel]=p
    # Complete protected groups are required as-is. Logs of P0 reference are safe only after explicit review.
    for relroot in (f'evidence/p0/reproduced/{P0_RUN}','evidence/p0/sample_results/20261205T083112477982Z_b22cc47d'):
        root=safe(repo,relroot)
        for n in verified_run(root):
            check(relroot+'/'+n in picks,'Archivo de corrida excluido: '+relroot+'/'+n)
    for n in ('evidence/p0/sample_results/cpp.log','evidence/p0/sample_results/test.log','evidence/p0/sample_results/cross_language_check.txt','evidence/p0/sample_results/compiler_version.txt'):
        p=safe(repo,n); check(p.is_file() and not scan(repo,n),'Revisar evidencia de referencia: '+n);check(not any(n==x or n.startswith(x+'/') for x in user_excluded),'Exclusion de evidencia obligatoria: '+n);picks[n]=p
    # An exact editorial ZIP has already been verified, and every file must be selected.
    edroot=repo/EDITION
    for p in edroot.rglob('*'):
        if p.is_file(): check(p.relative_to(repo).as_posix() in picks,'Archivo editorial excluido: '+p.name)
    for required in ('sentinel_cierre/__main__.py','tests/test_closure.py','lab_sentinel/jury.py','docs/CIERRE_2026.md',FW_EVIDENCE+'/README.md'):
        check(required in picks,'Archivo obligatorio excluido: '+required)
    # Exclude actual build artifacts and the original nested P0. Keep sources only.
    cases={}; rows=[]
    for n,p in sorted(picks.items()):
        check(n.casefold() not in cases,'Colision de mayusculas: '+n);cases[n.casefold()]=n
        rows.append((n,sha(p),p.stat().st_size,'REVISAR_VISUAL' if p.suffix.lower() in MANUAL else 'REVISAR_TEXTO'))
    check(rows,'No hay archivos seleccionados')
    # This directory is outside the repo, and is not included in the publication.
    review=Path(tempfile.mkdtemp(prefix='sentinel_publicacion_revision_',dir=base))
    with (review/'INCLUIDOS.tsv').open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t');w.writerow(['ruta','sha256','bytes','revision']);w.writerows(rows)
    with (review/'EXCLUIDOS.tsv').open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t');w.writerow(['ruta','motivo']);w.writerows(sorted(set(omitted)))
    print('CANDIDATOS:',len(rows),'EXCLUSIONES:',len(omitted),'REVISION:',review)
    if not args.apply:
        print('PLAN: sin modificaciones al repositorio.');return
    stamp=dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    pub=repo.parent/f'sentinel_publicacion_{stamp}'; branch=f'publication/sentinel-2026-{stamp}'
    check(not pub.exists(),'Carpeta de publicacion ya existe')
    run_git(repo,'worktree','add','--no-checkout','-b',branch,str(pub),'origin/main')
    if subprocess.run(['git','-C',str(pub),'rev-parse','--verify','@{upstream}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0:
        run_git(pub,'branch','--unset-upstream')
    run_git(pub,'read-tree','HEAD')
    for n,h,size,_ in rows:
        src=picks[n]; dest=safe(pub,n);check(not dest.exists(),'Destino inesperado: '+n)
        dest.parent.mkdir(parents=True,exist_ok=True)
        with src.open('rb') as f,dest.open('xb') as g:
            for b in iter(lambda:f.read(1024*1024),b''):g.write(b)
        check(dest.stat().st_size==size and sha(dest)==h,'Archivo cambio durante copia: '+n)
    # Exact bytes matter for manifests and recorded source hashes. Preserve other existing attributes.
    attr=pub/'.gitattributes'; old=attr.read_text(encoding='utf-8') if attr.exists() else ''
    attr.write_text(old.rstrip()+'\n# Preserve exact bytes for published reproducibility evidence.\n* -text\n**/* -text\n',encoding='utf-8')
    ignore=pub/'.gitignore'; old=ignore.read_text(encoding='utf-8') if ignore.exists() else ''
    ignore.write_text(old.rstrip()+'\n# Local build, execution, and private material\n/runs/\n/local_review/\n/archive/\n/.venv/\n**/__pycache__/\n**/.pio/\n.env\n.env.*\n*.pem\n*.key\n',encoding='utf-8')
    # Add a visible entry point without altering the original README in the integration tree.
    readme=pub/'README.md'; old=readme.read_text(encoding='utf-8-sig') if readme.exists() else '# SENTINEL\n'
    banner='## Edicion final 2026\n\n[Whitepaper y estado de cierre](docs/CIERRE_2026.md). Nivel 2; resultados de software y simulacion, no certificacion RF ni conexion C5/911.\n\n'
    if banner not in old: readme.write_text(banner+old,encoding='utf-8')
    # Update planned hashes after only these intentional candidate edits.
    rows=[]
    for n in sorted(set(picks)|{'.gitattributes','.gitignore','README.md'}):
        p=safe(pub,n);rows.append((n,sha(p),p.stat().st_size,'REVISAR_VISUAL' if p.suffix.lower() in MANUAL else 'REVISAR_TEXTO'))
    with (review/'INCLUIDOS.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t');w.writerow(['ruta','sha256','bytes','revision']);w.writerows(rows)
    (review/'ubicacion.txt').write_text(str(pub)+'\n',encoding='utf-8')
    (base/'sentinel_publicacion_actual.txt').write_text(str(pub)+'\n',encoding='utf-8')
    (base/'sentinel_publicacion_revision_actual.txt').write_text(str(review)+'\n',encoding='utf-8')
    print('PUBLICACION PREPARADA:',pub,'\nREVISION:',review,'\nRAMA:',branch,'\nNO SE HIZO COMMIT NI PUSH.')

def audit(pub,review):
    check(git_text(pub,'branch','--show-current').startswith('publication/sentinel-2026-'),'Auditar solo la rama limpia')
    # Git index after git add -A. All entries must be exactly those reviewed.
    rows={r['ruta']:r for r in csv.DictReader((review/'INCLUIDOS.tsv').open(encoding='utf-8'),delimiter='\t')}
    entries={}
    for record in git(pub,'ls-files','--stage','-z').split(b'\0'):
        if not record:continue
        meta,name=record.split(b'\t',1);mode,oid,stage=meta.decode().split();rel=name.decode('utf-8')
        check(mode in ('100644','100755') and stage=='0','Gitlink, enlace o conflicto: '+rel)
        entries[rel]=oid
    check(set(entries)==set(rows),'Indice distinto al inventario. Faltan: '+str(sorted(set(rows)-set(entries))[:20])+'; Extras: '+str(sorted(set(entries)-set(rows))[:20]))
    problems=[]
    for n,r in rows.items():
        p=safe(pub,n);check(p.is_file(),'Falta archivo: '+n)
        if sha(p)!=r['sha256']:problems.append(n+' (modificado desde inventario)');continue
        blob=git(pub,'cat-file','blob',entries[n]);
        if digest(blob)!=r['sha256']:problems.append(n+' (Git modifico bytes por atributos/filtros)')
        if scan(pub,n):problems.append(n+' (revisar seguridad/tamano)')
    check(not problems,'\n'.join(problems[:40]))
    print('AUDITORIA TECNICA OK:',len(rows),'archivos staged; hashes exactos, sin gitlinks ni archivos fuera de inventario.')
    print('PEND: revision humana de privacidad, licencias, documentos e imagenes. Escaneo no exhaustivo.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('organizar','preparar','auditar'));p.add_argument('--repo',required=True,type=Path);p.add_argument('--base',type=Path);p.add_argument('--editorial');p.add_argument('--firmware');p.add_argument('--review',type=Path);p.add_argument('--excluir',help='Archivo UTF-8 con rutas relativas adicionales que deben permanecer privadas, una por linea');p.add_argument('--apply',action='store_true');a=p.parse_args()
    repo=a.repo.resolve();base=(a.base or repo.parent.parent/'backups').resolve();check(base.is_dir(),'Falta carpeta backups');check(repo.is_dir(),'Falta repo')
    if a.action=='auditar': check(a.review is not None,'Indica --review');audit(repo,a.review.resolve());return
    check(git_text(repo,'rev-parse','--show-toplevel')==str(repo),'Ruta no es raiz Git')
    if a.action=='organizar': organize(repo,base,a)
    else: prepare(repo,base,a)
if __name__=='__main__': main()
