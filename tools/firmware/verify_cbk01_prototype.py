#!/usr/bin/env python3
"""Read-only check of CBK-RGB01 *assembly prototype*, not a flash candidate.
Verifies original firmware, linker output, byte order and space in source image.
An all-zero region does not establish executable/loading/availability status.
"""
from pathlib import Path
import hashlib
P=Path(__file__).resolve().parent
stock=(P.parent/'f3_feature_scan'/'stock_unpacked.bin').read_bytes()
assert hashlib.sha256(stock).hexdigest()=='4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
entry=(P/'cbk01_entry.bin').read_bytes()
hook=(P/'cbk01_hook.bin').read_bytes()
assert len(entry)==4 and len(hook)==32
# The objcopy executable is BE8; stock firmware Thumb instructions are stored
# halfword-high-byte first. Swap each 16-bit halfword for inspection only.
def stock_halfword_order(bs):
    assert len(bs)%2==0
    return b''.join(bs[i:i+2][::-1] for i in range(0,len(bs),2))
be_entry=stock_halfword_order(entry)
be_hook=stock_halfword_order(hook)
assert be_entry == bytes.fromhex('f0 80 b8 d3')
assert be_hook[:24] == bytes.fromhex('b4 04 22 ff 32 22 42 91 bc 04 d1 05 28 00 d0 03 21 01 60 01 20 00 47 70')
assert be_hook[24:] == bytes.fromhex('b5 ff 00 1e f7 7f bf 1d')
assert stock[0x0201c170:0x0201c174] == bytes.fromhex('b5 ff 00 1e')
assert stock[0x0209c31a:0x0209c31a+len(hook)] == b'\x00'*len(hook)
assert stock[0x0201c2ea:0x0201c2ec] == bytes.fromhex('e7 41')
print('PASS original firmware SHA256')
print('PASS compiled hook logic, 4-byte entry + 32-byte hook')
print('PASS prototype BE8 -> stock Thumb halfword conversion (important)')
print('PASS original getter prologue / entry and zero-filled placeholder')
print('NO: executable memory mapping or code-cave safety proof')
print('NO: bootloader or camera test; no firmware patch generated')
