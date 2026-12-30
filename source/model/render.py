import bpy,sys,os
s=bpy.context.scene
dest,width,samples,*views=sys.argv[sys.argv.index('--')+1:]
os.makedirs(dest,exist_ok=True)
s.cycles.use_denoising=False
s.cycles.samples=int(samples)
for name in views:
 s.camera=bpy.data.objects[name];s.render.resolution_x=int(width);s.render.resolution_y=int(width)*(3 if name.startswith('Last') else 2)//(4 if name.startswith('Last') else 3)
 s.render.filepath=os.path.abspath(dest+'/'+name+'.png')
 bpy.ops.render.render(write_still=True)
