"""Refresh a single saved Cycles camera from cameras.json without rebuilding geometry."""
from pathlib import Path
import math,bpy,sys,json
from mathutils import Vector
src=Path(__file__).resolve().parent;root=src.parent
name=sys.argv[-1]
x,y,z,tx,ty,tz=json.loads((src/'cameras.json').read_text('utf8'))[name]
for tag in ['white','detail']:
 path=root/'models'/'campus'/(tag+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path))
 bpy.context.preferences.filepaths.save_version=0
 scene=bpy.context.scene;cam=scene.objects[name]
 cam.location=(x,-z,y);cam.rotation_euler=(Vector((tx,-tz,ty))-cam.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pref.devices):scene.cycles.device='GPU'
 scene.camera=cam;scene.render.filepath=str(root/'comparison'/(tag+'-'+name+'.png'))
 bpy.ops.render.render(write_still=True)
 print(tag,len(scene.objects),scene.render.engine,'packed',len([i for i in bpy.data.images if i.packed_file]))
