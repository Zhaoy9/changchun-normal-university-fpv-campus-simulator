"""Source footprint controls and site-specific forms, metres. Unverified elevations are approximations."""
def inside(poly,x,z):
 hit=False
 for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
  if (b>z)!=(d>z) and x<a+(c-a)*(z-b)/(d-b):hit=not hit
 return hit
def patch(m,pts,y):
 import mathutils
 verts=[Vector((x,-z,0)) for x,z in pts]
 for indices in mathutils.geometry.tessellate_polygon([verts]):
  tri=[pts[i] for i in indices]
  a,b,c=tri
  if (b[0]-a[0])*(c[1]-a[1])>(c[0]-a[0])*(b[1]-a[1]):tri.reverse()
  face(m,[(x,y,z) for x,z in tri])
def pond(t,margin=0):
 # Ray / scanned segment intersection. Use identical 96 samples for water, kerb and path.
 cx,cz=L['lake']['center'];r=L['lake']['radii']
 dx=r[0]*cos(t);dz=r[1]*sin(t)
 n=hypot(dx,dz);dx/=n;dz/=n
 pts=L['lake']['shore'];hits=[]
 for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1]):
  ax=u-x;az=v-z;det=dx*az-dz*ax
  if abs(det)<1e-7:continue
  h=((x-cx)*az-(z-cz)*ax)/det
  j=(dz*(x-cx)-dx*(z-cz))/det
  if h>0 and -.00001<=j<=1.00001:hits.append(h)
 d=min(hits)+margin
 return dx*d,dz*d
def hall():
 # Distinct auditorium: transverse lobby on NW face, pitched long-span roof, higher stage end.
 box('stone',0,.51,0,35.7,1.02,36.5)
 box('brickred',0,4.35,-12,35.42,8.42,12.28)
 box('brickred',0,4.71,5.76,30.68,9.31,24.58)
 box('limestone',0,6.38,13.36,26.24,12.48,9.68)
 box('roof',0,12.74,13.36,26.69,.35,10.16)
 for s in (-1,1):
  a=-s*.157
  for j in range(12 if s==1 else 0):
   u=(j+.5)*1.52-9.12
   # slab falls away from central transverse ridge
   box('roof' if j%3 else 'silver',0,9.35+(9.12-abs(u))*.168,-.16+u,31.22,.34,1.56)
  for j in range(10):
   z=-6.55+2.48*j
   box('stonework',15.43*s,4.77,z,.52,9.38,.41)
   if j<6:panel('windows',s*15.39,6,z+1.1,1.36,3.62,s*pi/2)
  for j in range(12 if s==1 else 0):
   z=-18.33+j
   box('silver',0,8.57+.16*min(j,11-j),z,36.11,.225,1.055)
  for j in range(3):box('stonework',s*(12.4+j*2.14),4.34,-18.23,.57,8.49,.48)
  panel('curtain',s*13.86,4.97,-18.174,6.73,5.35,pi,4,2)
 box('roof',0,5.16,-18.56,21.92,.35,2.2)
 for j in range(-3,4):
  panel('curtain',j*3,2.56,-18.21,2.86,4.08,pi,2,1)
  box('silver',j*3,2.59,-18.33,.072,4.06,.139)
 for j in range(4):
  h=.132*(j+1);box('stonework',0,h/2,-19.69+.394*j,22,h,.399)
 finish('buildings','auditorium')
def exterior():
 for kind,c in [('winterTwig','5c4933')]:
  mat(kind,c)
 mat('TerrainGrass',tex='grass.jpg',rough=.93)
 mat('CompactGravel','867d72',rough=.95)
 mat('LooseGravel','9b9080',rough=.96)
 # Constrained triangles follow the campus boundary and leave the lake and its bank open.
 from mathutils.geometry import delaunay_2d_cdt
 boundary=L['boundary'][:-1]
 x0,z0=L['lake']['center']
 bank=[(x0+x,z0+z) for x,z in (pond(i*pi/48,4.6) for i in range(96))]
 points=boundary+bank
 segments=[]
 for offset,count in [(0,len(boundary)),(len(boundary),len(bank))]:
  segments.extend((offset+i,offset+(i+1)%count) for i in range(count))
 vertices,_,triangles,*_=delaunay_2d_cdt([Vector(p) for p in points],segments,[],0,1e-5)
 for indices in triangles:
  tri=[tuple(vertices[i]) for i in indices]
  x,z=(sum(p[i] for p in tri)/3 for i in range(2))
  if inside(boundary,x,z) and not inside(bank,x,z):
   a,b,c=tri
   if (b[0]-a[0])*(c[1]-a[1])>(c[0]-a[0])*(b[1]-a[1]):tri.reverse()
   face('road',[(x,.002,z) for x,z in tri])
 for p in L['greenAreas']:patch('grass',p,.004)
 for k,p in L['hardscape']:patch('road' if k!='bare' else 'LooseGravel',p,.012)
 x,z,w,d=L['plaza']
 # One flush asphalt finish right up to the tower apron, no stacked parking overlays.
 flat('road',x,.092,z,w,d,w/6,d/6)
 front=z+d*.5
 flat('road',x,.092,(front-13.5)*.5,72,-13.5-front,12,1)
 # observed parking rows, no guessed cars or permanent barriers
 for x,z,steps in [(168,-180,7),(168,-168,7),(-74,-58,10)]:
  for j in range(steps+1):flat('line',x+j*2.68,.077,z,.092,5.2)
  flat('line',x+steps*1.34,.079,z-2.6,steps*2.68,.086)
 for n,(x,z,a) in enumerate(L['lakeSeats']):
  # Non-surveyed seat bays, groupings are configurable, never procedural spacing.
  box('stonework',x,.184,z,2.43,.37,1.03,a)
  for j in range(5):box('wood',x+sin(a)*(j-2)*.114,.64,z+cos(a)*(j-2)*.114,1.94,.079,.104,a)
  for j in [-1,1]:
   X=x+cos(a)*j*.74;Z=z-sin(a)*j*.74
   box('metal',X,.32,Z,.093,.632,.48,a)
   box('metal',X-sin(a)*.23,.79,Z-cos(a)*.23,.071,.71,.072,a)
  for y in [.87,1.06]:box('wood',x-sin(a)*.24,y,z-cos(a)*.24,1.94,.158,.07,a)
def willow(name,n):
 rng=random.Random(17+n);H=[8.4,9.8,7.8][n]
 branch('bark',(0,0,0),(.22,H*.43,.12),.26,.181,n=9)
 for j in range(11):
  t=j*2.397+n;l=rng.uniform(1.54,3.25);Y=H*rng.uniform(.67,1)
  a=(.22,H*.38,.12);b=(l*.54*cos(t),Y*.92,l*.54*sin(t));c=(l*cos(t),Y,l*sin(t))
  branch('bark',a,b,.11,.068,6);branch('bark',b,c,.066,.025,5)
  for k in range(9):
   f=t+rng.uniform(-.48,.48);r=l*rng.uniform(.71,1.26)
   length=min(rng.uniform(2.42,min(6.2,Y-1.03)),Y-3.94)
   origin=(r*cos(f),Y-rng.random()*.48,r*sin(f))
   if k%3==0:branch('winterTwig',c,origin,.028,.012,4)
   for side in range(3):
    p=side/3;q=(side+1)/3
    def point(v):return (origin[0]+cos(f)*(.55*v+.28*sin(v*pi)),origin[1]-length*v,origin[2]+sin(f)*(.85*v+.23*sin(v*pi)))
    u=point(p);v=point(q);A=f+k*.94;w=.59-.22*p
    def edge(P,s):return (P[0]+cos(A)*s*w,P[1],P[2]+sin(A)*s*w)
    face('willow',[edge(v,-1),edge(v,1),edge(u,1),edge(u,-1)])
    if k%3==0:branch('winterTwig',u,v,.014,.009,3)
 flush(name);assets[name]=list(parts);parts.clear()

