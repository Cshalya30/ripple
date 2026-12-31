"""The factory with its roof off: floor plan, machines, stock and people. Metres; the hall is 50.4 x 27.3, the size of the valley's factory at 7 m a unit.
blender -b --factory-startup -P hall.py -- <out.blend> [preview.png w h samples]"""
import bpy, sys, math, random, pathlib, glob, os
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'scripts')]
from kit3d import *; import kit3d, kit as PHK
A = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = bpy.data.collections.new('ROOFOFF'); S.collection.children.link(C); materials(); R = random.Random(5)
W, D, FAR, NEAR, T = 50.4, 27.3, 4.2, 1.0, .34; X, Y = W / 2, D / 2
def P_(name, fn, x, y, rot=0, z=0, s=1., **k):
    me = make(name, fn, **k) if fn else next(v for q, v in kit3d.LIB.items() if q[0] == name); return put(C, me, x, y, rot, z, s)
# ---------- free scanned parts (Poly Haven, CC0), each joined to one mesh
SC = {}
def ph(name, x, y, rot=0, z=0, s=1.):
    if name not in SC:
        e = PHK.load(name); ms = PHK.meshes(e); bpy.context.view_layer.update(); parts = []
        for o in ms:
            me = o.data.copy(); me.transform(o.matrix_world); q = bpy.data.objects.new('t', me); S.collection.objects.link(q); parts.append(q)
        for o in [e, *e.children_recursive]: bpy.data.objects.remove(o)
        bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in parts]; bpy.context.view_layer.objects.active = parts[0]
        if len(parts) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.data.name = 'S_' + name; SC[name] = o.data; bpy.data.objects.remove(o)
    return put(C, SC[name], x, y, rot, z, s)
# ---------- people
with bpy.data.libraries.load(str(HERE / 'people.blend')) as (src, dst): dst.meshes = [m for m in src.meshes if m.startswith('P_')]
PPL = {m.name[2:]: m for m in dst.meshes}
def man(who, x, y, rot, z=0, s=1.): return put(C, PPL[who], x, y, rot, z, s)
# ---------- floor, lines, walls
def floormat():
    m = bpy.data.materials.new('r_floor'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    def nz(s, d, r=.6): n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; nt.links.new(tc, n.inputs['Vector']); return n.outputs[0]
    def mr(v, a, c, d, e): n = nt.nodes.new('ShaderNodeMapRange'); n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = a, c, d, e; nt.links.new(v, n.inputs[0]); return n.outputs[0]
    def mx(f, a, c):
        n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; nt.links.new(f, n.inputs[0])
        for s, v in ((n.inputs[6], a), (n.inputs[7], c)):
            if isinstance(v, tuple): s.default_value = (*v, 1)
            else: nt.links.new(v, s)
        return n.outputs[2]
    big, mid, fine = nz(.16, 5), nz(1.1, 7, .7), nz(11, 6, .7); base = mx(mr(big, .35, .65, 0, 1), (.235, .235, .226), (.30, .297, .284)); base = mx(mr(mid, .56, .74, 0, .45), base, (.165, .16, .15)); base = mx(mr(fine, .62, .8, 0, .30), base, (.16, .155, .145))
    br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0; br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = .012; br.inputs['Brick Width'].default_value = 5.04; br.inputs['Row Height'].default_value = 4.55; nt.links.new(tc, br.inputs['Vector']); base = mx(mr(br.outputs['Fac'], 0, 1, 0, .55), base, (.12, .12, .115))
    nt.links.new(base, b.inputs['Base Color']); nt.links.new(mr(mid, .3, .75, .30, .55), b.inputs['Roughness']); return m
M['floor'] = floormat()
k = Kit(); k.box(0, 0, -.42, W + .9, D + .9, .30, 'lgrey', .03); k.box(0, 0, -.12, W, D, .12, 'floor', 0); o = put(C, k.data('R_floor'), 0, 0)
k = Kit(); LN = [0]
def line(x0, y0, x1, y1, w=.10, m='tape', z=.004): LN[0] += 1; z = .0040 + (LN[0] % 40) * .00006; k.box((x0 + x1) / 2, (y0 + y1) / 2, 0, abs(x1 - x0) + (w if x1 != x0 or y1 == y0 else w), abs(y1 - y0) + w, z, m, 0)
def cell(x0, y0, x1, y1, w=.10): line(x0, y0, x1, y0, w); line(x0, y1, x1, y1, w); line(x0, y0, x0, y1, w); line(x1, y0, x1, y1, w)
M['walk'] = surf('r_walk', (.105, .185, .145), .5, dirt=.30, scale=1.2)
k.box(0, 0, 0, W - .1, 2.3, .003, 'walk', 0); [line(-X + .1, s * 1.2, X - .1, s * 1.2, .12) for s in (-1, 1)]
for cx in (-11.4, 10.2): k.box(cx, 0, 0, 1.9, D - .2, .0035, 'walk', 0); [line(cx + s * 1.0, a * 1.2, cx + s * 1.0, a * (Y - .1), .12) for s in (-1, 1) for a in (-1, 1)]
for cx in (-11.4, 10.2): [k.box(cx - .75 + i * .50, 0, 0, .26, 2.0, .005, 'white', 0) for i in range(4)]
# walls: near ones cut low so you can see in, far ones full
def wall(x0, y0, x1, y1, h, gaps=(), win=()):
    L = math.hypot(x1 - x0, y1 - y0); hz = abs(x1 - x0) > abs(y1 - y0); cur = 0; cuts = sorted(gaps) + [(L, L)]
    for a, b in cuts:
        if a > cur + .01:
            c = (cur + a) / 2; px, py = (x0 + c, y0) if hz else (x0, y0 + c); sx, sy = (a - cur, T) if hz else (T, a - cur)
            if not win: k.box(px, py, -.1, sx, sy, h + .1, 'wall', .01)
            else: k.box(px, py, -.1, sx, sy, 1.7, 'wall', 0); k.box(px, py, 2.9, sx, sy, h - 2.9, 'wall', 0)
            k.box(px, py, h + (0 if hz else .004), sx + (.02 if hz else .04), sy + (.04 if hz else .02), .05, 'cap', .008)
            [k.box(px, py, .0, sx + .012, sy + .012, .34, 'green', 0) for _ in (0,)]
        cur = b
    if win:   # piers and glazed strips between them
        n = int(L / 2.8); s = L / n
        for i in range(n + 1): px, py = (x0 + i * s, y0) if hz else (x0, y0 + i * s); k.box(px, py, 1.6, .62 if hz else T, T if hz else .62, 1.3, 'wall', 0)
        for i in range(n):
            px, py = (x0 + (i + .5) * s, y0) if hz else (x0, y0 + (i + .5) * s); ln = s - .62; k.box(px, py, 1.6, ln if hz else .02, .02 if hz else ln, 1.3, 'glass', 0)
            for t in (-1 / 6, 1 / 6): k.box(px + (t * ln if hz else 0), py + (0 if hz else t * ln), 1.6, .05, .06, 1.3, 'dark', 0)
            for z in (1.6, 2.22, 2.86): k.box(px, py, z, ln if hz else .06, .06 if hz else ln, .05, 'dark', 0)
wall(-X, Y, X, Y, FAR, win=1); wall(X, -Y, X, Y, FAR, gaps=[(D / 2 - 2.0, D / 2 + 2.0)]); wall(-X, -Y, X, -Y, NEAR, gaps=[(41.0, 45.6)]); wall(-X, -Y, -X, Y, NEAR, gaps=[(D / 2 - 2.1, D / 2 + 2.1)])
for i in range(14): k.box(X + .05, -1.9 + i * .29, FAR - .9 + .0, .10, .27, .82, 'lgrey', .02)
k.box(X, 0, FAR - .95, .5, 4.2, .95, 'lgrey', .03); [k.box(X - .1, s * 2.046, 0, .16, .16, FAR - .9, 'yellow', .01) for s in (-1, 1)]; [k.box(-X, s * 2.172, 0, .5, .16, NEAR + .5, 'yellow', .01) for s in (-1, 1)]; [k.box(a, -Y, 0, .16, .5, NEAR + .5, 'yellow', .01) for a in (-X + 40.928, -X + 45.672)]
# columns, wall services
for i in range(1, 7):
    x = -X + i * W / 7
    for y in (-1.75, 1.75): k.box(x, y, 0, .24, .06, FAR, 'lgrey', .004); k.box(x, y, 0, .05, .24, FAR, 'lgrey', .004); [k.box(x, y + s * .12, 0, .24, .025, FAR, 'lgrey', .004) for s in (-1, 1)]; [k.box(x, y, .02 + j * .26, .30, .34, .13, ('yellow', 'black')[j % 2], .01) for j in range(4)]; k.box(x, y, FAR, .28, .30, .03, 'cap', 0)
k.rod((-X + .5, Y - .32, 3.35), (X - .4, Y - .32, 3.35), .055, 'pblue', 10); k.rod((X - .32, 2.4, 3.35), (X - .32, Y - .4, 3.35), .055, 'pblue', 10); k.box(0, Y - .36, 3.62, W - 1, .32, .07, 'alu', .005)
for i in range(12): x = -X + 2 + i * 4.2; k.rod((x, Y - .32, 3.35), (x, Y - .32, 1.45), .025, 'pblue', 8); k.box(x, Y - .3, 1.25, .16, .12, .22, 'lgrey', .01)
for i, (x, w_) in enumerate(((-19.4, 1.1), (-6.2, .9), (2.2, 1.3))): k.box(x, Y - .42, 0, w_, .42, 1.95, 'lgrey', .02); [k.box(x - w_ / 2 + .25 + j * .4, Y - .64, .3, .02, .02, 1.3, 'dark', 0) for j in range(int(w_ / .4))]
put(C, k.data('R_shell'), 0, 0)
# ================= 1 steel store, front left
P_('rackA', cantilever, -18.2, -12.0, L=12.4, bays=5, full=(1, 1, 0, 0, 1)); P_('rackB', cantilever, -19.6, -8.6, L=8.0, bays=3, full=(1, 1, 1), seed=8)
k = Kit(); cell(-24.6, -13.2, -12.7, -11.0); cell(-24.4, -9.7, -14.9, -7.6); cell(-24.6, -7.0, -12.8, -1.7); cell(-9.9, -13.2, 9.0, -8.0); cell(-9.9, -6.9, 9.0, -1.8); cell(11.6, -13.2, 17.6, -8.6); cell(11.6, -7.6, 24.6, -1.8); cell(-24.6, 1.8, -12.8, 7.2); cell(-24.6, 8.2, -12.8, 13.0); cell(-9.9, 1.8, 9.0, 8.6); cell(11.6, 1.8, 24.6, 5.4)
put(C, k.data('R_lines'), 0, 0)
P_('saw', saw, -20.2, -5.6); P_('saw', saw, -20.2, -3.2); man('lean1', -20.0, -6.75, 180); man('work2', -19.6, -4.35, 180); [P_('sheets', sheets, -14.4 - .0 * i, -3.0 - i * 1.55, 0, seed=i, n=(24, 13, 30)[i]) for i in range(2)]
P_('jib', jib, -23.9, -7.2, 18); P_('jack', jack, -13.6, -6.9, 200); man('push1', -12.65, -6.55, -70)
# ================= 2 machine shop, front middle
for i, x in enumerate((-7.3, -2.55, 2.2, 6.95)):
    st = 'wait' if i == 2 else 'run'; P_('cnc', cnc_lathe, x, -10.2, state=st)
    P_('trolley', trolley, x - 1.9, -12.35, 90 * (i % 2), col=('lgrey', 'pblue', 'mgreen')[int(R.random() * 3)], seed=int(R.random() * 5)); P_('crate', crate, x + .6, -12.6, 8, seed=i); P_('crate', crate, x + .6, -12.6, 0, .24, col='yellow', seed=i + 4); P_('chest', chest, x + 1.75, -12.55, 180) if i % 2 else P_('cage', cage, x + 1.95, -12.4, 90, seed=i)
    P_('mat', lambda k: k.box(0, 0, 0, 1.9, .75, .018, 'mat_', .004), x + .3, -11.75)
man('panel1', -6.15, -11.72, 172); man('work1', -2.9, -11.68, 180); man('panel2', 8.1, -11.74, 170); man('talk1', 2.2, -12.35, 120); man('read1', 3.25, -12.2, -75)
for i, x in enumerate((-8.2, -4.4, -.6)): P_('vmc', vmc, x, -4.0, state='run')
man('panel1', -7.2, -5.55, 175); man('work2', -4.7, -5.62, 180); man('panel2', .42, -5.55, 176)
for i, x in enumerate((3.6, 7.2)): P_('lathe', lathe, x, -3.9); man(('work1', 'work2')[i], x + .05, -4.95, 180); P_('mat', None, x, -4.95)
[P_('crate', crate, x, -6.35, R.uniform(-8, 8), z, col=c, seed=q) for x, z, c, q in ((-9.2, 0, 'pblue', 1), (-9.2, .24, 'pblue', 2), (-6.0, 0, 'yellow', 3), (-2.5, 0, 'pblue', 5), (-2.5, .24, 'green', 6), (-1.85, 0, 'pblue', 7), (2.0, 0, 'pblue', 8), (2.0, .24, 'pblue', 9), (5.4, 0, 'yellow', 2), (5.4, .24, 'pblue', 3))]
P_('trolley', trolley, 5.5, -2.5, 0, col=('lgrey', 'pblue', 'mgreen')[int(R.random() * 3)], seed=int(R.random() * 5)); P_('trolley', trolley, 1.7, -2.6, 0, seed=7); P_('chest', chest, 8.6, -6.3, 0); ph('drill_press_01', 1.75, -4.1, 0)
# ================= 3 dispatch, front right
P_('rackC', rack, 24.2 - .1, -7.6 - 2.0, 90, L=6.6, bays=2, lv=3, seed=4, gap=((0, 2, -1), (1, 1, 1)))
k = Kit()
for i in range(4):
    for j in range(2): x0, y0 = 12.1 + i * 2.35, -7.2 + j * 2.6; cell(x0, y0, x0 + 1.9, y0 + 2.0, .07)
put(C, k.data('R_bays'), 0, 0)
def load_(k, n=6, seed=0):
    pallet(k); r = random.Random(seed)
    for i in range(n):
        a, b, c = i % 2, (i // 2) % 3, i // 6; q = Kit(); unit(q, seed); T_ = Matrix.Translation((-.30 + a * .56, -.34 + b * .34, .12 + c * .36)); mp = [k.mi(m) for m in q.m]; vm = {v: k.b.verts.new(T_ @ v.co) for v in q.b.verts}
        for f in q.b.faces: g = k.b.faces.new([vm[v] for v in f.verts]); g.material_index = mp[f.material_index]; g.smooth = f.smooth
        q.b.free()
for i, j, n in ((0, 1, 12), (1, 1, 12), (2, 1, 12), (3, 1, 12), (0, 0, 12), (1, 0, 12), (2, 0, 0), (3, 0, 12)): P_('load', load_, 13.05 + i * 2.35, -6.2 + j * 2.6, R.uniform(-3, 3), n=n, seed=1)
man('read2', 17.0, -4.95 - 2.6, 150); man('walk1', 20.6, -8.6, -60); P_('fork', forklift, 19.6, -11.2, 118); man('sit1', 19.72, -11.45, 118 + 90, .30, .95); P_('load', None, 0, 0) if 0 else None
P_('stack', stack, 13.0, -12.2, 4, seed=0); P_('stack', stack, 14.6, -12.2, -3, seed=1); P_('stack', stack, 16.3, -12.2, 0, seed=2); P_('cage', cage, 13.0, -10.2, 0, seed=2); P_('cage', cage, 14.6, -10.2, 0, seed=5); P_('jack', jack, 16.6, -9.9, 80); ph('hand_truck', 11.95, -9.2, 90)
# ================= 4 press shop, back left
for i, x in enumerate((-22.9, -20.2, -17.5, -14.8)): P_('press', press, x, 10.9, col=('teal', 'teal', 'mgreen', 'teal')[i]); P_('cage', cage, x + 1.35 if i < 3 else x + 1.3, 9.1, 0, seed=i * 3 + 1)
man('work1', -22.9, 9.45, 180); man('work2', -20.2, 9.45, 180); man('work1', -14.8, 9.45, 180)
P_('brake', brake, -22.2, 5.4); man('lean1', -22.4, 4.15, 180); P_('laser', laser, -15.9, 4.9); man('stand1', -14.1, 2.95, 175); P_('sheets', sheets, -18.6, 2.75, 90, seed=5, n=16, w=1.6, d=1.0)
# ================= 5 welding along the back wall, assembly in the middle
for i, x in enumerate((-7.9, -4.3, -.7)): P_('booth', booth, x, 11.6, seed=i); man(('lean1', 'work2', 'lean1')[i], x + .1, 10.75, 180); ph('portable_welding_cart', x + 1.15, 10.5, 30) if i != 1 else None
P_('finishing', finishing, 5.6, 11.4)
P_('conveyor', conveyor, -.4, 5.1, L=16.)
for i in range(6): P_('unit', unit, -7.6 + i * 2.9 + R.uniform(-.2, .2), 5.1, R.uniform(-6, 6), .745, 1.25, seed=0)
for i in range(6):
    x = -8.2 + i * 3.0; P_('bench', bench, x, 7.4, 0, seed=i); P_('bench', bench, x + .4, 2.75, 180, seed=i + 7)
    if i != 4: man(('work1', 'work3', 'work2', 'work1', '', 'work3')[i], x - .1, 6.55, 180)
    if i not in (1, 3): man(('work2', '', 'work1', '', 'work3', 'work2')[i], x + .4, 3.60, 0)
    ph('metal_stool_02', x + .8, 6.45, 40)
P_('cage', cage, 8.4, 5.1, 90, seed=6)
# ================= 6 glass rooms, back right: inspection, office
k = Kit()
def part(x0, y0, x1, y1, door=None, h=2.5):
    L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / 1.2)); hz = abs(x1 - x0) > abs(y1 - y0)
    for i in range(n + 1): t = i / n; k.box(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0, .07, .07, h, 'alu', .006)
    for i in range(n):
        if i == door: continue
        t = (i + .5) / n; px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; ln = L / n - .07; k.box(px, py, .0, ln if hz else .045, .045 if hz else ln, .85, 'white', .004); k.box(px, py, .87, ln if hz else .014, .014 if hz else ln, h - .95, 'glass', 0)
    for z in (.85, h - .06): k.box((x0 + x1) / 2, (y0 + y1) / 2, z, L if hz else .075, .075 if hz else L, .06, 'alu', .004)
part(11.6, 6.4, 25.0, 6.4, 2); part(11.6, 6.4, 11.6, 13.4); part(17.6, 6.4, 17.6, 13.4, 1); k.box(14.6, 9.9, 0, 5.9, 6.9, .006, 'lgrey', 0); k.box(21.3, 9.9, 0, 7.2, 6.9, .006, 'ply', 0); put(C, k.data('R_rooms'), 0, 0)
def cmm(k):
    k.box(0, 0, 0, 1.5, 2.0, .62, 'lgrey', .03); k.box(0, 0, .62, 1.7, 2.2, .20, 'dark', .02); [k.box(x, -.2, .82, .20, .42, 1.15, 'white', .03) for x in (-.72, .72)]; k.box(0, -.2, 1.9, 1.9, .46, .34, 'white', .04); k.box(.15, -.50, 1.55, .26, .2, 1.15, 'white', .03); k.rod((.15, -.5, 1.58), (.15, -.5, 1.18), .03, 'steel'); k.box(-.1, .1, .82, .5, .4, .22, 'steel', .02)
P_('cmm', cmm, 14.2, 10.6); man('read1', 14.4, 8.75, 180); P_('bench', bench, 16.9, 10.6, -90, seed=3, board=False); ph('industrial_microscope', 16.95, 10.9, 90, .92); P_('bench', bench, 12.1, 9.4, 90, seed=4, board=False); man('work3', 16.1, 10.3, 90); P_('cupboard', cupboard, 13.4, 13.05, 0); P_('desk', desk, 15.9, 12.8, 0, seed=1)
for i, (x, y) in enumerate(((19.4, 11.6), (22.6, 11.6), (22.6, 8.9))): P_('desk', desk, x, y, 0, seed=i); P_('chair', chair, x - .05, y - .85, 180); man(('sit1', 'sit2', 'sit1')[i], x - .05, y - .95, 180, .0) if i < 2 else None
man('stand1', 20.7, 8.2, 60) if 0 else man('talk1', 20.7, 9.6, 200); P_('cupboard', cupboard, 24.55, 12.3, -90); P_('cupboard', cupboard, 24.55, 10.9, -90)
# stores between the rooms and the aisle
[P_('shelf', shelf, 12.9 + i * 2.1, y, r, seed=i + q) for i in range(2) for y, r, q in ((5.0, 0, 0), (2.5, 180, 3))]; man('work1', 13.6, 3.85, 20)
P_('rackD', rack, 20.9, 4.6, 0, L=6.6, bays=2, lv=3, seed=9); P_('compressor', compressor, 17.9, 3.0); ph('old_military_compressor', 0, 0) if 0 else None
# ---------- clutter
for x, y, r in ((-12.75, -8.7, 0), (-12.75, -9.4, 20), (9.4, 9.0, 0), (-10.1, 9.6, 0), (24.5, 2.3, 0), (24.5, -2.4, 0)): P_('drum', drum, x, y, r, col=('blue', 'lgrey', 'green')[int(R.random() * 3)])
for x, y in ((9.35, -2.2), (-12.6, 2.2), (-10.2, 13.0)): P_('bin', bin_, x, y, R.uniform(-20, 20))
for x, y, r in ((-18.0, 1.55, 0), (3.6, -1.55, 180), (18.0, 1.55, 0)): ph('korean_fire_extinguisher_01', x + .3, y, r)
ph('plastic_broom', -12.5, 12.6, 40); ph('ladder_sectioned_01', -12.2, 13.1, 0); ph('propane_tank', -10.2, 12.4)
P_('cage', cage, -24.2, .0 + 2.4, 90, seed=9) if 0 else None
[P_('stack', stack, x, y, r, seed=q) for x, y, r, q in ((24.0, -4.0, 90, 3), (22.4, -3.2, 0, 4), (22.4, -5.0, 2, 7))]; P_('cage', cage, 24.1, -2.6, 90, seed=3) if 0 else None; P_('trolley', trolley, 9.4, 3.2, 90, col='pblue', seed=3); P_('drum', drum, -24.4, -1.9, 0, col='lgrey'); P_('drum', drum, -23.7, -1.9, 0, col='blue'); P_('trolley', trolley, -13.3, 12.2, 0, col='mgreen', seed=2); P_('chest', chest, -10.0, 8.9, 0, col='pblue'); [P_('crate', crate, -21.6 + i * .7, 2.35, 0, z, col=c, seed=i) for i, z, c in ((0, 0, 'pblue'), (0, .24, 'pblue'), (1, 0, 'yellow'), (2, 0, 'pblue'), (2, .24, 'green'))]
# people in the aisle
man('walk2', -7.0, -.35, 90); man('walk1', 5.4, .45, -90); man('push1', 13.6, -.3, 90); P_('cage', cage, 14.72, -.3, 90, seed=8); man('read2', -14.6, .35, 60); man('talk1', -13.7, .6, -100)
P_('jack', jack, -2.2, .2, 0); P_('load', load_, -1.55, .2, 90, .10, n=12, seed=1); man('push1', -3.35, .2, 90)
# outside, close to the camera
P_('roofthings', office_top, 4.9, -23.45, 0, 5.94); P_('fork', forklift, -3.2, -18.6, 205, -.50); man('sit1', -3.2, -18.85, 295, -.20, .95)
print('objects', len(C.objects), 'polys', sum(len(o.data.polygons) for o in C.objects), 'own meshes', len(kit3d.LIB), flush=True)
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=A[0], compress=True)
if len(A) > 1:   # a quick look on its own, in the valley's light
    d = V((.82, -.14, -.62)).normalized(); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .90, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
    q = bpy.data.lights.new('sun', 'SUN'); q.energy = 5.5; q.angle = .03; q.color = (1, .90, .77); o = bpy.data.objects.new('sun', q); S.collection.objects.link(o); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -.45)); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.25, .21, .15, 1); bpy.context.object.data.materials.append(g)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co
    VW = {'all': ((-38, -56, 62), (1.0, -.8, 0), 42), 'left': ((-32, -30, 22), (-15, -3, 0), 42), 'mid': ((-12, -32, 21), (0, -6, 0), 42), 'right': ((4, -30, 21), (18, -4, 0), 42), 'back': ((-10, -12, 20), (0, 8, 0), 40), 'rooms': ((6, -10, 19), (18, 8, 0), 42)}
    S.render.engine = 'CYCLES'; S.cycles.samples = int(A[4]); S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 24; S.render.threads_mode = 'FIXED'; S.render.threads = 6; S.render.resolution_x, S.render.resolution_y = int(A[2]), int(A[3]); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.use_persistent_data = True
    import ctypes; k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p; k32.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_ulong); k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)
    for v in (A[5].split(',') if len(A) > 5 else ['all']): loc, aim, cam.lens = VW[v]; co.location = loc; co.rotation_euler = (V(aim) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = A[1].replace('.png', f'_{v}.png'); bpy.ops.render.render(write_still=True)
