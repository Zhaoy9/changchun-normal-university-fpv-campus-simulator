"""Check the actual web GLB rather than just the layout paths."""
from audit import attr,buffer,doc,root,layout,nodes,d
from collections import Counter
import numpy as np,json,math
roads=layout['externalRoads']
refs=Counter(tuple(point) for _,_,path in roads for point in path)
assert len(roads)==3 and all(len(path)==2 for _,_,path in roads) and len(refs)==3 and set(refs.values())=={2}
node,=[n for n in nodes if n['name'].startswith('perimeter_road')]
assert not set(node).intersection({'matrix','translation','scale','rotation'})
pr,=doc['meshes'][node['mesh']]['primitives']
assert doc['materials'][pr['material']]['name']=='road'
a=doc['accessors'][pr['indices']]
v=doc['bufferViews'][a['bufferView']]
ii=np.frombuffer(buffer,dtype={5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0))
tri=attr(pr['attributes']['POSITION'])[ii].reshape(-1,3,3).astype(float)
tri=tri[np.isclose(tri[:,:,1],.072).all(axis=1)]  # Exclude the railway crossing blocks
assert len(tri)==6 and np.allclose(tri[:,:,1],.072)
assert np.all(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,1]>0)
tri=tri[:,:,[0,2]]
assert len(np.unique(tri.reshape(-1,2),axis=0))==6
def contains(points):
    e=np.roll(tri,-1,axis=1)-tri
    offset=points[:,None,None,:]-tri
    return ((e[:,:,0]*offset[:,:,:,1]-e[:,:,1]*offset[:,:,:,0])<.2).all(axis=2).any(axis=1)
g=json.loads((root/'source/generated.json').read_text('utf8'))
trees=np.array([t[:2] for t in g['trees']])
cars=[o for o in g['obstacles'] if 4.36 in o[2:]]
assert len(cars)==25
assert not np.any((abs(trees[:,0]+40)<2)&(abs(trees[:,1]+327)<48.5))
report={'cars':len(cars),'corners':list(refs),'triangles':len(tri),'segments':[]}
for name,width,path in roads:
    a,b=np.array(path)
    length=math.dist(a,b)
    u=(b-a)/length
    n=np.array([-u[1],u[0]])
    s=np.linspace(a,b,math.ceil(length*2)+1)
    # Include the shared corners, test both sides short of the acute intersections.
    checks=np.concatenate([s,s[100:-100]+n*.375*width,s[100:-100]-n*.375*width])
    assert contains(checks).all(),name
    dist=np.linalg.norm(trees-a-np.clip((trees-a)@u,0,length)[:,None]*u,axis=1)
    clearance=dist.min()-width/2
    assert clearance>0,(name,clearance)
    report['segments'].append(dict(name=name,metres=round(length,2),samples=len(checks),minTreeCenterFromEdge=round(float(clearance),2)))
for file in ['source/flight.js','index.html']:
    copy=root/'previous/index.html' if file=='index.html' else root/file
    orig=root.parent/'return26'/file
    if orig.exists():assert copy.read_bytes()==orig.read_bytes(),file
oldRoute=root.parent/'loop26/source/campusTour.json'
if oldRoute.exists():
    def points(path):return [part['points'] for part in json.loads(path.read_text('utf8'))]
    assert points(oldRoute)==points(root/'source/campusTour.json')
print(report)
(d/'triangle-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
