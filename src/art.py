from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import *
import os,subprocess,sys
from pathlib import Path
roles="""default pointer help context-menu progress wait
text vertical-text crosshair cell zoom-in zoom-out
grab grabbing move copy alias dnd-ask
no-drop not-allowed all-scroll all-resize col-resize row-resize
n-resize e-resize s-resize w-resize ew-resize ns-resize
nw-resize ne-resize se-resize sw-resize nwse-resize nesw-resize""".split()
S=4
black='#090712';white='#ffe3a0';gold='#ffb132';red='#ff5142'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',58)
def xy(x,y):return round(S*x),round(S*y)
def box(x,y,r):return (*xy(x-r,y-r),*xy(x+r,y+r))
def dot(x,y,r,c):d.ellipse(box(x,y,r),c)
def line(p,c,w):d.line([xy(*v) for v in p],c,round(w*S),joint='curve')
def edge(p,w=2,c=white):
 line(p,black,w+2.6);line(p,c,w)
def shape(p):
 d.polygon([xy(*v) for v in p],black);line(p+[p[0]],black,5);line(p+[p[0]],white,2)
import ctypes as ct
from functools import lru_cache
shader=ct.CDLL('./disk.so').draw
@lru_cache(None)
def light(r,phase,tilt):
 side=round(2.5*r*S);buf=ct.create_string_buffer(side*side*4)
 shader(buf,side,*map(ct.c_double,(r*S,phase,tilt)))
 return Image.frombytes('RGBA',(side,side),buf.raw)
def disk(x,y,r,phase,tilt=-.29):
 b=light(r,phase,tilt)
 im.alpha_composite(b,(x*S-b.width//2,y*S-b.height//2))
def delay(n):return 40 if n in ('progress','wait') else 80
def frames(n):return 36
def warning(x,y,r,p):
 for j in range(3):
  a=degrees(p)+120*j+12*sin(p*2+j)
  d.arc(box(x,y,r),a,a+35+15*cos(p+j),'#ffb18b',8)
  d.arc(box(x,y,r-2.7+.45*sin(p*3+j)),a-34,a+35,'#d44722',4)

def render(n,k):
 global im,d
 im=Image.new('RGBA',(192,192));d=ImageDraw.Draw(im);p=tau*k/36
 hot=(24,24)
 if n in ('wait','progress'):p-=.54*sin(p)
 if n in ('default','progress','pointer'):
  disk(26,27,21,p,-.29)
  if n=='progress':
   d.arc(box(26,27,18),degrees(p),degrees(p)+116,gold,8)
   d.arc(box(26,27,18),degrees(p)+180,degrees(p)+212,white,6)
  if n=='pointer':
   hot=(7,3)
   shape([(5,14),(5,5),(6,3),(8,3),(9,5),(9,10),(12,10),(12,12),(15,12),(15,14),(18,14),(18,19),(15,23),(8,23),(2.5,15),(3,13)])
   line([(10,11),(10,15)],gold,1)
  else:
   hot=(3,3)
   shape([(3,3),(4,20),(9,15),(13,21),(16,19),(12,13),(19,13)])
 elif n in 'help context-menu copy alias dnd-ask no-drop'.split():
  hot=(3,7)
  shape([(3,7),(4,26),(10,20),(14,27),(18,25),(13,18),(21,18)])
  x=y=31;col=red if n=='no-drop' else gold
  dot(x,y,15,black)
  d.arc(box(x,y,13),0,360,col,6)
  if n=='copy':
   for phase in [p,p+pi]:
    cx=31+9.7*cos(phase);cy=31+9.7*sin(phase)
    dot(cx,cy,3.4,black);dot(cx,cy,2.65,gold if phase==p else white);dot(cx,cy,1.55,black)
   for u,v in [(1,0),(0,1)]:line([(31-5*u,31-5*v),(31+5*u,31+5*v)],white,2.6)
  if n=='alias':
   a=p-.58*sin(p)
   for j in range(12):
    t=a-.072*j
    dot(31+10*cos(t),31+10*sin(t),1.65-.1*j,white if j<3 else gold)
   line([(25,36),(25,31),(36,31)],white,2.3);line([(31,26),(36,31),(31,36)],white,2.3)
  if n in ('help','dnd-ask'):
   for j in range(2):
    a=degrees(p)+180*j
    d.arc(box(31,31,10.6),a,a+78,white if not j else gold,5)
   d.text(xy(x,y),'?',white,ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',68),anchor='mm')
   if n=='dnd-ask':line([(8,15),(10,17),(12,15)],gold,1.5)
  if n=='context-menu':
   for j in [-1,0,1]:
    w=7-1.6*cos(p+j*.6)
    line([(31-w,31+5*j),(31+w,31+5*j)],white if j else gold,2.2)
   d.arc(box(31,31,13),degrees(p),degrees(p)+80,white,6)
  if n=='no-drop':
   warning(31,31,13,p)
   line([(22,22),(40,40)],red,3)
 elif n in ['grab','grabbing']:
  h={'pointer':[4,16,18,21],'grab':[8,5,8,12],'grabbing':[16,14,15,17]}[n]
  hot=(14,4) if n=='pointer' else (24,24)
  q=[(11,25)]
  for j,v in enumerate(h):
   x=11+7*j;q.extend([(x,v+2),(x+2,v),(x+5,v),(x+7,v+2),(x+7,21 if j<3 else 32)])
  shape(q+[(34,42),(16,42),(3,25),(4,22),(7,21)])
  if n=='grab':
   disk(25,30,9+2.4*cos(p),p)
  else:
   disk(25,31,7+.9*cos(2*p),2*p,-.06)
   for j in [0,180]:
    a=degrees(p)+j
    d.arc(box(25,31,8+.5*sin(p*2)),a,a+68,gold,4)
 elif n=='wait':
  hot=(24,21)
  disk(24,21,22,p,-.34+.13*sin(p))
  d.arc(box(24,21,18),degrees(p),degrees(p)+105,gold,8)
  d.arc(box(24,21,18),degrees(p)+180,degrees(p)+220,white,6)
 elif n in ('text','vertical-text'):
  def tr(x,y):return (x,y) if n=='text' else (y,x)
  for pts in [[(24,6),(24,42)],[(17,6),(31,6)],[(17,42),(31,42)]]:
   edge([tr(*v) for v in pts],1.8,white)
 elif n in ('crosshair','cell'):
  for j in range(4):
   u,v=cos(j*pi/2),sin(j*pi/2)
   edge([(24+u*r,24+v*r) for r in (5 if n=='crosshair' else 0,20)],2 if n=='crosshair' else 4)
  if n=='cell':dot(24,24,3.5,white);line([(24,9),(24,39)],white,4);line([(9,24),(39,24)],white,4)
 elif n.startswith('zoom'):
  hot=(18,18);edge([(28,28),(43,43)],5)
  dot(18,18,16,black);d.arc(box(18,18,14),0,360,white,8)
  for j in range(2):
   q=(k/36+j*.5)%1
   if n=='zoom-out':q=1-q
   rr=3+8.7*q
   col=(int(9+246*sin(pi*q)),int(7+152*sin(pi*q)),int(18+27*sin(pi*q)))
   d.arc(box(18,18,rr),0,360,col,5)
  line([(10,18),(26,18)],white,3)
  if n=='zoom-in':line([(18,10),(18,26)],white,3)
 elif n=='not-allowed':
  d.arc(box(24,24,20),0,360,black,22);d.arc(box(24,24,20),0,360,red,12)
  warning(24,24,20,p)
  edge([(10,10),(38,38)],3,red)
 else:
  key=n.split('-')[0]
  angles={'e':[0],'se':[1],'s':[2],'sw':[3],'w':[4],'nw':[5],'n':[6],'ne':[7],'ew':[0,4],'ns':[2,6],'nwse':[1,5],'nesw':[3,7],'col':[0,4],'row':[2,6]}
  dirs=angles.get(key,[0,2,4,6])
  if key in ('col','row'):
   for b in [21,27]:edge([(b,8),(b,40)] if key=='col' else [(8,b),(40,b)],1.6,gold)
  for j in dirs:
   a=j*pi/4;u,v=cos(a),sin(a)
   def pt(r,t=0):return (24+r*u-t*v,24+r*v+t*u)
   start=-15 if len(dirs)==1 else (7 if key in ('col','row','all') else -1)
   if len(dirs)==2 and key not in ('col','row'):
    if j==dirs[0]:edge([pt(-20),pt(20)],2.4,white)
   else:edge([pt(start),pt(20)],2.4,white)
   edge([pt(14,-6),pt(20),pt(14,6)],2.5,gold if n=='all-resize' else '#ffcf70')
  if n=='all-scroll':
   dot(24,24,5,black);dot(24,24,3,gold)
  if n=='move':
   line([(24,19),(24,29)],white,2.4)
   line([(19,24),(29,24)],white,2.4)
 return im,hot
sizes=[24,32,40,48,64,96]
root=Path('Gargantua-Gravity/cursors');root.mkdir(exist_ok=True,parents=True)
(root.parent/'index.theme').write_text('[Icon Theme]\nName=Gargantua-Gravity\nComment=Amber light around a black hole\nInherits=Adwaita\n')
precision=roles[6:10]+["move"]+roles[20:]
def build():
 for n in roles:
  lines=[]
  for k in range(1 if n in precision else frames(n)):
   im,hot=render(n,k)
   for s in sizes:
    f=f'{s}_{k}.png';im.resize((s,s),Image.Resampling.LANCZOS).save(f,compress_level=1)
    x,y=[round(v*s/48) for v in hot];lines.append(f'{s} {x} {y} {f} {delay(n)}\n')
  Path('cfg').write_text(''.join(sorted(lines,key=lambda l:int(l.split()[0]))))
  subprocess.run(['xcursorgen','cfg',root/n],check=True)

if __name__ == '__main__':
 build()
