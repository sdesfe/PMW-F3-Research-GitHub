# Sony PMW-F3 v1.45 Research Lab

Independent, unofficial research into PMW-F3 firmware, TX-139 SDI hardware, and the CBK-RGB01 option. **No working 3G-SDI unlock has been demonstrated.** Nothing in this repository is a validated camera update.

## Research tracks
- [Track A: firmware extraction, architecture and reconstruction](docs/tracks/A-firmware.md)
- [Track B: 3G-SDI / CBK-RGB01 hardware and firmware path](docs/tracks/B-3g-sdi.md)
- [Track C: experimental implementations and alternative firmware](docs/tracks/C-experiments.md)
- [Coordinator: hypotheses, evidence and next tests](docs/tracks/coordinator.md)

## Start here
- [Evidence ledger](docs/findings/evidence-ledger.md)
- [Firmware address atlas](docs/findings/address-atlas.md)
- [Unresolved questions](docs/findings/open-questions.md)
- [Available analysis files](docs/findings/file-inventory.md)
- [Safety and provenance](docs/findings/provenance.md)

## Current status
- The 15.5 MB Sony v1.45 update package has been unpacked and its inner checksum documented.
- Multiple embedded architectures have been identified and portions statically disassembled. A **complete source-level reconstruction or full decompilation does not exist** in the available project files.
- The `0xF2` output setting, `0x121` CBK-RGB01 status, and multiple restricted mode checks have been mapped.
- Mode `4` is the **verified normal-setting enum** for `3G YPbPr422 & Video`. An early mode `5` hypothesis in legacy notes is superseded.
- Read-only tests on the actual camera reported `Try/Success/Result = 1/1/0` for diagnostics 0x10 through 0x18 where executed, including 0x16, 0x17, 0x81 and 0x82. Passing these tests does **not** show licensed 3G/4:4:4 output works.
- Experimental patches and hooks have been assembled and checked offline, not camera-tested.

**DO NOT FLASH experimental images.** No reliable recovery procedure from a bad update has been established.

## Boundaries
Original Sony update binaries, decryption-derived complete proprietary firmware images, service manuals, and vendor software are excluded from this shareable repository. Work with legally obtained local copies. Paths in certain older scripts are historical and may require adjustment.

This is an independent project, not affiliated with or endorsed by Sony.
