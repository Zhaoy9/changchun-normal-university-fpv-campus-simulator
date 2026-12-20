"""Low plaza planters with stone cap, recessed soil, stems and layered foliage."""
def make_planter(x,z,w,d):
    rng=random.Random(round(x*73+z*37))
    base=.107
    box('BedFoot',x,base+.067,z,w,.134,d)
    wall=.19
    for side in (-1,1):
        Z=z+side*(d/2-wall/2-.025)
        X=x+side*(w/2-wall/2-.025)
        box('BedStone',x,base+.205,Z,w-.05,.25,wall)
        box('BedStone',X,base+.205,z,wall,.25,d-wall*2-.05)
        # Narrow grout joints and separately laid coping.
        for i in range(11):
            u=x-w/2+.025+(i+.5)*(w-.05)/11
            box('BedCap',u,base+.362,Z,(w-.05)/11-.012,.083,.252)
        for i in range(19):
            v=z-(d-2*wall-.05)/2+(i+.5)*(d-2*wall-.05)/19
            box('BedCap',X,base+.362,v,.255,.083,(d-2*wall-.05)/19-.012)
    flat('BedSoil',x,base+.319,z,w-.44,d-.44)
    # A broken, tapered hedge down the middle. Small leaf clusters vary in height.
    for k in range(56):
        p=(k+.5)/56
        Z=z+(p-.5)*(d-1.48)+rng.uniform(-.12,.12)
        for side in (-1,1):
            X=x+side*rng.uniform(.12,.72)
            crown=base+rng.uniform(.69,1.03)
            branch('BedTwig',(X,base+.32,Z),(X+side*.16,crown-.09,Z+.07),.023,.006,4)
            for j in range(36):
                angle=rng.uniform(0,2*pi)
                rad=rng.uniform(.07,.35)
                U=X+rad*cos(angle);V=Z+rad*sin(angle)
                Y=crown-rng.uniform(.0,.34)-.30*rad
                leaf=rng.uniform(.045,.10);width=leaf*.38
                def blade(along,across,height):
                    return (U+along*cos(angle)-across*sin(angle),Y+height,V+along*sin(angle)+across*cos(angle))
                shape=[blade(-leaf,0,-.032),blade(-leaf*.52,-width*.77,-.008),
                       blade(leaf*.16,-width,.006),blade(leaf*.68,-width*.58,.021),
                       blade(leaf,0,.029),blade(leaf*.61,width*.65,.020),
                       blade(leaf*.04,width,.008),blade(-leaf*.55,width*.68,-.013)]
                material=rng.choice(['BedLeaf','BedLeafLight','BedLeafDark'])
                ridge=blade(0,0,.025)
                for a,b in zip(shape,shape[1:]+shape[:1]):
                    face(material,[ridge,a,b])
    # Low groundcover breaks up the bare mulch at the edges of the hedge.
    for k in range(245):
        u=x+rng.uniform(-1.72,1.72);v=z+rng.uniform(-d/2+.54,d/2-.54)
        height=base+rng.uniform(.36,.50)
        for j in range(4):
            a=j*1.5708+rng.uniform(-.62,.62);c=cos(a);s=sin(a)
            size=rng.uniform(.065,.145)
            face(rng.choice(['BedLeaf','BedLeafDark','BedLeafLight']),[
                (u,height-.04,v),(u+c*size*.55-s*size*.29,height,v+s*size*.55+c*size*.29),
                (u+c*size,height+.032,v+s*size),(u+c*size*.56+s*size*.29,height-.012,v+s*size*.56-c*size*.29)])
    # Irregular low flowering clusters leave visible soil near the edge.
    for side in (-1,1):
        for k in range(6):
            U=x+side*rng.uniform(1.1,1.82)
            V=z+(k-2.5)*(d-1.65)/6+rng.uniform(-.36,.36)
            petals=rng.choice(['BedPetalRose','BedPetalIvory','BedPetalPink'])
            for j in range(rng.randint(18,30)):
                a=rng.uniform(0,2*pi);r=.29*sqrt(rng.random())
                u,v=U+cos(a)*r,V+sin(a)*r
                h=base+rng.uniform(.43,.68);flower=rng.uniform(.021,.045)
                branch('BedTwig',(u,base+.32,v),(u,h,v),.005,.002,4)
                for leaf in (-1,1):
                    face('BedLeafLight',[(u,h-.073,v), (u+leaf*.048,h-.036,v+.02),
                         (u+leaf*.079,h-.05,v), (u+leaf*.046,h-.062,v-.018)])
                angle=rng.uniform(0,2*pi)
                for i in range(5):
                    t=angle+i*2*pi/5;c=cos(t);s=sin(t)
                    face(petals,[(u,h,v),(u+c*flower*.53-s*flower*.45,h+.004,v+s*flower*.53+c*flower*.45),
                         (u+c*flower,h+.012,v+s*flower),(u+c*flower*.53+s*flower*.45,h+.007,v+s*flower*.53-c*flower*.45)])
                face('BedPollen',[(u-.007,h+.006,v-.005),(u,h+.009,v+.007),(u+.007,h+.006,v-.005)])

for name,colour,rough in [
    ('BedFoot','8c8b84',.94),('BedStone','aca99d',.86),('BedCap','c3c0b5',.78),('BedSoil','55483b',.97),
    ('BedTwig','5c6041',.9),('BedLeaf','486144',.85),('BedLeafDark','334736',.88),('BedLeafLight','637e48',.82),
    ('BedPetalRose','b25570',.8),('BedPetalIvory','ded4b3',.8),('BedPetalPink','cd8f99',.8),('BedPollen','c89a49',.85)]:
    mat(name,colour,rough=rough)
for x,z,w,d in L['flowerBeds']:
    make_planter(x,z,w,d)
