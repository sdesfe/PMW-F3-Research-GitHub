#!/usr/bin/env python3
"""Read-only evidence verifier for specific option gates in Sony PMW-F3 V1.45.

Works on extracted firmware. Compares exact opcode bytes and static identifiers.
Does NOT patch or install anything. The mode numbers are verified in a diagnostic
routine; their full mapping to the camera's normal menu requires further analysis.
"""
import argparse
from pathlib import Path

EVIDENCE = {
    # Thumb big-endian opcode byte strings, extracted from this exact firmware build.
    'diagnostic option status 0x121 read': (0x01E9A3CC, bytes.fromhex('21 ff 31 22')),
    'diagnostic option flag compare to 1': (0x01E9A63A, bytes.fromhex('98 00 28 01')),
    'diagnostic unlicensed limits mode to <2': (0x01E9A646, bytes.fromhex('2c 02 d2 fb')),
    'setting routine status 0x121 read': (0x02005D54, bytes.fromhex('21 ff 31 22')),
    'setting routine zero/unlicensed decision': (0x02005D62, bytes.fromhex('98 10 28 00 d1 00 90 20')),
    'saved-setting correction status 0x121 read': (0x01FD94FE, bytes.fromhex('21 ff 31 22')),
    'saved-setting correction mode status 0xF2 read': (0x01FD9518, bytes.fromhex('22 00 21 f2')),
    'software-key processing status 0x121 write path': (0x01F3399A, bytes.fromhex('21 ff 31 22')),
    'saved-setting skip reset when installed': (0x01FD9516, bytes.fromhex('d1 39')),
    'runtime skip zeroing when installed': (0x02005D66, bytes.fromhex('d1 00')),
    'shared option accessor 0x121': (0x01FF88E2, bytes.fromhex('21 ff 31 22')),
    'shared option accessor 0x122': (0x01FF88CE, bytes.fromhex('21 ff 31 23')),
}
STRINGS = {
    'test mode 4': (b'4 : 3G YPbPr422 Video', 0x01E9A59B),
    'RGB option identifier': (b'CBK-RGB01', 0x020BB5B4),
    'second option identifier': (b'CBK-3DL01', 0x020BB5C4),
    'normal menu selection text': (b'3G YPbPr422 & Video', 0x01F6B95A),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('firmware', type=Path)
    args = p.parse_args()
    b = args.firmware.read_bytes()
    failures = 0
    for name, (address, expected) in EVIDENCE.items():
        found = b[address:address+len(expected)]
        good = found == expected
        failures += not good
        print(f'{"PASS" if good else "FAIL"} code @ 0x{address:08X}: {name} ({found.hex(" ")})')
    for name, (expected, address) in STRINGS.items():
        good = b[address:address+len(expected)] == expected
        failures += not good
        print(f'{"PASS" if good else "FAIL"} text @ 0x{address:08X}: {name}')
    print(f'Failures: {failures}; original image left unchanged')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
