from pathlib import Path
from xml.etree import ElementTree as ET
from datetime import datetime, timezone
import csv,json,math,numpy as np

src = Path(__file__).resolve().parent
project = src.parent
osm = ET.parse(project/'assets/references/osm-campus.osm')
node = {int(n.get('id')):np.array([float(n.get('lon')),float(n.get('lat'))]) for n in osm.findall('node')}
ways = {int(n.get('id')):n for n in osm.findall('way')}
origin = np.array([125.389,43.91])
metres_per_degree = np.array([80200.,-111130.])

def tags(w):
    return {t.get('k'):t.get('v') for t in w.findall('tag')}

def points(w):
    return np.array([(node[int(n.get('ref'))]-origin)*metres_per_degree for n in w.findall('nd')])

def centroid(poly):
    ring=poly[:-1] if np.array_equal(poly[0],poly[-1]) else poly
    b=np.roll(ring,-1,axis=0)
    cross=ring[:,0]*b[:,1]-ring[:,1]*b[:,0]
    return ((ring+b)*cross[:,None]).sum(0)/(3*cross.sum()) if abs(cross.sum())>1e-4 else ring.mean(0)

def contains(poly,x,z):
    return sum((b>z)!=(d>z) and x<a+(z-b)*(c-a)/(d-b) for (a,b),(c,d) in zip(poly,poly[1:]))%2

# Fixed correspondences from the prior layout. No GCJ-02 point data enters the WGS84 fit.
anchors={330363592:(0,0),330363593:(0,32),330363594:(60,7),330365912:(-204,157),
    330365917:(-94,159),330365909:(-207,47),330365911:(-211,94),330366030:(4,140),
    330454175:(15,103),330454918:(60,91),330457538:(225,-185),330457673:(-47,-151),
    330458772:(408,-171),330363020:(-49,-89),330361463:(-88,-309),330361464:(44,-327)}
X=np.array([centroid(points(ways[i])) for i in anchors])
Y=np.array(list(anchors.values()))
a,b=X-X.mean(0),Y-Y.mean(0)
u,s,v=np.linalg.svd(a.T@b)
rot=u@v
ratio=s.sum()/(a*a).sum()
offset=Y.mean(0)-X.mean(0)@rot*ratio
residual=np.linalg.norm(X@rot*ratio+offset-Y,axis=1)
def local(w):
    return points(w)@rot*ratio+offset

def tight_box(p):
    answer=None
    for a,b in zip(p,p[1:]):
        f=b-a
        if np.linalg.norm(f)<1e-5: continue
        theta=math.atan2(f[1],f[0]);c,s=math.cos(theta),math.sin(theta)
        r=np.array([[c,-s],[s,c]])
        q=p@r;lo,hi=q.min(0),q.max(0)
        span=hi-lo
        area=span.prod()
        if answer is None or area<answer[0]:
            center=(lo+hi)@r.T/2
            w,d=span
            angle=-math.degrees(theta)
            if d>w:w,d,angle=d,w,angle+90
            angle=(angle+90)%180-90
            answer=area,center,w,d,angle
    return answer[1:]

campus=local(ways[330459515])
footprints={}
polygonal=[]
for i,w in ways.items():
    t=tags(w)
    if 'building' not in t: continue
    p=local(w)
    if len(p)<4 or not np.allclose(p[0],p[-1]) or not contains(campus,*centroid(p)):continue
    position,wid,depth,bearing=tight_box(p)
    polygonal.append(p)
    footprints[i]=dict(centroid=centroid(p).round(2).tolist(),bbox_center=position.round(2).tolist(),
        bbox_size=[round(float(wid),2),round(float(depth),2)],yaw=round(bearing,2),version=int(w.get('version','1')),
        edited=w.get('timestamp'),tags=t)
layout=json.loads((src/'layout.json').read_text('utf8'))
named={'教学综合楼':330363592,'新图书馆':330363593,'第二教学楼':330363594,'理科实验楼':330457673,
    '第一教学楼':330457650,'文科楼':330458605,'第三教学楼':330365912,'文科实验楼':330365917,
    '外国语学院':330457537,'旧图书馆':330457538,'长师会堂':330454175,'音乐学院':330454918,
    '美术学院':330366030,'体育馆':330457474,'十一舍':330364024,'十舍':330365909,'九舍':330365911,
    '弘毅堂':330363022,'敦品阁':330458879,'化学楼':330457155,'乒乓球馆':330458878,'五舍':330458772,
    '四舍':330458782,'六舍':330460024,'七舍':330460025}
actions=layout.get('osmReviewActions',{})
review=[]
for kind,name,x,z,w,d,h,heading in layout['buildings']:
    ident=named.get(name)
    f=footprints.get(ident)
    key=f'{x:g},{z:g}'
    action=actions.get(key)
    if action is None:
        if f: action='轮廓已核对，保留已验收模型或分翼近似'
        else: action='名称映射待核，保留既有模型'
    candidates=[]
    for i,footprint in footprints.items():
        delta=math.dist((x,z),footprint['centroid'])
        if delta<65:candidates.append((round(delta,1),i))
    row=dict(kind=kind,name=name,position=[x,z],matched_way=ident,outline=f,
             nearby=[dict(way=i,distance=delta) for delta,i in sorted(candidates)[:3]],decision=action)
    review.append(row)
    if f:print(name, [x,z,w,d,h,heading],ident,f['bbox_center'],f['bbox_size'],f['yaw'],round(math.dist([x,z],f['centroid']),1))
report=dict(source='https://api.openstreetmap.org/api/0.6/map?bbox=125.3822,43.9067,125.3964,43.916',
    copyright='© OpenStreetMap contributors, ODbL 1.0',
    campus=330459515,fit_rms_m=round(float(np.sqrt((residual**2).mean())),2),raw_footprints=len(footprints),
    footprint_count=len(review),mapped_count=sum(bool(r['outline']) for r in review),buildings=review,
    gate_sidewalks={str(i):local(ways[i]).round(2).tolist() for i in [330454932,330460594,330460626]},
    sports_outlines={str(i):local(ways[i]).round(2).tolist() for i in [330361463,330361464]})
(project/'assets/references/osm-review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
with (project/'assets/references/osm-review.csv').open('w',encoding='utf-8-sig',newline='') as f:
    csvw=csv.writer(f)
    csvw.writerow(['建筑','模型X','模型Z','OSM way','OSM轮廓长宽','最新地图编辑','本轮判断'])
    for r in review:
        outline=r['outline'] or {}
        csvw.writerow([r['name'],*r['position'],r['matched_way'] or '',outline.get('bbox_size',''),outline.get('edited',''),r['decision']])
print('Fit RMS:',report['fit_rms_m'],'metres; reviewed',len(review),'modules, map footprints',len(footprints))
