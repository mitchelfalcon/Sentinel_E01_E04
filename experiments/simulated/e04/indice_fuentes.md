# Fuentes y trazabilidad - simulated/e04

Indice de rutas basado en el inventario. Revisar contenido y dependencias antes de retirar versiones. No constituye una validacion cientifica.

- [sentinel/mesh_sim.py](../../../sentinel/mesh_sim.py) — implementación activa; conserva el cálculo reproducible de p50/p95, sin la variante histórica de siete bytes de trama.
  - Variante histórica respaldada externamente; no es una dependencia activa ni una medición RF.
- [sentinel/uart_mesh.py](../../../sentinel/uart_mesh.py) (igualdad de bytes con la copia historica verificada)
- [tests/test_uart_mesh.py](../../../tests/test_uart_mesh.py) (igualdad de bytes con la copia historica verificada)
- [evidence/ejecucion_reproducida_2026/e04_eventos_semilla42.csv](../../../evidence/ejecucion_reproducida_2026/e04_eventos_semilla42.csv)
- [evidence/ejecucion_reproducida_2026/e04_resumen_semilla42.json](../../../evidence/ejecucion_reproducida_2026/e04_resumen_semilla42.json)
- [figures/E04_cuatro_estados.svg](../../../figures/E04_cuatro_estados.svg) (igualdad de bytes con la copia historica verificada)
- [figures/E04_mesh_topologia.svg](../../../figures/E04_mesh_topologia.svg) (igualdad de bytes con la copia historica verificada)
- [figures/E04_FSPL_915MHz.svg](../../../figures/E04_FSPL_915MHz.svg) (igualdad de bytes con la copia historica verificada)
- [data/plantillas/e04_rf_log_template.csv](../../../data/plantillas/e04_rf_log_template.csv) (igualdad de bytes con la copia historica verificada)
