# SENTINEL | G04, G05 y G06

**Versión:** 1.0.0-proposed. **Procedencia:** SIMULACION_EXPLORATORIA_NO_RF_NO_HARDWARE.

Estas tres propuestas se definen ahora para extender la investigación. La búsqueda textual en los PDF previos no recuperó especificaciones G04–G06; por tanto, ninguna cifra de configuración de estos modelos se presenta como parámetro histórico aprobado. Los modelos no reemplazan E01–E04-S ni los protocolos físicos E05/E06. No se usa hardware, servicios externos, datos personales ni radiofrecuencia. Los parámetros no son recomendaciones de operación de un sistema de emergencias real.

## G04. Escalabilidad, congestión y resiliencia mesh

**Pregunta:** ¿Cómo interactúan la carga ofrecida, la capacidad de una cola y la disponibilidad de una ruta en un canal compartido abstracto?

**Hipótesis exploratoria:** la conmutación a una ruta alternativa conserva más entregas cuando falla la ruta primaria; a altas cargas, el PDR eventual no garantiza que las alertas lleguen antes de un plazo.

### Diseño y configuración

| Variable | Valor inicial | Procedencia |
|---|---|---|
| Topología simbólica | A>B>C y A>D>C | Rutas reportadas en E04; no red RF real |
| Semilla base | 4042026 | Nueva decisión reproducible |
| Réplicas independientes por tasa | 8 | Supuesto exploratorio |
| Ventana de llegadas | 120 s | Supuesto |
| Tasa de llegadas Poisson | 1, 4, 8, 12 alertas/s | Escenarios de estrés, no tráfico observado |
| Fallo persistente de ruta primaria | t = 60 s | Supuesto; detección ideal al inicio de cada intento |
| Tiempo de servicio por salto | 0.06 s | Supuesto, no tiempo en aire LoRa |
| Espera por ACK fallido | 0.10 s | Supuesto |
| Probabilidad por salto | primaria 0.98; alternativa 0.95 | Supuestos independientes entre saltos e intentos |
| Intentos máximos | 3 | Supuesto |
| Capacidad FIFO | 64 paquetes incluyendo el que está en servicio | Supuesto |
| Plazo ilustrativo | 1 s | No es un SLA clínico ni institucional |

Se usa un recurso único serializado, FIFO y no expropiativo, que incluye los reintentos de cada paquete. Las llegadas son un proceso de Poisson (no se modelan ráfagas correlacionadas). Cada intento emplea dos saltos y, si falla, suma una espera de ACK. El estado de la ruta se consulta al inicio de cada intento; no se simula fallo en mitad de un salto. La conmutación ideal conoce el fallo sin retraso; no implementa un protocolo de descubrimiento de rutas real. Se mantienen las llegadas previas al horizonte y se deja drenar la cola; el plazo mide desde la llegada original. Se evalúan dos políticas sobre las mismas llegadas y los mismos números aleatorios: ruta primaria fija y conmutación ideal. El número real de llegadas por réplica es aleatorio.

Ecuaciones: delta_t = -ln(U)/lambda; tiempo inicial de servicio = max(t_llegada, fin_anterior); PDR = 100 * entregados/ofrecidos; entregas en plazo = 100 * entregados_con_latencia<=plazo/ofrecidos. p95 se calcula por interpolación lineal sobre latencias de entregados, no sobre pérdidas. La identidad ofrecidos = entregados + descartes de cola + intentos agotados debe cumplirse.

**Indicadores:** PDR eventual, entregas en plazo, PDR posterior al fallo (clasificado por instante de llegada), p95 de entregados, descartes, intentos y ocupación máxima previa a llegada.

**Límites:** no es una simulación PHY/MAC LoRa, no calcula interferencia, captura, RSSI, SNR, duty cycle regulatorio, consumo real, movilidad, tráfico correlacionado ni descubrimiento de rutas. La capacidad, el plazo y las probabilidades son supuestos; se requiere calibración y contraste independiente. Los resultados son agrupaciones de réplicas y no intervalos inferenciales sobre el sistema físico.

## G05. Consumo y autonomía estimada

**Pregunta:** ¿Qué efecto tienen la capacidad nominal, la corriente de reposo y la actividad sobre un presupuesto de carga de 72 h?

**Hipótesis exploratoria:** reducir la corriente de base mejora el presupuesto de carga; un perfil con consumo elevado puede necesitar mayor capacidad nominal para completar el horizonte bajo estos supuestos.

| Variable | Valor inicial | Procedencia |
|---|---|---|
| Semilla base | 4052026 | Nueva decisión |
| Réplicas por escenario | 200 | Supuesto |
| Horizonte | 72 h | Objetivo de evaluación, no autonomía validada |
| Capacidades nominales | 200, 300, 500 mAh | Candidatas hipotéticas |
| Perfiles de base | 0.8 mA y 3.5 mA | Supuestos de consumo total |
| Fracción de capacidad utilizable | uniforme 0.75–0.95 | Incertidumbre hipotética |
| Factor de corriente de base | uniforme 0.9–1.1 | Incertidumbre hipotética |
| Frecuencia de eventos Poisson | 5, 30, 120 por día | Escenarios, no incidencia real |
| Procesamiento | 35 mA, 0.15 s/evento | Supuesto de corriente total |
| TX | 100 mA, 0.10 s/intento | Supuesto, no corriente medida |
| RX | 15 mA, 0.30 s/intento | Supuesto, no corriente medida |
| Probabilidad de éxito por intento | 0.85 | Supuesto |
| Máximo de intentos | 3 | Supuesto |

Se generan actividades y reintentos para 72 h. Se reutiliza la misma carga de trabajo y las mismas muestras de incertidumbre para los diferentes perfiles y capacidades de cada tasa. La carga utilizada es Q_mAh = sum(I_mA * t_s / 3600), incluyendo el tiempo restante en corriente de base. Se presupone que estados activos no se solapan, y se rechazan configuraciones cuyo tiempo activo total supera el horizonte. Capacidad utilizable = capacidad nominal * fracción utilizable. La fracción de réplicas con Q <= capacidad utilizable mide suficiencia de presupuesto, no supervivencia física. Autonomía extrapolada = horizonte_h * capacidad utilizable / Q; supone que el consumo medio permanece constante fuera del horizonte. No se simula agotamiento secuencial ni se dejan de generar eventos cuando se agota el presupuesto. Las estadísticas de éxito de eventos son condicionales al modelo de reintentos y no son disponibilidad real del dispositivo.

**Indicadores:** carga media, fracción de presupuesto suficiente, percentiles empíricos 5/50/95 de autonomía extrapolada y tasa de éxito de los intentos agrupados por evento.

**Límites:** no considera curvas de descarga, tensión de corte, temperatura, envejecimiento, reguladores, pantalla, sensores, cargador, batería real, ni requisitos de tamaño. No acredita 72 h de autonomía. Los valores iniciales no provienen de una ficha técnica medida. Se debe sustituir la configuración por datos de laboratorio verificados antes de dimensionar el producto.

## G06. Eficacia de la cadena inteligente de alertamiento

**Pregunta:** ¿Cómo cambia el desempeño extremo a extremo al variar el umbral de un detector hipotético y la calidad del transporte?

**Hipótesis exploratoria:** aumentar el umbral reduce falsos positivos, pero puede reducir la detección de casos positivos; una red degradada reduce la fracción de casos positivos entregados a tiempo.

| Variable | Valor inicial | Procedencia |
|---|---|---|
| Semilla base | 4062026 | Nueva decisión |
| Réplicas y ventanas | 8 x 5,000 = 40,000 | Supuesto |
| Prevalencia de clase positiva | 0.02 | Supuesto sintético, no tasa de violencia |
| Puntaje positivo | Beta(5,2) | Distribución inventada para explorar umbrales |
| Puntaje negativo | Beta(2,5) | Distribución inventada para explorar umbrales |
| Umbrales | 0.3 a 0.8 en pasos de 0.1 | Barrido exploratorio |
| Procesamiento | 0.15 s | Supuesto |
| Transporte nominal | p=0.97; mediana 0.2 s; sigma log=0.7 | Supuesto; 0.97 coincide numéricamente con el PDR simulado E04, pero no se calibra con él |
| Transporte degradado | p=0.75; mediana 0.8 s; sigma log=0.7 | Supuesto |
| Plazo | 1 s | Ilustrativo, no SLA real |

Se generan clases Bernoulli, puntajes Beta y variables de transporte independientes. Se usan las mismas ventanas y números aleatorios en todos los umbrales y escenarios. La predicción es score >= threshold. Si la predicción es positiva, se entrega cuando U < p_transporte. La latencia condicional es t_procesamiento + mediana * exp(sigma * Z), Z normal estándar. Se aplica el plazo al extremo a extremo, sin cola explícita ni intervención humana. Recall = TP/(TP+FN); precisión = TP/(TP+FP); FPR = FP/(FP+TN); recall en plazo extremo a extremo = verdaderos positivos entregados a tiempo/(TP+FN). Se calcula además falsas entregas por mil ventanas negativas. Si el denominador es cero, la métrica queda nula.

**Indicadores:** matriz de confusión, precisión, recall, FPR, alertas verdaderas y falsas entregadas, recall en plazo, p95 de latencia de verdaderas entregadas y causas de fallo: umbral, pérdida de transporte y demora.

**Límites:** no es un clasificador entrenado, no procesa audio, imágenes, biometría ni datos de personas; no valida el detector E06. Las distribuciones y la prevalencia no son estimaciones del territorio. No se define un umbral óptimo para producción, pues faltan un conjunto de validación real y criterios éticos/de seguridad. Una falsa alarma por ventana no equivale a falsas alarmas por día ni por persona.

## Verificación, repetibilidad y aceptación

- Las pruebas de software verifican determinismo para semillas iguales, identidades de conteo, suma de carga por estado, respuesta a casos límite, aislamiento de resultados y detección de archivos alterados. No validan desempeño de campo.
- Cada ejecución almacena la configuración exacta, hash del código fuente, metadatos, resultados y gráficos. El manifiesto final incluye todos los archivos del run excepto el propio manifiesto. `--verify` compara conjunto de rutas, tamaño y SHA-256, no autenticidad criptográfica frente a modificación simultánea del manifiesto.
- Las semillas de cada tasa son base + índice*10000 + réplica en G04/G05; en G06 son base + réplica. La reproducción exacta se comprueba con la misma versión de Python, código y configuración; bibliotecas aleatorias pueden cambiar entre versiones.
- Cada escenario se evalúa sin criterios de éxito de producto inventados. Los modelos se consideran ejecutados correctamente si los resultados se generan, las identidades pasan y los manifiestos verifican. Los criterios científicos/operativos y la validación física requieren aprobación y datos independientes.
- Las gráficas SVG se generan sin dependencias de terceros. Para análisis posterior pueden emplearse Jupyter, SimPy (colas), ns-3/LoRaWAN o OMNeT++/FLoRa, adaptando cuidadosamente el protocolo mesh; no se afirma equivalencia automática.

## Referencias de herramientas (documentación oficial)

- SimPy: https://simpy.readthedocs.io/en/latest/
- ns-3 LoRaWAN module: https://github.com/signetlabdei/lorawan
- FLoRa: https://omnetpp.org/download-items/FLoRA.html
- Jupyter for VS Code: https://marketplace.visualstudio.com/items?itemName=ms-toolsai.jupyter
- PlatformIO: https://marketplace.visualstudio.com/items?itemName=platformio.platformio-ide

Los enlaces son referencias de software, no fuentes para los valores exploratorios de las configuraciones.
