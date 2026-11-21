"""Read-only Thumb-BE BL/call discovery in firmware image. No camera I/O."""
import struct
from pathlib import Path
b=Path('/mnt/data/f3_feature_scan/stock_unpacked.bin').read_bytes()
S,E=0x00AE1ED8,0x00C898D8
# Thumb2 BL sign-extended J1 J2 + S I1 I2

def direct_thumb_bl(off):
    a,c=struct.unpack_from('>HH',b,off)
    if a&0xf800 !=0xf000 or c&0xd000 !=0xd000:return None
    s=(a>>10)&1; j1=(c>>13)&1; j2=(c>>11)&1
    i1=(~(j1^s))&1;i2=(~(j2^s))&1
    imm=(s<<24)|(i1<<23)|(i2<<22)|((a&1023)<<12)|((c&2047)<<1)
    if imm&(1<<24):imm-=1<<25
    return off+4+imm

wanted={0x00B86EAE:'allocate_and_send_luna_message',0x00B87036:'serialize_terminal_structure',0x00B86EF2:'chunk_sending',0x00C48994:'LUNA_convert_mode'}
callers={n:[] for n in wanted}
for off in range(S,E-4,2):
    tgt=direct_thumb_bl(off)
    if tgt in wanted:callers[tgt].append(off)
for t,name in wanted.items():print(name,hex(t),'callers',len(callers[t]),' ',[hex(a) for a in callers[t][:110]])
