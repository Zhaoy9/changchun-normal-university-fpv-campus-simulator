"""Original tiling PBR colour maps, architectural glazing and foliage cutouts."""
import numpy as np, random, math
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'assets'/'textures'
out.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(543)
random.seed(73)
def noise(n,s):
 a=rng.standard_normal((s,s)).astype('f')
 return np.asarray(Image.fromarray(a).resize((n,n),Image.Resampling.BICUBIC))
def surface(name,base,N,amps,lines=None):
 f=sum(amp*noise(N,s) for s,amp in amps)
 a=f[:,:,None]+np.array(base)
 if lines:
  h,w,depth=lines
  for j in range(0,N,h):
   for i in range(0,N,w):
    a[j:j+h,i:i+w]+=rng.normal(0,3)
  a[::h]-=depth;a[:,::w]-=depth
  a[1::h]+=9;a[:,1::w]+=9
 img=Image.fromarray(np.uint8(a.clip(0,255)))
 img.save(out/(name+'.jpg'),quality=89)
surface('limestone',[213,205,189],512,[(512,6),(22,3),(5,2)],(48,80,27))
surface('stone',[156,147,136],512,[(512,15),(30,9),(7,6)],(64,128,49))
surface('paving',[182,175,164],512,[(512,8),(21,4)],(32,64,40))
surface('road',[91,94,96],512,[(512,13),(128,2),(7,3)])
surface('grass',[120,144,70],1024,[(1024,19),(310,10),(60,5),(16,6),(6,9)])
surface('bark',[98,78,58],256,[(256,10),(40,10)])
for style,base in [('windows',(48,84,106)),('curtain',(45,116,133)),('warm',(69,93,102))]:
 image=Image.new('RGB',(256,256));d=ImageDraw.Draw(image)
 for j in range(256):
  v=35*(1-j/255)+5*math.sin(j*.13)
  d.line((0,j,256,j),tuple(int(c+v) for c in base))
 for x in [0,84,170,254]:
  d.rectangle((x-3,0,x+4,255),'#b5c1c1' if style!='curtain' else '#4b656d')
  d.line((x+5,0,x+5,255),'#223f4a',2)
 if style!='curtain':
  d.polygon([(7,0),(27,2),(18,126),(45,251),(7,251)],'#9daaa9')
  d.polygon([(197,4),(250,2),(250,254),(229,252),(244,112)],'#9caaaa')
 for y in [2,67,251]:
  d.rectangle((0,y-3,255,y+3),'#c2c8c4' if style!='curtain' else '#365663')
  d.line((0,y+4,255,y+4),'#273844',2)
 image.save(out/(style+'.png'))
def foliage(needle):
 im=Image.new('RGBA',(512,512),(85,114,38,0));d=ImageDraw.Draw(im)
 def stem(x,y,ang,size,n):
  a,b=x+size*math.cos(ang),y+size*math.sin(ang)
  d.line((x,y,a,b),(89,82,44,255),width=max(1,n*2))
  if n:
   for f,g in [(1,.02),(.88,-.64),(.73,.68),(.48,-.96),(.32,.96)]:
    stem(x+(a-x)*f,y+(b-y)*f,ang+g+random.uniform(-.22,.22),size*random.uniform(.47,.68),n-1)
  else:
   for k in range(10 if needle else 6):
    t=random.random();u=x+t*(a-x);v=y+t*(b-y);theta=ang+random.uniform(-1.1,1.1);s=random.uniform(10,26)
    dx=s*math.cos(theta);dy=s*math.sin(theta);w=.13 if needle else .42
    value=random.uniform(.60,1.22)*(1.04-v/1500)
    d.polygon([(u,v),(u+dx*.5-dy*w,v+dy*.5+dx*w),(u+dx,v+dy),(u+dx*.5+dy*w,v+dy*.5-dx*w)],tuple(int(min(255,c*value)) for c in (203,220,166))+(255,))
 stem(256,500,-1.57,179 if needle else 158,4)
 im.save(out/('pine.png' if needle else 'leaf.png'))
foliage(False);foliage(True)
def plaque(name,label,w,h,bg,ink,size,sub=''):
 im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
 f=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',size)
 d.multiline_text((w/2,h*(.41 if sub else .5)),label,ink,f,anchor='mm',align='center',stroke_width=max(1,size//68),spacing=size//12)
 if sub:d.text((w/2,h*.81),sub,ink,ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',int(h*.124)),anchor='mm')
 im.save(out/(name+'.png'))
plaque('gate','长 春 师 范 大 学',1024,320,'#efe4ca','#272423',106,'CHANGCHUN    NORMAL    UNIVERSITY')
plaque('art','美\n术\n学\n院',128,512,'#d2c8b9','#423e39',94)
plaque('motto','教育是振兴民族的基石\n教师是振兴教育的希望',1024,384,'#cec8ba','#ab3524',82)
plaque('rock','思\n师',128,256,'#b99672','#a32116',101)
plaque('sign','←  图书馆    体育馆  ↑',512,96,'#215556','white',35)

