# UNLOCK AI: bloco de obsidiana, laser corta, interior luminoso, revelacao tecnologica.
import bpy, sys, math, random, os
argv=sys.argv[sys.argv.index('--')+1:]
OUT=argv[0]; RES=int(argv[1]) if len(argv)>1 else 720; NFRAMES=int(argv[2]) if len(argv)>2 else 3
STILLS=(NFRAMES==3); TIMELINE=180 if STILLS else NFRAMES
random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=96; scene.cycles.device='CPU'; scene.cycles.use_denoising=True
scene.render.resolution_x=RES; scene.render.resolution_y=int(RES*16/9); scene.render.fps=30
scene.frame_start=1; scene.frame_end=TIMELINE
scene.render.filepath=os.path.join(OUT,'frame_'); scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='Filmic'; scene.view_settings.look='High Contrast'
world=bpy.data.worlds.new('W'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.005,0.005,0.015,1)
def mat(name,color,metal=0,rough=0.3,emit=None,emit_strength=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough
    if emit:
        b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=emit_strength
    return m
# chao escuro reflexivo
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-2.1))
floor=bpy.context.object; floor.data.materials.append(mat('chao',(0.02,0.02,0.04),metal=0.6,rough=0.18))
# nucleo tecnologico final: esfera luminosa + aneis
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.85,location=(0,0.25,0))
core=bpy.context.object; core.data.materials.append(mat('nucleo',(0.1,0.5,1),rough=0.1,emit=(0.2,0.7,1),emit_strength=6))
rings=[]
for i,(rad,tilt,col) in enumerate([(1.35,70,(0.6,0.2,1)),(1.6,110,(1,0.75,0.2)),(1.85,45,(0.2,0.9,1))]):
    bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=0.045,location=(0,0.25,0))
    r=bpy.context.object; r.rotation_euler=(math.radians(tilt),math.radians(i*40),0)
    r.data.materials.append(mat(f'anel{i}',col,metal=0.9,rough=0.15,emit=col,emit_strength=2.5)); rings.append(r)
# camadas internas: circuitos luminosos (grade de linhas)
for i in range(9):
    z=-1.6+i*0.4
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.15,z))
    o=bpy.context.object; o.scale=(1.7,0.02,0.015)
    col=[(0.2,0.8,1),(0.65,0.3,1),(1,0.8,0.25)][i%3]
    o.data.materials.append(mat(f'circ{i}',col,emit=col,emit_strength=4))
# bloco de obsidiana em fatias horizontais (cortes do laser)
slices=[]
NS=12
for i in range(NS):
    z=1.92-i*0.35
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.55,z))
    o=bpy.context.object; o.scale=(1.85,0.5,0.165)
    o.data.materials.append(mat(f'obs{i}',(0.015,0.015,0.03),metal=0.35,rough=0.12))
    bev=o.modifiers.new('bev','BEVEL'); bev.width=0.02; bev.segments=3
    # veio luminoso na fatia
    bpy.ops.mesh.primitive_cube_add(size=1,location=(random.uniform(-1,1),-1.06,z))
    v=bpy.context.object; v.scale=(random.uniform(0.3,0.8),0.012,0.012)
    col=[(0.2,0.8,1),(0.65,0.3,1),(1,0.8,0.25)][i%3]
    v.data.materials.append(mat(f'veio{i}',col,emit=col,emit_strength=3)); v.parent=o
    slices.append(o)
# laser: feixe emissivo + ponto de luz
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-1.35,2.3))
laser=bpy.context.object; laser.scale=(2.1,0.012,0.012)
laser.data.materials.append(mat('laser',(1,0.3,0.1),emit=(1,0.25,0.05),emit_strength=30))
bpy.ops.object.light_add(type='POINT',location=(0,-1.5,2.3))
pl=bpy.context.object; pl.data.energy=60; pl.data.color=(1,0.35,0.1); pl.parent=laser
# faiscas douradas
sparks=[]
for i in range(70):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.008,0.022),
        location=(random.uniform(-1.8,1.8),-1.1,random.uniform(-1.9,1.9)))
    o=bpy.context.object; o.data.materials.append(mat(f'f{i}',(1,0.8,0.3),emit=(1,0.75,0.25),emit_strength=8)); sparks.append(o)
# luzes roxa/azul/dourada
for loc,energy,col in [((-5,-5,4),700,(0.55,0.25,1)),((5,-5,2),600,(0.2,0.55,1)),((0,-2,7),450,(1,0.8,0.4))]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    l=bpy.context.object; l.data.energy=energy; l.data.color=col; l.data.size=4
    l.rotation_euler=(math.radians(65),0,math.radians(10))
# camera: objeto inteiro visivel, leve aproximacao
bpy.ops.object.camera_add(location=(2.2,-10.5,1.0))
cam=bpy.context.object; scene.camera=cam; cam.data.lens=50
def look_at(obj,target):
    from mathutils import Vector
    d=Vector(target)-obj.location; obj.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
cam.location=(2.4,-11,1.2); look_at(cam,(0,0,0)); cam.keyframe_insert('location',frame=1); cam.keyframe_insert('rotation_euler',frame=1)
cam.location=(1.4,-9.2,0.6); look_at(cam,(0,0,0)); cam.keyframe_insert('location',frame=TIMELINE); cam.keyframe_insert('rotation_euler',frame=TIMELINE)
# animacao: laser desce, fatias abrem p/ lados com aceleracao
for i,o in enumerate(slices):
    t=(i/(NS-1))**1.4; f0=12+int((TIMELINE-40)*t)
    o.keyframe_insert('location',frame=max(1,f0)); o.keyframe_insert('rotation_euler',frame=max(1,f0))
    side=1 if i%2==0 else -1
    o.location.x=side*2.6; o.location.y=-1.3; o.rotation_euler=(math.radians(18),math.radians(side*28),math.radians(side*10))
    o.keyframe_insert('location',frame=min(TIMELINE,f0+16)); o.keyframe_insert('rotation_euler',frame=min(TIMELINE,f0+16))
laser.location.z=2.35; laser.keyframe_insert('location',frame=1)
laser.location.z=-2.35; laser.keyframe_insert('location',frame=TIMELINE-18)
laser.location.z=-4; laser.keyframe_insert('location',frame=TIMELINE)
for p in sparks:
    z0=p.location.z; f0=12+int((TIMELINE-40)*((2-z0)/4)**1.4)
    p.keyframe_insert('location',frame=max(1,f0))
    p.location.z-=random.uniform(0.6,1.4); p.location.x+=random.uniform(-0.5,0.5); p.location.y-=0.4
    p.keyframe_insert('location',frame=min(TIMELINE,f0+16))
for i,r in enumerate(rings):
    r.keyframe_insert('rotation_euler',frame=1)
    r.rotation_euler.z+=math.radians(120+i*60); r.keyframe_insert('rotation_euler',frame=TIMELINE)
core.scale=(0.7,0.7,0.7); core.keyframe_insert('scale',frame=1)
core.scale=(1.15,1.15,1.15); core.keyframe_insert('scale',frame=TIMELINE)
if STILLS:
    for name,fr in [('inicio',8),('meio',TIMELINE//2),('final',TIMELINE-4)]:
        scene.frame_set(fr); scene.render.filepath=os.path.join(OUT,f'still_{name}.png')
        bpy.ops.render.render(write_still=True)
    import shutil
    for i,name in enumerate(['inicio','meio','final']):
        shutil.copy(os.path.join(OUT,f'still_{name}.png'),os.path.join(OUT,f'frame_{i+1:04d}.png'))
else:
    bpy.ops.render.render(animation=True)
print('RENDER_OK')
