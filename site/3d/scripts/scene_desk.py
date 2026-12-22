"""6:58 AM: the owner's desk from straight above. 1 unit = 100 page pixels, flat camera, so the page's text lands exactly on the screen and the sheet.
Args: outdir width samples [phone]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
A = sys.argv[sys.argv.index('--') + 1:]; out, W, S = A[0], int(A[1]), int(A[2]); PHONE = len(A) > 3
PW, PHT = (390, 960) if PHONE else (1440, 860); K = 44  # one metre of a real object = 44 units
sc = reset(); X = lambda x: (x - PW / 2) / 100; Y = lambda y: (PHT / 2 - y) / 100
def mat(name, col, rough, metal=0, coat=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
# ---- desk top: steel, brush-painted the same green as the wall, worn to primer in places
top = plane('top', 40, 30, (0, 0, 0)); m = bpy.data.materials.new('top'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
d = tex(nt, 'blue_metal_plate', 'Diffuse', .11, 'sRGB'); bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(d.outputs[0], bw.inputs[0]); rng = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(bw.outputs[0], rng.inputs[0]); [setattr(rng.inputs[i], 'default_value', v) for i, v in ((1, .05), (2, .5), (3, .62), (4, 1.35))]
gr = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(rng.outputs[0], gr.inputs[i]) for i in range(3)]
nt.links.new(mix(nt, 1.0, lin('#1B5B43'), gr.outputs[0], 'MULTIPLY'), b.inputs['Base Color']); ro = tex(nt, 'blue_metal_plate', 'Rough', .11); nt.links.new(math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', ro.outputs[0], .5), .30), b.inputs['Roughness'])
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .5; nt.links.new(tex(nt, 'blue_metal_plate', 'nor_gl', .11).outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal']); top.data.materials.append(m)
# ---- the phone: rounded slab, metal band, black glass, lit screen
def slab(name, w, h, r, z0, z1, bev, material, seg=14):
    pts = []
    for cx, cy, a0 in ((w/2 - r, h/2 - r, 0), (-w/2 + r, h/2 - r, 90), (-w/2 + r, -h/2 + r, 180), (w/2 - r, -h/2 + r, 270)):
        for i in range(seg + 1): t = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    n = len(pts); vs = [(x, y, z) for z in (z0, z1) for x, y in pts]; fs = [tuple(range(n, 2 * n)), tuple(reversed(range(n)))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(material)
    if bev: bv = o.modifiers.new('b', 'BEVEL'); bv.width = bev; bv.segments = 5; bv.limit_method = 'ANGLE'
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return o
w, h, cx, cy = (3.52, 7.41, X(195), Y(450) - 3.705) if PHONE else (3.40, 7.16, X(735), Y(452))
band = mat('band', (.10, .105, .10), .32, 1); glass = mat('glass', (.004, .005, .005), .06, 0, 1); lit = mat('screen', lin('#E6DBC4'), .5, 0, 0, .55)
for o in (slab('body', w, h, .50, .02, .37, .09, band), slab('glass', w - .06, h - .06, .47, .30, .385, .02, glass), slab('scr', w - .22, h - .22, .40, .386, .387, 0, lit), slab('key', .05, .62, .02, .12, .24, .015, band)):
    o.location.x += cx + (w / 2 + .01 if o.name == 'key' else 0); o.location.y += cy + (1.5 if o.name == 'key' else 0)
# ---- the sheet the page draws on
def P(n, x, y, z, rot, scale, keep=None): e = load(n, (0, 0, 0), keep=keep); e.matrix_world = Matrix.Translation((X(x), Y(y), z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(scale, 4) @ e.matrix_world; return e
if PHONE:
    sh = load('office_notepads', keep=['office_notepads_a4_stack']); sh.matrix_world = Matrix.Translation((X(195), Y(298), .01)) @ Matrix.Rotation(math.radians(-1.2), 4, 'Z') @ Matrix.Diagonal((3.52 / .21, 2.64 / .29, 14, 1)) @ sh.matrix_world
else:
    P('clipboard', 1180, 428, 0, 1.6, K * .45)
    sh = load('office_notepads', keep=['office_notepads_a4_stack']); sh.matrix_world = Matrix.Translation((X(1180), Y(462), .10)) @ Matrix.Rotation(math.radians(1.6), 4, 'Z') @ Matrix.Diagonal((3.96 / .21, 5.52 / .29, 5, 1)) @ sh.matrix_world
    P('stationery_supplies', 330, 690, .0, -14, K * .8, ['stationery_supplies_pencil_used'])
    P('tea_set_01', 95, 800, .0, 0, K * .56, ['tea_set_01_saucer_circular_03']); P('tea_set_01', 95, 800, .25, 35, K * .56, ['tea_set_01_cup_small_01'])
    # tea, filled to just under the rim: the disc is cut to the cup's own inner wall
    bpy.context.view_layer.update(); cup = [o for o in bpy.data.objects if o.name.startswith('tea_set_01_cup')][0]; vs = [cup.matrix_world @ v.co for v in cup.data.vertices]; zt = max(v.z for v in vs); rim = [v for v in vs if v.z > zt - .04]
    ex = [(min(v[i] for v in rim) + max(v[i] for v in rim)) / 2 for i in (0, 1)]; R = min(max(v[i] for v in rim) - min(v[i] for v in rim) for i in (0, 1)) / 2
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=R * .90, fill_type='NGON', location=(*ex, zt - .32)); t = bpy.context.object; t.data.materials.append(mat('tea', lin('#94705A'), .08, 0, .6))
# ---- 6:58 AM: the same low sun, through the window bars
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 7.2; sun.angle = math.radians(1.1); sun.color = (1, .80, .56); so = bpy.data.objects.new('sun', sun); bpy.context.collection.objects.link(so)
SD = Vector((.80, -.42, -.52)).normalized(); so.rotation_euler = SD.to_track_quat('-Z', 'Y').to_euler()
gm = mat('blk', (.02, .02, .02), 1)
def bar(x, y, w, h, a=0):
    H = 14; t = H / -SD.z; o = plane('gobo', w, h, (x - SD.x * t, y - SD.y * t, H), (0, 0, math.radians(a))); o.data.materials.append(gm); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
if PHONE: bar(X(0) - 9, 0, 18.6, 60, -14); bar(X(330), 0, .28, 60, -14); bar(0, Y(420), 60, .28, -14)
else: bar(X(520) - 20, 0, 40, 90, -14); bar(X(985), 0, .42, 60, -14); bar(0, Y(300), 60, .42, -14); bar(0, Y(1010) - 4, 60, 8, -14)
area((-9, 9, 14), (0, 0, 0), 9, 900, (1, .93, .82)); area((9, -8, 16), (0, 0, 0), 12, 520, (.86, .93, 1)); world('empty_warehouse_01', .32, 40)
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'AREA': o.visible_glossy = False
setup(W, round(W * PHT / PW), S, exposure=.32); c = camera((0, 0, 30), (0, 0, 0)); c.rotation_euler = (0, 0, 0); c.data.type = 'ORTHO'; c.data.ortho_scale = max(PW, PHT) / 100
render(os.path.join(out, ('dp' if PHONE else 'd') + '.png'))
