"""Bake tileable albedo and tangent-space normals for compacted and loose gravel."""
from pathlib import Path
from math import cos, sin, pi
import numpy as np
from PIL import Image, ImageDraw

output = Path(__file__).resolve().parent.parent / 'assets' / 'textures'
resolution = 768
tile_metres = 1.8
rng = np.random.default_rng(294)
y, x = np.indices((resolution, resolution))
angles = np.arange(8) * pi / 4
dust = rng.normal(0, 3.6, x.shape)
mottle = 4 * np.sin(2*pi*(x+3*y)/resolution) + 3 * np.cos(2*pi*(6*x-y)/resolution)

for compact, name in [(True, 'compact-gravel'), (False, 'loose-gravel')]:
    palette = np.array([128, 120, 106] if compact else [144, 135, 118])
    colour = Image.fromarray(np.uint8(np.clip(palette+(dust+mottle)[...,None], 0, 255)))
    relief = Image.new('L', colour.size, 7)
    paint, sculpt = ImageDraw.Draw(colour), ImageDraw.Draw(relief)
    count = 4950 if compact else 3550
    for _ in range(count):
        u, v = rng.uniform(0,resolution,2)
        radius = np.clip(rng.lognormal(1.26 if compact else 1.63,.55),1.2,17)
        aspect = rng.uniform(.60,1.0)
        yaw = rng.uniform(0,2*pi)
        poly = []
        for angle in angles:
            d = radius * rng.uniform(.70,1.21)
            a, b = cos(angle)*d, sin(angle)*d*aspect
            poly.append((a*cos(yaw)-b*sin(yaw),a*sin(yaw)+b*cos(yaw)))
        stone = np.array([[154,153,145],[120,116,111],[176,164,145],[139,132,115],[105,103,98]][rng.integers(0,5)])
        stone = stone + rng.normal(0,12)
        xs = [u]+([u+resolution] if u<22 else [u-resolution] if u>resolution-22 else [])
        ys = [v]+([v+resolution] if v<22 else [v-resolution] if v>resolution-22 else [])
        height = int(np.clip(radius * (6.5 if compact else 8.2)+12,18,155))
        for cx in xs:
            for cy in ys:
                for factor, shade, h in [(1.14,-27,8),(1.,-8,height//2),(.69,8,height),(.36,15,height+8)]:
                    shift = (1-factor)*radius*.25
                    polygon = [(cx+a*factor-shift,cy+b*factor-shift) for a,b in poly]
                    rgb = tuple(np.uint8(np.clip(stone+shade,0,255)))
                    paint.polygon(polygon,fill=rgb)
                    sculpt.polygon(polygon,fill=h)
    colour.save(output/(name+'-c.jpg'), quality=92, subsampling=0)
    h = np.asarray(relief,dtype='float32') * .00012 + dust*.000055
    spacing = tile_metres/resolution
    dx = (np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))/(2*spacing)
    dy = (np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))/(2*spacing)
    normal = np.stack([-dx,dy,np.ones_like(dx)],axis=-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    Image.fromarray(np.uint8((normal*.5+.5)*255)).save(output/(name+'-n.jpg'),quality=92,subsampling=0)
