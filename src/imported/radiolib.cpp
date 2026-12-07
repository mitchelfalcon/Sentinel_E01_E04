#include <RadioLib.h>
#include "mbedtls/md.h"

SX1262 radio = new Module(8, 14, 12, 13);

const uint16_t TOTAL_PAQUETES = 150;
const uint32_t INTERVALO_MS = 2000;
const uint32_t TIMEOUT_ACK_MS = 1000;

void calcularSHA256(const uint8_t* data, size_t len, uint8_t* fullHash32) {
  mbedtls_md_context_t ctx;
  mbedtls_md_init(&ctx);
  mbedtls_md_setup(&ctx, mbedtls_md_info_from_type(MBEDTLS_MD_SHA256), 0);
  mbedtls_md_starts(&ctx);
  mbedtls_md_update(&ctx, data, len);
  mbedtls_md_finish(&ctx, fullHash32);
  mbedtls_md_free(&ctx);
}

void setup() {
  Serial.begin(115200);
  delay(2000);
  int state = radio.begin(915.0, 125.0, 7, 5, 0x12, 20);
  if (state != RADIOLIB_ERR_NONE) {
    Serial.println("ERR_RADIO");
    while (true);
  }
  Serial.println("READY_TX");
}

void loop() {
  // Espera comando "START" desde el script de Python en Kali Linux
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd == "START") {
      ejecutarCorrida();
      Serial.println("END_RUN");
    }
  }
}

void ejecutarCorrida() {
  for (uint16_t seq = 1; seq <= TOTAL_PAQUETES; seq++) {
    uint8_t packet[29];
    memset(packet, 0, 29);

    // 21 bytes de payload SOS sintético
    packet[0] = 0x53; // 'S' (SENTINEL)
    packet[1] = 0x01; // Nodo ID 01
    packet[2] = (seq >> 8) & 0xFF;
    packet[3] = seq & 0xFF;
    packet[4] = 0xAA; // Bandera alerta sintética de prueba (no emergencia real)

    uint8_t fullHash[32];
    calcularSHA256(packet, 21, fullHash);
    memcpy(packet + 21, fullHash, 8); // Adjunta 8 bytes al paquete RF

    // Convertir hash completo a hexadecimal para trazabilidad en CSV
    char hexHash[65];
    for (int i = 0; i < 32; i++) sprintf(hexHash + (i * 2), "%02x", fullHash[i]);

    uint32_t t_tx_us = micros();
    radio.transmit(packet, 29);

    // Escuchar ACK con timeout
    uint8_t ackBuf[10];
    bool ackOk = false;
    uint32_t t_rx_us = 0;
    float rssi_rx = 0, snr_rx = 0, rssi_ack = 0, snr_ack = 0;
    uint8_t hash_valido = 0;

    uint32_t inicioEspera = millis();
    while (millis() - inicioEspera < TIMEOUT_ACK_MS) {
      int st = radio.receive(ackBuf, 10);
      if (st == RADIOLIB_ERR_NONE && ackBuf[0] == 'A' && ackBuf[1] == 'C' && ackBuf[2] == 'K') {
        uint16_t ack_seq = (ackBuf[3] << 8) | ackBuf[4];
        if (ack_seq == seq) {
          t_rx_us = micros();
          ackOk = true;
          hash_valido = ackBuf[5];
          rssi_rx = ((int16_t)((ackBuf[6] << 8) | ackBuf[7])) / 10.0;
          snr_rx  = ((int16_t)((ackBuf[8] << 8) | ackBuf[9])) / 10.0;
          rssi_ack = radio.getRSSI();
          snr_ack  = radio.getSNR();
          break;
        }
      }
    }

    float rtt_ms = ackOk ? ((t_rx_us - t_tx_us) / 1000.0) : 0.0;

    // Emitir fila estructurada por Serial:
    // DATA,seq,tx_us,rx_us,rtt_ms,ack,rssi_rx,snr_rx,rssi_ack,hash_valido,sha256_full
    Serial.printf("DATA,%u,%lu,%lu,%.3f,%d,%.1f,%.1f,%.1f,%u,%s\n",
                  seq, t_tx_us, t_rx_us, rtt_ms, ackOk ? 1 : 0,
                  rssi_rx, snr_rx, rssi_ack, hash_valido, hexHash);

    delay(INTERVALO_MS);
  }
}
