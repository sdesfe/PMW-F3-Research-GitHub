#!/usr/bin/env python3
"""Read-only, evidence-limited Sony PMW-F3 firmware v1.45 mode-4 IPC trace.

Reads only the original decompressed v1.45 image. Reports exact static bytes.
Does not patch firmware, generate firmware, access the camera, or imply a
recovered physical SUN-to-LUNA wire packet.
"""
from pathlib import Path
import hashlib

SRC=Path(__file__).resolve().parents[1]/'f3_feature_scan'/'stock_unpacked.bin'
SHA256='4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
assert SRC.exists(), f'Original extracted firmware not found: {SRC}'
b=SRC.read_bytes()
assert len(b)==34591052
assert hashlib.sha256(b).hexdigest()==SHA256, 'Unexpected firmware build'

def opcode(offset, expected, interpretation):
    expected=bytes.fromhex(expected)
    actual=b[offset:offset+len(expected)]
    assert actual==expected, (hex(offset),actual.hex(),expected.hex())
    print(f'0x{offset:08X} {actual.hex(" "):17s} {interpretation}')

def text_at(offset, value, explanation):
    assert b[offset:offset+len(value)]==value,(hex(offset), value)
    print(f'0x{offset:08X} {explanation}: {value.decode("ascii", "replace")}')

print('Verified original F3 v1.45 SHA256:', SHA256)
print('\nA. Normal mode and option-guard evidence')
opcode(0x02005D38,'21 f2','normal runtime reads database setting 0xF2')
opcode(0x02005D4A,'28 00 90 20 d0 0c 28 01 d0 0a', 'unmodified normal runtime permits values 0 and 1 before option-status read')
opcode(0x02005D54,'21 ff 31 22','runtime computes CBK-RGB01 status ID 0x121')
opcode(0x01FD9526,'28 00 d0 30 28 01 d0 2e','stored setting sanitization for modes >1')
opcode(0x01FF8700,'28 00 d0 35 28 01 d0 33','option change handling for modes >1')
opcode(0x01FEE47E,'28 00 d0 31 28 01 d0 2f','startup mode gate for modes >1')
text_at(0x020E47A6,b' > 3G YPbPr422 & Video ', 'compiled mode label')

print('\nB. Program-level IMGPRO_LUNA_SetDualLinkOutputSetting marshalling')
text_at(0x01F20FA4,b'IMGPRO_LUNA_SetDualLinkOutputSetting', 'named firmware API')
opcode(0x01F20FF4,'b5 70 00 0e 00 05 b0 86','entry saves arguments r1 and r0 into r6 and r5')
opcode(0x01F2101A,'00 2a 98 01 21 20','first 32-bit argument: r5 passed to writer')
opcode(0x01F21024,'00 32 98 01 21 20','second 32-bit argument: r6 passed to writer')
for off,h,v in [(0x01F21032,'20 94',0x94),(0x01F21038,'20 08',8),(0x01F2103C,'20 03',3),(0x01F21040,'20 01',1)]:
    opcode(off,h,f'internal message header constant {v:#x}')

print('\nC. LUNA compiled handlers and format identities')
text_at(0x00C6FAA4,b'LunaDualLinkHandler::setTerminalFormat( {{%d, %d, %d, %d}, {%d, %d, %d, %d}, %d})', 'compiled terminal-format handler')
q=b'4:1920X1080_50P_422YPBPR_3G_SINGLELINK'
pos=b.find(q,0x00C80000,0x00C90000)
assert pos>=0
print(f'0x{pos:08X} compiled LUNA supported-format label: {q.decode()}')
print('\nEvidence boundary: internal request layout is not a captured SUN-LUNA wire packet;')
print('menu grey/enable state and production of real 3G SDI remain unverified.')
