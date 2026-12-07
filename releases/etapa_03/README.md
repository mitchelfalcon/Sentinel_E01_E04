# SENTINEL · Etapa 3 | Investigación UVM 2026

Red mesh Sub-GHz con procesamiento en el borde para la alerta inmediata de violencia de género. Autora: Nailea Mitchel Falcon Triana. Asesor: Mtro. Carlos Guadarrama Ponce. Nivel 2, proyecto en desarrollo. Este paquete complementa el repositorio público existente, no reemplaza su historial.

## Inicio rápido
- Kali: `bash env/setup_kali.sh --uhd8k --check-http`
- PowerShell: `powershell -NoProfile -ExecutionPolicy Bypass -File .\env\setup_windows.ps1 --uhd8k --check-http`
- CMD: `env\setup_windows.bat --uhd8k --check-http`
- Con entorno instalado: `python scripts/run_all.py --uhd8k`

Python 3.11–3.13 recomendado; alternativa 3.10 en `requirements-py310.txt`. Las dependencias directas están fijadas; la ejecución de Linux se documenta en evidence. La compatibilidad de Windows debe probarse en tu equipo. El modo `--check-http` requiere internet. No transmite radio ni llama a emergencias.

## Resultados históricos documentados
| Etapa | Entregas | p50 / p95 ms | Clase |
|---|---:|---:|---|
| E01 loopback | 50/50 | 1.05 / 2.50 | OBS RTT software |
| E02 HOT LAN | 50/50 | 26.00 / 48.20 | OBS RTT LAN |
| E03 directo | 60/60 | 1.07 / 1.90 | OBS RTT HTTP |
| E03 dos relés | 60/60 | 4.11 / 7.54 | OBS RTT HTTP |
| E04 | 97/100 | 44.96 / 67.48 | MOD tiempo entrega |

Datos agregados transcritos del Whitepaper Universal, pp. 3, 26–28 y README público. No se descargaron los registros originales. La **nueva** implementación E04 seed 42 genera 95/100, p50 45.7452 y p95 59.0012 ms; independiente, no réplica exacta. E04-S nuevo: 2,000 eventos Bernoulli, probabilidades tomadas del resumen anterior. E06 sintético: 200 puntajes artificiales solo para probar el cálculo; no clasificador real. E05/E06 reales siguen PEND. No usar nuevas simulaciones para afirmar cobertura, autonomía ni eficacia.

## Taxonomía
OBS: observado software/LAN; MOD: modelo; CALC: cálculo analítico con supuestos; EST: escenario financiero; PROP: propuesta; PEND: pendiente de validar. El nombre `data/observados/sentinel_01_resultados_E01_E04.csv` se conserva por compatibilidad, pero E04 lleva clase MOD en su fila. E05 tiene CSV vacío, sin ceros ni resultados inventados.

## Índice
- [Whitepaper](docs/SENTINEL_Whitepaper_Final_Etapa3.pdf) / [Cartel](cartel/SENTINEL_Cartel_Final_Etapa3.pdf) / [Fuente HTML](cartel/cartel.html)
- [Guía GitHub / VS Code](docs/GUIA_GITHUB_VSCODE_DEPURACION.md)
- [Fuentes y auditoría](docs/FUENTES_Y_AUDITORIA.md)
- [Protocolos E05 / E06](docs/PROTOCOLOS_E05_E06.md)
- [Matriz de 12 observaciones](data/auditoria/sentinel_08_matriz_12_observaciones.csv)
- [Guion y preguntas](cartas_institucionales/03_Guion_Video_60s_y_18_Preguntas_Jurado.md)
- `figuras/`: ocho figuras con formatos SVG/PDF/PNG 300 DPI/8K. `scripts/`: código reproducible. `evidence/`: resultados nuevos y pruebas. `design/`: tokens. `docs/archivo_historico/`: fuentes no vigentes para impresión.

## Video demostrativo
**PEND publicación del video final de 60 s.** [Guion](cartas_institucionales/03_Guion_Video_60s_y_18_Preguntas_Jurado.md). Después de grabar, sube un video aprobado para difusión a Releases o a un enlace público estable y añade aquí el vínculo. El QR apunta al ancla del README raíz de GitHub; al integrar en `etapa3/` copia este encabezado a la raíz. Verifica duración, privacidad, enlace y escaneo. Los videos antiguos en el repo no han sido verificados como la entrega de 60 s.

## Seguridad
No es un dispositivo certificado ni operativo. No usar para emergencias reales. El firmware es un ejemplo de serialización sin RF activa. Toda prueba de radio requiere revisión de equipo, permisos y condiciones; cualquier detector con personas requiere aprobación ética. No se publican biometría ni datos de víctimas. Las cartas son borradores, no convenios. Revisa el contenido histórico antes de publicar.
