# Open questions

1. Does grey-out state depend exclusively on `0x121`, or on additional version/format restrictions?
2. What code consumes `SXSKEY_EXECUTE` and when does it persist an option-status update?
3. Does `menurelease` influence CBK-RGB01 menu entries or only version restrictions?
4. Which configuration bytes are sent from SUN to LUNA for working 1.5G and restricted 3G requests?
5. Are `0x0209C31A` and adjacent bytes ever executable? Prior investigation suggests string/rodata, so do not use as a code cave.
6. Which runtime memory map maps the unpacked file to loaded executable addresses?
7. What downstream entitlement or FPGA configuration checks remain after mode validation?
8. How can a non-flash, reversible test be designed and validated before any camera modification?
