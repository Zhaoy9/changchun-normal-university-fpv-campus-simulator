"""Lake-local geometry. The walkway approaches the open south side."""
mat('LakeDeck','79513d',rough=.81)
mat('LakeDeckB','805944',rough=.79)
mat('LakePiers','412d28',rough=.65)
mat('LakeRoof','342c29',rough=.66)
mat('ShoreIron','382b28',rough=.45,metal=.35)
mat('OchreKerb','c8993f',rough=.82)

def deck_rail(a,b,base,spacing=.18):
    length=math.dist(a,b)
    for y,thick in ((.13,.078),(1.0,.097)):
        branch('ShoreIron',(a[0],base+y,a[1]),(b[0],base+y,b[1]),thick/2,n=6)
    count=math.ceil(length/spacing)
    for i in range(count+1):
        t=i/count
        x,z=(a[j]*(1-t)+b[j]*t for j in [0,1])
        w=.079 if i%8==0 else .034
        box('ShoreIron',x,base+.522,z,w,.967,w)

def lake_house():
    deck=L['lake']['deck']
    width,depth,roof=deck['width'],deck['depth'],deck['roofHeight']
    box('LakePiers',px,.346,pz,width,.66,depth)
    for i in range(34):
        box('LakeDeckB' if i%3 else 'LakeDeck',px,.709,pz+depth*((i+.5)/34-.5),width+.08,.1,depth/34-.007)
    for s in [-1,1]:
        for t in [-1,1]:
            x,z=px+s*2.67,pz+t*2.35
            box('LakePiers',x,(roof+.72)/2,z,.436,roof-.72,.436)
            box('LakeRoof',x,1.02,z,.49,.54,.49)
            box('LakeRoof',x,roof-.35,z,.75,.23,.75)
        box('LakePiers',px+s*2.67,roof-.18,pz,.31,.43,depth+.6)
        box('LakePiers',px,roof-.18,pz+s*2.35,width+.64,.43,.32)
        deck_rail((px+s*3.14,pz-2.85),(px+s*3.14,pz+2.89),.76)
        deck_rail((px+s*3.14,pz+2.89),(px+s*1.59,pz+2.89),.76)
    deck_rail((px-3.14,pz-2.85),(px+3.14,pz-2.85),.76)
    for i in range(15):
        box('LakePiers',px+(i-7)*.5,roof+.038,pz,.142,.215,depth+1.1)
    for y,w,d,h in [(roof+.237,width+1.26,depth+1.38,.235),(roof+.433,width+1.45,depth+1.6,.145),(roof+.53,width+.52,depth+.62,.053)]:
        box('LakeRoof',px,y,pz,w,h,d)
    for i in range(45):
        dz=3.2+(i+.5)*.182
        box('LakeDeckB' if i%3 else 'LakeDeck',px,.697,pz+dz,3.21,.112,.176)
    for s in [-1,1]:
        box('LakePiers',px+s*1.41,.531,pz+7.27,.205,.24,8.24)
        for j in range(4):box('LakePiers',px+s*1.41,.224,pz+4.1+2.16*j,.21,.485,.21)
        deck_rail((px+s*1.59,pz+2.89),(px+s*1.59,pz+11.35),.749)
    for i in range(4):
        h=.61-.14*i
        box('LakeDeck',px,h/2,pz+11.55+i*.365,3.21,h,.37)
lake_house()

def lakeside_boardwalk():
    # Keep the stone revetment beneath the deck and follow the polygon rather than an ellipse.
    for j in range(38,85):
        start,end=j*pi/48,(j+1)*pi/48
        a,b=pond(start,.37),pond(end,.37)
        n=math.ceil(math.dist(a,b)/.168)
        for k in range(n):
            u=start+(end-start)*(k+.016)/n
            v=start+(end-start)*(k+.984)/n
            pts=[]
            for angle,r in [(u,.16),(v,.16),(v,2.78),(u,2.78)]:
                x,z=pond(angle,r)
                pts.append((x,.559,z))
            face('LakeDeckB' if k%3 else 'LakeDeck',pts)
        deck_rail(a,b,.56,.196)
        x,z=pond(start,2.77)
        u,v=pond(end,2.77)
        branch('OchreKerb',(x,.57,z),(u,.57,v),.078,n=6)
lakeside_boardwalk()
