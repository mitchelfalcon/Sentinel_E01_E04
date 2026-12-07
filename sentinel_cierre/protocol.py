"""PROP: new offline wire-format candidate, NOT the original UART or SX1262 protocol."""
from dataclasses import dataclass
import struct
import zlib

VERSION = 0x31  # proposal discriminator; no historical compatibility asserted
SOS = 1
ACK = 2
DATA_BYTES = 21
ACK_BYTES = 12
BODY = struct.Struct('>BBHIHBB5s')
ACK_BODY = struct.Struct('>BBHI')

@dataclass(frozen=True)
class Frame:
    origin: int
    seq: int
    destination: int
    ttl: int
    flags: int = 0
    payload: bytes = b'\0'*5

def seal(body):
    return body + struct.pack('>I',zlib.crc32(body)&0xffffffff)

def check(raw, size, kind):
    if len(raw)!=size: raise ValueError('length')
    if raw[:2]!=bytes([VERSION,kind]): raise ValueError('version/type')
    if raw!=seal(raw[:-4]): raise ValueError('CRC32')

def encode_data(f):
    if not 1<=f.ttl<=255 or len(f.payload)!=5: raise ValueError('TTL/payload')
    return seal(BODY.pack(VERSION,SOS,f.origin,f.seq,f.destination,f.ttl,f.flags,f.payload))

def decode_data(raw):
    check(raw,DATA_BYTES,SOS)
    _,_,origin,seq,dest,ttl,flags,payload=BODY.unpack(raw[:-4])
    if ttl==0: raise ValueError('TTL exhausted')
    return Frame(origin,seq,dest,ttl,flags,payload)

def encode_ack(origin,seq):
    return seal(ACK_BODY.pack(VERSION,ACK,origin,seq))

def decode_ack(raw):
    check(raw,ACK_BYTES,ACK)
    return ACK_BODY.unpack(raw[:-4])[2:]

def ack_matches(raw,f):
    try: return decode_ack(raw)==(f.origin,f.seq)
    except ValueError: return False

def relay(f):
    if f.ttl<=1: raise ValueError('TTL exhausted')
    return Frame(f.origin,f.seq,f.destination,f.ttl-1,f.flags,f.payload)
