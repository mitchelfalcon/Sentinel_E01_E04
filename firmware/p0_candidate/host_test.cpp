#include "selftest.hpp"
#include <iostream>
#include <iomanip>
int main(){using namespace sentinel_prop; if(!selftest())return 1;
 Frame f{0x1234,0x01020304,0x5678,3,0,{1,2,3,4,5}}; Data d{};if(!encode_data(f,d))return 1;auto a=encode_ack(f.origin,f.seq);
 auto print=[](const auto& b){for(auto x:b)std::cout<<std::hex<<std::setw(2)<<std::setfill('0')<<int(x);std::cout<<'\n';};
 print(d);print(a);std::cout<<"HOST_CODEC_OK\n";return 0;
}
