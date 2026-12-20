"""Linked additions for ordinary buildings without moving their origins or changing the flight data."""
mat('Fired','a06048')
mat('ClayBand','b08d70')
mat('StoneCap','cbc5b7')
mat('ShadowTrim','66635b',rough=.65)
mat('Zinc','88969e',rough=.48,metal=.31)
def repeat(name,refs):
 flush(name)
 for part in parts:
  for i,other in enumerate(refs):
   obj=part.copy() if i else part
   if i:scene.collection.objects.link(obj)
   obj.matrix_world=other.matrix_world.copy()
 parts.clear()
for key,W,D,H,N in [('academic',76,18,18.6,5),('housing',54,15,16.84,5),('residence',81,16,17.9,6),('science',82,16,18.7,5),('art',57,16,18.65,5),('gym',156,26,8.55,2)]:
 refs=[o for o in sources if o.type=='MESH' and o.name.split('.')[0]==key+'_roof']
 print('Stock',key,len(refs),flush=True)
 if not refs:continue
 domestic=key in ['residence','housing']
 for side in [-1,1]:
  a=side*D*.5
  for y,thick,offset,m in [(.34,.66,.185,'Plinth'),(.76,.076,.217,'StoneCap'),(H-.57,.078,.26,'ShadowTrim'),(H+.67,.145,.26,'StoneCap')]:
   box(m,0,y,a+.11*side,W+.37,thick,offset)
   box(m,(W/2+.07)*side,y,0,.24,thick,D+.13)
  if key=='gym':continue
  for i in range(1,N):
   y=H*i/N
   box('ShadowTrim',0,y-.296,a+side*.145,W,.046,.07)
   if domestic or (key=='academic' and i in [1,N-1]):
    box('StoneCap',0,y-.181,a+side*.163,W+.12,.123,.18)
  pitch=(W-2)/max(2,round((W-2)/(3.25 if key=='residence' else 3.8)))
  for j in [-1,1]:
   x=j*(W*.5-1.03-pitch*round((W-2)/pitch*.22))
   if not (key=='residence' and side<0):
    box('Fired' if key=='academic' else 'StoneCap',x,H*.5,a+.123*side,.34,H-.37,.32)
   column=j*(W*.5-.84)
   cyl('Zinc',column,.13,a+side*.29,.079,H+.24,n=7)
   for floor in range(N):cyl('ShadowTrim',column,1.03+floor*H/N,a+side*.29,.106,.08,n=7)
   if key=='housing':
    for i in range(1,N):box('ClayBand',j*13,i*H/N-.29,a+.155*side,4.24,.29,.265)
   box('ClayBand' if domestic else 'StoneCap',j*(W*.5-.35),H-.89,a+side*.15,.72,1.39,.261)
 if key!='gym':
  for j in [-1,1]:box('ShadowTrim',0,H+.275,j*(D/2-1.14),W-.8,.086,.19)
  for x in [-.29*W,.23*W]:
   box('Zinc',x,H+1.59 if x<0 else H+1.01,0,5.4 if x<0 else 1.48,.094,4.23 if x<0 else 1.96)
 repeat('Craft_stock_'+key,refs)
 for variant,group in enumerate([refs[::3],refs[1::3],refs[2::3]]):
  if not group:continue
  m=('Fired','ClayBand','StoneCap')[variant]
  for s in [-1,1]:
   for i in ([1,N-1] if N>2 else [1]):box(m,0,i*H/N-.536,s*(D*.5+.094),W-.63,.276,.155)
   for j in [-1,1]:box(m,j*(W/2-.45),H*.5,s*(D/2+.184),.49,H-.39,.17)
  repeat('Craft_colour_'+key,group)
 if key=='gym':continue
 for m in ([-13,13] if key=='housing' else [0]):
  width=4.3 if key=='housing' else 7
  for s in ([1,-1] if key=='academic' else [1]):
   z=(D*.5+(.28 if key=='academic' else .2 if key=='science' else .1 if key=='housing' else 0))*s
   box('Zinc',m,4.58,z+s*2.926,width+1.24,.285,.193)
   box('Plinth',m,.112,z+s*2.14,width+2,.218,3.15)
   for sign in [-1,1]:
    x=m+sign*(width*.5-.25)
    cyl('Plinth',x,.21,z+s*2.55,.25,.38,n=8)
    box('Zinc',x,2.01,z+s*.194,.124,4,.117)
   if domestic:
    # Soffit shadow grooves, door kickplates and stair nosings stay inside existing volumes.
    for i in range(10):box('Joint',m,4.247,z+s*(.22+i*.279),width+.92,.027,.025)
    box('Zinc',m,.575,z+s*.141,width,.31,.048)
    for i in range(3):box('Zinc',m,.183+.12*i,z+s*(4.13-1.1*i),width+1.78,.012,.07)
    for j in [-1,1]:
     box('Plinth',m+j*(width*.5+.18),2.13,z+s*.157,.36,4.26,.32)
     box('StoneCap',m+j*(width*.5+.18),2.17,z+s*.338,.264,4.14,.054)
     box('Zinc',m+j*(width*.5+.4),4.41,z+s*1.32,.14,.411,3.32)
 repeat('Micro_stock_'+key,refs)
# Landing finishes continue up to existing path edges, without new routes.
for _,n,x,z,w,d,h,a in L['buildings']:
 if _=='house' and n=='家属区':
  end=next((v for v in [-342,-300,-258,-174] if 10<v-z<28),None)
  for j in [-1,1]:
   length=end-z-d/2-1.5 if end else 5.7
   box('road',x+j*w*13/54,.016,z+d/2+length/2,6.72,.038,length)
 if _=='academic' and n=='外国语学院':
  box('road',x,.013,z+d/2+4.6,9,.035,9.2)
commit('Craft_porches')

