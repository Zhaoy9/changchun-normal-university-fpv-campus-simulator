"""Verify final glTF positions, unit normals, UVs, texture roles and fixed camera captures."""
import json,struct,pathlib,numpy as np,base64,gzip
from PIL import Image
root=pathlib.Path(__file__).resolve().parents[1]
model=root/'models'/'campus'/'campus.glb'
data=model.read_bytes()
sig,ver,total,l=struct.unpack_from('<4sIII',data)
assert sig==b'glTF' and ver==2 and total==len(data)
doc=json.loads(data[20:20+l]);buffer=memoryview(data)[28+l:]
def attr(idx):
 a=doc['accessors'][idx];v=doc['bufferViews'][a['bufferView']]
 assert a['componentType']==5126
 n=int(a['type'][-1])
 return np.ndarray((a['count'],n),'<f4',buffer,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',n*4),4))
def texid(idx):return doc['textures'][idx]['source']
assert all('bufferView' in x for x in doc['images'])
colour=set();normal=set();roles={}
for m in doc['materials']:
 p=m.get('pbrMetallicRoughness',{})
 if 'baseColorTexture' in p:colour.add(texid(p['baseColorTexture']['index']))
 if 'normalTexture' in m:
  normal.add(texid(m['normalTexture']['index']))
  roles[m['name']]=[p.get('roughnessFactor',1),p.get('metallicFactor',1)]
assert not (colour&normal)
assert all(k in roles for k in ('road','paving','BrickSidewalk','windows','curtain','Alloy','limestone','brickred','QuestSlab','LooseGravel','CompactGravel','BedStone','BedSoil'))
nt=0;uv=0;worst=0
for mesh in doc['meshes']:
 for p in mesh['primitives']:
  a=p['attributes']
  for name in ('POSITION','NORMAL','TEXCOORD_0'):
   v=attr(a[name]);assert np.isfinite(v).all()
   if name=='NORMAL':worst=max(worst,float(np.max(np.abs(np.linalg.norm(v,axis=1)-1))))
  uv+=1
  nt+=doc['accessors'][p['indices']]['count']//3
assert worst<.003,worst
def center(key):
 node=next(n for n in doc['nodes'] if n['name'].startswith(key+'_'))
 return node.get('translation',[0,0,0])
for k,x,z in [('tower',0,0),('library',0,32),('old',225,-185),('westgate',-339,36),('lake',-49,-89),('auditorium',15,103),('hongyi',-227,-71),('dunpin',337,-325)]:
 assert np.allclose(center(k),[x,0,z]),(k,center(k))
d=root/'comparison'
nodes=doc['nodes']
roof=[n for n in nodes if n['name'].startswith('Sign_Roof_') and 'Backing' not in n['name']]
assert [n['extras']['text'] for n in sorted(roof,key=lambda n:n['name'])]==list('长春师范大学')
marks=[n for n in nodes if n['name'].startswith('Sign_') and 'Backing' not in n['name'] and not n['name'].startswith('Sign_Roof_')]
layout=json.loads((root/'source/layout.json').read_text('utf8'))
expected=sum(len(mark.get('sides',[0,1])) for mark in layout['buildingNumbers'])
assert len(marks)==expected and all(n['extras']['text'].isascii() and n['extras']['text'].isdigit() for n in marks)
names={m['name'] for m in doc['materials']}
assert {'BrickSidewalk','CarTyre','SoccerApron'}.issubset(names)
assert not {'GateBlue','GateYellow','CampusGravel','grit26','unknown','bare','hard','park'} & names
assert {'BedStone','BedCap','BedSoil','BedLeaf','BedPetalRose','TerrainGrass','LooseGravel','CompactGravel','QuestSlab','ArtRender','LiteratureCanopy','LibraryLetters'}<=names
sidewalks=json.loads((root/'source/generated.json').read_text('utf8'))['sidewalks']
assert len(sidewalks)>20
assert any('_GoalWhite' in n['name'] for n in nodes)
assert any('_StandTread' in n['name'] for n in nodes)
for name in ('new-asphaltSquare',):
 im=Image.open(d/(name+'.png'))
 assert im.size==(1440,810) and np.array(im.convert('L')).std()>8,name
center_matches=0
translations={tuple(round(v,2) for v in n.get('translation',[0,0,0])) for n in nodes}
for key in layout['osmReviewActions']:
 x,z=map(float,key.split(','))
 assert (round(x,2),0,round(z,2)) in translations,key
 center_matches+=1
assert center_matches==6
html=(root/'index.html').read_text('utf8')
assert gzip.decompress(base64.b64decode(html.split(', data="',1)[1].split('"',1)[0]))==data
res=dict(osmAdjustedModules=center_matches,bytes=len(data),glbNodes=len(doc['nodes']),uniquePrimitives=uv,uniqueTriangles=nt,numberSigns=len(marks),schoolCharacters=len(roof),embeddedImages=len(doc['images']),normalImages=len(normal),maxNormalLengthError=worst,PBR_roughness_metallic=roles)
(d/'audit.json').write_text(json.dumps(res,indent=2))
print(str(res)[:380])
