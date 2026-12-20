"""Dining halls. Run python source/dining.py with Pillow on Windows to recreate the two plaques.
Blender executes this file in build.py's namespace. All coordinates below are local metres.
"""
def _dining_plaques():
    from pathlib import Path
    from PIL import Image, ImageDraw, ImageFont
    dest=Path(__file__).resolve().parents[1]/'assets'/'textures'
    dest.mkdir(parents=True,exist_ok=True)
    titlefont=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',166)
    subfont=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',27)
    for key,cn,en,bg in [('hongyi','弘毅堂','H O N G Y I    H A L L',(116,40,32)),
                         ('dunpin','敦品阁','D U N P I N    H A L L',(27,67,70))]:
        im=Image.new('RGB',(1024,256))
        draw=ImageDraw.Draw(im)
        for j in range(256):
            draw.line((0,j,1024,j),tuple(round(c*(1.15-j*.0014)) for c in bg))
        draw.rectangle((9,9,1014,246),outline='#e1ba80',width=3)
        draw.rectangle((18,18,1005,237),outline='#ac8250',width=1)
        for x,t in zip((306,512,718),cn):
            draw.text((x+3,116),t,fill='#47291d',font=titlefont,anchor='mm',stroke_width=3)
            draw.text((x,112),t,fill='#ffdfa0',font=titlefont,anchor='mm',stroke_width=2)
        draw.text((512,212),en,fill='#ffebb3',font=subfont,anchor='mm')
        im.save(dest/(key+'.png'))

def _build_dining(key,X,Z,H,F):
    # Principal volumes fit entirely inside the layout envelopes, including the two entrance porticos.
    hong=key=='hongyi'
    accent='hongyiStone' if hong else 'dunpinStone'
    mat(key,tex=key+'.png')
    mat(accent,'b6aca0' if hong else '893246')
    W=X-4.8;D=Z-4.8
    top=H-1.72
    step=top/F
    box('limestone' if hong else 'ivory',0,top/2,0,W,top,D)
    box('stone',0,.38,0,W+.22,.76,D+.22)
    box('roof',0,top+.105,0,W+.4,.21,D+.4)
    for k in range(1,F+1):
        box('trim',0,step*k-.13,0,W+.53,.26,D+.53)
    for side in (0,1,2,3):
        a=side*pi/2
        c=cos(a);s=sin(a)
        span,depth=(W,D) if side%2==0 else (D,W)
        edge=depth/2
        entry=side==0 or side==(1 if hong else 3)
        def local(u,v):
            return c*u+s*(edge+v),c*(edge+v)-s*u
        def slab(m,u,y,v,w,h,d):
            x,z=local(u,v)
            box(m,x,y,z,w,h,d,a)
        def pane(m,u,y,v,w,h,nu=1,nv=1):
            x,z=local(u,v)
            panel(m,x,y,z,w,h,a,nu,nv)
        # Parapets, capstones and narrow shadow courses.
        slab('ledge',0,top+.44,-.12,span,.53,.23)
        slab('trim',0,top+.74,-.12,span+.16,.095,.35)
        slab('metal',0,top-.375,.065,span,.095,.19)
        for sign in (-1,1):
            slab(accent,sign*(span/2-.94),top*.49,.09,1.56,top*.98,.31)
            slab('trim',sign*(span/2-1.8),top*.49,.19,.18,top*.98,.28)
        # A whole bay is reserved for each stair core.
        bayCount=round((span-4)/4.35)
        if bayCount%2==0:bayCount+=1
        pitch=(span-4)/bayCount
        for j in range(bayCount):
            offset=j-bayCount//2
            u=pitch*offset
            if entry and abs(offset)<=1:continue
            if (not entry and offset==0) or (span>55 and j in (1,bayCount-2)):
                slab(accent,u,top/2,.15,pitch-.12,top,.5)
                pane('curtain',u,top*.512,.425,pitch*.67,top-.99,1,F)
                for sign in (-1,1):
                    slab('silver',u+sign*pitch*.34,top/2,.45,.092,top-.46,.18)
                continue
            for k in range(F):
                y=(k+.532)*step
                h=step*(.66 if k==0 else .59)
                w=pitch*(.86 if hong else .74)
                pane('curtain' if k==0 else ('warm' if (j+k)%4==0 else 'windows'),u,y,.055,w,h,1,1)
                slab('trim',u,y-h*.5-.056,.125,w+.24,.12,.34)
                if k==0 or not hong:
                    slab(accent,u,y+h*.5+.091,.1,w+.26,.16,.23)
            if j%2==0:
                slab('trim',u+pitch*.5,top/2,.15,.17,top,.32)
        if not entry:continue
        portal=pitch*3
        slab(accent,0,top*.5,.14,portal-.1,top,.43)
        pane('curtain',0,top*.52,.372,portal-1.65,top-.95,4,F)
        for j in (-1,1):
            u=j*(portal/2-.55)
            slab('trim',u,top*.5,.48,.68,top,.73)
            slab('stone',u,.58,.52,.9,1.16,.8)
        for j in range(-3,4):
            slab('silver',j*(portal-1.7)/6,top*.56,.44,.075,top*.78,.09)
        for j in range(2,F):
            slab('trim',0,j*step-.075,.52,portal-1.2,.24,.34)
        # Evidence in the 17.59 s and 18.95 s shots belongs to two different fronts.
        if hong:
            slab('silver',0,step+.112,1.06,portal+.45,.15,1.95)
            for j in (-1,1):
                slab('limestone',j*(portal/2+.5),top/2,.248,1.1,top,.42)
        else:
            slab(accent,0,step*.52,.47,portal+.56,step*1.04,.45)
            for u in (-3.6,0,3.6):
                pane('curtain',u,2.10,.76,3.43,3.78,2,1)
            slab('SunFascia',-2.5,step+.357,1.345,portal*.7,.795,2.02)
            slab('metal',-2.5,step-.065,1.345,portal*.7,.071,2.04)
            for u in [-6.2,1.18]:slab('silver',u,step/2,1.3,.105,step,.112)
        for j in (-1,0,1):
            if not hong:continue
            u=j*2.74
            pane('curtain',u,1.694,.53,2.57,2.72)
            for dx in (-1.32,0,1.32):slab('silver',u+dx,1.7,.573,.081,2.75,.1)
            for dx in (-.15,.15):slab('gold',u+dx,1.65,.667,.05,.58,.077)
            slab('silver',u,3.08,.59,2.69,.12,.2)
        for j in range(3):slab('paving',0,.065+j*.121,1.37-j*.21,portal-2.8,.13,2.02-j*.42)
    # Long roof lights over the dining area. The two halls deliberately use different patterns.
    roof=top+.21
    for j in range(4 if hong else 2):
        z=(j-1.5)*12 if hong else (j-.5)*15
        box('ledge',0,roof+.2,z,W*.46,.4,6.48)
        box('metal',0,roof+.425,z,W*.44,.08,6.18)
        flat('curtain',0,roof+.477,z,W*.426,5.85,6,2)
        for k in range(-5,6):box('silver',k*W*.042,roof+.518,z,.075,.087,6.12)
    for sign in (-1,1):
        x=sign*(W/2-3.7)
        box('silver',x,roof+.31,0,.77,.58,D*.76)
        for j in range(5):
            z=D*(j-2)*.17
            box('metal',x,roof+.24,z,2.54,.48,2.32)
            box('silver',x,roof+.67,z,2.42,.52,2.13)
            cyl('metal',x,roof+.94,z,.8,.21,n=12)
            cyl('silver',x,roof+1.15,z,.75,.09,n=12)
            cyl('roof',x,roof+1.24,z,.58,.07,n=12)
            for dx in [-.33,0,.33]:box('silver',x+dx,roof+1.35,z,.056,.063,.89)
        z=sign*(D*.5-3.96)
        box('limestone',0,roof+.67,z,9.4,1.34,4.5)
        box('silver',0,roof+1.4,z,9.76,.12,4.81)
    finish('buildings',key)

if 'bpy' in globals():
    mat('SunFascia','dfa531',rough=.52)
    _build_dining('hongyi',50,76,17,4)
    _build_dining('dunpin',41,54,15,3)
elif __name__=='__main__':
    _dining_plaques()
