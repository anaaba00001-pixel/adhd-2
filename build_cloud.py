import bpy, math
from mathutils import Vector

# Clear the new scene only.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=0.55):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough
    return m

cloud_mat=mat('Cloud Cotton',(0.72,0.94,0.96),0.85)
dark_mat=mat('Face',(0.025,0.10,0.15),0.35)
pink_mat=mat('Smile',(1.0,0.35,0.42),0.45)
ground_mat=mat('Ground',(0.06,0.20,0.22),0.9)

def uv(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(material)
    bpy.ops.object.shade_smooth(); return o

# Puffy cloud body.
uv('Cloud_Body',(0,0,1.65),(1.75,.82,.82),cloud_mat)
for name,loc,sc in [('Puff_L',(-1.05,0,1.95),(.9,.72,.78)),('Puff_R',(1.0,0,1.95),(.95,.75,.82)),('Puff_T',(.05,0,2.38),(1.0,.68,.72))]: uv(name,loc,sc,cloud_mat)

# Face toward -Y, with gentle depth.
uv('Eye_L',(-.48,-.78,1.78),(.13,.09,.20),dark_mat); uv('Eye_R',(.48,-.78,1.78),(.13,.09,.20),dark_mat)
bpy.ops.mesh.primitive_torus_add(major_radius=.22, minor_radius=.045, major_segments=32, minor_segments=12, location=(0,-.83,1.48), rotation=(math.pi/2,0,0))
mouth=bpy.context.object; mouth.name='Happy_Mouth'; mouth.scale=(1,.62,1); mouth.data.materials.append(dark_mat)

# Soft pedestal and lighting.
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.0, depth=.12, location=(0,0,.72)); bpy.context.object.data.materials.append(ground_mat)
bpy.ops.object.light_add(type='AREA', location=(-3,-4,6)); key=bpy.context.object; key.name='Soft_Key'; key.data.energy=850; key.data.shape='DISK'; key.data.size=5
bpy.ops.object.light_add(type='AREA', location=(3,1,3)); fill=bpy.context.object; fill.data.energy=420; fill.data.size=4

# Camera.
bpy.ops.object.camera_add(location=(0,-8,2.35), rotation=(math.radians(82),0,0)); cam=bpy.context.object
def point(obj, target): obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
point(cam,(0,0,1.65)); bpy.context.scene.camera=cam; cam.data.lens=52

# Friendly interaction animation: float, blink, and talk loop.
body=bpy.data.objects.get('Cloud_Body')
if body:
    body.keyframe_insert(data_path='location', frame=1, index=2); body.location.z += .12; body.keyframe_insert(data_path='location', frame=40, index=2); body.location.z -= .12; body.keyframe_insert(data_path='location', frame=80, index=2)
for eye_name in ('Eye_L','Eye_R'):
    eye=bpy.data.objects.get(eye_name)
    if eye:
        base=eye.scale.copy(); eye.keyframe_insert(data_path='scale', frame=1); eye.scale.z=.025; eye.keyframe_insert(data_path='scale', frame=7); eye.scale=base; eye.keyframe_insert(data_path='scale', frame=12); eye.keyframe_insert(data_path='scale', frame=55); eye.scale.z=.025; eye.keyframe_insert(data_path='scale', frame=61); eye.scale=base; eye.keyframe_insert(data_path='scale', frame=66)
mouth=bpy.data.objects.get('Happy_Mouth')
if mouth:
    mouth.keyframe_insert(data_path='scale', frame=1); mouth.scale.z=.55; mouth.keyframe_insert(data_path='scale', frame=8); mouth.scale.z=1.0; mouth.keyframe_insert(data_path='scale', frame=16)

scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_x=700; scene.render.resolution_y=700; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.filepath='C:/Users/gglio/Downloads/rafiq_focus_deploy/rafiq_cloud_preview.png'
scene.world.color=(0.025,0.06,0.08)
bpy.ops.wm.save_as_mainfile(filepath='C:/Users/gglio/Downloads/rafiq_focus_deploy/rafiq_cloud.blend')
bpy.ops.render.render(write_still=True)
