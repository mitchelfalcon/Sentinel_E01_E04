#include <RadioLib.h>
#include "mbedtls/md.h"

// Ajusta los pines SPI según tu placa (ejemplo Heltec V3 / SX1262)
SX1262 radio = new Module(8, 14, 12, 13);

void calcularSHA256_8B(const uint8_t* data, size_t len, uint8_t* out8) {
  uint8_t fullHash[32];
  mbedtls_md_context_t ctx;
  mbedtls_md_init(&ctx);
  mbedtls_md_setup(&ctx, mbedtls_md_info_from_type(MBEDTLS_MD_SHA256), 0);
  mbedtls_md_starts(&ctx);
  mbedtls_md_update(&ctx, data, len);
  mbedtls_md_finish(&ctx, fullHash);
  mbedtls_md_free(&ctx);
  memcpy(out8, fullHash, 8); // Primeros 8 bytes (64 bits)
}

void setup() {
  Serial.begin(115200);
  // 915.0 MHz, BW 125 kHz, SF7, CR 4/5, SyncWord 0x12, 20 dBm
  int state = radio.begin(915.0, 125.0, 7, 5, 0x12, 20);
  if (state != RADIOLIB_ERR_NONE) {
    Serial.print("Error init radio: "); Serial.println(state);
    while (true);
  }
}

void loop() {
  uint8_t rxBuf[29];
  int state = radio.receive(rxBuf, 29);

  if (state == RADIOLIB_ERR_NONE) {
    float rssi_rx = radio.getRSSI();
    float snr_rx = radio.getSNR();

    // Verificar los 8 bytes de SHA-256 sobre los 21 bytes de payload
    uint8_t expectedHash[8];
    calcularSHA256_8B(rxBuf, 21, expectedHash);
    bool hashOk = (memcmp(rxBuf + 21, expectedHash, 8) == 0);

    // Extraer seq_id (bytes 2 y 3)
    uint16_t seq_id = (rxBuf[2] << 8) | rxBuf[3];

    // Construir trama ACK (12 bytes): 'A','C','K', seq_id(2B), hashOk(1B), rssi*10(2B), snr*10(2B), crc(2B)
    uint8_t ackBuf[10];
    ackBuf[0] = 'A'; ackBuf[1] = 'C'; ackBuf[2] = 'K';
    ackBuf[3] = (seq_id >> 8) & 0xFF;
    ackBuf[4] = seq_id & 0xFF;
    ackBuf[5] = hashOk ? 1 : 0;
    int16_t rssi_int = (int16_t)(rssi_rx * 10);
    int16_t snr_int = (int16_t)(snr_rx * 10);
    ackBuf[6] = (rssi_int >> 8) & 0xFF;
    ackBuf[7] = rssi_int & 0xFF;
    ackBuf[8] = (snr_int >> 8) & 0xFF;
    ackBuf[9] = snr_int & 0xFF;

    delay(5); // Pequeño margen de conmutación RX->TX
    radio.transmit(ackBuf, 10);
  }
}
