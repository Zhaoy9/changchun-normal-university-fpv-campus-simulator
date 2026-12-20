from pathlib import Path
import json
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent.parent
cfg=json.loads((root/'source/layout.json').read_text('utf8'))
route=json.loads((root/'comparison/route-probe.json').read_text('utf8'))
path=route['points']
total=route['length']
scale=.546
ox,oy=298,381
project=lambda x,z:(ox+x*scale,oy+z*scale)

def point_list(points):
 return ' '.join(f'{u:.2f},{v:.2f}' for u,v in (project(x,z) for x,z in points))

def rect(x,z,w,d,fill,angle=0):
 u,v=project(x,z)
 return f'<rect x="{u-w*scale/2:.2f}" y="{v-d*scale/2:.2f}" width="{w*scale:.2f}" height="{d*scale:.2f}" transform="rotate({-angle} {u} {v})" fill="{fill}"/>'

def label(x,y,txt,size=15,color='#e6ede9',weight=400,anchor='start'):
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(txt)}</text>'

parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="850" viewBox="0 0 1160 850" font-family="Microsoft YaHei, PingFang SC, sans-serif">
<title>长春师范大学长吉校区全校巡游路线</title>
<rect width="1160" height="850" fill="#131e24"/>
<rect x="19" y="73" width="782" height="705" rx="13" fill="#1b292f" stroke="#3c535b"/>
<rect x="819" y="73" width="320" height="705" rx="13" fill="#1b292f" stroke="#3c535b"/>
''']
parts += [label(28,45,'长春师范大学 · 长吉校区自动巡游',28,'#edf4ef',600)]
parts.append('<defs><clipPath id="mapPanel"><rect x="20" y="74" width="780" height="703" rx="12"/></clipPath></defs>')
parts.append('<g clip-path="url(#mapPanel)">')
parts.append(f'<polygon points="{point_list(cfg["boundary"])}" fill="#53614e" stroke="#9ca68f" stroke-width="2"/>')
for x,z,w,d in [cfg['smallSoccer'],cfg['field'],cfg['court'],*cfg['auxCourts']]:
 parts.append(rect(x,z,w,d,'#566e60'))
parts.append('<ellipse cx="322" cy="202" rx="43" ry="22" stroke="#ac7261" stroke-width="6" fill="none"/>')
for key in ('quest','plaza'):
 parts.append(rect(*cfg[key],'#7c807a'))
parts.append(f'<polygon points="{point_list(cfg["lake"]["shore"])}" fill="#36788a"/>')
for _,width,road in cfg['roads']:
 parts.append(f'<polyline points="{point_list(road)}" fill="none" stroke="#303e43" opacity=".8" stroke-width="{width*scale:.2f}"/>')
nw,sw=cfg['externalRoads'][0][2]
ne=cfg['externalRoads'][1][2][1]
parts.append(f'<polygon points="{point_list([nw,sw,ne])}" fill="none" stroke="#62777c" stroke-width="12" stroke-linejoin="miter"/>')
parts.append(f'<polygon points="{point_list([nw,sw,ne])}" fill="none" stroke="#344d55" stroke-width="1.5" stroke-linejoin="miter"/>')
for kind,name,x,z,w,d,h,a in cfg['buildings']:
 parts.append(rect(x,z,w,d,'#9ea5a0' if kind in ('tower','hongyi','dunpin') else '#687982',a))

def marker(x,z,text,color):
 u,v=project(x,z)
 parts.append(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="11" fill="{color}" stroke="#142329" stroke-width="2"/>')
 parts.append(label(f'{u:.1f}',f'{v+4:.1f}',text,12,'#102328',700,'middle'))

def track(i,j,color):
 points=point_list((x,z) for x,_,z in path[i:j+1])
 parts.append(f'<polyline points="{points}" fill="none" stroke="#16282f" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
 parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"/>')

parts.append('</g>')
palette=['#ffcd79','#e5f6ff','#6ccdea']
edges=[0,*[round(e['at']/total*(len(path)-1)) for e in route['events']],len(path)-1]
for i,col in enumerate(palette):track(edges[i],edges[i+1],col)
for i,zone in enumerate(route['zones'],1):
 if zone['key']=='overview':
  x,_,z,_=route['frame']
 elif zone['key']=='tower':
  x,z=-14,-10
 elif zone['key']=='return':
  x,z=-44,-68
 else:
  j=round((zone['from']+(zone['to']-zone['from'])*.48)/total*(len(path)-1))
  x,_,z=path[j]
 marker(x,z,str(i),'#dce8d6')
 parts.append(label(842,126+i*35,str(i),14,'#b3cfba',700))
 parts.append(label(871,126+i*35,zone['name'],14))
for t,event in zip(('雪','雨'),route['events']):
 x,_,z=event['point'];marker(x,z,t,'#e5f6ff' if t=='雪' else '#6ccdea')
parts.append(label(844,119,'飞行覆盖',22,'#edf4ef',650))
for i,(name,desc) in enumerate([('晴天','校门起飞，沿大道加速'),('主楼左侧 · 转雪','面向主楼，从左侧渐变'),('弘毅堂入口 · 转雨','减速带到入口再渐变')]):
 y=594+i*52
 parts.append(f'<rect x="845" y="{y-11}" width="21" height="4" rx="2" fill="{palette[i]}"/>')
 parts.append(label(879,y,name,16,'#ebf4ef',600))
 parts.append(label(879,y+21,desc,12,'#b0c1c2'))
parts.append(label(32,817,'11 雨中回到主楼正面，再升至 12 校园中心上空，正俯视停留 5 秒。',15,'#aec2c3'))
parts.append('<g transform="translate(751 694) rotate(12)"><path d="M0 -12L6 9L0 5L-6 9Z" fill="#edf4ef"/><text y="28" fill="#d8e3da" text-anchor="middle" font-size="14">北</text></g>')
parts.append('</svg>')
(root/'comparison/full-tour-map.svg').write_text('\n'.join(parts),'utf8')
