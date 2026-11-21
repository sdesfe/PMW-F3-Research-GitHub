# Track A: firmware reconstruction

Goal: reproduce the v1.45 package unpack/repack pipeline, map all components and address spaces, and recover reproducible functions and data structures.

Confirmed: outer package ~15,524,780 bytes; unpacked main image 34,591,052 bytes, SHA-256 `4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59`. Prior research identified ARM/Thumb and MIPS firmware components, MD5 validation and package encryption/repack paths.

Important: successful unpacking and assembly experiments are **not equivalent to compiling Sony's entire firmware**. Missing source, build system and exact runtime memory map remain blockers.

Next: resolve file offsets vs loaded addresses, record component boundaries and entry points, and check ABI across LUNA and SUN components.
