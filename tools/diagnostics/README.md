# PMW-F3: Read-only SUN/LUNA traffic investigation

Scope: stock Sony PMW-F3 firmware V1.45 only. This package **does not** change firmware, licence state, camera settings or flash memory.

## Static findings, checked against 34,591,052-byte unpacked stock image

- `0x00B81B58`: unsigned integer MessagePack-style serialization: positive fixint; markers `CC`, `CD`, etc.
- `0x00B81BB2`: MessagePack-style string serialization: fixstr starts at `A0`, longer strings use `DA`, `DB`.
- `0x00B86EF2`: breaks a message into chunks no larger than 63 bytes, then emits a zero-length chunk.
- `0x00B86EAE`: puts data into an internal message object with a `0x40` short field at offset +4; pool ID `0x0D`, a second allocator/message ID `0x0C`, and writes a one-byte length before bytes copied from its input.
- `0x00B87036`: terminal-format serialization routine. It reads configuration fields at input offsets +0x00, +0x04, +0x08, +0x0C and +0x14. It also performs value conversion and rejects invalid entries.
- `0x00B875D8` and `0x00B87B9C`: two static callers of the format-serialization routine, found by direct Thumb BL scanning.
- The firmware contains `UIF\\RPC\\LUNA\\datalink.c` adjacent to this code, and the LUNA component contains named `sun_datalink_send_packet` and `sun_phy_rcv_packet` strings.

**Do not assume** the `0x0C`, `0x0D`, `0x40` values are bus addresses or that the 63-byte boundaries are visible on the physical wire. These are *internal* software details; wire-level framing may differ. The actual runtime parameter bytes for switching `Off → 1.5G` are not available from a static image alone.

## To get a real capture

1. The camera itself must be present. No camera is connected to this analysis environment.
2. The PMW-F3 service-manual overall block diagram (Section 6, figure 6-1) labels a `SUN TO SUN` control line from TX-139 `LUNA` (IC1003) through TX-139 connector `CN101` to DCP-52 connector `CN1102`, then to `SUN` (IC902). This identifies a *board-to-board connector pair* but **not a specific pin number, electrical voltage, UART protocol, or safe physical probe location**. Determine those from a pin-level schematic or verified electronics measurement before connecting instrumentation. Do not guess connector pins.
3. A qualified technician can use a **high-impedance, receive-only** logic analyzer at confirmed safe-voltage lines. Capture a baseline in `Off`, then switch to `1.5G YPbPr422 & Video`, then back to `Off`. Capture all candidate clock/data lines and preserve timestamps. Do not transmit commands or patch flash.
4. Export actual decoded UART byte values to CSV (one byte/row, if UART is proven) or raw bytes to `.bin`. **Do not** use the USB maintenance COM port as evidence of the internal RPC bus: its connection to SUN/LUNA packets is not established.
5. Run the decoder on the capture. Inspect only candidate frames, compare baseline and mode-switch intervals, and verify repeated packet structure; the decoder cannot prove which byte selects 3G without an independently observed 3G reference.

## Decoder

Requires Python plus `msgpack` (`python -m pip install msgpack`).

```
python decode_luna_capture.py --selftest
python decode_luna_capture.py capture.bin --output decoded.json
python decode_luna_capture.py export.csv --format csv --column Data --radix hex --output decoded.json
```

The decoder searches for candidate length-prefixed messages containing MessagePack, as well as unframed MessagePack structures. False positives are possible; no real hardware trace is included. The self-test is synthetic and clearly labelled.

## What remains unknown

- The pin-level TX-139 CN101 / DCP-52 CN1102 pinout and actual electrical protocol between SUN and LUNA.
- Whether this internal MessagePack representation is transported unchanged on the wire.
- The complete byte sequence for the **working** `Off → 1.5G` request.
- Any hardware-side licence check for CBK-RGB01.

This is groundwork for passive acquisition, **not** a successful live capture or an unlock.

## Source image

`SUN_LUNA_block_detail.png` is a cropped, magnified excerpt of the Sony PMW-F3 service manual, 2nd edition, Section 6, overall block diagram. It is provided solely for locating board relationships; fine-pitch connector pin IDs are **not** visible.
