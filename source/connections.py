"""Short extensions in existing gaps. Do not fill an entire parcel."""
def junctions():
 for i,(n,width,path) in enumerate(L['links']):
  y=.0472+i*.00049
  if '六舍' in n:y=.078+i*.00071
  if '五舍' in n:y=.0666+i*.0002
  surface='road' if '六舍' in n else 'CompactGravel'
  for j,((x,z),(u,v)) in enumerate(zip(path,path[1:])):
   a=-atan2(v-z,u-x);l=hypot(v-z,u-x)
   X=(x+u)/2;Z=(z+v)/2
   flat(surface,X,y+j*.00032,Z,l+.18,width,l/3.6,width/3.6,a)
   if j:cyl(surface,x,.002,z,width*.5,y-.0027,n=16)
   # Edging runs along shop aprons. No crosswise kerb at doors or through the road.
   if '檐' in n and l>5:
    s=1 if n.startswith('六舍南') else -1
    sh=s*(width/2-.073)
    box('ledge',X+sh*sin(a),y*.57,Z+sh*cos(a),l-.16,y*1.15,.14,a)
junctions()

