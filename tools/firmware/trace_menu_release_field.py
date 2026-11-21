"""Read-only: find Thumb PC literal loads of menu-control pointer and the code after those loads."""
from pathlib import Path
import hashlib
b=Path('/mnt/data/f3_feature_scan/stock_unpacked.bin').read_bytes()
assert hashlib.sha256(b).hexdigest()=='4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
ptr=bytes.fromhex('0c656c7c')
spots=[]; n=0
while True:
 z=b.find(ptr,n)
 if z<0:break
 spots.append(z);n=z+4
for literal in spots:
 refs=[]
 for at in range((max(0x1E83D44,literal-1024)+1)&~1,literal,2):
  instr=int.from_bytes(b[at:at+2],'big')
  if instr & 0xf800 != 0x4800:continue
  eff=((at+4)&~3)+4*(instr&0xff)
  if eff==literal:
   refs.append((at,(instr>>8)&7))
 print(f'literal {literal:08x}: '+', '.join(f'instruction 0x{a:08x},r{r}' for a,r in refs))
 for at,r in refs:
  print(f'   nearby bytes +0..+26: {b[at:at+26].hex(" ")}')
