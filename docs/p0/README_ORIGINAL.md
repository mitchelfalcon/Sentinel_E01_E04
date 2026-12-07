# SENTINEL | Cierre computacional P0 (propuesta nueva)

Complemento externo y no destructivo. Usa `lab_sentinel.radio` ya integrado en SENTINEL. No instala paquetes, no modifica el repositorio, no usa red ni accede a radio, sensores, puertos serie, instituciones o personas. Resultados de muestra: Linux/Python 3.13.5, compilacion del codec C++17 en host. No es firmware fisico validado ni reemplaza E01-E06/G04-G06/RF-MH. Todos los modelos nuevos son exploratorios.

## Reproduccion en Kali
Extraer el ZIP fuera del repo, por ejemplo en `source/backups/`. Definir KIT como la carpeta extraida `SENTINEL_CIERRE_P0`, y REPO como `sentinel_integrado`. El modulo de radio existente debe estar en `REPO/lab_sentinel/`.

```bash
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$KIT:$REPO"
python3 -m unittest discover -s "$KIT/tests" -v
OUT=$(mktemp -d /mnt/c/Users/naile/source/backups/sentinel_p0_runs_XXXXXXXX)
python3 -m sentinel_cierre --output-root "$OUT"
python3 -m sentinel_cierre.audit --repo "$REPO" > "$OUT/auditoria_protocolo.json"
g++ -std=c++17 -Wall -Wextra -Werror -pedantic "$KIT/firmware/host_test.cpp" -o "$OUT/codec_host"
"$OUT/codec_host" | tee "$OUT/codec_host.log"
```

El ejecutor imprime una carpeta nueva por corrida; usar `python3 -m sentinel_cierre --verify RUTA_DE_CORRIDA` para verificar todos sus archivos (no introducir archivos adicionales en esa carpeta). Comparar los hexadecimales del host con `protocol_vectors.json`. Las muestras incluidas registran la coincidencia real en Python y C++. El modulo `lab_sentinel.radio` de referencia tiene SHA-256 `0e7f82b4218d4d9fb6af062cd3ca358bce5a1c5f50d1e0b24e403b2b18bb5f97`; si cambia, comparar versiones antes de comparar indicadores. La configuracion local se registra en cada corrida.

## Windows PowerShell
Con las mismas rutas, ` $env:PYTHONPATH="$KIT;$REPO" ` y ` $env:PYTHONDONTWRITEBYTECODE='1' `. Usar `python` en lugar de `python3`, salida externa nueva. El codec host puede compilarse con Visual Studio Developer Command Prompt (`cl /std:c++17 /EHsc ...`) o g++ compatible, sin radio. Windows no fue ejecutado en la creacion de este complemento.

## Archivos principales
- `sentinel_cierre/mesh.py`: grafo de cuatro nodos y rutas minimas, fallo de B, comparacion ACK 10/12 B usando nucleo RF-MH existente, carga energetica incremental.
- `sentinel_cierre/detector.py`: detector sintetico acoplado al transporte virtual, seis umbrales, sin sensores reales.
- `sentinel_cierre/measure.py`: analiza CSV de E05, S-01 y E06 sin acreditar procedencia por si solo.
- `sentinel_cierre/protocol.py` y `firmware/protocol.hpp`: candidato nuevo PROP de trama 21 B/ACK 12 B, CRC32. No implementa el formato historico ni seguridad criptografica. Los vectores verificados permiten decidir interoperabilidad tras revisar fuentes.
- `firmware/esp32_compile_only`: proyecto PROP para comprobar compilacion del codec en ESP32-S3 generico; sin RadioLib, sin emitir. No compilado para placa objetivo en esta entrega. No cargar a hardware. No sustituye compilacion del firmware original TX/RX ni su revision mbedTLS.
- `plantillas/`: CSV vacios y metadatos PEND, no mediciones inventadas.
- `sample_results/`: corrida real de simulacion, resultados completos, manifiesto y logs de prueba.
- `docs/`: protocolo de banco, modelo, criterios de cierre y referencias de regulacion.

## Analisis de datos aportados
Ejecutar solo con CSV autorizado y revisado. Las plantillas vacias se rechazan (PEND). Las salidas usan `SUPPLIED_NOT_INDEPENDENTLY_VERIFIED` o `SYNTHETIC`, nunca convierten datos suministrados en evidencia fisica por si mismas.

```
python3 -m sentinel_cierre.measure E05 RUTA.csv --source supplied
python3 -m sentinel_cierre.measure S01 RUTA.csv --source supplied
python3 -m sentinel_cierre.measure E06 RUTA.csv --source supplied --threshold UMBRAL --authorization-ref REFERENCIA_LOCAL
```
El analizador E06 requiere una referencia de aprobacion, pero no la puede verificar. No registrar datos personales, audio crudo ni identidad. No ajustar el umbral con el conjunto de prueba. Usar datos anonimizados/seudonimizados bajo plan etico aprobado y grupos independientes.

## Restricciones
Los resultados no representan alcance RF, autonomia medida, deteccion real de violencia, despacho ni homologacion. El modelo usa conmutacion con conocimiento del estado del nodo y retardo ilustrativo; no descubrimiento de rutas real, contencion ni interferencia. Los 10/12 B comparados en el modelo tienen igual ToA para SF7/BW125/CR4/5 bajo sus supuestos. Eso no resuelve el contenido del ACK. No activar emisiones hasta dictamen aplicable, banco y plan aprobado. No se ejecutaron operaciones Git.
