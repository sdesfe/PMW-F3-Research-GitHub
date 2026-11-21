# Address / offset atlas

**Caution:** Not all values below are proven runtime addresses. Original static-analysis references often identify file offsets in a packed multi-component image. Confirm region mapping before patching.

| Address or offset | Label / use |
|---|---|
| `0x121` | CBK-RGB01 option-status ID |
| `0x122` | Another option-status ID, preserve |
| `0xF2` | Normal setting for dual-link output selection |
| `0x02005D4A` | Runtime selection guard (mode 4 candidate exception) |
| `0x01FD9526` | Saved-setting sanitization guard |
| `0x01FF8700` | Option transition guard |
| `0x01FEE458` | Additional startup/initialization guard region |
| `0x0201C2EA -> 0x0201C170` | Shared settings-getter path (prior static reconstruction) |
| `0x01FF88C0` | Shared option-status reader |
| `0x0200AE68` | `setDualLinkLimitation()` |
| `0x0200B1AC` | `setOutputLimitation()` |
| `0x01F810B0` | `menurelease` handler |
| `0x0C656C88` | Menu-state field written by `menurelease` |
| `0x01F70248` | Menu-result/decision function |
| `0x01F70296` | Reads menu-state field |
| `0x01F20FF4` | `IMGPRO_LUNA_SetDualLinkOutputSetting` |
| `0x00B87036` | Component 3 SUN-side format serializer (tentative mapping) |
| `0x00C48994..0x00C48B2E` | Component 3 LUNA terminal format conversion range |
| `0x00C48D78` | `LunaDualLinkHandler::outputOnOff` |

No wire-level SUN-LUNA command capture or bus voltage/pinout has been established.
