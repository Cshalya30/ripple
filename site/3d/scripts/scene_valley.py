"""The money's route as a place: a small industrial valley at 6:58 in the morning. Everything is our own geometry with CC0 Poly Haven surfaces; it is an illustration, not a real map.
1. blender -b --factory-startup -P scene_valley.py -- <folder>              builds the place, saves valley.blend
2. blender -b <folder>/valley.blend -P shoot_valley.py -- <out.png> <w> <h> <samples> [phone]"""
import bpy, sys, math, json, pathlib, numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]
ROOT = pathlib.Path(__file__).resolve().parents[1]; TEX = ROOT / 'polyhaven' / 'textures'; R = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
# ---------- places. x right, y away from the camera, one unit is about ten metres
FAC, BUY, STL, BNK, ORD = (-1.5, 5), (-15.5, 17), (13, 19), (9.5, -1.5), (-14, -1)
X0, Y0, SZ = -70.0, -45.0, 140.0
def noise(x, y, f, seed):
    g = np.random.default_rng(seed).random((257, 257)); u, v = (x * f + 1000) % 256, (y * f + 1000) % 256; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
fbm = lambda x, y, f, s, o=5: sum(noise(x, y, f * 2 ** k, s + k) / 2 ** k for k in range(o)) / 1.94
sm = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
def spline(P, n=26):
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * ((2 * P[i]) + (-P[i-1] + P[i+1]) * t + (2 * P[i-1] - 5 * P[i] + 4 * P[i+1] - P[i+2]) * t * t + (-P[i-1] + 3 * P[i] - 3 * P[i+1] + P[i+2]) * t ** 3))
    return np.array(o + [P[-2]])
ROADS = {'buyer': [BUY, (-12.5, 14.2), (-12, 10.5), (-8.5, 8.6), (-6.2, 6.0), (-4.2, 3.2)], 'steel': [STL, (11.3, 15), (7.4, 12.6), (6.6, 9), (4.6, 6.2), (2.2, 4.0)],
         'bank': [BNK, (8.6, .4), (6.2, 1.4), (4.3, 1.0), (2.0, 2.6)], 'order': [ORD, (-12, .9), (-9.4, .4), (-7.2, 1.8), (-4.4, 2.2)]}
SIDE = [([(-70, 12), (-40, 9), (-26, 12.5), (-15.5, 17), (-4, 22), (13, 19), (30, 23), (70, 20)], .34), ([(-4.4, 2.2), (-3.4, -4), (-6, -12), (-3, -24), (-5, -45)], .3), ([(9.5, -1.5), (16, -5), (26, -3), (40, 2), (70, 0)], .3), ([(2.2, 4), (-4.2, 3)], .5), ([(-4, 22), (-3, 32), (6, 42), (4, 60), (12, 95)], .26), ([(-14, -1), (-20, -6), (-33, -8), (-70, -14)], .26)]
RIB = [(spline(v), .4) for v in ROADS.values()] + [(spline(p), w) for p, w in SIDE]
RIV = spline([(-70, 40), (-46, 33), (-34, 27), (-28.5, 18), (-27, 8), (-31, -2), (-29, -14), (-33, -45)])
def near(x, y, P):
    d = np.full(x.shape, 1e9); q = P[::3]
    for a, b in zip(q[:-1], q[1:]):
        v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / max(v @ v, 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
    return d
YARD = [(*FAC, 5.6, 4.0), (*BUY, 3.7, 2.8), (*STL, 4.2, 3.0), (*BNK, 2.2, 1.9), (*ORD, 3.3, 2.5)]
def box(x, y, r=.6):
    d = np.full(x.shape, 1e9)
    for a, b, w, h in YARD: d = np.minimum(d, np.hypot(np.maximum(abs(x - a) - w + r, 0), np.maximum(abs(y - b) - h + r, 0)) - r)
    return d
def height(x, y, droad, driv, dyard):
    flat = np.minimum(sm(.3, 7, droad), sm(.2, 7, dyard)); hill = sm(24, 62, y) * (4 + 15 * fbm(x, y, .045, 20)) + sm(26, 60, abs(x + 2)) * (2 + 9 * fbm(x, y, .06, 40)) * sm(4, 16, driv)
    rid = (1 - abs(2 * fbm(x, y, .07, 60) - 1)) ** 2 * sm(34, 70, y) * 9
    return flat * (hill + rid + .9 * (fbm(x, y, .12, 80) - .5)) - 1.1 * (1 - sm(1.6, 3.4, driv + 1.2 * (fbm(x, y, .3, 90) - .5)))
def grid(n):
    a = (np.arange(n) + .5) / n * SZ; x, y = np.meshgrid(X0 + a, Y0 + a); dr = np.min([near(x, y, p) - w for p, w in RIB], 0); return x, y, dr, near(x, y, RIV), box(x, y)
# ---------- ground picture: fields, verges, yards, banks
N = 4096; c = grid(1024); up = lambda a: np.kron(a, np.ones((4, 4)))
from numpy import interp
def big(a):
    k = np.linspace(0, 1023, N); i = np.clip(k.astype(int), 0, 1022); f = k - i; b = a[i] * (1 - f)[:, None] + a[i + 1] * f[:, None]; return b[:, i] * (1 - f) + b[:, i + 1] * f
dr, dv, dy = big(c[2]), big(c[3]), big(c[4]); a = (np.arange(N) + .5) / N * SZ; x, y = np.meshgrid((X0 + a).astype(np.float32), (Y0 + a).astype(np.float32))
wx, wy = x + 1.6 * (fbm(x, y, .16, 5, 2) - .5), y + 1.6 * (fbm(x, y, .16, 9, 2) - .5); ca, sa = math.cos(.35), math.sin(.35); u, v = (wx * ca + wy * sa) / 4.6, (-wx * sa + wy * ca) / 3.1
v += .37 * np.floor(u); iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - iu, v - iv; edge = np.minimum(np.minimum(fu, 1 - fu) * 4.6, np.minimum(fv, 1 - fv) * 3.1); h = (iu * 73856093 ^ iv * 19349663) % 997
PAL = np.array([[.045, .115, .035], [.065, .15, .04], [.10, .19, .05], [.035, .085, .035], [.16, .20, .06], [.42, .27, .035], [.12, .085, .045], [.05, .13, .06], [.085, .16, .045]])
col = PAL[h % 9]; ang = np.where(h % 2, u * 4.6, v * 3.1); stripe = .86 + .2 * (np.sin(ang * (26 + h % 11)) > 0) * (h % 3 > 0); col = col * stripe[..., None] * (.75 + .5 * fbm(x, y, .9, 3, 4))[..., None]
def mix(m, k): 
    global col; col = col * (1 - m[..., None]) + np.array(k) * m[..., None]
wild = np.clip(sm(20, 30, y) + sm(20, 30, abs(x + 2)), 0, 1) * (fbm(x, y, .2, 33) > .44); mix(wild * .9, [.03, .062, .024]); mix(1 - sm(.05, .16, edge), [.05, .075, .028]); mix((1 - sm(.1, .5, dr)) * .8, [.13, .115, .06]); mix(1 - sm(3.0, 4.6, dv), [.04, .075, .028]); mix((1 - sm(2.2, 3.1, dv)) * .8, [.17, .145, .09])
mix(1 - sm(-.05, .12, dy), [.21, .20, .165])
img = bpy.data.images.new('ground', N, N, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; img.pixels.foreach_set(np.dstack([col, np.ones((N, N))]).astype(np.float32).ravel()); img.pack()
# ---------- materials
def tex(nt, path, scale, coord, data=False, boxed=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(path), check_existing=True); m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (scale,) * 3
    if data: t.image.colorspace_settings.name = 'Non-Color'
    if boxed: t.projection = 'BOX'; t.projection_blend = .2
    nt.links.new(coord, m.inputs[0]); nt.links.new(m.outputs[0], t.inputs[0]); return t
def mat(name, col=(.5, .5, .5), rough=.7, metal=0, t=None, scale=1, emit=0, amount=.8, bump=.4):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if t:
        g = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; d = tex(nt, next((TEX / t).glob('*diff*')), scale, g, boxed=True); bw = nt.nodes.new('ShaderNodeRGBToBW'); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .1; r.inputs[2].default_value = .6; r.inputs[3].default_value = 1 - amount * .7; r.inputs[4].default_value = 1 + amount * .3
        mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; mx.inputs[0].default_value = col; nt.links.new(d.outputs[0], bw.inputs[0]); nt.links.new(bw.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], mx.inputs['Scale']); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; nt.links.new(bw.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
M = dict(road=mat('road', (.17, .16, .14), .8, t='aerial_asphalt_01', scale=.35), wall=mat('wall', (.62, .55, .42), .85, t='concrete_floor_worn_001', scale=.5), wall2=mat('wall2', (.36, .37, .32), .85, t='concrete_floor_worn_001', scale=.5),
  green=mat('green', (.035, .15, .09), .5, .2, 'box_profile_metal_sheet', .8), grey=mat('grey', (.32, .33, .31), .45, .4, 'box_profile_metal_sheet', .8), rust=mat('rust', (.30, .13, .06), .7, .2, 'corrugated_iron', .8), cream=mat('cream', (.55, .48, .34), .55, .1, 'box_profile_metal_sheet', .8), dark=mat('dark', (.05, .055, .05), .5),
  win=mat('win', (1, .50, .13), emit=3.2), lamp=mat('lamp', (1, .62, .24), emit=60), steel=mat('steel', (.42, .43, .44), .3, .9), mari=mat('mari', (.75, .33, .02), .45), white=mat('white', (.7, .68, .6), .5))
g = bpy.data.materials.new('ground'); g.use_nodes = True; nt = g.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .15; uv = nt.nodes.new('ShaderNodeUVMap').outputs[0]; pos = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
gi = nt.nodes.new('ShaderNodeTexImage'); gi.image = img; nt.links.new(uv, gi.inputs[0]); d1, d2 = tex(nt, TEX / 'aerial_grass_rock' / 'aerial_grass_rock_diff_2k.jpg', .13, pos), tex(nt, TEX / 'leafy_grass' / 'leafy_grass_diff_2k.jpg', .9, pos)
def mul(a, b, f):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'OVERLAY'; m.inputs[0].default_value = f; nt.links.new(a, m.inputs[6]); nt.links.new(b, m.inputs[7]); return m.outputs[2]
nt.links.new(mul(mul(gi.outputs[0], d1.outputs[0], .55), d2.outputs[0], .35), b.inputs['Base Color']); bw = nt.nodes.new('ShaderNodeRGBToBW'); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .08; nt.links.new(d2.outputs[0], bw.inputs[0]); nt.links.new(bw.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
wt = bpy.data.materials.new('water'); wt.use_nodes = True; nt = wt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.006, .022, .02, 1); b.inputs['Roughness'].default_value = .09; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .06; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
# ---------- meshes
def mesh(name, V, F, m, smooth=False, link=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], [tuple(f) for f in F]); me.materials.append(M[m] if isinstance(m, str) else m); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); link and C.objects.link(o); return o
n = 1024; x, y, dr1, dv1, dy1 = c; z = height(x, y, dr1, dv1, dy1); Z = z.copy()
me = bpy.data.meshes.new('land'); co = np.dstack([x, y, z]).reshape(-1, 3).astype(np.float32); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([i, i + 1, i + n + 1, i + n], 1).astype(np.int32)
me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True)
L = me.uv_layers.new(name='UVMap'); L.data.foreach_set('uv', ((co[F.ravel(), :2] - [X0, Y0]) / SZ).astype(np.float32).ravel()); me.materials.append(g); me.shade_smooth(); C.objects.link(bpy.data.objects.new('land', me))
def at(px, py): 
    fx, fy = np.clip((np.asarray(px) - X0) / SZ * n - .5, 0, n - 1.01), np.clip((np.asarray(py) - Y0) / SZ * n - .5, 0, n - 1.01); i, j = fx.astype(int), fy.astype(int); a, b = fx - i, fy - j
    return (Z[j, i] * (1 - a) + Z[j, i + 1] * a) * (1 - b) + (Z[j + 1, i] * (1 - a) + Z[j + 1, i + 1] * a) * b
mesh('water', [(-70, -45, -.42), (-15, -45, -.42), (-15, 95, -.42), (-70, 95, -.42)], [(0, 1, 2, 3)], wt)
lamps = []
for k, (P, w) in enumerate(RIB):
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; nn = np.stack([-t[:, 1], t[:, 0]], 1); zz = at(P[:, 0], P[:, 1]) + .035; l, r = P + nn * w, P - nn * w
    V = [(*a, max(q, at(*a) + .02)) for a, q in zip(l, zz)] + [(*a, max(q, at(*a) + .02)) for a, q in zip(r, zz)]; m = len(P); mesh('road', V, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], 'road', True)
    if k < 6:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for q in np.arange(.8, s[-1], 1.7):
            j = np.searchsorted(s, q); p = P[min(j, m - 1)] + nn[min(j, m - 1)] * (w + .1); lamps.append((*p, at(*p) + .62))
def cube(x, y, z, sx, sy, sz, m, rot=0, name='b'):
    V = [(a * sx / 2, b * sy / 2, c * sz) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = mesh(name, V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m); o.location = (x, y, z); o.rotation_euler[2] = rot; return o
def cyl(x, y, z, r, h, m, k=20, r2=None):
    r2 = r if r2 is None else r2; a = np.linspace(0, 2 * math.pi, k, endpoint=False); V = [(r * math.cos(t), r * math.sin(t), 0) for t in a] + [(r2 * math.cos(t), r2 * math.sin(t), h) for t in a]
    o = mesh('c', V, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(range(k, 2 * k))], m); o.location = (x, y, z); return o
def windows(x, y, z, sx, sy, h, rot, keep=.7, zz=.45):
    ca, sa = math.cos(rot), math.sin(rot)
    for side in (0, 1, 2, 3):
        w, d = (sx, sy) if side % 2 == 0 else (sy, sx); a = rot + side * math.pi / 2; q = np.arange(-w / 2 + .22, w / 2 - .15, .3)
        for t in q:
            if R.random() > keep: continue
            lx, ly = t * math.cos(a) + (d / 2 + .004) * math.sin(a), t * math.sin(a) - (d / 2 + .004) * math.cos(a); cube(x + lx, y + ly, z + h * zz, .17, .01, h * .2, 'win', a)
def shed(x, y, sx, sy, h, roof, wall='wall', rot=0, keep=.6, sky=True):
    z = float(at(x, y)); cube(x, y, z, sx, sy, h, wall, rot); e, p = .07, sy * .17
    V = [(-sx/2-e, -sy/2-e, h), (sx/2+e, -sy/2-e, h), (sx/2+e, 0, h+p), (-sx/2-e, 0, h+p), (-sx/2-e, sy/2+e, h), (sx/2+e, sy/2+e, h)]; o = mesh('roof', V, [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)], roof); o.location = (x, y, z); o.rotation_euler[2] = rot
    if sky:
        for t in np.arange(-sx / 2 + .5, sx / 2 - .3, .75):
            for sg in (-1, 1): 
                yy = sg * sy * .25; s = mesh('sky', [(-.09, -sy*.13, -sg*p*.26*-1*-1), (.09, -sy*.13, -sg*p*.26*-1*-1), (.09, sy*.13, sg*p*.26*-1), (-.09, sy*.13, sg*p*.26*-1)], [(0, 1, 2, 3)], 'win' if R.random() < .35 else 'white'); ca, sa = math.cos(rot), math.sin(rot); s.location = (x + t*ca - yy*sa, y + t*sa + yy*ca, z + h + p*.5 + .02); s.rotation_euler[2] = rot
    windows(x, y, z, sx, sy, h, rot, keep)
def saw(x, y, sx, sy, h, bays, roof, rot=0):
    z = float(at(x, y)); cube(x, y, z, sx, sy, h, 'wall', rot); ca, sa = math.cos(rot), math.sin(rot); w = sx / bays
    for k in range(bays):
        l = -sx / 2 + k * w; V = [(l, -sy/2-.05, h), (l+w, -sy/2-.05, h), (l, -sy/2-.05, h+.62), (l, sy/2+.05, h), (l+w, sy/2+.05, h), (l, sy/2+.05, h+.62)]
        o = mesh('saw', V, [(1, 4, 5, 2), (0, 1, 2), (3, 5, 4)], roof); o.location = (x, y, z); o.rotation_euler[2] = rot; o = mesh('north', [V[0], V[3], V[5], V[2]], [(0, 1, 2, 3)], 'win'); o.location = (x, y, z); o.rotation_euler[2] = rot
        for t in np.linspace(-sy/2, sy/2, 9): b = cube(x + (l-.01)*ca - t*sa, y + (l-.01)*sa + t*ca, z + h, .02, .035, .62, 'dark', rot)
    windows(x, y, z, sx, sy, h, rot, .85, .35)
def truck(x, y, rot, c='white'):
    z = float(at(x, y)) + .05; cube(x, y, z + .05, .62, .25, .28, c, rot); cube(x + .42*math.cos(rot), y + .42*math.sin(rot), z + .03, .17, .23, .2, 'mari', rot); lamps_small.append((x + .52*math.cos(rot), y + .52*math.sin(rot), z + .08))
lamps_small = []
# the factory: the largest thing in the frame
fx, fy = FAC; saw(fx - .3, fy + .9, 7.2, 3.9, 1.15, 7, 'green'); shed(fx + 4.35, fy + 1.4, 1.7, 3.0, .9, 'grey', 'wall2'); shed(fx - 3.2, fy - 2.4, 2.2, 1.1, .62, 'rust'); cube(fx + .4, fy - 2.45, float(at(fx, fy)), 1.9, .9, .95, 'wall'); windows(fx + .4, fy - 2.45, float(at(fx, fy)), 1.9, .9, .95, 0, 1); cyl(fx - 4.6, fy + 2.6, float(at(fx - 4.6, fy + 2.6)), .24, 3.5, 'wall', r2=.16); cyl(fx - 4.6, fy + 2.6, float(at(fx-4.6, fy+2.6)) + 3.1, .185, .22, 'mari')
for k in range(3): cyl(fx + 4.3 + .7 * (k % 2), fy - .9 - .75 * k, 0 + float(at(fx + 4.4, fy - 1)), .3, .75, 'grey')
for k in range(5): truck(fx - 1.6 + .75 * k, fy - 3.35 + .05 * (k % 2), math.pi / 2, ('white', 'cream', 'green')[k % 3])
# the buyer, the steel yard, the bank, the customer
bx, by = BUY; shed(bx + .2, by + .7, 4.6, 2.4, 1.0, 'cream', rot=.12); shed(bx - 2.4, by - 1.3, 1.5, 1.5, .7, 'rust', 'wall2', .12); [truck(bx + .2 + .8 * k, by - 1.4, math.pi / 2 + .1) for k in range(3)]
sx, sy = STL; shed(sx + 1.2, sy + 1.2, 4.6, 2.1, 1.1, 'grey', 'wall2', -.08)
for k in range(4):
    for j in range(3):
        for q in range(5 - j): o = cyl(0, 0, 0, .085, 1.7, 'steel', 10); o.rotation_euler = (0, math.pi / 2, 0); o.location = (sx - 3.4 + k * 1.95, sy - 1.55 + q * .175 + j * .0875, float(at(sx, sy)) + .1 + j * .15)
for e in (-1, 1): [cube(sx - 3.4 + d, sy - 1.2 + e * 1.0, float(at(sx, sy)), .09, .09, 1.35, 'mari') for d in (0, 3.6)]; cube(sx - 1.6, sy - 1.2 + e * 1.0, float(at(sx, sy)) + 1.3, 6.4, .07, .1, 'mari')
cube(sx - .9, sy - 1.2, float(at(sx, sy)) + 1.4, .16, 2.15, .15, 'mari'); truck(sx + 3.2, sy - 1.7, 2.8, 'grey')
kx, ky = BNK; kz = float(at(kx, ky)); cube(kx, ky + .3, kz, 2.7, 1.7, .14, 'white'); cube(kx, ky + .45, kz + .14, 2.3, 1.2, 1.3, 'wall'); cube(kx, ky + .2, kz + 1.44, 2.6, 1.75, .16, 'white'); [cyl(kx - 1.0 + .4 * k, ky - .42, kz + .14, .075, 1.3, 'white', 14) for k in range(6)]; [cube(kx - .8 + .4 * k, ky - .16, kz + .3, .2, .012, .9, 'win') for k in range(5)]
o = mesh('ped', [(-1.3, 0, 0), (1.3, 0, 0), (0, 0, .42), (-1.3, 1.7, 0), (1.3, 1.7, 0), (0, 1.7, .42)], [(0, 1, 2), (1, 4, 5, 2), (0, 2, 5, 3), (3, 5, 4)], 'green'); o.location = (kx, ky - .67, kz + 1.6)
ox, oy = ORD; shed(ox - .3, oy + .6, 3.8, 1.9, .95, 'green', rot=-.1); shed(ox + 1.9, oy - 1.3, 1.6, 1.2, .7, 'grey', 'wall2', -.1); [truck(ox - 1.5 + .8 * k, oy - 1.2, 1.5, 'cream') for k in range(3)]
# the rest of the estate: plots along the roads
taken = [(a, b, max(w, h) + 1.2) for a, b, w, h in YARD]
for P, w in RIB[:9]:
    for j in range(4, len(P) - 4, 7):
        t = P[j + 1] - P[j - 1]; t /= np.linalg.norm(t)
        for sg in (-1, 1):
            if R.random() < .3: continue
            dx, dy_ = R.uniform(1.2, 2.6), R.uniform(1.0, 1.7); p = P[j] + np.array([-t[1], t[0]]) * sg * (dy_ / 2 + .8 + R.random() * .5)
            if abs(p[0]) > 34 or p[1] > 30 or near(np.array(p[0]), np.array(p[1]), RIV) < 4.4 or min(near(np.array(p[0]), np.array(p[1]), q) - e for q, e in RIB) < dy_ * .62 + .1 or any(math.hypot(p[0] - a, p[1] - b) < r + dx * .5 for a, b, r in taken): continue
            taken.append((*p, dx * .62)); shed(*p, dx, dy_, R.uniform(.5, .95), ['grey', 'cream', 'rust', 'green', 'grey'][R.integers(5)], ['wall', 'wall2'][R.integers(2)], math.atan2(t[1], t[0]), .45, R.random() < .5)
# lamps
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.045); ball = bpy.context.object; ball.data.materials.append(M['lamp']); bm = ball.data; bpy.data.objects.remove(ball)
for p in lamps: o = bpy.data.objects.new('l', bm); o.location = p; C.objects.link(o); cube(p[0], p[1], p[2] - .6, .02, .02, .6, 'dark')
for p in lamps_small: o = bpy.data.objects.new('l', bm); o.location = p; o.scale = (.5,) * 3; C.objects.link(o)
for p in lamps[::3]: q = bpy.data.lights.new('p', 'POINT'); q.energy = 9; q.color = (1, .55, .2); q.shadow_soft_size = .1; o = bpy.data.objects.new('p', q); o.location = (p[0], p[1], p[2] + .05); C.objects.link(o)
# trees: clumps of small leafy balls, eight shapes, thousands of copies
leaf = [mat(f'leaf{k}', q, .9) for k, q in enumerate([(.028, .07, .02), (.04, .095, .025), (.055, .10, .022), (.022, .055, .025)])]; TREES = []
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); s0 = bpy.context.object; v0 = np.array([q.co for q in s0.data.vertices]); f0 = [tuple(q.vertices) for q in s0.data.polygons]; bpy.data.objects.remove(s0)
for k in range(8):
    V, F = [], []
    for j in range(6 + k % 3):
        q = R.normal(0, .34, 3) * [1, 1, .55] + [0, 0, .75 + .1 * (k % 4)]; r = R.uniform(.26, .44); d = 1 + .62 * (np.random.default_rng(k * 9 + j).random(len(v0)) - .5); F += [tuple(i + len(V) for i in f) for f in f0]; V += list(v0 * d[:, None] * r * [1, 1, .9] + q)
    o = mesh('tree', V, F, leaf[k % 4], link=False); TREES.append(o.data)
K = 120000; tx, ty = R.uniform(-62, 62, K), R.uniform(-26, 90, K); D = np.min([near(tx, ty, p) - w for p, w in RIB], 0); dv2, dy2 = near(tx, ty, RIV), box(tx, ty); wx, wy = tx + 1.6 * (fbm(tx, ty, .16, 5, 2) - .5), ty + 1.6 * (fbm(tx, ty, .16, 9, 2) - .5); u, v = (wx * ca + wy * sa) / 4.6, (-wx * sa + wy * ca) / 3.1; ca, sa = math.cos(.35), math.sin(.35); u, v = (wx * ca + wy * sa) / 4.6, (-wx * sa + wy * ca) / 3.1; v += .37 * np.floor(u); fu, fv = u % 1, v % 1; ed = np.minimum(np.minimum(fu, 1 - fu) * 4.6, np.minimum(fv, 1 - fv) * 3.1)
wood = np.clip(sm(19, 30, ty) + sm(19, 30, abs(tx + 2)), 0, 1) * (fbm(tx, ty, .2, 33) > .43); bank = (dv2 > 3.0) & (dv2 < 5.4); pr = np.clip(wood * .75 + (ed < .08) * .6 + bank * .5 + (fbm(tx, ty, .5, 77) > .64) * .5, 0, 1); ok = (R.random(K) < pr) & (D > .45) & (dv2 > 2.9) & (dy2 > .25); T = np.array(taken)
ok &= np.min([np.hypot(tx - a, ty - b) - r for a, b, r in T[5:]], 0) > .1 if len(T) > 5 else True; idx = np.where(ok)[0]; tz = at(tx, ty)
for i in idx: o = bpy.data.objects.new('t', TREES[R.integers(8)]); s = R.uniform(.17, .40); o.location = (tx[i], ty[i], tz[i] - .05); o.scale = (s, s, s * R.uniform(.9, 1.35)); o.rotation_euler[2] = R.uniform(0, 6.3); C.objects.link(o)
print('trees', len(idx), 'buildings', len(taken))
np.savez(OUT + '/land.npz', Z=Z, **{'r_' + k: spline(v)[::3] for k, v in ROADS.items()})
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/valley.blend', compress=False)
