"""Features visible in the user's video, in world metres."""
mat('CourtPole','23453c',rough=.58,metal=.41)
mat('CourtPaint','dedcd0',rough=.83)
mat('TreeBox','a77841',rough=.62,metal=.26)
mat('RailStone','d4caba',rough=.85)
mat('LaneGold','c6a249',rough=.84)
def arc_mark(x,z,r,begin,end,y=.097):
    for k in range(32):
        t=begin+(end-begin)*k/32
        u=begin+(end-begin)*(k+1)/32
        line('CourtPaint',x+r*cos(t),z+r*sin(t),x+r*cos(u),z+r*sin(u),.085,y)
def court_lights(x,z,w,d,lanes):
    for k in range(1,lanes):
        X=x+(k/lanes-.5)*w
        # Lights stand on red strips between green courts.
        for s in [-1,1]:
            Z=z+s*(d*.26)
            box('CourtPole',X,.41,Z,.42,.79,.42)
            cyl('CourtPole',X,.15,Z,.084,7.35,n=8)
            box('CourtPole',X,7.41,Z,2.13,.092,.095)
            for side in [-1,1]:
                box('CourtPole',X+side*.907,7.48,Z,.832,.154,.528)
                box('lamp',X+side*.907,7.38,Z,.762,.065,.472)
                lampHeads.append([X+side*2.52,Z])
    for k in range(lanes):
        X=x+((k+.5)/lanes-.5)*w
        arc_mark(X,z,1.81,0,2*pi)
        for side in [-1,1]:
            Z=z+side*12.92
            arc_mark(X,Z,6.3,0 if side<0 else pi,pi if side<0 else 2*pi)
            arc_mark(X,z+side*8.68,1.77,0,2*pi)
            for u in [-2.37,2.37]:flat('CourtPaint',X+u,.095,z+side*11.61,.08,5.83)
            flat('CourtPaint',X,.096,z+side*8.71,4.8,.077)
            if x>200:
                cyl('CourtPole',X,.082,z+side*15.69,.112,3.52,n=8)
                box('CourtPole',X,3.42,z+side*14.6,.157,.142,2.38)
                box('RailStone',X,3.47,z+side*13.45,1.82,1.04,.105)
            for i in range(12):
                t,u=i*pi/6,(i+1)*pi/6
                branch('rust',(X+.236*cos(t),3.06,Z+.236*sin(t)),(X+.236*cos(u),3.06,Z+.236*sin(u)),.023,n=5)
court_lights(*L['auxCourts'][0],4)
court_lights(74,-181,99.5,35,5)
# Main field: penalty areas and centre circle, with subdued alternating grass stripes.
fx,fz,_,_=L['field']
arc_mark(fx,fz,8.1,0,2*pi)
for s in [-1,1]:
    for half,depth in [(17.1,14.8),(8.4,5.35)]:
        flat('line',fx+(50-depth)*s,.079,fz,.124,half*2)
        for end in [-1,1]:
            flat('line',fx+(50-depth/2)*s,.079,fz+end*half,depth,.124)
    flat('line',fx+39.5*s,.08,fz,.24,.24)
for x,z,name,scale,h,rotation in json.loads((root/'source'/'plantings.json').read_text('utf8')):
    if not (-103<z<41 and 8.4<abs(x-186)<11.7):continue
    cyl('RailStone',x,.017,z,.28*scale,1.47,.238*scale,n=9)
    for s in (-1,1):
        for t in (-1,1):
            box('TreeBox',x+s*.96,.26,z+t*.96,.033,.516,.033)
        box('TreeBox',x,.48,z+s*.96,1.96,.04,.038)
        box('TreeBox',x+s*.96,.48,z,.038,.04,1.96)
# Diagonal keep-clear box in front of the main stairs, separate from the bay markings.
def crosshatch(X,Z,W,D,height):
    for sign in [-1,1]:
        flat('LaneGold',X,height,Z+sign*D/2,W,.086)
        flat('LaneGold',X+sign*W/2,height,Z,.086,D)
        for i in range(-int(W/3+1),int(W/3+1)+1):
            a,b=max(-W/2,i*1.5-D/2),min(W/2,i*1.5+D/2)
            if b>a:line('LaneGold',X+a,Z+sign*(a-1.5*i),X+b,Z+sign*(b-1.5*i),.072,height+.001)
crosshatch(186,71.5,13.8,5.32,.077)
