# Protocolo P0 - de la evidencia computacional al banco fisico

## 1. Matriz de identificacion de protocolo (PEND)
Auditar localmente `sentinel/uart_mesh.py`, `tests/test_uart_mesh.py`, `sentinel/mesh_sim.py`, los dos C++ `src/imported/gemini-code-*.cpp` y `lab_sentinel/radio_config.json`. El expediente compartido contiene configuraciones y resultados, pero no los contenidos completos de esos C++ ni de uart_mesh.py. La herramienta `sentinel_cierre.audit` enumera archivos, hashes y lineas de interes sin editarlos. Copilot debe cotejar declaracion, bytes realmente escritos/leidos, endianess, alineacion, longitud de hash, campos RSSI/SNR y tipos exactos. Distinguir CRC fisico LoRa, CRC8/CRC32 del protocolo, hash parcial y autenticacion. Nunca aceptar un comentario como especificacion sin verificar la implementacion.

## 2. Candidato PROP v0x31 (no compatible por defecto)
Se eligio un formato nuevo y compacto para probar serializacion, no para decidir por decreto el protocolo historico.

| Campo SOS | Bytes | Offset | Significado |
|---|---:|---:|---|
| Version | 1 | 0 | 0x31 experimental |
| Tipo | 1 | 1 | 1 = SOS |
| Origen | 2 | 2 | Identificador sintetico |
| Secuencia | 4 | 4 | Correlacion con ACK |
| Destino | 2 | 8 | Identificador sintetico |
| TTL | 1 | 10 | Limite de saltos |
| Flags | 1 | 11 | Reservado |
| Payload opaco | 5 | 12 | Sintetico; sin datos personales |
| CRC32 | 4 | 17 | IEEE CRC32 de bytes 0..16 |

ACK candidato: version 1 B, tipo 1 B (2), origen 2 B, secuencia 4 B, CRC32 4 B (12 B totales). Orden de bytes big endian. CRC32 detecta errores; no autentica emisores, no evita replay ni prueba identidad. No incorpora el RSSI/SNR ni el hash parcial reportados del prototipo historico; estos campos se tendrian que conciliar o redisenar explicitamente. En el candidato RSSI/SNR serian metadatos locales. La correlacion no autentica el transmisor ni reemplaza controles de sesion/nonce. Se requiere una especificacion aprobada de autenticacion y deduplicacion antes de un piloto.

Python y C++ se probaron con los mismos vectores. El ACK de 10 bytes se compara solamente por longitud en el modelo RF, no se ha implementado ni validado su formato historico. El modelo mesh no ejecuta el codec; son dos bancos complementarios.

## 3. Firmware (PEND de target)
Compilar el codec host. Luego auditar originales RX/TX y fijar el modelo exacto de placa, version, pinout SPI/NSS/DIO1/BUSY/RESET/TCXO, SDK Arduino o ESP-IDF, RadioLib y mbedTLS. Revisar API exacta de mbedTLS, retorno de cada inicializacion y liberacion de recursos. Crear proyectos TX/RX separados en copia externa y compilar (`pio run`), guardar log, toolchain, versiones, archivos ELF/bin y SHA-256. No usar `upload`, `flash`, monitor conectado a placa que transmita ni habilitar RF. El proyecto incluido usa target ESP32-S3 generico y prueba solo el codec sin radio; es una propuesta de compilacion separada, no un firmware TX/RX validado. La compilacion cruzada no requiere la placa; las pruebas electricas si.

## 4. E05 RF (PEND)
Antes de irradiar: revisar clasificacion y requisitos con laboratorio acreditado/autoridad competente. La DT IFT-008-2015 vigente lista los requisitos de modulacion digital en 4.3; 4.3.3 establece un minimo de 500 kHz medido a 6 dB. BW125 configurado no demuestra cumplimiento; 20 dBm configurados tampoco son PIRE medida. Evaluar modalidad, banda, densidad espectral, potencia conducida, antena, emisiones no esenciales y metodos de prueba. No hay dictamen ni autorizacion en este kit. No ensayar fuera de condiciones aprobadas. Empezar con banco controlado conducido/apantallado y personal competente; luego sitios P01-P06 solo si se aprueba plan. Registrar configuracion, revision, instrumentos y calibracion, reloj monotono de origen, ACK validado de destino, intentos unicos, RSSI/SNR disponibles, observaciones y motivos de parada. No confundir ACK local de un relé con ACK final de destino.

Criterio ilustrativo heredado: PDR >=95%, limite inferior Wilson bilateral 95% >=95%, p95 de RTT confirmado <2500 ms y n>=150 por estrato. Para n=150 se necesitan 148 o mas entregas. Informar tambien entregas oportunas sobre TODOS los intentos, no solo exitos. Controlar agrupamiento espacial/temporal, orden aleatorizado y repeticion por bloques; no tratar observaciones correlacionadas como independientes sin justificacion. No detener anticipadamente al observar un resultado favorable.

## 5. S-01 energia (PEND)
Medir en banco autorizado con fuente/carga/profilador adecuado, registro temporal y rango suficiente para picos. No descargar baterias fuera de limites del fabricante. Medir reposo, adquisicion, computo, TX/RX (solo si banco RF aprobado), espera y reintentos. Registrar temperatura, voltaje, corriente, capacidad efectiva, limite de descarga, carga de trabajo y eventos. `S01_energy.csv` admite muestras temporales; integracion trapezoidal de I y V*I. No infiere autonomia real de un fragmento ni sustituye ensayo completo. El modelo nuevo solo estima carga incremental de eventos de red con corrientes hipoteticas, sin reposo, descubrimiento ni costo del detector; no se divide directamente capacidad de bateria por esa carga para afirmar 72 h.

## 6. E06 detector (PEND)
Evaluar primero señales sinteticas y casos benignos. Preespecificar evento objetivo y referencia de etiqueta; no usar violencia real o inducir riesgo. Aprobacion etica, consentimiento, minimizacion y retirada. No capturar audio crudo ni biometria identificable fuera del plan. Separar grupos de desarrollo/validacion/prueba y congelar umbral antes de prueba. Reportar TP/FP/TN/FN, sensibilidad, especificidad, precision, F1, tasa de falsas alarmas por tiempo, oportunidad extremo a extremo y grupos/sesiones independientes. El analizador de plantilla no acredita aprobacion ni independencia; los grupos y sesiones deben evaluarse metodologicamente. No es diagnostico clinico ni confirma una agresion. G06 y el acoplamiento nuevo usan puntajes sinteticos Beta, no sensores ni un clasificador entrenado.

## 7. Puertas de cierre
- PROP / MOD cerrables ahora: codec candidato host, grafo, RF virtual, acoplamiento detector-transporte, estimacion incremental y analizadores de datos.
- PEND: confirmar protocolo historico y aprobar especificacion, compilar TX/RX objetivo, verificar conformidad RF, medir E05/S-01, validar E06 con etica, integrar laboratorio offline en Kali, verificar exportacion jurado y publicacion. No equivalen a certificacion.

Fuentes tecnicas: [DOF, IFT-008-2015, 19 octubre 2015](https://sidof.segob.gob.mx/notas/docFuente/5411997), [CRT, ficha vigente](https://www.ift.org.mx/industria/politica-regulatoria/disposiciones-tecnicas/detalle?dt=IFT-008-2015), [Espressif, Unit Testing ESP32-S3](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/unit-tests.html). Consultadas al corte del expediente. No constituyen dictamen.
