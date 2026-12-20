"""Blender 5.3 • run with --background --factory-startup --python-exit-code 1 -P build.py"""
import bpy,json,random,math,pathlib,collections,sys
from math import sin,cos,pi,sqrt,atan2,hypot,radians
from mathutils import Vector
root=pathlib.Path(__file__).resolve().parents[1];T=root/'assets'/'textures'
L=json.loads((root/'source'/'layout.json').read_text('utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.world=bpy.data.worlds.new('Daylight');scene.world.color=(.53,.67,.85)
if hasattr(scene,'eevee') and hasattr(scene.eevee,'use_fast_gi'):scene.eevee.use_fast_gi=False
scene.render.resolution_x=1000;scene.render.resolution_y=680;scene.render.resolution_percentage=100
random.seed(33);R=random.uniform
def rgb(s):
 return [((int(s[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]+[1]
mats={}
def mat(name,color='ffffff',tex=None,rough=.8,metal=0,leaf=False):
 m=mats[name]=bpy.data.materials.new(name)
 m.use_nodes=True;val=rgb(color);m.diffuse_color=val
 b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 b.inputs['Base Color'].default_value=val;b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
 if tex:
  img=bpy.data.images.load(str(T/tex));img.pack()
  t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;t.location=(-430,250)
  m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
  if leaf:m.node_tree.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
 m.use_backface_culling=not leaf
for s in ['limestone','bark','paving','grass','road','stone']:mat(s,tex=('barkgrain' if s=='bark' else s)+'.jpg')
for s in ['gate','art','motto','rock','sign','windows','warm','curtain','leaf','pine']:
 mat(s,tex={'leaf':'spray','pine':'needle'}.get(s,s)+'.png',rough=.25 if s in ['windows','warm','curtain'] else .79,metal=.15 if s in ['windows','curtain'] else 0,leaf=s in ['leaf','pine'])
for s,c in dict(trim='ece8d8',ledge='c4bdb1',roof='80898e',brick='a45e48',rust='8f4931',ivory='edd8b8',red='b92f24',metal='465058',silver='acb5b5',gold='dabb72',line='fff6d8',court='407561',pitch='406343',stripe='63834b',track='a5564a',lamp='fff2bd',wood='985733',sand='c7af88',shrub='547737',olive='728036',deep='375837',green='668934',leafGold='d6a133',water='437e85',tarmac='797f83').items(): mat(s,c)
for m in ['shale','granite','stonework','bluestone','cream','roofing','brickred']:
 mat(m,tex=m+'.jpg')
mat('brickpath',tex='granite.jpg');mat('ballast',tex='gravel.jpg')
mat('Basal','293734');mat('warmRock','af8159');mat('darkMetal','283537',rough=.4,metal=.53)
for m in ['oldlib','lakeSign','shangde']:mat(m,tex=m+'.png')
def include(name):
 path=root/'source'/name
 exec(compile(path.read_text('utf8'),str(path),'exec'),globals())
include('landscape.py')
buf=collections.defaultdict(lambda:[[],[],[]]);parts=[];assets={};report={};limits=[]
def pt(x,y,z):return (x,-z,y)
def face(m,v,repeat=(1,1)):
 vs,fs,uv=buf[m];a=len(vs);vs.extend(pt(*p) for p in v);fs.append(list(range(a,a+len(v))))
 if len(v)==4:
  u,w=repeat;uv.extend([(0,0),(u,0),(u,w),(0,w)])
 else:uv.extend([(p[0]/5,p[2]/5) for p in v])
def flush(name):
 global parts
 for m,(v,f,uv) in buf.items():
  me=bpy.data.meshes.new(name+'.'+m);me.from_pydata(v,[],f);me.update()
  assert not me.validate(verbose=True),name
  layer=me.uv_layers.new(name='UVMap')
  layer.uv.foreach_set('vector',[i for p in uv for i in p])
  me.materials.append(mats[m])
  o=bpy.data.objects.new(name+'_'+m,me);scene.collection.objects.link(o);parts.append(o)
 buf.clear()
def box(m,x,y,z,w,h,d,a=0):
 # centre anchored, in the browser's right-handed Y-up frame
 c,s=cos(a),sin(a)
 v=[(x+i*w*c/2+k*d*s/2,y+j*h/2,z-i*w*s/2+k*d*c/2) for j in [-1,1] for k in [-1,1] for i in [-1,1]]
 t={'limestone':6,'cream':6,'brickred':3.4,'granite':6,'stonework':5,'bluestone':5,'paving':10,'stone':4,'road':6,'grass':30,'bark':3}.get(m,1)
 for ix,u,l in [('2376',w,h),('1045',w,h),('3157',d,h),('0264',d,h),('6754',w,d),('0132',w,d)]:
  face(m,[v[int(i)] for i in ix],(u/t,l/t))
def panel(m,x,y,z,w,h,a=0,u=1,v=1):
 c=w/2*cos(a);s=w/2*sin(a)
 face(m,[(x-c,y-h/2,z+s),(x+c,y-h/2,z-s),(x+c,y+h/2,z-s),(x-c,y+h/2,z+s)],(u,v))
def flat(m,x,y,z,w,d,u=1,v=1,a=0):
 face(m,[(x+i*w*cos(a)/2+j*d*sin(a)/2,y,z-i*w*sin(a)/2+j*d*cos(a)/2) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]],(u,v))
def branch(m,p,q,r,end=None,n=7):
 if end is None:end=r
 d=(Vector(q)-Vector(p)).normalized();e=d.orthogonal().normalized();f=d.cross(e)
 dirs=[e*cos(i*2*pi/n)+f*sin(i*2*pi/n) for i in range(n)]
 V=[[Vector(t)+k*ang for ang in dirs] for t,k in [(p,r),(q,end)]]
 for i in range(n):face(m,[V[0][i-1],V[0][i],V[1][i],V[1][i-1]])
 face(m,V[0][::-1]);face(m,V[1])
def cyl(m,x,y,z,r,h,r2=None,n=12):branch(m,(x,y,z),(x,y+h,z),r,r2,n)
def ball(m,x,y,z,w,h,d,N=8,rag=.07):
 ring=[]
 for j in range(1,5):
  t=pi*j/5;row=[]
  for i in range(N):
   a=2*pi*(i+j*.29)/N;l=sin(t)*R(1-rag,1+rag)
   row.append((x+w*l*cos(a),y+h*cos(t),z+d*l*sin(a)))
  ring.append(row)
 for i in range(N):
  face(m,[(x,y+h,z),ring[0][i],ring[0][i-1]])
  for a,b in zip(ring,ring[1:]):face(m,[a[i-1],a[i],b[i],b[i-1]])
  face(m,[(x,y-h,z),ring[-1][i-1],ring[-1][i]])
def camera(objs,full=False):
 bpy.context.view_layer.update()
 pts=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box]
 lo=Vector(map(min,zip(*pts)));hi=Vector(map(max,zip(*pts)))
 mid=(lo+hi)*.5;size=max(hi-lo)
 if full: mid=Vector((0,65,0));size=910
 cam.data.type='ORTHO';cam.data.ortho_scale=size*1.56
 cam.location=mid+Vector((.62,-1,.54 if not full else 1.45))*size*1.7
 cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.clip_end=6000;scene.camera=cam
 for a in bpy.context.screen.areas if bpy.context.screen else []:
  if a.type=='VIEW_3D':
   a.spaces.active.region_3d.view_distance=size*1.38;a.spaces.active.region_3d.view_location=mid;a.spaces.active.clip_end=6000
 return [round(i,2) for i in [*lo,*hi]]
def save(group,name,objs,full=False):
 if full:
  keep=set(objs)
  for o in list(scene.objects):
   if o.type=='MESH' and o not in keep:bpy.data.objects.remove(o,do_unlink=True)
  bpy.context.view_layer.update()
  bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/'base.blend'),compress=True)
  report[name]=dict(file='campus/campus')
 return
def finish(group,name):
 flush(name);save(group,name,parts);assets[name]=list(parts);parts.clear()
cam=bpy.data.objects.new('Preview',bpy.data.cameras.new('Lens'));scene.collection.objects.link(cam)
sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN'));scene.collection.objects.link(sun)
sun.rotation_euler=(.62,-.53,-.5);sun.data.energy=2.8;sun.data.angle=.09
def wing(w,d,h,levels,x=0,z=0,y=0,style='standard',skip=0):
 base={'dorm':'cream','tower':'cream','house':'brickred','arts':'ArtRender','literature':'LiteratureStone'}.get(style,'limestone')
 floor=h/levels
 box(base,x,y+h/2,z,w,h,d)
 box('roof',x,y+h+.11,z,w+.5,.22,d+.5)
 for side in [-1,1]:
  box('ledge',x,y+h+.43,z+side*(d/2-.1),w,.45,.26)
  box('ledge',x+side*(w/2-.1),y+h+.43,z,.26,.45,d-.5)
 box('ledge',x,y+.35,z,w+.19,.7,d+.2)
 box('trim',x,y+h-.29,z,w+.74,.4,d+.74)
 for i in range(levels):
  high=y+(i+.52)*floor
  if style in ('dorm','house') or (style=='standard' and i in [0,levels-2]):
   box('ledge' if style!='dorm' else 'trim',x,y+(i+1)*floor-.19,z,w+.25,.24,d+.25)
  for k,(a,span,depth) in enumerate([(0,w,d),(pi,w,d),(pi/2,d,w),(-pi/2,d,w)]):
   N=max(2,round((span-2)/(3.25 if style=='dorm' else 3.8)))
   pitch=(span-2)/N
   for j in range(N):
    u=(j-(N-1)/2)*pitch
    if k<2 and abs(u)<skip:continue
    xx=x+cos(a)*u+sin(a)*(depth/2+.034);zz=z-sin(a)*u+cos(a)*(depth/2+.034)
    wid=min(2.4,pitch*.69);hei=min(2.3,floor*.57)
    if style=='oldlibrary' and k==2 and -15.6<zz-z<12.9 and i>0:continue
    panel(random.choice(['windows','windows','warm']),xx,high,zz,wid,hei,a)
    if i==0 or style in ['dorm','tower'] or k==0:
     box('trim',xx,high-hei/2-.07,zz,wid+.15,.14,.34,a)
    if style=='dorm' and k<2 and j%5==2:
     box('ledge',xx,high-.58,zz,wid+.3,.32,.88,a)
     box('silver',xx+sin(a)*.42,high-.06,zz+cos(a)*.42,wid+.3,.08,.065,a)
     for t in [-1,0,1]:box('silver',xx+cos(a)*wid*t*.5+sin(a)*.42,high-.245,zz-sin(a)*wid*t*.5+cos(a)*.42,.065,.4,.065)
 for sx in [-1,1]:
  for sz in [-1,1]:box('trim',x+sx*(w/2-.36),y+h/2,z+sz*d/2,.75,h,.22)
 if style=='tower':
  for side in [-1,1]:
   for u in [-7,7,-23.3,23.3]:
    box('trim',u,y+h/2,z+side*(d/2+.067),.28,h,.34)
  for u in [-16,16]:
   box('ledge',u,60.64,0,6,1.32,7.6)
   for i in range(3):
    cyl('silver',u,61.34,-2+2*i,.93,.3,n=8)
    cyl('roof',u,61.64,-2+2*i,.74,.1,n=8)
 if style!='tower':
  box('ledge',x-w*.29,y+h+.85,z,5.2,1.5,4)
  for j in range(3):box('silver',x+w*.22+j*1.9,y+h+.5,z,1.35,.96,1.8)
def door(x,z,w=7,a=0):
 f=cos(a)
 panel('curtain',x,2.1,z+f*.08,w,4.1,a,3,1)
 box('roof',x,4.45,z+f*1.31,w+1,.38,3.2)
 for sign in [-1,1]:
  cyl('silver',x+sign*(w/2-.25),0,z+f*2.55,.16,4.35)
 for i in range(3):
  box('ledge',x,.09+i*.12,z+f*(2.1-i*.55),w+1.8,.18,4.2-i*1.1)
def tower():
 wing(53,26,60,15,style='tower',skip=6)
 for sign in [-1,1]:
  x=sign*29
  box('cream',x,31,0,6,62,27)
  box('limestone',x,63.3,0,5.7,2.6,21)
  box('silver',x,64.85,0,6,.5,21.3)
  cyl('metal',x,65,3,.065,3.6)
  for side in [-1,1]:
   panel('curtain',x,29,side*13.57,1.65,54,0 if side==1 else pi,1,14)
  for i in range(14):
   for z in [-9,-2,1,9]:
    panel('windows',sign*32.04,2+i*3.95,z,2.2 if abs(z)<3 else 1.5,2.26,sign*pi/2)
 for i in range(-3,4):box('ledge',i*6.6,60.2,0,.6,4,26.8)
 for side in [-1,1]:
  a=0 if side==1 else pi
  box('trim',0,62,side*12.96,53,.48,.65)
  panel('curtain',0,31,side*13.09,11.7,54,a,3,14)
  for x in [-6,6]:box('ledge',x,33,side*13.29,.55,50,.66)
  for i in range(2,14,2):box('trim',0,i*4,side*13.32,12,.42,.22)
 for j in range(-4,5):box('silver',j*1.28,34,-13.18,.094,47,.17)
 entrance()
 finish('buildings','tower')
def library():
 box('limestone',0,10.45,-4.5,63,20.9,28)
 box('roof',0,21,-4.5,64,.5,28.5)
 box('trim',0,21.63,-4.5,63.6,.62,28.5)
 panel('curtain',0,10.15,9.55,61,19.6,0,14,5)
 for i in range(-4,5):box('trim',i*7.6,10.4,9.84,1.5,20.8,.85)
 for s in [-1,1]:
  x=s*22.6;box('stone',x,6.5,14,18,13,9)
  panel('curtain',x,7,18.56,16,10.8,0,4,3)
  for i in range(8):box('metal',x-7.3+i*2.1,6.3,18.6,.09,11,.24)
  box('ledge',x,13.21,14,18.3,.45,9.28)
  panel('curtain',s*31.55,11,-4.2,24,17,s*pi/2,6,5)
  for z in [-15,-8,-1,6]:box('limestone',s*31.64,10.3,z,.6,20.6,1.1)
 for x in [-6,0,6]:door(x,10.2,5.2)
 for j in range(7):box('ledge',0,.07+j*.085,17-j*.48,25,.14,1.2)
 finish('library','library')
include('field.py')
include('portico.py')
tower();library();hall()
mat('willow',tex='willow.png',leaf=True)





# Five residential floors plus a recessed sixth storey
wing(81,16,17.9,6,style='dorm');door(0,8)
for x in [-28,0,28]:
 box('brick',x,9,-8.06,3.6,18,.42)
 panel('curtain',x,9,-8.31,2,16,pi,1,6)
finish('dormitories','residence')
wing(76,18,18.6,5,skip=4)
for s in [-1,1]:
 panel('curtain',0,9.4,s*9.15,8.3,18.6,0 if s>0 else pi,2,5)
 for i in [-1,1]:box('brick',i*4.75,9.55,s*9.23,.95,19.1,.52)
 door(0,s*9.28,7,0 if s>0 else pi)
finish('buildings','academic')
wing(54,15,16.84,5,style='house')
for u in [-13,13]:door(u,7.6,4.3)
for j in [-1,1]:
 for k in [-1,1]:box('brickred',j*25,8.5,k*7.54,.78,17,.47)
finish('buildings','housing')
mat('ArtRender','bb5c51',rough=.87)
mat('ArtBase','d6cec0',rough=.9)
mat('ArtInk',tex='art-ink.png',leaf=True,rough=.74)
mat('LiteratureStone','bdc0ba',rough=.82)
mat('LiteratureCanopy','586569',rough=.67,metal=.12)
wing(57,16,18.65,5,style='arts')
# Solid west end with vertical lettering and a narrow stack of windows.
box('ArtRender',-28.7,9.32,0,.59,18.64,15.96)
panel('ArtInk',-29.013,12,-3.24,3.1,10.15,-pi/2)
for j in range(4):
 panel('windows',-29.01,4.12+j*3.28,1.4,1.75,1.57,-pi/2)
box('ArtBase',-14,1.16,8.07,26.6,2.32,.21)
panel('curtain',-16,1.56,8.25,8.1,3.03,0,5,1)
box('ArtRender',-16,3.55,8.79,15,.32,1.68)
for j in range(2):
 box('stonework',-16,.074*(j+1),8.38-j*.33,12,.148,.8)
finish('buildings','art')
wing(76,18,18.6,5,style='literature',skip=5.5)
# Video shows a wide metal-clad, square-pillared porch outside the literature building.
for side in [-1,1]:
 for j in range(1,5):
  for x in [-3.1,0,3.1]:
   panel('windows',x,1.86+3.72*j,side*9.045,1.68,1.91,0 if side>0 else pi)
 panel('curtain',0,1.69,side*9.17,10,3.18,0 if side>0 else pi,6,1)
 for j in range(-3,4):
  box('silver',j*1.43,1.69,side*9.205,.074,3.18,.063)
 box('silver',0,2.52,side*9.21,10,.068,.067)
box('LiteratureCanopy',0,3.86,10.3,17,.58,2.96)
for x in [-7.25,7.25]:
 box('LiteratureCanopy',x,1.79,11.37,.55,3.6,.62)
box('stonework',0,.092,10.31,17.4,.183,2.98)
finish('buildings','literature')
wing(82,16,18.7,5,skip=4)
for s in [-1,1]:
 panel('curtain',0,10,s*8.15,8,20,0 if s>0 else pi,2,5)
 box('trim',0,20.1,s*8.17,10,.25,.44)
 for x in [-38,-34,34,38]:box('trim',x,9.6,s*8,.51,19.2,.66)
door(0,8.2)
finish('buildings','science')
wing(156,26,8.55,2)
for x in [-65,-52,-39,39,52,65]:box('trim',x,4.3,13.21,.65,8.6,.58)
box('limestone',0,12,0,44,6.9,25.5)
panel('curtain',0,12.67,12.85,41,4.9,0,12,1)
for i in range(-26,26):
 x=i*3+1.5
 h=5.3 if abs(x)<22 else 2.78
 for s in [-1,1]:
  panel('curtain',x,8.8+h*.5,s*12.91,2.9,h,0 if s>0 else pi)
  box('trim',x-1.46,8.9+h*.5,s*13,.21,h+.24,.32)
 box('silver',x,8.91+h,0,3.03,.38,26.78)
box('trim',0,15.62,0,44.6,.43,26.6)
for side in [-1,1]:
 box('trim',side*49.8,11.91,0,55.62,.381,26.93)
for i in range(-26,27):
 box('trim',i*2.93,8.03,-13.17,.12,5.72,.235)
box('ledge',0,8.56,-13.23,156,.43,.51)
for x in [-8,0,8]:door(x,13)
finish('gymnasium','gym')
include('gateway29.py')
finish('campus','gate')
# Pond basin, paved embankment, pavilion, bridge, wet rocks and wooden rails
for i in range(96):
 t=i*pi/48;u=t+pi/48
 def rim(q,r,h):
  x,z=pond(q,r);return (x,h,z)
 face('water',[(0,.086,0),rim(u,0,.086),rim(t,0,.086)])
 face('sand',[(0,-2.3,0),rim(u,-1,-.75),rim(t,-1,-.75)])
 for m,r1,h1,r2,h2 in [('sand',-1,-.75,0,.08),('stone',0,.08,.52,.51),('ledge',.52,.51,1,.51),('paving',1,.51,3.45,.11),('sand',3.45,.11,4,0)]:
  face(m,[rim(t,r1,h1),rim(u,r1,h1),rim(u,r2,h2),rim(t,r2,h2)],(1,.86))
 if i%4==0 and i not in (12,16) and not 38<=i<=85:
  x,_,z=rim(t,.76,0);cyl('stone',x,.49,z,.154,.36)
px,pz=[a-b for a,b in zip(L['lake']['pavilion'],L['lake']['center'])]
include('lake29.py')
waterside()
finish('lake','lake')
# Trees are linked Blender meshes. Each leafy crown has cutout sprigs in multiple planes.
def tree(name,H,width,conifer=False):
 branch('bark',(0,-.03,0),(0,H*.91,0),.26,.079)
 for j in range(16 if conifer else 13):
  t=j/(16 if conifer else 13);a=j*2.4+R(-.27,.27);r=width*(1-.77*t if conifer else sqrt(1-t*t))*R(.7,1)
  x,z=r*cos(a),r*sin(a);y=H*(.28+.61*t if conifer else .41+.46*t)
  p=(x*.67,y+(.25 if conifer else 1.12),z*.67)
  if j%2==0:branch('bark',(0,y-.25,0),p,.125,.035,4)
  for k in range(4):
   b=a+k*1.61;w=r*(.7 if conifer else .51)+.72
   c=cos(b)*w;s=sin(b)*w;v=R(.7,1.15)
   X=x*.78+sin(b)*.4;Z=z*.78+cos(b)*.4
   dx=x*.36+R(-.6,.6);dz=z*.36+R(-.6,.6)
   if conifer:dx=-x*.73;dz=-z*.73
   low=y-(.75 if conifer else .58);high=y+(2.8 if conifer else 3.25)*v
   face('pine' if conifer else 'leaf',[(X-c,low,Z-s),(X+c,low,Z+s),(X+c+dx,high,Z+s+dz),(X-c+dx,high,Z-s+dz)])
 flush(name);assets[name]=list(parts);parts.clear()
tree('maple',10,3.65);tree('fir',13,3.15,True);tree('poplar',14,2.55)
for i,n in enumerate(['maple','fir','poplar']):
 for o in assets[n]:o.location.x=9*i-9
save('forest','grove',sum([assets[n] for n in ['maple','fir','poplar']],[]))
for n in ['maple','fir','poplar']:
 for o in assets[n]:o.location.x=0


# Circulation, sports, entrance plaza and street furniture
def distance(x,z,p,q):
 a,b=p;u,v=q[0]-a,q[1]-b;t=max(0,min(1,((x-a)*u+(z-b)*v)/(u*u+v*v)))
 return hypot(x-a-t*u,z-b-t*v)
def distanceBox(x,z,X,Z,w,d,ang=0):
 a=radians(ang);u=x-X;v=z-Z
 return hypot(max(0,abs(u*cos(a)-v*sin(a))-w/2),max(0,abs(u*sin(a)+v*cos(a))-d/2))
def clear(x,z,r):
 if any(inside(poly,x,z) for _,poly in L['hardscape']):return False
 if any(distanceBox(x,z,X,Z,w,d,a)<r+2 for _,_,X,Z,w,d,h,a in L['buildings']):return False
 if any(distanceBox(x,z,*L[n])<r for n in ['field','smallSoccer','court','parking','plaza','quest']):return False
 if any(distance(x,z,p,q)<r+w/2+(1.5 if w>4 else 0) for _,w,P in L['roads'] for p,q in zip(P,P[1:])):return False
 cx,cz=L['lake']['center'];rx,rz=L['lake']['radii']
 if ((x-cx)/(rx+5+r))**2+((z-cz)/(rz+5+r))**2<1:return False
 if distanceBox(x,z,*L['gate'],54,13)<r or distanceBox(x,z,*L['westGate'],14,42)<r:return False
 if any(distanceBox(x,z,*c)<r for c in L['auxCourts']):return False
 if any(distance(x,z,p,q)<r+w*.5+4 for _,w,P in L['externalRoads'] for p,q in zip(P,P[1:])):return False
 if any(distance(x,z,p,q)<r+2.3 for p,q in zip(L['railway'],L['railway'][1:])):return False
 if any(hypot(x-X,z-Z)<r+2.6 for _,X,_,Z,*_ in L['spawns']):return False
 return True
lampHeads=[];deckStrip=[]
def post(x,z,a):
 lampHeads.append([round(x+cos(a)*1.36,3),round(z-sin(a)*1.36,3)])
 cyl('metal',x,0,z,.108,7,.072,7);cyl('metal',x,0,z,.22,.71)
 box('metal',x+cos(a)*.74,7,z-sin(a)*.74,1.65,.13,.18,a)
 box('lamp',x+cos(a)*1.36,6.9,z-sin(a)*1.36,.84,.15,.36,a)
limits=[]
def line(m,x,z,u,v,w,h):
 flat(m,(x+u)/2,h,(z+v)/2,hypot(u-x,v-z),w,1,1,-atan2(v-z,u-x))
for idx,(roadName,w,path) in enumerate(L['roads']):
 if roadName.startswith('木栈道'):continue
 for j,((x,z),(u,v)) in enumerate(zip(path,path[1:])):
  length=hypot(u-x,v-z);a=-atan2(v-z,u-x);e=sin(a);f=cos(a);Y=.053-idx*.00075-j*.00012
  surface='CompactGravel' if roadName=='步道' else 'road'
  flat(surface,(x+u)/2,Y,(z+v)/2,length+w*.37,w,length/5,w/5,a)
  if surface=='CompactGravel':
   for side in [-1,1]:
    m=side*(w*.5+.13)
    flat('LooseGravel',(x+u)/2+e*m,Y-.003,(z+v)/2+f*m,length+w*.20,.43,1,1,a)
  if w>4:
   for side in [-1,1]:
    m=side*(w*.5+.86)
    flat('LooseGravel',(x+u)/2+e*m,.015-idx*.0004,(z+v)/2+f*m,length,1.72,length/9,.18,a)
    m=side*(w*.5-.28)
    flat('line',(x+u)/2+e*m,Y+.004,(z+v)/2+f*m,length-2,.105,1,1,a)
    for baseK in range(12,int(length-3),29):
     k=baseK+round(2.7*sin(1.72*baseK+side*1.8+idx))
     m=side*(w*.5+1.5);X=x+f*k+e*m;Z=z-e*k+f*m
     if not (143<X<267 and -396<Z<-224 or 368<X<446 and -195<Z<-119) and distanceBox(X,Z,*L['gate'],43,12)>2 and distanceBox(X,Z,*L['westGate'],23,39)>2 and not any(distance(X,Z,p,q)<4 for p,q in zip(L['railway'],L['railway'][1:])) and not any(distance(X,Z,p,q)<W*.5+.7 for _,W,P in L['roads'] for p,q in zip(P,P[1:])):
      post(X,Z,a+side*pi/2);limits.append([round(X,2),round(Z,2),.19,7])
   for k in range(5,int(length-3),7):
    if roadName=='求索大道':continue
    if roadName=='修远大路' and abs(x+f*k-186)<7.25 and abs(z-e*k+114)<.7:continue
    flat('gold',x+f*k,Y+.003,z-e*k,3,.135,1,1,a)
for x,z in [(186,47),(186,-96),(86,-65),(-149,-117)]:
 for i in range(-6,7):flat('line',x+i*.88,.066,z,.44,3.6)
exterior()
for X,Z in [(136,38),(95,-90),(-71,-64),(28,-53),(-118,-98),(133,-201)]:
 cyl('metal',X,0,Z,.09,3.35);box('metal',X,2.97,Z,3.65,.76,.14);panel('sign',X,2.97,Z+.074,3.58,.68)
 limits.append([X,Z,.21,3.4])
include('parked.py')
x,z,w,d=L['parking'];flat('road',x,.059,z,w,d)
for side in [-1,1]:
 for j in range(16):
  Z=z-22+j*2.92;X=x+side*12.6
  flat('line',X,.072,Z,5.35,.12)
  if j%3:
   random.choice(['brick','trim','metal','silver'])  # preserve planting seeds
   automobile(X,Z+1.4,.059,pi if side>0 else 0,j+side+3)
   limits.append([X,Z+1.4,4.36,1.65,1.969])
# A few occupied bays, with gaps kept clear along the walking route.
for col in [0,2,3,6,8]:
 X=-74+(col+.5)*2.68
 automobile(X,-58,.012,pi/2 if col%3 else -pi/2,col)
 limits.append([X,-58,1.969,1.61,4.36])
include('pitch_materials.py')
x,z,w,d=L['field']
# Continuous artificial turf around the running lanes to the edge of the second pitch.
# Leave a cutout beneath the playing stripes to avoid coplanar surfaces.
for side in (-1,1):
 flat('SmallTurfB',x,.046,z+side*(d/4+14.5),w,d/2-29)
 flat('SmallTurfB',x+side*(w/4+27),.046,z,w/2-54,58)
def stadium(r):
 return [(x+34*side+r*cos(pi*(i/32-(.5 if side==1 else -.5))),z+r*sin(pi*(i/32-(.5 if side==1 else -.5)))) for side in (1,-1) for i in range(33)]
def band(m,r,R,y):
 inner,outer=stadium(r),stadium(R)
 for i in range(len(inner)):face(m,[(a,y,b) for a,b in [inner[i-1],inner[i],outer[i],outer[i-1]]])
band('track',35,45,.052)
for i in range(9):band('line',35+i*1.2,35.09+i*1.2,.068)
for j in range(12):flat('stripe' if j%2 else 'pitch',x-49.5+j*9,.046,z,9,58)
for i in [-1,0,1]:flat('line',x+i*50,.069,z,.17,54)
for i in [-1,1]:
 flat('line',x,.068,z+i*27,100,.14)
 box('trim',x+50*i,2.4,z,.14,.15,7.6)
 for s in [-1,1]:cyl('trim',x+50*i,0,z+s*3.78,.078,2.4)
x,z,w,d=L['court'];flat('track',x,.033,z,w,d)
for i in range(5):
 X=x+(i-2)*19.9;flat('court',X,.05,z,17,35)
 for side in [-1,1]:
  flat('line',X+side*7.5,.063,z,.14,29)
  flat('line',X,.066,z+side*14.4,15,.14)
  cyl('metal',X,0,z+side*15,.087,3.6)
  box('metal',X,3.43,z+side*14.19,.14,.14,1.66)
  box('trim',X,3.5,z+side*13.36,1.8,1.05,.11)
 flat('line',X,.064,z,15,.13)
for (x,z),(u,v) in zip(L['boundary'],L['boundary'][1:]):
 a=-atan2(v-z,u-x);length=hypot(u-x,v-z)
 for i in range(2,int(length),4):
  X=x+cos(a)*i;Z=z-sin(a)*i
  if abs(X-L['gate'][0])<12 and Z>0 or X<-300 and abs(Z-L['westGate'][1])<8:continue
  if any(distance(X,Z,p,q)<3 for p,q in zip(L['railway'],L['railway'][1:])):continue
  box('stone',X,.83,Z,.32,1.66,.32)
  for y in [.32,1.29]:box('metal',X,y,Z,4,.093,.093,a)
square_scene()
include('connections.py')
include('ground_surfaces.py')
install_surface_materials()
include('soccer.py')
include('stands.py')
include('grounds29.py')
finish('roads','grounds')
legacy_library()
include('dining.py')
include('perimeter.py')
include('sites.py')
# Linked placement avoids multiplying geometry in both .blend and glTF
objects=[]
def place(name,x,z,a=0,scale=(1,1,1)):
 for source in assets[name]:
  o=source.copy();scene.collection.objects.link(o);o.location=(x,-z,0);o.rotation_euler[2]=a;o.scale=scale;objects.append(o)
for kind,n,x,z,w,d,h,a in L['buildings']:
 if kind.startswith('fifth') or kind in ('sixEast','sixSouth'):
  place(kind,x,z,radians(a));continue
 name,W,D,H={'hall':('auditorium',36,37,13),'hongyi':('hongyi',50,76,17),'dunpin':('dunpin',41,54,15),'old':('old',43,44,18),'house':('housing',54,15,17),'tower':('tower',64,27,65),'library':('library',64,37,22),'lab':('science',82,16,19),'gym':('gym',156,27,18),'art':('art',57,16,19),'dorm':('residence',81,16,18)}.get(kind,('literature' if n=='文科楼' else 'academic',76,18,19))
 turn=d>w and kind not in ['hall','hongyi','dunpin','old']
 if turn:w,d=d,w
 place(name,x,z,radians(a)+(pi/2 if turn else 0),(w/W,d/D,h/H))
place('gate',*L['gate']);place('lake',*L['lake']['center']);place('grounds',0,0);place('perimeter',0,0);place('westgate',*L['westGate'])
for name in ['southAccess','westAccess','deckLeft','deckRight','fifthGravel','athletics','ballWest','ballEast','volley']:place(name,0,0)
def in_sports_connector(x,z):
 left,north,right,south=L['surfacePlan']['sportsTreeClearance']
 return left<=x<=right and north<=z<=south
trees=[]
for x,z,n,s,h,a in json.loads((root/'source'/'plantings.json').read_text('utf8')):
 if 145<x<268 and -394<z<-224 or 369<x<445 and -202<z<-118:continue
 if any(distance(x,z,A,B)<width/2+4.6 for _,width,path in L['externalRoads'] for A,B in zip(path,path[1:])):continue
 if distanceBox(x,z,*L['smallSoccer'])<2.4:continue
 pitch_x,pitch_z,pitch_w,pitch_d=L['smallSoccer']
 if in_sports_connector(x,z) or in_video_apron(x,z):continue
 if abs(x-pitch_x)<=pitch_w/2+.3 and pitch_z+pitch_d/2<=z<=pitch_z+pitch_d/2+6.2:continue
 stand=L['gymStand'];stand_x,stand_z=stand['front']
 if abs(x-stand_x)<stand['width']/2+1 and stand_z-stand['promenade']-2.5<z<stand['back']+1:continue
 if any(distance(x,z,A,B)<width/2+.66 for _,width,path in L['roads'][15:18]+L['roads'][-4:] for A,B in zip(path,path[1:])):continue
 if any(hypot(x-X,z-Z)<.85 for X,Z,*_ in limits):continue
 place(n,x,z,a,(s,s,h));trees.append([round(x,2),round(z,2),n,round(s,2),round(h,2)])
for n in range(3):willow('salix'+str(n),n)
for j,(x,z,s) in enumerate(L['willows']):
 name='salix'+str(j%3)
 place(name,x,z,j*2.399,(s,s,s));trees.append([x,z,name,s,s])
extra_trees=[]
sidewalks=pedestrian_surfaces(trees)
flush('StreetSurfaces');objects.extend(parts);parts.clear()
# The terrain under the lake is interrupted to expose a separate basin.
cx,cz=L['lake']['center']
for i in range(96):
 a=i*pi/48;b=a+pi/48
 def vertex(t,r):
  x,z=pond(t,r);return (x+cx,0,z+cz)
 face('TerrainGrass',[vertex(a,0),vertex(b,0),vertex(b,28),vertex(a,28)],(2/30,28/30))
# Extend the ring to the four bounding edges, leaving the irregular basin open.
 def outer(t):
  X=cos(t);Z=sin(t);s=1200/max(abs(X),abs(Z))
  return (cx+X*s,-.014,cz+Z*s)
 face('TerrainGrass',[vertex(a,28),vertex(b,28),outer(b),outer(a)])
# World-space UVs give consistent scale on the tapered triangles.
v,_,uv=buf['TerrainGrass']
uv[:]=[(x/28,y/28) for x,y,_ in v]
flush('terrain');objects.extend(parts)
save('campus','campus',objects,True)
(root/'source'/'generated.json').write_text(json.dumps(dict(trees=trees,obstacles=limits,models=report,lights=lampHeads,deckStrip=deckStrip,sidewalks=sidewalks,landscapeTreeCount=len(extra_trees)),ensure_ascii=False),'utf8')
print('trees',len(trees))


