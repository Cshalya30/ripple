"""Building blocks for the roof-off factory: surfaces, bevelled solids and the machines. Everything is our own geometry, in metres."""
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix, Euler
RND = random.Random(11)
# ---------- surfaces
def node(nt, t, **k):
    n = nt.nodes.new(t); [setattr(n, a, b) for a, b in k.items()]; return n
def surf(name, col, rough=.5, metal=0., dirt=.25, scale=3., coat=0., emit=0., alpha=1., spec=.5):
    """Paint or metal with uneven colour and shine, so no two panels look the same."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit; return m
    tc = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; n1 = node(nt, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 7; n1.inputs['Roughness'].default_value = .65; nt.links.new(tc, n1.inputs['Vector'])
    r = node(nt, 'ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .35, .75, 1 + dirt * .25, 1 - dirt; nt.links.new(n1.outputs[0], r.inputs[0])
    oi = node(nt, 'ShaderNodeObjectInfo').outputs['Random']; ra = node(nt, 'ShaderNodeMapRange'); ra.inputs[3].default_value, ra.inputs[4].default_value = .90, 1.08; nt.links.new(oi, ra.inputs[0])
    mu = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(r.outputs[0], mu.inputs[0]); nt.links.new(ra.outputs[0], mu.inputs[1])
    h = node(nt, 'ShaderNodeHueSaturation'); h.inputs['Color'].default_value = (*col, 1); nt.links.new(mu.outputs[0], h.inputs['Value']); nt.links.new(h.outputs[0], b.inputs['Base Color'])
    q = node(nt, 'ShaderNodeMapRange'); q.inputs[3].default_value, q.inputs[4].default_value = max(rough - .10, .04), min(rough + .16, 1); nt.links.new(n1.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs['Roughness'])
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    return m
def screen(name, a, c):
    """A lit machine display: dark with a few bars and lines, no readable text."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .2; co = node(nt, 'ShaderNodeTexCoord').outputs['Generated']
    br = node(nt, 'ShaderNodeTexBrick'); br.inputs['Color1'].default_value = (*c, 1); br.inputs['Color2'].default_value = (*a, 1); br.inputs['Mortar'].default_value = (.01, .015, .02, 1); br.inputs['Scale'].default_value = 5; br.inputs['Mortar Size'].default_value = .03; nt.links.new(co, br.inputs['Vector'])
    b.inputs['Base Color'].default_value = (.01, .012, .015, 1); nt.links.new(br.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9; return m
def glass(name, col=(.80, .90, .88), a=.16):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; out = nt.nodes['Material Output']; g = node(nt, 'ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .04; t = node(nt, 'ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*col, 1); mx = node(nt, 'ShaderNodeMixShader'); f = node(nt, 'ShaderNodeLayerWeight'); f.inputs[0].default_value = .12; ad = node(nt, 'ShaderNodeMath', operation='ADD'); ad.inputs[1].default_value = a * .3
    nt.links.new(f.outputs['Facing'], ad.inputs[0]); nt.links.new(ad.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); return m
M = {}
def materials():
    M.update(mslate=surf('r_mslate', (.060, .075, .090), .42, dirt=.12), mblue=surf('r_mblue', (.19, .265, .315), .42, dirt=.14), solar=surf('r_solar', (.012, .028, .075), .16, dirt=.05, coat=.6), white=surf('r_white', (.45, .455, .44), .40, dirt=.14), cream=surf('r_cream', (.62, .58, .48), .45, dirt=.18), lgrey=surf('r_lgrey', (.33, .34, .345), .45), grey=surf('r_grey', (.20, .21, .22), .5), dark=surf('r_dark', (.035, .038, .042), .5), black=surf('r_black', (.012, .012, .013), .55),
      green=surf('r_green', (.018, .125, .070), .42, dirt=.2), mgreen=surf('r_mgreen', (.115, .215, .165), .45, dirt=.3), blue=surf('r_blue', (.030, .115, .255), .42), pblue=surf('r_pblue', (.035, .170, .430), .45, dirt=.12), teal=surf('r_teal', (.055, .195, .215), .45), yellow=surf('r_yellow', (.72, .42, .02), .42, dirt=.2), orange=surf('r_orange', (.62, .19, .02), .45, dirt=.2),
      steel=surf('r_steel', (.56, .57, .58), .30, .92, .18), bar=surf('r_bar', (.33, .33, .34), .34, .88, .35, 1.4), dsteel=surf('r_dsteel', (.17, .165, .16), .45, .7, .4), rusty=surf('r_rusty', (.25, .13, .08), .7, .35, .5, 5), sheet=surf('r_sheet', (.50, .52, .53), .26, .95, .22, 1.2), brass=surf('r_brass', (.62, .45, .18), .3, .9),
      wood=surf('r_wood', (.42, .27, .14), .75, dirt=.4, scale=7), ply=surf('r_ply', (.40, .285, .165), .6, dirt=.2), rubber=surf('r_rubber', (.02, .02, .021), .8), paper=surf('r_paper', (.60, .59, .55), .8, dirt=.05), pane=surf('r_pane', (.020, .032, .038), .06, coat=.6, dirt=.05), alu=surf('r_alu', (.60, .62, .62), .35, .75, .1), wall=surf('r_wall', (.45, .44, .41), .75, dirt=.12, scale=.7), cap=surf('r_cap', (.54, .53, .50), .7, dirt=.03),
      scrg=screen('r_scrg', (.02, .22, .12), (.15, .55, .35)), scrb=screen('r_scrb', (.03, .10, .22), (.25, .45, .65)), lampg=surf('r_lampg', (.03, .75, .25), emit=2.2), lampa=surf('r_lampa', (1., .42, .02), emit=5.), lampoff=surf('r_lampoff', (.10, .045, .012), .3), lampgo=surf('r_lampgo', (.012, .07, .03), .3), glass=glass('r_glass'), tape=surf('r_tape', (.74, .47, .02), .6, dirt=.35, scale=2), mat_=surf('r_mat', (.03, .031, .033), .9))
    return M
# ---------- solids, gathered into one mesh per thing
class Kit:
    def __init__(s): s.b = bmesh.new(); s.m = []; s.T = Matrix()
    def mi(s, m):
        if m not in s.m: s.m.append(m)
        return s.m.index(m)
    def _take(s, b2, m, T, smooth=False):
        i = s.mi(m); mp = {v: s.b.verts.new(s.T @ T @ v.co) for v in b2.verts}
        for f in b2.faces:
            try: g = s.b.faces.new([mp[v] for v in f.verts]); g.material_index = i; g.smooth = smooth and len(f.verts) == 4
            except ValueError: pass
        b2.free()
    def box(s, x, y, z, sx, sy, sz, m, bev=.012, rx=0, ry=0, rz=0):
        """centre x, y; bottom z; turned about its own centre"""
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(sx, sy, sz), verts=b.verts); bv = min(bev, min(sx, sy, sz) * .3)
        if bv > .003: bmesh.ops.bevel(b, geom=b.edges[:], offset=bv, segments=1, affect='EDGES', profile=.5)
        s._take(b, m, Matrix.Translation((x, y, z + sz / 2)) @ Euler((rx, ry, rz)).to_matrix().to_4x4()); return s
    def rod(s, p, q, r, m, n=14, r2=None):
        p, q = V(p), V(q); d = q - p; b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length); s._take(b, m, Matrix.Translation((p + q) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), True); return s
    def cyl(s, x, y, z, r, h, m, n=18, r2=None): return s.rod((x, y, z), (x, y, z + h), r, m, n, r2)
    def pipe(s, pts, r, m, n=8):
        for a, b in zip(pts[:-1], pts[1:]): s.rod(a, b, r, m, n)
        return s
    def ext(s, prof, x0, x1, m, bev=.014):
        """a side outline (y, z) pulled along x"""
        b = bmesh.new(); f = b.faces.new([b.verts.new((x0, *p)) for p in prof]); r = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(x1 - x0, 0, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if bev: bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=1, affect='EDGES', profile=.5)
        s._take(b, m, Matrix()); return s
    def data(s, name):
        me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(s.b, faces=s.b.faces); s.b.to_mesh(me); s.b.free(); [me.materials.append(M[k]) for k in s.m]; return me
LIB = {}
def make(name, fn, *a, **k):
    """build once, reuse as copies that share the mesh"""
    key = (name, a, tuple(sorted(k.items())))
    if key not in LIB: q = Kit(); fn(q, *a, **k); LIB[key] = q.data('R_' + name)
    return LIB[key]
def put(coll, me, x, y, rot=0, z=0, s=1.):
    o = bpy.data.objects.new(me.name, me); coll.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rot); o.scale = (s,) * 3; return o
# ---------- small things shared by the machines
def tower(k, x, y, z, state='run', h=.42):
    k.cyl(x, y, z, .022, h, 'alu', 8)
    for i, c in enumerate(('lampgo' if state != 'run' else 'lampg', 'lampa' if state == 'wait' else 'lampoff', 'lgrey')): k.cyl(x, y, z + h + i * .085, .052, .08, c, 12)
    k.cyl(x, y, z + h + .255, .054, .02, 'dark', 12)
def pendant(k, x, y, z, on=True, w=.52, h=.62, rz=0, scr='scrg'):
    """a control panel facing the person at -y"""
    k.box(x, y, z, w, .16, h, 'lgrey', rx=-.16, rz=rz); k.box(x, y - .088, z + h * .46, w * .74, .012, h * .40, scr if on else 'pane', .002, rx=-.16, rz=rz); k.box(x, y - .10, z + .05, w * .80, .03, h * .26, 'dark', .004, rx=-.16, rz=rz)
    for i in range(5): k.box(x - w * .30 + i * w * .15, y - .122, z + .10, .035, .012, .035, 'lgrey' if i % 2 else 'white', .002, rx=-.16)
    k.cyl(x + w * .36, y - .13, z + .16, .03, .03, 'orange', 10)
def feet(k, w, d, n=3, m='dark'):
    for i in range(n):
        for y in (-1, 1): k.cyl(-w / 2 + w * i / (n - 1), y * d / 2, 0, .05, .09, m, 10)
# ---------- machines. Front is -y.
def cnc_lathe(k, state='run', acc='green'):
    L = 3.3; feet(k, L - .4, 1.3); k.box(0, .05, .08, L, 1.55, .22, 'dark', .02); k.ext([(-.78, .28), (-.86, .36), (-.86, .98), (-.52, 1.74), (-.40, 1.82), (.72, 1.82), (.82, 1.72), (.82, .28)], -L / 2, L / 2, 'white', .03)
    k.box(-L / 2 + .30, -.02, .34, .62, 1.72, 1.36, 'mslate', .03); k.box(0, -.868, .40, L - .06, .02, .10, acc, .004)
    sl = -math.atan2(.34, .76)   # the sloping door with its window
    k.box(-.20, -.715, .92, 1.62, .05, .86, 'mslate', .02, rx=sl); k.box(-.20, -.742, 1.04, 1.18, .03, .56, 'pane', .01, rx=sl); k.rod((.52, -.86, 1.02), (.52, -.62, 1.58), .022, 'steel'); k.box(-.2, -.88, .93, 2.2, .05, .04, 'steel', .005)
    k.box(1.27, -.78, .98, .62, .10, .78, 'mslate', .02, rx=-.38); k.box(1.27, -.852, 1.33, .46, .02, .32, 'scrg' if state == 'run' else 'pane', .003, rx=-.38); k.box(1.27, -.90, 1.05, .50, .03, .22, 'dark', .004, rx=-.38)
    for i in range(6): k.box(1.08 + .075 * i, -.93, 1.09 + (i % 2) * .08, .038, .015, .038, ('white', 'lgrey', 'yellow')[i % 3], .003, rx=-.38)
    k.box(.10, .42, 1.82, 1.0, .55, .24, 'lgrey', .03); [k.box(.10, .14, 1.86 + .05 * i, .84, .01, .02, 'dark', 0) for i in range(4)]; k.cyl(-.95, .35, 1.82, .17, .34, 'alu', 18); k.pipe([(-.95, .35, 2.14), (-.95, .60, 2.26), (-.2, .62, 2.16)], .045, 'dark'); seams(k, L, -.38, .70, 1.819, .82); k.box(-L / 2 - .002, .1, .5, .006, .9, .8, 'lgrey', 0); k.box(-L / 2 - .006, .35, .85, .006, .16, .05, 'dark', 0); k.box(1.1, .72, .5, .8, .30, 1.1, 'lgrey', .02); k.box(1.1, .88, .8, .3, .02, .4, 'dark', .004)
    k.ext([(-.18, .16), (.18, .16), (.18, .44), (-.18, .44)], -L / 2 - .72, -L / 2 + .1, 'lgrey', .02); k.box(-L / 2 - .80, 0, .42, .34, .40, .72, 'lgrey', .02, ry=-.55); k.box(-L / 2 - 1.12, 0, .0, .55, .66, .52, 'dsteel', .015); k.box(-L / 2 - 1.12, 0, .46, .48, .58, .08, 'steel', .03); tower(k, L / 2 - .25, .55, 1.80, state)
def seams(k, L, y0, y1, z, step):
    [k.box(-L / 2 + step * (i + 1), (y0 + y1) / 2, z, .012, y1 - y0, .004, 'grey', 0) for i in range(int(L / step) - 1)]
def vmc(k, state='run', acc='green'):
    feet(k, 2.0, 1.8); k.box(0, .15, .08, 2.5, 2.1, .30, 'dark', .02); k.box(0, 0, .36, 2.6, 1.9, 1.74, 'mblue', .04); k.box(0, .80, .36, 1.5, .95, 2.45, 'mslate', .04); k.box(0, .62, 2.12, .86, .74, .62, 'white', .03); k.cyl(0, .55, 2.74, .20, .36, 'dark', 18)
    for s in (-1, 1): k.box(s * .44 - .16, -.965, .92, .84, .05, 1.05, 'white', .02); k.box(s * .44 - .16, -.995, 1.12, .60, .02, .66, 'pane', .01); k.rod((s * .10 - .16, -1.03, 1.1), (s * .10 - .16, -1.03, 1.75), .018, 'steel')
    k.box(-.16, -.97, .42, 1.76, .02, .10, acc, .004); k.box(-.16, -.97, .62, 1.76, .02, .02, 'grey', 0); k.rod((1.12, -.92, 2.02), (1.12, -1.18, 2.02), .035, 'lgrey'); k.rod((1.12, -1.15, 1.85), (1.12, -1.15, 2.05), .035, 'lgrey'); pendant(k, 1.12, -1.16, 1.12, state == 'run', .50, .76)
    k.cyl(-1.02, .52, 1.62, .46, .30, 'grey', 28); [k.rod((-1.02 + .40 * math.cos(a * .5236), .52 + .40 * math.sin(a * .5236), 1.50), (-1.02 + .40 * math.cos(a * .5236), .52 + .40 * math.sin(a * .5236), 1.66), .045, 'steel', 8) for a in range(12)]
    k.box(-1.62, -.3, .06, .62, .95, .46, 'lgrey', .02); k.box(-1.62, -.3, .50, .54, .85, .03, 'dsteel', .004); k.box(.55, 1.42, .1, 1.1, .5, 1.6, 'lgrey', .02); [k.box(.55, 1.68, 1.1 + i * .06, .7, .01, .025, 'dark', 0) for i in range(6)]; tower(k, .95, .45, 2.08, state)
def lathe(k, state='run'):
    k.box(-1.0, 0, 0, .72, .52, .62, 'mgreen', .03); k.box(.98, 0, 0, .56, .50, .62, 'mgreen', .03); k.box(0, .02, .52, 2.9, .78, .10, 'dsteel', .02); k.box(.25, 0, .66, 2.3, .34, .22, 'steel', .02); k.box(-1.02, .02, .62, .80, .56, .72, 'mgreen', .05); k.box(-1.02, -.27, .92, .5, .02, .30, 'grey', .005); [k.cyl(-1.18 + i * .18, -.30, 1.0 + (i % 2) * .13, .035, .05, 'black', 10) for i in range(3)]
    k.rod((-.62, 0, 1.08), (-.44, 0, 1.08), .17, 'steel', 22); k.rod((-.44, 0, 1.08), (.52, 0, 1.08), .045, 'bar', 14); k.box(-.05, -.04, .88, .46, .62, .10, 'mgreen', .02); k.box(-.05, -.12, .98, .22, .26, .14, 'steel', .02); k.box(-.05, -.32, .62, .44, .12, .26, 'mgreen', .02); k.rod((-.05, -.38, .74), (-.05, -.46, .74), .085, 'steel', 16)
    k.box(.98, 0, .88, .40, .28, .30, 'mgreen', .03); k.rod((.78, 0, 1.08), (.54, 0, 1.08), .035, 'steel'); k.rod((1.18, 0, 1.08), (1.26, 0, 1.08), .10, 'steel', 16); k.box(0, .43, .62, 2.6, .03, .55, 'mgreen', .006); k.pipe([(-.9, .2, 1.34), (-.6, .15, 1.75), (-.2, -.02, 1.66)], .018, 'dark'); k.cyl(-.2, -.02, 1.56, .07, .12, 'white', 12, .04)
def press(k, col='teal', state='run'):
    k.box(0, 0, 0, 1.30, 1.55, .16, 'dark', .02)
    for s in (-1, 1): k.ext([(-.70, .16), (-.70, .92), (-.22, 1.02), (-.22, 1.70), (-.70, 1.80), (-.70, 2.66), (-.50, 2.86), (.62, 2.86), (.72, 2.66), (.72, .16)], s * .50 - .07, s * .50 + .07, col, .02)
    k.box(0, .40, .16, .90, .60, 2.66, col, .02); k.box(0, -.46, .80, 1.24, .92, .16, 'steel', .02); k.box(0, -.52, .96, .62, .46, .14, 'dsteel', .015); k.box(0, -.52, 1.36, .58, .42, .12, 'dsteel', .015); k.box(0, -.44, 1.48, .74, .50, .48, 'steel', .02); k.box(0, -.50, 1.96, .90, .52, .74, col, .04); k.box(0, -.765, 2.12, .60, .02, .40, 'yellow', .005)
    k.rod((.60, .30, 2.30), (.80, .30, 2.30), .62, 'yellow', 36); k.rod((.80, .30, 2.30), (.86, .30, 2.30), .22, 'dark', 20); k.box(-.78, .30, 1.4, .34, .34, .62, 'dark', .04)
    for s in (-1, 1): k.box(s * .66, -.62, .96, .03, .60, .92, 'yellow', .005); k.rod((s * .52, -.98, 0), (s * .52, -.98, .98), .03, 'lgrey'); k.box(s * .52, -1.0, .98, .16, .16, .12, 'yellow', .02); k.cyl(s * .52, -1.0, 1.10, .045, .04, 'green', 12)
    pendant(k, .92, -.55, 1.25, state == 'run', .36, .50); k.rod((.72, -.5, 1.6), (.92, -.5, 1.6), .03, 'lgrey'); tower(k, -.4, .3, 2.86, state, .2)
def brake(k):
    w = 3.4; k.box(0, .1, 0, w, 1.5, .14, 'dark', .02)
    for s in (-1, 1): k.ext([(-.62, .14), (-.62, .80), (-.30, .90), (-.30, 1.32), (-.70, 1.44), (-.70, 2.30), (.70, 2.45), (.78, .14)], s * (w / 2 - .10) - .09, s * (w / 2 - .10) + .09, 'blue', .02); k.cyl(s * (w / 2 - .34), -.20, 2.18, .17, .52, 'steel', 20)
    k.box(0, -.28, .14, w - .4, .16, .76, 'white', .02); k.box(0, -.28, .90, w - .5, .07, .13, 'steel', .008); k.box(0, -.32, 1.26, w - .4, .14, 1.02, 'white', .02); k.box(0, -.32, 1.10, w - .5, .04, .18, 'steel', .008); k.box(0, .45, .14, w - .5, .5, .9, 'grey', .02); k.box(0, -.40, 1.72, 1.4, .02, .22, 'blue', .004); k.box(.6, -.74, .99, 1.3, .94, .008, 'sheet', 0, rx=-.05)
    k.rod((w / 2 + .05, -.3, 2.2), (w / 2 + .05, -1.05, 2.2), .035, 'lgrey'); k.rod((w / 2 + .05, -1.0, 1.75), (w / 2 + .05, -1.0, 2.22), .03, 'lgrey'); pendant(k, w / 2 + .05, -1.02, 1.12, True, .48, .62, scr='scrb'); [k.box(i, -.80, .72, .10, .75, .06, 'dsteel', .01) for i in (-1.1, 1.1)]; k.box(0, -.95, 0, .34, .22, .12, 'yellow', .02)
def laser(k):
    k.box(-1.1, 0, .06, 4.2, 2.5, .34, 'dark', .02); k.box(-1.1, 0, .38, 4.2, 2.5, 1.62, 'white', .05); k.box(-1.1, -1.26, .55, 4.0, .02, .16, 'green', .004)
    for i in (-2.0, -.4): k.box(i, -1.27, .82, 1.35, .04, .98, 'lgrey', .02); k.box(i, -1.295, 1.0, 1.05, .02, .58, 'pane', .01)
    k.box(-1.1, .1, 2.0, 1.5, .9, .30, 'lgrey', .03); [k.cyl(-1.45 + .7 * i, .1, 2.30, .22, .05, 'dark', 20) for i in range(2)]; k.box(2.7, 0, .30, 3.4, 2.1, .20, 'grey', .02)
    for i in range(24): k.box(1.10 + i * .14, 0, .50, .012, 1.9, .12, 'dsteel', 0)
    k.box(2.75, .02, .625, 3.0, 1.62, .006, 'sheet', 0); [k.box(2.0 + (i % 5) * .42, -.45 + (i // 5) * .42, .634, .26, .24, .004, 'dark', 0) for i in range(12)]; [k.cyl(1.2 + 3 * a, b * .95, 0, .05, .32, 'grey', 10) for a in (0, 1) for b in (-1, 1)]; pendant(k, 1.35, -1.45, 1.0, True, .55, .62, scr='scrb'); k.cyl(1.35, -1.42, 0, .05, 1.05, 'lgrey'); k.box(-3.7, .2, .06, .9, 1.4, 1.7, 'lgrey', .03); [k.box(-3.7, -.51, .4 + i * .09, .7, .01, .04, 'dark', 0) for i in range(8)]; tower(k, .8, .9, 2.0)
def saw(k, bars=True):
    k.box(0, 0, 0, 1.0, .85, .62, 'mgreen', .03); k.box(0, 0, .62, 1.1, .95, .05, 'dsteel', .01)
    k.box(0, .05, 1.02, .20, 1.75, .16, 'mgreen', .02, rx=.16); [k.rod((-.12, y, z), (.12, y, z), .34, 'mgreen', 26) for y, z in ((-.72, .98), (.78, 1.22))]; k.box(0, .05, .84, .03, 1.2, .05, 'steel', 0, rx=.16); k.box(-.32, .1, .67, .24, .5, .22, 'dsteel', .02); k.box(.42, .55, .66, .3, .3, .5, 'lgrey', .02); k.pipe([(.4, .5, 1.1), (.2, .3, 1.5), (0, .0, 1.2)], .02, 'dark')
    for s, n in ((-1, 9), (1, 6)):
        L = n * .32; [k.box(s * (.62 + L / 2), y, .52, L, .06, .12, 'mgreen', .01) for y in (-.32, .32)]; [k.rod((s * (.72 + i * .32), -.30, .62), (s * (.72 + i * .32), .30, .62), .045, 'steel', 12) for i in range(n)]; [k.box(s * (.9 + i * (L - .5)), y, 0, .07, .07, .54, 'mgreen', .01) for i in (0, 1) for y in (-.32, .32)]
    if bars: [k.rod((-3.6, -.18 + i * .10, .71), (.9, -.18 + i * .10, .71), .045, 'bar', 12) for i in range(4)]
def forklift(k, load=True):
    for x, y in ((.55, -.5), (.55, .5), (-.75, -.42), (-.75, .42)): r = .30 if x > 0 else .22; k.rod((x, y - .10, r), (x, y + .10, r), r, 'rubber', 24); k.rod((x, y - .115, r), (x, y + .115, r), r * .55, 'lgrey', 16)
    k.box(-.10, 0, .24, 1.75, .92, .36, 'yellow', .05); k.box(-.72, 0, .56, .66, 1.0, .58, 'yellow', .09); k.box(-1.02, 0, .24, .26, 1.02, .80, 'dark', .07); k.box(-.28, 0, .60, .50, .50, .14, 'black', .04); k.box(-.52, 0, .74, .12, .48, .50, 'black', .04); k.box(.32, 0, .60, .24, .70, .42, 'dark', .04); k.rod((.24, 0, 1.0), (.08, 0, 1.16), .02, 'dark'); k.rod((.05, 0, 1.13), (.09, 0, 1.18), .16, 'black', 20)
    for y in (-.44, .44): k.rod((.42, y, .6), (.18, y, 2.06), .028, 'dark'); k.rod((-.86, y, 1.05), (-.66, y, 2.06), .028, 'dark'); k.box(-.24, y, 2.04, .92, .05, .05, 'dark', .01)
    [k.box(-.62 + i * .19, 0, 2.05, .035, .90, .03, 'dark', 0) for i in range(5)]
    for y in (-.32, .32): k.box(.93, y, .08, .10, .08, 2.05, 'dark', .01); k.box(1.03, y * .6, .10, .05, .12, .72, 'black', .01); k.box(1.55, y * .8, .12, 1.08, .11, .045, 'black', .01)
    k.box(.93, 0, 2.06, .10, .74, .07, 'dark', .01); k.box(.93, 0, 1.05, .08, .66, .06, 'dark', .01); k.rod((.90, 0, .15), (.90, 0, 1.9), .035, 'steel')
def pallet(k, w=1.2, d=1.0, m='wood'):
    [k.box(x, 0, 0, .10, d, .09, m, .006) for x in (-w / 2 + .05, 0, w / 2 - .05)]; [k.box(0, -d / 2 + .06 + i * (d - .12) / 5, .09, w, .125, .024, m, .004) for i in range(6)]
def cage(k, fill='parts', seed=0):
    """a steel mesh bin on legs, filled with finished parts"""
    r = random.Random(seed); w, d, h = 1.2, .95, .72; c = ('pblue', 'green', 'lgrey', 'orange')[seed % 4]; [k.box(x * (w / 2 - .03), y * (d / 2 - .03), 0, .06, .06, h + .18, c, .006) for x in (-1, 1) for y in (-1, 1)]; k.box(0, 0, .14, w, d, .04, c, .006)
    for z in (.18, h * .6 + .1, h + .12): [k.box(0, y * (d / 2 - .02), z, w, .03, .04, c, .004) for y in (-1, 1)]; [k.box(x * (w / 2 - .02), 0, z, .03, d, .04, c, .004) for x in (-1, 1)]
    for i in range(9): [k.box(-w / 2 + (i + 1) * w / 10, y * (d / 2 - .02), .18, .012, .012, h - .06, c, 0) for y in (-1, 1)]
    for i in range(7): [k.box(x * (w / 2 - .02), -d / 2 + (i + 1) * d / 8, .18, .012, .012, h - .06, c, 0) for x in (-1, 1)]
    lv = .45 + .2 * r.random(); k.box(0, 0, .18, w - .12, d - .12, lv, 'dsteel', .02)
    for i in range(38):
        x, y, z = r.uniform(-.48, .48), r.uniform(-.36, .36), .18 + lv + r.uniform(-.02, .05); a = r.uniform(0, 3.14); dx, dy = math.cos(a) * .09, math.sin(a) * .09; k.rod((x - dx, y - dy, z), (x + dx, y + dy, z + r.uniform(-.03, .05)), r.choice((.035, .05, .06)), r.choice(('steel', 'bar', 'steel')), 10)
def stack(k, seed=0):
    """finished flanges and shafts strapped on a pallet"""
    r = random.Random(seed); pallet(k); kind = seed % 3
    if kind == 0:
        for a in range(4):
            for b in range(3): x, y = -.44 + a * .29, -.33 + b * .33; n = r.randint(4, 6); [k.cyl(x, y, .12 + i * .075, .135, .062, 'steel', 20) for i in range(n)]; k.cyl(x, y, .12 + n * .075, .055, .05, 'dsteel', 14)
    if kind == 1:
        for z in range(5): [k.rod((-.55, -.40 + i * .115 + (z % 2) * .05, .18 + z * .10), (.55, -.40 + i * .115 + (z % 2) * .05, .18 + z * .10), .05, r.choice(('steel', 'bar')), 12) for i in range(8 - z % 2)]
        [k.box(x, 0, .10, .03, .98, .56, 'dark', 0) for x in (-.35, .35)]
    if kind == 2:
        for z in range(3): [k.box(-.40 + a * .40, -.25 + b * .5, .12 + z * .22, .34, .42, .19, ('mgreen', 'teal', 'lgrey')[seed % 3 if seed < 6 else 1], .03) for a in range(3) for b in range(2)]; [k.cyl(-.40 + a * .40, -.25 + b * .5, .30 + z * .22, .08, .035, 'steel', 14) for a in range(3) for b in range(2)]
def crate(k, col='pblue', seed=0):
    """an open plastic tub with parts in it"""
    r = random.Random(seed); w, d, h = .58, .38, .24; k.box(0, 0, 0, w, d, .02, col, .004); [k.box(0, y * (d / 2 - .01), 0, w, .022, h, col, .004) for y in (-1, 1)]; [k.box(x * (w / 2 - .01), 0, 0, .022, d, h, col, .004) for x in (-1, 1)]; [k.box(0, y * d / 2, h - .035, w + .03, .02, .03, col, .004) for y in (-1, 1)]
    k.box(0, 0, .02, w - .05, d - .05, .10, 'dsteel', .01)
    for i in range(12): x, y = r.uniform(-.22, .22), r.uniform(-.13, .13); k.cyl(x, y, .11, r.uniform(.025, .05), r.uniform(.03, .08), r.choice(('steel', 'bar', 'brass')), 10)
def cantilever(k, L=9.6, bays=4, full=(1, 1, 0, 1), depth=1.25, seed=3):
    """a bar rack. A bay marked 0 stands empty"""
    r = random.Random(seed); w = L / bays
    for i in range(bays + 1):
        x = -L / 2 + i * w; k.box(x, depth * .42, 0, .16, .18, 2.7, 'blue', .012); k.box(x, 0, 0, .16, depth * 1.05, .14, 'blue', .012); [k.box(x, -.06, z, .10, depth * .86, .10, 'orange', .01) for z in (.72, 1.36, 2.0)]; [k.box(x, -depth * .47, z + .02, .10, .04, .17, 'orange', .008) for z in (.72, 1.36, 2.0)]
    for i in range(bays): k.box(-L / 2 + (i + .5) * w, depth * .42, 2.3, w, .05, .08, 'blue', 0); k.rod((-L / 2 + i * w, depth * .42, .3), (-L / 2 + (i + 1) * w, depth * .42, 2.2), .014, 'blue', 6)
    for i in range(bays):
        for j, z in enumerate((.14, .82, 1.46, 2.10)):
            if not full[i]: continue
            y = -depth * .42; rad = r.choice((.028, .038, .05, .062)); m = r.choice(('bar', 'bar', 'steel', 'rusty', 'dsteel')); n = int(depth * .74 / (rad * 2.05)); rows = r.randint(2, 4)
            for q in range(rows): [k.rod((-L / 2 + i * w + .02 + r.uniform(-.06, .06), y + rad + c * rad * 2.05 + (q % 2) * rad, z + rad + q * rad * 1.78), (-L / 2 + (i + 1) * w - .02 + r.uniform(-.06, .06), y + rad + c * rad * 2.05 + (q % 2) * rad, z + rad + q * rad * 1.78), rad, m, 8) for c in range(n - q % 2)]
def sheets(k, n=22, w=2.5, d=1.25, seed=0):
    r = random.Random(seed); [k.box(x, 0, 0, .10, d, .12, 'wood', .008) for x in (-w * .38, 0, w * .38)]
    for i in range(n): k.box(r.uniform(-.012, .012), r.uniform(-.012, .012), .12 + i * .017, w, d, .0145, 'sheet', 0)
    k.box(r.uniform(-.1, .1), .02, .12 + n * .017, w * .98, d * .98, .012, 'sheet', 0, rz=.02); [k.box(x, 0, .10, .035, d + .02, n * .017 + .06, 'dark', 0) for x in (-w * .28, w * .28)]
def rack(k, L=8.1, bays=3, lv=3, seed=1, gap=()):
    """pallet racking with finished parts. gap: places left empty"""
    r = random.Random(seed); w = L / bays; d = 1.05; H = 3.1
    for i in range(bays + 1):
        x = -L / 2 + i * w; [k.box(x, y * d / 2, 0, .09, .08, H, 'blue', .008) for y in (-1, 1)]; [k.rod((x, -d / 2, .3 + j * .55), (x, d / 2, .75 + j * .55), .015, 'blue', 6) for j in range(4)]; k.box(x, -d / 2 - .06, 0, .16, .05, .36, 'yellow', .008)
    for i in range(bays):
        for j in range(1, lv): [k.box(-L / 2 + (i + .5) * w, y * d / 2, j * 1.12 - .06, w - .09, .05, .11, 'orange', .008) for y in (-1, 1)]; k.box(-L / 2 + (i + .5) * w, 0, j * 1.12 + .03, w - .1, d - .1, .025, 'lgrey', 0)
        for j in range(lv):
            for a in (-1, 1):
                if (i, j, a) in gap: continue
                q = Kit(); (cage if r.random() < .5 else stack)(q, seed=r.randint(0, 11)); T = Matrix.Translation((-L / 2 + (i + .5) * w + a * w * .24, 0, j * 1.12 + .06)) @ Matrix.Rotation(r.uniform(-.04, .04), 4, 'Z') @ Matrix.Scale(.94, 4); mp = [k.mi(m) for m in q.m]; vm = {v: k.b.verts.new(k.T @ T @ v.co) for v in q.b.verts}
                for f in q.b.faces:
                    try: g = k.b.faces.new([vm[v] for v in f.verts]); g.material_index = mp[f.material_index]; g.smooth = f.smooth
                    except ValueError: pass
                q.b.free()
def bench(k, w=1.9, seed=0, board=True):
    r = random.Random(seed); d = .78; [k.box(x * (w / 2 - .05), y * (d / 2 - .05), 0, .06, .06, .86, 'lgrey', .008) for x in (-1, 1) for y in (-1, 1)]; k.box(0, 0, .86, w, d, .05, 'ply', .01); k.box(0, .02, .28, w - .1, d - .15, .03, 'lgrey', .005); k.box(w / 2 - .30, -.03, .50, .44, d - .12, .34, 'pblue', .015); [k.box(w / 2 - .30, -d / 2 + .02, .55 + i * .10, .36, .012, .075, 'lgrey', .003) for i in range(3)]
    if board:
        [k.box(x * (w / 2 - .04), d / 2 - .03, .9, .045, .045, 1.02, 'lgrey', .005) for x in (-1, 1)]; k.box(0, d / 2 - .02, 1.18, w - .1, .02, .66, 'lgrey', .004); k.box(0, d / 2 - .10, 1.90, w, .22, .05, 'white', .01); k.box(0, d / 2 - .10, 1.885, w - .2, .10, .015, 'cap', 0)
        for i in range(9): x = -w / 2 + .18 + i * (w - .36) / 8; h_ = r.uniform(.14, .34); k.box(x, d / 2 - .045, 1.76 - h_, r.choice((.02, .03, .05)), .015, h_, r.choice(('steel', 'black', 'orange', 'steel', 'pblue')), 0)
        for i in range(5): k.box(-w / 2 + .20 + i * .27, d / 2 - .16, .91, .22, .24, .14, ('pblue', 'yellow', 'pblue', 'green', 'pblue')[(i + seed) % 5], .01)
    for i in range(r.randint(5, 9)): x, y = r.uniform(-w / 2 + .2, w / 2 - .2), r.uniform(-.26, .06); k.cyl(x, y, .91, r.uniform(.03, .075), r.uniform(.03, .12), r.choice(('steel', 'steel', 'bar', 'dsteel', 'brass')), 14)
    k.box(r.uniform(-.4, .3), -.18, .91, .30, .21, .006, 'paper', 0, rz=r.uniform(-.4, .4)); k.box(r.uniform(-.7, -.4), -.05, .91, .34, .24, .15, ('mgreen', 'teal', 'lgrey')[seed % 3], .03)
def conveyor(k, L=10.):
    n = int(L / .16); [k.box(0, y, .62, L, .05, .12, 'lgrey', .008) for y in (-.34, .34)]; [k.rod((-L / 2 + (i + .5) * L / n, -.32, .71), (-L / 2 + (i + .5) * L / n, .32, .71), .035, 'steel', 10) for i in range(n)]
    for i in range(int(L / 2) + 1): x = -L / 2 + .1 + i * (L - .2) / int(L / 2); [k.box(x, y, 0, .06, .06, .64, 'lgrey', .008) for y in (-.34, .34)]; k.box(x, 0, .22, .05, .68, .05, 'lgrey', 0)
def unit(k, seed=0):
    """the thing the factory makes: a plain steel housing, no particular trade"""
    c = ('mgreen', 'mgreen', 'teal')[seed % 3]; k.box(0, 0, 0, .46, .34, .06, 'dsteel', .01); k.box(0, 0, .06, .36, .28, .22, c, .04); k.rod((.17, 0, .18), (.30, 0, .18), .085, 'steel', 18); k.rod((.28, 0, .18), (.40, 0, .18), .03, 'steel', 12); k.cyl(-.05, 0, .28, .09, .05, 'steel', 18); [k.cyl(-.05 + a * .12, b * .10, .28, .016, .02, 'dsteel', 8) for a in (-1, 1) for b in (-1, 1)]
def booth(k, w=3.5, d=3.1, seed=0):
    """a welding bay: green screens, table, work, extraction arm"""
    for x in (-w / 2, w / 2): [k.box(x, -d / 2 + .05 + i * (d - .1), 0, .06, .06, 2.1, 'lgrey', .006) for i in (0, 1)]; k.box(x, 0, .22, .025, d - .1, 1.8, 'green', 0); k.box(x, 0, 2.05, .05, d, .05, 'lgrey', .005)
    k.box(0, .25, .78, 1.7, .95, .07, 'dsteel', .01); [k.box(a * .75, .25 + b * .38, 0, .08, .08, .78, 'grey', .008) for a in (-1, 1) for b in (-1, 1)]; [k.box(0, -.12 + i * .14, .855, 1.6, .03, .012, 'steel', 0) for i in range(6)]
    k.box(-.15, .3, .87, .9, .06, .06, 'bar', 0); k.box(-.15, .02, .87, .9, .06, .06, 'bar', 0); [k.box(-.57 + i * .42, .16, .87, .06, .34, .06, 'bar', 0) for i in range(3)]; k.pipe([(.2, d / 2 - .1, 2.5), (.2, 1.0, 2.45), (.05, .55, 1.95), (0, .4, 1.62)], .075, 'orange', 14); k.cyl(0, .4, 1.40, .24, .22, 'dark', 20, .09); k.box(-1.25, .85, 0, .50, .75, .78, ('teal', 'yellow', 'blue')[seed % 3], .04); k.box(-1.25, .465, .42, .40, .015, .26, 'dark', .003); [k.cyl(-1.38 + i * .24, 1.30, 0, .105, 1.36, ('dark', 'lgrey')[i % 2], 16) for i in range(2)]; [k.cyl(-1.38 + i * .24, 1.30, 1.36, .05, .14, 'steel', 12) for i in range(2)]
    k.pipe([(-1.0, .5, .5), (-.7, .1, .06), (-.3, -.5, .03), (.3, -.3, .05), (.5, .0, .85)], .018, 'black')
def finishing(k, w=5.2, d=3.4):
    """the paint bay: white panels, filter wall, glass front"""
    k.box(0, 0, 0, w, d, .06, 'lgrey', .01); k.box(0, d / 2 - .06, .06, w, .12, 2.7, 'white', .02); [k.box(-w / 2 + .5 + i * .86, d / 2 - .135, .45, .74, .03, 1.9, 'paper', .01) for i in range(6)]; [k.box(x * (w / 2 - .05), 0, .06, .10, d, 2.7, 'white', .02) for x in (-1, 1)]
    [k.box(-w / 2 + i * w / 4, -d / 2 + .04, .06, .08, .08, 2.7, 'alu', .008) for i in range(5)]; k.box(0, -d / 2 + .04, 2.70, w, .08, .08, 'alu', .008); [k.box(-w / 2 + (i + .5) * w / 4, -d / 2 + .04, .1, w / 4 - .1, .015, 2.6, 'glass', 0) for i in (0, 3)]
    k.rod((-w / 2 + .3, 0, 2.62), (w / 2 - .3, 0, 2.62), .035, 'yellow'); [k.rod((-1.8 + i * .6, 0, 2.6), (-1.8 + i * .6, 0, 1.9), .008, 'steel', 6) for i in range(7)]; [k.box(-1.8 + i * .6, 0, 1.42, .34, .22, .5, 'mgreen', .04) for i in range(7)]
def desk(k, seed=0):
    k.box(0, 0, .72, 1.5, .75, .035, 'ply', .008); [k.box(x * .70, 0, 0, .04, .68, .72, 'white', .006) for x in (-1, 1)]; k.box(.42, 0, .1, .4, .55, .58, 'white', .01); k.box(-.05, .12, .755, .22, .16, .012, 'dark', 0); k.rod((-.05, .14, .76), (-.05, .14, .95), .02, 'dark'); k.box(-.05, .13, .90, .58, .03, .35, 'dark', .006); k.box(-.05, .112, .92, .54, .008, .31, ('scrg', 'scrb')[seed % 2], 0); k.box(-.05, -.14, .755, .40, .13, .015, 'dark', .003); [k.box(.42 + i * .02, .1, .755 + i * .035, .24, .32, .03, ('green', 'paper', 'pblue')[i], .003) for i in range(3)]; k.box(-.52, -.05, .755, .22, .30, .012, 'paper', 0, rz=.2)
def chair(k):
    k.cyl(0, 0, 0, .28, .05, 'dark', 5); k.cyl(0, 0, .05, .03, .38, 'steel', 10); k.box(0, 0, .43, .48, .46, .08, 'grey', .03); k.box(0, .24, .55, .44, .07, .52, 'grey', .03)
def jack(k):
    [k.box(.35, y * .22, .08, 1.15, .16, .06, 'yellow', .01) for y in (-1, 1)]; k.box(-.30, 0, .08, .22, .50, .30, 'yellow', .03); k.rod((-.30, 0, .3), (-.62, 0, 1.15), .022, 'dark'); k.rod((-.62, -.18, 1.16), (-.62, .18, 1.16), .02, 'dark'); [k.rod((-.34, y - .03, .09), (-.34, y + .03, .09), .09, 'rubber', 14) for y in (-.1, .1)]
def jib(k, H=3.4, R=4.2):
    k.cyl(0, 0, 0, .34, .05, 'yellow', 24); k.cyl(0, 0, .05, .15, H, 'yellow', 20); k.box(R / 2 - .1, 0, H - .06, R, .12, .22, 'yellow', .01); k.rod((.05, 0, H - .7), (1.2, 0, H - .06), .05, 'yellow'); k.box(R * .72, 0, H - .30, .34, .24, .26, 'dark', .02); k.rod((R * .72, 0, H - .3), (R * .72, 0, 1.75), .010, 'dark', 6); k.box(R * .72, 0, 1.62, .10, .07, .15, 'yellow', .02); k.rod((R * .72, .12, H - .3), (R * .72, .12, 1.35), .008, 'dark', 6); k.box(R * .72, .12, 1.18, .07, .06, .2, 'yellow', .01)
def compressor(k):
    k.rod((-.8, 0, .62), (.8, 0, .62), .40, 'pblue', 28); [k.box(x, 0, 0, .10, .6, .3, 'dark', .01) for x in (-.5, .5)]; k.box(0, 0, 1.0, 1.0, .5, .06, 'dark', .01); k.box(-.25, 0, 1.06, .42, .40, .42, 'lgrey', .04); k.rod((.12, 0, 1.28), (.5, 0, 1.28), .17, 'dark', 20); k.rod((-.02, -.26, 1.26), (-.02, -.20, 1.26), .24, 'yellow', 24)
def shelf(k, w=2.0, d=.55, h=2.1, lv=5, seed=0):
    """open steel shelving full of tubs, tins and loose parts"""
    r = random.Random(seed); [k.box(x * (w / 2 - .02), y * (d / 2 - .02), 0, .045, .045, h, 'grey', .004) for x in (-1, 1) for y in (-1, 1)]
    for j in range(lv):
        z = .10 + j * (h - .15) / (lv - 1); k.box(0, 0, z, w, d, .03, 'lgrey', .004)
        if j == lv - 1 and r.random() < .5: continue
        x = -w / 2 + .06
        while x < w / 2 - .25:
            b = r.choice((.20, .26, .32)); hh = r.uniform(.14, .27); c = r.choice(('pblue', 'pblue', 'green', 'yellow', 'lgrey', 'dark'))
            if r.random() < .82: k.box(x + b / 2, -.02, z + .03, b - .02, d - .10, hh, c, .012); k.box(x + b / 2, -d / 2 + .055, z + .05 + hh * .3, b * .5, .008, hh * .3, 'paper', 0); k.box(x + b / 2, -.02, z + .03 + hh - .01, b - .06, d - .14, .02, r.choice(('dsteel', 'steel', 'bar')), 0)
            else: [k.cyl(x + .07 + i * .11, -.05, z + .03, .05, r.uniform(.12, .2), r.choice(('steel', 'mgreen', 'orange', 'white')), 14) for i in range(2)]
            x += b + r.uniform(0, .05)
def trolley(k, col='lgrey', seed=0):
    """a workshop trolley with parts and gauges on top"""
    r = random.Random(seed); w, d = .95, .58; [k.box(x * (w / 2 - .02), y * (d / 2 - .02), .12, .04, .04, .76, col, .006) for x in (-1, 1) for y in (-1, 1)]
    for z in (.18, .50, .84): k.box(0, 0, z, w, d, .03, col, .006); [k.box(0, y * d / 2, z, w, .015, .07, col, 0) for y in (-1, 1)]; [k.box(x * w / 2, 0, z, .015, d, .07, col, 0) for x in (-1, 1)]
    [k.rod((x * .40, y * .22 - .02, .06), (x * .40, y * .22 + .02, .06), .06, 'rubber', 12) for x in (-1, 1) for y in (-1, 1)]; k.rod((w / 2 + .08, -.22, .98), (w / 2 + .08, .22, .98), .014, 'steel', 8); [k.rod((w / 2, y, .90), (w / 2 + .08, y, .98), .012, 'steel', 6) for y in (-.22, .22)]
    for z in (.21, .53, .87):
        for i in range(r.randint(5, 9)): x, y = r.uniform(-.38, .38), r.uniform(-.2, .2); k.cyl(x, y, z, r.uniform(.03, .065), r.uniform(.03, .11), r.choice(('steel', 'steel', 'bar', 'dsteel')), 14)
    k.box(r.uniform(-.25, .25), 0, .87, .28, .18, .09, r.choice(('pblue', 'yellow', 'green')), .012)
def chest(k, col='pblue'):
    k.box(0, 0, .12, .72, .46, .82, col, .02); [k.box(0, -.236, .17 + i * .125, .66, .012, .105, 'lgrey', .004) for i in range(6)]; [k.box(0, -.25, .245 + i * .125, .52, .016, .014, 'steel', 0) for i in range(6)]; k.box(0, 0, .94, .74, .48, .025, 'black', .006); [k.rod((x * .28, y * .16 - .02, .06), (x * .28, y * .16 + .02, .06), .06, 'rubber', 12) for x in (-1, 1) for y in (-1, 1)]; k.box(-.1, .02, .965, .24, .10, .05, 'steel', .01); k.box(.2, .05, .965, .16, .22, .03, 'yellow', .01)
def drum(k, col='blue'):
    k.cyl(0, 0, 0, .285, .88, col, 32); [k.cyl(0, 0, z, .298, .025, col, 32) for z in (0, .28, .57, .855)]; k.cyl(0, 0, .872, .262, .012, 'dsteel', 28); k.cyl(.16, .05, .88, .03, .02, 'steel', 10); k.cyl(-.14, -.1, .88, .02, .02, 'steel', 10)
def bin_(k, col='green'):
    k.ext([(-.24, .06), (-.30, .92), (.30, .92), (.24, .06)], -.27, .27, col, .03); k.box(0, .0, .92, .62, .66, .07, col, .03); [k.rod((x - .03, .26, .08), (x + .03, .26, .08), .08, 'rubber', 14) for x in (-.24, .24)]; k.rod((-.24, .36, .95), (.24, .36, .95), .018, 'dark', 8)

def office_top(k, w=13.3, d=6.3):
    """what stands on a small office's flat roof: low wall, coolers, water tank, sun panels, pipes"""
    [k.box(0, y * (d / 2 - .11), 0, w, .22, .55, 'wall', .01) for y in (-1, 1)]; [k.box(x * (w / 2 - .11), 0, 0, .22, d - .46, .55, 'wall', .01) for x in (-1, 1)]; [k.box(0, y * (d / 2 - .11), .55, w + .1, .32, .06, 'cap', .01) for y in (-1, 1)]; [k.box(x * (w / 2 - .11), 0, .553, .32, d - .42, .06, 'cap', .01) for x in (-1, 1)]
    for i in range(3):
        x, y = -4.9 + i * 1.75, 1.75; k.box(x, y, .12, 1.15, .95, 1.0, 'lgrey', .03); k.cyl(x, y, 1.12, .40, .05, 'dark', 26); [k.box(x, y, 1.165, .8, .02, .012, 'steel', 0, rz=t * .785) for t in range(4)]; [k.box(x, y - .482, .24 + j * .085, 1.0, .012, .03, 'dark', 0) for j in range(9)]; [k.box(x + t * .4, y, 0, .10, .9, .12, 'dark', 0) for t in (-1, 1)]; k.rod((x + .5, y + .4, .3), (x + .5, y + 1.0, .3), .03, 'dark', 8)
    k.rod((-5.6, 2.72, .3), (1.8, 2.72, .3), .05, 'alu', 10)
    k.cyl(4.6, 1.7, .55, .78, 1.45, 'black', 32); [k.cyl(4.6, 1.7, .75 + i * .32, .80, .05, 'black', 32) for i in range(4)]; k.cyl(4.6, 1.7, 2.0, .62, .14, 'black', 28); k.cyl(4.6, 1.7, 2.14, .24, .08, 'dark', 20); [k.box(4.6 + a * .55, 1.7 + b * .55, 0, .10, .10, .55, 'grey', 0) for a in (-1, 1) for b in (-1, 1)]; k.box(4.6, 1.7, .47, 1.5, 1.5, .08, 'grey', .01); k.rod((3.8, 1.7, .6), (2.4, 1.7, .12), .03, 'pblue', 8)
    for i in range(6):
        for j in range(2): x, y = -4.9 + i * 1.12, -1.9 + j * 1.75; k.box(x, y, .42, 1.06, 1.62, .04, 'solar', .004, rx=.18); k.box(x, y, .405, 1.10, 1.66, .03, 'alu', .004, rx=.18); [k.box(x + t * .176, y, .443, .012, 1.6, .004, 'alu', 0, rx=.18) for t in (-1, 0, 1)]
    k.box(3.9, -1.5, 0, 2.6, 2.0, 1.9, 'wall', .02); k.box(3.9, -1.5, 1.9, 2.9, 2.3, .12, 'cap', .02); k.box(2.585, -1.5, .05, .03, .9, 1.7, 'mslate', .004)

def cupboard(k, w=.95, h=1.9, col='mslate'):
    k.box(0, 0, .06, w, .45, h, col, .012); k.box(0, 0, 0, w - .06, .39, .06, 'dark', 0); k.box(0, -.228, .10, .008, .006, h - .08, 'dark', 0); [k.box(s * .06, -.236, h * .5, .02, .02, .16, 'steel', .003) for s in (-1, 1)]; [k.box(s * w * .25, -.228, h * .86 + i * .035, w * .3, .006, .012, 'dark', 0) for s in (-1, 1) for i in range(3)]
    k.box(-.15, 0, h + .06, .4, .3, .16, 'pblue', .01); k.box(.25, .02, h + .06, .28, .3, .1, 'paper', .004)
