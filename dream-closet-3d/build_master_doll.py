import bpy, math, os
from mathutils import Vector

OUT=os.path.expanduser('~/workspace/jordy-dream-closet-3d')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.frame_start=1; scene.frame_end=49

def mat(name,color,rough=.45,metal=0,alpha=1):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if alpha<1:
        b.inputs['Alpha'].default_value=alpha;m.blend_method='BLEND'
    return m

SKIN=mat('Skin_DeepBrown',(0.13,0.055,0.028),.5)
HAIR=mat('Hair_Black',(0.015,0.01,0.012),.32)
PINK=mat('Bow_PinkSatin',(0.85,0.08,0.35),.3)
FUCHSIA=mat('Gown_Fuchsia',(0.55,0.02,0.28),.35)
LIGHTPINK=mat('Gown_LightPink',(0.95,0.35,0.55),.42)
GOLD=mat('Gold_Trim',(0.95,0.62,0.12),.25,.75)
WHITE=mat('Eye_White',(1,1,1),.18)
IRIS=mat('Eye_IrisBrown',(0.16,0.06,0.02),.15)
BLACK=mat('Eye_Pupil',(0,0,0),.12)
CHEEK=mat('Cheek_Rose',(0.85,0.3,0.32),.6)
LIP=mat('Lips_Pink',(0.75,0.12,0.28),.35)
SHOE=mat('Shoes_Pink',(0.9,0.18,0.45),.28)
RAINBOW=[mat('Hair_StreakPink',(0.95,0.2,0.6),.35),mat('Hair_StreakPurple',(0.45,0.2,0.9),.35),mat('Hair_StreakTeal',(0.05,0.7,0.75),.35)]

# Armature
arm_data=bpy.data.armatures.new('MasterDoll_Rig')
arm=bpy.data.objects.new('MasterDoll_Rig',arm_data);scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bones={}
def bone(name,head,tail,parent=None):
    b=arm_data.edit_bones.new(name);b.head=head;b.tail=tail
    if parent:b.parent=bones[parent]
    bones[name]=b;return b
bone('Hips',(0,0,.68),(0,0,.84))
bone('Spine',(0,0,.84),(0,0,.97),'Hips')
bone('Chest',(0,0,.97),(0,0,1.07),'Spine')
bone('Neck',(0,0,1.07),(0,0,1.14),'Chest')
bone('Head',(0,0,1.14),(0,0,1.48),'Neck')
for s,sgn in [('L',1),('R',-1)]:
    bone(f'UpperArm{s}',(sgn*.19,0,.99),(sgn*.34,0,.80),'Chest')
    bone(f'ForeArm{s}',(sgn*.34,0,.80),(sgn*.43,-.02,.62),f'UpperArm{s}')
    bone(f'Hand{s}',(sgn*.43,-.02,.62),(sgn*.46,-.03,.52),f'ForeArm{s}')
    bone(f'UpperLeg{s}',(sgn*.11,0,.66),(sgn*.12,0,.40),'Hips')
    bone(f'LowerLeg{s}',(sgn*.12,0,.40),(sgn*.12,0,.13),f'UpperLeg{s}')
    bone(f'Foot{s}',(sgn*.12,0,.13),(sgn*.12,-.17,.05),f'LowerLeg{s}')
bpy.ops.object.mode_set(mode='OBJECT')

parts={} # category -> objects
def finish(obj,cat,bone_name,material):
    obj.data.materials.append(material)
    vg=obj.vertex_groups.new(name=bone_name);vg.add(range(len(obj.data.vertices)),1,'REPLACE')
    for p in obj.data.polygons:p.use_smooth=True
    parts.setdefault(cat,[]).append(obj);return obj

def ellipsoid(cat,bone_name,material,loc,scale,rot=(0,0,0),seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=max(8,seg*2//3),location=loc,rotation=rot)
    o=bpy.context.object;o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,cat,bone_name,material)

def capsule(cat,bone_name,material,p1,p2,r):
    p1,p2=Vector(p1),Vector(p2);mid=(p1+p2)/2;d=p2-p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=d.length,location=mid)
    o=bpy.context.object;o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    finish(o,cat,bone_name,material)
    ellipsoid(cat,bone_name,material,p1,(r,r,r));ellipsoid(cat,bone_name,material,p2,(r,r,r))
    return o

def torus(cat,bone_name,material,loc,major,minor,scale=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=12,major_radius=major,minor_radius=minor,location=loc,rotation=rot)
    o=bpy.context.object;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,cat,bone_name,material)

def cone(cat,bone_name,material,loc,r1,r2,depth,scale=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r1,radius2=r2,depth=depth,location=loc,rotation=rot)
    o=bpy.context.object;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,cat,bone_name,material)

def lathe(cat,bone_name,material,profile,scallop=0):
    # profile [(radius,z)...] bottom->top, front is -Y
    verts=[];faces=[];N=64
    for ri,(r,z) in enumerate(profile):
        for i in range(N):
            a=2*math.pi*i/N
            rr=r*(1+scallop*math.sin(a*8)*(1-ri/(len(profile)-1)))
            verts.append((rr*math.cos(a),rr*math.sin(a)*.82,z+ (0.018*math.sin(a*8) if ri==0 else 0)))
    for ri in range(len(profile)-1):
        for i in range(N):
            a=ri*N+i;b=ri*N+(i+1)%N;c=(ri+1)*N+(i+1)%N;d=(ri+1)*N+i
            faces.append((a,b,c,d))
    me=bpy.data.meshes.new(cat+'Mesh');me.from_pydata(verts,[],faces);me.update()
    o=bpy.data.objects.new(cat+'Part',me);scene.collection.objects.link(o)
    return finish(o,cat,bone_name,material)

# Body / skin
ellipsoid('Body_Skin','Head',SKIN,(0,0,1.20),(.335,.30,.355))
ellipsoid('Body_Skin','Head',SKIN,(.335,0,1.18),(.055,.045,.085))
ellipsoid('Body_Skin','Head',SKIN,(-.335,0,1.18),(.055,.045,.085))
ellipsoid('Body_Skin','Head',SKIN,(0,-.29,1.13),(.032,.028,.042)) # nose
capsule('Body_Skin','Neck',SKIN,(0,0,1.02),(0,0,1.14),.085)
ellipsoid('Body_Skin','Chest',SKIN,(0,0,.96),(.19,.14,.16))
for s,sgn in [('L',1),('R',-1)]:
    capsule('Body_Skin',f'UpperArm{s}',SKIN,(sgn*.20,0,.98),(sgn*.34,0,.80),.062)
    capsule('Body_Skin',f'ForeArm{s}',SKIN,(sgn*.34,0,.80),(sgn*.43,-.02,.62),.052)
    ellipsoid('Body_Skin',f'Hand{s}',SKIN,(sgn*.45,-.025,.56),(.055,.045,.085))
    capsule('Body_Skin',f'UpperLeg{s}',SKIN,(sgn*.11,0,.66),(sgn*.12,0,.40),.082)
    capsule('Body_Skin',f'LowerLeg{s}',SKIN,(sgn*.12,0,.40),(sgn*.12,0,.13),.062)
    # shoes: rounded toe + heel + strap
    ellipsoid('Shoes_Pink',f'Foot{s}',SHOE,(sgn*.12,-.07,.065),(.085,.16,.055))
    cone('Shoes_Pink',f'Foot{s}',SHOE,(sgn*.12,.045,.045),.045,.025,.09)
    torus('Shoes_Pink',f'Foot{s}',GOLD,(sgn*.12,-.01,.13),.065,.012,scale=(1,.8,1),rot=(math.radians(75),0,0))
    ellipsoid('Shoes_Pink',f'Foot{s}',PINK,(sgn*.12,-.20,.09),(.045,.03,.035))

# Face
for sgn in [1,-1]:
    ellipsoid('Eyes_Expressive','Head',WHITE,(sgn*.125,-.265,1.24),(.082,.045,.105))
    ellipsoid('Eyes_Expressive','Head',IRIS,(sgn*.125,-.302,1.235),(.052,.025,.072))
    ellipsoid('Eyes_Expressive','Head',BLACK,(sgn*.125,-.322,1.235),(.030,.014,.045))
    ellipsoid('Eyes_Expressive','Head',WHITE,(sgn*.105,-.335,1.275),(.016,.008,.022))
    ellipsoid('Eyes_Expressive','Head',WHITE,(sgn*.145,-.332,1.20),(.010,.006,.014))
    # lashes: small dark capsules along top outer eye
    for k in range(4):
        capsule('Eyes_Expressive','Head',BLACK,(sgn*(.07+k*.035),-.29,1.335-k*.008),(sgn*(.06+k*.04),-.31,1.37-k*.01),.008)
    ellipsoid('Face_Details','Head',CHEEK,(sgn*.205,-.26,1.10),(.06,.02,.035))
ellipsoid('Face_Details','Head',LIP,(0,-.288,1.035),(.058,.024,.026))
ellipsoid('Face_Details','Head',WHITE,(0,-.305,1.045),(.045,.012,.014))

# Hair: cap + many curls (same identity, dimensional)
ellipsoid('Hair_Curls','Head',HAIR,(0,.055,1.31),(.355,.315,.34))
import random;random.seed(7)
curl_centers=[]
for i in range(150):
    # distribute on upper/back/sides of head ellipsoid, avoid face front center
    theta=random.uniform(0,2*math.pi);phi=random.uniform(-.25,1.25) # from top-ish
    x=.35*math.sin(phi)*math.cos(theta);y=.31*math.sin(phi)*math.sin(theta);z=1.28+.34*math.cos(phi)
    if y<-.16 and z<1.42 and abs(x)<.27: continue
    curl_centers.append((x,y+.03,z))
# long side curls
for sgn in [1,-1]:
    for k in range(16):
        curl_centers.append((sgn*(.33+random.uniform(-.03,.04)),random.uniform(-.08,.16),1.28-k*.035))
for idx,c in enumerate(curl_centers):
    r=random.uniform(.042,.072)
    m=RAINBOW[idx%3] if idx%17==0 else HAIR
    ellipsoid('Hair_Curls','Head',m,c,(r,r*.92,r),seg=14)
# fringe curls above eyes
for x in [-.24,-.16,-.08,0,.08,.16,.24]:
    ellipsoid('Hair_Curls','Head',HAIR,(x,-.25,1.46),(.075,.065,.075))

# Big pink bow (accessory, independently removable/recolorable)
ellipsoid('Accessory_Bow','Head',PINK,(.23,-.16,1.60),(.17,.07,.075),rot=(0,0,.45))
ellipsoid('Accessory_Bow','Head',PINK,(-.05,-.18,1.64),(.17,.07,.075),rot=(0,0,-.45))
ellipsoid('Accessory_Bow','Head',LIGHTPINK,(.09,-.20,1.62),(.07,.06,.07))
cone('Accessory_Bow','Head',PINK,(.17,-.06,1.43),.055,.015,.18,scale=(1,.45,1),rot=(0,.35,0))
cone('Accessory_Bow','Head',PINK,(.02,-.08,1.44),.055,.015,.18,scale=(1,.45,1),rot=(0,-.3,0))
ellipsoid('Accessory_Bow','Head',GOLD,(.09,-.20,1.60),(.032,.02,.032))

# Crown accessory (small, behind bow)
torus('Accessory_Crown','Head',GOLD,(0,.02,1.55),.17,.018,scale=(1,.85,1))
for i in range(7):
    a=math.pi*(i/6)-math.pi/2
    cone('Accessory_Crown','Head',GOLD,(.17*math.cos(a),.02+.145*math.sin(a),1.62),.028,.004,.11)

# Gown
lathe('Gown_Fuchsia','Spine',LIGHTPINK,[(.47,.315),(.44,.40),(.36,.52),(.27,.66),(.20,.78)],scallop=.025)
lathe('Gown_Fuchsia','Spine',FUCHSIA,[(.455,.36),(.43,.50),(.34,.64),(.24,.77),(.185,.86)],scallop=.015)
lathe('Gown_Fuchsia','Chest',FUCHSIA,[(.19,.82),(.205,.92),(.19,1.00),(.145,1.06)])
torus('Gown_Fuchsia','Spine',GOLD,(0,0,.845),.20,.022,scale=(1,.82,1))
torus('Gown_Fuchsia','Spine',GOLD,(0,0,.345),.465,.018,scale=(1,.82,1))
for sgn in [1,-1]:
    ellipsoid('Gown_Fuchsia',f'UpperArm{"L" if sgn>0 else "R"}',LIGHTPINK,(sgn*.225,0,.985),(.105,.095,.105))
ellipsoid('Gown_Fuchsia','Chest',GOLD,(0,-.185,.94),(.055,.025,.07))
ellipsoid('Gown_Fuchsia','Chest',PINK,(0,-.205,.94),(.035,.018,.045))
# gold sparkle dots on skirt
for i in range(28):
    a=random.uniform(0,2*math.pi);z=random.uniform(.38,.74);r=.47-(z-.34)*.55
    ellipsoid('Gown_Fuchsia','Spine',GOLD,(r*math.cos(a),r*.82*math.sin(a),z),(.014,.014,.014))

# Join by category, preserving vertex groups/materials
joined=[]
for cat,objs in list(parts.items()):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1:bpy.ops.object.join()
    o=bpy.context.object;o.name=cat
    mod=o.modifiers.new('Armature','ARMATURE');mod.object=arm
    o.parent=arm
    joined.append(o)

# Pose/animation helpers
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='POSE')
for pb in arm.pose.bones:pb.rotation_mode='XYZ'

def clear_pose():
    for pb in arm.pose.bones:
        pb.rotation_euler=(0,0,0);pb.location=(0,0,0)

def key(frame,pose,hips_loc=(0,0,0)):
    scene.frame_set(frame);clear_pose()
    for name,(rx,ry,rz) in pose.items():
        arm.pose.bones[name].rotation_euler=(math.radians(rx),math.radians(ry),math.radians(rz))
    arm.pose.bones['Hips'].location=hips_loc
    for pb in arm.pose.bones:
        pb.keyframe_insert('rotation_euler',frame=frame)
        if pb.name=='Hips':pb.keyframe_insert('location',frame=frame)

def make_action(name,keys):
    clear_pose()
    act=bpy.data.actions.new(name);act.use_fake_user=True
    arm.animation_data_create();arm.animation_data.action=act
    for frame,pose,loc in keys:key(frame,pose,loc)
    return act

D=lambda **kw:kw
# Walk: alternating legs/arms, knee bend, bob. Rotation X = swing.
make_action('Walk',[
 (1,D(UpperLegL=(35,0,0),LowerLegL=(-12,0,0),UpperLegR=(-30,0,0),LowerLegR=(-25,0,0),UpperArmL=(-28,0,8),UpperArmR=(28,0,-8),Chest=(0,6,0)),(0,0,.01)),
 (7,D(UpperLegL=(0,0,0),LowerLegL=(-35,0,0),UpperLegR=(0,0,0),LowerLegR=(-8,0,0),UpperArmL=(0,0,8),UpperArmR=(0,0,-8)),(0,0,.045)),
 (13,D(UpperLegL=(-30,0,0),LowerLegL=(-25,0,0),UpperLegR=(35,0,0),LowerLegR=(-12,0,0),UpperArmL=(28,0,8),UpperArmR=(-28,0,-8),Chest=(0,-6,0)),(0,0,.01)),
 (19,D(UpperLegL=(0,0,0),LowerLegL=(-8,0,0),UpperLegR=(0,0,0),LowerLegR=(-35,0,0),UpperArmL=(0,0,8),UpperArmR=(0,0,-8)),(0,0,.045)),
 (25,D(UpperLegL=(35,0,0),LowerLegL=(-12,0,0),UpperLegR=(-30,0,0),LowerLegR=(-25,0,0),UpperArmL=(-28,0,8),UpperArmR=(28,0,-8),Chest=(0,6,0)),(0,0,.01)),
])
make_action('Dance',[
 (1,D(UpperArmL=(0,0,125),ForeArmL=(0,0,25),UpperArmR=(0,0,-35),UpperLegL=(18,0,8),LowerLegL=(-25,0,0),Hips=(0,0,10),Chest=(0,0,-8),Head=(0,0,8)),(0,0,.02)),
 (7,D(UpperArmL=(0,0,45),UpperArmR=(0,0,-125),ForeArmR=(0,0,-25),UpperLegR=(18,0,-8),LowerLegR=(-25,0,0),Hips=(0,0,-10),Chest=(0,0,8),Head=(0,0,-8)),(0,0,.07)),
 (13,D(UpperArmL=(-55,0,95),UpperArmR=(-55,0,-95),UpperLegL=(0,0,14),UpperLegR=(0,0,-14),LowerLegL=(-35,0,0),LowerLegR=(-35,0,0),Hips=(8,0,0)),(0,0,-.03)),
 (19,D(UpperArmL=(0,0,125),ForeArmL=(0,0,25),UpperArmR=(0,0,-35),UpperLegL=(18,0,8),LowerLegL=(-25,0,0),Hips=(0,0,10),Chest=(0,0,-8),Head=(0,0,8)),(0,0,.02)),
 (25,D(UpperArmL=(0,0,45),UpperArmR=(0,0,-125),ForeArmR=(0,0,-25),UpperLegR=(18,0,-8),LowerLegR=(-25,0,0),Hips=(0,0,-10),Chest=(0,0,8),Head=(0,0,-8)),(0,0,.07)),
])
make_action('Wiggle',[
 (1,D(Hips=(0,0,14),Chest=(0,0,-10),Head=(0,0,7),UpperArmL=(0,0,38),UpperArmR=(0,0,-38),LowerLegL=(-18,0,0)),(0,0,0)),
 (7,D(Hips=(0,12,-14),Chest=(0,0,10),Head=(0,0,-7),UpperArmL=(0,0,55),UpperArmR=(0,0,-55),LowerLegR=(-18,0,0)),(0,0,.025)),
 (13,D(Hips=(0,0,14),Chest=(0,0,-10),Head=(0,0,7),UpperArmL=(0,0,38),UpperArmR=(0,0,-38),LowerLegL=(-18,0,0)),(0,0,0)),
 (19,D(Hips=(0,-12,-14),Chest=(0,0,10),Head=(0,0,-7),UpperArmL=(0,0,55),UpperArmR=(0,0,-55),LowerLegR=(-18,0,0)),(0,0,.025)),
 (25,D(Hips=(0,0,14),Chest=(0,0,-10),Head=(0,0,7),UpperArmL=(0,0,38),UpperArmR=(0,0,-38),LowerLegL=(-18,0,0)),(0,0,0)),
])
make_action('Jump',[
 (1,D(),(0,0,0)),
 (7,D(UpperLegL=(38,0,4),UpperLegR=(38,0,-4),LowerLegL=(-65,0,0),LowerLegR=(-65,0,0),UpperArmL=(35,0,18),UpperArmR=(35,0,-18),Chest=(14,0,0)),(0,0,-.13)),
 (13,D(UpperLegL=(-12,0,7),UpperLegR=(-12,0,-7),LowerLegL=(-18,0,0),LowerLegR=(-18,0,0),UpperArmL=(0,0,155),UpperArmR=(0,0,-155),Chest=(-7,0,0)),(0,0,.34)),
 (19,D(UpperLegL=(28,0,4),UpperLegR=(28,0,-4),LowerLegL=(-48,0,0),LowerLegR=(-48,0,0),UpperArmL=(0,0,65),UpperArmR=(0,0,-65),Chest=(10,0,0)),(0,0,-.08)),
 (25,D(),(0,0,0)),
])
make_action('Twirl',[
 (1,D(Hips=(0,0,0),UpperArmL=(0,0,82),UpperArmR=(0,0,-82),UpperLegL=(8,0,5),UpperLegR=(-8,0,-5)),(0,0,.02)),
 (13,D(Hips=(0,180,0),UpperArmL=(0,0,95),UpperArmR=(0,0,-95),Head=(0,0,6)),(0,0,.07)),
 (25,D(Hips=(0,360,0),UpperArmL=(0,0,82),UpperArmR=(0,0,-82),UpperLegL=(8,0,5),UpperLegR=(-8,0,-5)),(0,0,.02)),
])
make_action('Wave',[
 (1,D(UpperArmR=(0,0,-145),ForeArmR=(0,0,-18),Head=(0,0,-7)),(0,0,0)),
 (7,D(UpperArmR=(0,0,-145),ForeArmR=(0,0,28),Head=(0,0,5)),(0,0,.015)),
 (13,D(UpperArmR=(0,0,-145),ForeArmR=(0,0,-18),Head=(0,0,-7)),(0,0,0)),
 (19,D(UpperArmR=(0,0,-145),ForeArmR=(0,0,28),Head=(0,0,5)),(0,0,.015)),
 (25,D(UpperArmR=(0,0,-145),ForeArmR=(0,0,-18),Head=(0,0,-7)),(0,0,0)),
])
make_action('Idle',[
 (1,D(Chest=(2,0,0),Head=(0,0,3),UpperArmL=(0,0,7),UpperArmR=(0,0,-7)),(0,0,0)),
 (13,D(Chest=(-2,0,0),Head=(0,0,-3),UpperArmL=(0,0,11),UpperArmR=(0,0,-11)),(0,0,.018)),
 (25,D(Chest=(2,0,0),Head=(0,0,3),UpperArmL=(0,0,7),UpperArmR=(0,0,-7)),(0,0,0)),
])
clear_pose();scene.frame_set(1)
bpy.ops.object.mode_set(mode='OBJECT')

# Save blend + export GLB
os.makedirs(os.path.join(OUT,'assets'),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'assets','master-doll.blend'))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'assets','master-doll.glb'),export_format='GLB',
    export_animations=True,export_animation_mode='ACTIONS',export_yup=True,export_apply=False,
    export_skins=True,export_morph=False)
print('EXPORTED',os.path.getsize(os.path.join(OUT,'assets','master-doll.glb')))

if os.environ.get('SKIP_RENDER'): raise SystemExit
# Render stills (Workbench, headless-safe)
scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.device='CPU';scene.cycles.use_denoising=False
scene.render.resolution_x=432;scene.render.resolution_y=576;scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('World');scene.world.color=(1,.88,.93)
cam_data=bpy.data.cameras.new('Cam');cam=bpy.data.objects.new('Cam',cam_data);scene.collection.objects.link(cam)
cam.location=(0,-3.4,1.05);cam.rotation_euler=(math.radians(86),0,0);scene.camera=cam
ld=bpy.data.lights.new('Sun','SUN');ld.energy=3;lo=bpy.data.objects.new('Sun',ld);scene.collection.objects.link(lo);lo.rotation_euler=(math.radians(55),0,math.radians(-25))
# floor
bpy.ops.mesh.primitive_plane_add(size=6,location=(0,0,0));floor=bpy.context.object
floor.data.materials.append(mat('Floor_Pink',(1,.82,.9),.8))
os.makedirs(os.path.join(OUT,'preview','renders'),exist_ok=True)
arm.animation_data.action=bpy.data.actions['Idle'];scene.frame_set(1)
scene.render.filepath=os.path.join(OUT,'preview','renders','master-doll.png')
bpy.ops.render.render(write_still=True)
# frame strips for recording GIF
for act_name in ['Walk','Dance','Wiggle','Jump','Twirl']:
    arm.animation_data.action=bpy.data.actions[act_name]
    for i,f in enumerate([1,7,13,19]):
        scene.frame_set(f)
        scene.render.filepath=os.path.join(OUT,'preview','renders',f'{act_name.lower()}-{i}.png')
        bpy.ops.render.render(write_still=True)
print('RENDERED')
