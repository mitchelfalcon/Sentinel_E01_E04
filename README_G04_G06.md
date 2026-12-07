# SENTINEL | Laboratorio exploratorio G04–G06

Tres simulaciones nuevas, independientes de E01–E06. No son mediciones físicas ni resultados de un detector entrenado. Consulte `docs/g04-g06-models.md` antes de interpretar los indicadores.

## Ejecutar (Python 3.10+)

El motor utiliza solo la biblioteca estándar. No necesita paquetes pip, MCP, internet, radio ni hardware. Desde esta carpeta extraída:

```bash
python3 -m unittest discover -s tests -p test_g_simulations.py -v
python3 scripts/run_g_simulations.py all
```

En Windows PowerShell use `python` en lugar de `python3` si corresponde. Selecciones individuales: `G04`, `G05`, `G06`, o varias separadas por espacios. `--output-root RUTA` permite seleccionar una carpeta de resultados. Por defecto cada ejecución usa un subdirectorio único de `runs/g_simulations/`. No sobrescribe otros runs ni admite destinos bajo evidencia o fuentes protegidas del proyecto. La consola imprime la ruta nueva y el resultado de integridad.

```bash
python3 scripts/run_g_simulations.py G04 G06
python3 scripts/run_g_simulations.py --verify 'runs/g_simulations/REEMPLAZAR_POR_ID_REAL'
```

La verificación compara los archivos físicos con el manifiesto, incluidos metadatos y configuración. Resultados de ejemplo ejecutados en el entorno de creación están en `sample_results/`; no copiar esos resultados a la evidencia histórica del repositorio.

## Parámetros y resultados

- G04: `experiments/simulated/g04/config/g04_exploratory.json` — carga y congestión, fallo de ruta, PDR y latencia.
- G05: `experiments/simulated/g05/config/g05_exploratory.json` — presupuesto de carga y autonomía extrapolada.
- G06: `experiments/simulated/g06/config/g06_exploratory.json` — puntajes sintéticos, umbrales y transporte.

Los módulos se encuentran en `experiments/simulated/gXX/src/`. El ejecutor es nuevo; no reemplaza `scripts/run_experiments.py` del proyecto previo. Cada run incluye CSV de registros o réplicas, CSV de métricas, gráficos SVG, resúmenes JSON, copias de configuración, tiempos, hashes de las fuentes y `SHA256SUMS.json`. Los estados y métricas indefinidos se identifican de manera explícita.

## Instalar en el repositorio local existente

Primero cierre cualquier operación de Copilot que modifique archivos. Ejecute desde esta carpeta extraída, no desde el repositorio:

```bash
REPO='/mnt/c/Users/naile/source/repos/sentinel_integrado'
python3 install_g_models.py --repo "$REPO"
python3 install_g_models.py --repo "$REPO" --apply
```

El primer comando solo presenta el plan. El segundo copia exclusivamente los archivos de implementación, configuraciones, prueba, documentación y notebook que enumera el instalador, sin reemplazar archivos diferentes. Rechaza colisiones y enlaces simbólicos. Requiere la rama `integration/sentinel-completo`. No modifica `scripts/run_experiments.py`, `README.md`, fichas previas, datos originales, evidencia, paquetes, MCP ni Git. No copia los resultados de ejemplo. No hace commit/push. Si existen colisiones, no forzar; comparar versiones manualmente. Si falla una copia durante la escritura, el instalador informa los archivos creados o conserva un archivo parcial para revisión: no borra ni sobrescribe archivos del repositorio.

Luego, desde el repositorio:

```bash
cd "$REPO"
python3 -m unittest discover -s tests -p test_g_simulations.py -v
python3 -m unittest discover -s tests -v
python3 scripts/run_g_simulations.py all
```

Se incluyen 13 pruebas nuevas, ejecutadas correctamente en Linux con Python 3.13.5 en el entorno de creación. Aún se debe comprobar la integración con el código anterior y con los intérpretes de Windows y Kali del usuario. El paquete no afirma haber ejecutado esas pruebas locales.

## Visualización opcional en VS Code

Los SVG se pueden abrir directamente en el navegador. Para explorar los CSV y gráficas con Jupyter, cree un entorno virtual independiente (no instale dependencias globalmente). En Kali, desde el repositorio:

```bash
python3 -m venv "$HOME/.venvs/sentinel-analysis"
source "$HOME/.venvs/sentinel-analysis/bin/activate"
python -m pip install ipykernel jupyter matplotlib pandas numpy simpy
python -m ipykernel install --user --name sentinel-analysis --display-name 'Python (SENTINEL analysis)'
```

La instalación opcional depende de red y compatibilidad con la versión de Python. No es necesaria para el motor. Abra `notebooks/g04_g06_review.ipynb` y elija ese kernel. El notebook es de lectura, muestra los resultados locales y no ejecuta modelos automáticamente. Si no existe un run local completo, busca resultados de ejemplo en el paquete extraído.

## Siguiente paso científico

Revisar supuestos con las fuentes técnicas, ejecutar análisis de sensibilidad adicional, contrastar G04 con un modelo de canal apropiado (SimPy/ns-3/OMNeT++), medir corrientes reales para G05 y validar G06 con un protocolo ético y datos adecuados. No incorporar afirmaciones de alcance, 72 horas o detección real al whitepaper como resultados demostrados.
