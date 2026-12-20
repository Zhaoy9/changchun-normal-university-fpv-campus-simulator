"""Create a tileable, metre-scaled brick texture and tangent normal map."""
from pathlib import Path

import numpy as np
from PIL import Image

out = Path(__file__).resolve().parents[1] / 'assets' / 'textures'
size = 512
rng = np.random.default_rng(109)
y, x = np.indices((size, size))
courses, columns = 16, 8
row = y // (size // courses)
staggered = (x + (row % 2) * (size // columns // 2)) % size
column = staggered // (size // columns)
u, v = staggered % (size // columns), y % (size // courses)
gap = np.minimum(np.minimum(u, size//columns-1-u), np.minimum(v, size//courses-1-v))
brick = np.clip((gap-.4)/2.8, 0, 1)
colors = rng.normal(0, 9., (courses, columns))[row, column]
detail = rng.normal(0, 2.3, x.shape)
wear = (np.sin(.037*x)*np.cos(.049*y)+np.sin(.061*x-.024*y))*1.8
rgb = (np.array([113,94,86])+brick[...,None]*(np.array([54,26,19])+colors[...,None])
       + (detail+wear)[...,None])
Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).save(out/'sidebrick-c.jpg',quality=91)
height = brick*.0024+detail*.00005
step = 1.6/size
dx = (np.roll(height,-1,1)-np.roll(height,1,1))/(2*step)
dy = (np.roll(height,-1,0)-np.roll(height,1,0))/(2*step)
normal = np.stack([-dx,dy,np.ones_like(dx)],axis=-1)
normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
Image.fromarray(np.uint8((normal*.5+.5)*255)).save(out/'sidebrick-n.jpg',quality=93,subsampling=0)

