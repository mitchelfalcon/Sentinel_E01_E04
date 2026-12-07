# Observaciones del jurado 1–12 y evidencia localizada

Esta tabla conserva los criterios originales y sus respuestas corregidas. No declara mediciones físicas ni convenios institucionales no existentes.

| N.º | Criterio / solicitud | Integración documental y evidencia |
|---|---|---|
| 01 | Problema y delimitación | Diagnóstico por operador, punto, fecha, cobertura, LOS/NLOS y energía. La Paz BCS y ENDIREH/SESNSP son contexto, no sustituyen mediciones locales. |
| 02 | Objetivos | PDR ≥95 %, latencia técnica hasta ACK final <2.5 s y evaluación del detector. Conservar n, p50/p95, IC95 Wilson y matriz TP/FP/TN/FN. |
| 03 | Marco teórico | LoRa CSS no equivale automáticamente a LoRaWAN ni a IEEE 802.15.4. Edge, Bindi y NOM-151 son antecedentes que no acreditan aportaciones ajenas. |
| 04 | Metodología | E01–E04 y E04-S conservan variables, n, escenario, relojes, distancia, LOS/NLOS, rutas y hashes. E05/E06 siguen pendientes de validación física. |
| 05 | Resultados | CSV observados E01/E02, repetición E03, simulación E04 semilla 42 y barrido paramétrico E04-S. Las figuras conservan su procedencia. |
| 06 | Aplicación | Código reproducible y topología rural ilustrativa. Fotografías, QR y video no se declaran publicados ni como hardware construido sin evidencia. |
| 07 | Análisis | PDR, mediana/p95 e IC95 Wilson. FSPL 915 MHz es estimación, no alcance medido; costos físicos y detector no se inventan. |
| 08 | Problema real | ENDIREH y contexto local requieren aliados, consentimiento y validación participativa. No declarar convenio o interconexión con C5/911. |
| 09 | Impacto | Costo por nodo, piloto y escalamiento son variables presupuestales con supuestos y fuentes explícitos. |
| 10 | Originalidad | Comparar con alternativas y Bindi; el aporte se limita a integración, estados, auditoría y reproducibilidad documentados. |
| 11 | Presentación visual | Cartel y figuras legibles con tablas, gráficas y QR; conservar archivos editables y resultados verificables. |
| 12 | Comunicación oral | Guion de 60 s que distingue software, simulación y RF; también ACK técnico, atención humana y validación pendiente. |

## Evidencia vinculada

- E01: [`data/observados/e01_loopback_50.csv`](../data/observados/e01_loopback_50.csv), [`estadísticas E01/E02`](../evidence/ejecucion_reproducida_2026/estadisticas_e01_e02.json), [`figura E01`](../figures/E01_loopback.png).
- E02: [`HOT/COLD conciliado`](../data/observados/e02_hot_50_conciliados.csv), [`180 etiquetas Safari`](../data/observados/e02_iphone_180_etiquetas.csv).
- E03: [`120 intentos`](../evidence/ejecucion_reproducida_2026/e03_120_intentos_http_local.csv), [`guía E03`](../legacy/e03/GUIA_E03_DETALLADA.md).
- E04: [`resumen semilla 42`](../evidence/ejecucion_reproducida_2026/e04_resumen_semilla42.json), [`modelo mesh`](../sentinel/mesh_sim.py).
- E04-S: [`PDR por distancia`](../evidence/ejecucion_reproducida_2026/e04s_pdr_por_distancia.csv), [`modelo de distancia`](../sentinel/distance_model.py).
