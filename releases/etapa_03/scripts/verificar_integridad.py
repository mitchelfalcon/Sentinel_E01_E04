from pathlib import Path
import hashlib,sys
root=Path(__file__).resolve().parents[1];file=root/'evidence/SHA256SUMS.txt';fail=0
for line in file.read_text(encoding='utf-8').splitlines():
    h,name=line.split('  ',1);p=root/name;actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else 'MISSING'
    if h!=actual:print('CAMBIO',name);fail+=1
print('Manifiesto de la entrega inicial:', 'OK' if not fail else f'{fail} cambios; revisar (regenerar gráficos o modelos puede cambiar bytes)')
sys.exit(bool(fail))
