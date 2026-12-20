"""Pavement surfaces driven by the campus metre grid and the placed roadside trees."""

def install_surface_materials():
    mat('BrickSidewalk','b08071',rough=.89)
    mat('SoccerApron','4b9b8a',rough=.87)
    mat('PitchKerb','778270',rough=.80)

def pedestrian_surfaces(placed_trees):
    # The actual vehicle edges come from the canvas roads, so intersections interrupt the sidewalks.
    road_segments = [
        (name,width,p,q)
        for name,width,path in L['roads']+L['externalRoads']+L['links']
        if not name.startswith('木栈道')
        for p,q in zip(path,path[1:])
        if p!=q
    ]
    bricks=[]
    def collect(name,width,p,q):
        x,z=p;u,v=q
        length=hypot(u-x,v-z)
        fx,fz=(u-x)/length,(v-z)/length
        walk=2.2 if width>=7 else 1.75
        offset=width/2+walk/2+.13
        inventory={side:[] for side in [-1,1]}
        for X,Z,*_ in placed_trees:
            along=(X-x)*fx+(Z-z)*fz
            across=(Z-z)*fx-(X-x)*fz
            if -5 <= along <= length+5 and width/2+.6<=abs(across)<=width/2+8.1:
                inventory[1 if across>0 else -1].append(along)
        def point(t,s):
            return x+t*fx-s*offset*fz,z+t*fz+s*offset*fx
        def clear(X,Z):
            for _,other,p0,p1 in road_segments:
                if p0==p and p1==q:continue
                if distance(X,Z,p0,p1)<other/2+walk*.46:return False
            if distanceBox(X,Z,*L['smallSoccer'])<walk*.5:return False
            if any(distanceBox(X,Z,bx,bz,bw,bd,heading)<walk*.43
                   for _,_,bx,bz,bw,bd,_,heading in L['buildings']):return False
            if in_video_apron(X,Z):return False
            if any(inside(L['surfacePlan'][key],X,Z) for key in ('asphaltYard','sportsTurfBridge')):return False
            if distanceBox(X,Z,*L['lake']['center'],78,46)<1.9:return False
            return True
        for side,trees in inventory.items():
            if not trees:continue
            start=None
            step=length/math.ceil(length/.85)
            for i in range(math.ceil(length/.85)):
                T=(i+.5)*step
                X,Z=point(T,side)
                nearest=min(abs(T-tree) for tree in trees)
                good=nearest <= 16.5 and clear(X,Z)
                if good and start is None:start=i*step
                if start is not None and (not good or i==math.ceil(length/.85)-1):
                    end=(i+int(good))*step
                    if end-start>1.3:
                        A,B=point(start,side),point(end,side)
                        # Metre UVs are assigned by the material pass.
                        # Solid edge with a short slope down to the carriageway at each break.
                        ramp=min(1.28,(end-start)*.34)
                        def vertex(t,h,s):
                            X,Z=point(t,side)
                            return (X-fz*s*walk/2,h,Z+fx*s*walk/2)
                        sections=[(start,.057),(start+ramp,.179),(end-ramp,.179),(end,.057)]
                        for (a,ha),(b,hb) in zip(sections,sections[1:]):
                            face('BrickSidewalk',[vertex(a,ha,1),vertex(b,hb,1),vertex(b,hb,-1),vertex(a,ha,-1)])
                            for sign in (-1,1):
                                sideface=[vertex(a,-.014,sign),vertex(b,-.014,sign),vertex(b,hb,sign),vertex(a,ha,sign)]
                                face('BrickSidewalk',sideface[::sign])
                        for t,sign in ((start,1),(end,-1)):
                            face('BrickSidewalk',[vertex(t,-.014,1),vertex(t,.057,1),vertex(t,.057,-1),vertex(t,-.014,-1)][::sign])
                        bricks.append(dict(path=[A,B],width=walk))
                    start=None
    for name,width,p,q in road_segments:
        collect(name,width,p,q)
    slab=L['surfacePlan']['asphaltYard']
    patch('road',slab,.074)
    return bricks
