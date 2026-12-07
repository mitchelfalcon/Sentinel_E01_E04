#include <Arduino.h>
#include <RadioLib.h>

// Original 29-byte RX / 10-byte ACK format.
// COMPILE-ONLY: no radio initialization, receive loop or transmission.

namespace sentinel_original {
constexpr size_t PACKET_SIZE = 29;
constexpr size_t ACK_SIZE = 10;
static_assert(PACKET_SIZE == 29);
static_assert(ACK_SIZE == 10);

bool validate_ack_candidate(const uint8_t* ack, size_t n, uint16_t seq) {
  if (n != ACK_SIZE) return false;
  if (ack[0] != 'A' || ack[1] != 'C' || ack[2] != 'K') return false;
  uint16_t ack_seq = (uint16_t(ack[3]) << 8) | ack[4];
  return ack_seq == seq;
}
}

void setup() {
  Serial.begin(115200);
#if defined(SENTINEL_COMPILE_ONLY)
  Serial.println("ORIGINAL_RX_29_10_COMPILE_ONLY_NO_RF");
#else
#error "This project must compile only with SENTINEL_COMPILE_ONLY"
#endif
}
void loop() { delay(1000); }
