"""Ocho figuras originales a partir de CSV. SVG/PDF vectoriales y PNG 300 DPI; --uhd8k opcional."""
import argparse, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Patch
from matplotlib.ticker import FuncFormatter,FixedLocator
from common import ROOT,read_csv
N='#082747';R='#B30732';S='#8299B0';M='#52677F';L='#D5DFE8';P='#FBEFF2';A='#B18444';W='#FFFFFF'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.labelcolor':N,'axes.edgecolor':S,'xtick.color':N,'ytick.color':N,'text.color':N,'axes.titleweight':'bold','axes.titlecolor':N,'axes.facecolor':W,'figure.facecolor':W,'svg.fonttype':'none','pdf.fonttype':42,'axes.axisbelow':True})

def frame(num,title,subtitle,ncols=1):
    fig=plt.figure(figsize=(12.8,7.2),facecolor=W);fig.add_artist(FancyBboxPatch((.025,.883),.95,.085,boxstyle='round,pad=0.003,rounding_size=.01',transform=fig.transFigure,fc=N,ec='none'));fig.add_artist(FancyBboxPatch((.025,.883),.075,.085,boxstyle='round,pad=0.003,rounding_size=.01',transform=fig.transFigure,fc=R,ec='none'));fig.text(.062,.925,num,ha='center',va='center',color=W,fontsize=19,weight='bold');fig.text(.115,.925,title,ha='left',va='center',color=W,fontsize=16,weight='bold');fig.add_artist(Rectangle((.025,.866),.95,.004,transform=fig.transFigure,color=R));fig.text(.035,.832,subtitle,fontsize=11,color=M)
    if ncols==1: axes=[fig.add_axes([.10,.17,.84,.60])]
    else:axes=[fig.add_axes([.10,.20,.36,.55]),fig.add_axes([.56,.20,.37,.55])]
    return fig,axes

def clean(ax):
    ax.grid(True,alpha=.8,color=L,linewidth=.7);ax.spines[['top','right']].set_visible(False);ax.tick_params(length=3)

def finish(fig,name,note,uhd):
    fig.add_artist(Rectangle((.026,.05),.004,.042,transform=fig.transFigure,color=R));fig.text(.039,.065,note,fontsize=9.2,color=M,va='center',wrap=True)
    base=ROOT/'figuras'/name
    for ext in ('svg','pdf','png'):fig.savefig(str(base)+'.'+ext,dpi=300,facecolor=W)
    if uhd:fig.savefig(str(base)+'_8K.png',dpi=600,facecolor=W)
    plt.close(fig)

def main(uhd=False):
    sites=read_csv('data/campo_plantillas/sitios_referenciales.csv')
    f,(a,b)=frame('01','LA PAZ | PUNTOS DE MUESTREO Y CORREDOR','PROP · Coordenadas de referencia; no constituyen autorización ni mapa de cobertura.',2)
    for ax,subset,title in [(a,sites,'Municipio de La Paz · P01–P06'),(b,sites[:4],'Detalle urbano–periurbano · P01–P04')]:
        for i,r in enumerate(subset):
            x=float(r['longitude_ref']);y=float(r['latitude_ref']);marker,c,fill={'Urbano':('o',N,N),'Periurbano':('s',N,W),'Rural/transición':('D',R,R)}[r['category']];ax.scatter(x,y,s=75,marker=marker,edgecolor=c,facecolor=fill,zorder=5);dx,dy=(7,8)
            if r['site_id']=='P02':dx,dy=(8,-15)
            if r['site_id']=='P03':dx,dy=(-5,-17)
            if r['site_id']=='P06':dx,dy=(-95,8)
            ax.annotate(r['site_id']+' '+r['site'],(x,y),xytext=(dx,dy),textcoords='offset points',fontsize=8.7,color=N)
        ax.set_title(title,fontsize=12,pad=10);ax.set_xlabel('Longitud (°; oeste negativa)');ax.set_ylabel('Latitud (°N)');clean(ax)
    a.set_xlim(-110.52,-110.15);a.set_ylim(23.35,24.24);b.set_xlim(-110.455,-110.275);b.set_ylim(24.075,24.18);b.plot([float(x['longitude_ref']) for x in sites[:4]],[float(x['latitude_ref']) for x in sites[:4]],'--',c=S,lw=1.2,zorder=1);b.tick_params(axis='x',labelsize=9);a.tick_params(axis='x',labelsize=9);b.set_xticks([-.45-110,-.40-110,-.35-110,-.30-110]);a.set_xticks([-110.5,-110.4,-110.3,-110.2])
    f.legend(handles=[Patch(facecolor=N,label='Urbano'),Patch(facecolor=W,edgecolor=N,label='Periurbano'),Patch(facecolor=R,label='Rural/transición')],loc='lower center',bbox_to_anchor=(.5,.112),ncol=3,frameon=False,fontsize=9)
    finish(f,'01_Puntos_de_muestreo_La_Paz','Fuente: Whitepaper Universal, p. 5. Diagnóstico por sitio, operador y horario pendiente; sin polígono validado.',uhd)
    fin=read_csv('data/financiero/sentinel_06_modelo_financiero_beneficiarias_2026.csv');des=read_csv('data/financiero/CAPEX_base_desglose.csv')
    f,(a,b)=frame('02','ANÁLISIS FINANCIERO | CAPEX Y TCO A 36 MESES','EST · MXN 2026, antes de IVA, cotizaciones y permisos.',2)
    a.set_position([.16,.20,.31,.55]);labels=[r['rubro'] for r in des];vals=[int(r['monto_mxn']) for r in des];bars=a.barh(labels,vals,color=[R,N,N,S,S,S]);a.invert_yaxis();a.set_xlim(0,41000);a.set_title('CAPEX base · $66,800',fontsize=12);a.set_xlabel('MXN');a.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'${x:,.0f}'));a.bar_label(bars,labels=[f'${v:,}' for v in vals],padding=4,fontsize=9);clean(a)
    subset=[r for r in fin if r['escenario']=='kit inicial'];x=np.arange(3);b.set_title('Escalabilidad paramétrica',fontsize=12)
    for col,c,m,lab,off in [('tco36_mxn',N,'s','TCO 36 meses',9),('capex_mxn',R,'o','CAPEX inicial',-17)]:
        y=[int(r[col]) for r in subset];b.plot(x,y,color=c,marker=m,lw=2.3,label=lab)
        for xx,yy in zip(x,y):b.annotate(f'${yy:,}',(xx,yy),xytext=(0,off),textcoords='offset points',ha='center',color=c,fontsize=9)
    b.set_xticks(x,['1 relé','3 relés\n(base)','5 relés']);b.set_ylim(40000,185000);b.set_xlim(-.25,2.25);b.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'${x:,.0f}'));b.legend(loc='upper left',fontsize=9);clean(b)
    finish(f,'02_CAPEX_y_TCO_36_meses','TCO = CAPEX + 36 × OPEX mensual. No incluye reserva, IVA, certificación ni personal de atención 24/7.',uhd)
    fs=read_csv('data/simulados/sentinel_04_presupuesto_enlace_915mhz.csv');x=np.array([float(r['distance_km']) for r in fs]);free=np.array([float(r['fspl_db']) for r in fs]);low=np.array([float(r['urban_n27_db']) for r in fs]);high=np.array([float(r['urban_n35_db']) for r in fs]);f,(a,)=frame('03','PRESUPUESTO DE ENLACE | FSPL TEÓRICO A 915 MHz','CALC · Espacio libre y corredor urbano ilustrativo; referencia a 100 m.')
    a.plot(x,free,c=N,lw=2.5,label='FSPL (espacio libre)');a.fill_between(x,low,high,color=R,alpha=.12,label='Modelo log-distancia n=2.7–3.5');a.plot(x,low,'--',c=R,lw=1.5);a.plot(x,high,'--',c=R,lw=1.5)
    for d in (1,2.5,5,15):
        v=free[np.argmin(abs(x-d))];a.scatter(d,v,c=N,s=38,zorder=5);a.annotate(f'{d:g} km\n{v:.1f} dB',(d,v),xytext=(0,10),textcoords='offset points',ha='center',fontsize=9)
    a.set_xlim(0,15.7);a.set_ylim(65,154);a.set_xlabel('Distancia de enlace (km)');a.set_ylabel('Pérdida de trayecto (dB)');a.legend(loc='lower right',fontsize=10);clean(a)
    finish(f,'03_FSPL_915_MHz','FSPL = 32.44 + 20 log10(d km) + 20 log10(f MHz). E05: superposición de pérdidas medidas pendiente.',uhd)
    hist=read_csv('data/simulados/E04S_resumen_historico.csv');new=read_csv('data/simulados/E04S_resumen_nuevo.csv');f,(a,)=frame('04','SENSIBILIDAD PARAMÉTRICA E04-S | LOS Y NLOS','MOD · Referencia histórica (2,000 eventos) y nueva corrida Bernoulli independiente.')
    dx=[float(r['distancia_km']) for r in hist]
    for key,c,m,lab in [('pdr_los_pct',N,'o','LOS'),('pdr_nlos_pct',R,'s','NLOS')]:
        vals=[float(r[key]) for r in hist];a.plot(dx,vals,c=c,marker=m,lw=2.3,label=f'{lab} histórico documentado')
        for xx,yy in zip(dx,vals):a.annotate(f'{yy:g}%',(xx,yy),xytext=(0,9 if lab=='LOS' else -15),textcoords='offset points',ha='center',color=c,fontsize=9)
        nn=[r for r in new if r['condition']==lab];a.plot([float(r['distance_km']) for r in nn],[float(r['pdr_pct']) for r in nn],':',c=c,marker='x',alpha=.75,lw=1.4,label=f'{lab} nueva corrida')
    a.axhline(95,c=A,ls='--',label='Meta ≥95 %');a.set_xscale('log');a.set_xticks(dx,[f'{d:g} km' for d in dx]);a.set_xlim(.08,6.2);a.set_ylim(20,108);a.set_ylabel('PDR modelado (%)');a.set_xlabel('Distancia hipotética (escala logarítmica)');a.legend(loc='lower left',fontsize=8.5,ncol=2);clean(a)
    finish(f,'04_Sensibilidad_E04S_LOS_NLOS','n=200 por distancia/condición, semilla 20261123. La corrida nueva usa supuestos de la serie histórica; no es su CSV original.',uhd)
    obs=read_csv('data/observados/sentinel_01_resultados_E01_E04.csv');labels=['E01\nLoopback','E02\nHOT LAN','E03\nDirecto','E03\n2 relés','E04\nModelo'];x=np.arange(5)
    f,(a,)=frame('05','LATENCIA | MEDIANA p50 Y PERCENTIL p95','OBS / MOD · RTT de software/LAN frente a tiempo de entrega modelado; no RF.')
    for key,offset,c,lab in [('p50_ms',-.18,N,'Mediana p50'),('p95_ms',.18,R,'Percentil p95')]:
        vals=[float(r[key]) for r in obs];bars=a.bar(x+offset,vals,.35,color=c,label=lab);bars[-1].set_hatch('///');bars[-1].set_edgecolor(W);a.bar_label(bars,labels=[f'{v:.2f}' for v in vals],padding=4,fontsize=10,color=c)
    a.set_ylim(0,79);a.set_xticks(x,labels);a.set_ylabel('RTT / tiempo modelado (ms)');a.legend(loc='upper left',fontsize=10);clean(a)
    finish(f,'05_Latencia_p50_p95','E01–E03: OBS documental. E04: MOD histórico (rayado). Meta propuesta RF p95 < 2,500 ms; no comparación directa con 911.',uhd)
    f,(a,)=frame('06','PDR | INTERVALOS DE CONFIANZA WILSON 95 %','OBS / MOD · Entregas únicas y denominadores del resumen histórico.')
    y=np.array([float(r['pdr_pct']) for r in obs]);lo=np.array([float(r['wilson_low_pct']) for r in obs]);hi=np.array([float(r['wilson_high_pct']) for r in obs]);bars=a.bar(x,y,.55,color=[N]*4+[S]);a.errorbar(x,y,yerr=[np.maximum(0,y-lo),np.maximum(0,hi-y)],fmt='none',ecolor=N,capsize=6,lw=1.6);a.axhline(95,c=R,ls='--',lw=1.8,label='Meta PDR ≥95 %')
    for i,r in enumerate(obs):a.text(i,max(y[i],hi[i])+0.9,f'{y[i]:g}%\n[{lo[i]:.2f}–{hi[i]:.2f}]',ha='center',fontsize=9.4,weight='bold')
    a.set_ylim(85,105);a.set_xticks(x,[l+f'\n(n={r["intentos"]})' for l,r in zip(labels,obs)]);a.set_ylabel('Entrega de paquetes (%) · eje truncado');a.legend(handles=[Patch(color=N,label='OBS (software/LAN)'),Patch(color=S,label='MOD E04'),plt.Line2D([0],[0],color=R,ls='--',label='Meta ≥95 %')],loc='lower center',ncol=3,fontsize=9);clean(a)
    finish(f,'06_PDR_Wilson_95','Ningún límite inferior del IC histórico alcanza 95 %. IC calculado a partir de conteos documentados, no de RF.',uhd)
    f,(a,b)=frame('07','PROTOCOLO E06 | MATRIZ DE CONFUSIÓN Y LATENCIA p95','PEND · Detector real sin resultados; MOD sintético de código separado.',2)
    a.axis('off');a.set_position([.045,.19,.45,.59]);a.set_xlim(0,1);a.set_ylim(0,1);a.text(.55,.96,'Predicción',ha='center',weight='bold');a.text(.38,.88,'ALERTA (+)',ha='center',fontsize=10);a.text(.77,.88,'NORMAL (−)',ha='center',fontsize=10)
    for y0,t in [(.63,'Evento (+)'),(.27,'Normal (−)')]:a.text(.18,y0,t,ha='right',va='center',fontsize=9)
    for x0,y0,tag,desc,c in [(.20,.49,'VP','Evento detectado',N),(.59,.49,'FN','Evento omitido',R),(.20,.13,'FP','Falsa alarma',R),(.59,.13,'VN','Rutina descartada',N)]:
        a.add_patch(FancyBboxPatch((x0,y0),.36,.30,boxstyle='round,pad=.008,rounding_size=.02',fc=W,ec=c,lw=1.3));a.add_patch(Rectangle((x0,y0+.21),.36,.09,fc=c));a.text(x0+.18,y0+.255,tag,ha='center',va='center',color=W,weight='bold');a.text(x0+.18,y0+.145,desc,ha='center',fontsize=9);a.text(x0+.18,y0+.06,'PEND E06',ha='center',color=M,fontsize=8)
    b.set_position([.61,.2,.32,.55]);order=[4,1,3,0,2];v=[float(obs[i]['p95_ms']) for i in order];bars=b.barh([labels[i].replace('\n',' ') for i in order],v,color=[S,N,N,N,N]);b.invert_yaxis();b.bar_label(bars,labels=[f'{t:.2f}' for t in v],padding=3,fontsize=9);b.set_xlim(0,83);b.set_xlabel('p95 documentado (ms)');b.set_title('E01–E04 · meta RF <2,500 ms',fontsize=10);clean(b)
    finish(f,'07_Matriz_E06_y_percentil_p95','La matriz representa el protocolo, no eficacia del detector. Los p95 pertenecen al banco HTTP/LAN y a la simulación histórica.',uhd)
    f,(a,)=frame('08','IMPACTO ECONÓMICO | COSTO ESTIMADO POR MUJER','EST · Piloto base: CAPEX 66,800 MXN; TCO a 36 meses 143,840 MXN.')
    subset=[r for r in fin if r['reles']=='3'];x=np.arange(4)
    for col,off,c,lab in [('capex_por_mujer_mxn',-.19,N,'CAPEX / mujer'),('tco_por_mujer_mxn',.19,R,'TCO 36 m / mujer')]:
        vals=[float(r[col]) for r in subset];bars=a.bar(x+off,vals,.36,color=c,label=lab);a.bar_label(bars,labels=[f'${v:,.0f}' for v in vals],padding=4,color=c,fontsize=10)
    a.set_yscale('log');a.set_ylim(40,60000);a.set_ylabel('MXN / mujer · escala logarítmica');a.set_xticks(x,['Kit inicial\n(5 usuarias)','Rural disperso\n(250 mujeres)','Periurbano\n(600 mujeres)','Urbano denso\n(1,200 mujeres)']);a.legend(loc='upper right');clean(a)
    finish(f,'08_Costo_estimado_por_mujer','Denominadores hipotéticos; no cobertura efectiva ni mujeres atendidas. Costos sin IVA y sin operación humana 24/7.',uhd)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--uhd8k',action='store_true');main(p.parse_args().uhd8k)
