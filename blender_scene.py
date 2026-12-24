# Blender headless: bloco 3D cortado por lamina, revelando mosaico colorido.
# Roda: blender -b --python blender_scene.py -- <frames_dir> <resolucao> <frames>
import bpy, sys, math, random, os
argv=sys.argv[sys.argv.index('--')+1:]
OUT=argv[0] if len(argv)>0 else '/tmp/frames'
RES=int(argv[1]) if len(argv)>1 else 540
NFRAMES=int(argv[2]) if len(argv)>2 else 90
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=16; scene.cycles.device='CPU'; scene.cycles.use_denoising=True
scene.render.resolution_x=RES; scene.render.resolution_y=int(RES*16/9)
scene.render.fps=30; scene.frame_start=1; scene.frame_end=NFRAMES
scene.render.filepath=os.path.join(OUT,'frame_')
scene.render.image_settings.file_format='PNG'
world=bpy.data.worlds.new('W'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.02,0.02,0.05,1)
def mat(name,color,metal=0,rough=0.35):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    return m
# grade de blocos coloridos (imagem revelada: gradiente por do sol)
COLS,ROWS=12,16; blocks=[]
for r in range(ROWS):
    for c in range(COLS):
        t=r/(ROWS-1); col=(0.9-0.6*t,0.35+0.3*math.sin(t*3),0.15+0.7*t)
        bpy.ops.mesh.primitive_cube_add(size=0.28,location=((c-(COLS-1)/2)*0.3,0,((ROWS-1)/2-r)*0.3))
        o=bpy.context.object; o.scale.z=1.6; o.data.materials.append(mat(f'b{c}_{r}',col,rough=0.25))
        blocks.append(o)
# lamina metalica
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.6,3))
blade=bpy.context.object; blade.scale=(2.6,0.03,0.5)
blade.data.materials.append(mat('blade',(0.85,0.87,0.9),metal=1,rough=0.12))
# luzes
for loc,energy in [((4,-6,6),1200),((-5,-4,2),500)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    l=bpy.context.object; l.data.energy=energy; l.rotation_euler=(math.radians(60),0,math.radians(20))
# camera com aproximacao cinematografica
bpy.ops.object.camera_add(location=(0,-9,0.5))
cam=bpy.context.object; scene.camera=cam; cam.rotation_euler=(math.radians(90),0,0)
cam.location=(0,-10,0.8); cam.keyframe_insert('location',frame=1)
cam.location=(1.5,-6.5,0.2); cam.keyframe_insert('location',frame=NFRAMES)
# animacao: lamina desce cortando fileiras; blocos se separam apos corte
order=sorted(blocks,key=lambda o:-o.location.z)
for i,o in enumerate(order):
    f0=1+int((NFRAMES*0.75)*(i/len(order))**1.6)  # aceleracao progressiva
    o.location.y=0; o.keyframe_insert('location',frame=max(1,f0))
    o.location.y=-0.35; o.location.x*=1.06
    o.keyframe_insert('location',frame=min(NFRAMES,f0+8))
blade.location.z=3.2; blade.keyframe_insert('location',frame=1)
blade.location.z=-3.2; blade.keyframe_insert('location',frame=int(NFRAMES*0.8))
blade.location.z=-5; blade.keyframe_insert('location',frame=NFRAMES)
bpy.ops.render.render(animation=True)
print('RENDER_OK',OUT)
