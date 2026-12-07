#pragma once
// PROP: independent 21-byte SOS / 12-byte ACK candidate; no legacy compatibility implied.
#include <array>
#include <cstdint>
#include <cstddef>

namespace sentinel_prop {
constexpr uint8_t VERSION=0x31, SOS=1, ACK=2;
using Data=std::array<uint8_t,21>;
using Ack=std::array<uint8_t,12>;
struct Frame {uint16_t origin;uint32_t seq;uint16_t destination;uint8_t ttl;uint8_t flags;std::array<uint8_t,5> payload;};
inline void put16(uint8_t* p,uint16_t x){p[0]=uint8_t(x>>8);p[1]=uint8_t(x);}
inline void put32(uint8_t* p,uint32_t x){for(int j=3;j>=0;--j){p[j]=uint8_t(x);x>>=8;}}
inline uint16_t get16(const uint8_t* p){return uint16_t((uint16_t(p[0])<<8)|p[1]);}
inline uint32_t get32(const uint8_t* p){uint32_t x=0;for(int j=0;j<4;++j)x=(x<<8)|p[j];return x;}
inline uint32_t crc32(const uint8_t* p,std::size_t n){uint32_t c=0xffffffffu;for(std::size_t i=0;i<n;++i){c^=p[i];for(int j=0;j<8;++j)c=(c>>1)^((c&1)?0xedb88320u:0u);}return c^0xffffffffu;}
inline bool encode_data(const Frame& f,Data& out){if(f.ttl==0)return false;out[0]=VERSION;out[1]=SOS;put16(out.data()+2,f.origin);put32(out.data()+4,f.seq);put16(out.data()+8,f.destination);out[10]=f.ttl;out[11]=f.flags;for(std::size_t i=0;i<5;++i)out[12+i]=f.payload[i];put32(out.data()+17,crc32(out.data(),17));return true;}
inline bool decode_data(const uint8_t* p,std::size_t n,Frame& f){if(n!=21||p[0]!=VERSION||p[1]!=SOS||p[10]==0||get32(p+17)!=crc32(p,17))return false;f.origin=get16(p+2);f.seq=get32(p+4);f.destination=get16(p+8);f.ttl=p[10];f.flags=p[11];for(std::size_t i=0;i<5;++i)f.payload[i]=p[12+i];return true;}
inline Ack encode_ack(uint16_t origin,uint32_t seq){Ack a{};a[0]=VERSION;a[1]=ACK;put16(a.data()+2,origin);put32(a.data()+4,seq);put32(a.data()+8,crc32(a.data(),8));return a;}
inline bool match_ack(const uint8_t* p,std::size_t n,const Frame& f){return n==12&&p[0]==VERSION&&p[1]==ACK&&get32(p+8)==crc32(p,8)&&get16(p+2)==f.origin&&get32(p+4)==f.seq;}
inline bool relay(Frame& f){if(f.ttl<=1)return false;--f.ttl;return true;}
} // namespace
