#!/usr/bin/env python3
"""Read-only Thumb direct BL callers in PMW-F3 v1.45 original unpacked firmware."""
from pathlib import Path
import hashlib
b=Path('/mnt/data/f3_feature_scan/stock_unpacked.bin').read_bytes()
assert hashlib.sha256(b).hexdigest()=='4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'

def callers(target):
  out=[]
  for at in range(0x01E83D44,0x020FD14C-3,2):
    a=int.from_bytes(b[at:at+2],'big');c=int.from_bytes(b[at+2:at+4],'big')
    if a&0xf800!=0xf000 or c&0xd000!=0xd000: continue
    s=(a>>10)&1;j1=(c>>13)&1;j2=(c>>11)&1
    imm=(s<<24)|((~(j1^s)&1)<<23)|((~(j2^s)&1)<<22)|((a&1023)<<12)|((c&2047)<<1)
    if s:imm-=1<<25
    tgt=at+4+imm
    if tgt==target:out.append(at)
  return out

for title,target in [
 ('CBK01 status reader',0x01ff88c0),
 ('setDualLinkLimitation',0x0200ae68),
 ('setOutputLimitation',0x0200b1ac),
 ('generic settings getter',0x0201c2ea),
 ('generic settings getter body',0x0201c170),
 ('MENU Version Limit Release? function',0x01f810b0),
 ('Menu option handler around key set',0x01f7d790),
 ('SUN LUNA SetDualLinkOutputSetting',0x01f20ff4),
]:
  cs=callers(target)
  print(f'{title} target=0x{target:x} count={len(cs)} callers='+', '.join(f'0x{x:08x}' for x in cs[:70]))
