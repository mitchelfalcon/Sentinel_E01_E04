# Cierre E01-E03

Resultados generados por el ejecutor existente; verificar su procedencia y no confundir tiempo de ejecucion con RTT.

## E01

Procedencia declarada: ANALISIS_RETROSPECTIVO_NO_NUEVA_MEDICION

```json
{
  "n": 50,
  "ack": 50,
  "pdr_pct": 100.0,
  "p50_ms": 1.05,
  "p95_ms": 2.504,
  "mean_ms": 1.46,
  "max_ms": 14.4,
  "wilson95_pct": [
    92.87,
    100
  ]
}
```

Interpretacion: analisis retrospectivo de registros observados; no una nueva medicion RF.

## E02

Procedencia declarada: ANALISIS_RETROSPECTIVO_NO_NUEVA_MEDICION

```json
{
  "n": 50,
  "ack": 50,
  "pdr_pct": 100.0,
  "p50_ms": 26.0,
  "p95_ms": 48.2,
  "mean_ms": 30.38,
  "max_ms": 211.0,
  "wilson95_pct": [
    92.87,
    100
  ]
}
```

Interpretacion: analisis retrospectivo de registros observados; no una nueva medicion RF.

## E03

Procedencia declarada: MEDIDO_HTTP_LOCALHOST_REPETICION

```json
{}
```

Interpretacion: benchmark HTTP local. Revisar intentos, ACK, PDR y RTT en los archivos de salida; el codigo de salida y la duracion del proceso no demuestran latencia de red.

## Referencia historica E03

Fuente: `evidence/ejecucion_reproducida_2026/e03_resumen_repeticion.json`; SHA-256 `aa8c442554f4c30915dbca1869bc862a3ba74f85e873ea1a85a749c2d9a9f745`.

```json
{
  "directa": {
    "procedencia": "MEDIDO_HTTP_LOCALHOST_REPETICION",
    "n": 60,
    "confirmados": 60,
    "pdr_pct": 100.0,
    "p50_ms": 0.614,
    "p95_ms": 0.883,
    "ic95_wilson_pct": [
      93.98,
      100.0
    ]
  },
  "dos_relays": {
    "procedencia": "MEDIDO_HTTP_LOCALHOST_REPETICION",
    "n": 60,
    "confirmados": 60,
    "pdr_pct": 100.0,
    "p50_ms": 1.683,
    "p95_ms": 2.265,
    "ic95_wilson_pct": [
      93.98,
      100.0
    ]
  }
}
```

## Limites

El analisis de E01/E02 y la retransmision HTTP local no validan alcance RF, hardware SX1262, conexion institucional ni operacion en una emergencia.
