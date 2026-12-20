"""Fill unmodeled ground with reeds or planted trees, using the existing vegetation meshes."""
rng_fill = random.Random(2426)
surface = L['surfacePlan']
planned = [surface['sportsTurfBridge'], surface['asphaltYard'], surface['fifthGravel']]
routes = [r['points'] for r in L['routes']]
ground_lines = L['roads'] + L['links'] + L['externalRoads']
extra_trees = []

def open_to_plant(x,z,spacing):
    if in_sports_connector(x,z) or in_video_apron(x,z):return False
    if any(inside(poly,x,z) for poly in planned):return False
    if not clear(x,z,4.0):return False
    if any(distance(x,z,a,b)<w*.5+5.5 for _,w,path in ground_lines for a,b in zip(path,path[1:])):return False
    if any(distance(x,z,(a[0],a[2]),(b[0],b[2]))<6.6
           for path in routes for a,b in zip(path,path[1:]) if min(a[1],b[1])<12.5):return False
    if any(hypot(x-X,z-Z)<spacing for X,Z,*_ in trees):return False
    if any(hypot(x-X,z-Z)<3.3 for X,Z,*_ in limits):return False
    stand = L['gymStand']
    sx,sz=stand['front']
    if abs(x-sx)<stand['width']/2+5 and sz-stand['promenade']-5<z<stand['back']+5:return False
    fx,fz,w,d=L['smallSoccer']
    if abs(x-fx)<w/2+3 and fz+d/2-1<z<fz+d/2+8:return False
    return True

def plant(x,z):
    t=rng_fill.random()
    kind='maple' if t<.55 else 'poplar' if t<.79 else 'fir'
    width=rng_fill.uniform(.72,1.14);height=rng_fill.uniform(.67,.99)
    place(kind,x,z,rng_fill.uniform(-pi,pi),(width,width,height))
    item=[round(x,2),round(z,2),kind,round(width,4),round(height,4)]
    trees.append(item)
    extra_trees.append(item)

# Interior layouts retain their verified planting. Add irregular clumps in open greens.
for _ in range(480):
    x=rng_fill.uniform(-337,444);z=rng_fill.uniform(-409,230)
    if inside(L['boundary'],x,z) and open_to_plant(x,z,19.5):
        plant(x,z)

# Beyond the mapped campus, use scattered groups along the retained road network.
# These are modeled landscape rather than mapped individual trees.
for X,Z in [(-515,-332),(-471,104),(-406,318),(-170,387),(80,392),(379,294),
            (527,47),(537,-268),(481,-513),(141,-543),(-143,-547),(-422,-543)]:
    for _ in range(17):
        x=X+rng_fill.uniform(-72,72);z=Z+rng_fill.uniform(-56,56)
        if not inside(L['boundary'],x,z) and open_to_plant(x,z,15.5):
            plant(x,z)
print('Landscape trees:', len(extra_trees))

