from PIL import Image, ImageDraw, ImageFont
import struct,math,json
from pathlib import Path
root=Path("build/Gargantua-Gravity/cursors")
roles='''default pointer progress wait help context-menu
text vertical-text crosshair cell zoom-in zoom-out
grab grabbing move copy alias dnd-ask
no-drop not-allowed all-scroll all-resize col-resize row-resize
n-resize e-resize s-resize w-resize ew-resize ns-resize
nw-resize ne-resize se-resize sw-resize nwse-resize nesw-resize'''.split()
labels='Arrow|Link|Progress|Busy|Help|Menu|Text|Vertical text|Crosshair|Cell|Zoom in|Zoom out|Grab|Grabbing|Move|Copy|Create link|Ask on drop|No drop|Not allowed|Scroll|Resize all|Column|Row|North|East|South|West|Horizontal|Vertical|Northwest|Northeast|Southeast|Southwest|NW – SE|NE – SW'.split('|')
assert set(roles)=={f.name for f in root.iterdir() if not f.is_symlink()}
def read(n,size):
 b=(root/n).read_bytes();arr=[]
 for i in range(struct.unpack_from('<I',b,12)[0]):
  _,s,o=struct.unpack_from('<III',b,16+i*12)
  if s!=size:continue
  w,h,x,y,ms=struct.unpack_from('<IIIII',b,o+16)
  img=Image.frombytes('RGBA',(w,h),b[o+36:o+36+w*h*4],'raw','BGRa')
  arr.extend([(img,x,y)]*max(1,ms//40))
 return arr
def font(size,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
def save(name,seq):
 pal=seq[0].quantize(255)
 arr=[i.quantize(palette=pal,dither=0) for i in seq]
 arr[0].save(name+'.gif',save_all=True,append_images=arr[1:],loop=0,duration=40,optimize=False,disposal=1)
base=Image.new('RGB',(1080,1056),'#10131c');d=ImageDraw.Draw(base)
icons=[read(n,96) for n in roles]
print([len(a) for a in icons])
for i,label in enumerate(labels):
 x=i%6*180;y=i//6*176
 if (i%6+i//6)%2:d.rectangle((x,y,x+179,y+175),'#191d29')
 d.text((x+90,y+125),label,font=font(18,True),anchor='mm',fill='#ffda90' if i<4 else '#f4f2ed')
 d.text((x+90,y+150),roles[i],font=font(14),anchor='mm',fill='#a7aec1')
seq=[]
for t in range(1):
 a=base.copy()
 for i,frames in enumerate(icons):
  im=frames[t%len(frames)][0];a.paste(im,(i%6*180+42,i//6*176+11),im)
 seq.append(a)
seq[0].save('assets/roles.png')
seq=[]
for t in range(72):
 a=Image.new('RGB',(640,144),'#141924')
 for i,name in enumerate(['default','pointer','grab','copy','zoom-in','wait']):
  b=icons[roles.index(name)][t%len(icons[roles.index(name)])][0]
  a.paste(b,(6+105*i,5),b)
  ImageDraw.Draw(a).text((54+105*i,118),['Arrow','Link','Grab','Copy','Zoom','Busy'][i],font=font(15),anchor='mm',fill='#efdcba')
 seq.append(a)
save('assets/Gravity-detail',seq)
