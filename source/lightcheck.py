"""Paired display-space luma for material patches, excluding fixtures. Not lux."""
from PIL import Image
import numpy as np,json
from pathlib import Path
c=Path(__file__).resolve().parents[1]/'comparison'
result={}
for name,cam,rect in [('sidewalk','curb',(345,409,503,540)),('road','curb',(710,405,860,503)),('left','leftDeck',(539,468,613,603)),('right','rightDeck',(539,468,613,603))]:
 def y(post):
  im=Image.open(c/f'new-{cam}{post}.png').convert('RGB')
  return np.asarray(im.crop(rect),float)@np.array([.2126,.7152,.0722])
 off,on=y('NoSpill'),y('Night')
 delta=float((on-off).mean())
 result[name]=dict(box=rect,off=round(float(off.mean()),2),on=round(float(on.mean()),2),delta=round(delta,2))
 print(name,result[name])
 assert (np.abs(on-off).mean()<1 if name=='right' else delta>10)
(c/'illumination.json').write_text(json.dumps(result,indent=2),'utf8')
