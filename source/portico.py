"""North elevation of the teaching tower from the user's campus entrance frame.
No text or temporary event branding. Model units are estimates in metres.
"""
def entrance():
 P=L['administration']['steps'];cx=P['axis'];back=P['backZ'];landing=back-P['platformDepth']
 N=P['risers'];pitch=P['tread'];hw=P['width']/2;wall=P['cheek'];base=.071
 top=P['riseTotal']+base;front=landing-N*pitch
 for m,c,r,metal in [
  ('StepFace','817c76',.85,0),('StepTop','b6b3ac',.81,0),('Drip','6e6b67',.74,.04),
  ('PaleGranite','cdc9bf',.7,0),('Pier','a9a699',.79,0),('RailCap','e3dfd2',.62,.07),
  ('Tube','eeece1',.39,.53),('Canopy','8b9494',.69,.22),('Mullion','778484',.4,.51),
  ('Foyer','243b40',.49,.2),('WingGlass','416c69',.3,.18),('GlassLobby','30454a',.23,.21),
  ('BayBlue','719eaa',.9,0),('BayRose','af8187',.89,0),('BayLine','dedcd1',.84,0)]:
  mat(m,c,rough=r,metal=metal)
 def B(m,x,y,z,w,h,d):box(m,cx+x,y,z,w,h,d)
 # Main flight and tongue of the landing. Individual stone risers and nosings, no rails down its centre.
 B('Pier',0,(top-.1)*.5,(landing+back)/2+.38,hw*2+.04,top-.1,back-landing+.76)
 B('StepTop',0,top-.05,(landing+back)/2+.38,hw*2+.04,.1,back-landing+.76)
 for j in range(N):
  y=base+(top-base)*(j+1)/N;z=front+j*pitch
  B('StepFace',0,(y-.048)/2,z+pitch/2,hw*2,y-.048,pitch)
  B('StepTop',0,y-.024,z+pitch/2-.013,hw*2,.048,pitch+.025)
  B('Drip',0,y-.061,z-.003,hw*2,.02,.013)
  B('Drip',0,y+.001,z+.045,hw*2,.0024,.019)
  # Stagger the joints, with no break in the supporting volume.
  for k in range(-8,9):B('StepFace',2*k+(j%2)*.89,y+.001,z+pitch/2,.011,.0026,pitch-.042)
 # A wedge with four independently elevated top corners. Ring order is upward.
 def wedge(m,x0,x1,z0,z1,ys,thickness=0):
  a=[(cx+x,y,z) for (x,z),y in zip([(x0,z1),(x1,z1),(x1,z0),(x0,z0)],ys)]
  b=[(x,y-thickness if thickness else .004,z) for x,y,z in a]
  face(m,a);face(m,b[::-1])
  for j in range(4):face(m,[a[j],b[j],b[(j+1)%4],a[(j+1)%4]])
 for s in [-1,1]:
  x0,x1=sorted([s*hw,s*(hw+wall)])
  heights=[top+.43,top+.43,.45,.45]
  wedge('PaleGranite',x0,x1,front-.36,landing,heights)
  wedge('RailCap',x0-.074,x1+.074,front-.39,landing,[h+.14 for h in heights],.15)
  B('PaleGranite',s*(hw+wall/2),(top+.43)*.5,(landing+back)/2,wall,top+.43,back-landing)
  B('RailCap',s*(hw+wall/2),top+.49,(landing+back)/2,wall+.15,.14,back-landing)
  # Projected side cheeks run down toward the two forecourt edges.
  x0,x1=sorted([s*(hw+wall),s*34.7])
  yl,yr=(top+.06,.37) if s>0 else (.37,top+.06)
  heights=[yl,yr,yr,yl]
  wedge('PaleGranite',x0,x1,landing-.26,back+.55,heights)
  wedge('RailCap',x0,x1,landing-.31,landing+.44,[h+.28 for h in heights],.29)
  wedge('Pier',x0,x1,landing-.29,landing-.26,[h-.19 for h in heights],.084)
  for i in range(1,9):
   t=i/9;X=x0+(x1-x0)*t;y=yl*(1-t)+yr*t
   B('Pier',X,y/2,landing-.269,.021,y,.019)
 # Two-storey glazed returns and portal. The lower doors stand on the elevated landing.
 B('Foyer',0,6.26,-13.74,63,12.32,.5)
 for s in [-1,1]:
  B('WingGlass',s*26.12,6.09,-14.056,11.15,11.96,.126)
  B('Pier',s*18.55,6.33,-14.177,3.78,12.56,.61)
  B('PaleGranite',s*18.55,12.78,-14.23,3.95,.45,.76)
  B('PaleGranite',s*25.71,12.4,-14.12,12.95,.55,.62)
  for k in range(11):B('Mullion',s*(20.56+k*1.112),6.32,-14.146,.058,11.78,.111)
  for k in range(1,10):
   B('Mullion',s*26.12,1.21*k,-14.157,11.18,.059,.131)
  for k in [4.38,8.45]:
   B('Mullion',s*26.12,k,-14.196,11.18,.22,.177)
  for i in range(1,13):B('PaleGranite',s*18.55,i*.946,-14.493,3.77,.027,.037)
 B('GlassLobby',0,top+3.82,-14.166,33.34,7.66,.15)
 for j in range(-11,12):
  B('Mullion',j*1.473,top+3.82,-14.278,.078,7.64,.145)
 for y in [top+2.68,top+3.76,top+5.21,top+6.74]:
  B('Mullion',0,y,-14.281,33.31,.109,.159)
 for s in [-1,1]:
  x=s*4.46
  B('Foyer',x,top+1.47,-14.353,7.7,2.978,.223)
  for i in range(6):
   u=x+(i-2.5)*1.23
   B('GlassLobby',u,top+1.41,-14.487,1.142,2.655,.069)
   for sign in (-1,1):B('Mullion',u+sign*.587,top+1.4,-14.532,.057,2.696,.063)
   B('Tube',u+(.47 if i%2==0 else -.47),top+1.24,-14.662,.04,.83,.061)
  B('Tube',x,top+2.89,-14.567,7.78,.086,.19)
 # Three-dimensional curved steel space frame, including the underside visible in low flight.
 R=P['roofSpan']/2;H=P['springHeight'];rise=P['crownRise'];depth=P['latticeDepth']
 z0=back-P['roofProjection'];count=28;rows=5
 def arch(i,j,high=False):
  u=-1+2*i/count
  return (cx+u*R,H+rise*(1-u*u)+(depth if high else 0),z0+j*(back-z0)/(rows-1))
 for s in [-1,1]:
  for z in [z0+.24,back-.64]:
   X=cx+s*(R-.19)
   cyl('Tube',X,top,z,.231,H-top+.31,n=14)
   cyl('Mullion',X,top,z,.347,.55,n=12)
   cyl('Tube',X,H-.29,z,.38,.29,n=12)
   branch('Tube',(X,H-1.32,z),(X-s*.94,H+.225,z),.082,n=7)
 for j in range(rows):
  for i in range(count):
   bl=arch(i,j);br=arch(i+1,j);tl=arch(i,j,True);tr=arch(i+1,j,True)
   branch('Tube',bl,br,.105 if not j else .074,n=7)
   branch('Tube',tl,tr,.082,n=7)
   branch('Tube',bl,tl,.043,n=6)
   branch('Tube',bl if i%2 else tl,tr if i%2 else br,.057,n=6)
   if j<rows-1:
    t=arch(i,j+1,True);b=arch(i,j+1)
    branch('Tube',bl,b,.064,n=6)
    branch('Tube',tl,t,.057,n=6)
    branch('Tube',bl,arch(i+1,j+1,True),.038,n=5)
    branch('Tube',br,t,.038,n=5)
    quad=[t,arch(i+1,j+1,True),tr,tl]
    face('Canopy',quad);face('Canopy',quad[::-1])
  branch('Tube',arch(count,j),arch(count,j,True),.075,n=6)
  if j<rows-1:
   for high in (True,False):branch('Tube',arch(count,j,high),arch(count,j+1,high),.075,n=6)
def forecourt():
 # The plaza and apron share the asphalt in field.py.
 pass
