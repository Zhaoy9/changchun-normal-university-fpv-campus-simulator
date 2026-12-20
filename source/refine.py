"""Low flight pass. Open the unmodified base scene and preserve all its transforms."""
import bpy,bmesh,json,sys,math,ast,collections,pathlib,random,os
from math import *
from mathutils import Vector
src=pathlib.Path(__file__).resolve().parent
root=src.parent
T=root/'assets'/'textures'
args=sys.argv[sys.argv.index('--')+1:]
pilot=args[0]=='pilot'
white=args[1]=='white'
tag=('pilot-' if pilot else '')+args[1]
base=src/'base.blend'
bpy.ops.wm.open_mainfile(filepath=str(base))
scene=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
L=json.loads((src/'layout.json').read_text('utf8'))
cams=json.loads((src/'cameras.json').read_text('utf8'))
# Use the original mesh builders directly without re-running their campus generator.
tree=ast.parse((src/'build.py').read_text('utf8'))
for f in tree.body:
 if isinstance(f,ast.FunctionDef) and f.name in ('pt','face','box','flat','panel','flush','branch','cyl','distance','mat','rgb'):
  exec(compile(ast.Module(body=[f],type_ignores=[]),'build.py','exec'))
mats=dict(bpy.data.materials.items())
buf=collections.defaultdict(lambda:[[],[],[]]);parts=[]
mat('Alloy','49575c',rough=.38,metal=.44)
mat('Reveal','dfdbd0')
mat('Plinth','796f64')
mat('Soffit','e7dfce')
mat('Inlay','504e47')
mat('Pavers','beb9ac')
mat('Curbs','ada99d')
mat('Brass','b38b51',rough=.41,metal=.6)
mat('Joint','554e47')
mat('Redwood','854329')
def commit(name,bevel=0):
 flush(name)
 if bevel:
  for o in parts:
   me=o.data
   bm=bmesh.new();bm.from_mesh(me)
   bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
   bm.normal_update()
   edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.7]
   if edges:bmesh.ops.bevel(bm,geom=edges,offset=bevel,segments=1,affect='EDGES',clamp_overlap=True)
   bm.to_mesh(me);bm.free();me.update()
 parts.clear()
def scope(name):
 return name.startswith(('fifth','sixEast','sixSouth')) or name in (['old'] if pilot else ['auditorium','old','tower','library','hongyi','dunpin','residence','westgate','science','academic','housing','art','gym'])
# Face-coordinate window surrounds. Reveal fronts are proud of recessed glass by 15 cm.
sources=list(scene.objects)
done=set()
for o in sources:
 if o.type!='MESH':continue
 key=o.name.split('_')[0]
 if not scope(key) or o.data in done or o.data.materials[0].name not in ('windows','warm','curtain','panelglass'):continue
 done.add(o.data)
 for poly in o.data.polygons:
  if abs(poly.normal.z)>.01 or len(poly.vertices)!=4:continue
  v=[o.data.vertices[i].co for i in poly.vertices]
  w=(v[1]-v[0]).length;h=(v[2]-v[1]).length
  if min(w,h)<.6:continue
  x,z,y=poly.center;z=-z
  a=atan2(poly.normal.x,-poly.normal.y)
  def bar(m,u,v,t,W,H,D):
   box(m,x+cos(a)*u+sin(a)*t,y+v,z-sin(a)*u+cos(a)*t,W,H,D,a)
  simple=key in ('academic','residence','science')
  if w<4.1 and h<3:
   for s in [-1,1]:
    bar('Reveal',s*(w*.5+.038),0,.049,.116,h+.12,.235)
    bar('Reveal',0,s*(h*.5+.036),.048,w,.11,.226)
   bar('Alloy',0,0,.029,.065,h,.081)
   if key in ('academic','residence','science'):
    bar('Alloy',0,h*.246,.052,w,.049,.064)
    bar('Plinth',0,-h/2-.067,.149,w+.21,.066,.23)
   if key=='housing':
    bar('Alloy',w*.242,-h*.137,.046,.05,.71*h,.081)
    bar('Alloy',0,-h/2-.091,.277,w+.171,.043,.072)
   if not simple:
    bar('Alloy',0,h*.224,.028,w,.053,.075)
    for s in [-1,1]:bar('Alloy',s*(w/2-.043),0,.027,.062,h,.073)
    bar('Plinth',0,-h/2-.044,.13,w+.18,.083,.183)
  else:
   n=max(2,round(w/1.36));m=max(1,round(h/3.77))
   for j in range(n+1):bar('Alloy',w*(j/n-.5),0,.054,.078,h,.143)
   for j in range(m+1):
    bar('Alloy',0,h*(j/m-.5),.068,w,.103,.134)
    if j<m and h/m>2.7:bar('Alloy',0,h*(j/m-.5)+h/m*.76,.045,w,.061,.105)
   if h<5.4 and w>=3.4:
    for j in range(n):
     for s in [-1,1]:bar('Brass',w*((j+.5)/n-.5)+s*(w/n*.5-.145),1.48-h/2,.153,.039,.78,.065)
 # Transfer linked mesh details to exactly the same transforms as the original.
 if buf:
  flush('Micro_'+key)
  for item in parts:
   for j,other in enumerate(p for p in sources if p.type=='MESH' and p.data==o.data):
    inst=item if not j else item.copy()
    if j:scene.collection.objects.link(inst)
    inst.matrix_world=other.matrix_world.copy()
  parts.clear()
# Former library | cheeks, shadow lines, colonnade, recessed portal, steps
# Continuous accessible landings without shifting the original streets.
box('Pavers',184,.045,-155.75,23,.094,5.52)
box('Pavers',186,.045,-121.55,10,.095,3.1)
for x in [181,191]:box('Plinth',x,.084,-121.55,.19,.172,3.1)
for j in [-1,1]:
 for x in [171,217]:
  box('Inlay',x,.155,-138+j*14.19,24,.019,.125)
 for x in [156,177,220,234]:
  box('Curbs',x,.06,-121.5,9,.09,3.03)
commit('Craft_quest',.013)
def curb(name,x,z,u,v,w):
 length=hypot(u-x,v-z);f=(u-x)/length;e=(v-z)/length
 for side in [-1,1]:
  for i in range(0,int(length-1),2):
   X=x+f*(i+1)-side*e*(w/2+.11);Z=z+e*(i+1)+side*f*(w/2+.11)
   if any(distance(X,Z,p,q)<W/2+1.18 for N,W,path in L['roads'] if N!=name for p,q in zip(path,path[1:])):continue
   if abs(Z+96)<2 and abs(X-186)<9:continue
   box('Curbs',X,.091,Z,1.98,.182,.217,-atan2(e,f))
   if i%18==0:
    for k in range(-4,5):
     box('Alloy',X+f*k*.063+side*e*.25,.061,Z+e*k*.063-side*f*.25,.037,.014,.237,-atan2(e,f))
curb('求索大道',186,53,186,-109,13)
curb('修远大路',141,-114,260,-114,9)
commit('Craft_avenue',.014)
if not pilot:exec(compile((src/'neighborhood.py').read_text('utf8'),'neighborhood','exec'))
if not pilot:exec(compile((src/'districts.py').read_text('utf8'),'districts','exec'))
bpy.context.view_layer.update()
print('Stage',tag,'meshes',len(scene.objects),flush=True)
# Pedestrian aprons cover the inherited vehicle paint inside the two shelter footprints.
if not pilot:
 for name,x,z,a,u,w,v,b,q in L['access']:
  a=radians(a);c=cos(a);s=sin(a)
  def approachBox(m,dx,dy,dz,W,H,D):
   box(m,x+c*dx+s*dz,dy,z-s*dx+c*dz,W,H,D,a)
  approachBox('Pavers',u,.054,v,w+.38,.095,8.9)
  for side in (-1,1):
   approachBox('Curbs',u+side*(w/2+.138),.094,v,.092,.088,8.9)
  for i in range(-5,6):approachBox('Joint',u,.102,v+i*.78,w+.16,.003,.015)
 commit('AccessApron')
exec(compile((src/'signs.py').read_text('utf8'), 'signs.py', 'exec'))
# Matching cameras use vertical 55 degree FOV, 16:9, and zero roll in both engines.
for c in [o for o in scene.objects if o.type=='CAMERA']:bpy.data.objects.remove(c,do_unlink=True)
cameras={}
for name,(x,y,z,a,b,c) in cams.items():
 cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
 scene.collection.objects.link(cam);cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;cam.data.lens=12/tan(radians(27.5))
 cam.location=Vector(pt(x,y,z));cam.rotation_euler=(Vector(pt(a,b,c))-cam.location).to_track_quat('-Z','Y').to_euler()
 if name.endswith('Top'):cam.rotation_euler=(atan2(hypot(a-x,c-z),y-b),0,atan2(x-a,z-c))
 cam.data.clip_end=1700;cam.data.clip_start=.21;cameras[name]=cam
scene.camera=cameras['quest']
scene.render.engine='CYCLES'
scene.render.resolution_x=1152;scene.render.resolution_y=648;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.cycles.samples=12 if white else 40;scene.cycles.max_bounces=6;scene.cycles.transparent_max_bounces=12
scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True;scene.cycles.sample_clamp_indirect=5
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.05
sun=next(o for o in scene.objects if o.type=='LIGHT')
sun.data.energy=2.45 if white else 3.85;sun.data.angle=radians(3 if white else 2.3)
sun.data.color=(1,1,1) if white else (1,.889,.746)
sun.rotation_euler=Vector((.78,.53,-.89)).to_track_quat('-Z','Y').to_euler()
world=scene.world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.73,.73,.73,1) if white else (.44,.65,.98,1)
bg.inputs[1].default_value=.82 if white else .91
if white:
 for m in mats.values():
  if not m.use_nodes:continue
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  for l in list(b.inputs['Base Color'].links):m.node_tree.links.remove(l)
  k=.35 if m.name in ['BuildingNumber','UniversityRed','GlassLobby','WingGlass','Foyer','windows','warm','curtain','Alloy','water','pine','leaf'] else .5 if m.name in ['BrickSidewalk','ConcreteYard','road','grass','Plinth','roof','stone','Joint'] else .79
  b.inputs['Base Color'].default_value=m.diffuse_color=(k,k,k,1)
  b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=.85
else:
 exec(compile((src/'materials.py').read_text('utf8'),'materials','exec'))
 path=root/'models'/'campus'/'campus.glb'
 assert bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_cameras=False,export_lights=False,export_animations=False,export_yup=True,export_extras=True)=={'FINISHED'}
 print('GLB',path.stat().st_size,flush=True)
 if pilot:(path.parent/'pilot.glb').write_bytes(path.read_bytes())
scene.render.filepath='//../../comparison/'+tag+'-quest.png'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'models'/'campus'/(tag+'.blend')),compress=True)
if len(args)>2:
 pref=bpy.context.preferences.addons['cycles'].preferences
 try:
  pref.compute_device_type='OPTIX';pref.refresh_devices()
  for d in pref.devices:d.use=d.type=='OPTIX'
  if any(d.use for d in pref.devices):scene.cycles.device='GPU'
 except Exception as ex:print(ex)
 print('Cycles',scene.cycles.device,flush=True)
 scene.render.use_persistent_data=True
 for name in args[2:]:
  scene.camera=cameras[name]
  scene.render.filepath=str(root/'comparison'/(tag+'-'+name+'.png'))
  bpy.ops.render.render(write_still=True)
  print('DONE',name,flush=True)

