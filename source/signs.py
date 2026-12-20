"""Wall numbers and the north parapet lettering. Coordinates use the campus metre grid."""
from mathutils import Matrix

letters = L['roofLettering']
mat('BuildingNumber', 'f3f0e8', rough=.69)
mat('NumberPlate', '433138', rough=.79)
mat('UniversityRed', '9f1922', rough=.43, metal=.08)
mat('ParapetStone', 'cdc9bf', rough=.81)

font_dir = pathlib.Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'
letter_font = bpy.data.fonts.load(str(font_dir / 'simhei.ttf'))
digit_font = bpy.data.fonts.load(str(font_dir / 'arialbd.ttf'))
glyphs = {}

def glyph_mesh(text, title):
    key = (text, title)
    if key in glyphs:
        return glyphs[key]
    curve = bpy.data.curves.new(text, 'FONT')
    curve.body = text
    curve.font = letter_font if title else digit_font
    curve.resolution_u = 5
    curve.extrude = .022 if title else .015
    curve.bevel_depth = .006 if title else .003
    curve.bevel_resolution = 1
    obj = bpy.data.objects.new(text, curve)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    assert len(mesh.vertices), text
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(curve)
    low = Vector(map(min, zip(*(v.co for v in mesh.vertices))))
    high = Vector(map(max, zip(*(v.co for v in mesh.vertices))))
    factor = 1 / (high.y - low.y)
    mesh.transform(Matrix.Scale(factor, 4) @ Matrix.Translation(-(low + high) / 2))
    mesh.name = 'SchoolCharacter_' + text if title else 'Digit_' + text
    mesh.materials.append(mats['UniversityRed' if title else 'BuildingNumber'])
    # glTF expects UVs on every primitive. The metal lettering itself uses a solid color.
    uv = mesh.uv_layers.active or mesh.uv_layers.new()
    for loop in mesh.loops:
        co = mesh.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x, co.y)
    glyphs[key] = (mesh, (high.x - low.x) * factor)
    return glyphs[key]

def mount_letters(text, name, x, y, z, angle, height, depth_scale, title=False):
    mesh, aspect = glyph_mesh(text, title)
    obj = bpy.data.objects.new('Sign_' + name, mesh)
    scene.collection.objects.link(obj)
    obj.location = pt(x, y, z)
    obj.rotation_euler = (pi/2, 0, angle)
    obj.scale = (height, height, depth_scale)
    obj['text'] = text
    return aspect * height

brush = bpy.data.fonts.load(str(font_dir / 'simkai.ttf'))
def dining_title(name, center, text, color, step):
    for i, char in enumerate(text):
        objname = name + '_' + str(i)
        curve = bpy.data.curves.new(objname,'FONT')
        curve.body = char
        curve.font = brush
        curve.align_x='CENTER'
        curve.align_y='CENTER'
        curve.extrude=.033
        curve.resolution_u=5
        curve.size=1.83
        obj=bpy.data.objects.new(objname,curve)
        scene.collection.objects.link(obj)
        obj.location=pt(center[0]+(i-1)*step,center[1],center[2])
        obj.rotation_euler=(pi/2,0,0)
        bpy.context.view_layer.update()
        mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        mesh.materials.append(mats[color])
        if not mesh.uv_layers:mesh.uv_layers.new()
        letter=bpy.data.objects.new(objname+'_mesh',mesh)
        scene.collection.objects.link(letter)
        letter.matrix_world=obj.matrix_world.copy()
        bpy.data.objects.remove(obj,do_unlink=True)
dining_title('HongyiName',(-227,5.70,-34.81),'弘毅堂','StandRail',2.57)
mat('DunpinRed','ad2c35',rough=.5)
dining_title('DunpinName',(334.6,6.08,-298.58),'敦品阁','DunpinRed',2.38)
for x in [332.22,334.6,336.98]:
    box('darkMetal',x,5.696,-298.821,.07,1.22,.074)
    box('darkMetal',x,5.695,-298.735,.07,.074,.22)
commit('DiningLetters')
seen = set()
for mark in L['buildingNumbers']:
    X, Z = mark['center']
    identity = (X, Z)
    assert identity not in seen, identity
    seen.add(identity)
    building = next(b for b in L['buildings'] if b[2:4] == [X, Z])
    kind, name, _, _, width, depth, height, heading = building
    for side in mark.get('sides', [90, 270] if width >= depth else [0, 180]):
        angle = radians(heading + side)
        extent = (width if side in (90, 270) else depth) / 2
        wall_projection = mark.get('projection', .11)
        x, z = X + sin(angle)*(extent + wall_projection), Z + cos(angle)*(extent + wall_projection)
        y = height * mark['level']
        numeral = str(mark['number'])
        key = f'{kind}_{X:g}_{Z:g}_{side}'
        text_width = mount_letters(numeral, key, x + sin(angle)*.05, y, z + cos(angle)*.05, angle, .88, .40)
        box('NumberPlate', x - sin(angle)*wall_projection/2, y, z - cos(angle)*wall_projection/2, max(1.27,text_width+.38), 1.16, wall_projection+.09, angle)
commit('Sign_NumberBacking')

# The photo places six separate characters across the upper north-facing band.
roof_x, roof_y, roof_z = letters['center']
box('ParapetStone', roof_x, roof_y, roof_z + .15, 51.4, 2.48, .48)
commit('Sign_RoofBacking')
for index, char in enumerate(letters['text']):
    x = roof_x + ((len(letters['text'])-1)/2-index)*letters['spacing']
    mount_letters(char, 'Roof_' + str(index+1), x, roof_y, roof_z - .16, pi, letters['height'], 1.72, title=True)

