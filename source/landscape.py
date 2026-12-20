"""Blender landscape details. Geometry is accumulated in build.py by material."""
def waterside():
    cx,cz=L['lake']['center']
    for wx,wz in L['lake']['fountains']:
        x,z=wx-cx,wz-cz
        cyl('Basal',x,-1.38,z,.13,1.41,n=8)
        cyl('metal',x,.036,z,.74,.102,.62,24)
        cyl('silver',x,.138,z,.60,.05,.60,24)
        cyl('metal',x,.188,z,.18,.037,.13,12)
        for i in range(12):
            a=i*pi/6
            cyl('gold',x+.42*cos(a),.184,z+.42*sin(a),.036,.042,.028,6)
    # Faceted sandstone built from independent fractured, tapering rock strata.
    def rock(x,z,w,dep,h,ang):
        n=9;shear=R(-.29,.31)
        m=random.choice(['shale','shale','warmRock','shale'])
        levels=[(-.14,.93),(.17,1),(.32,.88),(.43,.97),(.69,.8),(.75,.86),(.88,.7),(1,.52)]
        prev=None
        angles=[i*2*pi/n+R(-.13,.13) for i in range(n)]
        radius=[R(.79,1.18) for _ in range(n)]
        for height,rr in levels:
            row=[]
            for i,t in enumerate(angles):
                d=rr*R(.93,1.09)*radius[i]
                a=d*cos(t)*w+shear*w*height;b=d*sin(t)*dep
                row.append((x+a*cos(ang)-b*sin(ang),h*(height+R(-.038,.038)),z+a*sin(ang)+b*cos(ang)))
            if prev:
                for i in range(n):
                    p=[prev[i],prev[i-1],row[i-1],row[i]]
                    face(m,p,(max(.33,math.dist(p[0],p[1])/2.9),max(.1,(p[2][1]-p[1][1])/3)))
            else:face('shale',row)
            prev=row
        face(m,row[::-1])
    for dx,dz,w,d,h in [(6,-2.6,3.2,2.9,3.7),(8.45,.4,2.7,2.6,4.9),(7.9,-3.6,2.67,2.8,5.5),(5.7,-4.25,1.85,1.94,4.7),(10.1,-1.8,1.75,2.27,3.86),(5.9,1.4,1.67,2.53,2.32),(8.7,3.2,2.89,1.74,1.82)]:
        rock(px+dx,pz+dz,w,d,h,R(-.6,.6))
    for i in range(19):
        a=i*pi*2/19
        rock(px+8+4.52*cos(a),pz-1.2+5*sin(a),R(.53,1.29),R(.58,1.54),R(.34,1.74),a)
    # sparse groups of reeds, not flat lake decals
    for j in [0,1,3,4,34,36,40,41,43,51,52,75,77,79,80,87]:
        t=j*pi/48
        x,z=pond(t,-.7)
        for i in range(16):
            X=x+R(-.85,.85);Z=z+R(-.48,.48);a=R(0,pi*2);h=R(.32,1.24)
            for k in [0,pi*.5]:
                dx=.055*cos(a+k);dz=.055*sin(a+k)
                p=[(X-dx,0,Z-dz),(X+dx,0,Z+dz),(X+.19*cos(a),h,Z+.19*sin(a))]
                face('olive',p);face('green',p[::-1])
def in_video_apron(x,z):
    return any(inside(poly,x,z) for poly in L['surfacePlan']['videoAprons'])

def square_scene():
    for apron in L['surfacePlan']['videoAprons']:
        patch('road',apron,.039)

    x,z,w,d=L['quest']
    mat('QuestSlab','b3b0a8',rough=.87)
    # Forecourt slabs continue to the avenue crossing, with a flush approach.
    flat('QuestSlab',x,.107,z,w,d)
    flat('QuestSlab',186,.063,-121,10.8,4.2)
    for bar in range(-6,7):
        flat('line',186+bar*.87,.064,-114.08,.44,7.2)
    for s in [-1,1]:
        if s<0:
            box('stonework',x,.098,z+s*(d/2-.22),w,.20,.43)
        else:
            for a,b in [(x-w/2,180.6),(191.4,x+w/2)]:
                box('stonework',(a+b)/2,.098,z+d/2-.22,b-a,.20,.43)
    include('flowerbeds.py')
    for X,Z,W,D in L['flowerBeds']:
        limits.append([X,Z,W,1.52,D])
        post(X,Z,0 if X<x else pi)
    for name,X,Z in [('lakeSign',-9,-77)]:
        box('stone',X,.29,Z,4.8,.55,1.04)
        box('Basal',X,1.13,Z,4.27,1.45,.43)
        panel(name,X,1.18,Z+.224,4.05,1.235)
        panel(name,X,1.18,Z-.224,4.05,1.235,pi)
    # Four-sided hall in the northeast, perimeter paving and court markings
    for name in ['hongyi','dunpin']:
        _,_,X,Z,W,D,H,A=next(b for b in L['buildings'] if b[0]==name)
        flat('brickpath',X,.032,Z,W+10,D+10,(W+10)/7,(D+10)/7)
        for sign in (-1,1):
            for k in range(-2,3):
                if abs(k)<1:continue
                xx=X+sign*(W*.5+1.8);zz=Z+k*D*.166
                box('bluestone',xx,.21,zz,1.85,.42,5.8)
                for j in [-2,0,2]:ball('shrub',xx,.72,zz+j,.91,.7,1.3,6)
    mat('eastGround','ae5352',rough=.87);mat('eastInlay','437866',rough=.84)
    for x,z,w,d in L['auxCourts']:
        flat('eastGround',x,.058,z,w,d)
        count=round(w/18)
        for i in range(count):
            xx=x-w*.5+(i+.5)*w/count
            flat('eastInlay',xx,.071,z,w/count-1.33,d-3)
            for s in [-1,1]:
                flat('line',xx+s*(w/count*.5-1.88),.081,z,.114,d-6)
                flat('line',xx,.084,z+s*(d*.5-3),w/count-3.76,.114)
            flat('line',xx,.082,z,w/count-3.76,.1)
def legacy_library():
    # Locally +Z leads from the old library to the western parking court after yaw=-90.
    wing(39,41,16.7,4,style='oldlibrary',skip=5.2)
    box('roof',1,17.29,-1,17,.59,9)
    for i in range(3):box('ledge',-7.4+i*2.2,17.51,5,1.84,1.61,3.62)
    for i in range(4):
        panel('windows',0,2.2+i*4.17,-20.55,9.83,2.27,pi,4,1)
    for s in [-1,1]:
        box('stone',s*5.49,8.24,20.76,1.1,16.48,.86)
        box('ledge',s*6.23,2.29,21.5,.48,4.5,2.04)
    panel('curtain',0,8.36,20.64,10.14,16.03,0,5,4)
    box('roof',0,4.89,22.09,12.91,.42,3.92)
    box('stonework',0,.31,21.28,12.7,.62,1.55)
    for i in range(5):
        h=.124*(i+1);box('stonework',0,h/2,23.72-i*.37,12.7,h,.374)
    for x in [-5.8,5.8]:
        cyl('trim',x,.39,22.69,.26,4.42)
        branch('silver',(x,1.06,23.86),(x,1.58,22.13),.053)
    mat('LibraryLetters',tex='oldlibrary-letters.png',leaf=True,rough=.83)
    panel('WingGlass',19.75,10.25,-1.35,28.5,12.4,pi/2,13,5)
    for j in range(14):
        box('silver',19.79,10.25,-15.6+j*2.19,.12,12.55,.085)
    for j in range(6):
        box('silver',19.8,4.05+j*2.48,-1.35,.14,.10,28.62)
    box('limestone',19.29,8.44,16.87,.94,16.9,5.52)
    panel('LibraryLetters',19.775,10.09,16.82,2.05,8.1,pi/2)
    finish('buildings','old')

