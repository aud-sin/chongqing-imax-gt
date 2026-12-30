"""Use only in a fresh empty Blender session: blender -b --factory-startup -P import_glb.py"""
import bpy,math,struct,json
from pathlib import Path
fn=Path('CQ-GT-R04-House.glb').resolve()
def calibrate(scene):
 data=fn.read_bytes()
 g=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
 for cam in g['cameras']:
  p=cam['perspective'];o=scene.objects[cam['name']];d=o.data
  d.sensor_fit='HORIZONTAL';d.sensor_width=36
  d.lens=18/(p['aspectRatio']*math.tan(p['yfov']/2))
  assert abs(2*math.atan(18/(p['aspectRatio']*d.lens))-p['yfov'])<1e-5
  d['render_aspect']='4:3' if o.name.startswith('Last') else '3:2'
 scene.camera=scene.objects['House'];scene.render.resolution_x=1200;scene.render.resolution_y=800
 print('TEST corrected cameras',len(g['cameras']),scene.objects['LastWide'].data.lens,scene.objects['LastNormal'].data.lens)
if __name__=='__main__':
 assert bpy.app.background and not bpy.data.filepath and set(bpy.context.scene.objects.keys())<=set(['Cube','Camera','Light'])
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(fn));s=bpy.context.scene;calibrate(s)
 s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.max_bounces=0;s.cycles.use_denoising=False
 s.render.resolution_x=640;s.render.resolution_y=480;s.render.resolution_percentage=100
 s.camera=s.objects['LastNormal'];s.render.filepath=str(Path('views/GLB_LastNormal.png').resolve());bpy.ops.render.render(write_still=True)
