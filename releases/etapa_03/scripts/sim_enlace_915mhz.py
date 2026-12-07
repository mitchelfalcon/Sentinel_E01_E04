"""CALC: FSPL, modelo log-distancia anclado a FSPL a 100 m. No cobertura medida."""
import math
from common import write_csv
F=915.; D0=.1

def fspl(d,f=F):
    if d<=0 or f<=0:raise ValueError('Distancia y frecuencia positivas')
    return 32.44+20*math.log10(d)+20*math.log10(f)

def loss(d,n):
    if d<D0: raise ValueError('Modelo valido solo desde d0=0.1 km')
    return fspl(D0)+10*n*math.log10(d/D0)

def main():
    rows=[]
    for d in sorted(set([round(i/10,1) for i in range(1,151)]+[.25,.5,1,2.5,5,15])):
        rows.append(dict(distance_km=d,freq_mhz=F,fspl_db=round(fspl(d),6),urban_n27_db=round(loss(d,2.7),6),urban_n35_db=round(loss(d,3.5),6),reference_km=D0,evidence='CALC',status='sin_calibracion_RF'))
    write_csv('data/simulados/sentinel_04_presupuesto_enlace_915mhz.csv',rows)
if __name__=='__main__':main()
