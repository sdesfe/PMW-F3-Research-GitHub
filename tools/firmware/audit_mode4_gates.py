#!/usr/bin/env python3
"""Offline, read-only audit of the F3 v1.45 four identified CBK-RGB01 mode gates.
Never communicates with camera, modifies source, or produces flashable firmware.
"""
from pathlib import Path
import hashlib

DIR=Path('/mnt/data/f3_feature_scan')
stock=(DIR/'stock_unpacked.bin').read_bytes()
candidate=(DIR/'patched_unpacked.bin').read_bytes()
SHA='4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
assert hashlib.sha256(stock).hexdigest()==SHA
assert len(stock)==len(candidate)==34591052
sites={
    'startup': 0x01FEE47E,
    'stored-setting': 0x01FD9526,
    'option-event': 0x01FF8700,
    'runtime': 0x02005D4A,
}
# Three Thumb halfwords within each site: cmp r0,#0; beq <skip>;
# cmp r0,#1. The candidate changes only these to cmp r0,#1;
# bls <skip>; cmp r0,#4. The following beq to <skip> is retained.
for name,pos in sites.items():
    spacing = 4 if name == 'runtime' else 2  # runtime stores r0 between compare and branch
    n=spacing+6
    a=stock[pos:pos+n]; b=candidate[pos:pos+n]
    assert a[:2]==b'\x28\x00' and b[:2]==b'\x28\x01',(name,'first compare')
    assert a[2:spacing]==b[2:spacing],(name,'interleaved unchanged instructions')
    assert a[spacing] ==0xd0 and b[spacing]==0xd9 and a[spacing+1]==b[spacing+1],(name,'branch')
    assert a[spacing+2:spacing+4]==b'\x28\x01', (name,'old cmp1')
    assert b[spacing+2:spacing+4]==b'\x28\x04',(name,'new cmp4')
    assert a[spacing+4:spacing+6]==b[spacing+4:spacing+6] and a[spacing+4]==0xd0,(name,'retained beq')
    print(f'{name:14s} {pos:#010x}: {a.hex(" ")} -> {b.hex(" ")}')

# Diff covers 12 code bytes and trailer MD5; zero other changes.
changed=[i for i,(a,b) in enumerate(zip(stock,candidate)) if a!=b]
code_changes=[i for i in changed if i < len(stock)-16]
assert len(code_changes)==12,code_changes
assert all(any(i in (p+1,p+(4 if name=='runtime' else 2),p+(7 if name=='runtime' else 5)) for name,p in sites.items()) for i in code_changes)
assert all(i>=len(stock)-16 for i in changed if i not in code_changes)
assert hashlib.md5(candidate[:-16]).digest()==candidate[-16:]
print('Edited code bytes:',len(code_changes),' (all inside four identified sites)')
print('Inner MD5 trailer matches:',True)

print('Unlicensed candidate outcome if these four are the only gates:')
print('mode stock candidate')
for mode in range(9):
    old=(mode<=1)
    new=(mode<=1 or mode==4)
    print(f'{mode:<4d} {"allow" if old else "reject":<6s} {"allow" if new else "reject":<6s}')
print('NOTE: This is static control-flow validation; no successful camera boot, menu enable or SDI 3G output is implied.')
