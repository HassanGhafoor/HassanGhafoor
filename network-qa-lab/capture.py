"""Offline fixture for a lab device expected to mirror frames 1..4 on VLAN 42."""
import struct
from collections import Counter
from pathlib import Path

def fixture(ids, vlan=42):
    # Experimental EtherType 0x88B5. Private payload starts with a sequence ID.
    data = struct.pack('<IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1)
    for i, seq in enumerate(ids):
        frame = bytes.fromhex('0200000000010200000000028100')
        frame += struct.pack('!HHI', vlan, 0x88b5, seq)
        frame = frame.ljust(60, b'\0')
        data += struct.pack('<IIII', 1700000000, i, len(frame), len(frame)) + frame
    return data

def audit(data):
    if len(data)<24 or data[:4]!=bytes.fromhex('d4c3b2a1') or data[20:24]!=bytes.fromhex('01000000'):
        raise ValueError('Expected little-endian Ethernet PCAP')
    pos, ids, wrong_vlan = 24, [], []
    while pos<len(data):
        if len(data)-pos<16:
            raise ValueError('Short record header')
        size, original = struct.unpack_from('<II',data,pos+8)
        pos += 16
        frame=data[pos:pos+size]
        pos+=size
        if len(frame)!=size or size!=original or size<22:
            raise ValueError('Incomplete frame')
        tag,tci,etype,seq=struct.unpack_from('!HHHI',frame,12)
        if tag!=0x8100 or etype!=0x88b5:
            raise ValueError('Unexpected frame type')
        ids.append(seq)
        if tci & 4095 !=42:
            wrong_vlan.append(seq)
    counts=Counter(ids)
    return dict(missing=sorted(set(range(1,5))-set(ids)),
                duplicates=sorted(k for k,v in counts.items() if v>1),
                unexpected=sorted(set(ids)-set(range(1,5))),wrong_vlan=wrong_vlan)

if __name__=='__main__':
    for name,ids in [('baseline',[1,2,3,4]),('fault',[1,2,2,4])]:
        path=Path(name+'.pcap')
        path.write_bytes(fixture(ids))
        print(name,audit(path.read_bytes()))
