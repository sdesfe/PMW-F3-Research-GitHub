from pathlib import Path
import hashlib,struct,zlib,re
from cryptography.hazmat.decrepit.ciphers.algorithms import TripleDES
from cryptography.hazmat.primitives.ciphers import Cipher,modes
p=Path('/mnt/data/PMW-F3_1.45_2181-SxS.f.bin').read_bytes()
assert hashlib.md5(p[:-16]).digest()==p[-16:]
v=struct.unpack_from('>I',p)[0];print('Version',v,'Package bytes',len(p))
table=p[76:1100]
h=0
for c in f'{v:04d}'.encode('ascii'):
 h=((h<<4)+c)&0xffffffff
 g=h&0xf0000000
 if g: h^=((g if g<0x80000000 else g-0x100000000)>>24)&0xffffffff
 h&=~g&0xffffffff
st=h&65535;key=bytearray()
for _ in range(8):
 low=st&1
 st=((st>>1)|(low<<15))^(0x3400 if low else 0)
 key.append(table[st&1023]^(st&255))
c=Cipher(TripleDES(bytes(key)),modes.CBC(bytes(key))).decryptor()
d=c.update(p[1100:-16])+c.finalize()
assert d[-d[-1]:]==bytes([d[-1]])*d[-1]
b=zlib.decompress(d[:-d[-1]],31)
assert hashlib.md5(b[:-16]).digest()==b[-16:]
print('Inner',len(b),'SHA256',hashlib.sha256(b).hexdigest());Path('/mnt/data/f3_feature_scan/stock_unpacked.bin').write_bytes(b)
patch=Path('/mnt/data/f3_verify/PMW-F3_v145_3G_mode4_12byte_experiment.f.bin.NOFLASH').read_bytes()
try:
 dec=Cipher(TripleDES(bytes(key)),modes.CBC(bytes(key))).decryptor();pd=dec.update(patch[1100:-16])+dec.finalize();pb=zlib.decompress(pd[:-pd[-1]],31)
 Path('/mnt/data/f3_feature_scan/patched_unpacked.bin').write_bytes(pb)
 print('Patched',len(pb),'SHA256',hashlib.sha256(pb).hexdigest());diff=[i for i,(x,y) in enumerate(zip(b[:-16],pb[:-16])) if x!=y]; print('Code changes',len(diff),[hex(x) for x in diff])
except Exception as e: print('candidate decode failed',type(e),e)
terms=('RGB','SLOG','S-LOG','S-Log','S-Log EI','MLUT','LUT','Wi-Fi','wifi','Option','CBK','3G','DualLink','Dual-Link')
for match in re.finditer(rb'[\x20-\x7e]{5,}',b):
 s=match.group().decode('ascii','replace')
 if any(x.lower() in s.lower() for x in terms) and 0x1e83d44<=match.start()<=0x20fd14c:
  print(f'{match.start():08x}: {s[:125]}')
