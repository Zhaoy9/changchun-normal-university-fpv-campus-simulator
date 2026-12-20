# Integrated street elevations. All coordinates are LOCAL to the building.
def storefront(row,kind,w,d,h):
 H=row['floor'];r=row['setback'];F=d*.5;faceZ=F-r;part=row['entry']*.5
 # Replace the old full-depth lower slab. The upper five floors carry the original silhouette.
 wing(w,d,h-H,5,y=H,style='dorm')
 box('ShopBacking',0,H*.5,-r*.5-.045,w,H,d-r-.09)
 for side in [-1,1]:
  box('cream',side*(w/2-.3),H/2,F-r/2-.08,.6,H,r+.16)
  box('ledge',side*(w/2-.3),.26,F-r/2,.63,.5,r+.16)
  # Rear and ends of the ground floor stay residential.
  for j in range(3):
   z=(j-1)*3.45
   panel('windows',side*(w*.5+.021),1.83,z,2.17,1.87,side*pi*.5)
   box('trim',side*(w*.5+.056),.855,z,.23,.11,2.32)
  for j in range(int(w/6.8)):
   u=side*(1.69+j*3.35)
   panel('windows',u,1.8,-F-.027,2.12,1.91,pi)
   box('trim',u,.807,-F-.082,2.28,.107,.27)
   if j%4==0:box('brick',u,H*.5,-F-.119,2.66,H,.126)
 box('ledge',0,.284,-F-.061,w,.568,.141)
 box('lintel',0,H-.091,F-.225,w,.192,.627)
 box('ZincTrim',0,H-.183,F+.06,w,.038,.074)
 # Fitted entry, recessed glazing and projecting canopies below the upper slab.
 def shop(a,b,i,entrance=False):
  x=(a+b)/2;W=b-a;f=faceZ+(.018 if entrance else .044)
  trim='ShopSill' if kind=='fifthWest' else 'ShopFace'
  band='fascia'+str(i%3)
  for s in [-1,1]:
   u=x+s*(W/2-.093)
   box('JambStone',u,H/2,F-r*.5-.019,.182,H,r+.129)
   box('ShopSill',u,.294,F-r*.5,.195,.58,r+.173)
  box('ShopSill',x,.129,F-r*.5+.04,W-.174,.25,r+.254)
  box('lip',x,.268,F-r*.5+.07,W-.162,.056,r+.362)
  # Solid jambs and two independent trim surfaces frame a recessed fascia blank.
  box(trim,x,H-.52,F-.218,W-.18,.725,.31)
  box(band,x,H-.517,F-.042,W-.346,.559,.057)
  for sy in [-.307,.307]:box('ZincTrim',x,H-.52+sy,F-.008,W-.219,.039,.061)
  # No brand names or speculative lettering.
  a+=.175;b-=.175
  top=H-.975;transom=2.29
  if entrance:
   edges=[a,x-1.31,x,x+1.31,b];doors=(1,2)
  else:
   leaf=1.07
   if i%2:edges=[a,a+leaf,(a+leaf+b)/2,b];doors=(0,)
   else:edges=[a,(a+b-leaf)/2,b-leaf,b];doors=(2,)
  for X in edges:box('Stile',X,(.28+top)/2,f,.072,top-.27,.133)
  for Y in [.315,transom,top]:box('Stile',x,Y,f,b-a,.076,.14)
  for k,(u,v) in enumerate(zip(edges,edges[1:])):
   pane=(u+v)/2
   for low,up in [(.341,transom-.026),(transom+.03,top-.023)]:
    if up>low:panel('shopglass',pane,(low+up)/2,f-.017,v-u-.044,up-low)
   if k in doors:
    box('Stile',pane,.417,f+.03,v-u-.052,.152,.055)
    side=v-.134 if ((i%2 and not entrance) or (entrance and k==1)) else u+.134
    for yy in [1.04,1.6]:box('silver',side,yy,f+.067,.038,.032,.174)
    cyl('silver',side,1.02,f+.155,.023,.60,n=7)
   else:
    box(trim,pane,.467,f+.008,v-u-.036,.26,.09)
    box('ZincTrim',pane,.612,f+.073,v-u-.03,.039,.14)
  depth=1.39 if entrance else row['canopy']
  bottom=top+.035
  box(trim,x,bottom,F+(depth-r)*.5,W-.13,.104,r+depth)
  box('ZincTrim',x,bottom-.053,F+depth-.04,W-.146,.136,.101)
  for t in [-1,1]:
   u=x+t*(W/2-.23)
   branch('Stile',(u,bottom+.39,F+.008),(u,bottom+.045,F+.85*depth),.021,n=5)
  if entrance:
   for i in range(2):box('stonework',x,.067+i*.046,F+.68-i*.225,W+.02,.134+i*.092,1.44-i*.45)
   box('lip',x,.273,F+.247,W-.12,.061,.51)
 shop(-part,part,0,True)
 for s in [-1,1]:
  c=part;ratios=row['modules'][int(s>0)];total=sum(ratios)
  for j,weight in enumerate(ratios):
   stop=c+(w*.5-part-.5)*weight/total
   shop(*sorted((s*c,s*stop)),j+int(s>0)+row['offset']);c=stop
 finish('dormitories',kind)
def shop_assets():
 for name,col,rough,metal in [('Stile','2e3436',.46,.5),('ZincTrim','747a77',.46,.48),('ShopBacking','302d28',.79,0),('JambStone','c6b9a8',.79,0),('lip','8e8680',.75,0),('lintel','c3baaa',.82,0),('fascia0','952d2e',.7,.11),('fascia1','427653',.68,.08),('fascia2','872733',.74,.13),('shopglass','50646b',.34,.17)]:
  mat(name,col,rough=rough,metal=metal)
 state=random.getstate()
 for row in L['shopFloors']:
  kind=row['kind'];_,_,_,_,w,d,h,_=next(v for v in L['buildings'] if v[0]==kind)
  storefront(row,kind,w,d,h)
 random.setstate(state)

