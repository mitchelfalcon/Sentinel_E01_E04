#pragma once
#include "protocol.hpp"
namespace sentinel_prop {
inline bool selftest(){
  Frame input{0x1234,0x01020304,0x5678,3,0,{1,2,3,4,5}}, decoded{};
  Data d{};if(!encode_data(input,d)||!decode_data(d.data(),d.size(),decoded))return false;
  if(decoded.origin!=input.origin||decoded.seq!=input.seq||decoded.destination!=input.destination||decoded.ttl!=3||decoded.payload!=input.payload)return false;
  auto a=encode_ack(decoded.origin,decoded.seq);
  if(!match_ack(a.data(),a.size(),input)||match_ack(a.data(),10,input))return false;
  a[3]^=1;if(match_ack(a.data(),a.size(),input))return false;
  d[13]^=1;if(decode_data(d.data(),d.size(),decoded))return false;
  return relay(input)&&relay(input)&&!relay(input);
}
}
