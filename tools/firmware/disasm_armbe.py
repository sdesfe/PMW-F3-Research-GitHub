import sys,subprocess,tempfile
from pathlib import Path
b=Path('/mnt/data/f3_feature_scan/stock_unpacked.bin').read_bytes()
start=int(sys.argv[1],0);length=int(sys.argv[2],0) if len(sys.argv)>2 else 256
assert start%4==0
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'r.bin').write_bytes(b[start:start+length]);(p/'a.s').write_text('.syntax unified\n.arm\n.section .text,"ax",%progbits\n.global _start\n_start:\n.incbin "r.bin"\n')
 x=subprocess.run(['clang','-target','armebv7-none-eabi','-c','a.s','-o','a.o'],cwd=d,capture_output=True,text=True);assert x.returncode==0,x.stderr
 o=subprocess.run(['llvm-objdump','-d','--triple=armebv7-none-eabi','a.o'],cwd=d,capture_output=True,text=True)
 for line in o.stdout.splitlines():
  if ':' in line:
   a,z=line.split(':',1)
   try:addr=int(a.strip(),16)
   except ValueError:continue
   print(f'0x{start+addr:08x}: {z}')
