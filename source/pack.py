"""Produce a double-click offline browser build from local Three.js and Blender assets."""
from pathlib import Path
import json,base64,gzip,sys
src=Path(__file__).resolve().parent;root=src.parent
def read(f):return (src/f).read_text('utf8')
def packed(data):return base64.b64encode(gzip.compress(data,compresslevel=6,mtime=0)).decode()
def script(s):return json.dumps(s,ensure_ascii=False).replace('</','<\\/')
def bootstrap():
 modules={'core':'three.core.min.js','three':'three.module.min.js','utils':'BufferGeometryUtils.js','gltf':'GLTFLoader.js'}
 data={n:read('vendor/'+f).replace('./three.core.min.js','core').replace('../utils/BufferGeometryUtils.js','utils') for n,f in modules.items()}
 return '<script>const lib='+script(data)+""";
 const imports={};
 for(const [k,s] of Object.entries(lib))imports[k]=URL.createObjectURL(new Blob([s],{type:'text/javascript'}));
 const m=document.createElement('script');m.type='importmap';m.textContent=JSON.stringify({imports});document.head.append(m);
 async function unzip(data){let bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}
 </script>"""
if __name__=='__main__':
 meta=json.loads(read('generated.json'))
 if '--preview' in sys.argv:
  preview=Path(sys.argv[-1]).resolve()
  payload={k:packed((root/'models'/(v['file']+'.glb')).read_bytes()) for k,v in meta['models'].items()}
  preview.write_text('<!doctype html><meta charset=utf-8><style>body{margin:0}</style>'+bootstrap()+'<script>const GLBS='+script(payload)+'</script><script type=module>'+read('preview.js')+'</script>','utf8')
 else:
  js='\n'.join(read(n+'.js') for n in ['scene','lighting','seasons','fountain','flight','campus_weather','campus_tour','ui'])
  doc=read('app.html').replace('/*STYLE*/',read('ui.css')).replace('<!--BOOT-->','<!-- Three.js\n'+read('vendor/LICENSE')+'\n-->'+bootstrap())
  doc=doc.replace('/*CODE*/','const config='+read('layout.json')+', campusTourPlan='+read('campusTour.json')+', generated='+read('generated.json')+', data="'+packed((root/'models/campus/campus.glb').read_bytes())+'";\n'+js)
  (root/'index.html').write_text(doc,'utf8')
  print('Offline ready',len(doc))

