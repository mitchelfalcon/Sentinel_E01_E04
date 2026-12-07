# SENTINEL v3.2 — Arquitectura objetivo y revisión científica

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
