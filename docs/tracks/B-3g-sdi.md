# Track B: CBK-RGB01 / 3G-SDI

Objective: follow `VIDEO SET -> Dual-Link & Gamma Select` through menu availability, option status, setting update, SUN output configuration and LUNA terminal format.

Observed camera: 3G/RGB entries visible but greyed out; `1.5G YPbPr422 & Video` selectable without the CBK-RGB01 option.

Static evidence: `0xF2` dual-link output setting; `0x121` option status; normal setting mode `1` = 1.5G YPbPr422 & Video and mode `4` = 3G YPbPr422 & Video. LUNA firmware includes a `1920X1080_50P_422YPBPR_3G_SINGLELINK` format label.

Real-camera diagnostics: 0x10 and 0x14 passed; subsequent 0x16, 0x17, 0x81, 0x82 passed (1 try / 1 success / result 0). This tests communication and signal-path health, not licensed formats.

Next: prove the complete chain from setting mode 4 to LUNA output configuration and verify menu-limitation dependencies without a flash test.
