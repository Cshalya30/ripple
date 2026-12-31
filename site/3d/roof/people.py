"""The people in the roof-off factory. MakeHuman bodies, clothes and hair (all CC0) through the MPFB add-on, posed here and baked to plain meshes.
BLENDER_USER_RESOURCES=<folder with MPFB> blender -b --factory-startup -P people.py -- <out.blend> [sheet.png]"""
import bpy, sys, math, addon_utils, pathlib
from mathutils import Vector, Matrix, Euler
A = sys.argv[sys.argv.index('--') + 1:]; addon_utils.enable('bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
D = pathlib.Path(L.get_user_data())
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
V = Vector
def mat(n, c, r=.6):
    m = bpy.data.materials.new(n); m.use_fake_user = True; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
HAT = {k: mat('hat_' + k, c, .35) for k, c in dict(yellow=(.80, .50, .02), white=(.78, .78, .75), blue=(.03, .14, .42)).items()}
VEST = {k: mat('vest_' + k, c, .75) for k, c in dict(orange=(.80, .17, .015), lime=(.50, .62, .02)).items()}; TAPE = mat('tape', (.72, .73, .70), .35)
# recolour a picture material: multiply after taking the colour out
def tint(m, col, keep=.0, gain=1.6):
    nt = m.node_tree
    for b in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
        s = b.inputs['Base Color']
        if not s.is_linked: s.default_value = (*col, 1); continue
        src = s.links[0].from_socket; h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = keep; h.inputs['Value'].default_value = gain; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*col, 1)
        nt.links.new(src, h.inputs['Color']); nt.links.new(h.outputs[0], x.inputs[6]); nt.links.new(x.outputs[2], s); b.inputs['Roughness'].default_value = .85
STAND = dict(LeftArm=(.16, .02, -1), LeftForeArm=(.06, -.22, -1), RightArm=(-.16, .02, -1), RightForeArm=(-.06, -.22, -1), LeftUpLeg=(.07, -.01, -1), RightUpLeg=(-.07, .0, -1), LeftLeg=(.03, .03, -1), RightLeg=(-.03, .04, -1))
POSE = {
 'stand': dict(STAND, Head=(0, -.05, 1)),
 'work': dict(STAND, Spine=(0, -.12, 1), Spine1=(0, -.24, 1), Spine2=(0, -.26, 1), Neck=(0, -.55, 1), Head=(0, -.50, 1), LeftArm=(.20, -.42, -1), LeftForeArm=(-.16, -1, -.02), RightArm=(-.20, -.36, -1), RightForeArm=(.10, -1, -.16), RightUpLeg=(-.08, -.12, -1), RightLeg=(-.05, .10, -1)),
 'panel': dict(STAND, Neck=(.05, -.20, 1), Head=(.08, -.16, 1), RightArm=(-.22, -.72, -.62), RightForeArm=(.10, -1, .28), LeftUpLeg=(.09, -.06, -1)),
 'lean': dict(STAND, Spine=(0, -.35, 1), Spine1=(0, -.55, 1), Spine2=(0, -.62, 1), Neck=(0, -.8, 1), Head=(0, -.62, 1), LeftArm=(.22, -.75, -.75), LeftForeArm=(-.06, -.85, -.5), RightArm=(-.22, -.75, -.75), RightForeArm=(.06, -.80, -.6), LeftUpLeg=(.08, -.22, -1), LeftLeg=(.04, .12, -1), RightUpLeg=(-.10, .20, -1), RightLeg=(-.06, .34, -1)),
 'walk': dict(STAND, Spine1=(0, -.07, 1), LeftUpLeg=(.05, -.42, -1), LeftLeg=(.03, -.10, -1), RightUpLeg=(-.05, .20, -1), RightLeg=(-.03, .62, -1), LeftArm=(.14, .30, -1), LeftForeArm=(.08, -.02, -1), RightArm=(-.14, -.28, -1), RightForeArm=(-.04, -.62, -1)),
 'push': dict(STAND, Spine=(0, -.16, 1), Spine1=(0, -.22, 1), Spine2=(0, -.24, 1), LeftArm=(.12, -.55, -.85), LeftForeArm=(-.02, -1, -.12), RightArm=(-.12, -.55, -.85), RightForeArm=(.02, -1, -.12), LeftUpLeg=(.06, -.38, -1), LeftLeg=(.03, .02, -1), RightUpLeg=(-.06, .26, -1), RightLeg=(-.04, .60, -1)),
 'read': dict(STAND, Neck=(0, -.45, 1), Head=(0, -.42, 1), LeftArm=(.20, -.20, -1), LeftForeArm=(-.30, -.95, .28), RightArm=(-.22, -.12, -1), RightForeArm=(.45, -.90, .22), RightUpLeg=(-.12, .02, -1)),
 'talk': dict(STAND, Head=(-.10, -.10, 1), RightArm=(-.24, -.20, -1), RightForeArm=(-.12, -.95, .30), LeftForeArm=(.0, -.40, -1), LeftUpLeg=(.14, .02, -1)),
 'sit': dict(STAND, Spine1=(0, -.10, 1), Neck=(0, -.25, 1), Head=(0, -.22, 1), LeftUpLeg=(.12, -1, -.06), RightUpLeg=(-.12, -1, -.06), LeftLeg=(.02, .06, -1), RightLeg=(-.02, -.12, -1), LeftArm=(.14, -.45, -1), LeftForeArm=(-.10, -1, .06), RightArm=(-.14, -.45, -1), RightForeArm=(.10, -1, .06)),
}
def person(name, pose, shirt, trouser, hat=None, vest=None, skin='young_asian_male', tone=(.62, .42, .30), hair='short04', clothes='male_casualsuit01', gender=1., age=.5, height=.52, weight=.5, muscle=.55, board=False):
    race = dict(asian=.35, caucasian=.45, african=.20); before = set(bpy.data.objects)
    b = H.create_human(scale=.1, macro_detail_dict=dict(gender=gender, age=age, muscle=muscle, weight=weight, proportions=.6, height=height, cupsize=.4, firmness=.5, race=race))
    H.set_character_skin(str(D / 'skins' / skin / f'{skin}.mhmat'), b, skin_type='MAKESKIN'); rig = H.add_builtin_rig(b, 'mixamo')
    for m in b.data.materials: tint(m, tone, .55, 1.25)
    got = {}
    for k, kind, n in (('cloth', 'Clothes', clothes), ('shoe', 'Clothes', 'shoes04'), ('hair', 'Hair', hair), ('eyes', 'Eyes', 'low-poly'), ('brow', 'Eyebrows', 'eyebrow001')):
        sub = {'Clothes': 'clothes', 'Hair': 'hair', 'Eyes': 'eyes', 'Eyebrows': 'eyebrows'}[kind]
        try: got[k] = H.add_mhclo_asset(str(D / sub / n / f'{n}.mhclo'), b, asset_type=kind, subdiv_levels=0, material_type='MAKESKIN')
        except Exception as e: print('SKIP', n, repr(e)[:90])
    c = got['cloth']; me = c.data; top = me.materials[0]; low = top.copy(); tint(top, shirt); tint(low, trouser); me.materials.append(low); zs = [v.co.z for v in me.vertices]; hgt = max(v.co.z for v in b.data.vertices); waist = hgt * .555
    if vest: me.materials.append(VEST[vest]); me.materials.append(TAPE)
    for f in me.polygons:
        p = f.center
        if p.z < waist: f.material_index = 1
        elif vest and abs(p.x) < hgt * .098 and p.z < hgt * .835: f.material_index = 3 if abs(p.z - hgt * .66) < hgt * .013 or (abs(abs(p.x) - hgt * .06) < hgt * .010 and p.z > hgt * .67) else 2
    if hat:   # a hard hat: dome, ridge and brim, sat on the head bone
        ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; pts = [v.co.copy() for v in ev.vertices]; top_z = max(v.z for v in pts); hd = [v for v in pts if v.z > top_z - .11]; cy = (min(v.y for v in hd) + max(v.y for v in hd)) / 2; R = max(max(abs(v.x) for v in hd) / .93, (max(v.y for v in hd) - min(v.y for v in hd)) / 2.24) * 1.10
        vs, fs = [], []; n, r_ = 28, 8
        for j in range(r_ + 1):
            t = j / r_ * math.pi / 2; q = math.cos(t)
            for i in range(n): a = i / n * 2 * math.pi; vs.append((R * q * math.cos(a) * .93, R * 1.12 * q * math.sin(a), R * .92 * math.sin(t) + (R * .05 if abs(math.cos(a)) < .22 and j > 1 else 0)))
        for j in range(r_):
            for i in range(n): fs.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        k0 = len(vs)
        for i in range(n): a = i / n * 2 * math.pi; e = 1.16 + (.28 if math.sin(a) < -.3 else 0) * min(1, (-math.sin(a) - .3) * 2.2); vs.append((R * e * math.cos(a) * .93, R * 1.12 * e * math.sin(a), -R * .07))
        for i in range(n): fs.append((k0 + i, k0 + (i + 1) % n, (i + 1) % n, i))
        hm = bpy.data.meshes.new('hat'); hm.from_pydata(vs, [], fs); hm.materials.append(HAT[hat]); hm.shade_smooth(); ho = bpy.data.objects.new('hat', hm); bpy.context.collection.objects.link(ho); ho.location = (0, cy, top_z + .022 - R * .92); ho.parent = rig
        g = ho.vertex_groups.new(name='mixamorig:Head'); g.add(range(len(vs)), 1, 'REPLACE'); md = ho.modifiers.new('a', 'ARMATURE'); md.object = rig; bpy.context.view_layer.update(); hm.transform(ho.matrix_world); ho.parent = None; ho.matrix_world = Matrix()
        if 'hair' in got: bpy.data.objects.remove(got.pop('hair'))
    bpy.context.view_layer.update(); order = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [s + p for s in ('Left', 'Right') for p in ('UpLeg', 'Leg', 'Arm', 'ForeArm')]
    for bn in order:
        if bn not in POSE[pose]: continue
        pb = rig.pose.bones['mixamorig:' + bn]; m = pb.matrix.copy(); y = m.to_3x3().col[1].normalized(); q = y.rotation_difference(V(POSE[pose][bn]).normalized()); pb.matrix = Matrix.Translation(m.translation) @ q.to_matrix().to_4x4() @ Matrix.Translation(-m.translation) @ m; bpy.context.view_layer.update()
    for s in ('Left', 'Right'):   # relaxed fingers
        for f in ('Index', 'Middle', 'Ring', 'Pinky'):
            for j in (1, 2, 3):
                pb = rig.pose.bones.get(f'mixamorig:{s}Hand{f}{j}')
                if pb: pb.rotation_mode = 'XYZ'; pb.rotation_euler = (.42, 0, 0)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for o in [o for o in bpy.data.objects if o not in before and o.type == 'MESH']:
        e = o.evaluated_get(dg); nm = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg); nm.transform(o.matrix_world); q = bpy.data.objects.new('t', nm); parts.append(q)
    if board:
        bm = bpy.data.meshes.new('bd'); w, d_ = .115, .16; bm.from_pydata([(-w, -d_, 0), (w, -d_, 0), (w, d_, 0), (-w, d_, 0), (-w, -d_, .012), (w, -d_, .012), (w, d_, .012), (-w, d_, .012)], [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); bm.materials.append(mat('board', (.75, .73, .66))); q = bpy.data.objects.new('t', bm)
        hnd = rig.matrix_world @ rig.pose.bones['mixamorig:LeftHand'].tail; bm.transform(Matrix.Translation(hnd + V((-.10, -.05, .03))) @ Euler((.55, 0, 0)).to_matrix().to_4x4()); parts.append(q)
    for o in [o for o in bpy.data.objects if o not in before and o not in parts]: bpy.data.objects.remove(o)
    for o in parts: bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = 'P_' + name; o.data.name = 'P_' + name; lo = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, -lo))); o.data.shade_smooth()
    print('made', name, len(o.data.vertices), 'height', round(max(v.co.z for v in o.data.vertices), 2), flush=True); return o
NAVY, KHAKI, GREY, SKY, OLIVE, WHITE = (.045, .085, .19), (.34, .27, .17), (.17, .18, .19), (.20, .33, .48), (.13, .16, .09), (.66, .66, .62)
BR1, BR2, BR3 = (.62, .42, .30), (.48, .31, .21), (.74, .53, .39)
W = [dict(name='panel1', pose='panel', shirt=NAVY, trouser=NAVY, hat='yellow', tone=BR2), dict(name='panel2', pose='panel', shirt=GREY, trouser=(.08, .09, .11), hat='blue', vest='orange', tone=BR1, weight=.62),
     dict(name='work1', pose='work', shirt=NAVY, trouser=NAVY, tone=BR2), dict(name='work2', pose='work', shirt=NAVY, trouser=(.07, .08, .10), hat='yellow', tone=BR1, weight=.42), dict(name='work3', pose='work', shirt=SKY, trouser=GREY, tone=BR3, gender=0, clothes='male_casualsuit01', skin='young_asian_female', hair='braid01', height=.45),
     dict(name='lean1', pose='lean', shirt=NAVY, trouser=NAVY, hat='yellow', tone=BR1), dict(name='walk1', pose='walk', shirt=KHAKI, trouser=(.10, .10, .11), hat='yellow', vest='lime', tone=BR2), dict(name='walk2', pose='walk', shirt=NAVY, trouser=NAVY, tone=BR1, weight=.4),
     dict(name='push1', pose='push', shirt=NAVY, trouser=NAVY, hat='yellow', vest='orange', tone=BR1), dict(name='read1', pose='read', shirt=WHITE, trouser=(.05, .06, .08), hat='white', tone=BR3, weight=.68, age=.65, skin='middleage_asian_male', board=True), dict(name='read2', pose='read', shirt=SKY, trouser=(.12, .11, .10), tone=BR1, weight=.6, age=.62, skin='middleage_asian_male', board=True),
     dict(name='stand1', pose='stand', shirt=NAVY, trouser=NAVY, hat='yellow', tone=BR2, weight=.45), dict(name='talk1', pose='talk', shirt=SKY, trouser=(.08, .08, .10), tone=BR3, weight=.66, age=.6, skin='middleage_asian_male'), dict(name='sit1', pose='sit', shirt=WHITE, trouser=GREY, tone=BR1), dict(name='sit2', pose='sit', shirt=(.42, .16, .10), trouser=GREY, tone=BR3, gender=0, skin='young_asian_female', hair='braid01', height=.45)]
out = [person(**w) for w in W]
for i, o in enumerate(out): o.location = (0, 0, 0)
bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A[0], compress=True)
if len(A) > 1:
    for i, o in enumerate(out): o.location = (i % 8 * 1.25, (i // 8) * 3.0, 0); o.rotation_euler[2] = math.radians(35)
    S = bpy.context.scene; bpy.ops.mesh.primitive_plane_add(size=60); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .85, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3; s.data.angle = .1; s.rotation_euler = (.6, .4, 0); S.collection.objects.link(s); cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); co.location = (4.4, -9.5, 8.5); co.rotation_euler = (V((4.4, 1.6, .6)) - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = 42; S.camera = co
    S.render.engine = 'CYCLES'; S.cycles.samples = 32; S.cycles.use_denoising = True; S.render.threads_mode = 'FIXED'; S.render.threads = 6; S.render.resolution_x, S.render.resolution_y = 1600, 900; S.view_settings.view_transform = 'AgX'; S.render.filepath = A[1]; bpy.ops.render.render(write_still=True)
