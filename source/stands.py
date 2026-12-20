"""Gym-facing straight. The upper walk is level, with two banks and a central route."""
def build_gym_stands():
    stand = L['gymStand']
    x, front = stand['front']
    width, gap, rows, rise, tread, podium = (stand[k] for k in
        ('width', 'centralAisle', 'rows', 'rise', 'tread', 'walkHeight'))
    mat('StandStone','aba9a3',rough=.89)
    mat('StandTread','c5c3bb',rough=.86)
    mat('StandEdge','787974',rough=.82)
    mat('StandRail','edece6',rough=.55,metal=.24)
    mat('StandPanel','596068',rough=.79)
    wall = stand['back']
    lip = front - stand['promenade']
    def railing(a,b,y,z):
        span = b-a
        for h in (.12, .94):
            box('StandRail',(a+b)/2,y+h,z,span,.055,.055)
        bars = math.ceil(span/.245)
        for i in range(bars+1):
            w = .052 if i%6==0 else .024
            box('StandRail',a+span*i/bars,y+.47,z,w,.94,w)
    for side in (-1,1):
        a,b = sorted([x+side*gap/2,x+side*width/2])
        mid = (a+b)/2
        box('StandStone',mid,podium/2,(wall+lip)/2,b-a,podium,wall-lip)
        box('StandTread',mid,podium-.045,(lip+front)/2,b-a+.06,.11,front-lip+.35)
        box('StandEdge',mid,podium-.18,lip-.04,b-a,.095,.15)
        cx = mid + side*9
        railing(a,cx-1.16,podium,lip+.09)
        railing(cx+1.16,b,podium,lip+.09)
        for i in range(14):
            u = a+(b-a)*(i+.5)/14
            box('StandEdge',u,podium/2,lip-.045,.044,podium,.11)
            if i in (2,9,10):
                box('StandPanel',u,1.34,lip-.063,2.34,2.68,.14)
                for dx in (-1.15,0,1.15):
                    box('silver',u+dx,1.32,lip-.15,.048,2.64,.10)
            else:
                panel('windows',u,1.94,lip-.096,2.23,1.22,pi)
                box('StandTread',u,1.29,lip-.095,2.38,.10,.26)
        # The side elevation in the clip has paired flights meeting on a landing.
        for s in (-1,1):
            for k in range(20):
                h = (k+1)*podium/20
                u = cx+s*(1.16+(19.5-k)*.344)
                box('StandStone',u,h/2,lip-1.01,.344,h,1.96)
                box('StandRail',u,h+.43,lip-1.97,.034,.86,.04)
            branch('StandRail',(cx+s*8.04,1.01,lip-1.97),(cx+s*1.16,podium+.905,lip-1.97),.046)
        box('StandStone',cx,podium/2,lip-1.01,2.32,podium,1.96)
        railing(cx-1.16,cx+1.16,podium,lip-1.97)
        # Open the walk at the landing by removing the continuous rail there in plan.
        for j in range(rows):
            z = front+tread*(j+.5)
            step = (j+1)*rise
            for p,q in [(a+1.66,mid-.93),(mid+.93,b-1.66)]:
                box('StandStone',(p+q)/2,podium+step/2,z,q-p,step,tread)
                box('StandTread',(p+q)/2,podium+step-.027,z-.015,q-p,.065,tread+.03)
                box('StandEdge',(p+q)/2,podium+step-.083,z-tread/2-.008,q-p,.023,.035)
                for i in range(1,6):
                    box('StandEdge',p+(q-p)*i/6,podium+step+.006,z,.012,.003,tread-.05)
            for u,w in [(a+.83,1.66),(mid,1.86),(b-.83,1.66)]:
                for k in range(2):
                    high = (j+(k+1)/2)*rise
                    box('StandStone',u,podium+high/2,z+(k-.5)*tread/2,w,high,tread/2)
        last = front+rows*tread
        box('StandStone',mid,podium+rows*rise/2,(last+wall)/2,b-a,rows*rise,wall-last)
        # End parapets follow the upper walk and frame the passage from the track.
        for u in (a+.06,b-.06):
            box('StandRail',u,podium+.52,(lip+front)/2,.096,1.04,front-lip)
        for u in (a,b):
            branch('StandRail',(u,podium+1.,front),(u,podium+1.+rows*rise,last),.05)
            for k in range(rows):
                box('StandRail',u,podium+(k+1)*rise+.44,front+(k+.5)*tread,.04,.91,.04)
    flat('track',x,.054,(lip-282)/2,width+4,lip+282)

build_gym_stands()
