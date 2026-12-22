"""Direction B: four enamel boards on a chain, coming at you out of a dark hall. Args: outdir width samples [portrait]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
a = sys.argv[sys.argv.index('--') + 1:]; out, W, S = a[0], int(a[1]), int(a[2]); PORT = len(a) > 3
sc = reset(); CAM = Vector((0, -9, 1.5))
def surf(name, t, scale, tint, f, rough=None, flat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    nt.links.new(mix(nt, flat, mix(nt, f, tex(nt, t, 'Diffuse', scale, 'sRGB').outputs[0], tint, 'MULTIPLY'), tint), b.inputs['Base Color'])
    if rough is None: nt.links.new(tex(nt, t, 'Rough', scale).outputs[0], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(nt, t, 'nor_gl', scale).outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal']); return m
gw = surf('gw', 'painted_plaster_wall', .4, lin('#1F6B4E'), 1); sh = surf('sheet', 'box_profile_metal_sheet', .5, lin('#1E5F47'), 1, .5, .88); fl = surf('fl', 'concrete_floor_worn_001', .3, (.15, .235, .185), 1, .55)
for n, w, h, l, r, m in (('floor', 30, 30, (0, 0, 0), (0, 0, 0), fl), ('back', 30, 9, (0, 7, 4.5), (math.pi/2, 0, 0), sh), ('left', 30, 9, (-8.5, 0, 4.5), (math.pi/2, 0, math.pi/2), gw), ('right', 30, 9, (7.5, 0, 4.5), (math.pi/2, 0, -math.pi/2), gw), ('roof', 30, 30, (0, 0, 7.2), (math.pi, 0, 0), sh)):
    plane(n, w, h, l, r).data.materials.append(m)
steel = bpy.data.materials.new('steel'); steel.use_nodes = True; b = steel.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .38; b.inputs['Base Color'].default_value = (.30, .29, .27, 1)
def enamel(n):
    m = bpy.data.materials.new('en' + n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(HERE, '..', 'textures_own', f'board_{n}.png')); uv = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uv.outputs[0], i.inputs[0])
    # chips: rust shows through near the rim and in a few random spots
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], s.inputs[0]); ed = [math_node(nt, 'ABSOLUTE', math_node(nt, 'SUBTRACT', s.outputs[k], .5)) for k in (0, 1)]
    e = math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', math_node(nt, 'MAXIMUM', *ed), .43), 5.2, True)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5.5; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .68; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs[1].default_value = (int(n) * 3.7, 0, 0); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0])
    chip = math_node(nt, 'GREATER_THAN', math_node(nt, 'ADD', nz.outputs[0], e), .775)
    rust = tex(nt, 'rusty_metal_02', 'Diffuse', 1.2, 'sRGB').outputs[0]
    nt.links.new(mix(nt, chip, i.outputs[0], rust), b.inputs['Base Color'])
    nt.links.new(math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', chip, .6), .17), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .06
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .004; bp.inputs['Strength'].default_value = .6; nt.links.new(math_node(nt, 'SUBTRACT', 1, chip), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
BW, BH = 1.5, .975
def board(n, loc, yaw, roll=0):
    """Pressed-steel sign: a dished grid with rounded corners and a rolled rim, UVs matching the painted face."""
    N, M = 60, 40; vs = []; fs = []; R = .075
    for j in range(M + 1):
        for i in range(N + 1):
            u, v = i / N - .5, j / M - .5; x, z = u * BW, v * BH; dx, dz = max(abs(x) - (BW/2 - R), 0), max(abs(z) - (BH/2 - R), 0); q = math.hypot(dx, dz)
            if q > R: x = math.copysign(BW/2 - R + dx * R / q, x); z = math.copysign(BH/2 - R + dz * R / q, z)
            rim = min(BW/2 - abs(x), BH/2 - abs(z)); y = -.020 * (1 - (2*u)**4) * (1 - (2*v)**4) + (.012 if rim < .012 else 0); vs.append((x, y, z))
    for j in range(M):
        for i in range(N): k = j * (N + 1) + i; fs.append((k, k + 1, k + N + 2, k + N + 1))
    me = bpy.data.meshes.new('b' + n); me.from_pydata(vs, [], fs); uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices): uv.data[li].uv = ((vi % (N + 1)) / N, (vi // (N + 1)) / M)
    o = bpy.data.objects.new('board' + n, me); bpy.context.collection.objects.link(o); o.data.materials.append(enamel(n)); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012; so.offset = 1
    o.location = loc; o.rotation_euler = (0, math.radians(roll), math.radians(yaw)); bpy.context.view_layer.update(); return o
def link_mesh():
    bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.0058, major_segments=20, minor_segments=8); o = bpy.context.object; o.scale = (1, 1.55, 1); bpy.ops.object.transform_apply(scale=True)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(steel); m = o.data; bpy.data.objects.remove(o); return m
LM = link_mesh()
def chain(p, q, sag=0):
    p, q = Vector(p), Vector(q); n = max(2, int((q - p).length * (1 + sag) / .054)); pts = [p.lerp(q, t / n) - Vector((0, 0, 4 * sag * (t / n) * (1 - t / n))) for t in range(n + 1)]
    for k in range(n):
        o = bpy.data.objects.new('l', LM); bpy.context.collection.objects.link(o); o.location = (pts[k] + pts[k + 1]) / 2
        o.rotation_euler = ((pts[k + 1] - pts[k]).to_track_quat('Y', 'Z') @ Matrix.Rotation(math.pi / 2 * (k % 2), 4, 'Y').to_quaternion()).to_euler()
f = lambda fr, d: (fr - .5) * 1.125 * d
if PORT: P4 = [('1', -.10, 8.0, 3, 0), ('2', .06, 7.0, -3, 0), ('3', -.04, 6.0, 3, 0), ('4', .06, 5.0, -4, -4)]
else: P4 = [('1', f(.095, 10.4), 10.4, 8, 0), ('2', f(.252, 7.7), 7.7, 7, 0), ('3', f(.468, 5.45), 5.45, 4, 0), ('4', f(.785, 3.85), 3.85, -6, -5)]
ZR = 7.0 if PORT else 4.1; corners = []
for n, x, d, yaw, roll in P4:
    o = board(n, (x, CAM.y + d, {'1': 4.876, '2': 3.354, '3': 2.04, '4': .93}[n] if PORT else 2.2), yaw, roll); mw = o.matrix_world; c = [mw @ Vector((s * (BW/2 - .06), 0, t * (BH/2 - .05))) for s in (-1, 1) for t in (1, -1)]; corners.append(c)
    if not PORT or n == '1': [chain(c[k], (c[k].x, c[k].y, ZR)) for k in (0, 2)]
for u, v in zip(corners, corners[1:]):
    if PORT: chain(u[1], v[0], .02); chain(u[3], v[2], .02)
    else: chain(u[3], v[1], .10)
if not PORT:
    p0, p1 = Vector((P4[0][1], CAM.y + 13, ZR + .1)), Vector((P4[3][1] + .7, CAM.y + 1.6, ZR + .1)); bpy.ops.mesh.primitive_cube_add(size=1, location=(p0 + p1) / 2); r = bpy.context.object; r.scale = (.12, (p1 - p0).length, .2); r.rotation_euler = (p1 - p0).to_track_quat('Y', 'Z').to_euler(); r.data.materials.append(gw); bv = r.modifiers.new('b', 'BEVEL'); bv.width = .012
load('overhead_crane', (-1, 4.2, 5.0), 0, 1.15, ground=False)
for x in (-6.9, -5.9): load('worn_metal_rack', (x, 2.4, 0), 30)
load('tool_cart', (-.4, 4.6, 0), 14); load('drill_press_01', (-.6, 4.6, .955), 16); load('hand_truck', (-4.6, 5.0, 0), 150); load('portable_welding_cart', (5.6, 3.4, 0), -30); load('metal_office_desk', (3.4, 4.6, 0), -14); load('industrial_storage_cart', (6.3, 5.2, 0), 25)
for x, y in ((-3.4, 1.5), (1.6, 1.5)): load('hanging_industrial_lamp', (x, y, 4.0), 0, 1.3)
area((-3.4, 6.2, 3.0), (-1.5, -5, .3), 4.2, 170, (1, .74, .46), 2.4); area((-4.5, -10.5, 5.5), (1.2, -5, 2.1), 1.6, 520, (1, .93, .82)); area((6, -3, 6), (-1, 2, 0), 4, 260, (.55, .85, .78)); area((-3, -5.5, 5.2), (-2.8, 0, 2.2), 1.3, 330, (1, .90, .74), None, 70)
for x, y in ((-3.4, 1.5), (1.6, 1.5)): area((x, y, 4.05), (x, y, 0), .4, 90, (1, .78, .5))
world('empty_warehouse_01', .10, 90)
if PORT: H = round(W * 844 / 390); setup(W, H, S, exposure=.2); camera(CAM, CAM + Vector((0, 5, 0)), lens=60, shift=(0, -.06)); sc.camera.data.sensor_fit = 'HORIZONTAL'
else: H = round(W * 900 / 1440); setup(W, H, S, exposure=.2); camera(CAM, CAM + Vector((0, 5, 0)), lens=32, shift=(0, .016))
render(os.path.join(out, 'b_port.png' if PORT else 'b_full.png'))
