"""One take: the hero wall, then right along the same wall to the "How it works" bay. The end picture is the How it works picture.
Args: outdir width samples what [phone]
what = frames:a-b[:step] | hero (layers for the still) | how (on,off,white) | poses (camera path for the page) | peek:t,t,t"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from signs import *
A = sys.argv[sys.argv.index('--') + 1:]; out, W, S, what = A[:4]; W, S = int(W), int(S); PHONE = len(A) > 4
N = 144; LINE = 1.62
PW, PH_ = (390, 844) if PHONE else (1440, 900)
# How it works bay: page pixels per metre, floor and limit lines, then the scale that puts its limit on this wall's edge
PPM, FLOOR, LIM = (110, 690, 290) if PHONE else (240, 800, 330)
K = LINE / ((FLOOR - LIM) / PPM); XH = 5.6 if PHONE else 9.4
hx = lambda p: XH + K * (p - PW / 2) / PPM
hz = lambda p: LINE - K * (p - LIM) / PPM
# ---- camera path. t, centre x, width in metres, where the edge sits (page px), distance, eye height
HW = K * PW / PPM
KEYS = ([(0, 0, 4.875, 668, 16, 1.45), (.40, 1.95, 2.7, 470, 10, 1.40), (.70, 3.55, 2.1, 370, 8, 1.1), (1, XH, HW, LIM, 16 * K, 1.45 * K)] if PHONE else
        [(0, .05, 8.8, 583.47, 16, 1.45), (.40, 3.35, 4.9, 470, 11, 1.42), (.70, 5.75, 4.5, 400, 11, 1.32), (1, XH, HW, LIM, 16 * K, 1.45 * K)])
def curve(t, c):
    """Monotone cubic through the keys, still at both ends."""
    n = len(KEYS); T = [k[0] for k in KEYS]; Y = [k[c] for k in KEYS]; d = [(Y[i+1] - Y[i]) / (T[i+1] - T[i]) for i in range(n - 1)]
    m = [0] + [0 if d[i-1] * d[i] <= 0 else 2 * d[i-1] * d[i] / (d[i-1] + d[i]) for i in range(1, n - 1)] + [0]
    i = max(j for j in range(n - 1) if T[j] <= t or j == 0); h = T[i+1] - T[i]; s = (t - T[i]) / h
    return Y[i]*(2*s**3 - 3*s**2 + 1) + h*m[i]*(s**3 - 2*s**2 + s) + Y[i+1]*(3*s**2 - 2*s**3) + h*m[i+1]*(s**3 - s**2)
def pose(t):
    x, w, py, D, eye = [curve(t, c) for c in range(1, 6)]; return dict(x=x, w=w, z=LINE + (py - PH_ / 2) * w / PW, D=D, eye=eye)
ramp = lambda a, b, t: (lambda s: s * s * (3 - 2 * s))(min(1, max(0, (t - a) / (b - a))))
# ---- the money line in metres: hero, over the limit, back under it, and into the chart of How it works as far as today
P0 = pose(0); ex = lambda p: P0['x'] + (p - PW / 2) * P0['w'] / PW; ez = lambda p: P0['z'] - (p - PH_ / 2) * P0['w'] / PW
USED = [3520000, 3582000, 3630000, 3666000]; X0, DX, YS = (20, 17.5, .0003) if PHONE else (60, 42, .00045)
CH = [(hx(X0 + i * DX), hz(LIM - (u - 4000000) * YS)) for i, u in enumerate(USED)]
if PHONE:
    a = [(-60, 730), (0, 727), (80, 721), (160, 714), (205, 701), (260, 690), (318, 668)]; b = [(318, 668), (338, 648), (390, 641)]
    mid = [(2.95, 1.965), (3.12, LINE)]; low = [(3.12, LINE), (3.25, 1.30), (3.75, 1.16), (4.25, 1.02), (4.6, .99)]
else:
    a = [(-80, 716), (0, 712), (150, 700), (330, 690), (470, 664), (640, 650), (800, 628), (960, 618), (1085, 600), (1160, 586)]; b = [(1160, 586), (1215, 532), (1440, 508)]
    mid = [(5.15, 2.10), (5.42, LINE)]; low = [(5.42, LINE), (5.66, 1.17), (6.2, 1.02), (6.62, .84)]
GOLD, RED = '#FF9A00', '#B8170A'
WH, WE = (7 / 80, 6.5 * K / PPM) if PHONE else (13 / 163.64, 12 * K / PPM)
G1 = [(ex(x), ez(y)) for x, y in a]; R = [(ex(x), ez(y)) for x, y in b] + mid; G2 = low + CH
def length(p): return sum(math.dist(p[i], p[i+1]) for i in range(len(p) - 1))
L1, L2, L3 = length(G1), length(R), length(G2); TIP = [(0, L1), (.10, L1 + .35), (.38, L1 + L2 * .72), (.55, L1 + L2 + .2), (.93, L1 + L2 + L3), (1, L1 + L2 + L3 + .1)]
def tip(t):
    for (p, u), (q, v) in zip(TIP, TIP[1:]):
        if t <= q: return u + (v - u) * (t - p) / (q - p)
    return TIP[-1][1]
if what == 'poses':
    fr = [pose(i / (N - 1)) for i in range(N)]
    json.dump(dict(n=N, size=[PW, PH_], line=LINE, k=K, xh=XH, end=dict(x=hx(X0), z=CH[0][1]), frames=[[round(f['x'], 4), round(f['w'], 4), round(f['z'], 4)] for f in fr]), open(os.path.join(out, f'take_{"phone" if PHONE else "wide"}.json'), 'w')); print('POSES', fr[0], fr[-1]); sys.exit()

sc = reset()
def wall_mat(col3=None, white=False, cut=False):
    """Hand-painted plaster. col3: one flat paint (the money line), otherwise cream above and green below."""
    m = bpy.data.materials.new('wall'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    dif = tex(nt, 'painted_plaster_wall', 'Diffuse', .42, 'sRGB'); nor = tex(nt, 'painted_plaster_wall', 'nor_gl', .42); rou = tex(nt, 'painted_plaster_wall', 'Rough', .42)
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(dif.outputs[0], bw.inputs[0])
    rng = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(bw.outputs[0], rng.inputs[0]); [setattr(rng.inputs[i], 'default_value', v) for i, v in ((1, .25), (2, .75), (3, .80), (4, 1.06))]
    g = nt.nodes.new('ShaderNodeNewGeometry'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], x.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 4; nt.links.new(g.outputs['Position'], n.inputs[0])
    z = math_node(nt, 'ADD', x.outputs[2], math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', n.outputs[0], .5), .012))
    below = math_node(nt, 'LESS_THAN', z, LINE); band = math_node(nt, 'MULTIPLY', math_node(nt, 'GREATER_THAN', z, LINE - .035), below)
    if white: col = (.86, .86, .86)
    elif col3: col = lin(col3); b.inputs['Emission Color'].default_value = (*lin(col3), 1); b.inputs['Emission Strength'].default_value = .30 if col3 == GOLD else .06  # fresh enamel holds its colour in the shade
    else: col = mix(nt, below, lin('#FBEFD3'), lin('#1B5B43')); col = mix(nt, band, col, lin('#0B2E22'))
    gr = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(rng.outputs[0], gr.inputs[i]) for i in range(3)]
    nt.links.new(mix(nt, 1.0, col, gr.outputs[0], 'MULTIPLY'), b.inputs['Base Color'])
    nt.links.new(math_node(nt, 'SUBTRACT', rou.outputs[0], math_node(nt, 'MULTIPLY', below, .28), True), b.inputs['Roughness'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .55; nt.links.new(nor.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if cut:
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'run'; v = nt.nodes.new('ShaderNodeValue'); v.name = 'tip'; nt.links.new(math_node(nt, 'LESS_THAN', at.outputs['Fac'], v.outputs[0]), b.inputs['Alpha'])
    return m
wall = plane('wall', 60, 16, (0, 0, 8), (math.pi/2, 0, 0)); wall.data.materials.append(wall_mat())
floor = plane('floor', 60, 10, (0, -5, 0)); fm = bpy.data.materials.new('floor'); fm.use_nodes = True; nt = fm.node_tree; b_ = nt.nodes['Principled BSDF']
d = tex(nt, 'concrete_floor_worn_001', 'Diffuse', .4, 'sRGB'); nt.links.new(mix(nt, .55, d.outputs[0], (.60, .56, .47), 'MIX'), b_.inputs['Base Color'])
nt.links.new(tex(nt, 'concrete_floor_worn_001', 'Rough', .4).outputs[0], b_.inputs['Roughness']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(nt, 'concrete_floor_worn_001', 'nor_gl', .4).outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b_.inputs['Normal']); floor.data.materials.append(fm)
def ribbon(pts, w, start, colour, lift):
    """A painted stroke on the wall: mitred polyline with the run length on every corner."""
    vs, fs, run = [], [], []; s = start
    for i, (x, z) in enumerate(pts):
        if i: s += math.dist(pts[i-1], pts[i])
        def nrm(p, q): l = math.dist(p, q); return (-(q[1] - p[1]) / l, (q[0] - p[0]) / l)
        n0 = nrm(pts[i-1], pts[i]) if i else nrm(pts[0], pts[1]); n1 = nrm(pts[i], pts[i+1]) if i < len(pts) - 1 else n0
        nx, nz = n0[0] + n1[0], n0[1] + n1[1]; l = math.hypot(nx, nz); nx, nz = nx / l, nz / l; c = nx * n0[0] + nz * n0[1]; h = w(x) / 2 / max(c, .5)
        for g in (1, -1): vs.append((x + nx * h * g, z + nz * h * g - 8, lift)); run.append(s)
    for i in range(len(pts) - 1): k = i * 2; fs.append((k, k + 1, k + 3, k + 2))
    me = bpy.data.meshes.new('stroke'); me.from_pydata(vs, [], fs); at = me.attributes.new('run', 'FLOAT', 'POINT')
    for i, v in enumerate(run): at.data[i].value = v
    o = bpy.data.objects.new('stroke', me); bpy.context.collection.objects.link(o); o.matrix_world = wall.matrix_world; o.data.materials.append(wall_mat(colour, cut=True)); o.visible_shadow = False; return o
x1, x2 = R[-1][0], CH[0][0]; wide = lambda x: WH + (WE - WH) * ramp(R[1][0], x2, x)
strokes = [ribbon(G1, wide, 0, GOLD, .0012), ribbon(R, wide, L1, RED, .0014), ribbon(G2, wide, L1 + L2, GOLD, .0012)]
# ---- hero stations
props = []
def P(*a, **k): e = load(*a, **k); props.append(e); return e
if PHONE:
    P('metal_office_desk', (-1.52, -.62, 0)); P('metal_stool_01', (-1.75, -1.30, 0), 20, .72); P('clipboard', (-1.32, -.70, .79), 14)
    P('worn_metal_rack', (.10, -.36, 0)); P('tool_cart', (1.36, -.52, 0)); P('drill_press_01', (1.14, -.50, .955), 0)
    SG, SC = [('1', -1.44, 4.33, -.5), ('2', .48, 4.33, .4), ('3', -.48, 2.77, .5), ('4', 1.44, 2.76, -1.4)], 1.21
else:
    P('metal_office_desk', (-3.12, -.62, 0)); P('metal_stool_01', (-3.35, -1.30, 0), 20, .72)
    P('binder_notebook', (-3.62, -.66, .79), -12, .8, keep=['binder_notebook_closed']); P('clipboard', (-2.92, -.70, .79), 14)
    P('office_notepads', (-2.45, -.62, .79), 6, 1, keep=['office_notepads_a4_stack'])
    P('worn_metal_rack', (-1.10, -.36, 0)); P('worn_metal_rack', (-.16, -.36, 0)); P('hand_truck', (.66, -.48, 0), 172)
    P('tool_cart', (1.72, -.52, 0)); P('drill_press_01', (1.50, -.50, .955), 0); P('portable_welding_cart', (2.75, -.5, 0), -18)
    P('power_box_01', (3.62, -.16, 1.62), 90, 1.7, ground=False)
    SG, SC = [('1', 1.22, 4.20, -.5), ('2', 2.80, 4.20, .4), ('3', 2.01, 2.85, .5), ('4', 3.59, 2.84, -1.6)], .987
hung = [board(n, (x, -.24 if n in '12' else -.27, z), 0, roll, SC) for n, x, z, roll in SG]; bpy.context.view_layer.update(); cs = [corners(o) for o in hung]
hang = [[o] for o in hung]  # each sign with the chain that moves with it
for hook, dn in ((1, 2), (3, 3)):
    for t in (0, 2): hang[dn] += chain(cs[1][hook], cs[dn][t], .02)
for dz in (-.12, .12): hang[1] += chain(hung[0].matrix_world @ Vector((BW/2 - .03, 0, dz)), hung[1].matrix_world @ Vector((.03 - BW/2, 0, dz)), .02)
if not PHONE:
    for up in (0, 1):
        for t in (0, 2): hang[up] += chain(cs[up][t], (cs[up][t].x, cs[up][t].y, 5.6))
# ---- the How it works bay, built at full size, then scaled on to this wall
bay = []; px = lambda x: (x - PW / 2) / PPM
def Q(*a, **k): e = load(*a, **k); bay.append(e); return e
OFF = 60  # built far away so the rays that find the shelves meet nothing else
RX, CX = (px(112), px(272)) if PHONE else (px(1015), px(1262)); RX += OFF; CX += OFF
Q('worn_metal_rack', (RX, -.36, 0), scale=.9); Q('tool_cart', (CX, -.52, 0), scale=.85); Q('drill_press_01', (CX - .1, -.50, .81), 0, .92)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); rack = meshes(bay[0]); z = 1.9; shelves = []
while z > 0:
    hit, loc, nor, _, ob, _ = sc.ray_cast(dg, Vector((RX + .05, -.36, z)), Vector((0, 0, -1)))
    if not hit or loc.z < .02: break
    if nor.z > .7 and ob in rack and (not shelves or shelves[-1] - loc.z > .15): shelves.append(loc.z)
    z = loc.z - .03
print('SHELVES', [round(v, 2) for v in shelves], flush=True)
tubes = []; D = .115
for si, h in enumerate(shelves[1:4]):
    for row, n in enumerate((4, 3, 2) if si else (4, 3)):
        for i in range(n):
            e = load('modular_industrial_pipes_01', (0, 0, 0), keep=['modular_industrial_pipes_01_pipe01'], ground=False); tubes.append(e); k = D / .21
            e.matrix_world = Matrix.Translation((RX + .012 * ((i * 7 + row * 3 + si) % 3 - 1), -.36 + (i - (n - 1) / 2) * D, h + D / 2 + row * D * .87)) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Diagonal((k, k, .80 / .86, 1)) @ e.matrix_world
if not PHONE: Q('hanging_industrial_lamp', (CX - .1, -.62, 2.12), 0, .9)
move = Matrix.Translation((XH, 0, 0)) @ Matrix.Scale(K, 4) @ Matrix.Translation((-OFF, 0, 0)); bpy.context.view_layer.update()
for e in bay + tubes: e.matrix_world = move @ e.matrix_world
# ---- light. The sun turns as the days pass, so the window slides along the wall; the fill and the lamp follow the camera.
sun = bpy.data.lights.new('sun', 'SUN'); sun.angle = math.radians(.9); sun.color = (1, .80, .56); so = bpy.data.objects.new('sun', sun); bpy.context.collection.objects.link(so)
SA, SB = Vector((.62, .72, -.36)).normalized(), Vector((.912, .72, -.36)).normalized()
gm = bpy.data.materials.new('blk'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .02, 1)
def slab(x, z, w, h):
    if w <= 0 or h <= 0: return
    o = plane('gobo', w, h, (x, -6, z), (math.pi/2, 0, 0)); o.data.materials.append(gm); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
def window(sd, L, R_, B, T, nx, nz, bw, bh):
    """The opening in the shutter that throws light on L..R, B..T of the wall for this sun."""
    t = 6 / sd.y; f = lambda x: x - sd.x * t; g = lambda z: z - sd.z * t
    for i in range(1, nx): slab(f(L + (R_ - L) * i / nx), g(3), bw, 12)
    for i in range(1, nz): slab(f((L + R_) / 2), g(B + (T - B) * i / nz), R_ - L, bh)
    slab(f((L + R_) / 2), g(T + 10), R_ - L, 20); slab(f((L + R_) / 2), g(B - 5.5), R_ - L, 11); return f(L), f(R_)
if PHONE: l1, r1 = window(SA, -1.0, 2.0, .2, 4.9, 4, 5, .07, .06); l2, r2 = window(SB, hx(40), hx(230), .1 * K, 1.9 * K, 2, 2, .06 * K, .05 * K)
else: l1, r1 = window(SA, -.15, 4.05, .3, 4.75, 4, 5, .07, .06); l2, r2 = window(SB, hx(895), hx(1205), .15 * K, 1.85 * K, 2, 2, .06 * K, .05 * K)
slab(l1 - 15, 5, 30, 40); slab((r1 + l2) / 2, 5, l2 - r1, 40); slab(r2 + 15, 5, 30, 40)
fill = [(area((-6, -6, 6), (0, 0, 1.4), 5, 1, (1, .93, .80)), 560, 0), (area((5, -7, 5), (1, 0, 1), 6, 1, (1, .92, .80)), 260, 0)]
c = lambda x, y, z: (XH + K * x, K * y, K * z)
E1, E2 = (640, 270)
fill += [(area(c(-6, -6, 6), c(0, 0, 1.4), 5 * K, 1, (1, .93, .80)), 0, E1 * K * K), (area(c(5, -7, 5), c(1, 0, 1), 6 * K, 1, (1, .92, .80)), 0, E2 * K * K)]
for o, _, _ in fill: o.visible_glossy = False
world('empty_warehouse_01', .30, 40)
sp = bpy.data.lights.new('lamp', 'SPOT'); LAMP = (330 if PHONE else 420) * K * K; sp.color = (1, .74, .42); sp.spot_size = math.radians(104); sp.spot_blend = .55; sp.shadow_soft_size = .07 * K
lo = bpy.data.objects.new('lamp', sp); bpy.context.collection.objects.link(lo); lo.location = c(CX - OFF - .1, -.62, 2.09); lo.rotation_euler = Vector((0, .1, -1)).to_track_quat('-Z', 'Y').to_euler()
gl = bpy.data.materials.new('glow'); gl.use_nodes = True; gb = gl.node_tree.nodes['Principled BSDF']; gb.inputs['Base Color'].default_value = (.5, .5, .46, 1); gb.inputs['Emission Color'].default_value = (1, .78, .45, 1)
if not PHONE:
    for o in meshes(bay[-1]):
        for s in o.material_slots:
            if s.material and 'glass' in s.material.name: s.material = gl
def light(t, lamp=None):
    k = ramp(.40, .92, t); sun.energy = 5.2 + (3.4 - 5.2) * k; so.rotation_euler = SA.lerp(SB, t).normalized().to_track_quat('-Z', 'Y').to_euler()
    for o, a_, b2 in fill: o.data.energy = a_ + (b2 - a_) * k; o.hide_render = o.data.energy < .5
    on = ramp(.74, .92, t) if lamp is None else lamp; sp.energy = LAMP * on; lo.hide_render = on == 0; gb.inputs['Emission Strength'].default_value = 9 * on
H = round(W * PH_ / PW); setup(W, H, S, exposure=.42); camera((0, -16, 1.45), (0, 0, 1.45)); cam = sc.camera; cam.data.sensor_fit = 'HORIZONTAL'; sc.cycles.seed = 7
sc.render.threads_mode = 'FIXED'; sc.render.threads = 6
def look(t):
    p = pose(t); cam.location = (p['x'], -p['D'], p['eye']); cam.data.lens = p['D'] * 36 / p['w']; cam.data.shift_y = (p['z'] - p['eye']) / p['w']
    for s in strokes: s.data.materials[0].node_tree.nodes['tip'].outputs[0].default_value = tip(t)
def vis(os_, v):
    for o in os_: o.visible_camera = v
name = 'p' if PHONE else 'a'; kind, _, arg = what.partition(':')
if kind in ('frames', 'peek'):
    if kind == 'frames': r, _, st = arg.partition(':'); lo_, hi_ = map(int, r.split('-')); todo = [(i, i / (N - 1)) for i in range(lo_, hi_ + 1, int(st or 1))]
    else: todo = [(round(float(t) * 1000), float(t)) for t in arg.split(',')]
    for i, t in todo:
        f = os.path.join(out, f'{name}{i:04d}.png')
        if kind == 'frames' and os.path.exists(f): continue
        look(t); light(t); render(f)
elif kind == 'hero':
    look(0); light(0); allp = [m for p in props for m in meshes(p)]; others = [m for e in bay + tubes for m in meshes(e)]
    for s in strokes: s.hide_render = True
    groups = {'bg': [wall, floor], 'fg': allp, **{f's{i + 1}': h for i, h in enumerate(hang)}}; every = [o for g in groups.values() for o in g] + others
    for g in (arg.split(',') if arg else groups):
        vis(every, False); vis(groups[g], True); clear = g != 'bg'; sc.render.film_transparent = clear; sc.render.image_settings.color_mode = 'RGBA' if clear else 'RGB'; render(os.path.join(out, f'{name}_{g}.png'))
elif kind == 'how':
    look(1)
    for s in strokes: s.hide_render = True
    for p in (arg or 'on,off,white').split(','):
        light(1, 1 if p == 'on' else 0)
        for e in tubes:
            for m in meshes(e): m.hide_render = p != 'on'
        if p == 'white': wall.data.materials[0] = wall_mat(white=True)
        render(os.path.join(out, f'{"hp" if PHONE else "h"}_{p}.png'))
