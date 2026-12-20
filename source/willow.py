from pathlib import Path
from PIL import Image,ImageDraw
import random,math
r=random.Random(514)
im=Image.new('RGBA',(256,512),(126,168,69,0));d=ImageDraw.Draw(im)
for k in range(12):
 u=r.uniform(13,245);a=r.uniform(0,4);length=r.randrange(336,515)
 def X(y):return u+9*math.sin(y*.016+a)
 d.line([(X(y),y) for y in range(0,length,4)],fill=(99,85,44,210),width=2)
 for y in range(r.randint(1,9),length,6):
  x=X(y);s=r.choice([-1,1]);dx=r.uniform(5,13)*s;h=r.uniform(22,46)
  b=r.uniform(.56,1.)
  d.polygon([(x,y),(x+dx*.51-2,y+h*.33),(x+dx,y+h),(x+dx*.51+3,y+h*.44)],fill=tuple(int(v*b) for v in [194,226,118])+(246,))
im.save(Path(__file__).resolve().parents[1]/'assets'/'textures'/'willow.png')
