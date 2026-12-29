from pathlib import Path
from math import *
import struct,ctypes as c

root=Path('Gargantua-Gravity/cursors')
def parse(b):
 for i in range(struct.unpack_from('<I',b,12)[0]):
  ty,s,o=struct.unpack_from('<III',b,16+12*i)
  w,h,x,y,ms=struct.unpack_from('<IIIII',b,o+16)
  yield s,x,y,ms,b[o+36:o+36+4*w*h]
def pack(*args):return struct.pack('<'+'I'*len(args),*args)
from art import precision as names
for n in names:
 hdr=bytearray(b'Xcur'+pack(16,65536,216));body=bytearray()
 for s,x,y,_,data in parse((root/n).read_bytes()):
  active=[]
  for i in range(0,len(data),4):
   b,g,r,a=data[i:i+4]
   if r<32 or r<a*.44:continue
   u=((i//4)%s+.5)*48/s-24;v=(i//4//s+.5)*48/s-24
   rad=hypot(u,v)
   if n in ('text','vertical-text'):rad=abs(v if n=='text' else u)
   if n=='col-resize' and abs(u)<5:rad=abs(v)
   if n=='row-resize' and abs(v)<5:rad=abs(u)
   active.append((i,b,g,r,a,rad))
  for k in range(36):
   sample=bytearray(data)
   for i,b,g,r,a,rho in active:
    # Inward stream with a luminous leading edge and a warm tail
    u=(k/36+(rho/26)**.78)%1
    peak=exp(-((u-.66)/.105)**2)
    tail=exp(-((u-.84)/.146)**2)
    core=exp(-(rho/5)**2)
    weight=.66 if n in ('text','vertical-text','crosshair') else .9
    heat=weight*(.61*tail+core*(.24+.12*cos(tau*k/36)))
    bright=weight*peak
    for j,val in enumerate((b,g,r)):
     col=val*(1-heat)+a*(.025,.36,1)[j]*heat
     sample[i+j]=min(a,round(col*(1-bright)+a*bright))
   hdr+=pack(0xfffd0002,s,16+12*216+len(body))
   body+=pack(36,0xfffd0002,s,1,s,s,x,y,80)+sample
 (root/n).write_bytes(hdr+body)

for row in Path(__file__).with_name('aliases.txt').read_text().splitlines():
 alias,target=row.split()
 link=root/alias
 if not link.is_symlink():link.symlink_to(target)
