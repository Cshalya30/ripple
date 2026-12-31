import time; T0 = time.time()
"""The money's route as a place: a small industrial valley at 6:58 in the morning. Everything is our own geometry with CC0 Poly Haven surfaces; it is an illustration, not a real map.
1. blender -b --factory-startup -P scene_valley2.py -- <folder>              builds the place, saves valley.blend
2. blender -b <folder>/valley.blend -P shoot_valley2.py -- <out.png> <w> <h> <samples> [phone]"""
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
# the new side: highway line, then where its other new things stand
HW = spline([(38, -34), (25, -14), (17.6, -3.2), (13.6, 4.2), (10.4, 9.8), (6.1, 15.6), (3.6, 22), (4.8, 30), (10.5, 39), (12.5, 52), (18, 70), (24, 95)], 14); HWC = HW + 1.0 * 1.3 * np.c_[np.gradient(HW[:, 1]), -np.gradient(HW[:, 0])] / np.hypot(np.gradient(HW[:, 0]), np.gradient(HW[:, 1]))[:, None]
SIGNS, TRAIN, SOL = (26., 50., 66.), 50., (12.0, 4.5, 22.5, 15.2); SOL2 = (5.2, -11.8, 15.2, -4.6); WIND = [(4.6, 38), (7.0, 49), (15.6, 35.5), (18.6, 43), (22.5, 40.5), (27.5, 37.5), (32.5, 42), (37.5, 38)]; PYL = [(30, -12), (24.5, -1), (21.5, 9.5), (19.8, 20), (20.5, 31), (24, 44), (30, 58)]
OFF = [(10.8, 26.6, 1.9, 1.5, 9, .15), (13.6, 28.0, 1.7, 1.7, 6, .15), (16.4, 26.6, 2.2, 1.5, 7, .1), (-1.7, 27.4, 1.6, 1.4, 8, .12), (.7, 29.6, 1.9, 1.5, 11, .12), (.95, 25.9, 1.7, 1.3, 7, .12, 4)]; CRANE = (-.4, 25.6); LOG = [(25.5, 12, 6, 3.4, .1), (28, 5.5, 6, 3.4, .1)]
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
    a = (np.arange(n) + .5) / n * SZ; x, y = np.meshgrid(X0 + a, Y0 + a); dr = np.minimum(np.min([near(x, y, p) - w for p, w in RIB], 0), near(x, y, HWC) - 3.3); return x, y, dr, near(x, y, RIV), box(x, y)
# ---------- ground picture, painted in two sizes: the whole land, and a sharp one for what the camera sees up close
from concurrent.futures import ThreadPoolExecutor
CA, SA = math.cos(.35), math.sin(.35); FU, FV = 3.5, 2.3
def field(x, y):
    wx, wy = x + 1.5 * (fbm(x, y, .16, 5, 2) - .5) + .10 * (fbm(x, y, 1.6, 6, 2) - .5), y + 1.5 * (fbm(x, y, .16, 9, 2) - .5) + .10 * (fbm(x, y, 1.6, 8, 2) - .5); u, v = (wx * CA + wy * SA) / FU, (-wx * SA + wy * CA) / FV
    v = v + .37 * np.floor(u); iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - iu, v - iv; h = (iu * 73856093 ^ iv * 19349663) % 997
    cut = (h % 3 == 0) & (h % 2 == 0); s = fu > .5; fu2 = np.where(cut, (fu * 2) % 1, fu); wu = np.where(cut, FU / 2, FU); h = np.where(cut & s, (h * 7 + 31) % 997, h)
    return u, v, h, np.minimum(np.minimum(fu2, 1 - fu2) * wu, np.minimum(fv, 1 - fv) * FV)
#        colour a, colour b, row strength, rows per unit, crop height
KIND = [((.050, .088, .022), (.082, .118, .030), .30, 7, .7), ((.075, .118, .030), (.118, .150, .042), .22, 9, .6), ((.150, .160, .048), (.215, .205, .070), .18, 8, .7), ((.105, .068, .040), (.150, .100, .060), .42, 5, .2), ((.075, .115, .034), (.110, .145, .046), .05, 4, .1),
        ((.034, .066, .020), (.058, .092, .026), .45, 4, 1.), ((.085, .120, .036), (.125, .155, .050), .16, 6, .15), ((.062, .100, .032), (.100, .125, .045), .40, 5, .6), ((.088, .108, .038), (.130, .138, .055), .08, 6, .3)]
KA, KB, KS, KF, KH = [np.array([k[i] for k in KIND], np.float32) for i in range(5)]
def paint(x, y, dr, dv, dy):
    u, v, h, edge = field(x, y); k = h % 9; n1, n2, n3 = fbm(x, y, .55, 3, 5), fbm(x, y, 3.1, 14, 4), fbm(x, y, 13., 25, 3)
    t = np.clip((n1 - .5) * 2.6 + (n2 - .5) * 1.5 + .5 + ((h % 13) / 13 - .5) * .5, 0, 1)[..., None]; col = KA[k] * (1 - t) + KB[k] * t
    ang = np.where(h % 2, u * FU, v * FV) + .012 * (n2 - .5); crs = np.where(h % 2, v * FV, u * FU); row = .5 + .5 * np.sin(ang * KF[k] * 6.283); gap = sm(.40, .62, n2 * .6 + n3 * .4)
    st = KS[k] * (.35 + .65 * gap); col = col * (1 - st * (1 - row))[..., None]; soil = (KS[k] > .2) * (1 - row) * .35; col = col * (1 - soil[..., None]) + np.array([.095, .066, .040]) * soil[..., None]
    tram = np.minimum(abs((crs / 1.15) % 1 - .46), abs((crs / 1.15) % 1 - .54)); tr = (1 - sm(.010, .028, tram)) * np.isin(k, (0, 1, 2, 5)) * .55; col = col * (1 - tr[..., None]) + np.array([.125, .092, .055]) * tr[..., None]
    bare = sm(.60, .74, n1) * (h % 4 == 0) * .3; col = col * (1 - bare[..., None]) + np.array([.165, .125, .078]) * bare[..., None]; H = KH[k] * (.45 + .55 * row) * (1 - tr) * (1 - bare)
    def mx(m, c):
        nonlocal col; m = np.clip(m, 0, 1)[..., None]; col = col * (1 - m) + np.array(c, np.float32) * m
    wild = np.clip(sm(20, 30, y) + sm(20, 30, abs(x + 2)), 0, 1) ; mx(wild * .96, [.050, .085, .026]); mx(wild * sm(.45, .65, n1) * .6, [.085, .125, .038]); H = H * (1 - wild)
    e = edge + .05 * (n2 - .5); mx((1 - sm(.06, .15, e)) * .92, [.080, .088, .034]); mx((1 - sm(.012, .035, abs(e - .05))) * (h % 3 == 0) * .8, [.215, .165, .105]); H = H * sm(.08, .14, e) + .35 * (1 - sm(.05, .13, e))
    fl = (h % 17 == 3) * sm(.14, .20, e) * sm(.45, .75, dr) * sm(4.4, 4.9, dv); mx(fl * .97, [.030, .036, .028]); mx(fl * (row > .72) * sm(.35, .6, n3 * .5 + n2 * .5) * .75, [.075, .115, .030])
    g_ = dr + .16 * (n2 - .5) + .10 * (n1 - .5); mx((1 - sm(.10, .55, g_)) * .85, [.150, .135, .066]); mx((1 - sm(.03, .20, g_)) * .92, [.205, .160, .105]); H = H * sm(.1, .5, dr)
    mx(1 - sm(3.0, 4.6, dv + .6 * (n1 - .5)), [.058, .078, .030]); mx((1 - sm(2.3, 3.2, dv + .7 * (n2 - .5))) * .5, [.120, .125, .060]); mx((1 - sm(1.8, 2.5, dv + .3 * (n2 - .5))) * .8, [.070, .062, .042])
    fl = fl * sm(.3, .5, dy)
    yd = 1 - sm(-.05, .16, dy + .14 * (n2 - .5)); mx(yd, [.265, .240, .200]); mx(yd * sm(.46, .66, n1), [.150, .122, .090]); mx(yd * sm(.62, .70, n2) * .5, [.07, .06, .05]); H = H * (1 - yd)
    col = col * (.72 + .56 * n3)[..., None] * (.80 + .4 * n2)[..., None]; return np.dstack([col, np.where(fl > .5, -1., H + .25 * n3)]).astype(np.float32)
c = list(grid(1024)); c[2] = np.min([near(c[0], c[1], p) - w for p, w in RIB], 0)
def samp(a, x, y):
    fx, fy = np.clip((x - X0) / SZ * 1024 - .5, 0, 1022.99), np.clip((y - Y0) / SZ * 1024 - .5, 0, 1022.99); i, j = fx.astype(int), fy.astype(int); s, t = fx - i, fy - j; return (a[j, i] * (1 - s) + a[j, i + 1] * s) * (1 - t) + (a[j + 1, i] * (1 - s) + a[j + 1, i + 1] * s) * t
def picture(name, x0, y0, w, h, W, H):
    out = np.zeros((H, W, 4), np.float32); ts = 512
    def one(q):
        i, j = q; xs, ys = x0 + (np.arange(i, min(i + ts, W)) + .5) / W * w, y0 + (np.arange(j, min(j + ts, H)) + .5) / H * h; x, y = np.meshgrid(xs, ys); out[j:j + ts, i:i + ts] = paint(x, y, samp(c[2], x, y), samp(c[3], x, y), samp(c[4], x, y))
    with ThreadPoolExecutor(6) as ex: list(ex.map(one, [(i, j) for j in range(0, H, ts) for i in range(0, W, ts)]))
    im = bpy.data.images.new(name, W, H, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(out.ravel()); im.pack(); return im
NEAR = (-31.0, -17.0, 64.0, 48.0)
img = picture('ground', X0, Y0, SZ, SZ, 3072, 3072); img2 = picture('near', *NEAR, 6144, 4608); print('ground done', flush=True)
# ---------- materials
def node(nt, t, **k):
    n = nt.nodes.new(t); [setattr(n, a, b) for a, b in k.items()]; return n
def tex(nt, path, scale, coord, data=False, boxed=False):
    t = node(nt, 'ShaderNodeTexImage'); t.image = bpy.data.images.load(str(path), check_existing=True); m = node(nt, 'ShaderNodeMapping'); m.inputs['Scale'].default_value = (scale,) * 3
    if data: t.image.colorspace_settings.name = 'Non-Color'
    if boxed: t.projection = 'BOX'; t.projection_blend = .2
    nt.links.new(coord, m.inputs[0]); nt.links.new(m.outputs[0], t.inputs[0]); return t
def ma(nt, op, a, b=None, clamp=False):
    n = node(nt, 'ShaderNodeMath', operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
def mixc(nt, f, a, b, mode='MIX'):
    n = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type=mode)
    for s, v in ((n.inputs[0], f), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(v, (int, float)): s.default_value = v
        elif isinstance(v, tuple): s.default_value = (*v[:3], 1)
        else: nt.links.new(v, s)
    return n.outputs[2]
def nz(nt, co, s, d=6, r=.6, stretch=None):
    n = node(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r
    if stretch: m = node(nt, 'ShaderNodeMapping'); m.inputs['Scale'].default_value = stretch; nt.links.new(co, m.inputs[0]); co = m.outputs[0]
    nt.links.new(co, n.inputs[0]); return n.outputs[0]
def mat(name, col=(.5, .5, .5), rough=.7, metal=0, kind=None, emit=0, vary=.22):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit; return m
    if not kind: return m
    P = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; O = node(nt, 'ShaderNodeTexCoord').outputs['Object']; rn = node(nt, 'ShaderNodeObjectInfo').outputs['Random']; so = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(O, so.inputs[0]); lx, ly, lz = so.outputs
    big, fine = nz(nt, P, 1.1, 5), nz(nt, P, 9, 8, .7); shade = ma(nt, 'ADD', ma(nt, 'MULTIPLY', rn, vary * 2), 1 - vary); base = mixc(nt, 1., col, (1, 1, 1), 'MULTIPLY'); hsv = node(nt, 'ShaderNodeHueSaturation'); nt.links.new(base, hsv.inputs['Color']); nt.links.new(shade, hsv.inputs['Value']); nt.links.new(ma(nt, 'ADD', ma(nt, 'MULTIPLY', rn, .03), .485), hsv.inputs['Hue']); base = hsv.outputs[0]
    if kind == 'sheet':     # profiled roof sheet: ribs, laps, single replaced sheets, rust running down the slope
        rib = ma(nt, 'ABSOLUTE', ma(nt, 'SINE', ma(nt, 'MULTIPLY', lx, 3.1416 / .075))); sheet = ma(nt, 'FLOOR', ma(nt, 'DIVIDE', lx, .30)); lap = ma(nt, 'LESS_THAN', ma(nt, 'FRACT', ma(nt, 'DIVIDE', lx, .30)), .07)
        wn = node(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='2D'); cb = node(nt, 'ShaderNodeCombineXYZ'); nt.links.new(sheet, cb.inputs[0]); nt.links.new(ma(nt, 'ADD', ma(nt, 'FLOOR', ma(nt, 'DIVIDE', ly, .62)), ma(nt, 'MULTIPLY', rn, 40)), cb.inputs[1]); nt.links.new(cb.outputs[0], wn.inputs[0])
        base = mixc(nt, ma(nt, 'MULTIPLY', ma(nt, 'GREATER_THAN', wn.outputs[0], .90), .55), base, (.40, .39, .36)); base = mixc(nt, ma(nt, 'MULTIPLY', wn.outputs[0], .30), base, (.10, .09, .075))
        run = nz(nt, O, 1, 7, .65, (13, 1.1, 1)); ru = ma(nt, 'MULTIPLY', ma(nt, 'SUBTRACT', ma(nt, 'ADD', run, ma(nt, 'MULTIPLY', big, .55)), .78), 5, True); base = mixc(nt, ma(nt, 'MULTIPLY', ru, .75), base, (.165, .075, .035)); base = mixc(nt, ma(nt, 'MULTIPLY', lap, .5), base, (.05, .045, .04))
        bp = node(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .018; nt.links.new(rib, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    if kind == 'tile':
        row = ma(nt, 'FRACT', ma(nt, 'DIVIDE', ly, .055)); c2 = ma(nt, 'ABSOLUTE', ma(nt, 'SINE', ma(nt, 'MULTIPLY', lx, 3.1416 / .045))); wn = node(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='2D'); cb = node(nt, 'ShaderNodeCombineXYZ'); nt.links.new(ma(nt, 'FLOOR', ma(nt, 'DIVIDE', lx, .045)), cb.inputs[0]); nt.links.new(ma(nt, 'FLOOR', ma(nt, 'DIVIDE', ly, .055)), cb.inputs[1]); nt.links.new(cb.outputs[0], wn.inputs[0])
        base = mixc(nt, ma(nt, 'MULTIPLY', wn.outputs[0], .45), base, (.12, .055, .035)); base = mixc(nt, ma(nt, 'MULTIPLY', ma(nt, 'SUBTRACT', big, .45), 3, True), base, (.075, .062, .045)); bp = node(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .014; nt.links.new(ma(nt, 'ADD', row, c2), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    if kind == 'plaster':   # rain streaks from the top, splashed mud at the foot
        run = nz(nt, P, 1, 6, .65, (9, 9, .9)); hz = ma(nt, 'MULTIPLY', ma(nt, 'SUBTRACT', run, .50), 3.2, True); base = mixc(nt, ma(nt, 'MULTIPLY', hz, .6), base, (.16, .135, .10)); foot = ma(nt, 'SUBTRACT', 1, ma(nt, 'MULTIPLY', lz, 5.5), True); base = mixc(nt, ma(nt, 'MULTIPLY', foot, .75), base, (.155, .105, .065)); base = mixc(nt, ma(nt, 'MULTIPLY', ma(nt, 'SUBTRACT', fine, .55), 2.2, True), base, (.22, .19, .15))
    if kind == 'soft': base = mixc(nt, ma(nt, 'MULTIPLY', ma(nt, 'SUBTRACT', fine, .45), 2, True), base, tuple(v * .5 for v in col))
    nt.links.new(base, b.inputs['Base Color']); nt.links.new(ma(nt, 'ADD', rough - .12, ma(nt, 'MULTIPLY', fine, .25)), b.inputs['Roughness']); return m
def roadmat():
    m = bpy.data.materials.new('road'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; P = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; a = node(nt, 'ShaderNodeAttribute', attribute_name='across').outputs['Fac']; s = node(nt, 'ShaderNodeAttribute', attribute_name='along').outputs['Fac']; k = node(nt, 'ShaderNodeAttribute', attribute_name='main').outputs['Fac']
    big, fine = nz(nt, P, .9, 6), nz(nt, P, 14, 8, .75); aa = ma(nt, 'ABSOLUTE', a); base = mixc(nt, big, (.085, .083, .078), (.150, .143, .130)); tr = ma(nt, 'SUBTRACT', 1, ma(nt, 'MULTIPLY', ma(nt, 'ABSOLUTE', ma(nt, 'SUBTRACT', aa, .45)), 6), True); base = mixc(nt, ma(nt, 'MULTIPLY', tr, .4), base, (.060, .058, .055))
    base = mixc(nt, ma(nt, 'GREATER_THAN', nz(nt, P, 1.7, 2), .66), base, (.055, .053, .050)); ed = ma(nt, 'MULTIPLY', ma(nt, 'SUBTRACT', ma(nt, 'ADD', aa, ma(nt, 'MULTIPLY', fine, .55)), 1.02), 5, True); base = mixc(nt, ma(nt, 'MULTIPLY', ed, .95), base, (.205, .160, .105))
    dash = ma(nt, 'MULTIPLY', ma(nt, 'LESS_THAN', aa, .045), ma(nt, 'LESS_THAN', ma(nt, 'FRACT', ma(nt, 'DIVIDE', s, .75)), .45)); base = mixc(nt, ma(nt, 'MULTIPLY', ma(nt, 'MULTIPLY', dash, ma(nt, 'LESS_THAN', fine, .56)), .75), base, (.55, .52, .44)); nt.links.new(base, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .72
    bp = node(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .01; nt.links.new(fine, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
def glass():
    m = bpy.data.materials.new('glass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.018, .024, .026, 1); b.inputs['Roughness'].default_value = .08; b.inputs['Specular IOR Level'].default_value = .8; return m
M = dict(road=roadmat(), wall=mat('wall', (.47, .41, .315), .88, kind='plaster'), wall2=mat('wall2', (.34, .325, .285), .88, kind='plaster'), wall3=mat('wall3', (.42, .28, .20), .88, kind='plaster'), green=mat('green', (.040, .150, .092), .62, 0, 'sheet', vary=.1), grey=mat('grey', (.255, .245, .22), .62, .12, 'sheet'), rust=mat('rust', (.27, .115, .062), .78, 0, 'tile'), cream=mat('cream', (.36, .31, .225), .62, 0, 'sheet'), dark=mat('dark', (.045, .046, .043), .6),
  win=mat('win', (1, .56, .20), emit=1.5), pane=glass(), lamp=mat('lamp', (1, .66, .32), emit=2.5), steel=mat('steel', (.40, .41, .42), .35, .85, 'soft'), mari=mat('mari', (.55, .27, .035), .5, 0, 'soft'), white=mat('white', (.50, .48, .42), .6, 0, 'soft'), stone=mat('stone', (.52, .47, .385), .75, 0, 'plaster', vary=.05), blue=mat('blue', (.06, .12, .19), .5, 0, 'soft'), tank=mat('tank', (.02, .02, .022), .45), stain=mat('stain', (.17, .14, .105), .9), sheetblue=mat('sheetblue', (.065, .135, .20), .6, 0, 'sheet'), pastel1=mat('pastel1', (.38, .31, .20), .88, kind='plaster'), pastel2=mat('pastel2', (.25, .35, .33), .88, kind='plaster'), pastel3=mat('pastel3', (.40, .24, .17), .88, kind='plaster'), swarf=mat('swarf', (.30, .19, .12), .55, .5, 'soft'), solar=mat('solar', (.012, .018, .035), .15), hedge=mat('hedge', (.035, .070, .020), .8), hedge2=mat('hedge2', (.060, .095, .028), .8), conc=mat('conc', (.255, .240, .205), .9, 0, 'plaster'))
g = bpy.data.materials.new('ground'); g.use_nodes = True; nt = g.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .12; uv = node(nt, 'ShaderNodeUVMap').outputs[0]; pos = node(nt, 'ShaderNodeNewGeometry').outputs['Position']
gi = node(nt, 'ShaderNodeTexImage', image=img, extension='EXTEND'); nt.links.new(uv, gi.inputs[0]); gn = node(nt, 'ShaderNodeTexImage', image=img2, extension='CLIP'); mp = node(nt, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (-NEAR[0] / NEAR[2], -NEAR[1] / NEAR[3], 0); mp.inputs['Scale'].default_value = (1 / NEAR[2], 1 / NEAR[3], 0); nt.links.new(pos, mp.inputs[0]); nt.links.new(mp.outputs[0], gn.inputs[0])
sp = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(mp.outputs[0], sp.inputs[0]); ins = 1
for o_ in sp.outputs[:2]: ins = ma(nt, 'MULTIPLY', ins, ma(nt, 'MULTIPLY', ma(nt, 'GREATER_THAN', o_, .002), ma(nt, 'LESS_THAN', o_, .998)))
gc = mixc(nt, ins, gi.outputs[0], gn.outputs[0]); ht = ma(nt, 'ADD', ma(nt, 'MULTIPLY', gn.outputs[1], ins), ma(nt, 'MULTIPLY', gi.outputs[1], ma(nt, 'SUBTRACT', 1, ins))); d2 = tex(nt, TEX / 'leafy_grass' / 'leafy_grass_diff_2k.jpg', .7, pos); d1 = tex(nt, TEX / 'aerial_grass_rock' / 'aerial_grass_rock_diff_2k.jpg', .17, pos)
nt.links.new(mixc(nt, .30, mixc(nt, .30, gc, d1.outputs[0], 'OVERLAY'), d2.outputs[0], 'OVERLAY'), b.inputs['Base Color']); bw = node(nt, 'ShaderNodeRGBToBW'); nt.links.new(d2.outputs[0], bw.inputs[0]); bp = node(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .85; bp.inputs['Distance'].default_value = .055; wetf = ma(nt, 'LESS_THAN', ht, -.5); nt.links.new(ma(nt, 'SUBTRACT', .95, ma(nt, 'MULTIPLY', wetf, .88)), b.inputs['Roughness']); nt.links.new(ma(nt, 'ADD', .12, ma(nt, 'MULTIPLY', wetf, .5)), b.inputs['Specular IOR Level']); nt.links.new(ma(nt, 'MULTIPLY', ma(nt, 'ADD', ma(nt, 'MAXIMUM', ht, 0), ma(nt, 'MULTIPLY', bw.outputs[0], .35)), ma(nt, 'SUBTRACT', 1, ma(nt, 'MULTIPLY', wetf, .97))), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
wt = bpy.data.materials.new('water'); wt.use_nodes = True; nt = wt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.014, .044, .044, 1); b.inputs['Roughness'].default_value = .05; P = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; bp = node(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .30; bp.inputs['Distance'].default_value = .02; nt.links.new(ma(nt, 'ADD', nz(nt, P, 5, 6, .6, (1, 2.2, 1)), ma(nt, 'MULTIPLY', nz(nt, P, .5, 3), 1.4)), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
# ---------- meshes
def mesh(name, V, F, m, smooth=False, link=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], [tuple(f) for f in F]); me.materials.append(M[m] if isinstance(m, str) else m); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); link and C.objects.link(o); return o
n = 1024; x, y, dr1, dv1, dy1 = c; dr1 = np.minimum(dr1, near(x, y, HWC) - 3.3); z = height(x, y, dr1, dv1, dy1); Z = z.copy()
# rain carves the hills: droplets run downhill, pick up soil on steep ground and drop it where they slow down
def erode(Z, soft, drops=60000, steps=70, rounds=6):
    n = len(Z); g = np.random.default_rng(12)
    for _ in range(rounds):
        i, j = g.uniform(2, n - 3, drops), g.uniform(2, n - 3, drops); vx = vy = np.zeros(drops); sed = np.zeros(drops); w = np.ones(drops)
        for _ in range(steps):
            a, b = i.astype(int), j.astype(int); f, h = i - a, j - b; z00, z10, z01, z11 = Z[b, a], Z[b, a + 1], Z[b + 1, a], Z[b + 1, a + 1]; gx = (z10 - z00) * (1 - h) + (z11 - z01) * h; gy = (z01 - z00) * (1 - f) + (z11 - z10) * f; old = z00 * (1 - f) * (1 - h) + z10 * f * (1 - h) + z01 * (1 - f) * h + z11 * f * h
            vx, vy = vx * .55 - gx * .45, vy * .55 - gy * .45; l = np.hypot(vx, vy) + 1e-9; i, j = np.clip(i + vx / l, 2, n - 3), np.clip(j + vy / l, 2, n - 3); c_, d_ = i.astype(int), j.astype(int); p, q = i - c_, j - d_
            new = Z[d_, c_] * (1 - p) * (1 - q) + Z[d_, c_ + 1] * p * (1 - q) + Z[d_ + 1, c_] * (1 - p) * q + Z[d_ + 1, c_ + 1] * p * q; dh = new - old; cap = np.maximum(-dh, .002) * w * 5; dep = np.where(dh > 0, np.minimum(dh, sed), np.where(sed > cap, (sed - cap) * .25, -np.minimum((cap - sed) * .22, np.maximum(-dh, 0) * .8))); sed = sed - dep; w *= .975
            dep = np.clip(dep, -.02, .02) * soft[b, a]; np.add.at(Z, (b, a), dep * (1 - f) * (1 - h)); np.add.at(Z, (b, a + 1), dep * f * (1 - h)); np.add.at(Z, (b + 1, a), dep * (1 - f) * h); np.add.at(Z, (b + 1, a + 1), dep * f * h)
    return Z
soft = np.minimum(sm(1.2, 6, dr1), sm(1.2, 6, dy1)) * sm(4.5, 7.5, dv1) * np.clip(sm(17, 26, y) + sm(20, 28, abs(x + 2)), 0, 1); z = erode(z, soft); Z = z.copy()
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
    V = [(*a, max(q, at(*a) + .02)) for a, q in zip(l, zz)] + [(*a, max(q, at(*a) + .02)) for a, q in zip(r, zz)]; m = len(P); ro = mesh('road', V, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], 'road', True); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for nm, va in (('across', np.r_[np.ones(m), -np.ones(m)]), ('along', np.r_[sl, sl]), ('main', np.ones(2 * m))): ro.data.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', va.astype(np.float32))
    if k < 6:
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for q in np.arange(.8, s[-1], 1.7):
            j = np.searchsorted(s, q); p = P[min(j, m - 1)] + nn[min(j, m - 1)] * (w + .1); lamps.append((*p, at(*p) + .62))
def cube(x, y, z, sx, sy, sz, m, rot=0, name='b'):
    V = [(a * sx / 2, b * sy / 2, c * sz) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = mesh(name, V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m); o.location = (x, y, z); o.rotation_euler[2] = rot; return o
def cyl(x, y, z, r, h, m, k=20, r2=None):
    r2 = r if r2 is None else r2; a = np.linspace(0, 2 * math.pi, k, endpoint=False); V = [(r * math.cos(t), r * math.sin(t), 0) for t in a] + [(r2 * math.cos(t), r2 * math.sin(t), h) for t in a]
    o = mesh('c', V, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(range(k, 2 * k))], m); o.location = (x, y, z); return o
# ---------- buildings, with the small things that give them their size
ZO = 0.0
def loc_(x, y, rot): ca, sa = math.cos(rot), math.sin(rot); return lambda a, b: (x + a * ca - b * sa, y + a * sa + b * ca)
def windows(x, y, z, sx, sy, h, rot, keep=.7, zz=.45, lit=.26):
    at_ = loc_(x, y, rot)
    for side in range(4):
        w, d = (sx, sy) if side % 2 == 0 else (sy, sx); a = side * math.pi / 2; n = int((w - .3) / .27); door = R.integers(max(n, 1)) if side in (0, 1) else -9
        for i in range(n):
            t = (i - (n - 1) / 2) * .27; px, py = t * math.cos(a) + (d / 2) * math.sin(a), t * math.sin(a) - (d / 2) * math.cos(a); q = at_(px, py); ax = rot + a
            if i == door: cube(*q, z, .23, .03, min(.34, h * .5), ('steel', 'blue', 'dark', 'green')[R.integers(4)], ax); cube(*q, z + min(.36, h * .52), .32, .14, .015, 'conc', ax); continue
            if abs(i - door) < 1 or R.random() > keep: continue
            for lv in ((zz,) if h < .8 else (.26, .66)):
                cube(*q, z + h * lv - .008, .135, .030, .012, 'conc', ax)
                for sg in (-1, 1):   # rain gathers at the ends of a sill and marks the wall below
                    if R.random() < .55: L_ = R.uniform(.04, .14); q2 = at_(px + sg * .058 * math.cos(a), py + sg * .058 * math.sin(a)); cube(*q2, z + h * lv - .01 - L_, .012, .006, L_, 'stain', ax); cube(*q, z + h * lv, .115, .010, .125, 'win' if R.random() < lit else 'pane', ax); cube(*q, z + h * lv, .010, .016, .125, 'white', ax); cube(*q, z + h * lv + .128, .15, .055, .010, 'conc', ax)
def ridge_roof(x, y, z, sx, sy, h, p, roof, rot):
    e = .085
    for sg in (-1, 1):
        L = math.hypot(sy / 2 + e, p); o = mesh('roof', [(-sx/2 - e, 0, 0), (sx/2 + e, 0, 0), (sx/2 + e, L, 0), (-sx/2 - e, L, 0), (-sx/2 - e, 0, -.018), (sx/2 + e, 0, -.018), (sx/2 + e, L, -.018), (-sx/2 - e, L, -.018)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)], roof)
        o.matrix_world = Matrix.Translation((x, y, z + h + p)) @ Matrix.Rotation(rot + (0 if sg > 0 else math.pi), 4, 'Z') @ Matrix.Rotation(-math.atan2(p, sy / 2 + e), 4, 'X')
    ca = loc_(x, y, rot); cube(x, y, z + h + p - .006, sx + 2 * e, .07, .018, 'dark' if roof != 'rust' else roof, rot)
    for sg in (-1, 1): q = ca(0, sg * (sy / 2 + e)); cube(*q, z + h - p * e / (sy / 2) - .025, sx + 2 * e, .022, .022, 'conc', rot)
    o = mesh('gable', [(-sx/2, -sy/2, h), (-sx/2, sy/2, h), (-sx/2, 0, h + p), (sx/2, -sy/2, h), (sx/2, sy/2, h), (sx/2, 0, h + p)], [(0, 2, 1), (3, 4, 5)], 'wall'); o.location = (x, y, z); o.rotation_euler[2] = rot
def shed(x, y, sx, sy, h, roof, wall='wall', rot=0, keep=.75, sky=True):
    z = float(at(x, y)); cube(x, y, z - .3, sx, sy, h + .3, wall, rot); cube(x, y, z - .3, sx + .16, sy + .16, .32, 'conc', rot); p = sy * .16; ridge_roof(x, y, z, sx, sy, h, p, roof, rot); q = loc_(x, y, rot); windows(x, y, z, sx, sy, h, rot, keep)
    if sky and roof != 'rust':
        for t in np.arange(-sx / 2 + .35, sx / 2 - .2, .62): cyl(*q(t, 0), z + h + p, .045, .05, 'steel', 12); cyl(*q(t, 0), z + h + p + .05, .062, .055, 'steel', 14, .03)
        for t in np.arange(-sx / 2 + .5, sx / 2 - .3, .9):
            for sg in (-1, 1): o = cube(0, 0, 0, .16, sy * .22, .008, 'pane'); o.matrix_world = Matrix.Translation((*q(t, sg * sy * .24), z + h + p * .52 + .006)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(-sg * math.atan2(p, sy / 2 + .085), 4, 'X')
    if R.random() < .75: s = R.uniform(-.35, .35) * sx; w = R.uniform(.5, .9); d = .42; cube(*q(s, sy / 2 + d / 2), z - .2, w, d, h * .45 + .2, 'wall3' if R.random() < .4 else wall, rot); o = cube(0, 0, 0, w + .1, d + .12, .015, 'grey'); o.matrix_world = Matrix.Translation((*q(s, sy / 2 + d / 2 + .02), z + h * .47)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(-.18, 4, 'X')
    s = -sx / 2 - .25; yard(q, z, sx, sy, rot)
def yard(q, z, sx, sy, rot):
    for _ in range(R.integers(4, 10)):   # drums, pallets, crates and stock left round the building
        side = R.integers(3); a, b = [(R.uniform(-.5, .5) * sx, -sy / 2 - R.uniform(.16, .40)), (sx / 2 + R.uniform(.15, .38), R.uniform(-.5, .5) * sy), (-sx / 2 - R.uniform(.15, .38), R.uniform(-.5, .5) * sy)][side]; k = R.integers(5); X = q(a, b); zz = float(at(*X))
        if k == 0: [cyl(X[0] + .06 * i, X[1] + .02 * (i % 2), zz, .028, .085, ('blue', 'rust', 'dark')[R.integers(3)], 10) for i in range(R.integers(2, 5))]
        elif k == 1: [cube(*X, zz + .03 * i, .12, .10, .024, 'mari' if i % 3 else 'wall3', rot + R.uniform(-.2, .2)) for i in range(R.integers(3, 7))]
        elif k == 2: cube(*X, zz, R.uniform(.1, .2), .11, R.uniform(.06, .13), ('conc', 'blue', 'white')[R.integers(3)], rot + R.uniform(-.4, .4))
        elif k == 3: cyl(*X, zz + .10, .06, .12, 'tank', 14); cube(*X, zz, .1, .1, .1, 'steel', rot)
        else: car(*X, rot + R.uniform(-.3, .3) + (math.pi / 2 if side else 0), ('white', 'grey', 'blue', 'dark', 'rust')[R.integers(5)])
def car(x, y, rot, c='white'):
    z = float(at(x, y)) + ZO + .012; q = loc_(x, y, rot); o = mesh('car', [(a, b * .085, d) for b in (-1, 1) for a, d in ((-.20, .03), (.20, .03), (.205, .075), (.10, .088), (.045, .135), (-.12, .14), (-.19, .09))], [(6, 5, 4, 3, 2, 1, 0), (7, 8, 9, 10, 11, 12, 13)] + [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)], c); o.location = (x, y, z); o.rotation_euler[2] = rot
    cube(*q(-.035, 0), z + .092, .17, .174, .032, 'pane', rot); [cube(*q(a, b), z, .065, .02, .062, 'tank', rot) for a in (-.12, .12) for b in (-.08, .08)]
def saw(x, y, sx, sy, h, bays, roof, rot=0):
    z = float(at(x, y)); cube(x, y, z - .3, sx, sy, h + .3, 'wall', rot); cube(x, y, z - .3, sx + .2, sy + .2, .34, 'conc', rot); q = loc_(x, y, rot); w = sx / bays; H = .62; L = math.hypot(w, H)
    for k in range(bays):
        l = -sx / 2 + k * w; o = mesh('saw', [(-sy/2 - .06, 0, 0), (sy/2 + .06, 0, 0), (sy/2 + .06, L, 0), (-sy/2 - .06, L, 0)], [(0, 1, 2, 3)], roof); o.matrix_world = Matrix.Translation((*q(l, 0), z + h + H)) @ Matrix.Rotation(rot - math.pi / 2, 4, 'Z') @ Matrix.Rotation(-math.atan2(H, w), 4, 'X')
        o = mesh('ends', [(l, -sy/2, h), (l + w, -sy/2, h), (l, -sy/2, h + H - .01), (l, sy/2, h), (l + w, sy/2, h), (l, sy/2, h + H - .01)], [(0, 1, 2), (3, 5, 4)], 'wall'); o.location = (x, y, z); o.rotation_euler[2] = rot; cube(*q(l - .004, 0), z + h, .006, sy, H - .02, 'pane', rot)
        for t in np.linspace(-sy/2, sy/2, 21): cube(*q(l - .012, t), z + h, .012, .014, H, 'white', rot)
        for u in (.0, .33, .66, .98): cube(*q(l - .012, 0), z + h + H * u, .014, sy, .012, 'white', rot)
        cube(*q(l, 0), z + h + H - .01, .06, sy + .14, .022, 'dark', rot)
        for t in np.arange(-sy/2 + .5, sy/2, .95): cyl(*q(l + w * .30, t), z + h + H * .66, .05, .09, 'steel', 12); cyl(*q(l + w * .30, t), z + h + H * .66 + .09, .07, .06, 'steel', 14, .03)
    for i in range(int(sx / .8) + 1): [cube(*q(-sx/2 + i * sx / int(sx / .8), s * (sy/2 + .02)), z, .07, .07, h, 'conc', rot) for s in (-1, 1)]
    cube(*q(0, -sy/2 - .03), z + h - .05, sx + .1, .09, .06, 'conc', rot); windows(x, y, z, sx, sy, h, rot, .95, .35, .34)
    for s in (-1.9, .9): cube(*q(s, -sy/2 - .015), z, .62, .03, .62, 'steel', rot); cube(*q(s, -sy/2 - .16), z + .66, .78, .34, .02, 'grey', rot)
    tube_ = [q(-sx/2 + .3, -sy/2 - .09), q(sx/2 - .3, -sy/2 - .09)]; cube(*q(0, -sy/2 - .10), z + h * .80, sx - .5, .035, .035, 'mari', rot)
def truck(x, y, rot, c='white'):
    z = float(at(x, y)) + ZO + .012; q = loc_(x, y, rot); cube(*q(-.06, 0), z + .085, .62, .235, .25, c, rot); cube(*q(-.06, 0), z + .06, .64, .20, .03, 'dark', rot)
    for t in np.linspace(-.34, .22, 9): [cube(*q(t, s * .119), z + .085, .008, .006, .25, 'steel', rot) for s in (-1, 1)]
    cube(*q(.36, 0), z + .05, .15, .215, .10, 'mari', rot); cube(*q(.35, 0), z + .15, .12, .205, .085, 'mari', rot); cube(*q(.413, 0), z + .155, .008, .185, .062, 'pane', rot); cube(*q(.355, 0), z + .165, .07, .209, .05, 'pane', rot); [cube(*q(a, b), z, .085, .03, .085, 'tank', rot) for a in (-.29, -.19, .34) for b in (-.10, .10)]
from mathutils import Matrix
lamps_small = []
# the factory: the largest thing in the frame
fx, fy = FAC; M['fwall'] = mat('fwall', (.60, .54, .42), .85, kind='plaster', vary=.02); keep_ = M['wall']; M['wall'] = M['fwall']; saw(fx - .3, fy + .9, 7.2, 3.9, 1.15, 7, 'green'); M['wall'] = keep_; shed(fx + 4.35, fy + 1.4, 1.7, 3.0, .9, 'grey', 'wall2'); shed(fx - 3.2, fy - 2.4, 2.2, 1.1, .62, 'rust'); cube(fx + .4, fy - 2.45, float(at(fx, fy)), 1.9, .9, .95, 'wall'); windows(fx + .4, fy - 2.45, float(at(fx, fy)), 1.9, .9, .95, 0, 1); cyl(fx - 4.6, fy + 2.6, float(at(fx - 4.6, fy + 2.6)), .24, 3.5, 'wall', r2=.16); cyl(fx - 4.6, fy + 2.6, float(at(fx-4.6, fy+2.6)) + 3.1, .185, .22, 'mari')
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
kx, ky = BNK; kz = float(at(kx, ky))
for i in range(5): cube(kx, ky + .25, kz + .035 * i, 2.9 - .1 * i, 1.95 - .1 * i, .036, 'stone')
cube(kx, ky + .45, kz + .17, 2.3, 1.2, 1.18, 'stone'); cube(kx, ky + .2, kz + 1.34, 2.5, 1.68, .10, 'stone'); cube(kx, ky + .2, kz + 1.44, 2.62, 1.80, .05, 'white'); cube(kx, ky + .2, kz + 1.49, 2.5, 1.68, .08, 'stone')
for k in range(6): a_ = kx - 1.05 + .42 * k; cube(a_, ky - .44, kz + .17, .20, .20, .05, 'stone'); cyl(a_, ky - .44, kz + .22, .073, 1.04, 'white', 20, .060); cube(a_, ky - .44, kz + 1.26, .19, .19, .08, 'stone')
for k in range(5): a_ = kx - .84 + .42 * k; cube(a_, ky - .155, kz + .17 if k == 2 else kz + .40, .20, .012, .85 if k == 2 else .52, 'win' if k in (1, 2, 3) else 'pane'); cube(a_, ky - .165, kz + (.17 if k == 2 else .40), .012, .012, .85 if k == 2 else .52, 'dark')
windows(kx, ky + .45, kz + .17, 2.3, 1.2, 1.18, 0, .8, .4, .2)
ridge_roof(kx, ky + .2, kz + .03, 2.5, 1.62, 1.54, .30, 'green', 0); [car(kx - 1.6 + .55 * k, ky - 1.35, math.pi / 2, ('white', 'grey', 'blue', 'dark')[k % 4]) for k in range(6) if k != 3]
ox, oy = ORD; shed(ox - .3, oy + .6, 3.8, 1.9, .95, 'green', rot=-.1); shed(ox + 1.9, oy - 1.3, 1.6, 1.2, .7, 'grey', 'wall2', -.1); [truck(ox - 1.5 + .8 * k, oy - 1.2, 1.5, 'cream') for k in range(3)]
# the rest of the estate: plots along the roads
taken = [(a, b, max(w, h) + 1.2) for a, b, w, h in YARD]
taken += [(float(a), float(b), 3.0) for a, b in HWC[::5]] + [(a, b, 1.9) for a, b, *_ in OFF] + [(*CRANE, .6)] + [(x_, y_, 4.6) for x_, y_, *_ in LOG] + [(x_, y_, .7) for x_, y_ in PYL + WIND] + [(x_, y_, 1.4) for x_ in np.arange(SOL[0], SOL[2], 2.) for y_ in np.arange(SOL[1], SOL[3], 2.) if near(np.array(x_), np.array(y_), HW) > 4] + [(x_, y_, 1.3) for x_ in np.arange(SOL2[0], SOL2[2], 1.8) for y_ in np.arange(SOL2[1], SOL2[3], 1.8)]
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
for p in lamps[::3]: q = bpy.data.lights.new('p', 'POINT'); q.energy = 2.2; q.color = (1, .55, .2); q.shadow_soft_size = .1; o = bpy.data.objects.new('p', q); o.location = (p[0], p[1], p[2] + .05); C.objects.link(o)
print('buildings done', round(time.time() - T0), flush=True)
# ---------- the factory's own plant
fx, fy = FAC; fz = float(at(fx, fy)); TK = lambda x, y, z, r, h, m: (cyl(x, y, z, r, h, m, 24), cyl(x, y, z + h, r, r * .28, m, 24, r * .12))
for a in (-1, 1):
    for b in (-1, 1): cyl(fx + 5.05 + a * .24, fy - 2.9 + b * .24, fz, .035, 1.55, 'conc', 10)
for z_ in (.5, 1.0): [cube(fx + 5.05, fy - 2.9 + b * .24, fz + z_, .5, .03, .03, 'conc') for b in (-1, 1)]; [cube(fx + 5.05 + a * .24, fy - 2.9, fz + z_, .03, .5, .03, 'conc') for a in (-1, 1)]
cyl(fx + 5.05, fy - 2.9, fz + 1.53, .42, .06, 'conc', 28); TK(fx + 5.05, fy - 2.9, fz + 1.59, .38, .42, 'conc'); cyl(fx + 5.05, fy - 2.9, fz + 1.72, .386, .10, 'mari', 28)
for k in range(2):   # cooling towers
    x_, y_ = fx + 4.9 + .0 * k, fy + 3.35 - .75 * k * 0 - .0; x_ -= .8 * k; cube(x_, y_, fz, .62, .62, .52, 'steel'); [cube(x_, y_ - .315, fz + .08 + j * .06, .54, .01, .025, 'dark') for j in range(6)]; cyl(x_, y_, fz + .52, .25, .12, 'white', 24, .22); cyl(x_, y_, fz + .60, .20, .02, 'dark', 20)
for k in range(2): x_ = fx - 4.75; y_ = fy - .25 + .62 * k; cube(x_, y_, fz, .55, .42, .05, 'conc'); cube(x_, y_, fz + .05, .32, .24, .30, 'pastel2'); [cube(x_ - .10 + j * .05, y_ - .15, fz + .09, .02, .06, .22, 'pastel2') for j in range(5)]; [cyl(x_ - .09 + j * .09, y_, fz + .35, .014, .10, 'rust', 8) for j in range(3)]
for y_ in (fy - .75, fy + .85): [cyl(fx - 4.75 + a * .42, y_, fz, .02, 1.0, 'steel', 8) for a in (-1, 1)]; cube(fx - 4.75, y_, fz + .97, .95, .03, .03, 'steel'); [cyl(fx - 4.95 + .2 * j, y_, fz + .85, .016, .12, 'rust', 8) for j in range(3)]
for a, b, w_, d_ in ((fx - 4.75, fy - .95, 1.2, .012), (fx - 4.75, fy + 1.05, 1.2, .012), (fx - 5.35, fy + .05, .012, 2.0), (fx - 4.15, fy + .05, .012, 2.0)): [cube(a, b, fz + j * .06, w_, d_, .005, 'steel') for j in range(1, 6)]
# dust collector and duct to the chimney
for k in range(3): x_ = fx - 4.85 + .34 * k; y_ = fy + 1.75; cyl(x_, y_, fz + .35, .03, .28, 'steel', 14, .13); cyl(x_, y_, fz + .63, .13, .42, 'steel', 18); cyl(x_, y_, fz + 1.05, .05, .14, 'steel', 12); [cube(x_ + a, y_, fz, .02, .02, .65, 'dark') for a in (-.12, .12)]
cube(fx - 4.5, fy + 1.75, fz + 1.17, .95, .11, .10, 'steel'); cube(fx - 4.62, fy + 2.15, fz + 1.17, .11, .8, .10, 'steel'); cube(fx - 4.0, fy + 1.75, fz + 1.17, .5, .11, .10, 'steel')
# pipe rack behind the hall
for i in range(9): x_ = fx - 3.7 + i * .9; [cube(x_, fy + 3.12 + b * .15, fz, .035, .035, .95, 'mari') for b in (-1, 1)]; cube(x_, fy + 3.12, fz + .80, .04, .36, .03, 'mari')
for j, m_ in enumerate(('steel', 'mari', 'white', 'green')): o = cyl(0, 0, 0, .026, 7.4, m_, 10); o.rotation_euler = (0, math.pi / 2, 0); o.location = (fx - 3.8, fy + 3.0 + .08 * j, fz + .86)
# stock, scrap, generator, gate, security room, mobile crane
for k in range(3):
    for j in range(3):
        for q in range(6 - j): o = cyl(0, 0, 0, .042, 1.25, ('steel', 'rust', 'steel')[k], 8); o.rotation_euler = (0, math.pi / 2, 0); o.location = (fx - 5.2 + k * 1.38 * .0 + .0, fy - 2.0 - .62 * k + q * .086 + j * .043, fz + .05 + j * .073)
for k in range(3): x_ = fx + 2.6 + .5 * k; cube(x_, fy - 1.55, fz, .40, .26, .16, ('blue', 'rust', 'green')[k]); cube(x_, fy - 1.55, fz + .15, .36, .22, .04, 'swarf')
cube(fx + 3.0, fy - 2.4, fz, .75, .34, .36, 'sheetblue'); cyl(fx + 3.28, fy - 2.4, fz + .36, .025, .30, 'dark', 10); [cube(fx + 2.72 + j * .06, fy - 2.575, fz + .08, .03, .01, .22, 'dark') for j in range(7)]
cube(fx - .95, fy - 3.72, fz, .42, .36, .36, 'pastel1'); cube(fx - .95, fy - 3.72, fz + .36, .56, .50, .03, 'conc'); [cube(fx + a, fy - 4.0, fz, .09, .09, .52, 'conc') for a in (-.55, .75)]
for t in np.arange(-.5, .1, .05): cube(fx + t, fy - 4.0, fz + .04, .010, .012, .32, 'mari')
cube(fx + 1.55, fy - 1.75, fz + .03, .34, .17, .13, 'mari'); cube(fx + 1.47, fy - 1.75, fz + .16, .13, .16, .12, 'pane'); cube(fx + 1.75, fy - 1.75, fz + .03, .02, .13, .36, 'dark'); cube(fx + 1.86, fy - 1.75, fz + .05, .2, .12, .02, 'dark')
for x0_, y0_, nx_, ny_ in ((BUY[0] - 1.6, BUY[1] + .95, 9, 2),):
    pass
# ---------- small houses in hamlets: the thing that tells you how big everything else is
def house(x, y, rot):
    z = float(at(x, y)); w_, d_, h_ = R.uniform(.55, .95), R.uniform(.5, .8), R.choice([.30, .32, .60]); q = loc_(x, y, rot); wl = ('pastel1', 'pastel2', 'pastel3', 'wall', 'white')[R.integers(5)]; cube(x, y, z - .3, w_, d_, h_ + .3, wl, rot)
    if R.random() < .62:
        for a, b, c_, e_ in ((0, d_/2, w_ + .04, .03), (0, -d_/2, w_ + .04, .03), (w_/2, 0, .03, d_), (-w_/2, 0, .03, d_)): cube(*q(a, b), z + h_, c_, e_, .07, wl, rot)
        cube(x, y, z + h_ + .002, w_, d_, .012, 'conc', rot); cube(*q(-w_ * .28, d_ * .22), z + h_, w_ * .36, d_ * .44, .24, wl, rot); cube(*q(-w_ * .28, d_ * .22), z + h_ + .24, w_ * .42, d_ * .52, .02, 'conc', rot); cyl(*q(w_ * .28, d_ * .2), z + h_ + .02, .055, .11, 'tank', 14, .05); [cube(*q(w_ * .1 + i * .05, -d_ * .15), z + h_ + .06, .035, .004, .05, ('white', 'pastel3', 'blue')[i % 3], rot) for i in range(4) if R.random() < .5]
    else: ridge_roof(x, y, z, w_, d_, h_, d_ * .24, ('rust', 'rust', 'sheetblue', 'grey')[R.integers(4)], rot)
    windows(x, y, z, w_, d_, h_, rot, .7, .42, .3); cube(*q(w_ * .15, -d_/2 - .11), z + h_ * .82, .34, .24, .012, 'conc', rot)
    if R.random() < .5: cyl(*q(w_/2 + .22, -d_ * .3), z, .13, .16, 'cream', 14, .03)
for cx_, cy_, n_, sp_ in ((-7.5, -8.2, 24, 2.6), (2.6, -11, 12, 1.5), (20.5, 6.5, 26, 3.0), (-21, 6.5, 16, 2.2), (18.5, -9.5, 14, 2.4), (3.5, 14.8, 20, 2.4), (-8.5, 21.5, 14, 2.0), (25, 24, 16, 2.6), (-16.5, -7, 12, 2.0)):
    ang_ = R.uniform(0, 3)
    for _ in range(n_ * 4):
        if n_ <= 0: break
        px_, py_ = cx_ + R.normal(0, sp_), cy_ + R.normal(0, sp_ * .75); A_ = (np.array(px_), np.array(py_))
        if near(*A_, RIV) < 4.6 or min(near(*A_, q) - e for q, e in RIB) < .72 or box(*A_) < .8 or any(math.hypot(px_ - a, py_ - b) < r + .55 for a, b, r in taken): continue
        taken.append((px_, py_, .52)); house(px_, py_, ang_ + (math.pi / 2 if R.random() < .4 else 0) + R.normal(0, .12)); n_ -= 1
# ---------- power line along the roads, compound walls, and a few vehicles on the move
def seg(p, q, r, m):
    p, q = Vector(p), Vector(q); o = cyl(0, 0, 0, r, (q - p).length, m, 5); o.location = p; o.rotation_euler = (q - p).to_track_quat('Z', 'Y').to_euler()
for k, (P, w) in enumerate(RIB[:9]):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; old = None
    for d in np.arange(.5, s[-1], 3.1):
        j = min(np.searchsorted(s, d), len(P) - 1)
        if not (-36 < P[j][0] < 36 and -22 < P[j][1] < 34): old = None; continue
        n_ = np.array([-t[j][1], t[j][0]]); p = P[j] - n_ * (w + .22); z = float(at(*p)); cyl(*p, z, .020, .92, 'conc', 8, .012); cube(*p, z + .84, .26, .015, .015, 'dark', math.atan2(n_[1], n_[0])); e = [(*(p + n_ * a), z + .87) for a in (-.11, 0, .11)]
        if old:
            for a, b in zip(old, e): m_ = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 - .09); seg(a, m_, .0035, 'dark'); seg(m_, b, .0035, 'dark')
        old = e
    for d in np.arange(1.8 + k * .7, s[-1] - 1, 4.3):
        j = min(np.searchsorted(s, d), len(P) - 2)
        if abs(P[j][0]) < 34 and -20 < P[j][1] < 32 and R.random() < .7: n_ = np.array([-t[j][1], t[j][0]]); sd = 1 if R.random() < .5 else -1; a = math.atan2(t[j][1], t[j][0]) + (0 if sd < 0 else math.pi); (truck if R.random() < .3 else car)(*(P[j] + n_ * w * .45 * sd), a, ('white', 'cream', 'blue', 'grey')[R.integers(4)])
for a, b, w, h in YARD:
    for (x0, y0, x1, y1) in ((a - w, b - h, a - w, b + h), (a + w, b - h, a + w, b + h), (a - w, b + h, a + w, b + h), (a - w, b - h, a + w, b - h)):
        L = math.hypot(x1 - x0, y1 - y0); m_ = int(L / .55)
        for i in range(m_):
            x_, y_ = x0 + (x1 - x0) * (i + .5) / m_, y0 + (y1 - y0) * (i + .5) / m_
            if min(near(np.array(x_), np.array(y_), q) - e for q, e in RIB) < .42: continue
            cube(x_, y_, float(at(x_, y_)) - .1, L / m_, .035, .30, 'conc', math.atan2(y1 - y0, x1 - x0))
print('new side', round(time.time() - T0), flush=True)
# ---------- the new side: a six-lane highway on pillars, electric railway, solar park, wind farm, new offices. Sizes are real: 3.5 m lanes, 2.5 m shoulders, one unit is ten metres
DK = 1.25; HT = np.gradient(HW, axis=0); HT /= np.linalg.norm(HT, axis=1)[:, None]; HN = np.c_[-HT[:, 1], HT[:, 0]]; HS = np.r_[0, np.cumsum(np.linalg.norm(np.diff(HW, axis=0), axis=1))]
def ext(name, off, sec, m, z0=0, attrs=False, i0=0, i1=None):
    P, N_, s = HW[i0:i1], HN[i0:i1], HS[i0:i1]; n, k = len(P), len(sec); V = [(*(P[i] + N_[i] * (off + a)), z0 + b) for i in range(n) for a, b in sec]
    F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]; o = mesh(name, V, F, m)
    if attrs:
        w_ = abs(sec[0][0])
        for nm, va in (('across', [a / w_ for _ in range(n) for a, b in sec]), ('along', [q for q in s for _ in sec])): o.data.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.array(va, np.float32))
    return o
def hpt(s, off=0):
    i = min(max(int(np.searchsorted(HS, s)) - 1, 0), len(HW) - 2); f = min(max((s - HS[i]) / (HS[i + 1] - HS[i]), 0), 1); t = HT[i] * (1 - f) + HT[i + 1] * f; n_ = HN[i] * (1 - f) + HN[i + 1] * f; return HW[i] * (1 - f) + HW[i + 1] * f + n_ * off, math.atan2(t[1], t[0])
m = bpy.data.materials.new('hway'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; P_ = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; a_ = node(nt, 'ShaderNodeAttribute', attribute_name='across').outputs['Fac']; s_ = node(nt, 'ShaderNodeAttribute', attribute_name='along').outputs['Fac']; aa = ma(nt, 'ABSOLUTE', a_)
base = mixc(nt, nz(nt, P_, 2.2, 6), (.060, .060, .062), (.100, .100, .100)); trk = ma(nt, 'SUBTRACT', 1, ma(nt, 'MULTIPLY', ma(nt, 'ABSOLUTE', ma(nt, 'SUBTRACT', ma(nt, 'FRACT', ma(nt, 'ADD', ma(nt, 'MULTIPLY', a_, 1.85), .5)), .5)), 3.2), True); base = mixc(nt, ma(nt, 'MULTIPLY', trk, .3), base, (.045, .045, .046))
dash = ma(nt, 'MULTIPLY', ma(nt, 'LESS_THAN', ma(nt, 'ABSOLUTE', ma(nt, 'SUBTRACT', aa, .27)), .016), ma(nt, 'LESS_THAN', ma(nt, 'FRACT', ma(nt, 'DIVIDE', s_, .9)), .36)); edge_ = ma(nt, 'LESS_THAN', ma(nt, 'ABSOLUTE', ma(nt, 'SUBTRACT', aa, .81)), .014); base = mixc(nt, ma(nt, 'MULTIPLY', ma(nt, 'MAXIMUM', dash, edge_), .85), base, (.72, .70, .64)); nt.links.new(base, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; M['hway'] = m
M['newconc'] = mat('newconc', (.44, .43, .40), .8, kind='soft'); M['sign'] = mat('sign', (.01, .14, .075), .4); M['train'] = mat('train', (.72, .72, .70), .25, .2); M['trainb'] = mat('trainb', (.03, .10, .30), .25, .2); M['curtain'] = mat('curtain', (.055, .10, .115), .06, .55); M['orange'] = mat('orange', (.68, .17, .022), .3); M['ballast'] = mat('ballast', (.115, .105, .095), .95, kind='soft')
# deck, barriers, planted middle, road surface
ext('deck', 0, [(-1.55, 0), (-1.55, -.07), (-.75, -.20), (.75, -.20), (1.55, -.07), (1.55, 0), (-1.55, 0)], 'newconc', DK)
for sg in (-1, 1): ext('way', sg * .80, [(-.66, .006), (.66, .006)], 'hway', DK, True); ext('barrier', sg * 1.51, [(-.03, 0), (-.018, .10), (.018, .10), (.03, 0)], 'newconc', DK); ext('kerb', sg * .13, [(-.02, 0), (-.015, .05), (.015, .05), (.02, 0)], 'white', DK)
ext('soil', 0, [(-.115, .03), (.115, .03)], 'rust', DK)
for s in np.arange(.5, HS[-1] - 1, 3.0):
    p, a = hpt(s)
    if min(near(np.array(p[0]), np.array(p[1]), q) - e for q, e in RIB) < .25: p, a = hpt(s + .8)
    cyl(*p, -.3, .20, DK + .1, 'newconc', 20); cube(*p, DK - .34, .30, 1.9, .15, 'newconc', a)
for s in np.arange(.2, HS[-1], .34): p, a = hpt(s); q = R.uniform(.045, .075); o = cyl(*p, DK + .03, q * .8, q * 1.7, ('hedge', 'hedge2')[R.integers(2)], 7, q * .3) if 'hedge' in M else None
for s in np.arange(1.5, HS[-1], 2.6):
    p, a = hpt(s); cyl(*p, DK, .016, .95, 'steel', 8, .010)
    for sg in (-1, 1): q, _ = hpt(s, sg * .24); cube(*q, DK + .945, .02, .46, .012, 'steel', a); q, _ = hpt(s, sg * .44); cube(*q, DK + .93, .05, .13, .016, 'white', a)
for s in SIGNS:
    p, a = hpt(s)
    for sg in (-1, 0, 1): q, _ = hpt(s, sg * 1.5); cyl(*q, DK, .022, .82, 'steel', 8)
    cube(*p, DK + .78, .05, 3.04, .05, 'steel', a); [cube(*hpt(s, sg * .8 + d)[0], DK + .56, .02, .50, .24, 'sign', a) for sg in (-1, 1) for d in (-.29, .29)]
ZO = DK
def trailer(x, y, rot, c): q = loc_(x, y, rot); z = DK + .012; cube(*q(-.18, 0), z + .11, 1.2, .245, .27, c, rot); cube(*q(-.18, 0), z + .07, 1.2, .16, .04, 'dark', rot); cube(*q(.55, 0), z + .06, .20, .23, .26, 'white' if R.random() < .5 else 'mari', rot); cube(*q(.652, 0), z + .18, .006, .20, .09, 'pane', rot); [cube(*q(t, b_), z, .09, .03, .09, 'tank', rot) for t in (-.68, -.56, -.44, .30, .56) for b_ in (-.10, .10)]
for sg in (-1, 1):
    for ln in range(3):
        s = R.uniform(0, 2)
        while s < HS[-1] - 1:
            p, a = hpt(s, sg * (.80 + (ln - 1) * .355)); a += 0 if sg > 0 else math.pi; r = R.random()
            if ln == 2 and r < .42: trailer(*p, a, ('blue', 'rust', 'sheetblue', 'white', 'green')[R.integers(5)]); s += 1
            elif r < .18: truck(*p, a, ('white', 'cream')[R.integers(2)])
            else: car(*p, a, ('white', 'white', 'grey', 'dark', 'blue', 'rust')[R.integers(6)])
            s += R.uniform(1.0, 4.2)
ZO = 0.0
# electric railway beside it: bed of stone, two tracks, wire masts, a train
RO = -2.95; RZ = .72; ext('bed', RO, [(-.62, .02), (-.62, .20), (.62, .20), (.62, .02), (.30, -.14), (-.30, -.14), (-.62, .02)], 'newconc', RZ); ext('ballast', RO, [(-.46, .215), (.46, .215)], 'ballast', RZ); [ext('lip', RO + e, [(-.02, .2), (-.02, .27), (.02, .27), (.02, .2)], 'newconc', RZ) for e in (-.60, .60)]
for s in np.arange(1.2, HS[-1], 2.5):
    p, a = hpt(s, RO)
    if min(near(np.array(p[0]), np.array(p[1]), q) - e for q, e in RIB) > .2: cyl(*p, -.3, .13, RZ + .2, 'newconc', 16); cube(*p, RZ - .26, .2, .8, .13, 'newconc', a)
for t0 in (-.24, .24):
    [ext('rail', RO + t0 + e, [(-.005, .24), (-.005, .262), (.005, .262), (.005, .24)], 'steel', RZ) for e in (-.084, .084)]
    for s in np.arange(0, HS[-1], .13): p, a = hpt(s, RO + t0); cube(*p, RZ + .20, .05, .26, .03, 'conc', a) if -20 < p[1] < 34 else None
    ext('wire', RO + t0, [(-.004, .80), (.004, .80)], 'dark', RZ); ext('wire', RO + t0, [(-.004, .92), (.004, .92)], 'dark', RZ)
for s in np.arange(1, HS[-1], 2.7):
    for sg in (-1, 1): p, a = hpt(s, RO + sg * .52); cube(*p, RZ + .2, .03, .03, .82, 'steel', a); q, _ = hpt(s, RO + sg * .36); cube(*q, RZ + .90, .012, .32, .012, 'steel', a)
for k in range(9):
    s = TRAIN + k * 2.42; p, a = hpt(s, RO + .24); end = k in (0, 8); f_ = 1 if k == 8 else -1
    prof = [(-.145, .30), (-.15, .52), (-.115, .625), (0, .655), (.115, .625), (.15, .52), (.145, .30)]; st = [(-1.18, 1), (1.18, 1)] if not end else ([(-1.18, 1), (.55, 1), (.95, .80), (1.18, .42)] if f_ > 0 else [(-1.18, .42), (-.95, .80), (-.55, 1), (1.18, 1)])
    q = loc_(*p, a); V = [(*q(t, u * (.6 + .4 * e)), RZ + .30 + (v - .30) * e) for t, e in st for u, v in prof]; n7 = 7; F = [(i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1) for i in range(len(st) - 1) for j in range(6)] + [tuple(range(7)), tuple(range((len(st) - 1) * 7, len(st) * 7))]; mesh('train', V, F, 'orange')
    L_ = 1.7 if end else 2.3; [cube(*q(-.25 * f_ if end else 0, sg * .150), RZ + .46, L_, .006, .075, 'pane', a) for sg in (-1, 1)]; [cube(*q(-.2 * f_ if end else 0, sg * .149), RZ + .34, L_ + .1, .007, .06, 'dark', a) for sg in (-1, 1)]; cube(*q(0, 0), RZ + .22, 2.0, .2, .09, 'dark', a); cube(*q(0, 0), RZ + .65, .7, .16, .03, 'steel', a)
# solar park
for SO in (SOL, SOL2):
  for x_ in np.arange(SO[0], SO[2], 1.05):
      for y_ in np.arange(SO[1], SO[3], .62):
          if near(np.array(x_), np.array(y_), HW) < 4.0 or min(near(np.array(x_), np.array(y_), q) - e for q, e in RIB) < .75 or box(np.array(x_), np.array(y_)) < .7: continue
          z = float(at(x_, y_)); o = cube(0, 0, 0, 1.0, .40, .012, 'solar'); o.matrix_world = Matrix.Translation((x_, y_, z + .20)) @ Matrix.Rotation(.32, 4, 'X'); [cyl(x_ + d, y_, z - .1, .012, .30, 'steel', 6) for d in (-.35, .35)]
          for d in (-.33, 0, .33): o = cube(0, 0, 0, .012, .40, .004, 'steel'); o.matrix_world = Matrix.Translation((x_, y_, z + .20)) @ Matrix.Rotation(.32, 4, 'X') @ Matrix.Translation((d, 0, .012))
# wind farm on the hills
for x_, y_ in WIND:
    z = float(at(x_, y_)); H_ = 6.2; cyl(x_, y_, z - .5, .13, H_ + .5, 'train', 20, .07); cube(x_, y_ - .06, z + H_ - .09, .20, .55, .20, 'train'); o = cyl(0, 0, 0, .10, .2, 'train', 16, .03); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x_, y_ - .33, z + H_); a0 = R.uniform(0, 2)
    for k in range(3): a = a0 + k * 2.0944; V = []; [V.extend([(c_ * math.cos(a) - r_ * math.sin(a), 0, c_ * math.sin(a) + r_ * math.cos(a)), (c2 * math.cos(a) - r_ * math.sin(a), .05, c2 * math.sin(a) + r_ * math.cos(a))]) for r_, c_, c2 in ((.06, -.05, .05), (.7, -.07, .15), (1.9, -.05, .10), (3.3, -.012, .025))]; o = mesh('blade', V, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], 'train'); o.location = (x_, y_ - .41, z + H_)
# steel lattice towers carrying the main power line
old = None
for x_, y_ in PYL:
    z = float(at(x_, y_)); c4 = lambda h, w_: [(x_ + a * w_, y_ + b * w_, z + h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; lv = [c4(h, w_) for h, w_ in ((0, .42), (1.0, .30), (1.9, .20), (2.7, .13), (3.5, .10), (4.2, .05))]
    for L0, L1 in zip(lv, lv[1:]): [(seg(L0[i], L1[i], .014, 'steel'), seg(L0[i], L1[(i + 1) % 4], .008, 'steel'), seg(L0[(i + 1) % 4], L1[i], .008, 'steel')) for i in range(4)]
    e = []
    for h, w_ in ((2.7, .85), (3.3, .70), (3.9, .55)): cube(x_, y_, z + h, w_ * 2, .05, .04, 'steel'); e += [(x_ - w_, y_, z + h - .14), (x_ + w_, y_, z + h - .14)]
    if old:
        for a, b in zip(old, e):
            pr = a
            for k in range(1, 9): t = k / 8; q = tuple(a[i] + (b[i] - a[i]) * t - (1.1 * 4 * t * (1 - t) if i == 2 else 0) for i in range(3)); seg(pr, q, .006, 'dark'); pr = q
    old = e
# new offices: glass and concrete floors, one still being built under a tower crane
def office(x, y, sx, sy, fl, rot=0, done=99):
    z = float(at(x, y)); q = loc_(x, y, rot); fh = .36; cube(x, y, z - .3, sx + .5, sy + .5, .34, 'conc', rot)
    for k in range(fl):
        zz = z + .05 + k * fh; cube(x, y, zz, sx + .06, sy + .06, .05, 'newconc', rot)
        if k < done:
            cube(x, y, zz + .05, sx - .03, sy - .03, fh - .05, 'curtain', rot)
            for t in np.arange(-sx / 2, sx / 2 + .01, .24): [cube(*q(t, sg * (sy / 2 - .005)), zz + .05, .018, .035, fh - .05, 'steel', rot) for sg in (-1, 1)]
            for t in np.arange(-sy / 2, sy / 2 + .01, .24): [cube(*q(sg * (sx / 2 - .005), t), zz + .05, .035, .018, fh - .05, 'steel', rot) for sg in (-1, 1)]
        else: [cube(*q(t, u), zz + .05, .09, .09, fh - .05, 'newconc', rot) for t in np.linspace(-sx / 2 + .1, sx / 2 - .1, 4) for u in np.linspace(-sy / 2 + .1, sy / 2 - .1, 3)]
    zz = z + .05 + fl * fh; cube(x, y, zz, sx + .1, sy + .1, .07, 'newconc', rot); cube(*q(-sx * .2, 0), zz + .07, sx * .3, sy * .5, .22, 'white', rot)
    if done > fl: [cube(*q(sx * .12 + i * .28, j * .3), zz + .07, .22, .2, .14, 'steel', rot) for i in range(2) for j in (-1, 1)]
    else: [cyl(*q(t, u), zz + .07, .008, .22, 'rust', 5) for t in np.linspace(-sx / 2 + .1, sx / 2 - .1, 9) for u in np.linspace(-sy / 2 + .1, sy / 2 - .1, 6)]
for a in OFF: office(*a)
cx_, cy_ = CRANE; z = float(at(cx_, cy_)); Hc = 5.6
for h in np.arange(0, Hc, .28):
    [cube(cx_ + a * .09, cy_ + b * .09, z + h, .02, .02, .28, 'mari') for a in (-1, 1) for b in (-1, 1)]; seg((cx_ - .09, cy_ - .09, z + h), (cx_ + .09, cy_ - .09, z + h + .28), .008, 'mari'); seg((cx_ + .09, cy_ - .09, z + h), (cx_ + .09, cy_ + .09, z + h + .28), .008, 'mari')
ca_, sa_ = math.cos(2.75), math.sin(2.75); J = lambda t, u=0, v=0: (cx_ + t * ca_ - u * sa_, cy_ + t * sa_ + u * ca_, z + Hc + v)
[seg(J(-1.6, u), J(4.6, u), .014, 'mari') for u in (-.08, .08)]; seg(J(0, 0, .16), J(4.5, 0, .16), .014, 'mari'); [(seg(J(t, -.08), J(t + .15, 0, .16), .007, 'mari'), seg(J(t + .15, 0, .16), J(t + .3, .08), .007, 'mari')) for t in np.arange(0, 4.3, .3)]; seg(J(0, 0, .75), J(3.4, 0, .16), .008, 'dark'); seg(J(0, 0, .75), J(-1.5), .008, 'dark'); seg(J(0), J(0, 0, .75), .03, 'mari'); cube(*J(-1.45, 0, -.25), .3, .3, .28, 'conc', 2.75); cube(*J(.18, .18, -.2), .2, .2, .22, 'pane', 2.75); seg(J(3, 0), J(3, 0, -2.1), .006, 'dark')
# logistics park, telecom mast
for x_, y_, sx, sy, rt in LOG:
    z = float(at(x_, y_)); q = loc_(x_, y_, rt); cube(x_, y_, z - .4, sx + 2.2, sy + 2.2, .42, 'conc', rt); cube(x_, y_, z, sx, sy, 1.15, 'train', rt); cube(x_, y_, z + 1.0, sx + .04, sy + .04, .16, 'trainb', rt); cube(x_, y_, z + 1.15, sx - .1, sy - .1, .03, 'white', rt)
    for t in np.arange(-sx / 2 + .5, sx / 2 - .3, .62): cube(*q(t, -sy / 2 - .01), z + .10, .34, .03, .40, 'steel', rt); (truck(*q(t, -sy / 2 - .55), rt - math.pi / 2, 'white') if R.random() < .5 else None)
    for t in np.arange(-sx / 2 + .7, sx / 2 - .5, 1.1): [cube(*q(t, u), z + 1.185, .95, .42, .012, 'solar', rt) for u in np.arange(-sy / 2 + .5, sy / 2 - .4, .55)]
print('new side done', round(time.time() - T0), len(bpy.data.objects), flush=True)
# ---------- trees with real leaves: each crown is thousands of small leaf cards on a branching trunk
def leafmat(name, a, b_):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); rn = node(nt, 'ShaderNodeObjectInfo').outputs['Random']; t = node(nt, 'ShaderNodeAttribute', attribute_name='tone').outputs['Fac']; c_ = mixc(nt, rn, a, b_); c_ = mixc(nt, t, mixc(nt, .6, c_, (.008, .013, .005)), c_)
    d = node(nt, 'ShaderNodeBsdfPrincipled'); d.inputs['Roughness'].default_value = .62; d.inputs['Specular IOR Level'].default_value = .3; nt.links.new(c_, d.inputs['Base Color']); tl = node(nt, 'ShaderNodeBsdfTranslucent'); nt.links.new(mixc(nt, .5, c_, (.16, .20, .03)), tl.inputs[0]); mx_ = node(nt, 'ShaderNodeMixShader'); mx_.inputs[0].default_value = .30; nt.links.new(d.outputs[0], mx_.inputs[1]); nt.links.new(tl.outputs[0], mx_.inputs[2]); ou = node(nt, 'ShaderNodeOutputMaterial'); nt.links.new(mx_.outputs[0], ou.inputs[0]); return m
bark = mat('bark', (.085, .066, .048), .9); LEAF = [leafmat('la', (.045, .080, .018), (.085, .115, .030)), leafmat('lb', (.030, .060, .018), (.058, .088, .026)), leafmat('lc', (.085, .105, .028), (.140, .140, .040)), leafmat('ld', (.050, .090, .024), (.080, .120, .030))]
def tree(kind, seed):
    g_ = np.random.default_rng(seed); V, F, T_, mi = [], [], [], []
    def limb(p, q, r0, r1):
        p, q = np.array(p, float), np.array(q, float); ax = (q - p) / np.linalg.norm(q - p); a = np.cross(ax, [.3, .9, .1]); a /= np.linalg.norm(a); b = np.cross(ax, a); n0 = len(V)
        for c_, r in ((p, r0), (q, r1)): V.extend([c_ + r * (a * math.cos(t) + b * math.sin(t)) for t in np.arange(5) * 1.2566]); T_.extend([.5] * 5)
        F.extend([(n0 + i, n0 + (i + 1) % 5, n0 + 5 + (i + 1) % 5, n0 + 5 + i) for i in range(5)]); mi.extend([1] * 5)
    def leaves(cen, rad, n, size, squash=.8):
        d = g_.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; rr = g_.random(n) ** .34; P_ = cen + d * rad * rr[:, None] * [1, 1, squash]; nrm = d + g_.normal(0, .55, (n, 3)); nrm /= np.linalg.norm(nrm, axis=1)[:, None]; a = np.cross(nrm, g_.normal(size=(n, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(nrm, a); s = size * g_.uniform(.6, 1.3, n)[:, None]; n0 = len(V)
        q = np.stack([P_ - a * s, P_ - b * s * .55, P_ + a * s, P_ + b * s * .55], 1).reshape(-1, 3); V.extend(q); tn = np.clip(.15 + .85 * rr ** 3 * (.55 + .45 * d[:, 2]) + g_.normal(0, .12, n), 0, 1); T_.extend(np.repeat(tn, 4)); F.extend([(n0 + 4 * i, n0 + 4 * i + 1, n0 + 4 * i + 2, n0 + 4 * i + 3) for i in range(n)]); mi.extend([0] * n)
    if kind == 'broad':
        limb((0, 0, 0), (0, 0, .8), .075, .05); m = g_.integers(8, 13)
        for i in range(m):
            a = i * 2.4 + g_.uniform(-.4, .4); r = .62 * math.sqrt((i + .4) / m); c_ = np.array([r * math.cos(a), r * math.sin(a), 1.30 - .55 * r * r + g_.uniform(-.16, .2)]); limb((0, 0, .62), c_, .03, .012); leaves(c_, g_.uniform(.27, .42), 330, .052)
    if kind == 'tall':
        limb((0, 0, 0), (0, 0, 2.0), .05, .015)
        for i in range(9): z_ = .7 + i * .17; r = .30 * math.sin(math.pi * (i + 1.6) / 11.5); leaves(np.array([g_.normal(0, .07), g_.normal(0, .07), z_]), r + .10, 260, .045, 1.1)
    if kind == 'palm':
        top = np.array([g_.uniform(-.22, .22), g_.uniform(-.22, .22), 1.9]); mid = top * [.35, .35, .5]; limb((0, 0, 0), mid, .045, .034); limb(mid, top, .034, .026)
        for i in range(20):
            a = i * 2.4; up = g_.uniform(-.1, .75); L = g_.uniform(.62, .80); pr = top; dr = np.array([math.cos(a), math.sin(a), 0]); sd = np.array([-math.sin(a), math.cos(a), 0])
            for j in range(1, 13):
                u_ = j / 12; p = top + dr * L * u_ * (.95 - .1 * up) + np.array([0, 0, L * (up * u_ - .95 * u_ ** 2)]); w_ = .17 * math.sin(math.pi * min(1, u_ * .9 + .12)) + .01
                for sg in (-1, 1): n0 = len(V); V.extend([pr, p, p + sd * sg * w_ + dr * .05 - np.array([0, 0, w_ * .55])]); T_.extend([.65 + .3 * up] * 3); F.append((n0, n0 + 1, n0 + 2)); mi.append(0)
                pr = p
    if kind == 'bush': 
        for i in range(4): leaves(np.array([g_.normal(0, .3), g_.normal(0, .3), .28]), g_.uniform(.28, .45), 130, .085, .75)
    me = bpy.data.meshes.new(kind); me.from_pydata([tuple(map(float, p)) for p in V], [], F); me.materials.append(LEAF[{'broad': seed % 4, 'tall': 1, 'palm': 3, 'bush': seed % 4}[kind]]); me.materials.append(bark); me.polygons.foreach_set('material_index', np.array(mi, np.int32)); at_ = me.attributes.new('tone', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.array(T_, np.float32)); me.update(); return me
BROAD, TALL, PALM, BUSH = [tree('broad', k) for k in range(12)], [tree('tall', 40 + k) for k in range(4)], [tree('palm', 60 + k) for k in range(5)], [tree('bush', 80 + k) for k in range(6)]
TR = bpy.data.collections.new('trees'); C.children.link(TR); T = np.array(taken)
def info(tx, ty):
    D = np.min([near(tx, ty, p) - w for p, w in RIB], 0); return D, near(tx, ty, RIV), box(tx, ty), field(tx, ty)[3], np.min([np.hypot(tx - a, ty - b) - r for a, b, r in T[5:]], 0)
def put(me, x, y, z, s, sz=1): o = bpy.data.objects.new('t', me); o.location = (x, y, z - .03 * s); o.scale = (s, s, s * sz); o.rotation_euler[2] = R.uniform(0, 6.3); TR.objects.link(o)
K = 210000; tx, ty = R.uniform(-60, 60, K), R.uniform(-24, 88, K); D, dv2, dy2, ed, tk = info(tx, ty); n5 = fbm(tx, ty, .5, 77); wood = np.clip(sm(19, 30, ty) + sm(19, 30, abs(tx + 2)), 0, 1) * (fbm(tx, ty, .2, 33) > .43); bank = (dv2 > 3.0) & (dv2 < 5.2)
pr = np.clip(wood * .72 + (ed < .07) * .20 * (n5 > .46) + bank * .30 + (n5 > .665) * .33 + (tk < .8) * .07, 0, 1); idx = np.where((R.random(K) < pr) & (D > .42) & (dv2 > 2.9) & (dy2 > .22) & (tk > .12))[0]; tz = at(tx, ty)
# keep crowns from standing inside each other
cell, keep = {}, []
for i in idx:
    s = R.uniform(.26, .56) if wood[i] > .3 else R.uniform(.22, .46); k = (int(tx[i] / .5), int(ty[i] / .5)); r = s * .52
    if any((tx[i] - a) ** 2 + (ty[i] - b) ** 2 < (r + q) ** 2 for dx in (-1, 0, 1) for dy_ in (-1, 0, 1) for a, b, q in cell.get((k[0] + dx, k[1] + dy_), ())): continue
    cell.setdefault(k, []).append((tx[i], ty[i], r)); keep.append((i, s))
for i, s in keep:
    q = R.random(); far = wood[i] > .3
    if q < (.04 if far else .16): put(PALM[R.integers(5)], tx[i], ty[i], tz[i], s * 1.15)
    elif q < (.10 if far else .24): put(TALL[R.integers(4)], tx[i], ty[i], tz[i], s * 1.0)
    else: put(BROAD[R.integers(12)], tx[i], ty[i], tz[i], s, R.uniform(.85, 1.2))
K = 150000; bx_, by_ = R.uniform(-36, 36, K), R.uniform(-20, 44, K); D, dv2, dy2, ed, tk = info(bx_, by_); n5 = fbm(bx_, by_, .9, 71); pb = (ed < .06) * .42 * (n5 > .40) + ((D > .22) & (D < .5)) * .22 + ((dv2 > 2.7) & (dv2 < 4.2)) * .5 + (n5 > .66) * .10 + (tk < .5) * .12 + (np.clip(sm(19, 30, by_) + sm(19, 30, abs(bx_ + 2)), 0, 1) * (fbm(bx_, by_, .2, 33) > .42)) * .30; ok = np.where((R.random(K) < pb) & (D > .2) & (dv2 > 2.6) & (dy2 > .1) & (tk > .02))[0]; bz = at(bx_, by_)
for i in ok: put(BUSH[R.integers(6)], bx_[i], by_[i], bz[i], R.uniform(.05, .15), R.uniform(.7, 1.2))
print('trees', round(time.time() - T0)); print('trees', len(keep), 'bushes', len(ok), 'buildings', len(taken), flush=True)
# ---------- your factory, the clear star: painted walls, solar roof, docks, cars, trees, lines on the yard
flat_ = lambda n, c, r=.6: M.__setitem__(n, mat(n, c, r)); flat_('fgreen', (.018, .115, .062)); flat_('line', (.62, .60, .54)); flat_('yline', (.70, .40, .03)); flat_('lawn', (.045, .110, .022), .95)
hx, hy, hz, sx_, sy_, hh = fx - .3, fy + .9, fz, 7.2, 3.9, 1.15; fr = hy - sy_ / 2; bw_ = sx_ / 7
cube(hx, fr - .012, hz, sx_ + .02, .03, .17, 'fgreen'); cube(hx, fr - .012, hz + .98, sx_ + .02, .03, .05, 'fgreen'); [cube(hx + s_ * (sx_ / 2 + .012), hy, hz, .03, sy_, .17, 'fgreen') for s_ in (-1, 1)]
for k in range(8): x_ = hx - sx_ / 2 + k * bw_; cube(x_, fr - .05, hz, .035, .035, hh, 'steel'); cube(x_, fr - .06, hz + hh - .05, .10, .08, .07, 'steel')
for k in range(7):   # solar panels and a yellow walkway on the slopes
    l = hx - sx_ / 2 + k * bw_; L_ = math.hypot(bw_, .62); T_ = Matrix.Translation((l, hy, hz + hh + .62)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Rotation(-math.atan2(.62, bw_), 4, 'X')
    if k in (1, 2, 4, 5):
        for u in np.arange(-1.62, 1.65, .36):
            for v in (.42, .72, 1.00): o = cube(0, 0, 0, .33, .27, .012, 'solar'); o.matrix_world = T_ @ Matrix.Translation((u, v, .025))
    o = cube(0, 0, 0, sy_, .055, .012, 'yline'); o.matrix_world = T_ @ Matrix.Translation((0, .15, .03))
for x_ in (hx - 2.9, hx + 2.85):   # ladders
    [cube(x_ + d, fr - .07, hz, .010, .010, hh + .12, 'yline') for d in (-.03, .03)]; [cube(x_, fr - .07, hz + z_, .06, .008, .008, 'yline') for z_ in np.arange(.08, hh, .08)]
# glass entrance on the front office
ex, ey = fx + .4, fy - 2.45 - .45; cube(ex, ey - .012, fz + .05, 1.1, .03, .72, 'curtain'); [cube(ex - .55 + .157 * i, ey - .03, fz + .05, .014, .02, .72, 'line') for i in range(8)]; cube(ex, ey - .03, fz + .40, 1.1, .02, .014, 'line'); cube(ex, ey - .16, fz + .80, 1.3, .34, .035, 'fgreen'); [cyl(ex + d, ey - .28, fz, .015, .8, 'line', 8) for d in (-.58, .58)]
[cube(ex + d, fy - 2.3, fz + .95, .26, .22, .15, 'steel') for d in (-.6, -.2, .25)]
# loading: marked bays, pallets, fork lifts, loaded flatbed
for i in range(8): cube(fx - 1.98 + .43 * i, fy - 3.28, fz + .02, .014, .62, .006, 'line')
for i in range(9): cube(fx - 4.75 + .33 * i, fy - 3.60, fz + .02, .010, .40, .006, 'line')
for i in range(8):
    if i != 5: car(fx - 4.58 + .33 * i, fy - 3.58, math.pi / 2, ('white', 'blue', 'grey', 'rust', 'dark')[i % 5])
for i in range(14): x_ = fx - 1.9 + .06 * i; cube(x_, fy - 3.80, fz + .03, .016, .13, .055, ('dark', 'blue', 'rust')[i % 3]); cube(x_, fy - 3.74, fz + .08, .03, .01, .02, 'steel')
cube(fx + .2, fr - .28, fz + .02, 6.4, .022, .006, 'yline'); cube(fx + .2, fr - .40, fz + .02, 6.4, .022, .006, 'yline')
for x_, y_, n_ in ((-1.4, -1.35, 5), (-1.05, -1.4, 3), (-.2, -1.32, 4), (2.05, -1.35, 5), (2.4, -1.95, 4), (4.2, -1.9, 6), (4.5, -1.9, 4)): [cube(fx + x_, fy + y_, fz + .02 + i * .052, .20, .17, .044, ('mari', 'wall3', 'steel')[(i + n_) % 3], R.uniform(-.06, .06)) for i in range(n_)]
def lift(x, y, a): q = loc_(x, y, a); cube(*q(0, 0), fz + .04, .22, .13, .10, 'yline', a); [cube(*q(d, e), fz + .14, .012, .012, .13, 'dark', a) for d in (-.08, .06) for e in (-.05, .05)]; cube(*q(-.01, 0), fz + .27, .17, .13, .012, 'dark', a); [cube(*q(.13, e), fz + .02, .012, .014, .34, 'steel', a) for e in (-.04, .04)]; cube(*q(.22, 0), fz + .10, .17, .15, .10, 'wall3', a)
lift(fx - .75, fy - 1.72, .5); lift(fx + 2.0, fy - 2.3, 2.4)
q_ = (fx + 3.6, fy - 3.35); cube(*q_, fz + .10, .95, .23, .03, 'dark'); cube(q_[0] + .56, q_[1], fz + .06, .17, .22, .22, 'mari'); cube(q_[0] + .648, q_[1], fz + .17, .006, .18, .08, 'pane'); [cube(q_[0] + d, q_[1] + e, fz + .02, .085, .03, .085, 'tank') for d in (-.36, -.25, .5) for e in (-.1, .1)]
for j in range(3):
    for i in range(5 - j): o = cyl(0, 0, 0, .02, .84, 'steel', 8); o.rotation_euler = (0, math.pi / 2, 0); o.location = (q_[0] - .45, q_[1] - .085 + .042 * i + .021 * j, fz + .15 + .036 * j)
# lawn, hedge and trees along the front wall and sides, tall yard lights
for a, b in ((-5.3, -1.15), (1.2, 5.3)): cube(fx + (a + b) / 2, fy - 3.93, fz + .01, b - a, .10, .02, 'lawn'); [put(BUSH[i % 6], x_, fy - 3.93, fz + .02, .085, .9) for i, x_ in enumerate(np.arange(fx + a, fx + b, .13))]
for i, x_ in enumerate((-5.25, -4.1, -2.9, -1.75, 1.75, 2.9, 4.05, 5.2)): put(TALL[i % 4] if i % 2 else BROAD[i], fx + x_, fy - 4.32, fz, .30)
for i, y_ in enumerate((-1.2, .1, 1.3, 2.6)): put(PALM[i], fx + 5.3, fy + y_, fz, .30)
for x_, y_ in ((-5.35, -3.7), (5.35, -3.7), (-1.6, -1.5), (2.6, -2.9)): cyl(fx + x_, fy + y_, fz, .018, 1.25, 'steel', 8, .012); cube(fx + x_, fy + y_, fz + 1.24, .22, .06, .035, 'line')
print('factory done', flush=True)
np.savez(OUT + '/land.npz', Z=Z, **{'r_' + k: spline(v)[::3] for k, v in ROADS.items()})
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/valley.blend', compress=False)
