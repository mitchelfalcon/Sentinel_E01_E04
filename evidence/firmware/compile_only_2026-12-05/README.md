# Firmware de cierre: bancos COMPILE_ONLY

Corte: 05-12-2026. TX: compilacion ESP32-S3 DevKitC-1 completada; RX: incompleta. Los bancos incluyen RadioLib, pero no inicializan ni operan SX1262. No se valida firmware RF, placa fisica, ni compatibilidad de protocolo.

Fuentes: `firmware/compile_only/tx_original_29_10/` y `firmware/compile_only/rx_original_29_10/`. El candidato 21/12 se conserva en `firmware/p0_candidate/`. Los logs, ELF, BIN y mapa originales se conservan localmente para revision, no se publican automaticamente.

SHA-256 del ZIP fuente: `445930479b0ade2cdca28ef2dc8e74ed5464eb9baf02b8642cba56b508adbca6`.

SHA-256 de los binarios TX archivados:

- `firmware.bin`: `0244ad8cf9dbc75a8c8cf24dd6d58a98f978a6da13503cac7ddf6e45627047ce`
- `firmware.elf`: `ad95631fd3b0ccf86484cf6f624f958b7d2282143fa0569578f9e27e6e03e6be`
- `firmware.map`: `724a25aae75f3818cb60309ff74644ec2e639fa85644d2e8d71fd290d2a68f8d`

No cargar firmware ni irradiar RF. E05, E06, S-01, S11 y malla fisica: PEND.
