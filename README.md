# SENTINEL 2026 — Red micelial de alertamiento distribuido

**Investigación técnico-científica · Nivel 2 · Corte de evidencias: 5 de diciembre de 2026**

SENTINEL propone un sistema wearable de alerta de emergencia con procesamiento local (Edge), una red de transporte Sub-GHz y gateways de salida. Su objetivo de investigación es mejorar la entrega de alertas cuando la conectividad convencional no está disponible. No es un servicio de emergencias operativo, un dispositivo homologado ni un detector de violencia validado en personas.

> **Idea rectora:** la alerta debe poder avanzar por una red de nodos colaboradores que descubran vecinos y caminos hacia una salida disponible, sin depender de una ruta urbana fija. La inspiración es la conectividad y adaptación de una red micelial; no se presupone que los hongos implementen protocolos digitales ni que SENTINEL pueda utilizar cualquier dispositivo conectado a Internet.

[Documento científico final](docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Whitepaper_Final_2026.pdf) · [Estado de cierre](docs/CIERRE_2026.md) · [Protocolo experimental MICELIO/M01 (propuesta)](docs/m01-micelio-plan.md)

## 1. Qué estamos construyendo

El sistema se organiza en cinco capas que pueden evaluarse por separado:

1. **Wearable y Edge:** adquisición y procesamiento local de señales, activación SOS manual o automática propuesta. Los sensores PPG, IMU y MEMS corresponden al concepto de diseño, no a una validación física concluida.
2. **Protocolo:** identidad de mensaje, integridad, confirmaciones y límites de retransmisión. Las versiones históricas y candidatas aún deben conciliarse.
3. **Malla terrestre:** relés Sub-GHz colaboradores. La versión actual evalúa redes de topología conocida; MICELIO/M01 propone que cada nodo aprenda sus vecinos y rutas localmente.
4. **Gateways:** salida hacia un servidor receptor autorizado mediante Internet terrestre y, como alternativa propuesta, un terminal satelital compatible. Si ninguna salida está disponible, almacenamiento temporal con vencimiento explícito.
5. **Receptor:** registro y confirmación de la recepción del evento, con deduplicación. La recepción técnica no implica que una persona haya atendido una emergencia.

```mermaid
flowchart LR
    W[Wearable Edge] --> R1[Relé autorizado 1]
    W --> R2[Relé autorizado 2]
    R1 <--> R2
    R1 <--> R3[Relé autorizado 3]
    R2 <--> R4[Relé autorizado 4]
    R3 <--> R4
    R3 --> GT[Gateway terrestre]
    R4 --> GS[Gateway satelital propuesto]
    GT --> S[Receptor de prueba]
    GS --> S
    R2 -. sin ruta .-> Q[Cola temporal]
    Q -. cuando vuelve la ruta .-> R4
```

**PROP — Arquitectura objetivo, no diagrama de infraestructura instalada.** Un relé podría ubicarse, mediante autorización, cerca de una escuela, comercio, cajero, semáforo o poste. No se necesita ni se permite acceder al software, los controles, las redes financieras o los sistemas de tránsito de esos equipos. Los relés deben pertenecer a SENTINEL o ser explícitamente compatibles y autorizados. La conectividad a Internet no equivale a compatibilidad LoRa ni a autorización para reenviar tráfico.

La radio LoRa/Sub-GHz y LoRaWAN no son sinónimos: LoRaWAN convencional utiliza una topología de estrella de estrellas con gateways y servidor; nuestra malla multisalto exige una capa de enrutamiento propia o una tecnología mesh compatible. Véase la [descripción de LoRaWAN de LoRa Alliance](https://lora-alliance.org/about-lorawan-old/).

## 2. Qué funciona actualmente y qué no

Las etiquetas distinguen la procedencia, no una escala de madurez intercambiable:

| Etiqueta | Significado |
|---|---|
| OBS | Registro de ejecución o dato observado bajo condiciones documentadas. Los ensayos locales no equivalen a pruebas RF. |
| MOD | Simulación o modelo ejecutado, con supuestos explícitos. |
| CALC | Cálculo derivado de datos o parámetros identificados. |
| EST | Estimación, no medición física ni cotización vinculante. |
| PROP | Diseño, especificación o propuesta pendiente de implementar/validar. |
| PEND | Evidencia o validación pendiente. |

| Componente | Evidencia disponible al corte | Alcance |
|---|---|---|
| E01 | 50/50, p50 1.050 ms, p95 2.504 ms | OBS, loopback local y análisis retrospectivo |
| E02 | 50/50 HOT conciliado, p50 26 ms, p95 48.20 ms; 180 registros Safari etiquetados separados | OBS; no sumar conjuntos sin comprobar relación |
| E03 | Windows y WSL: 60/60 por ruta directa y ruta de dos relés en cada ejecución integrada | OBS, HTTP local |
| E04 | 97/100; p50 44.964 ms, p95 67.484 ms; 48/50 tras fallo; semilla 42 | MOD, redundancia sintética |
| E04-S | 2,000 intentos, diez condiciones LOS/NLOS, semilla 20261123 | MOD, probabilidades parametrizadas |
| G04 | Congestión, colas y resiliencia | MOD, no tráfico urbano medido |
| G05 | 18 escenarios, 3,600 réplicas energéticas | MOD/EST, no autonomía real |
| G06 | 40,000 ventanas sintéticas y transporte | MOD, no detector real validado |
| RF-MH | 30 escenarios, 15,000 intentos, 1–3 saltos | MOD, pérdidas y tiempos calculados |
| Hardware lógico virtual | 6 casos evaluados | MOD, máquina de estados, no emulación eléctrica |
| P0 | 4,000 intentos de malla y 40,000 ventanas sintéticas; 13 pruebas de software y 6 archivos verificados en Kali | MOD + QA de software |
| Firmware | Códec candidato Python/C++17; banco TX COMPILE_ONLY con binarios ESP32-S3; RX incompleto en el último expediente | PROP/PEND: no acreditar funcionamiento SX1262 |
| MICELIO/M01 | Diseño de descubrimiento, rutas adaptativas, gateways y tolerancia a desconexiones | PROP, nuevo experimento por implementar; sin resultados |
| E05, malla física, S11, S-01 y E06 | Protocolos y plantillas | PEND |

Las corridas integradas anteriores de Windows y WSL registraron 44/44 pruebas y verificaron 69 archivos por entorno. Las 13 pruebas P0 se ejecutaron aparte. No se declara una suite final de 57 pruebas hasta ejecutar y contar la versión integrada que se distribuya. El paquete definitivo offline sin red externa y la publicación revisada siguen sujetos a validación. Los datos de planificación institucional y presupuesto no acreditan por sí mismos un permiso o convenio firmado.

### Limitación principal que motiva MICELIO

El código [sentinel_cierre/mesh.py](sentinel_cierre/mesh.py) define `NODES` y `LINKS` previamente. `route()` realiza una búsqueda en anchura (BFS) con costo uniforme; conoce los nodos que han fallado mediante el argumento `failed`. `simulate_event()` retira B a partir del intento 251 e introduce 80 ms ilustrativos de recuperación en el primer evento posterior. No hay descubrimiento de vecinos, propagación real de anuncios de rutas ni contención concurrente entre mensajes.

En la [corrida P0 reproducida](evidence/p0/reproduced/20261205T091010384030Z_fbb36c36/mesh_metrics.csv), la estrategia adaptativa con ACK supuesto de 12 B obtiene tras el fallo 250/250 en LOS y 139/250 (55.6 %) en NLOS. El resultado NLOS no permite afirmar que la recuperación sea suficiente. La ruta fija obtiene 0/250 después de perder su relé. Son resultados de un modelo con topología y fallo conocidos; **no prueban autodescubrimiento ni una malla urbana funcionando**. No deben reemplazarse ni editarse para aparentar mejora.

## 3. Cómo leer el repositorio

Si eres integrante del jurado, comienza por este README y continúa en este orden:

| Orden | Archivo o carpeta | Qué revisar |
|---|---|---|
| 1 | [Whitepaper definitivo](docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Whitepaper_Final_2026.pdf) | Problema, arquitectura, metodología, resultados y conclusiones. |
| 2 | [Matriz de observaciones](docs/whitepaper/final/edicion_2026-12-05/matriz_observaciones_carteles.csv) | Respuesta a los criterios de ambos carteles. |
| 3 | [Formulario LaTeX](docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Formulario_Final_2026.tex) y [matriz de indicadores](docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Matriz_Final_Indicadores_2026.csv) | Ecuaciones, unidades, resultados y trazabilidad. |
| 4 | [Índice experimental](experiments/indice_fuentes.md) | Relación entre cada experimento y sus fuentes. |
| 5 | [Evidencias Windows](evidence/jury/20261205T080514958651Z_cbb797d9/jury_summary.json) y [WSL](evidence/jury/20261205T073635430720Z_262f3acd/jury_summary.json) | Ejecuciones anteriores y estado de cada paso. |
| 6 | [Métodos RF](lab_sentinel/METHODS.md), [configuración RF](lab_sentinel/radio_config.json) y [protocolo P0](docs/p0/protocolo_y_validacion.md) | Parámetros, límites, modelo de radio, integridad y pruebas. |
| 7 | [Índice de integración P0](docs/p0/indice-integracion.md) y [estado de firmware](evidence/firmware/compile_only_2026-12-05/README.md) | Separación entre muestra, corrida propia, códec y compilación. |
| 8 | [MICELIO/M01](docs/m01-micelio-plan.md) | Hipótesis nueva, implementación prevista y condiciones de refutación. |

También puede abrirse [el whitepaper HTML](docs/whitepaper/final/edicion_2026-12-05/SENTINEL_Whitepaper_Final_2026.html) localmente en un navegador.

```text
SENTINEL/
  sentinel/                    análisis, UART y modelos originales
  sentinel_cierre/             P0: malla, detector, energía y códec
  lab_sentinel/                simulación RF, hardware lógico y jurado
  experiments/                 fichas E01–E06, E04-S, G04–G06
  firmware/                    bancos compile_only y candidato P0
  scripts/                     ejecutores y validación
  tests/                       regresión de software
  legacy/e01_e02/               banco histórico
  data/                        datos originales y plantillas
  evidence/                    corridas preservadas y manifiestos
  docs/                        métodos, whitepaper y MICELIO/M01
  phases/                      cuatro fases originales
  notebooks/                   análisis científico opcional
  web/                         presentación del proyecto
```

`evidence/` contiene evidencia preservada; no usarlo como destino de nuevas corridas. `runs/` es para resultados nuevos. `sample_results` identifica muestras de referencia; `reproduced` identifica una ejecución reproducida. Las rutas del cuadro corresponden a la versión candidata de publicación del 05-dic-2026; la carpeta de desarrollo puede tener material histórico adicional.

## 4. Ejecutar el laboratorio sin hardware

### Requisitos

- Python 3.14.x (versiones registradas 3.14.4 en Windows y 3.14.7 en WSL/Kali). Comprobar compatibilidad si se utiliza otra versión.
- Terminal PowerShell o Bash; no es necesario instalar Visual Studio, Copilot, Jupyter ni MCP para el núcleo.
- Copia completa y revisada del repositorio o ZIP del jurado. El servidor HTTP de E03 usa localhost; no requiere un servicio de emergencias externo.
- Mantener conexión local disponible. Para acreditar modo offline, realizar la prueba sin salida a Internet, después de preparar Python.
- Firmware y análisis Jupyter son opcionales. No utilizar una `.venv` copiada de otro sistema.

Desde la raíz extraída (donde están `scripts/`, `lab_sentinel/` y `sentinel_cierre/`):

**Kali/Linux/WSL**

```bash
python3 --version
python3 -m venv --without-pip .venv
.venv/bin/python -m lab_sentinel.jury --help
.venv/bin/python -m sentinel_cierre --help
.venv/bin/python -m lab_sentinel.jury --full --output-root runs/jury
.venv/bin/python -m sentinel_cierre --output-root runs/p0
```

**Windows PowerShell**

```powershell
python --version
python -m venv --without-pip .venv
.\.venv\Scripts\python.exe -m lab_sentinel.jury --help
.\.venv\Scripts\python.exe -m sentinel_cierre --help
.\.venv\Scripts\python.exe -m lab_sentinel.jury --full --output-root runs/jury
.\.venv\Scripts\python.exe -m sentinel_cierre --output-root runs/p0
```

El lanzador `jury --full` ejecuta las pruebas y los experimentos base E/G/RF; la versión del lanzador examinada no ejecuta la simulación P0 como un paso explícito, por eso se ofrece el comando separado. El descubrimiento de pruebas puede incluir `test_closure.py` si está presente. Reportar el número real de pruebas, códigos de salida y archivos verificados, sin sumar dos veces la misma prueba. Los ejecutores crean subdirectorios independientes; si algún comando falla, revisar su log y conservar la corrida fallida. No interpretar su mera existencia como ejecución satisfactoria.

### Reproducción selectiva

Los ejemplos usan `python`; en Kali puede utilizarse `.venv/bin/python` o `python3` si el intérprete correcto está configurado.

```bash
python -m scripts.verify_data_integrity
python -m unittest discover -s tests -v
python scripts/run_experiments.py E01 E02 E03 --output-root runs/experiment_runs
python scripts/run_experiments.py E04 E04-S --seed 42 --seed-e04-s 20261123 --count 100 --n 200 --output-root runs/experiment_runs
python scripts/run_g_simulations.py all --output-root runs/g_simulations
python -m lab_sentinel.run --output-root runs/rf
python -m unittest discover -s tests -p test_closure.py -v
python -m sentinel_cierre --output-root runs/p0
```

E01/E02 en el ejecutor analizan datos anteriores; E03 realiza un nuevo ensayo HTTP local. E04/E04-S, G04–G06, RF-MH y P0 son simulaciones. No utilizar sus resultados como mediciones del canal de radio.

### Verificar evidencia sin repetir una simulación

```bash
python -m lab_sentinel.jury --verify evidence/jury/20261205T080514958651Z_cbb797d9
python -m lab_sentinel.jury --verify evidence/jury/20261205T073635430720Z_262f3acd
python -m sentinel_cierre --verify evidence/p0/reproduced/20261205T091010384030Z_fbb36c36
```

Los manifiestos verifican los bytes de archivos registrados, no la validez científica o la autorización del experimento. No introducir archivos dentro de una corrida cerrada. Si falta algún archivo de evidencia en el ZIP, consultar el inventario autorizado y registrar el faltante.

## 5. Interpretar resultados y localizar problemas

- **PDR:** entregas únicas divididas entre todos los intentos originales. No contar retransmisiones como nuevos SOS ni eliminar fallos del denominador. En RF-MH/P0, comprobar si la métrica significa recepción confirmada por salto o confirmación de aplicación.
- **Latencia:** tiempo entre eventos claramente identificados. RTT HTTP, tiempo en aire LoRa, tiempo de espera de cola y latencia extremo a extremo no son equivalentes. Los percentiles de mensajes entregados no describen mensajes perdidos.
- **LOS/NLOS:** línea de vista/sin línea de vista. Son condiciones modeladas hasta que existan mediciones de campo.
- **Energía:** G05 y P0 modelan consumo bajo corrientes hipotéticas. No acreditan 72 horas de autonomía.
- **Detector:** G06 y P0 usan ventanas sintéticas; no acreditan detección de violencia en personas.
- **ACK:** distinguir confirmación del siguiente salto, almacenamiento persistente en gateway y recepción del servidor de aplicación. La respuesta humana es otro estado, fuera del alcance de este laboratorio.

Ejemplo de lectura de la tabla P0: filtrar `condition=NLOS`, `policy=adaptive`, `ack_bytes=12`, `phase=post`. `n=250`, `confirmed=139`, `pdr_pct=55.6`. Revisar también `on_time_pct`, `p95_ms` y las causas de fallo en `mesh_events.csv`. El experimento MICELIO deberá comparar políticas de forma controlada, sin modificar esas cifras.

## 6. Hacia una malla micelial falsable (MICELIO/M01)

La propuesta de ingeniería conserva el wearable y el transporte existentes y sustituye, en una versión experimental independiente, el selector de rutas estáticas por estados locales:

- Descubrimiento mediante anuncios de vecinos (HELLO) autenticados y caducidad de vecinos.
- Anuncios de gateways con identidad, versión y disponibilidad de salida; evitar que el algoritmo sepa por adelantado qué nodo fallará.
- Selección de rutas considerando calidad bidireccional, retraso, congestión y disponibilidad; ETX como primera referencia.
- Siguiente salto alternativo, expiración, reintentos limitados, TTL, deduplicación y control de bucles.
- Almacenamiento y reenvío cuando no exista ruta (con vencimiento y estado visible de pendiente).
- Salida terrestre primero o ruta satelital disponible, según plazo, costo energético y política predefinida. El gateway satelital necesita su propio terminal, antena, servicio y autorización; no es una capacidad del SX1262 por sí mismo.

La arquitectura se inspira en [RPL/RFC 6550](https://www.rfc-editor.org/rfc/rfc6550), [ETX/RFC 6551](https://www.rfc-editor.org/rfc/rfc6551), [Babel/RFC 8966](https://www.rfc-editor.org/rfc/rfc8966), [Trickle/RFC 6206](https://www.rfc-editor.org/rfc/rfc6206) y [DTN Bundle Protocol/RFC 9171](https://www.rfc-editor.org/rfc/rfc9171). No se afirma implementar ni cumplir esos estándares. [Meshtastic](https://meshtastic.org/docs/overview/mesh-algo/) proporciona una referencia práctica de flooding gestionado y encaminamiento por siguiente salto. La originalidad no consiste en inventar de nuevo mesh o satélite, sino en plantear, integrar y evaluar una arquitectura adaptativa para el caso de uso, bajo restricciones comprobables.

**Hipótesis propuesta:** una política que aprende vecinos y rutas de forma distribuida aumenta la proporción de SOS únicos recibidos por el servidor dentro de un plazo frente a las rutas fijas y a una inundación limitada, bajo fallos y enlaces variables comparables. Puede refutarse si no mejora, si aumenta excesivamente la carga, si produce falsas confirmaciones o si pierde la ventaja frente a una estrategia de referencia razonable. El plan [MICELIO/M01](docs/m01-micelio-plan.md) fija escenarios, métricas, umbrales ilustrativos y reglas de decisión antes de correrlo.

No hay todavía un comando M01 implementado. No ejecutar nombres de módulos futuros ni atribuirlos a resultados anteriores.

## 7. Seguridad, privacidad y alcance del firmware

- Un nodo urbano se incorpora mediante autorización y configuración explícita; nunca mediante exploración de redes ajenas, uso de credenciales de terceros o acceso al controlador de semáforos/cajeros.
- La malla debe transportar alertas mínimas seudonimizadas, no audio crudo, identificación innecesaria ni información personal pública. Usar cifrado autenticado y protección contra repetición como requisitos de ingeniería; CRC y SHA-256 sin clave no autentican remitentes ni garantizan confidencialidad.
- Mantener claves fuera de Git y de los paquetes del jurado. El modo de prueba utiliza identidades y datos sintéticos.
- No enviar alertas a 911/C5, instituciones o personas reales. No cargar firmware en placas ni emitir RF sin la revisión regulatoria y los procedimientos de banco aplicables.
- Conciliar el formato histórico de 21 B con CRC-8 y SHA externo, el prototipo 29/10 B, el transporte UART y el candidato P0 21/12 B. El tamaño de una trama de datos no puede extrapolarse al control de enrutamiento o al sobre criptográfico.
- E05, malla física, S11, S-01 y E06 requieren mediciones/instrumental y, cuando corresponda, aprobación ética, de seguridad y regulatoria. No afirmar alcance de 15 km, autonomía real de 72 h ni asistencia institucional validada.

## 8. Desarrollo, publicación y próximos pasos

1. Preservar la edición de Nivel 2 y las corridas verificadas como línea base. No modificar `evidence/` ni los manifiestos para hacer coincidir una simulación nueva.
2. Implementar MICELIO/M01 en un módulo nuevo, con Python estándar y backend RF simulado. Empezar con 6–12 nodos virtuales, luego escenarios de escala y congestión. El plan incluye un control negativo sin salida.
3. Comparar fijo, flooding limitado y política adaptativa con las mismas trazas de eventos/fallos, presupuesto de reintentos y canal. La entrega oportuna y la ausencia de falsas confirmaciones son más importantes que incrementar el número de saltos.
4. Incorporar un gateway de Internet simulado y un adaptador satelital simulado. Evaluar por separado la malla hasta gateway y la recepción final. Sustituir los adaptadores por hardware únicamente después de pruebas y autorizaciones.
5. Validar el ZIP limpio offline en Windows y Kali/WSL, con logs y hashes. Codespaces es una alternativa en línea, no una prueba de ejecución offline.
6. Revisar privacidad, licencias, archivos privados, tamaño e historial antes de publicar. La rama limpia de publicación no reemplaza el respaldo completo del proyecto. Actualizar el inventario y auditar cualquier cambio posterior.
7. Actualizar el whitepaper mediante un anexo M01 con hipótesis, código, semillas, resultados favorables y desfavorables y límites; no modificar el significado de los experimentos originales.

El manual y el plan nuevos no ejecutan ninguna conexión, no instalan paquetes y no modifican el código. Las propuestas de MICELIO no son una validación concluida.

## 9. Fuentes y trazabilidad

**Fuentes internas:** whitepaper final, §3.8/P0, §4.9 y §4.12; paquetes originales del laboratorio RF y de P0; corridas Windows, WSL y P0 reproducida enlazadas arriba. Los comandos se cotejaron con los ejecutores archivados y las rutas con el inventario de publicación `INCLUIDOS.tsv`. La revisión del README no supone acceso a la computadora del autor ni verificación del estado remoto actual.

**Referencias de diseño:** RFC 6550 (RPL, 2012), RFC 6551 (métricas LLN, 2012), RFC 8966 (Babel, 2021), RFC 6206 (Trickle, 2011), RFC 9171 (BPv7, 2022), documentación LoRa Alliance y Meshtastic enlazadas en este archivo. Para un gateway satelital, un ejemplo de familia de servicios de mensajes cortos es [Iridium SBD](https://investor.iridium.com/09-08-2014-iridium-sbd-transceivers-are-priced-right-for-next-generation-m2m-solutions); su disponibilidad, contrato y parámetros deben verificarse antes de elegir proveedor. No hay terminal satelital instalado o probado en el expediente consultado.

**Repositorio de referencia:** [mitchelfalcon/Sentinel_E01_E04](https://github.com/mitchelfalcon/Sentinel_E01_E04). Consultar `LICENSE` y `CITATION.cff` en la revisión publicada. Este README describe una versión candidata; no certifica que la rama remota contenga ya estos cambios.

## Edición 3.2 — Biblioteca y cierre

- [Índice de PDF](docs/INDICE_PDF.md)
- [Cierre de investigación](docs/cierre/README.md)
- [Arquitectura MICELIO / Youden](docs/arquitectura/CIERRE_MICELIO_YOUDEN.md)
- [Whitepaper 206 páginas](docs/whitepaper/final/edicion_2026-12-06/SENTINEL_7_206_paginas_revision_Youden.pdf)
- [Directriz 50 páginas](docs/whitepaper/final/edicion_2026-12-06/SENTINEL_7_50_paginas_revision_Youden.pdf)
