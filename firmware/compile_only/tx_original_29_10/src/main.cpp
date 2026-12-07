#include <Arduino.h>
#include <RadioLib.h>

// Original 29-byte data format: 21-byte payload + 8 bytes of SHA-256 prefix.
// ACK format documented by the original imported sources: 10 bytes.
// COMPILE-ONLY: no setup radio, transmit, receive, upload or serial trigger.

namespace sentinel_original {
constexpr size_t PAYLOAD_SIZE = 21;
constexpr size_t HASH_SIZE = 8;
constexpr size_t PACKET_SIZE = PAYLOAD_SIZE + HASH_SIZE;
constexpr size_t ACK_SIZE = 10;
static_assert(PACKET_SIZE == 29);
static_assert(ACK_SIZE == 10);

uint32_t crc32_reference(const uint8_t* p, size_t n) {
  uint32_t c = 0xffffffffu;
  for (size_t i = 0; i < n; ++i) {
    c ^= p[i];
    for (int b = 0; b < 8; ++b) c = (c & 1) ? (c >> 1) ^ 0xedb88320u : c >> 1;
  }
  return c ^ 0xffffffffu;
}

bool build_packet(uint8_t* packet, size_t seq) {
  if (seq == 0) return false;
  packet[0] = 0x53;
  packet[1] = 0x01;
  packet[2] = uint8_t((seq >> 8) & 0xff);
  packet[3] = uint8_t(seq & 0xff);
  packet[4] = 0xaa;
  return true;
}
}

void setup() {
  Serial.begin(115200);
#if defined(SENTINEL_COMPILE_ONLY)
  Serial.println("ORIGINAL_TX_29_10_COMPILE_ONLY_NO_RF");
#else
#error "This project must compile only with SENTINEL_COMPILE_ONLY"
#endif
}
void loop() { delay(1000); }
