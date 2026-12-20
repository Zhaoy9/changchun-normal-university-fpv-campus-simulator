"""Geometry for the user's field corrections. No face data, sensors or real signals."""
rng26=random.Random(745)
def palette26():
 for m,c,rough,met in [('BlueCap','286db1',.44,.19),('DarkRail','283238',.47,.56),('IvoryBoard','d1cdc3',.79,0),('DeckGlow','baa27b',.59,.03),('GateLens','173032',.27,.19),('ShopFace','47636a',.59,.14),('ShopSill','857266',.81,.0),('Climber','4b702d',.85,0),('ClimberLight','759045',.8,0),('Pebble','ada89d',.93,0),('PebbleDark','85827b',.93,0)]:
  mat(m,c,rough=rough,metal=met)
 for i,c in enumerate(['8f7055','987459','937054','83654e']):mat('Timber'+str(i),c,rough=.79)
 mat('Net26',tex='net26.png',leaf=True,rough=.68)
def basis(X,Z,a):
 c,s=cos(a),sin(a)
 def B(m,x,y,z,w,h,d):
  box(m,X+c*x+s*z,y,Z-s*x+c*z,w,h,d,a)
 def P(m,x,y,z,w,h):
  panel(m,X+c*x+s*z,y,Z-s*x+c*z,w,h,a)
 def V(x,y,z):return (X+c*x+s*z,y,Z-s*x+c*z)
 return B,P,V
def gate26(row):
 name,X,Z,angle,u,w,v,b,q=row
 B,P,V=basis(X,Z,radians(angle))
 south=name=='南门';h=2.84 if south else 2.69
 # Simplified shelter over a clear pedestrian channel. Vehicle boom is open.
 depth=3.8 if south else 3.15
 for side in (-1,1):
  for t in (-1,1):
   x=u+side*(w/2-.13);z=v+t*(depth/2-.26)
   B('silver',x,h/2,z,.105,h,.105);B('stonework',x,.136,z,.245,.26,.245)
  B('BlueCap',u,h-.035,v+side*depth/2,w,.2,.094)
  B('BlueCap',u+side*w/2,h-.07,v,.11,.19,depth)
  x=u+side*(w/2-.46)
  B('silver',x,.55,v,.34,1.05,1.34);B('metal',x,1.09,v,.355,.057,1.37)
  B('GateLens',x,.917,v+.676,.275,.18,.035)
  B('silver',x,1.31,v+.42,.08,.46,.092)
  B('metal',x,1.61,v+.43,.234,.354,.08)
  B('GateLens',x,1.605,v+.475,.208,.32,.025)
  branch('silver',V(x,1.712,v+.49),V(x,1.712,v+.508),.027,n=8)
  B('stone',x,.07,v,.43,.12,1.6)
 B('BlueCap',u,h+.033,v,w,.091,depth)
 for j in range(-6,7):B('BlueCap',u+w*j/14,h+.088,v,.034,.026,depth)
 sign=-1 if b>0 else 1
 B('stone',b,.084,q,.72,.168,2.55)
 B('metal',b,.625,q,.486,1.18,.47)
 B('gold',b,.768,q+.25,.435,.79,.024)
 B('DarkRail',b,1.186,q,.519,.24,.518)
 for j in range(10):
  t=j*.311;branch('line' if j%2==0 else 'red',V(b+sign*t*.21,1.17+t*.978,q+.2),V(b+sign*(t+.311)*.21,1.17+(t+.311)*.978,q+.2),.071,n=8)
 if south:
  B('stone',-11,.17,3,5.32,.34,4.38)
  B('stonework',-11,.68,3,5.15,1.02,4.19)
  B('metal',-11,2,3,5.1,1.78,4.13)
  for sign in [-1,1]:
   B('curtain',-11,2.02,3+sign*2.073,4.82,1.57,.022)
   for j in range(-2,3):B('silver',-11+j*1.17,2.02,3+sign*2.12,.067,1.68,.086)
   B('curtain',-11+sign*2.558,2.02,3,.023,1.57,3.97)
   for j in range(-2,3):B('silver',-11+sign*2.592,2.01,3+j*.97,.064,1.66,.063)
  B('metal',-8.36,1.51,2.07,.11,2.52,1.13)
  B('curtain',-8.29,1.73,2.07,.045,1.92,.966)
  B('silver',-8.21,1.4,2.43,.064,.42,.051)
  B('stonework',-11,3,3,5.65,.3,4.71);B('metal',-11,3.19,3,5.77,.095,4.86)
 finish('campus','southAccess' if south else 'westAccess')
def deck26(row):
 width=row['width'];path=row['path'];left=row['side']=='left'
 # Sections use bisected junctions, so planks meet at bends.
 seg=[]
 for (x,z),(u,v) in zip(path,path[1:]):
  l=hypot(u-x,v-z);seg.append(((u-x)/l,(v-z)/l,l))
 cross=[]
 for i in range(len(path)):
  ax,az,_=seg[max(0,i-1)];bx,bz,_=seg[min(len(seg)-1,i)]
  k=1+ax*bx+az*bz;cross.append((-(az+bz)/k,(ax+bx)/k))
 for i,((x,z),(u,v)) in enumerate(zip(path,path[1:])):
  fx,fz,l=seg[i];n=round(l/.181)
  def edge(t,side,y):
   a,b=cross[i];c,d=cross[i+1];v=side*width*.5
   return (x+l*fx*t+v*(a*(1-t)+c*t),y,z+l*fz*t+v*(b*(1-t)+d*t))
  def ht(t):
   return .059+.115*min(1,l*t/1.7 if i==0 else 1,l*(1-t)/1.7 if i==len(seg)-1 else 1)
  for j in range(n):
   a=(j+.021)/n;b=(j+.979)/n;ha=ht(a);hb=ht(b);m='Timber'+str(rng26.randrange(4))
   p=[edge(a,1,ha),edge(b,1,hb),edge(b,-1,hb),edge(a,-1,ha)]
   face(m,p)
   for k in (0,1,2):
    s,t=p[k],p[k+1];face(m,[s,(s[0],s[1]-.052,s[2]),(t[0],t[1]-.052,t[2]),t])
  for sign in (-1,1):
   for j in range(1,int(l)-1,2):
    a=j/l;b=(j+1.94)/l
    branch('wood',edge(a,sign*.87,.069),edge(b,sign*.87,.069),.059,n=4)
    if left and j%4==1:
     deckStrip.append([[round(c,4) for c in edge(t,sign*.953,ht(t)+.003)] for t in (a,a+.61/l)])
     branch('DeckGlow',edge(a,sign*.953,ht(a)+.003),edge(a+.61/l,sign*.953,ht(a+.61/l)+.003),.021,n=5)
 finish('roads','deckLeft' if left else 'deckRight')
exec(compile((root/'source/shops.py').read_text('utf8'),'shops.py','exec'))
def fence26(key,r,ivy=False):
 X,Z,w,d=r;H=3.1 if not ivy else 2.61
 for angle,span,perp in [(0,w,d),(90,d,w),(180,w,d),(270,d,w)]:
  if key=='athletics' and angle in (0,270):continue
  B,P,V=basis(X,Z,radians(angle))
  # clear openings on north and south, set back from road kerbs
  for lo,hi in ([(-span*.5,-2.63),(2.63,span*.5)] if angle in [0,180] else [(-span*.5,span*.5)]):
   count=math.ceil((hi-lo)/3.5);step=(hi-lo)/count;z=perp/2
   for j in range(count+1):
    u=lo+j*step
    if j in (0,count) and angle in (90,270):continue
    B('DarkRail',u,H/2,z,.088,H,.088);B('stone',u,.154,z,.2,.308,.2)
   for y in (.27,H-.09):B('DarkRail',(lo+hi)/2,y,z,hi-lo,.067,.058)
   panel('Net26',*V((lo+hi)/2,(H+.18)/2,z),hi-lo,H-.34,radians(angle),(hi-lo)/.92,H-.34)
   if ivy:
    for j in range(count):
     if rng26.random()<.19:continue
     a=lo+(j+.5)*step
     for b in range(rng26.randrange(2,7)):
      u=a+rng26.uniform(-1.47,1.47);height=rng26.uniform(.61,2.6)
      sign=rng26.choice([-1,1])
      branch('olive',V(u,0,z+sign*.04),V(u+.11,height,z+sign*.04),.013,n=3)
      for k in range(16):
       y=height*(.14+.84*rng26.random());x=u+rng26.uniform(-.175,.21);v=z+sign*rng26.uniform(.045,.071);a1=rng26.uniform(.066,.158)
       face(rng26.choice(['ClimberLight','Climber','Climber']),[V(x,y-a1,v),V(x+a1,y+.03,v+.036),V(x,y+a1*.58,v),V(x-a1,y+.02,v+.036)])
 finish('roads',key)
def install26():
 palette26()
 for row in L['access']:gate26(row)
 for row in L['boards']:deck26(row)
 for type,name,x,z,w,d,h,a in L['buildings']:
  if not type.startswith('fifth') or type=='fifthWest':continue
  wing(w,d,17.8,6,style='dorm')
  if type in ['fifthWest','fifthNorth']:door(0,d*.5,6.2)
  finish('buildings',type)
 shop_assets()
 patch('CompactGravel',L['surfacePlan']['fifthGravel'],.071)
 finish('roads','fifthGravel')
 for j,(key,r) in enumerate(zip(['athletics','ballWest','ballEast','volley'],[L['field'],L['court'],*L['auxCourts']])):fence26(key,r,j==3)
install26()

