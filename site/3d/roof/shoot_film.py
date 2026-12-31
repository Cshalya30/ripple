"""The stretch of the flight that goes into the factory: leaves the film at one frame, dips in, the roof lifts off, holds, and meets the film again a few frames later.
blender -b renders/valley2/valley.blend -P roof/shoot_film.py -- <out> <w> <h> <samples> <wide|tall> <film|depth> [only: 3,8-20]
film draws the pictures (NNN.png). depth writes how far everything is (NNN.npz) and where every place and label is (NNN.json). Never saves the valley."""
import bpy, os, sys, math, json, pathlib, ctypes, numpy as np
from mathutils import Vector as V, Matrix
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index('--') + 1:]; DEST, WW, HH, NN, KIND, MODE = A[:6]; HERE = pathlib.Path(__file__).resolve().parent; SCR = HERE.parent / 'scripts'; pathlib.Path(DEST).mkdir(parents=True, exist_ok=True); TALL = KIND == 'tall'
# frames of the old film: it leaves at OUT0 and meets again at IN0; GO in, HOLD inside, BACK out
OLD, OUT0, IN0 = (48, 25, 28) if TALL else (96, 50, 56); GO, HOLD, BACK = (22, 8, 16) if TALL else (24, 11, 20); LAST = GO + HOLD + BACK
only = [i for p in (A[6].split(',') if len(A) > 6 else [f'1-{LAST - 1}']) for i in (range(int(p.split('-')[0]), int(p.split('-')[1]) + 1) if '-' in p else [int(p)])]
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [DEST, WW, HH, NN, str(OLD)]; exec(compile((SCR / 'shoot_flight.py').read_text().replace('__file__', repr(str(SCR / 'shoot_flight.py'))).split('S.render.use_persistent_data')[0], 'flight', 'exec'))
U, XY = 1 / 7., .985; fx, fy = FAC; hx, hy = fx - .3, fy + .9; fz = float(at(fx, fy)); LIFT = .10; W3 = lambda x, y, z=0: V((hx + x * U * XY, hy + y * U * XY, fz + LIFT + z * U))
bpy.context.view_layer.update()
def bounds(o): p = [o.matrix_world @ V(c) for c in o.bound_box]; return [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]
# ---------- which part of the old factory each piece belongs to: roof bays 0-6, walls, small things outside that change
G = {k: [] for k in (*range(7), 'walls', 'old', 'new')}; TOPZ = fz + 1.15
for o in list(S.objects):
    if o.type != 'MESH' or o.name.startswith(('land', 'road')): continue
    lo, hi = bounds(o); c = [(a + b) / 2 for a, b in zip(lo, hi)]; big = max(hi[0] - lo[0], hi[1] - lo[1]); nme = o.name.split('.')[0]
    if big < 9 and abs(c[0] - hx) < 4.02 and abs(c[1] - hy) < 2.37 and lo[0] > hx - 4.5 and hi[0] < hx + 4.5 and lo[1] > hy - 2.75 and hi[1] < hy + 2.75:
        if nme in ('car', 'l'): G['old'].append(o)
        elif lo[2] > TOPZ - .08 and hi[0] - lo[0] < 2: G[max(0, min(6, int((c[0] - hx + 3.6 + (.02 if hi[0] - lo[0] < .1 else 0)) / 7.2 * 7)))].append(o)
        else: G['walls'].append(o)
        continue
    if big < .3 and hi[2] - lo[2] > .3 and hx - 3.9 < lo[0] and hi[0] < hx + 4.3 and hy + 1.6 < lo[1] and hi[1] < hy + 3.4 and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('mari', 'steel', 'conc', 'grey'): G['walls'].append(o); continue
    if big > 1.2: continue
    if (abs(c[0] + 1.1) < .95 and abs(c[1] - 2.55) < .45 and lo[2] > fz + .93) or (abs(c[0] + 2.25) < .42 and abs(c[1] - 3.24) < .34 and hi[2] < fz + .6 and hi[2] - lo[2] > .015) or (math.hypot(c[0] + 3.12, c[1] - 3.5) < .32 and hi[2] > fz + .5) or (big < .4 and hi[2] < fz + .5 and hi[2] - lo[2] > .012 and min(math.hypot(c[0] - .83, c[1] - 2.97), math.hypot(c[0] - 2.6, c[1] - 3.08)) < .2): G['old'].append(o)
taken = {id(o) for v in G.values() for o in v}
for i, o in enumerate(sorted((o for o in S.objects if o.name.startswith('road')), key=lambda o: o.name)): o.location.z += i * .0012   # two roads at one height fight and turn black
for i, o in enumerate(o for o in S.objects if o.type == 'MESH' and o.name.split('.')[0] == 'b' and id(o) not in taken and (o.matrix_world.translation.xy - V((hx, hy))).length < 11): o.location += V((((i * 7) % 11) * .00013, ((i * 5) % 13) * .00011, ((i * 3) % 17) * .00013))
for o in G['walls']:   # the old factory was a solid block: open it at the top so the inside shows as the walls sink
    lo, hi = bounds(o)
    if hi[0] - lo[0] > 6.5 and hi[1] - lo[1] > 3.5:
        me = o.data.copy(); o.data = me; import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[f for f in b.faces if abs(f.normal.z) > .7], context='FACES'); b.to_mesh(me); b.free()
with bpy.data.libraries.load(str(HERE / 'hall.blend')) as (a, b): b.collections = ['ROOFOFF']
col = b.collections[0]; S.collection.children.link(col); ground = bpy.data.objects.new('hall', None); C.objects.link(ground); ground.location = (hx, hy, fz + LIFT); ground.scale = (U * XY, U * XY, U); yard = bpy.data.objects.new('yard', None); C.objects.link(yard); yard.location = (hx, hy, fz + LIFT); yard.scale = (U,) * 3
for o in col.objects:
    if o.parent is None:
        if o.location.y < -15: o.parent = yard; G['new'].append(o)
        else: o.parent = ground
bpy.context.view_layer.update(); print('done parts', {k: len(v) for k, v in G.items()}, flush=True)
# ---------- every group gets its own copies of its materials with one dial for how solid it is, and one handle that moves it
DIAL, GRIP = {}, {}
def solid(m, k):
    m = m.copy(); m.name += f'_{k}'
    if not m.use_nodes: return m, None
    nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
    if not out or not out.inputs['Surface'].links: return m, None
    was = out.inputs['Surface'].links[0].from_socket; mix, clear, v = [nt.nodes.new(n) for n in ('ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeValue')]; nt.links.new(v.outputs[0], mix.inputs[0]); nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(was, mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs['Surface']); return m, v
for k, obs in G.items():
    DIAL[k] = []; made = {}; e = bpy.data.objects.new(f'grip_{k}', None); C.objects.link(e); GRIP[k] = e
    for o in obs:
        for s in o.material_slots:
            if not s.material: continue
            if s.material.name not in made: nm, v = solid(s.material, k); made[s.material.name] = nm; DIAL[k] += [v] if v else []
            nm = made[s.material.name]; s.link = 'OBJECT'; s.material = nm
        if k != 'new': w_ = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_world = w_
yard.parent = GRIP['new']
# ---------- the way in and out
smooth = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(max(0, min(1, x)))
def film(f): t = f / (OLD - 1); l = spline(t, [k[1] for k in K]); a = spline(t, [k[2] for k in K]); l[2] = max(l[2], float(at(l[0], l[1])) + 5); return np.array([*l, *a, spline(t, [(k[3],) for k in K])[0]])
def still(loc, aim, lens): return np.array([*W3(*loc), *W3(*aim), lens])
P0, P1 = (still((-62, -6.4, 62), (-3, .7, 0), 43), still((-60.4, -9.0, 60.6), (-2.6, .4, 0), 43.4)) if TALL else (still((-31, -60, 60), (1.6, .6, 0), 43.5), still((-28.2, -59.6, 58.6), (1.8, .4, 0), 43.9))
herm = lambda a, va, b, vb, u: (2*u**3 - 3*u**2 + 1) * a + (u**3 - 2*u**2 + u) * va + (3*u**2 - 2*u**3) * b + (u**3 - u**2) * vb
def pose(i):
    drift = (P1 - P0) / HOLD
    if i <= GO: return herm(film(OUT0), (film(OUT0 + .5) - film(OUT0 - .5)) * GO * .7, P0, drift * GO, i / GO)
    if i <= GO + HOLD: return P0 + drift * (i - GO)
    return herm(P1, drift * BACK, film(IN0), (film(IN0 + .5) - film(IN0 - .5)) * BACK, (i - GO - HOLD) / BACK)
q_ = GO / 24; r_ = BACK / 20; IN_, OUT_ = GO + HOLD, None
def lifted(i, k):   # 0 the roof is on, 1 it is gone
    j = {'walls': 3.5, 'old': 0, 'new': 0}.get(k, k); a = smooth((i - (11.5 + j * .95) * q_) / (8 * q_)); b = smooth((i - (GO + HOLD) - (1.2 + (6 - j if isinstance(k, int) else j) * .55) * r_) / (8.5 * r_)); return a * (1 - b)
def key(num, i):
    p = pose(i); co_.location = p[:3]; co_.rotation_quaternion = (V(p[3:6]) - V(p[:3])).to_track_quat('-Z', 'Y'); cam.lens = p[6]; co_.keyframe_insert('location', frame=num); co_.keyframe_insert('rotation_quaternion', frame=num); cam.keyframe_insert('lens', frame=num); any_ = 0
    for k, g in GRIP.items():
        u = lifted(i, k); any_ = max(any_, u); op = u if k == 'new' else (1 - max(0, min(1, (u - .45) / .45))) ** 1.6; gone = op < (.5 if MODE == 'depth' else .004)
        g.location = (0, 0, -60) if gone else (0, 0, 0) if k in ('old', 'new') else (0, 0, -1.05 * u) if k == 'walls' else (0, .25 * u, 1.75 * u); g.keyframe_insert('location', frame=num)
        for v in DIAL[k]: v.outputs[0].default_value = op; v.outputs[0].keyframe_insert('default_value', frame=num)
    ground.location.z = fz + LIFT - (0 if any_ > .0005 else 60); ground.keyframe_insert('location', frame=num); bpy.context.view_layer.update(); return p
S.render.use_persistent_data = True; co_.rotation_mode = 'QUATERNION'; q.angle = .016; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 24; cam.clip_start = .05
PIN = {'bar': (-17.0, -12.0, 1.2), 'machine': (2.2, -10.4, 2.3), 'late': (17.75, -6.2, .25)}; HALL = [(x, y, 0) for x in (-25, -15, -5, 5, 15, 25) for y in (-13.5, -4.5, 4.5, 13.5)]
def spots(i):
    f = lambda p, clear=True: (lambda v: [round(v.x, 5), round(1 - v.y, 5)] if v.z > .1 else None)(world_to_camera_view(S, co_, V(p)))
    P = {k: f((*v, float(at(*v)) + h)) for k, v, h in (('factory', (FAC[0], FAC[1] + .6), 1.8), ('buyer', BUY, 1.4), ('steel', STL, 1.5), ('bank', BNK, 2.1), ('order', ORD, 1.3))}
    return {'places': {**P, **{k: f(W3(*v)) for k, v in PIN.items()}}, 'routes': {**{k: [f((*p, float(at(*p)) + .06)) for p in land['r_' + k]] for k in ('buyer', 'steel', 'bank', 'order')}, 'hall': [f(W3(*p)) for p in HALL]}}
if MODE == 'film':
    TODO = [i for i in only if not os.path.exists(f'{DEST}/{i:03d}.png')]
    for num, i in enumerate(TODO, 1): key(num, i)
    if TODO:
        def saved(sc, *_): n = sc.frame_current; os.replace(f'{DEST}/tmp_{n:04d}.png', f'{DEST}/{TODO[n - 1]:03d}.png'); print('done', TODO[n - 1], flush=True)
        bpy.app.handlers.render_write.append(saved); S.frame_start, S.frame_end, S.frame_step = 1, len(TODO), 1; S.render.filepath = f'{DEST}/tmp_####'; bpy.ops.render.render(animation=True)
else:
    m = bpy.data.materials.new('far'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); c, k, e, o = [nt.nodes.new(n) for n in ('ShaderNodeCameraData', 'ShaderNodeMath', 'ShaderNodeEmission', 'ShaderNodeOutputMaterial')]; k.operation = 'MULTIPLY'; k.inputs[1].default_value = .005; nt.links.new(c.outputs['View Distance'], k.inputs[0]); nt.links.new(k.outputs[0], e.inputs['Strength']); e.inputs['Color'].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], o.inputs['Surface'])
    bpy.context.view_layer.material_override = m; S.render.film_transparent = True; S.cycles.use_denoising = False; S.cycles.max_bounces = 0; S.cycles.use_adaptive_sampling = False; S.view_settings.view_transform = 'Raw'; S.view_settings.look = 'None'; S.view_settings.exposure = 0; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '32'
    TODO = [i for i in only if not os.path.exists(f'{DEST}/{i:03d}.npz')]; info = {}
    for num, i in enumerate(TODO, 1): key(num, i); info[i] = (np.array(co_.matrix_world), cam.lens); json.dump(spots(i), open(f'{DEST}/{i:03d}.json', 'w'))
    if TODO: S.frame_start, S.frame_end, S.frame_step = 1, len(TODO), 1; S.render.filepath = f'{DEST}/tmp_####'; bpy.ops.render.render(animation=True)
    path = {r: np.array([(q0[0], q0[1], float(at(*q0)) + .10) for q0 in land['r_' + r]]) for r in ('buyer', 'steel', 'bank', 'order')}
    for num, i in enumerate(TODO, 1):
        tmp = f'{DEST}/tmp_{num:04d}.exr'; im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); p = p.reshape(h, w, 4)[::-1]; al = p[..., 3]; far = np.where(al > .01, p[..., 0] / np.maximum(al, .01) / .005, 400); seen = {}; mat, lens = info[i]; near = far[::2, ::2]; hh, ww = near.shape; wide = lens / 36 * max(w, h)
        for r, pts in path.items():
            v = pts - mat[:3, 3]; L = np.linalg.norm(v, axis=1); c = v @ mat[:3, :3]; x = (w / 2 + c[:, 0] / -c[:, 2] * wide) / 2; y = (h / 2 - c[:, 1] / -c[:, 2] * wide) / 2; out = []
            for a, b, z, l in zip(x, y, c[:, 2], L): a, b = (int(a), int(b)) if abs(a) < 1e6 and abs(b) < 1e6 else (-1, -1); out.append(9 if z > -.1 or not (0 <= a < ww and 0 <= b < hh) else float(np.median(near[max(0, b - 1):b + 2, max(0, a - 1):a + 2])) - l)
            seen['gap_' + r] = np.array(out, np.float16)
        np.savez_compressed(f'{DEST}/{i:03d}.npz', far=far[::2, ::2].astype(np.float16), sky=((1 - al) * 255).clip(0, 255).astype(np.uint8), cam=mat, lens=lens, **seen); os.remove(tmp)
    print('done depth', len(TODO), flush=True)
