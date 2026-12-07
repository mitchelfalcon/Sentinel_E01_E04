# SENTINEL E05 — validación física pendiente

Tipo: `pending_physical`.

Estado: no ejecutado; requiere autorización y equipo físico real.

## Objetivo

Validar PDR, latencia, RSSI y SNR de enlaces 915 MHz en configuraciones LOS/NLOS y sitios autorizados de La Paz, sin declarar resultados previos.

## Metodología documentada

- Plataforma candidata: Heltec Wireless Stick Lite V3, ESP32-S3FN8 + SX1262, sujeto a revisión de placa y pinout.
- Radio: 915 MHz, BW 125 kHz, SF7, CR 4/5 y SyncWord `0x12`; potencia máxima configurada en prototipo: 20 dBm.
- Mínimo propuesto: 150 intentos por configuración/condición; una fila por intento aunque falle.
- ACK final único; registrar reintentos y duplicados.
- PDR, latencia, RSSI/SNR, corriente, voltaje y geometría deben registrarse sin mezclar enlaces.

## Firmware fuente

Los dos prototipos originales se conservan sin copiar ni modificar:

- [Prototipo RX](../../../src/imported/gemini-code-1796358856529.cpp)
- [Prototipo TX](../../../src/imported/gemini-code-1796358859843.cpp)

El RX usa un ACK de 10 bytes y el TX espera ese mismo tamaño. La documentación existente usa comentarios que alternan entre 10 y 12 bytes; 12 bytes debe corregirse documentalmente antes de implementar hardware.

## Compatibilidad con UART

`sentinel/uart_mesh.py` define una carga útil UART de 21 bytes, encabezado `S4`, campos de tipo/origen/receptor/hop/TTL y CRC32. Los prototipos C++ usan 21 bytes de payload y 8 bytes de hash, más un ACK local de 10 bytes. No son compatibles automáticamente con `uart_mesh.py` sin una especificación de serialización compartida.

## Resultado esperado

Ninguno hasta completar el banco físico. Criterios documentados:

- PDR = entregas únicas / intentos.
- IC95 Wilson inferior ≥95 % con n≥150.
- p95 <2500 ms en entregas exitosas.
- Registro de errores, suspensiones, interferencia y condiciones ambientales.

## Limitaciones

No se ejecutó compilación, transmisión RF, recepción, enlace real, ni validación institucional. El archivo C++ puede contener diferencias de pinout, biblioteca o tamaño de ACK según la placa real.
