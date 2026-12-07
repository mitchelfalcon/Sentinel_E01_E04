"""Regenera modelos, tablas, gráficas y QR. No reescribe registros reales."""
import argparse,subprocess,sys
from pathlib import Path
S=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser();p.add_argument('--check-http',action='store_true');p.add_argument('--uhd8k',action='store_true');p.add_argument('--no-figures',action='store_true');a=p.parse_args()
    jobs=[('preparar_datos.py',[]),('sim_e04_mesh.py',[]),('sim_e04s_sensibilidad.py',[]),('sim_enlace_915mhz.py',[]),('sim_e06_detector_sintetico.py',[]),('generar_y_verificar_qr.py',['--check-http'] if a.check_http else [])]
    if not a.no_figures:jobs.append(('generar_graficos_300dpi.py',['--uhd8k'] if a.uhd8k else []))
    for name,args in jobs:subprocess.run([sys.executable,str(S/name),*args],check=True)
    subprocess.run([sys.executable,'-m','unittest','discover','-s',str(S.parent/'tests'),'-v'],check=True)
    print('OK: modelos y cálculos regenerados. E05/E06 físicos, fotos y permisos siguen PEND.')
if __name__=='__main__':main()
