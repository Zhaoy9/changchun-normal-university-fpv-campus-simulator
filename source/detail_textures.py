"""Texture sources specific to the calibrated Changji scene. No photographic textures."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import random,math
dest=Path(__file__).resolve().parents[1]/'assets'/'textures'
dest.mkdir(exist_ok=True,parents=True)
r=np.random.default_rng(511)
def noise(n,m=None):
 a=r.standard_normal((n,m or n)).astype('f')
 return np.asarray(Image.fromarray(a).resize((512,512),Image.Resampling.BICUBIC))
def baked(name,base,disturb):
 img=Image.fromarray(np.uint8((np.array(base)[None,None,:]+disturb[:,:,None]).clip(0,255)))
 img.save(dest/(name+'.jpg'),quality=90)
grain=noise(512)*12+noise(110)*4
baked('shale',(157,117,85),grain*1.45+noise(9,5)*14+noise(31,7)*11+noise(86,23)*7+np.sin(noise(6)*4+np.indices((512,512))[0]*.15)*7)
baked('stonework',(206,201,189),grain*.7+noise(42)*3+noise(8)*5)
baked('barkgrain',(88,74,60),grain+noise(19,109)*15+noise(5,70)*12)
for name,base,w,h in [('granite',(189,186,171),64,32),('bluestone',(132,135,130),64,32),('brickred',(156,105,79),64,16),('roofing',(141,60,39),16,32),('gravel',(106,99,90),8,9),('cream',(218,216,209),32,32)]:
 field=grain*(1.6 if name=='gravel' else .7)+noise(9)*3
 if name=='gravel':field+=noise(96)*17
 else:
  for j in range(0,512,h):
   shift=w//2 if j%(h*2) and name=='brickred' else 0
   for i in range(-shift,512,w):
    field[j:j+h,max(i,0):i+w]+=r.uniform(-7,7)
    if i>=0:
     field[j:j+h,i]-=33
     field[j:j+h,i+1]+=14
  field[::h]-=25;field[1::h]+=9
 baked(name,base,field)
for key,cn,en in [('oldlib','图 书 馆','LIBRARY'),('shangde','尚 德 广 场','SHANGDE  SQUARE'),('lakeSign','翠 柳 湖','CUILIU  LAKE')]:
 bg='#305353' if key!='oldlib' else '#8b4936'
 im=Image.new('RGB',(768,234),bg);d=ImageDraw.Draw(im)
 d.rounded_rectangle((8,8,759,225),12,outline='#e4cf9a',width=3)
 d.text((384,90),cn,font=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',105),anchor='mm',fill='#fff6d7',stroke_width=2)
 d.text((384,180),en,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',32),anchor='mm',fill='#f0dfa9')
 im.save(dest/(key+'.png'))
random.seed(713)
def canopy(pine=False):
 n=768;im=Image.new('RGBA',(n,n),(133,161,91,0));d=ImageDraw.Draw(im)
 S=math.sin;C=math.cos;R=random.uniform
 def shoot(x,y,angle,dist,l,light):
  a=x+C(angle)*dist;b=y+S(angle)*dist
  d.line([(x,y),(a,b)],fill=(107,89,57,255),width=max(1,l*l//2))
  if l>0:
   for j in range(5):
    u=.96-j*.156;inc=(R(.47,1.08) if j%2==0 else -R(.47,1.08)) if j else R(-.18,.18)
    shoot(x+u*(a-x),y+u*(b-y),angle+inc,dist*R(.52,.69),l-1,light*R(.91,1.1))
  else:
   for j in range(12 if pine else 9):
    u=R(.1,1.3);X=x+u*(a-x);Y=y+u*(b-y);t=angle+R(-1.4,1.4);w=R(10,31);dx,dy=C(t)*w,S(t)*w;f=.066 if pine else R(.18,.36)
    val=min(1.1,light*R(.59,1.25)*(1.14-Y/1950))
    d.polygon([(X,Y),(X+dx*.39+dy*f,Y+dy*.39-dx*f),(X+dx*.75+dy*f*.85,Y+dy*.75-dx*f*.85),(X+dx,Y+dy),(X+dx*.58-dy*f,Y+dy*.58+dx*f)],fill=tuple(int(k*val) for k in (209,228,163))+(255,))
 shoot(n*.5,n-2,-1.57,241 if pine else 211,4,1)
 if not pine:
  for sign in [-1,1]:shoot(n*.5,n-110,-1.57+sign*.93,165,3,1)
 im.save(dest/('needle.png' if pine else 'spray.png'))
canopy();canopy(True)

