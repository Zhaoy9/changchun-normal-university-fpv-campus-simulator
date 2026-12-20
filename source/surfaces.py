"""Generate seamless surfaces. Only synthetic data, no source photography."""
import numpy as np
from PIL import Image
from pathlib import Path
dest=Path(__file__).resolve().parents[1]/'assets'/'textures'
rng=np.random.default_rng(47)
n=512
def noise(s,vertical=None):
 a=rng.normal(size=(vertical or s,s)).astype('f')
 return np.array(Image.fromarray(np.pad(a,1,mode='wrap')).resize((n,n),Image.Resampling.BICUBIC,box=(1,1,s+1,a.shape[0]+1)))
def tile(name,rgb,unit,freq,grain,relief,stagger=False):
 y,x=np.indices((n,n));u,v=freq
 rough=noise(512);middle=noise(124);low=noise(7)
 light=grain*(rough*.82+middle*.45+low*.17+noise(23)*.18)
 height=(rough*.35+middle*.56+noise(37)*.27)*relief
 if u:
  row=y*v//n;tx=(x+(row%2)*n//u//2*int(stagger))%n
  light+=rng.normal(size=(v,u))[row,tx*u//n]*4
  mask=np.minimum((tx*u)%n/u,((y*v)%n)/v)
  joint=np.clip(1-mask/(1.65 if name!='kiln' else 3.4),0,1)
  light-=joint*(33 if name!='kiln' else -49)
  height-=joint*min(.0055,unit/512*.65)
 if name=='asphalt':
  light+=np.maximum(rough-1.21,0)*15
 if name=='gneiss':
  light+=8*noise(5,39)
 if name=='alloy':
  light+=noise(13,512)*2.5
 if name=='pane':
  light+=3*noise(4,1)
  height+=.00024*noise(6)
 out=np.uint8(np.clip(np.array(rgb)+light[...,None],0,255))
 Image.fromarray(out).save(dest/(name+'-c.jpg'),quality=86)
 dx,dy=[(np.roll(height,1,i)-np.roll(height,-1,i))*n/(2*unit) for i in (1,0)]
 norm=np.stack([dx,-dy,np.ones_like(dx)],-1)
 norm/=np.linalg.norm(norm,axis=-1)[...,None]
 Image.fromarray(np.uint8(np.clip(norm*127+128,0,255))).save(dest/(name+'-n.jpg'),quality=90,subsampling=0)
for p in [
 ('ashlar',(211,205,194),4.8,(4,8),5,.00065),
 ('kiln',(153,89,62),1.92,(8,24),9,.00061,True),
 ('gneiss',(119,116,108),2.4,(3,6),13,.00073),
 ('asphalt',(89,91,93),3,(0,0),14,.0012),
 ('plaza',(194,187,173),4.8,(6,12),8,.0011,True),
 ('walk',(172,170,161),3.6,(6,6),9,.00094),
 ('alloy',(147,153,153),1,(0,0),2,.000051),
 ('pane',(58,85,93),2,(0,0),.4,.000004),
 ('stucco',(220,217,208),3,(0,0),5,.00053),
 ('graniteband',(126,130,126),4,(4,8),9,.00081),
 ('ash',(163,155,143),1,(0,0),9,.00018)
]:tile(*p)

