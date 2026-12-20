"""PBR material pass. Tile widths in metres. Tangent-space +Y normal maps."""
import numpy as np
maps={};sizes={}
def texture(stem):
 if stem not in maps:
  img=bpy.data.images.load(str(T/(stem+'.jpg')))
  img.colorspace_settings.name='Non-Color' if stem.endswith('-n') else 'sRGB'
  img.pack();maps[stem]=img
 return maps[stem]
def finish(keys,name,size,rough,metal=0,strength=1,colour=True):
 for k in keys.split():
  if k not in mats:continue
  m=mats[k];nodes=m.node_tree.nodes;link=m.node_tree.links.new
  b=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
  b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
  def image(s,y):
   node=nodes.new('ShaderNodeTexImage');node.image=texture(name+s);node.location=(-720,y);return node.outputs[0]
  if colour:link(image('-c',310),b.inputs['Base Color'])
  n=nodes.new('ShaderNodeNormalMap');n.location=(-360,-160);n.inputs['Strength'].default_value=strength
  link(image('-n',-120),n.inputs['Color']);link(n.outputs[0],b.inputs['Normal'])
  sizes[k]=size
finish('StandStone StandTread','ash',2.3,.88,0,.63,False)
finish('CompactGravel','compact-gravel',1.8,.92,0,.42)
finish('LooseGravel','loose-gravel',1.8,.95,0,.53)
finish('BedFoot BedStone BedCap','ash',2.7,.88,0,.23,False)
finish('BedSoil','bedsoil',1.8,.96,0,.28)
finish('QuestSlab','queststone',2.4,.88,0,.42)
finish('ArtRender LiteratureStone','ash',2.4,.88,0,.20,False)
finish('BrickSidewalk','sidebrick',1.6,.88)
finish('SoccerApron','asphalt',2.1,.80,0,.44,False)

finish('LakeDeck LakeDeckB LakePiers','kiln',3.2,.73,0,.16,False)
finish('GateBlock GateRock','gneiss',1.32,.92,0,.77,False)
finish('SmallTurfA SmallTurfB stripe pitch','asphalt',2.1,.9,0,.4,False)
finish('StepTop RailCap PaleGranite','ash',1.75,.76,0,.44,False)
finish('StepFace Pier','gneiss',2.45,.79,0,.49,False)
finish('Tube Mullion','alloy',1.1,.43,.46,.29,False)
finish('WingGlass GlassLobby','pane',2.1,.315,.15,.23,False)
finish('BayBlue BayRose BayLine','asphalt',2.5,.86,0,.57,False)
finish('limestone Reveal','ashlar',4.8,.77)
finish('cream ivory trim Soffit','stucco',3,.82)
finish('brick brickred','kiln',1.92,.8)
finish('stone Plinth','gneiss',2.4,.66)
finish('Timber0 Timber1 Timber2 Timber3','kiln',3.5,.82,0,.13,False)
finish('road tarmac asphalt','asphalt',3,.91)
finish('granite Pavers brickpath','plaza',4.8,.75)
finish('eastInlay eastGround','asphalt',1.5,.86,0,.26,False)
finish('paving','walk',3.6,.83)
finish('bluestone','graniteband',4,.73)
finish('ledge Curbs','ash',1,.78)
finish('stonework','ashlar',4.8,.75)
finish('silver','alloy',1,.36,.58)
finish('Fired','kiln',1.92,.8)
finish('StoneCap ClayBand ShadowTrim','ash',1,.69,0,.56,False)
finish('Zinc metal Alloy Brass WestBronze SidingSteel','alloy',1,.36,.53,.62,False)
finish('JambStone lintel','ashlar',3.8,.78,0,.37,False)
finish('lip','gneiss',1.8,.7,0,.46,False)
finish('Stile ZincTrim','alloy',1,.43,.38,.35,False)
finish('curtain windows warm panelglass shopglass','pane',2,.265,.18,.27)
finish('shale warmRock','ash',1,.87,0,.94,False)
for k in ('leaf','pine','willow'):
 m=mats[k];b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 col=m.node_tree.nodes.new('ShaderNodeMixRGB');col.blend_type='MULTIPLY';col.inputs[0].default_value=1
 col.inputs[2].default_value=(.106,.232,.045,1) if k!='pine' else (.067,.147,.052,1)
 m.node_tree.links.new(b.inputs[0].links[0].from_socket,col.inputs[1]);m.node_tree.links.new(col.outputs[0],b.inputs[0])
 b.inputs['Roughness'].default_value=.84
# Water is exported flat and animated in Three. Bump is a Cycles preview only.
m=mats['water'];b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value=(.021,.114,.107,1);b.inputs['Roughness'].default_value=.126;b.inputs['IOR'].default_value=1.333
m.node_tree.nodes.active=b
noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=137
bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.06
m.node_tree.links.new(noise.outputs[0],bump.inputs['Height']);m.node_tree.links.new(bump.outputs[0],b.inputs['Normal'])
# Dominant-axis planar UVs, local metre scale. Preserve signs, foliage cutouts and pre-existing custom UVs.
done=set()
for o in scene.objects:
 if o.type!='MESH' or o.data in done:continue
 me=o.data;done.add(me);name=me.materials[0].name
 if name not in sizes:continue
 coords=np.empty(3*len(me.vertices),np.float32);me.vertices.foreach_get('co',coords)
 verts=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',verts)
 normals=np.empty(3*len(me.polygons),np.float32);me.polygons.foreach_get('normal',normals)
 count=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',count)
 normal=np.repeat(normals.reshape(-1,3),count,axis=0)
 axis=np.argmax(abs(normal),axis=1);x,y,z=coords.reshape(-1,3)[verts].T
 u=np.where(axis==0,y*np.sign(normal[:,0]),np.where(axis==1,-x*np.sign(normal[:,1]),x))
 v=np.where(axis==2,y*np.sign(normal[:,2]),z)
 uv=np.stack((u,v),axis=-1).astype('f')/sizes[name]
 assert np.isfinite(uv).all()
 layer=me.uv_layers.active or me.uv_layers.new(name='UVMap');layer.uv.foreach_set('vector',uv.ravel());me.update()
print('Updated',len(done),'unique meshes,',len(maps),'images',flush=True)

