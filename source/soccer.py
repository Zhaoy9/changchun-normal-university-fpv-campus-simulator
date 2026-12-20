def football_goal(x,z,heading,width,height,net_depth):
    c,s=cos(heading),sin(heading)
    def point(u,y,v):return (x+c*u+s*v,y,z-s*u+c*v)
    def pipe(m,a,b,r):branch(m,point(*a),point(*b),r,n=6 if r>.018 else 4)
    left,right=-width/2,width/2
    ground=.046
    rope=.0054
    for u in (left,right):
        pipe('GoalWhite',(u,ground,0),(u,height,0),.052)
        pipe('GoalWhite',(u,ground,0),(u,ground,net_depth),.031)
        pipe('GoalWhite',(u,ground,net_depth),(u,height,-.003),.027)
        for k in range(1,8):
            p=k/8
            pipe('GoalCord',(u,height*p+ground*(1-p),0),(u,height*p+ground*(1-p),net_depth*(1-p)),rope)
    pipe('GoalWhite',(left,height,0),(right,height,0),.052)
    n=math.ceil(width/.21)
    for i in range(n+1):
        u=left+width*i/n
        pipe('GoalCord',(u,ground,net_depth),(u,height,0),rope)
    for k in range(1,10):
        p=k/10
        v=net_depth*(1-p)
        y=height*p+ground*(1-p)
        pipe('GoalCord',(left,y,v),(right,y,v),rope)

def build_small_pitch():
    x,z,w,d=L['smallSoccer']
    grass_h,line_h=.046,.064
    east,south=x+w/2,z+d/2
    for side in (-1,1):
        box('SmallTurfEdge',x,.015,z+side*(d/2-.016),w,.06,.032)
    box('SmallTurfEdge',x-w/2+.016,.015,z,.032,.06,d)
    for i in range(14):
        flat('SmallTurfA' if i%2 else 'SmallTurfB',x,grass_h,z+d*((i+.5)/14-.5),w,d/14)
    play_w,play_d=w-5,d-8
    flat('line',x,line_h,z,play_w,.096)
    for i in range(48):
        a,b=i*pi/24,(i+1)*pi/24
        line('line',x+5.1*cos(a),z+5.1*sin(a),x+5.1*cos(b),z+5.1*sin(b),.091,line_h)
    for sign in (-1,1):
        end=z+sign*play_d/2
        flat('line',x,line_h,end,play_w,.10)
        flat('line',x+sign*play_w/2,line_h,z,.10,play_d)
        for box_width,setback in [(24,10.5),(12,4)]:
            flat('line',x,line_h,end-sign*setback,box_width,.1)
            for edge in (-1,1):
                flat('line',x+edge*box_width/2,line_h,end-sign*setback/2,.1,setback)
        for sx in (-1,1):
            X=x+sx*play_w/2
            pts=[(X-sx*.93*cos(k*pi/20),end-sign*.93*sin(k*pi/20)) for k in range(11)]
            for a,b in zip(pts,pts[1:]):line('line',*a,*b,.086,line_h+.001)
        football_goal(x,end,0 if sign>0 else pi,5.2,2.12,1.55)

    # Continue the turf to the athletics parcel. Hard paving stays at the south entrance.
    assert east==L['field'][0]-L['field'][2]/2 and [z,d]==L['field'][1::2]
    apron_depth=6.05
    split=x+4.4
    flat('BrickSidewalk',(x-w/2+split)/2,.079,south+apron_depth/2,split-(x-w/2),apron_depth)
    flat('SoccerApron',(east+split)/2,.080,south+apron_depth/2,east-split,apron_depth)
    flat('PitchKerb',x,.082,south+.097,w,.194)
    for X in [x-17,x-7,x+7,x+17]:
        football_goal(X,south-1.32,0,3.08,1.68,1.24)
    # Green mesh stops before the entry and leaves the shared grass open.
    fence_z=south+apron_depth+.12
    fence_end=x-11.3
    fence_start=x-w/2+.6
    count=math.ceil((fence_end-fence_start)/3.3)
    for i in range(count+1):
        u=fence_start+(fence_end-fence_start)*i/count
        box('PitchPlinth',u,.22,fence_z,.44,.44,.43)
        cyl('PitchPole',u,.34,fence_z,.072,2.93,n=8)
    for y in [.45,3.22]:
        box('PitchPole',(fence_start+fence_end)/2,y,fence_z,fence_end-fence_start,.052,.052)
    panel('PitchMesh',(fence_start+fence_end)/2,1.84,fence_z,fence_end-fence_start,2.77,0,
          (fence_end-fence_start)/.92,2.77)
build_small_pitch()
