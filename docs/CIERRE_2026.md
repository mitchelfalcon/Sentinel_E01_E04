# SENTINEL 2026 - cierre documental

- [Whitepaper definitivo (99 paginas)](../docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Whitepaper_Final_2026.pdf)
- [HTML imprimible](../docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Whitepaper_Final_2026.html)
- [Formulario LaTeX](../docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Formulario_Final_2026.tex)
- [Matriz de indicadores](../docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Matriz_Final_Indicadores_2026.csv)
- [Observaciones de ambos carteles](../docs/whitepaper/final/edicion_2026-12-05/matriz_observaciones_carteles.csv)
- [Estado del firmware](../evidence/firmware/compile_only_2026-12-05/README.md)

Nivel 2; E01-E03 son banco local, E04/E04-S/G04-G06/RF-MH/P0 son modelos. Windows y WSL: 44/44 pruebas historicas por entorno; P0: 13/13 separadas y 6 archivos de corrida verificados. No afirmar 57 pruebas integradas hasta una corrida nueva. Pruebas fisicas y autorizaciones: PEND. Validacion offline definitiva y CI/Codespaces deben comprobarse por separado.

Ejecutar desde la raiz:

```bash
python3 -m lab_sentinel.jury --full
python3 -m sentinel_cierre --output-root runs/p0
```
