#!/usr/bin/env python3
"""OFFLINE ONLY: simulate a narrowly scoped 3G-SDI exemption for PMW-F3 v1.45.

This program NEVER alters firmware or communicates with a camera. It models
three previously documented gates; it is not injectible ARM code.

The normal database/menu enum for 3G YPbPr422 is NOT established yet. Pass a
hypothetical enum via --target-normal-mode to test the logic, not to assert the
value is correct. The diagnostic 3G YPbPr422 mode is confirmed to have ID 4.
"""
import argparse
import hashlib
from pathlib import Path

FIRMWARE_SHA256 = '4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
BYTE_ANCHORS = {
    0x01E9A63A: bytes.fromhex('98 00 28 01'),
    0x01FD9516: bytes.fromhex('d1 39'),
    0x02005D62: bytes.fromhex('98 10 28 00 d1 00 90 20'),
}


def stock_normal_selection(requested: int, licensed: bool) -> int:
    """Simplified observed clamp (for values > 1 when status 0x121 == 0)."""
    return requested if licensed or requested <= 1 else 0


def shim_normal_selection(requested: int, licensed: bool, target: int) -> int:
    """Only exempt the target mode; do not change licence state."""
    return requested if licensed or requested <= 1 or requested == target else 0


def stock_saved_setting(value: int, licensed: bool) -> int:
    """Simplified observed sanitizer of DB_TYPE_DUAL_LINK_OUT_SEL (0xF2)."""
    return value if licensed or value <= 1 else 0


def shim_saved_setting(value: int, licensed: bool, target: int) -> int:
    return value if licensed or value <= 1 or value == target else 0


def stock_diagnostic_allowed(mode: int, licensed: bool) -> bool:
    """Confirmed service/test selector allows <2 unlicensed, <9 licensed."""
    return 0 <= mode < (9 if licensed else 2)


def shim_diagnostic_allowed(mode: int, licensed: bool) -> bool:
    return stock_diagnostic_allowed(mode, licensed) or mode == 4


def verify_image(path: Path):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != FIRMWARE_SHA256:
        raise ValueError(f'Wrong firmware image SHA256: {digest}')
    for location, expected in BYTE_ANCHORS.items():
        got = data[location:location + len(expected)]
        if got != expected:
            raise ValueError(f'Unexpected instructions at 0x{location:08X}')
    print(f'Original firmware verified read-only: SHA256 {digest}')


def self_test(target: int):
    assert target >= 2, 'Target must be a restricted normal-menu mode (>= 2)'
    for licensed in (False, True):
        for requested in range(16):
            expected = requested if licensed or requested in (0, 1, target) else 0
            assert shim_normal_selection(requested, licensed, target) == expected
            assert shim_saved_setting(requested, licensed, target) == expected
            if licensed or requested != target:
                assert shim_normal_selection(requested, licensed, target) == stock_normal_selection(requested, licensed)
                assert shim_saved_setting(requested, licensed, target) == stock_saved_setting(requested, licensed)
    for mode in range(16):
        assert shim_diagnostic_allowed(mode, False) == (mode in (0, 1, 4))
    print('All offline assertions passed. No firmware files modified.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target-normal-mode', type=lambda s: int(s, 0), required=True,
                        help='Hypothetical DB setting ID for 3G YPbPr422; NOT VERIFIED')
    parser.add_argument('--firmware', type=Path, help='Optional extracted firmware to verify read-only')
    args = parser.parse_args()
    if args.firmware:
        verify_image(args.firmware)
    self_test(args.target_normal_mode)
    target = args.target_normal_mode
    print(f'HYPOTHETICAL normal-mode ID={target}; this is NOT a proven F3 enum value')
    print('Unlicensed runtime clamp before/after: ', stock_normal_selection(target, False),
          '->', shim_normal_selection(target, False, target))
    print('Unlicensed stored setting before/after:', stock_saved_setting(target, False),
          '->', shim_saved_setting(target, False, target))
    print('Unlicensed service selector mode 4 before/after:',
          stock_diagnostic_allowed(4, False), '->', shim_diagnostic_allowed(4, False))


if __name__ == '__main__':
    main()
