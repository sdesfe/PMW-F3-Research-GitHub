# Track C: experimental approaches

Objective: test two independent strategies without modifying the camera:
1. Narrow mode-4 exception at every validated setting gate.
2. CBK-RGB01 status override only for settings ID `0x121`, preserving all other setting IDs and the original getter ABI.

Mode-4 candidate: four site-level patches (12 bytes total), checksum/package analysis completed offline; no boot, menu or SDI validation.

Global status hook v1: invalid assumption about getter's 64-byte output and return semantics.
Global status hook v2: model preserves original 64-byte copy, then changes one status word; static assembly checks passed. No validated executable code cave, mapped runtime address or safe firmware delivery.

Neither strategy is a validated unlock, nor safe to flash.

Next: identify actual runtime code and data sections, prove hook entry and return convention under emulation, and rule out downstream hardware/FPGA checks.
