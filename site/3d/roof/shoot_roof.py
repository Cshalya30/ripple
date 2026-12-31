"""The valley with the factory's roof off. Opens the approved valley, never saves it: takes away the hall's shell, sets the inside in its place, draws stills.
blender -b renders/valley2/valley.blend -P roof/shoot_roof.py -- <out folder> <w> <h> <samples> <view,view>"""
import bpy, os, sys, math, json, pathlib, ctypes, numpy as np
from mathutils import Vector as V, Matrix
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index('--') + 1:]; DEST, WW, HH, NN, VIEWS = A[0], A[1], A[2], A[3], A[4].split(','); HERE = pathlib.Path(__file__).resolve().parent
src = (HERE.parent / 'scripts' / 'shoot_valley2.py').read_text().replace('bpy.ops.render.render(write_still=True)', ''); head, tail = src.split('def pr2', 1); tail = 'def pr2' + tail
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [f'{DEST}/r.png', WW, HH, NN]; exec(compile(head, 'shoot', 'exec')); cam.shift_x = cam.shift_y = 0
if 'bk_sign' not in bpy.data.materials: exec(compile((HERE.parent / 'scripts' / 'bank.py').read_text(), 'bank', 'exec'), {})
k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p; k32.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_ulong); k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)
U = 1 / 7.; fx, fy = FAC; hx, hy = fx - .3, fy + .9; fz = float(at(fx, fy)); LIFT = .10   # the hall in the valley: middle, ground, floor height
def bounds(o): p = [o.matrix_world @ V(c) for c in o.bound_box]; return [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]
gone = {}
for o in list(S.objects):
    if o.type != 'MESH': continue
    lo, hi = bounds(o); c = [(a + b) / 2 for a, b in zip(lo, hi)]; big = max(hi[0] - lo[0], hi[1] - lo[1])
    if big > 9: continue
    if abs(c[0] - hx) < 3.6 + .42 and abs(c[1] - hy) < 1.95 + .42 and lo[0] > hx - 4.5 and hi[0] < hx + 4.5 and lo[1] > hy - 2.75 and hi[1] < hy + 2.75: gone[o.name.split('.')[0]] = gone.get(o.name.split('.')[0], 0) + 1; bpy.data.objects.remove(o)
for o in list(S.objects):   # what hung on the back wall and the eaves
    if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.')[0] in ('mari', 'steel', 'conc', 'grey'):
        lo, hi = bounds(o)
        if hx - 3.9 < lo[0] and hi[0] < hx + 4.3 and hy + 1.6 < lo[1] and hi[1] < hy + 3.4 and hi[2] - lo[2] > .3 and hi[0] - lo[0] < .3: gone['post'] = gone.get('post', 0) + 1; bpy.data.objects.remove(o)
for o in list(S.objects):   # crude at this distance: the coolers on the office, the yard forklift, a lamp post that crosses the hall
    if o.type != 'MESH' or o.name.startswith(('land', 'road')): continue
    lo, hi = bounds(o); c = [(a + b) / 2 for a, b in zip(lo, hi)]; big = max(hi[0] - lo[0], hi[1] - lo[1])
    if big > 1.2: continue
    if (abs(c[0] + 1.1) < .95 and abs(c[1] - 2.55) < .45 and lo[2] > fz + .93) or (abs(c[0] + 2.25) < .42 and abs(c[1] - 3.24) < .34 and hi[2] < fz + .6 and hi[2] - lo[2] > .015) or (math.hypot(c[0] + 3.12, c[1] - 3.5) < .32 and hi[2] > fz + .5) or (big < .4 and hi[2] < fz + .5 and hi[2] - lo[2] > .012 and min(math.hypot(c[0] - .83, c[1] - 2.97), math.hypot(c[0] - 2.6, c[1] - 3.08)) < .2): gone['crude'] = gone.get('crude', 0) + 1; bpy.data.objects.remove(o)
for i, o in enumerate(sorted((o for o in S.objects if o.name.startswith('road')), key=lambda o: o.name)): o.location.z += i * .0012   # two roads at one height fight and turn black
for i, o in enumerate(o for o in S.objects if o.type == 'MESH' and o.name.split('.')[0] == 'b' and (o.matrix_world.translation.xy - V((hx, hy))).length < 11): o.location += V((((i * 7) % 11) * .00013, ((i * 5) % 13) * .00011, ((i * 3) % 17) * .00013))   # parts that meet exactly also turn black
print('done taken away', gone, flush=True)
with bpy.data.libraries.load(str(HERE / 'hall.blend')) as (a, b): b.collections = ['ROOFOFF']
root = bpy.data.objects.new('hall', None); C.objects.link(root); root.location = (hx, hy, fz + LIFT); root.scale = (U,) * 3; col = b.collections[0]; S.collection.children.link(col)
for o in col.objects:
    if o.parent is None: o.parent = root
bpy.context.view_layer.update()
q.angle = .022; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 24; S.render.use_persistent_data = True
W3 = lambda x, y, z=0: V((hx + x * U, hy + y * U, fz + LIFT + z * U))
# camera and aim in hall metres, lens
VW = {'wide': ((-31, -60, 60), (1.6, .6, 0), 43.5), 'phone': ((-62, -6.4, 62), (-3.0, .7, 0), 43)}
PIN = {'steel': (-17.0, -12.0, 1.2), 'machine': (2.2, -10.4, 2.3), 'order': (17.75, -6.2, .25), 'office': (20.9, 10, 1.5)}
for v in VIEWS:
    loc, aim, cam.lens = VW[v]; co_.location = W3(*loc); co_.rotation_euler = (W3(*aim) - W3(*loc)).to_track_quat('-Z', 'Y').to_euler(); cam.clip_start = .05; bpy.context.view_layer.update()
    OUT = f'{DEST}/{v}.png'; exec(compile(tail, 'shoot', 'exec'))
    json.dump({k: [round(t, 5) for t in ((lambda p: (p.x, 1 - p.y))(world_to_camera_view(S, co_, W3(*p))))] for k, p in PIN.items()}, open(f'{DEST}/{v}_pins.json', 'w'))
    if os.environ.get('ROOF_PROBE'):   # name what is under a pixel instead of drawing
        dg = bpy.context.evaluated_depsgraph_get(); fr = cam.view_frame(scene=S)
        for t in os.environ['ROOF_PROBE'].split(';'):
            n, a, b = t.split(',')
            if n != v: continue
            a, b = float(a), float(b); tr, br, bl, tl = fr; pt = tl + (tr - tl) * a + (bl - tl) * b; o0 = co_.location.copy(); d0 = (co_.matrix_world @ pt - o0).normalized()
            for hop in range(3):
                ok, lo, nr, idx, ob, _ = S.ray_cast(dg, o0, d0)
                if not ok: break
                mt = ob.data.materials[ob.data.polygons[idx].material_index].name if ob.type == 'MESH' and ob.data.materials and idx < len(ob.data.polygons) else None
                print('done probe', t, hop, ob.name, mt, [round(q_, 2) for q_ in ob.dimensions], [round(q_, 2) for q_ in lo], 'n', [round(q_, 2) for q_ in nr], flush=True); o0 = lo + d0 * .003
        continue
    S.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('done', v, flush=True)
