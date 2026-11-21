#!/usr/bin/env python3
"""OFFLINE ONLY: verifies original F3 image and a non-deployable Thumb wrapper.

No firmware patch, package, camera communication or execution of Thumb code.
"""
import hashlib
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
STOCK=HERE.parent/'f3_feature_scan'/'stock_unpacked.bin'
B=STOCK.read_bytes()
assert hashlib.sha256(B).hexdigest()=='4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
# Six-component Sony container: header at 0x28, body at 0x98.
from struct import unpack_from
cursor=0x98
components=[]
for idx in range(6):
    component_id, component_version, component_size, reserved=unpack_from('>IIII',B,0x28+16*idx)
    components.append((component_id,cursor,cursor+component_size))
    cursor+=component_size
assert cursor==len(B)
assert components[-1]==(1,0x01E83D44,0x020FD14C),components[-1]
print('Sony image table: component 6 (ID 0x01) from 0x01E83D44 to 0x020FD14C: verified')
assert B[0x0201C170:0x0201C174]==bytes.fromhex('b5 ff 00 1e'), 'original getter prologue mismatch'
assert B[0x0201C2D8:0x0201C2E6]==bytes.fromhex('98 35 22 40 a9 24 f0 77 ec e0 b0 39 bd f0'), 'getter 64-byte copy and epilogue mismatch'
assert B[0x0201C2EA:0x0201C2EC]==bytes.fromhex('e7 41'), 'entry branch mismatch'
for label,id_at,call_at in [
  ('diagnostic',0x01E9A3CC,0x01E9A3D6),
  ('stored',0x01FD94FE,0x01FD950A),
  ('monitoring',0x01FEBF78,0x01FEBF84),
  ('option',0x01FF88E2,0x01FF88D6),
  ('runtime',0x02005D54,0x02005D5E),
]:
    assert B[id_at:id_at+4] == bytes.fromhex('21 ff 31 22'),label
    assert (B[call_at] & 0xf8) == 0xf0,label

start=0x0209C31A
lower=start
while B[lower-1]==0:lower-=1
upper=start
while B[upper]==0:upper+=1
assert (lower,upper)==(0x0209C31A,0x0209C49C),(hex(lower),hex(upper))
print('Original image SHA256: OK')
print('Original getter: copies 0x40 (64) bytes into caller buffer, verified')
print('Original getter entry: 0x0201C170, via 0x0201C2EA, verified')
print('Zero region: 0x0209C31A..0x0209C49B (386 bytes), between string/data material')
print('IMPORTANT: zero-filled != mapped as executable; file offset != runtime VA')

entry=(HERE/'cbk01_v2_entry.bin').read_bytes()
hook=(HERE/'cbk01_v2_hook.bin').read_bytes()
assert len(entry)==4 and len(hook)==40
# clang produces raw ELF Thumb halfword data in little-byte order.
def word_swap_halfbytes(data):
    return b''.join(data[x:x+2][::-1] for x in range(0,len(data),2))
assert word_swap_halfbytes(entry)==bytes.fromhex('f0 80 b8 d3')
assert word_swap_halfbytes(hook)==bytes.fromhex(
  'b5 70 46 04 46 0d f0 00 f8 0b 46 06 22 ff 32 22 '
  '42 95 d1 03 2c 00 d0 01 22 01 60 22 46 30 bd 70 '
  'b5 ff 00 1e f7 7f bf 19')
output=subprocess.check_output(['llvm-objdump','-d','--triple=thumbebv7-none-eabi',str(HERE/'cbk01_hook_v2.elf')],text=True)
for signature in ['b.w\t0x209c31a','bl\t0x209c33a','b.w\t0x201c174']:
    assert signature in output,signature
print('Compiled Thumb wrapper: 4-byte entry, 40-byte hook, expected branches: OK')
print('Wrapper behavior: calls original getter, retains other 60 bytes, preserves original r0')

def modeled_wrapper(setting_id, output_bytes, original_return_value):
    result=bytearray(output_bytes)
    if setting_id==0x121:
        result[:4]=(1).to_bytes(4,'big')
    return bytes(result),original_return_value
for val in [0, 1, 0x121, 0x122, 0xF2, 0xFFFFFFFF]:
    orig=bytes((x*17+3)%256 for x in range(64))
    out,ret=modeled_wrapper(val,orig,0x12345678)
    assert ret==0x12345678
    assert out[4:]==orig[4:]
    if val==0x121:
        assert out[:4]==bytes.fromhex('00 00 00 01')
    else:
        assert out==orig
print('Python behavior model: IDs 0x121, 0x122, 0xF2 and other IDs: PASS')

# The menu-restriction routines have no *direct* assembler constant for 0x121.
for a,z in [(0x0200AE68,0x0200B1AC),(0x0200B1AC,0x0200B480)]:
    assert bytes.fromhex('21 ff 31 22') not in B[a:z]
print('Menu/output limitation routines: no direct 0x121 literal (indirect dependencies NOT excluded)')
print('RESULT: read-only prototype static audit passes. NOT tested as executable. NOT safe to flash.')
