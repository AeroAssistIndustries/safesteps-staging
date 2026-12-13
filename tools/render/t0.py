import bpy,time
print('blender',bpy.app.version_string)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=16
sc.render.resolution_x=320;sc.render.resolution_y=320
bpy.ops.mesh.primitive_uv_sphere_add(radius=1)
bpy.ops.object.light_add(type='AREA',location=(2,-2,3));bpy.context.object.data.energy=500
bpy.ops.object.camera_add(location=(0,-5,1),rotation=(1.4,0,0));sc.camera=bpy.context.object
sc.render.filepath='/home/claude/ss/render/t0.png'
t=time.time();bpy.ops.render.render(write_still=True);print('render s',round(time.time()-t,1))
print('denoiser', bpy.app.build_options.openimagedenoise if hasattr(bpy.app.build_options,'openimagedenoise') else '?')
