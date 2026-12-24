# ASMR premium: bloco solido sobre mesa de madeira, lamina corta revelando imagem IA.
import bpy, sys, math, random, os
argv=sys.argv[sys.argv.index('--')+1:]
OUT=argv[0]; RES=int(argv[1]) if len(argv)>1 else 540; NFRAMES=int(argv[2]) if len(argv)>2 else 90
STILLS = (NFRAMES==3)
TIMELINE = 180 if STILLS else NFRAMES
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=64; scene.cycles.device='CPU'; scene.cycles.use_denoising=True
scene.render.resolution_x=RES; scene.render.resolution_y=int(RES*16/9); scene.render.fps=30
scene.frame_start=1; scene.frame_end=TIMELINE
scene.render.filepath=os.path.join(OUT,'frame_'); scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='Filmic'; scene.view_settings.look='Medium High Contrast'
world=bpy.data.worlds.new('W'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.02,1)
def mat(name,color,metal=0,rough=0.35,sss=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Metallic'].default_value=metal
    b.inputs['Roughness'].default_value=rough
    if sss: b.inputs['Subsurface Weight'].default_value=sss
    return m
# mesa de madeira procedural
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-1.62))
table=bpy.context.object; tm=bpy.data.materials.new('madeira'); tm.use_nodes=True
nt=tm.node_tree; bsdf=nt.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value=0.55
tex=nt.nodes.new('ShaderNodeTexCoord'); wave=nt.nodes.new('ShaderNodeTexWave')
wave.wave_type='BANDS'; wave.inputs['Scale'].default_value=2.2; wave.inputs['Distortion'].default_value=6; wave.inputs['Detail'].default_value=4
ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(0.16,0.07,0.03,1); ramp.color_ramp.elements[1].color=(0.42,0.22,0.10,1)
bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=0.35
nt.links.new(tex.outputs['Object'],wave.inputs['Vector']); nt.links.new(wave.outputs['Color'],ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'],bsdf.inputs['Base Color']); nt.links.new(wave.outputs['Color'],bump.inputs['Height'])
nt.links.new(bump.outputs['Normal'],bsdf.inputs['Normal']); table.data.materials.append(tm)
# imagem revelada: cerebro de IA (gradiente + nucleo brilhante)
COLS,ROWS=14,18; blocks=[]
for r in range(ROWS):
    for c in range(COLS):
        x=(c-(COLS-1)/2)*0.26; z=((ROWS-1)/2-r)*0.26
        d=math.sqrt((x/1.5)**2+(z/1.9)**2)
        if d<0.35: col=(1.0,0.85,0.3)
        elif d<0.75: col=(0.1,0.75,0.95)
        elif d<1.0: col=(0.45,0.2,0.9)
        else: col=(0.05,0.05,0.18)
        bpy.ops.mesh.primitive_cube_add(size=0.245,location=(x,0,z))
        o=bpy.context.object; o.scale.y=2.2
        o.data.materials.append(mat(f'b{c}_{r}',col,rough=0.28,sss=0.25)); blocks.append(o)
        bev=o.modifiers.new('bev','BEVEL'); bev.width=0.012; bev.segments=2
# capa solida inicial (some conforme lamina desce, por fileiras)
covers=[]
for r in range(ROWS):
    z=((ROWS-1)/2-r)*0.26
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.56,z))
    o=bpy.context.object; o.scale=(1.86,0.06,0.145)
    o.data.materials.append(mat(f'capa{r}',(0.92,0.88,0.82),rough=0.5,sss=0.4)); covers.append(o)
# lamina realista
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-0.95,2.8))
blade=bpy.context.object; blade.scale=(2.3,0.03,0.55); blade.rotation_euler=(math.radians(8),0,0)
blade.data.materials.append(mat('lamina',(0.9,0.92,0.95),metal=1,rough=0.08))
bev=blade.modifiers.new('bev','BEVEL'); bev.width=0.01; bev.segments=3
# particulas (esferinhas que caem nos cortes)
parts=[]
for i in range(60):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.012,0.03),
        location=(random.uniform(-1.7,1.7),-0.65,random.uniform(-2,2)))
    o=bpy.context.object; o.data.materials.append(mat(f'p{i}',(0.95,0.9,0.85),rough=0.6)); parts.append(o)
# iluminacao cinematografica
for loc,energy,size in [((4,-5,5),900,3),((-5,-3,1),260,4),((0,3,6),500,2)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    l=bpy.context.object; l.data.energy=energy; l.data.size=size
    l.rotation_euler=(math.radians(65),0,math.radians(15))
# camera proxima, perspectiva 3D, aproximacao
bpy.ops.object.camera_add(location=(2.6,-7.5,1.2))
cam=bpy.context.object; scene.camera=cam; cam.data.lens=55
def look_at(obj,target):
    from mathutils import Vector
    d=Vector(target)-obj.location; obj.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
cam.location=(2.4,-9.5,1.6); look_at(cam,(0,0,0)); cam.keyframe_insert('location',frame=1); cam.keyframe_insert('rotation_euler',frame=1)
cam.location=(1.0,-7.2,0.6); look_at(cam,(0,0,0)); cam.keyframe_insert('location',frame=TIMELINE); cam.keyframe_insert('rotation_euler',frame=TIMELINE)
# animacao cortes com aceleracao progressiva
for r,cover in enumerate(covers):
    t=(r/(ROWS-1))**1.5; f0=10+int((TIMELINE-30)*t)
    cover.location.y=-0.56; cover.keyframe_insert('location',frame=max(1,f0))
    cover.location.y=-1.6; cover.location.z-=0.5; cover.rotation_euler.x=math.radians(35)
    cover.keyframe_insert('location',frame=min(TIMELINE,f0+10)); cover.keyframe_insert('rotation_euler',frame=min(TIMELINE,f0+10))
for o in blocks:
    o.keyframe_insert('location',frame=1)
for p in parts:
    z0=p.location.z; f0=10+int((TIMELINE-30)*((2.2-z0)/4.4)**1.5)
    p.keyframe_insert('location',frame=max(1,f0))
    p.location.z=-1.58; p.location.y=-1.1; p.keyframe_insert('location',frame=min(TIMELINE,f0+14))
blade.location.z=2.9; blade.keyframe_insert('location',frame=1)
blade.location.z=-2.9; blade.keyframe_insert('location',frame=TIMELINE-12)
blade.location.z=-4.5; blade.keyframe_insert('location',frame=TIMELINE)
if STILLS:
    for name,fr in [('inicio',8),('meio',TIMELINE//2),('final',TIMELINE-4)]:
        scene.frame_set(fr); scene.render.filepath=os.path.join(OUT,f'still_{name}.png')
        bpy.ops.render.render(write_still=True)
    # gera mp4 curto com as 3 imagens p/ artefato unico
    scene.render.filepath=os.path.join(OUT,'frame_')
    for i,name in enumerate(['inicio','meio','final']):
        import shutil; shutil.copy(os.path.join(OUT,f'still_{name}.png'),os.path.join(OUT,f'frame_{i+1:04d}.png'))
else:
    bpy.ops.render.render(animation=True)
print('RENDER_OK')
