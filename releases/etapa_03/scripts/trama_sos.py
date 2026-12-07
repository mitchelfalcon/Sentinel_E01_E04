"""Codec de referencia software 21 B. No autenticado, no apto para emergencias."""
import struct,hashlib
FMT='>BBIIIBBBBH'  # 20 B antes de CRC

def crc8(data):
    crc=0
    for byte in data:
        crc^=byte
        for _ in range(8):crc=((crc<<1)^0x07)&255 if crc&0x80 else (crc<<1)&255
    return crc

def encode(version,kind,node,seq,ts,score,battery,ttl,flags,nonce):
    raw=struct.pack(FMT,version,kind,node,seq,ts,score,battery,ttl,flags,nonce)
    return raw+bytes([crc8(raw)])

def decode(frame):
    if len(frame)!=21 or crc8(frame[:-1])!=frame[-1]:raise ValueError('Longitud/CRC invalido')
    return struct.unpack(FMT,frame[:-1])

def sha256_externo(frame):return hashlib.sha256(frame).hexdigest()
if __name__=='__main__':
    msg=encode(1,1,7,1,0,128,90,4,0,1);print('Bytes',len(msg),'SHA-256 externo',sha256_externo(msg))
