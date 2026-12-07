# SENTINEL | Laboratorio de radio y hardware virtual

## Alcance y procedencia
RF-MH y HW-VIRTUAL son nuevos modelos exploratorios, no sustitutos de E05/E06, ni una especificacion original recuperada. Sin comunicaciones de radio, placa, dispositivos, datos personales ni integracion institucional. No se ha ejecutado firmware Arduino real. La maquina virtual es un modelo de estados logicos, no una emulacion de instrucciones ESP32, del SX1262 ni del circuito.

## Radio y saltos
La configuracion inicial toma 915 MHz, SF7, 125 kHz, CR 4/5, 21 B y 20 dBm de los prototipos descritos en la conversacion. Ganancias, perdidas, figura de ruido, umbral SNR, exponentes de propagacion, variacion, ACK, tiempos, plazo y reintentos son **supuestos editables**, no valores calibrados. ACK de 10 B se usa solo como supuesto para calcular tiempo en aire, no resuelve la discrepancia 10/12 del firmware. El modelo utiliza igual potencia y sensibilidad en cada sentido y salto.

- FSPL(dB) = 32.44 + 20 log10(f_MHz) + 20 log10(d_km).
- PL(d) = FSPL(1 m) + 10 n log10(d/1 m). n=2 LOS y 3.4 NLOS, hipoteticos.
- Potencia recibida = potencia TX + ganancias TX/RX - perdidas - PL + sombra + variacion rapida.
- Sensibilidad estimada = -174 + 10 log10(BW_Hz) + NF + SNR_min (ruido termico aproximado a 290 K).
- Ts = 2^SF / BW. Tiempo en aire LoRa = (preambulo + 4.25 + Npayload) Ts, con cabecera explicita, CRC y ajuste DE segun duracion de simbolo. Formula de dimensionamiento, no medicion.
- Cada salto se confirma con ACK; maximo 3 intentos. La perdida de ACK puede dejar un paquete recibido pero no confirmado. Reintentar puede generar duplicados; se cuentan y no se vuelven a contar como entregas unicas. PDR confirmado = confirmados / intentos originales. La recepcion final se contabiliza por separado.
- 30 escenarios: 5 distancias x 3 cantidades de saltos x 2 condiciones, 500 pruebas por escenario. Saltos iguales en linea idealizada, no geografia real. Una sombra gaussiana independiente por salto y paquete se mantiene en sus reintentos; variacion rapida independiente. No representa sombra espacial persistente, interferencia, colisiones, duty cycle, obstaculos reales, errores de sincronizacion, mesh dinamico, colas ni antenas corporales.
- Latencia p50/p95 solo en entregas confirmadas, sin ocultar el denominador: PDR y entregas confirmadas <= plazo se calculan sobre todas las pruebas. Si no hay entregas, latencia ausente. Wilson 95% por escenario para variabilidad Monte Carlo, no incertidumbre de cobertura fisica.
- El tiempo de fallo espera el timeout desde el fin de la trama de datos; el timeout incluye el tiempo hipotetico de ACK. El modelo usa saltos serializados sin pipeline, y no ejecuta un protocolo de extremo a extremo real.

## Hardware virtual
Seis casos: nominal, reintento, ACK invalido, perdida de enlace, bateria insuficiente y fallo de radio. Una maquina de estados realiza transiciones deterministas; no se afirma que el firmware existente implemente estas transiciones. Un banco posterior puede adaptar el firmware a una interfaz de radio simulada y compilar contra una placa real; no hacerlo automaticamente.

## Reproducibilidad
Desde la raiz: `python -m unittest lab_sentinel.test_models -v`, `python -m lab_sentinel.run`, `python -m lab_sentinel.jury --full` (solo en repo integrado y revisado). No requiere dependencias pip para este complemento. El resultado se guarda en una carpeta nueva dentro de runs/ y tiene manifiesto SHA-256. La suite integrada llama los ejecutores E/G existentes y el benchmark HTTP localhost; no modifica evidencia historica intencionadamente, pero debe probarse en copia aislada. Los resultados de muestra se produjeron en Linux/Python 3.13.5. Las plantillas GitHub son propuestas no ejecutadas; el exportador de jurado debe validarse con la copia real.

## Referencias tecnicas y herramientas
- Semtech, LoRa Modem Design Guide / SX126x datasheet: revisar formula de tiempo en aire y parametros de modem contra la version del hardware elegida.
- Espressif QEMU: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-guides/tools/qemu.html
- ns-3 LoRaWAN module: https://github.com/signetlabdei/lorawan (requiere adaptacion del mesh propietario).
- Wokwi hardware: https://docs.wokwi.com/getting-started/supported-hardware (no se presupone SX1262).
