#!/usr/bin/env python3
"""Read-only static cross-reference check: PMW-F3 v1.45 menu release vs software key execute.
Print only what is directly supported by original firmware bytes; no modifications.
"""
from pathlib import Path
import hashlib
B=Path('/mnt/data/f3_feature_scan/stock_unpacked.bin').read_bytes()
assert hashlib.sha256(B).hexdigest() == '4dacd15783c49df4d592cdffacce65733df4b1b5fb1058b98a90e7649b79fe59'
S,E=0x01E83D44,0x020FD14C

def u16(x):return int.from_bytes(B[x:x+2],'big')
def u32(x):return int.from_bytes(B[x:x+4],'big')
def blcallers(t):
 a=[]
 for pos in range(S,E-3,2):
  h1=u16(pos);h2=u16(pos+2)
  if h1&0xf800 != 0xf000 or h2&0xd000 != 0xd000:continue
  s=(h1>>10)&1;j1=(h2>>13)&1;j2=(h2>>11)&1
  imm=(s<<24)|((~(j1^s)&1)<<23)|((~(j2^s)&1)<<22)|((h1&1023)<<12)|((h2&2047)<<1)
  if s:imm -= 1<<25
  if pos+4+imm==t:a.append(pos)
 return a

base=0x0c656c7c
print('menu-control structure base RAM VA:',hex(base),'field +0xC:',hex(base+0xC))
for lab,pos,expected in [
 ('release ldr',[0x1f810b0,0x1f810b2],['4938','2000']),
 ('release str',[0x1f810b4,0x1f810b6],['b510','60c8']),
 ('reader ldr',[0x1f70296,0x1f70298],['48f1','68c0']),
 ('reader compare',[0x1f7029a,0x1f7029c],['2801','d006']),
]:
 got=[B[p:p+2].hex() for p in pos]
 assert got==expected,(lab,got,expected)
 print(lab,[(hex(p),v) for p,v in zip(pos,got)])
assert u32(0x01f81194)==base
assert u32(0x01f7065c)==base

print('\nDirect BL callers to menu state check 0x01f70248:',*[hex(x) for x in blcallers(0x01f70248)])
print('Direct BL callers to menurelease handler 0x01f810b0:',*[hex(x) for x in blcallers(0x01f810b0)])
print('Direct BL callers to CBK option read 0x01ff88c0:',*[hex(x) for x in blcallers(0x01ff88c0)])
print('CBK license check input at 0x02005D54–5E: ', B[0x02005D54:0x02005D62].hex(' '))

for name,needle in [
 ('debug command',b'menurelease\0'),
 ('debug command description',b'MENU Version Limit Gray Release\0'),
 ('software key execute status log',b'SYSSTATE_STATUS_TYPE_SXSKEY_EXECUTE'),
 ('registered option name',b'CBK-RGB01')
]:
 spots=[];i=S
 while True:
  x=B.find(needle,i,E)
  if x<0:break
  spots.append(x);i=x+1
 print(name,len(spots),'hits:',*[hex(x) for x in spots])

# Find exact references to 0x0C656C7C in code PC-relative LDR literal pools.
p=base.to_bytes(4,'big')
locations=[];at=S
while True:
 idx=B.find(p,at,E)
 if idx<0:break
 locations.append(idx);at=idx+4
print('\nmenu-structure base literal pool sites:',*[hex(v) for v in locations])
print('No test for dynamic indirect invocation or off-device execution is performed.')
