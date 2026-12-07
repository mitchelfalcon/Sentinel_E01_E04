// Compile-only codec smoke test. No SPI, radio driver, transmit, receive or network calls.
#include <Arduino.h>
#include "../../selftest.hpp"
void setup(){Serial.begin(115200);Serial.println(sentinel_prop::selftest()?"CODEC_OK_NO_RF":"CODEC_FAIL_NO_RF");}
void loop(){delay(1000);}
