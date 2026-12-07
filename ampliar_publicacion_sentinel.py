#!/usr/bin/env python3
"""Ampliar una publicacion SENTINEL existente. No cambia el maestro, no hace commit/push."""
import argparse, csv, hashlib, io, os, re, shutil, subprocess, tempfile, zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import quote

ROOTS = set('phases src videos reports releases sentinel sentinel_cierre lab_sentinel scripts tests legacy experiments notebooks data evidence firmware figures docs web assets .github .devcontainer'.split())
SKIP = set('.git .venv venv __pycache__ node_modules .pio .platformio .pytest_cache .mypy_cache .ipynb_checkpoints build dist local_review archive packages drafts backup backups credentials secrets sentinel_cierre_p0 sentinel_completo sentinel_e01_e04 github-mcp-server kali-mcp-server .vs'.split())
EXT = set('.py .cpp .c .h .hpp .ino .sh .ps1 .bat .cmd .md .rst .txt .json .csv .tsv .yaml .yml .toml .ini .cfg .cff .tex .bib .html .css .js .ipynb .svg .png .jpg .jpeg .webp .gif .pdf .pptx .docx .xlsx .mp4 .mov .mkv .webm .wav .mp3 .m .r .gitignore .gitkeep'.split())
VISUAL = set('.pdf .docx .pptx .xlsx .png .jpg .jpeg .webp .gif .svg .mp4 .mov .mkv .webm .wav .mp3 .ipynb .html'.split())
BINARY = VISUAL - {'.svg','.ipynb','.html'}
PRIVATE = ('carta','oficio','convenio','cotizacion','cotización','acuse','acta_','actas','consentimiento_firmado','signed','privado','confidencial','credencial','credential','secret')
SECRET = re.compile(rb'\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{15,})\b|-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----')
LIMIT = 90*1024**2
PDFS = ['SENTINEL_7_206_paginas_revision_Youden.pdf','SENTINEL_7_50_paginas_revision_Youden.pdf']
ED = 'docs/whitepaper/final/edicion_2026-12-06'
FIELDS = ['destino','origen','sha256','bytes','anterior','accion','revision']

def require(ok, msg):
    if not ok: raise SystemExit('DETENIDO: '+str(msg))
def git(root,*args, data=None):
    return subprocess.check_output(['git','-C',str(root),*args],input=data)
def gt(root,*args): return git(root,*args).decode('utf-8').strip()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def safe(root,rel):
    x=PurePosixPath(rel)
    require(x.parts and not x.is_absolute() and '..' not in x.parts and '\\' not in rel and ':' not in rel and not any(ord(c)<32 for c in rel), 'ruta no valida: '+rel)
    p=root
    for part in x.parts:
        p=p/part; require(not p.is_symlink(),'enlace simbolico: '+str(p))
    return p
def index(root):
    result={}
    for rec in git(root,'ls-files','--stage','-z').split(b'\0'):
        if not rec:continue
        meta,name=rec.split(b'\t',1); mode,oid,stage=meta.decode().split(); n=name.decode('utf-8')
        require(mode in ('100644','100755') and stage=='0','gitlink, enlace o conflicto: '+n)
        result[n]=oid
    return result
def reason(p,rel):
    q=PurePosixPath(rel); parts=[s.casefold() for s in q.parts]; name=parts[-1]
    if any(s in SKIP for s in parts):return 'copia local, dependencia o paquete redundante'
    if name.startswith('.env') or name in {'hosts.yml','mcp.json','settings.local.json','credentials.json','tokens.json','secrets.json','id_rsa','id_ed25519'}:return 'configuracion privada'
    if any(w in s for s in parts for w in PRIVATE):return 'posible documento privado: aprobacion separada'
    if q.parts[0]=='.github' and len(parts)>1 and parts[1] not in {'workflows','issue_template','pull_request_template'}:return 'configuracion de agente/local'
    if 'referencias' in parts and q.suffix.lower() in {'.pdf','.docx'}:return 'fuente externa: comprobar licencia'
    if not (q.suffix.lower() in EXT or name in {'license','makefile'}):return 'extension no seleccionada (binario/paquete/log u otro)'
    return risk(p)
def risk(p):
    if p.stat().st_size>LIMIT:return 'mayor a 90 MiB: evaluar GitHub Releases/LFS'
    if p.suffix.lower() not in BINARY and SECRET.search(p.read_bytes()):return 'posible credencial (no se muestra su contenido)'
    return ''
def write_tsv(path, fields, rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fields,delimiter='\t');w.writeheader();w.writerows(rows)
def relative_link(from_file,to):return quote(os.path.relpath(to,str(PurePosixPath(from_file).parent)).replace(os.sep,'/'),safe='/.-_')
def validate(pub,master):
    require(pub.is_dir() and master.is_dir() and pub!=master,'carpetas incorrectas')
    require(Path(gt(pub,'rev-parse','--show-toplevel')).resolve()==pub,'no es raiz Git')
    require(gt(pub,'branch','--show-current').startswith('publication/sentinel-2026-'),'solo rama de publicacion')
    require(gt(pub,'remote','get-url','origin').rstrip('/').removesuffix('.git') in {'https://github.com/mitchelfalcon/Sentinel_E01_E04','git@github.com:mitchelfalcon/Sentinel_E01_E04','ssh://git@github.com/mitchelfalcon/Sentinel_E01_E04'},'remoto inesperado')
def plan(pub,master,dl,base):
    review=Path(tempfile.mkdtemp(prefix='sentinel_revision_integral_',dir=base)); rows={}; omitted=[]
    def omit(n,why):omitted.append({'ruta':n,'motivo':why})
    def row(n,p,update=False):
        dst=safe(pub,n); require(p.is_file() and not p.is_symlink(),'fuente invalida: '+str(p))
        h=sha(p); old=sha(dst) if dst.is_file() else ''
        require(not dst.exists() or dst.is_file(),'destino no ordinario: '+n)
        if old and old!=h and not update:
            omit(n,'version diferente en publicacion: se conserva esa version; original intacto');return
        rows[n]={'destino':n,'origen':str(p),'sha256':h,'bytes':p.stat().st_size,'anterior':old,'accion':'CONSERVAR' if h==old else 'ACTUALIZAR' if old else 'NUEVO','revision':'VISUAL / PRIVACIDAD / LICENCIA' if p.suffix.lower() in VISUAL else 'TEXTO / PRIVACIDAD'}
    print('Inventariando indice Git existente...',flush=True)
    for n in sorted(index(pub)):
        p=safe(pub,n);require(p.is_file(),'falta archivo del indice: '+n);row(n,p)
    print('Comparando archivos del maestro...',flush=True)
    for item in sorted(master.iterdir()):
        if item.is_symlink():omit(item.name,'enlace simbolico');continue
        if item.is_dir() and item.name not in ROOTS:omit(item.name+'/','fuera de publicacion activa; conservado local');continue
        if item.is_file():paths=[item]
        elif item.is_dir():
            paths=[]
            for current,dirs,files in os.walk(item,followlinks=False):
                c=Path(current);keep=[]
                for d in dirs:
                    if d.casefold() in SKIP or (c/d).is_symlink() or any(w in d.casefold() for w in PRIVATE):omit((c/d).relative_to(master).as_posix()+'/','local o potencialmente privado')
                    else:keep.append(d)
                dirs[:]=keep
                paths.extend(c/f for f in files)
        else:continue
        if item.is_dir():print('CARPETA:',item.name, len(paths),'archivos encontrados',flush=True)
        for p in sorted(paths):
            n=p.relative_to(master).as_posix()
            if p.is_symlink() or not p.is_file():omit(n,'no ordinario');continue
            if n in rows and rows[n]['origen']==str(pub/n) and sha(p)==rows[n]['sha256']:continue
            why=reason(p,n)
            if why:omit(n,why);continue
            dest=n
            if len(PurePosixPath(n).parts)==1 and p.suffix.lower()=='.pdf' and n not in rows:
                dest='docs/whitepaper/historico/raiz/'+n
            elif len(PurePosixPath(n).parts)==1 and n not in rows and p.suffix.lower()=='.py' and p.stem.startswith(('auditar_sentinel','cerrar_sentinel','integrar_p0','reorganizar_sentinel','unificar_raiz_sentinel')):
                dest='scripts/mantenimiento/'+n
            if dest in rows and rows[dest]['sha256']!=sha(p):omit(n,'version distinta: no se sobreescribe '+dest);continue
            row(dest,p)
    print('Integrando candidatos editoriales y navegacion...',flush=True)
    def gen(n,content):
        p=safe(review/'generados',n);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content);row(n,p,True)
    for name in PDFS:
        p=dl/name;require(p.is_file() and not risk(p),'PDF faltante o demasiado grande: '+name)
        with p.open('rb') as f:require(f.read(5)==b'%PDF-','no es PDF: '+name)
        row(ED+'/'+name,p,True)
    gen(ED+'/SHA256SUMS.txt',''.join(rows[ED+'/'+n]['sha256']+'  '+n+'\n' for n in PDFS).encode())
    with zipfile.ZipFile(dl/'SENTINEL_README_MICELIO_M01.zip') as z:
        readme=z.read('README.md').decode('utf-8-sig'); gen('docs/m01-micelio-plan.md',z.read('docs/m01-micelio-plan.md'))
    cierre='docs/arquitectura/CIERRE_MICELIO_YOUDEN.md'
    gen(cierre,('''# SENTINEL v3.2 — Arquitectura objetivo y revisión científica

- Edge: PPG, IMU, MEMS; wearable sin cámara.
- Enlace directo si cumple requisitos; multisalto adaptativo solo si mejora la entrega oportuna. Evaluar ETX, latencia, energía, congestión y pérdidas.
- MICELIO/M01: descubrimiento de vecinos y gateways, rutas alternativas, TTL, deduplicación y almacenamiento temporal. Propuesta no implementada/validada.
- Gateway terrestre o satelital especializado; salida satelital propuesta, sin prueba física.
- ACK técnico no equivale a atención humana. Nodos urbanos únicamente autorizados.

## Detector sintético (umbral 0.6)

| Modelo | VP | FP | FN | VN |
|---|---:|---:|---:|---:|
| G06 | 652 | 1553 | 194 | 37601 |
| P0 | 563 | 1636 | 198 | 37603 |

J = sensibilidad + especificidad - 1. El umbral 0.5 maximiza J entre los seis puntos ensayados, pero excede FPR 5 %. No adoptar 0.6 como definitivo sin evaluar falsos negativos y datos independientes.

OBS: E01-E03 software/LAN. MOD: E04/E04-S/G04-G06/RF-MH/P0. PROP: M01 y satélite. PEND: E05, E06, S11, S-01, malla física. TX COMPILE_ONLY; RX no acreditado. Sin integración operativa con C5/911.
''').encode('utf-8'))
    pdfindex='docs/INDICE_PDF.md'; lines=['# Biblioteca documental SENTINEL','', 'Las rutas originales de paquetes y manifiestos se conservan. Las versiones anteriores son históricas; no sustituyen la revisión vigente.','']
    groups={}
    for n in sorted(rows):
        if PurePosixPath(n).suffix.lower()!='.pdf':continue
        if n.startswith(ED+'/'):g='01 · Whitepapers vigentes — revisión Youden'
        elif 'whitepaper' in n.casefold():g='02 · Whitepapers históricos y formularios'
        elif n.startswith('phases/'):g='03 · Documentos por fases'
        elif n.startswith('reports/') or n.startswith('evidence/') or n.startswith('docs/p0/'):g='04 · Informes, pruebas y anexos técnicos'
        elif n.startswith('releases/'):g='05 · Entregas anteriores'
        else:g='06 · Documentación complementaria'
        groups.setdefault(g,[]).append(n)
    for g,ns in sorted(groups.items()):
        lines+=['## '+g,'']+['- ['+n+']('+relative_link(pdfindex,n)+')' for n in ns]+['']
    gen(pdfindex,('\n'.join(lines)+'\n').encode('utf-8'))
    cidx='docs/cierre/README.md'; lines=['# Cierre documental y computacional — Nivel 2','','Los resultados y las fuentes conservan sus rutas originales. La publicación y la validación offline definitiva se acreditan por separado.','']
    for n in [pdfindex,cierre,'docs/m01-micelio-plan.md','docs/CIERRE_2026.md','docs/p0/indice-integracion.md','evidence/firmware/compile_only_2026-12-05/README.md',*(ED+'/'+x for x in PDFS)]:
        if n in rows:lines.append('- ['+n+']('+relative_link(cidx,n)+')')
    lines+=['','Pendientes: E05/E06/S11/S-01, RF física, RX funcional, M01 y satélite. No usar como servicio de emergencias.']
    gen(cidx,('\n'.join(lines)+'\n').encode('utf-8'))
    gen('README.md',(readme.rstrip()+'\n\n## Edición 3.2 — Biblioteca y cierre\n\n- [Índice de PDF](docs/INDICE_PDF.md)\n- [Cierre de investigación](docs/cierre/README.md)\n- [Arquitectura MICELIO / Youden](docs/arquitectura/CIERRE_MICELIO_YOUDEN.md)\n- [Whitepaper 206 páginas]('+ED+'/'+PDFS[0]+')\n- [Directriz 50 páginas]('+ED+'/'+PDFS[1]+')\n').encode('utf-8'))
    folded={}
    for n in rows:
        require(n.casefold() not in folded,'colision de mayusculas: '+n);folded[n.casefold()]=n
    write_tsv(review/'INCLUIDOS.tsv',FIELDS,[rows[n] for n in sorted(rows)])
    write_tsv(review/'EXCLUIDOS.tsv',['ruta','motivo'],omitted)
    (review/'ubicacion.txt').write_text(str(pub)+'\n',encoding='utf-8')
    (review/'head.txt').write_text(gt(pub,'rev-parse','HEAD')+'\n',encoding='utf-8')
    (base/'sentinel_revision_integral_actual.txt').write_text(str(review)+'\n',encoding='utf-8')
    print('CANDIDATOS:',len(rows),'ACCIONES:',dict(Counter(r['accion'] for r in rows.values())),'EXCLUSIONES:',len(omitted),flush=True)
    for n,count in sorted(Counter(PurePosixPath(n).parts[0] for n in rows).items()):print(n,count)
    print('PLAN LISTO:',review,'\nNo se cambio el maestro ni la publicacion. Revise ambos TSV y los documentos antes de aplicar.')

def load(pub,review):
    require((review/'ubicacion.txt').read_text().strip()==str(pub),'revision de otra carpeta')
    require((review/'head.txt').read_text().strip()==gt(pub,'rev-parse','HEAD'),'HEAD cambio; generar nueva revision')
    with (review/'INCLUIDOS.tsv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f,delimiter='\t'))
    require(rows and len({r['destino'].casefold() for r in rows})==len(rows),'inventario duplicado/vacio')
    return rows

def apply(pub,review):
    rows=load(pub,review)
    require(set(index(pub))<= {r['destino'] for r in rows},'el indice tiene archivos fuera del plan')
    for r in rows:
        p=Path(r['origen']);dst=safe(pub,r['destino']);require(p.is_file() and not p.is_symlink() and sha(p)==r['sha256'],'fuente cambio: '+str(p))
        current=sha(dst) if dst.is_file() else '';require(current in {r['anterior'],r['sha256']},'destino cambio: '+r['destino'])
        require(not risk(p),'revisar '+r['destino']+': '+risk(p))
    for r in rows:
        p=Path(r['origen']);dst=safe(pub,r['destino'])
        if dst.is_file() and sha(dst)==r['sha256']:continue
        if dst.is_file():
            old=safe(review/'anteriores',r['destino']);old.parent.mkdir(parents=True,exist_ok=True)
            if not old.exists():shutil.copy2(dst,old)
            require(sha(old)==r['anterior'],'respaldo distinto: '+r['destino'])
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst);require(sha(dst)==r['sha256'],'copia incorrecta: '+r['destino'])
        print(r['accion'],r['destino'],flush=True)
    # Force only the explicit, hash-verified reviewed list (not a directory or blanket add).
    paths=b''.join(r['destino'].encode('utf-8')+b'\0' for r in rows)
    git(pub,'-c','core.autocrlf=false','-c','core.safecrlf=false','--literal-pathspecs','add','-f','--pathspec-from-file=-','--pathspec-file-nul',data=paths)
    audit(pub,review)

def audit(pub,review):
    rows=load(pub,review); idx=index(pub); want={r['destino'] for r in rows}
    require(set(idx)==want,'indice distinto: extras '+str(sorted(set(idx)-want)[:10])+'; faltan '+str(sorted(want-set(idx))[:10]))
    with subprocess.Popen(['git','-C',str(pub),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        try:
            for i,r in enumerate(rows,1):
                n=r['destino'];p=safe(pub,n);require(p.is_file() and sha(p)==r['sha256'],'bytes de trabajo cambiaron: '+n)
                why=risk(p);require(not why,n+': '+why)
                proc.stdin.write((idx[n]+'\n').encode());proc.stdin.flush()
                header=proc.stdout.readline().split();require(len(header)==3 and header[1]==b'blob','objeto invalido: '+n)
                size=int(header[2]);require(size==int(r['bytes']),'tamano indice distinto: '+n)
                h=hashlib.sha256();remaining=size
                while remaining:
                    b=proc.stdout.read(min(1024*1024,remaining));require(b,'objeto truncado');h.update(b);remaining-=len(b)
                require(proc.stdout.read(1)==b'\n' and h.hexdigest()==r['sha256'],'bytes Git distintos: '+n)
                if i%50==0 or i==len(rows):print('AUDITADOS',i,'/',len(rows),flush=True)
        except BaseException:
            proc.kill();raise
        finally:proc.stdin.close()
    (review/'AUDITORIA_FINAL.log').write_text(f'AUDITORIA TECNICA OK: {len(rows)} archivos.\nRevision humana de privacidad/licencia y pruebas pendientes.\n',encoding='utf-8')
    (review/'CAMBIOS_GIT.txt').write_bytes(git(pub,'diff','--cached','--name-status'))
    print('AUDITORIA TECNICA OK:',len(rows),'archivos. No se hizo commit ni push.',flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('action',choices=['plan','apply','audit']);ap.add_argument('--base',type=Path,default=Path('/mnt/c/Users/naile/source/backups'));ap.add_argument('--master',type=Path,default=Path('/mnt/c/Users/naile/source/repos/sentinel_integrado'));ap.add_argument('--downloads',type=Path,default=Path('/mnt/c/Users/naile/Downloads'));ap.add_argument('--review',type=Path);ap.add_argument('--approved',action='store_true');a=ap.parse_args()
    base=a.base.resolve();pub=Path((base/'sentinel_publicacion_actual.txt').read_text().strip()).resolve();master=a.master.resolve();validate(pub,master)
    if a.action=='plan':plan(pub,master,a.downloads.resolve(),base);return
    review=(a.review or Path((base/'sentinel_revision_integral_actual.txt').read_text().strip())).resolve()
    if a.action=='apply':require(a.approved,'revise el inventario y use --approved solo si lo aprueba');apply(pub,review)
    else:audit(pub,review)
if __name__=='__main__':main()
