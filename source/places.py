"""Generate an evidence-status diagram without assigning speculative coordinates."""
from pathlib import Path
import math,json
src=Path(__file__).resolve().parent
out=src.parent/'comparison'
L=json.loads((src/'layout.json').read_text('utf8'))
parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="1540" height="940" viewBox="0 0 1540 940">
<style>text{font-family:"Microsoft YaHei",sans-serif;fill:#182d37}.sm{font-size:17px;fill:#4f656d}.big{font-weight:bold;font-size:26px}.label{font-size:16px;font-weight:bold;fill:#102c34;paint-order:stroke;stroke:#f9faf6;stroke-width:4.5px;stroke-linejoin:round}</style>
<rect width="1540" height="940" fill="#f3f6f2"/><rect x="1020" width="520" height="940" fill="#e5eeeb"/>
<text x="50" y="57" font-size="29" font-weight="bold">长吉校区 · 路网与地标定位复核</text>
<text x="50" y="89" class="sm">北向示意　/　部分轮廓参考 © OpenStreetMap contributors</text>
<path d="M89 147 L80 176 L89 171 L98 176 Z" fill="#182d37"/><text x="89" y="139" text-anchor="middle" font-weight="bold">N</text>
<g transform="translate(458 599) rotate(-12.1)">''']
def poly(points,fill='none',stroke='none',w=1,closed=False):
 t='polygon' if closed else 'polyline'
 pts=' '.join(f'{x},{z}' for x,z in points)
 parts.append(f'<{t} points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
def rect(x,z,w,d,c,a=0):
 parts.append(f'<rect x="{-w/2}" y="{-d/2}" width="{w}" height="{d}" transform="translate({x} {z}) rotate({-a})" fill="{c}"/>')
poly(L['boundary'],'#e2d5bf','#66857d',2,True)
for p in L['greenAreas']:poly(p,'#c7dbbb',closed=True)
for k,p in L['hardscape']:poly(p,'#bec3c4' if k=='park' else '#cfbea4',closed=True)
for _,w,p in L['externalRoads']:poly(p,stroke='#b7bec1',w=w)
for name,w,p in L['roads']:poly(p,stroke='#aa977a' if name=='步道' else '#9fa8aa',w=w)
poly(L['railway'],stroke='#434f57',w=2.5)
poly(L['lake']['shore'],'#7ebcd0',closed=True)
poly(L['surfacePlan']['fifthGravel'],'#aa977a',closed=True)
poly(L['surfacePlan']['concrete'],'#b1b0a7',closed=True)
G=json.loads((src/'generated.json').read_text('utf8'))
for item in G['sidewalks']:poly(item['path'],stroke='#b07b67',w=item['width'])
for apron in L['surfacePlan']['videoAprons']:poly(apron,'#8c9394',closed=True)
poly(L['surfacePlan']['sportsTurfBridge'],'#91ad89',closed=True)
rect(*L['smallSoccer'],'#91ad89')
stand=L['gymStand'];sx,sz=stand['front'];depth=stand['rows']*stand['tread'];bank=(stand['width']-stand['centralAisle'])/2
for side in [-1,1]:rect(sx+side*(stand['centralAisle']+bank)/2,sz+depth/2,bank,depth,'#afaaa1')
for r in [L['court'],*L['auxCourts'],L['field']]:rect(*r,'#cb8672')
rect(*L['quest'],'#ede0b3')
rect(*L['plaza'],'#777e80')
for k,n,x,z,w,d,h,a in L['buildings']:rect(x,z,w,d,'#77919a',a)
for name,w,p in L['links']:poly(p,stroke='#9fa8aa' if '六舍' in name else '#aa977a',w=w)
for k,n,x,z,w,d,h,a in L['buildings']:
 if k not in ['fifthWest','sixSouth','sixEast']:continue
 t=math.radians(a)
 poly([(x+u*math.cos(t)+d/2*math.sin(t),z-u*math.sin(t)+d/2*math.cos(t)) for u in (-w/2,w/2)],stroke='#bd4b28',w=5)
def text(x,y,t):
 parts.append(f'<text class="label" text-anchor="middle" transform="translate({x} {y}) rotate(12.1)">{t}</text>')
for x,z,n in [(-339,37,'西门'),(186,64,'南门'),(193,-139,'求索广场'),(225,-186,'旧图书馆'),(192,-55,'求索大道'),(0,4,'教学综合楼'),(0,-38,'尚德广场'),(-49,-85,'翠柳湖'),(0,38,'新图书馆'),(39,-317,'操场'),(309,-245,'篮球场'),(311,-168,'排球场'),(72,-176,'篮球场'),(207,-261,'六舍'),(206,-350,'七舍'),(411,-171,'五舍'),(-227,-65,'弘毅堂'),(337,-318,'敦品阁')]:text(x,z,n)
text(*L['smallSoccer'][:2],'小足球场')
parts.append('</g>')
for y,t in [(78,'尚未定位的地标'),(156,'01　刻字景观石'),(338,'02　国旗台'),(545,'已核查的空间关系')]:
 parts.append(f'<text x="1060" y="{y}" class="big">{t}</text>')
for y,t in [(195,'缺少能同时看清刻字、石体和背景楼栋的'),(225,'同地点影像，无法确定朝向与落点。'),(260,'未添加模型、地图针或碰撞。'),(378,'楼顶国旗照片不能证明地面旗台位置。'),(408,'未找到可定位基座和台阶的近期视角。'),(443,'未在广场或操场中心预设位置。'),(590,'求索广场在旧馆南侧，保留铺装和地图名。'),(624,'尚德广场在教学综合楼北侧，两处相互独立。'),(659,'五舍通行带为石子路，六七舍之间保留水泥。'),(711,'棕红线　首层店面示意范围'),(744,'砖红色　种树道路旁的人行道'),(777,'浅黄块　广场范围'),(868,'定位依据见 assets/references/reference.md')]:
 parts.append(f'<text x="1060" y="{y}" class="sm">{t}</text>')
parts.append('</svg>')
(out/'locations.svg').write_text(''.join(parts),'utf8')
