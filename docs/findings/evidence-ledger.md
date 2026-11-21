# Evidence ledger (as of 2026-11-21)

| Claim | Evidence grade | Status |
|---|---|---|
| Stock v1.45 unpacked firmware SHA256 `4dacd...659` | B | Recorded from previous unpack and local analysis |
| `0x121` is checked for CBK-RGB01-related permissions | B | Static checks identified |
| `0xF2` identifies dual-link output selection | B | Static reference mapped |
| Normal setting mode `4` is 3G YPbPr422 & Video | B | Verified enum / switch mapping in prior research |
| `setDualLinkLimitation()` exists | B | Identified function/callsites; gating dependency incomplete |
| `menurelease` sets RAM state `0x0C656C88` to zero | B | Static write/read pair, not proven CBK-RGB01 unlock |
| `SXSKEY_EXECUTE` participates in installation state flow | B | Name found; consumer behavior not proven |
| 0x16, 0x17, 0x81, 0x82 passed on real camera | A | User reports 110 (Try 1, Success 1, Result 0) |
| Physical 3G-SDI is activatable without license | D | NOT established |
| 12-byte mode-4 patch passes camera boot | D | NOT tested |
| 40-byte global getter hook works on camera | D | NOT tested |

Superseded: the Stage 7 README treated display-order index 5 as a possible normal setting value. Later verified setting table identifies `4`. Do not use 5 for the mode-4 experiment.
