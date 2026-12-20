"""West entrance and streets, executed in the Blender build.py namespace.
The visible warehouse siding is scenery. No train or traffic schedule is inferred.
"""
def build_west_perimeter():
    mat('SidingSteel','b1b4b2',rough=.35,metal=.53)
    mat('WebRust','825441',rough=.81)
    mat('TieBrown','604d40')
    mat('Basalt','39454c')
    mat('WestBronze','e2bf7d',rough=.39,metal=.35)
    mat('CautionYellow','ffce44')
    mat('HedgeGreen','4f7636')
    westx,westz=L['westGate']
    mainx,mainz=L['gate']
    def ribbon(m,p,q,w,y,offset=0,tile=6,extension=0):
        x,z=p; u,v=q; a=-atan2(v-z,u-x)
        l=hypot(u-x,v-z)+extension*2
        flat(m,(x+u)*.5+offset*sin(a),y,(z+v)*.5+offset*cos(a),l,w,l/tile,w/tile,a)
    def label(text,x,y,z,w,h,ink,sign=-1,font='simhei.ttf'):
        # Convert fitted lettering to the same batched mesh as other details.
        path=pathlib.Path('C:/Windows/Fonts')/font
        if not path.is_file():return
        curve=bpy.data.curves.new('Lettering','FONT')
        curve.font=bpy.data.fonts.load(str(path),check_existing=True)
        curve.body=text;curve.extrude=.009;curve.resolution_u=3
        source=bpy.data.objects.new('Lettering',curve);scene.collection.objects.link(source)
        bpy.context.view_layer.update()
        obj=source.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=obj.to_mesh();mesh.calc_loop_triangles()
        coords=[tuple(i.co) for i in mesh.vertices]
        if coords:
            xs,ys,_=zip(*coords)
            sx=w/max(max(xs)-min(xs),.01);sy=h/max(max(ys)-min(ys),.01)
            def world(u,v,d):
                return (x+sign*d*min(sx,sy),y+sy*(v-(min(ys)+max(ys))/2),z-sign*sx*(u-(min(xs)+max(xs))/2))
            points=[world(*p) for p in coords]
            for tri in mesh.loop_triangles:
                if tri.area>1e-10:face(ink,[points[k] for k in tri.vertices])
        obj.to_mesh_clear();bpy.data.objects.remove(source,do_unlink=True);bpy.data.curves.remove(curve)
    # No confirmed west elevation: retain the road break and low kerbs only.
    for side in [-1,1]:
        box('stone',0,.075,side*5.47,4.3,.15,.272)
        box('road',0,.038,side*6.36,4.32,.082,1.54)
    finish('campus','westgate')

    def dist(x,z,p,q):
        dx,dz=q[0]-p[0],q[1]-p[1]
        t=max(0,min(1,((x-p[0])*dx+(z-p[1])*dz)/max(.001,dx*dx+dz*dz)))
        return hypot(x-p[0]-t*dx,z-p[1]-t*dz)
    roads=L['externalRoads']
    def near_junction(x,z,idx):
        if x<westx+7 and abs(z-westz)<13:return True
        if abs(x-mainx)<17 and abs(z-mainz)<82:return True
        return any(dist(x,z,p,q)<.5*width+4 for i,(_,width,path) in enumerate(roads) if i!=idx for p,q in zip(path,path[1:]))
    # Exact mitres at shared vertices, even with unequal street widths.
    assert len(roads)==3 and all(len(r[2])==2 for r in roads)
    for _,_,(p,q) in roads:
        for m,lo,hi,y in [('road',-1,1,.072),('paving',1,1,.025),('paving',-1,-1,.025)]:
            def edge(v,k,extra):
                # Signed offsets shared with adjacent edges.
                equations=[]
                for _,width,(A,B) in roads:
                    if v not in (A,B):continue
                    u,t=B[0]-A[0],B[1]-A[1];h=hypot(u,t)
                    nx,nz=-t/h,u/h;c=nx*A[0]+nz*A[1]
                    if c<0:nx,nz,c=-nx,-nz,-c
                    equations.append((nx,nz,c+k*(width/2+extra)))
                (a,b,c),(d,e,f)=equations
                return ((c*e-f*b)/(a*e-d*b),(a*f-c*d)/(a*e-d*b))
            ext=0 if m=='road' else 3.2
            patch(m,[edge(p,lo,0),edge(q,lo,0),edge(q,hi,ext),edge(p,hi,ext)],y)
    for idx,(name,width,path) in enumerate(roads):
        lanes=max(2,round((width-1.4)/7.6));half=width*.5
        spacing=(half-1.06)/lanes
        for j,(p,q) in enumerate(zip(path,path[1:])):
            x,z=p;u,v=q;l=hypot(u-x,v-z)
            if l<.02:continue
            a=-atan2(v-z,u-x);f=cos(a);e=sin(a)
            def at(t,off=0):return x+f*t+e*off,z-e*t+f*off
            y=.072
            for s in [-1,1]:

                for k in range(42,math.floor(l-42),6):
                    X,Z=at(k)
                    if near_junction(X,Z,idx):continue
                    for lane in range(lanes+1):
                        side=s*(.69+lane*spacing)
                        flat('gold' if lane==0 else 'line',*insert_height(at(k,side),y+.012),6.06 if lane in [0,lanes] else 2.8,.135,1,1,a)
                    if s==1:box('HedgeGreen',X,.265,Z,5.97,.52,.88,a)
                    X,Z=at(k,s*(half+3.66))
                    if near_junction(X,Z,idx):continue
                    box('HedgeGreen',X,.32,Z,5.96,.68,.91,a)
                    if (k-2)%36==0:
                        X,Z=at(k,s*(half+1.1))
                        cyl('metal',X,0,Z,.138,9.48,.08,7)
                        branch('silver',(X,9.4,Z),(X-e*s*2.54,10.13,Z-f*s*2.54),.09,n=5)
                        box('lamp',X-e*s*2.54,10.1,Z-f*s*2.54,.45,.17,1.33,a)
            # Locate the two entrance crossings on the closest lengths of street.
            for cx,cz in [(westx,westz),(mainx,mainz)]:
                t=((cx-x)*f-(cz-z)*e)
                if 0<=t<l and dist(cx,cz,p,q)<68:
                    for k in range(-int(half-1),int(half)):
                        X,Z=at(t+6,k+.5);flat('line',X,y+.023,Z,4.2,.49,1,1,a)
                    for s in [-1,1]:
                        X,Z=at(t+6+s*4.24,-s*half/2)
                        flat('line',X,y+.025,Z,.31,half-.8,1,1,a)
    # Beds and rail heads are continuous through the flush pedestrian crossing.
    rail=L['railway'];westz=rail[1][1]
    for p,q in zip(rail,rail[1:]):
        x,z=p;u,v=q;l=hypot(u-x,v-z);a=-atan2(v-z,u-x);f=cos(a);e=sin(a)
        if l<.01:continue
        ribbon('ballast',p,q,3.73,.067,tile=2.65)
        for side in [-1,1]:
            r=.754*side
            X=(x+u)*.5+e*r;Z=(z+v)*.5+f*r
            box('WebRust',X,.187,Z,l+.04,.081,.14,a)
            box('SidingSteel',X,.239,Z,l+.04,.044,.073,a)
        for k in range(round(l/.69)):
            t=(k+.5)*.69;X=x+t*f;Z=z-t*e
            if abs(Z-westz)<6.3:
                for side in [-1,0,1]:
                    r=side*1.31
                    box('road',X+e*r,.15,Z+f*r,.687,.165,1 if side else 1.27,a)
            else:
                box('TieBrown',X,.119,Z,.265,.101,2.68,a)
                for s in [-1,1]:
                    box('Basalt',X+e*s*.754,.168,Z+f*s*.754,.195,.04,.358,a)
    crossing=min(rail,key=lambda point:abs(point[1]-westz))[0]
    for s in [-1,1]:
        X=crossing+6*s;Z=westz+6.95*s
        cyl('silver',X,0,Z,.075,3.5,n=8)
        for k in range(9):cyl('red' if k%2 else 'line',X,k*.21,Z,.086,.2,n=8)
        for k in [-1,1]:
            branch('line',(X,2.81,Z-k*.65),(X,3.87,Z+k*.65),.094,n=6)
            for t in [-1,1]:
                branch('red',(X,3.34+t*.33,Z+k*t*.405),(X,3.34+t*.51,Z+k*t*.634),.098,n=6)
        box('Basalt',X,2.39,Z,.115,.65,1.8)
        box('CautionYellow',X+s*.062,2.39,Z,.034,.576,1.735)
        label('小心火车',X+s*.099,2.39,Z,1.46,.36,'Basalt',s)
    finish('roads','perimeter')

def insert_height(p,h):return (p[0],h,p[1])
build_west_perimeter()
