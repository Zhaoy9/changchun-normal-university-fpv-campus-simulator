# Model metre grid. Local +X points toward the bonnet.
for k,rgb_car in [('Pearl','d9dcdb'),('Blue','405875'),('Graphite','464e56'),('Wine','823531'),('Silver','929da4')]:
 mat('Auto'+k,rgb_car,rough=.31,metal=.32)
mat('CarTyre','24262a',rough=.84)
mat('AutoGlass','2c4350',rough=.24,metal=.31)
mat('AutoWheel','a8afb2',rough=.34,metal=.65)
mat('TailLens','a21d23',rough=.24)
mat('HeadLens','e1e8e7',rough=.17,metal=.32)
def automobile(X,Z,y0,angle,variant):
 c,s=cos(angle),sin(angle)
 paint=['AutoPearl','AutoGraphite','AutoSilver','AutoBlue','AutoPearl','AutoWine'][variant%6]
 def ptc(x,y,z):return X+c*x+s*z,y+y0,Z-s*x+c*z
 def part(m,x,y,z,l,h,w):box(m,*ptc(x,y,z),l,h,w,angle)
 def rod(m,a,b,r,n=6):branch(m,ptc(*a),ptc(*b),r,n=n)
 def quad(m,a,b,c,d):face(m,[ptc(*u) for u in (a,b,c,d)])
 # Rings follow the sills, swaged shoulders and hood; corners are chamfered in plan.
 rows=[(-2.15,.68,.68),(-2.06,.86,.78),(-1.78,.885,.84),(-.9,.894,.88),(.79,.895,.83),(1.59,.89,.755),(2.04,.84,.68),(2.15,.67,.56)]
 def hull(x,w,h):
  return [(x,y,a*w) for a,y in [(-.82,.205),(-.98,.31),(-1,h-.1),(-.90,h),(-.59,h+.034),(.59,h+.034),(.90,h),(1,h-.1),(.98,.31),(.82,.205)]]
 prev=None
 for row in rows:
  now=hull(*row)
  if prev:
   for i in range(len(now)):quad(paint,prev[i-1],prev[i],now[i],now[i-1])
  else:face(paint,[ptc(*v) for v in now[::-1]])
  prev=now
 face(paint,[ptc(*v) for v in prev])
 # Sloping glazing and roof panels.
 h=1.48 if variant%3 else 1.56
 roof=[(-1.76,.83,.817),(-1.035 if variant%3 else -1.34,h-.065,.67),(-.72,h,.66),(.22,h-.018,.65),(.41,h-.074,.64),(1.15,.79,.802)]
 for j,((a,b,r),(d,e,t)) in enumerate(zip(roof,roof[1:])):
  quad('AutoGlass' if j in (0,4) else paint,(a,b,r),(d,e,t),(d,e,-t),(a,b,-r))
  for k in [-1,1]:
   x1=(a,b,r*k);x2=(d,e,t*k)
   side=[(a,.79,r*k),(d,.79,t*k),x2,x1]
   if j==4:side.pop(1)
   face('AutoGlass',[ptc(*u) for u in side[::k]])
   rod(paint,x1,x2,.036)
 for k in [-1,1]:
  rod('CarTyre',(-.41,.835,.824*k),(-.41,h-.02,.654*k),.046)
  rod('AutoWheel',(-1.69,.867,.819*k),(1.12,.824,.803*k),.017)
  part('CarTyre',0,.246,k*.871,2.27,.085,.054)
  part(paint,.72,.934,k*.896,.209,.114,.175)
  for dx in [-.98,-.18]:part('AutoWheel',dx,.743,.893*k,.188,.026,.018)
  part('HeadLens',2.123,.567,.563*k,.084,.093,.321)
  part('AutoWheel',2.139,.520,.563*k,.052,.018,.327)
  part('CarTyre',2.148,.334,.524*k,.053,.069,.209)
  part('TailLens',-2.113,.607,.565*k,.086,.14,.39)
  for ax in (-1.347,1.349):
   def wheel(m,z0,z1,r):
    rod(m,(ax,.321,k*z0),(ax,.321,k*z1),r,16)
   wheel('CarTyre',.706,.938,.321)
   wheel('AutoWheel',.937,.941,.223)
   wheel('CarTyre',.94,.945,.181)
   for i in range(5):
    a=i*2*pi/5
    rod('AutoWheel',(ax,.321,k*.946),(ax+.205*cos(a),.321+.205*sin(a),k*.946),.022,5)
   wheel('AutoWheel',.945,.962,.056)
 part('CarTyre',2.151,.402,0,.026,.167,.793)
 part(paint,2.124,.283,0,.081,.07,1.231)
 part('CarTyre',2.109,.233,0,.092,.031,1.278)
 part('AutoBlue',2.182,.391,0,.012,.088,.285)
 for h in [.36,.422,.477]:part('AutoWheel',2.167,h,0,.015,.009,.79)
 part('AutoBlue',-2.157,.478,0,.016,.115,.405)
 part('CarTyre',-2.137,.279,0,.054,.076,1.30)
