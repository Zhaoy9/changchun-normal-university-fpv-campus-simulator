from pathlib import Path
import subprocess,sys,json,math
root=Path(__file__).resolve().parents[1]
film=root/'film'
p=film/'Changji-FPV-80s.mp4'
meta=json.loads((film/'verification.json').read_text('utf8'))
assert meta['gateInscriptions'] and not set(meta['gateInscriptions']).intersection(meta['hidden'])
rows=json.loads((film/'trace.json').read_text('utf8'))
r=subprocess.run([sys.argv[1],'-hide_banner','-v','error','-i',str(p),'-map','0:v','-vf','scale=96:54,format=gray','-f','rawvideo','pipe:1'],capture_output=True,check=True)
assert not r.stderr
pixels=96*54
assert len(r.stdout)==pixels*2400
levels=[sum(r.stdout[i:i+pixels])/pixels for i in range(0,len(r.stdout),pixels)]
assert min(levels)>15 and max(levels)<245
assert len(rows)==meta['frames']==2400
assert all(a['metres']<=b['metres'] for a,b in zip(rows,rows[1:]))
changes={row['stage']:row['frame']/30 for row in reversed(rows)}
firstSnow=next(r for r in rows if r['stage']=='晴转雪')
assert math.dist(firstSnow['xyz'],[11,9,-51])<1, firstSnow
assert meta['seconds']==80 and not meta['errors']
assert list(changes)[::-1]==['晴天','晴转雪','雪天','雪转雨','雨天']
assert all(math.dist(row['xyz'],rows[-1]['xyz'])<1e-9 and math.dist(row['angles'],[-90,-720,0])<1e-9 for row in rows[-150:])
assert any(row['stage']=='雨天' and abs(row['xyz'][0])<5 and row['xyz'][1]<10 for row in rows)
maximum=[max(abs(a['angles'][k]-b['angles'][k]) for a,b in zip(rows,rows[1:])) for k in range(3)]
speeds=[(b['metres']-a['metres'])*30 for a,b in zip(rows,rows[1:])]
import statistics
sectors={str(t):round(statistics.mean(speeds[t*30:t*30+30]),2) for t in range(80)}
assert all(row['xyz'][1]>=3.9 for row in rows)
assert max(maximum)<3.4
out=dict(meanVirtualMetresPerSecond=sectors,decoded=len(levels),luma=[min(levels),max(levels)],firstFrameSeconds=dict(reversed(changes.items())),maxDegreesPerFrame=maximum,stillFrames=150,bytes=p.stat().st_size)
print(out)
(film/'decoded.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
