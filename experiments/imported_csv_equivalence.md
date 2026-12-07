# Matriz de equivalencias de archivos CSV importados

| Archivo | Clasificación | Uso principal | Equivalencia verificable | Observaciones |
|---|---|---|---|---|
| `src/imported/sentinel_01_resultados_completos_E01_E04.csv` | Derivado | Índice agregado E01–E04 | `evidence/ejecucion_reproducida_2026/` y CSV E01/E02 | Conserva filas históricas agregadas; no sustituye los registros primarios. |
| `src/imported/sentinel_02_sensibilidad_E04S_2000_eventos.csv` | Simulado | Tabla compacta E04-S | `evidence/ejecucion_reproducida_2026/e04s_pdr_por_distancia.csv` | Verificar columna por columna antes de considerar duplicado. |
| `src/imported/sentinel_03_campo_E05_y_territorio_LaPaz.csv` | Plantilla pendiente | Sitios propuestos E05 | `releases/etapa_03/docs/PROTOCOLOS_E05_E06.md` | Sin mediciones físicas; coordenadas y estados son por completar. |
| `src/imported/sentinel_04_modelo_financiero_piloto_2026.csv` | Estimación financiera | Tres escenarios adicionales | `data/modelos/SENTINEL_CAPEX_OPEX_2026.csv` | Supuestos, no cotizaciones; fórmulas y reservas deben verificarse. |
| `src/imported/sentinel_resultados_simulados_y_plantilla_e05.csv` | Mixto | Índice E01–E05 | Datos observados, simulación E04 y plantillas E05 | No es una fuente primaria única; conservar procedencia por fila. |

Los archivos originales se mantienen con sus hashes actuales. No se consideran equivalentes por similitud de indicadores sin comprobar columnas, unidades, registros y procedencia.
