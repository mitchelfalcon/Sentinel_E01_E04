from common import read_csv,write_csv,wilson,ROOT

def main():
    rows=[]
    for r in read_csv('data/observados/resumen_fuente.csv'):
        lo,hi=wilson(int(r['entregas']),int(r['intentos']));r.update(wilson_low_pct=round(lo*100,4),wilson_high_pct=round(hi*100,4),clase='MOD' if r['etapa']=='E04' else 'OBS',origen='Whitepaper Universal 2026 pp. 3,26-28; README publico',nivel='resumen documental; registros individuales no incluidos',variable='entrega_modelada' if r['etapa']=='E04' else 'RTT_HTTP');rows.append(r)
    write_csv('data/observados/sentinel_01_resultados_E01_E04.csv',rows)
    rows=[]
    for relay,capex,opex in [(1,57000,1780),(3,66800,2140),(5,76600,2500)]:
        for pop,name in [(5,'kit inicial'),(250,'rural disperso'),(600,'periurbano base'),(1200,'urbano denso')]:
            rows.append(dict(reles=relay,escenario=name,mujeres_supuesto=pop,capex_mxn=capex,opex_mensual_mxn=opex,tco36_mxn=capex+36*opex,capex_por_mujer_mxn=round(capex/pop,2),tco_por_mujer_mxn=round((capex+36*opex)/pop,2),capex_reserva10_mxn=int(capex*1.1+.5),evidence='EST',nota='MXN 2026 sin IVA; poblacion hipotetica no beneficiarias reales'))
    write_csv('data/financiero/sentinel_06_modelo_financiero_beneficiarias_2026.csv',rows)
    write_csv('data/financiero/CAPEX_base_desglose.csv',[dict(rubro=r,monto_mxn=v,evidence='EST') for r,v in [('Ingenieria NRE',34000),('3 reles',12750),('5 portatiles',9500),('Pasarela',4650),('Instrumentos',3000),('Instalacion',2900)]])
if __name__=='__main__':main()
