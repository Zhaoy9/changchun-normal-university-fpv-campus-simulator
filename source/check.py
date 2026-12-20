import json,math,pathlib
from math import sin,cos,radians
L=json.loads(pathlib.Path(__file__).with_name('layout.json').read_text('utf8'))
def box(x,z,w,d,a):
 t=radians(a)
 return [(x+i*w*cos(t)/2+j*d*sin(t)/2,z-i*w*sin(t)/2+j*d*cos(t)/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def hits(A,B):
 for p in A,B:
  for (x,z),(u,v) in zip(p,p[1:]+p[:1]):
   s=[[i*(v-z)-j*(u-x) for i,j in b] for b in [A,B]]
   if max(s[0])<=min(s[1])+.0001 or max(s[1])<=min(s[0])+.0001:return False
 return True
obs=[(str(i)+n,box(x,z,w,d,a)) for i,(_,n,x,z,w,d,h,a) in enumerate(L['buildings'])]
(x,z),(w,d)=L['lake']['center'],L['lake']['radii']
obs+=[('湖岸',[(x+(w+3)*cos(i*.1),z+(d+3)*sin(i*.1))for i in range(63)])]
for k in 'court','field','smallSoccer','parking','plaza','quest':obs.append((k,box(*L[k],0)))
for i,x in enumerate(L['auxCourts']):obs.append(('东区球场'+str(i),box(*x,0)))
bad=[]
for i,(n,b) in enumerate(obs):
 for m,o in obs[:i]:
  if hits(b,o):bad.append([n,m])
 for j,(name,width,p) in enumerate(L['roads']+L['externalRoads']+L['links']+[['西区铁轨',3.73,L['railway']]]):
  for (x,z),(u,v) in zip(p,p[1:]):
   if hits(b,box((x+u)/2,(z+v)/2,math.hypot(x-u,z-v),width+(3 if width>4 else 0),-math.degrees(math.atan2(v-z,u-x)))):bad.append([n,j,name])
print(len(obs),'areas;',len(L['roads'])+len(L['externalRoads'])+len(L['links']),'roads and one railway;',len(bad),'overlaps',bad)
if bad:raise SystemExit(1)
