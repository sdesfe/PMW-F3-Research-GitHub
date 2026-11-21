#!/usr/bin/env python3
"""Verify the PMW-F3 v1.45 normal dual-link display labels, read-only.

This scans the unmodified unpacked firmware and resolves the PC-relative ADR
instructions selecting the labels. Ordinal values are *hypotheses*: the control
flow reaching each case has not yet been independently reconstructed.
"""
from pathlib import Path
import argparse, hashlib

SHA256 = '4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
PREFIX = b'  Dual-Link & Gamma Select  : '
MODES = [
    b'Off',
    b'1.5G YPbPr422 & Video',
    b'1.5G YPbPr422 & S-Log',
    b'1.5G RGB444 & Video',
    b'1.5G RGB444 & S-Log',
    b'3G YPbPr422 & Video',
    b'3G YPbPr422 & S-Log',
    b'3G RGB444 & Video',
    b'3G RGB444 & S-Log',
    b'--',
]

def find_adr(data, target):
    # Thumb BE ADR: effective PC is 4-byte aligned (offset + 4), add imm8*4.
    hits=[]
    for off in range(max(0,target-1028) & ~1, min(len(data)-1,target+1),2):
        op=(data[off]<<8)|data[off+1]
        if op&0xF800 == 0xA000 and (((off+4)&~3)+4*(op&0xff))==target:
            hits.append(off)
    return hits

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('firmware', type=Path)
    args=ap.parse_args()
    data=args.firmware.read_bytes()
    got=hashlib.sha256(data).hexdigest()
    if got != SHA256:
        raise SystemExit(f'Unexpected firmware SHA256: {got}')
    failures=0
    for candidate, mode in enumerate(MODES):
        label=PREFIX+mode+b'\0'
        # Strings and executable trace occur in the reported normal UI region.
        pos=data.find(label,0x01F6B000,0x01F6C000)
        if pos<0:
            failures+=1
            print('MISSING:',mode.decode())
            continue
        hits=find_adr(data,pos)
        # Each label can also be preceded by a 2-byte separator while the ADR
        # points at the beginning of that separator plus printable spaces.
        for adjust in (2,4):
            if not hits: hits = find_adr(data,pos-adjust)
        print(f'candidate {candidate:>2}: label@0x{pos:08X}, ADR sources: '
              + ','.join(f'0x{x:08X}' for x in hits)
              + '  '+mode.decode())
        if not hits: failures+=1
    print('STATUS:', 'all labels linked to ADR code' if failures==0 else f'{failures} labels unresolved')
    if failures: raise SystemExit(1)

if __name__ == '__main__': main()
