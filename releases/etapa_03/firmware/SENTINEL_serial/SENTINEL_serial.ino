#include <Arduino.h>
// Banco conceptual serial. NO radio, NO datos personales, NO SOS real.
uint8_t crc8(const uint8_t* p,size_t n){uint8_t c=0;for(size_t i=0;i<n;i++){c^=p[i];for(int b=0;b<8;b++)c=(c&0x80)?(uint8_t)((c<<1)^0x07):(uint8_t)(c<<1);}return c;}
void put32(uint8_t* p,uint32_t v){for(int i=0;i<4;i++)p[i]=(uint8_t)(v>>(24-8*i));}
void setup(){Serial.begin(115200);delay(1000);uint8_t f[21]={0};f[0]=1;f[1]=1;put32(f+2,7);put32(f+6,1);put32(f+10,0);f[14]=128;f[15]=90;f[16]=4;f[17]=0;f[18]=0;f[19]=1;f[20]=crc8(f,20);Serial.println("PROP: trama sintetica; sin radio");for(int i=0;i<21;i++)Serial.printf("%02X",f[i]);Serial.println();}
void loop(){delay(1000);}
