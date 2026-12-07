"""Local read-only source inventory. No automatic protocol inference or editing."""
import argparse,hashlib,json,re
from pathlib import Path
PAT=re.compile(r'ACK|CRC|SHA256|SHA_?256|mbedtls|payload|\b21\b|\b10\b|\b12\b|RadioLib|SX1262|\b915\b',re.I)
PATHS=['sentinel/uart_mesh.py','sentinel/mesh_sim.py','tests/test_uart_mesh.py','src/imported/gemini-code-1796358856529.cpp','src/imported/gemini-code-1796358859843.cpp','lab_sentinel/radio_config.json']
def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);a=p.parse_args();root=a.repo.resolve();result=[]
    for name in PATHS:
        f=root/name
        if not f.is_file():result.append(dict(path=name,status='MISSING'));continue
        raw=f.read_bytes();lines=raw.decode('utf-8-sig',errors='replace').splitlines()
        result.append(dict(path=name,status='READ',sha256=hashlib.sha256(raw).hexdigest(),matches=[dict(line=i,keywords=sorted(set(m.group(0) for m in PAT.finditer(line)))) for i,line in enumerate(lines,1) if PAT.search(line)]))
    print(json.dumps(dict(status='REVIEW_REQUIRED_NOT_PROTOCOL_CERTIFICATION',sources=result),indent=2))
if __name__=='__main__':main()
