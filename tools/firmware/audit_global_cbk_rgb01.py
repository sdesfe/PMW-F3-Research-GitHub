#!/usr/bin/env python3
"""Read-only audit: PMW-F3 v1.45 CBK-RGB01 status reads.

Reads ORIGINAL UNPACKED firmware, validates SHA256 and Thumb instructions.
No firmware modification, packaging or camera communication.
"""
from pathlib import Path
import hashlib

IMAGE = Path(__file__).resolve().parents[1]/'f3_feature_scan'/'stock_unpacked.bin'
SHA = '4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
B = IMAGE.read_bytes()
assert hashlib.sha256(B).hexdigest()==SHA, 'Unexpected firmware input'

def check(at, hexdigits, title):
    expected=bytes.fromhex(hexdigits)
    assert B[at:at+len(expected)] == expected,(title,hex(at),B[at:at+len(expected)].hex())
    print(f'PASS {at:#010x} {title}')

def thumb_bl_target(at):
    h1=int.from_bytes(B[at:at+2],'big')
    h2=int.from_bytes(B[at+2:at+4],'big')
    assert h1 & 0xf800 == 0xf000 and h2 & 0xd000 == 0xd000, (hex(at),hex(h1),hex(h2))
    s=(h1>>10)&1
    j1=(h2>>13)&1
    j2=(h2>>11)&1
    i1=~(j1^s)&1
    i2=~(j2^s)&1
    imm=(s<<24)|(i1<<23)|(i2<<22)|((h1&0x3ff)<<12)|((h2&0x7ff)<<1)
    if s: imm-=1<<25
    return at+4+imm

print('SOURCE SHA256',SHA)
print('\nCBK-RGB01 setting 0x121 read paths:')
entries=[
    ('Diagnostic option flag',0x01e9a3cc,0x01e9a3d6),
    ('Stored-setting guard',0x01fd94fe,0x01fd950a),
    ('S-Log / monitoring setup',0x01febf78,0x01febf84),
    ('Shared option accessor',0x01ff88e2,0x01ff88d6),
    ('Runtime output guard',0x02005d54,0x02005d5e),
]
for name,id_at,call_at in entries:
    check(id_at,'21 ff 31 22',name+' assembles ID 0x121')
    target=thumb_bl_target(call_at)
    assert target==0x0201c2ea,(name,hex(target))
    print('   BL to common getter',hex(target))
check(0x0201c2ea,'e7 41','common getter entry short branch')
h=int.from_bytes(B[0x0201c2ea:0x0201c2ec],'big')
imm=(h&0x7ff)<<1
if imm & 0x800: imm-=0x1000
assert 0x0201c2ea+4+imm==0x0201c170
check(0x0201c170,'b5 ff','common getter function prologue')
print('   Getter forwards to 0x0201c170')

print('\nKnown non-getter lookalike:')
check(0x01f3399a,'21 ff 31 22','numeric 0x121 assembled in a logging path')
check(0x01f339a4,'91 00','number placed on stack, not supplied as settings ID')
print('   This is NOT evidence of a license-write call')

print('\nOther matching option ID (must stay untouched):')
check(0x01ff88ce,'21 ff 31 23','shared accessor for 0x122')
print('\nPRECISE OVERRIDE HYPOTHESIS (not executed on CPU):')
print('   if setting_id == 0x121: write 1 to first output word; return success')
print('   else: execute original generic getter unchanged')
print('   This could affect ALL readers above, but not yet proven to enable menus.')
print('\nNO PATCH GENERATED. No boot/recovery validation. No proof of full option activation.')
