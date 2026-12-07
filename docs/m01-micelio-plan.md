# MICELIO/M01 — Protocolo experimental propuesto

**Estado: PROP.** Fecha de propuesta: 2026-12-05. M01 es un identificador nuevo sugerido para no confundir esta mejora con E04, E05, G04 o P0. No es una ejecución de resultados ni un estándar implementado. Debe aprobarse y congelarse antes de evaluar resultados definitivos.

[Regresar al README](../README.md)

## 1. Pregunta, alcance e hipótesis

¿Puede una malla de nodos cooperantes descubrir y mantener rutas hacia uno o varios gateways, utilizando únicamente información local, y aumentar la entrega de alertas únicas dentro de un plazo ante enlaces variables y fallos, con costos de control, energía y latencia aceptables?

**H0:** en las condiciones definidas, la política propuesta no ofrece una mejora de entrega oportuna que alcance el efecto mínimo preespecificado frente a flooding limitado y ruta fija. **H1:** ofrece esa mejora sin superar límites de carga y sin confirmaciones falsas. Si no se alcanzan los criterios, la hipótesis de mejora no queda respaldada bajo esas condiciones. Un fallo en una simulación no invalida universalmente la arquitectura ni puede ocultarse.

Alcance: transporte de alertas sintéticas en red simulada. No se estudia el detector de violencia en personas, ni se acredita cobertura urbana real, operación con infraestructura pública, autonomía, autorización de RF o entrega a servicios de emergencia.

## 2. Arquitectura objetivo

- **W (wearable):** genera eventos únicos; puede funcionar como hoja y no tiene obligación de retransmitir tráfico de otros. Esto protege su presupuesto energético.
- **R (relé):** un nodo compatible, registrado y autorizado; puede ubicarse en un emplazamiento urbano con autorización. Mantiene vecinos, rutas y cola limitada. No accede al controlador o red operativa del emplazamiento.
- **GT (gateway terrestre):** relé más adaptador autorizado Ethernet, Wi-Fi o celular. Publica su disponibilidad de salida comprobada hacia un receptor de prueba.
- **GS (gateway satelital):** relé más adaptador de terminal de satélite independiente. Para M01 el adaptador es una maqueta determinista; no transmite realmente. Una alternativa física exige módulo/terminal y antena adecuados, visibilidad, servicio habilitado, costo y permisos.
- **S (servidor de prueba):** destino final único y deduplicador persistente. Registra el identificador de evento y devuelve un acuse de aplicación. Un ACK de radio no equivale a ese acuse.

```mermaid
stateDiagram-v2
    [*] --> Descubriendo
    Descubriendo --> RutaDisponible: anuncios válidos y enlace confirmado
    RutaDisponible --> Enviando: alerta en cola
    Enviando --> CustodiaLocal: siguiente nodo confirma almacenamiento
    Enviando --> RutaDisponible: fallo y alternativa factible
    Enviando --> Pendiente: sin alternativa
    CustodiaLocal --> Entregado: acuse del receptor de aplicación
    CustodiaLocal --> Pendiente: sin salida confirmada
    Pendiente --> RutaDisponible: enlace o salida reaparece
    Pendiente --> Expirado: vence vida útil
    Descubriendo --> Pendiente: evento y sin ruta
    Entregado --> [*]
    Expirado --> [*]
```

El simulador conserva una verdad de referencia de enlaces y fallos para evaluar resultados, pero **el algoritmo distribuido no puede leer esa información global**. Solo recibe mensajes, temporizadores, observaciones de enlace y confirmaciones. Una política con información perfecta puede servir de cota diagnóstica, no de prueba de descubrimiento.

## 3. Protocolo lógico de descubrimiento y transporte

No se asignan tamaños definitivos de trama antes de conciliar el firmware. Cada mensaje tiene versión, tipo, identidad seudónima de nodo, identificador de mensaje/secuencia, y los campos necesarios para caducidad, correlación e integridad. Especificar la serialización, autenticación, anti-replay, bytes y tiempo en aire para cada tipo antes de comparar costo energético.

| Mensaje lógico | Función | Restricción |
|---|---|---|
| HELLO | Anuncia identidad, capacidades y presencia | Solo nodos enrolados; caduca, periodicidad y jitter configurables |
| PROBE / respuesta | Estima probabilidad de éxito bidireccional | No confundir RSSI alto con enlace confiable |
| GW_ADV | Gateway y época/versión, disponibilidad, costo de salida y caducidad | Disponibilidad observada, no supuesta; evitar anuncios obsoletos |
| ROUTE_ADV | Costo/rango acumulado por gateway y siguiente salto | Aceptar rutas factibles, evitar bucles, invalidar al caducar |
| SOS | Alerta única con TTL de saltos y tiempo de expiración | Cifrado autenticado propuesto; datos mínimos |
| HOP_ACK | Confirma recepción del mensaje correlacionado por el siguiente nodo | No acredita entrega al servidor |
| CUSTODY_ACK | Confirma almacenamiento persistente para reenvío | No acredita entrega al servidor; definir quién conserva la copia |
| APP_ACK | El receptor confirma recepción única del evento | Solo esta confirmación permite estado final de recepción confirmado |

MVP: anuncios de gateway propagados mediante vecinos con costo positivo; cada nodo elige padres factibles hacia un gateway/época. Mantener como máximo un conjunto limitado de alternativas, invalidar vecinos tras timeout, agregar histéresis para evitar oscilaciones y conservar una caché de identificadores para deduplicar. En cada reenvío decrementar TTL. Usar límites de cola y reintentos, y registrar expiración. Para el MVP simulado puede incluirse historial de nodos visitados con tamaño contabilizado; una implementación compacta posterior deberá conservar las garantías de prevención de bucles. No afirmar conformidad RPL o Babel por implementar solo estas ideas.

## 4. Mejorar saltos: métricas y función objetivo

Referencia de calidad bidireccional (RFC 6551, §4.3.2):

$$ETX_{ij}=\frac{1}{d_{f,ij}\,d_{r,ij}}$$

$d_f$: proporción estimada de recepción de datos; $d_r$: proporción estimada de recepción del ACK en sentido inverso. Si no hay estimación confiable, el enlace permanece desconocido o se explora con un presupuesto limitado; no asignar calidad perfecta por defecto. Una probabilidad nula implica costo infinito. Registrar ventanas, muestras y caducidad de la estimación.

Para una primera comparación, usar costo de ruta $\sum ETX_{ij}$. Luego evaluar una política compuesta con términos adimensionales normalizados, pesos no negativos y costo estrictamente positivo:

$$C_{ij}=w_q ETX_{ij}+w_t\frac{\widehat{t}_{ij}}{t_0}+w_e\frac{\widehat{Q}_{ij}}{Q_0}+w_b\,\rho_j$$

$\widehat{t}$: demora estimada (incluye cola y servicio); $\widehat{Q}$: carga incremental estimada; $t_0,Q_0$: escalas positivas predefinidas; $\rho$ ocupación de cola entre 0 y 1. Evaluar costo acumulado por gateway y agregar costo de salida. Empezar por ETX solo y congelar pesos de la variante compuesta con semillas de desarrollo separadas. No prometer convergencia u óptimo global sin demostrar las propiedades del algoritmo. TTL, deduplicación y reglas de factibilidad son obligatorios incluso si el costo parece favorable.

Con enlaces independientes sin reintentos, la probabilidad de entrega en una ruta de $h$ saltos es:

$$P_{\rm ruta}=\prod_{i=1}^{h}p_i$$

Ejemplo CALC, parámetros hipotéticos: un enlace directo con $p=0.60$ logra 60 %; tres enlaces de $p=0.90$ tienen $0.90^3=72.9\%$. Tres enlaces de 0.80 dan 51.2 %. **Más saltos no significan necesariamente mejor entrega.** La correlación de sombras/interferencia, reintentos, pérdida del ACK y contención invalidan la simple multiplicación como predicción general. El simulador debe computar cada evento y contabilizar el tiempo en aire de datos, ACK y control. El costo energético debe incluir escucha, anuncios y cola/reintentos, no solamente transmisión de SOS.

## 5. Implementación propuesta, sin alterar experimentos históricos

```text
sentinel_micelio/                  # nuevo módulo, no existente aún
  __init__.py
  discovery.py                     # vecinos, calidad, caducidad
  routing.py                       # anuncios, selección y alternativas
  transport.py                     # TTL, cola, ACK y deduplicación
  gateways.py                      # adaptadores terrestre y satelital mock
  simulator.py                     # eventos discretos y canal compartido
  metrics.py                       # entrega única, oportunidad, costo
  __main__.py                      # ejecutor y verificación
experiments/simulated/m01/
  README.md
  config/m01_preregistered.json
  docs/
tests/test_micelio.py
```

**Esta estructura es PROP.** Reutilizar funciones de `lab_sentinel/radio.py` (FSPL, tiempo en aire, pérdidas y enlace) después de inspeccionar su API. No reutilizar `sentinel_cierre.mesh.route()` como algoritmo distribuido: requiere el grafo completo. Puede conservarse como comparador de información perfecta. Añadir una capa de eventos discretos con `heapq` de Python estándar o SimPy opcional. Usar un canal compartido que represente transmisiones simultáneas, colisiones/ocupación, backoff, pérdida de control y escucha de relés. Mantener costos y límites iguales para las políticas; incluir todo el tráfico de control.

### Comparadores

| Política | Definición |
|---|---|
| B0 | Ruta fija predefinida; no recuperación autónoma. |
| B1 | Flooding limitado, deduplicación, TTL, backoff y mismo presupuesto de reintentos. |
| B2 | Malla local ETX sin métrica compuesta; comparación de ablación. |
| M01 | Malla local con alternativa factible, métricas normalizadas y cola tolerante a desconexión. |
| Oracle opcional | Selección de ruta con información global ideal; solo cota diagnóstica. |

Todos los comparadores reciben el mismo tráfico generado, topología física subyacente, eventos de fallo, modelos de radio, gateways y presupuestos de retransmisión y tiempo en aire. Comparar latencia/energía/carga de control y no solamente PDR. Si alguna política necesita más bytes de cabecera, contar ese costo. Incluir un comparador externo tipo Meshtastic solo cuando la configuración y métricas sean comparables; no atribuirle resultados de este modelo.

## 6. Diseño experimental y criterios falsables (a aprobar)

Los valores de esta sección son **propuestos**, no requisitos oficiales de la universidad ni umbrales de seguridad clínicamente validados. No ajustar umbrales después de observar los resultados de evaluación. Usar registros sintéticos, sin conexiones externas.

| Escenario | Perturbación controlada | Pregunta |
|---|---|---|
| M01-A | 6–12 nodos; nodo nuevo inicialmente desconocido | ¿Se incorpora y descubre una ruta por mensajes locales? |
| M01-B | Caída de un relé en momento no anunciado, ruta alternativa físicamente posible | ¿Detecta la caída y recupera entrega? |
| M01-C | Enlaces NLOS/asimétricos, variabilidad y movimiento | ¿Selecciona enlaces útiles y evita rutas obsoletas? |
| M01-D | 12, 30 y 60 nodos; carga baja/media/alta, colisiones y colas | ¿Escala sin tormenta de retransmisiones? |
| M01-E | Gateway terrestre cae; gateway satelital mock disponible, con retardo y pérdidas | ¿Elige otra salida y distingue recepción final de ACK local? |
| M01-F | Ningún camino al gateway durante un intervalo; contacto posterior | ¿Conserva alertas pendientes y las reenvía si reaparece la ruta antes de expirar? |
| M01-G | Partición permanente, duplicados, ACK perdido o inválido, anuncio obsoleto | ¿Evita falsos éxitos, bucles y duplicación de registros finales? |

Primera configuración exploratoria sugerida: 500 alertas por réplica y 30 semillas de evaluación independientes por estrato comparado, tras un conjunto de desarrollo separado. Definir antes de ejecutar distribución de llegadas, geometrías hipotéticas, duración de calentamiento, fallos, condición física de enlaces, capacidad de colas, tiempo de HELLO y vencimiento, límite de saltos y reintentos. Por ejemplo, explorar TTL 4/8 y 1/3 intentos por salto como sensibilidad, sin declarar un ajuste ganador usando el conjunto de evaluación. La cantidad propuesta no sustituye un análisis de potencia con variabilidad por réplica; el piloto de desarrollo puede determinar el tamaño final antes de congelar el diseño.

**Métricas primarias:**

$$PDR_{app}=\frac{N_{\rm SOS\ únicos\ recibidos\ por\ S}}{N_{\rm SOS\ generados}}$$

$$P_{\rm oportuno}(D)=\frac{N_{\rm SOS\ únicos\ recibidos\ antes\ de\ D}}{N_{\rm SOS\ generados}}$$

El receptor simulado registra recepción y ACK de aplicación; separar `app_received` de `app_confirmed_at_source` para que un ACK perdido no sea una recepción inexistente ni un éxito falsamente confirmado. Denominador incluye fallos, expiraciones, colas llenas y mensajes sin ruta. Medir p50/p95 condicionales a entrega, tiempo de descubrimiento y recuperación, número de saltos, transmisiones por SOS generado, bytes y tiempo en aire de control/datos, ocupación de canal, duplicados y carga energética. Reportar el plazo de cada vía por separado: terrestre y satelital no tienen por qué tener el mismo retardo.

**Ejemplo de criterios preregistrables:**

- M01-A: al menos 95 % de nuevas incorporaciones en 10 s bajo la configuración estable seleccionada, sin anunciar de forma global el alta. Registrar casos que no se incorporan.
- M01-B/C (rutas alternativas y salida terrestre disponibles): plazo ilustrativo $D=2.5$ s; mejora absoluta de entrega oportuna ≥10 puntos porcentuales frente al comparador adaptativo simple B2 y flooding B1, con límite inferior del IC95 % de diferencia mayor que 0. Comparar también B0. Meta absoluta independiente: ≥90 % de entrega oportuna en el estrato nominal designado; una mejora relativa no basta si la entrega absoluta es deficiente.
- M01-D: declarar degradación al aumentar carga; criterio ilustrativo de costo de control/datos total por alerta generada ≤1.25 veces B1 en el escenario nominal y ≤ límite de ocupación predefinido. No tratar el 25 % como límite universal. Medir carga incluso si no hay entregas.
- M01-E: mock satelital con plazos y disponibilidad parametrizados, por ejemplo plazo de 120 s; meta ilustrativa ≥90 % de recepción oportuna en condiciones nominales del adaptador. Variar el retardo (p. ej. 5–60 s) y la disponibilidad como supuestos, no especificaciones de proveedor. No confundir resultado con comunicación satelital efectiva.
- M01-F: medir proporción recibida antes de expirar cuando el contacto retorna y latencia de almacenamiento. El intervalo sin conectividad cuenta como espera y como fallo para el plazo inmediato si se excede.
- M01-G y todos los estratos: cero confirmaciones finales falsas y cero registros finales duplicados; ninguna retransmisión supera TTL o presupuesto; ninguna alerta expirada se presenta como oportuna. El control negativo sin salida debe producir cero recepciones finales durante la partición permanente. Si falla una invariante, el algoritmo queda no apto en esa prueba incluso si su PDR es alto.

Una vez elegidos los umbrales, guardar configuración, versión de código y semillas. No excluir escenarios desconectados para mejorar PDR global; informar estratos conectados y desconectados y el total. La existencia de una ruta física puede determinarse después de la corrida mediante el simulador como diagnóstico, no como entrada al algoritmo. Una red permanentemente particionada no puede garantizar entrega; conservar/expirar no equivale a rescatar físicamente.

## 7. Estadística y evidencia

Emparejar por semilla, topología, traza de alertas y perturbaciones exógenas. Las colisiones y tiempos que dependen de cada política deben surgir de su ejecución; no forzar artificialmente el mismo resultado por enlace. Calcular diferencia de $P_{\rm oportuno}$ por réplica y un IC95 % de la diferencia mediante bootstrap pareado por réplicas (semilla fijada); no tratar todas las alertas correlacionadas como independientes. Wilson puede usarse para proporciones binomiales cuando los supuestos se cumplen; si no, informar incertidumbre por réplica/clúster. Mostrar todos los estratos, semillas, fallos, resultados desfavorables y sensibilidad. Corregir o declarar multiplicidad si se hacen múltiples contrastes inferenciales. Si el criterio no se cumple, reportar `NO RESPALDADO` o `INCONCLUSO`, no cambiar retroactivamente el protocolo. Conservar el modelo P0 como línea base histórica y no comparar porcentajes de escenarios distintos como si fueran experimentos emparejados.

Entregables mínimos de cada corrida M01:

- `config.json`, código/commit y hashes, versión Python/SO, semillas y trazas de condiciones exógenas.
- `topology.csv`, `link_events.csv`, `discovery_events.csv`, `route_changes.csv`, `messages.csv`, `alerts.csv` (una fila por SOS, incluye fallos), `gateway_events.csv`, `metrics_by_run.csv`, `comparison.csv`, `summary.json`, `SHA256SUMS.json`.
- Gráficas de entrega oportuna por estrategia, tiempo de convergencia, distribución de saltos, tráfico de control, costo energético y salida terrestre/satelital. Etiqueta MOD en todas; PROP para esquemas. Tokens: navy #102A43, crimson #9B1C31, slate #526D82, fondo blanco.
- Logs, códigos de salida, pruebas de regresión y control negativo. Directorios de corrida nuevos con no sobrescritura. No guardar claves o datos reales.

## 8. Pruebas mínimas de software

- El nodo desconocido se incorpora por mensajes; el estado inicial no contiene la lista global de vecinos.
- Un enlace unidireccional no se acepta como confiable sin comprobar ambos sentidos.
- Un gateway no disponible caduca; un anuncio antiguo no resucita una ruta inválida.
- Fallo de relé detectado por timeout/ACK perdido, no mediante acceso al evento interno del simulador.
- Prevención de bucles, TTL, deduplicación, control de reintentos y capacidad de cola.
- ACK local no cambia el estado a entregado; ACK final válido sí; un ACK de otra secuencia no.
- Pérdida de ACK final: el servidor conserva un solo registro aun si hay reintento.
- Ausencia de salida: almacenamiento y expiración correctos; sin éxito inventado.
- Recuperación de salida antes de caducidad: reenvío con identidad intacta.
- Interferencias y control contabilizados; reproducibilidad por semilla y verificación de hashes.
- Validación de parámetros y de ruta de salida segura; no modificar `evidence/`.

## 9. Transición a hardware (PEND)

Primero conciliar 21/29/33 B y ACK 10/12, especificar campos de control y presupuesto criptográfico. Compilar TX/RX, no confundir banco compile-only con funcionamiento. Implementar en radio de laboratorio solo después de revisar normativa aplicable y plan de seguridad. Validar en banco autorizado y aislado, luego evaluar enlaces físicos reales con instrumental y medir RSSI, SNR, PDR, RTT, tiempos de descubrimiento y energía. Utilizar datos medidos para calibrar el modelo antes de inferir cobertura. Probar salida satelital separadamente con terminal y receptor autorizado; el SX1262 no actúa como un módem satelital por sí solo. No integrar infraestructuras de tráfico, bancos ni servicios de emergencia sin acuerdos y segregación técnica.

## 10. Instrucción de implementación para Copilot

> Implementa M01 como módulo nuevo según este documento, sin modificar E01–E06, G04–G06, RF-MH, P0 ni evidencias. Antes de escribir código, coteja las interfaces de `lab_sentinel/radio.py` y el protocolo existente. Crea el simulador de eventos discretos y el motor distribuido con separación estricta entre estado de entorno y estado del nodo. Implementa B0/B1/B2/M01 y gateway terrestre/satelital mock; incluye anuncios, fallos, colas, tiempo en aire, contención, duplicados y ACK de aplicación. Congela parámetros y semillas de evaluación tras acordar los criterios, luego ejecuta todas las condiciones y pruebas, con resultados nuevos y SHA-256. No declares aprobación hasta verificar criterios; no emitas RF, no explores infraestructura real, no contactes servicios externos y no instales dependencias globales. Entrega código, logs, comparación estadística y casos negativos. No modifiques el whitepaper auditado; crea anexo M01 después de la evaluación. No hagas commit o push hasta revisar cambios y privacidad.

## Referencias

- [IETF RFC 6550 — RPL (2012)](https://www.rfc-editor.org/rfc/rfc6550): selección de padres y rango hacia raíz de red de bajo consumo.
- [IETF RFC 6551 — Métricas de enrutamiento LLN (2012)](https://www.rfc-editor.org/rfc/rfc6551): ETX, calidad y costo.
- [IETF RFC 8966 — Babel (2021)](https://www.rfc-editor.org/rfc/rfc8966): factibilidad, métricas y reducción de bucles.
- [IETF RFC 6206 — Trickle (2011)](https://www.rfc-editor.org/rfc/rfc6206): control adaptativo de anuncios.
- [IETF RFC 9171 — Bundle Protocol v7 (2022)](https://www.rfc-editor.org/rfc/rfc9171): arquitectura tolerante a desconexiones, almacenamiento y reenvío.
- [LoRa Alliance — LoRaWAN](https://lora-alliance.org/about-lorawan-old/): distinción entre red en estrella y malla multisalto.
- [Meshtastic — Mesh Broadcast Algorithm](https://meshtastic.org/docs/overview/mesh-algo/): flooding gestionado, límite de saltos y siguiente salto.
- [Iridium — SBD, ejemplo de transporte satelital](https://investor.iridium.com/09-08-2014-iridium-sbd-transceivers-are-priced-right-for-next-generation-m2m-solutions): ejemplo tecnológico, no selección de proveedor, disponibilidad local o contratación acreditada.

Fuentes internas: `sentinel_cierre/mesh.py`, `lab_sentinel/radio_config.json`, `evidence/p0/reproduced/20261205T091010384030Z_fbb36c36/mesh_metrics.csv`, whitepaper final 2026 (§3.8/P0, §4.9, §4.12). El plan M01 es una propuesta posterior, no una especificación recuperada de las fuentes originales.
