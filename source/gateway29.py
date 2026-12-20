"""South entrance. Stroke samples are taken from the supplied clip at 2.93 s."""
mat('GateBlock','b9b6aa',rough=.89)
mat('GateRock','a5a39a',rough=.91)
mat('NameStone','e4d9bb',rough=.74)
mat('RaisedInk','211f1e',rough=.47,metal=.31)
def wall_blocks():
    rng=random.Random(912)
    for side in [-1,1]:
        for step in range(4):
            x=side*(13+step*1.85)
            z=-step*1.23
            height=6+step*.68
            box('GateBlock',x,height/2,z,10.6,height,1.23)
            for row in range(13+step):
                y=(row+.5)*height/(13+step)
                for bay in range(10):
                    if side>0 and not step and 1.50<y<4.66 and bay not in (0,9):continue
                    depth=rng.uniform(.047,.115)
                    box('GateRock' if rng.random()<.32 else 'GateBlock',x+(bay-4.5)*1.06,y,z+.609+depth/2,1.044,height/(13+step)-.022,depth)
            box('GateBlock',x,height+.069,z,10.69,.14,1.36)
    for j in range(12):random.choice(['shrub','rust','green'])
    box('NameStone',13,3.06,.702,8.86,3.12,.20)
    for x in (10.2,13,15.8):
        box('darkMetal',x,5.063,.96,.105,.104,.56)
        box('darkMetal',x,5.01,1.21,.34,.137,.23)
        box('lamp',x,4.94,1.22,.28,.023,.18)
wall_blocks()
def write_strokes():
    masks=json.loads((root/'source'/'gate-strokes.json').read_text('utf8'))
    for slot,mask in enumerate(masks):
        unit_x,unit_y=1.215/62,1.83/70
        for j,row in enumerate(mask):
            for run in __import__('re').finditer('1+',row):
                a,b=run.span()
                if b-a<2:continue
                x=13+(slot-2.5)*1.216+((a+b)/2-31)*unit_x
                box('RaisedInk',x,3.413+(34.5-j)*unit_y,.837,(b-a)*unit_x,unit_y,.074)
    # Upper case baseline occupies a separate strip below the brushwork.
    curve=bpy.data.curves.new('English inscription','FONT')
    curve.body='CHANGCHUN   NORMAL   UNIVERSITY'
    curve.font=bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf',check_existing=True)
    curve.extrude=.03
    curve.resolution_u=4
    obj=bpy.data.objects.new('English lettering',curve)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mesh.calc_loop_triangles()
    low=[min(v.co[i] for v in mesh.vertices) for i in range(3)]
    high=[max(v.co[i] for v in mesh.vertices) for i in range(3)]
    def coord(v):
        x,y,z=[(v[i]-low[i])/(high[i]-low[i])-.5 for i in range(3)]
        return (13+x*7.53,2.118+y*.339,.843+z*.078)
    for tri in mesh.loop_triangles:
        face('RaisedInk',[coord(mesh.vertices[i].co) for i in tri.vertices])
    obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(obj,do_unlink=True)
write_strokes()
