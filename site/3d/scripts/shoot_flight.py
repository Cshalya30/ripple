"""The website's opening: one camera flight over the valley, wide view -> late buyer -> bank -> highway and factory.
blender -b renders/valley2/valley.blend -P scripts/shoot_flight.py -- <out folder> <w> <h> <samples> <frames> [every nth]"""
import sys, pathlib, json, os, bpy, math
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; DEST, WW, HH, NN, FR, NTH = A[0], A[1], A[2], A[3], int(A[4]), int(A[5]) if len(A) > 5 else 1
src = (pathlib.Path(__file__).parent / 'shoot_valley2.py').read_text().replace('bpy.ops.render.render(write_still=True)', ''); head, tail = src.split('def pr2', 1); tail = 'def pr2' + tail
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [f'{DEST}/f.png', WW, HH, NN]; exec(compile(head, 'shoot', 'exec')); cam.shift_x = cam.shift_y = 0
if 'bk_sign' not in bpy.data.materials: exec(compile((pathlib.Path(__file__).parent / 'bank.py').read_text(), 'bank', 'exec'), {})   # the new bank
import ctypes; k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p; k32.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_ulong); k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)   # below normal, so the computer stays usable
def up(x, y, h): return max(float(at(x, y)), 0) + h
# time, camera, what it looks at, lens
K = [(0, (1.8, -40, 30), (.2, 6.5, 0), 28), (.17, (-12, -24, 21), (-9, 11, .3), 31), (.36, (-25, 3.5, up(-25, 3.5, 7.4)), (-17.4, 17, 1.2), 34), (.52, (-15, -12.5, 12.5), (-5, 7, .8), 32), (.70, (1.6, -14.4, up(1.6, -14.4, 6)), (7.4, -1.5, 1.7), 34), (.85, (13, -20, 11), (8.5, 4, 1.4), 33), (1, (22, -23, up(22, -23, 9.4)), (10.6, 6, 2.1), 32)]
def spline(t, vals):
    T = [k[0] for k in K]; i = max(0, min(len(K) - 2, next((j for j in range(len(K) - 1) if t <= T[j + 1]), len(K) - 2)))
    def m(j):
        if j in (0, len(K) - 1): return [0.0] * len(vals[0])
        return [(b - a) / (T[j + 1] - T[j - 1]) for a, b in zip(vals[j - 1], vals[j + 1])]
    h = T[i + 1] - T[i]; u = (t - T[i]) / h; a, b, ma, mb = vals[i], vals[i + 1], m(i), m(i + 1)
    return [(2 * u**3 - 3 * u**2 + 1) * p + (u**3 - 2 * u**2 + u) * h * q + (-2 * u**3 + 3 * u**2) * r + (u**3 - u**2) * h * s for p, q, r, s in zip(a, ma, b, mb)]
S.render.use_persistent_data = True
for f in range(0, FR, NTH):
    path = f'{DEST}/{f:03d}.png'
    if os.path.isfile(path): continue   # so a stopped run carries on where it was
    t = f / (FR - 1); loc = spline(t, [k[1] for k in K]); aim = spline(t, [k[2] for k in K]); cam.lens = spline(t, [(k[3],) for k in K])[0]
    loc[2] = max(loc[2], float(at(loc[0], loc[1])) + 5); co_.location = loc; co_.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    OUT = path; exec(compile(tail, 'shoot', 'exec')); S.render.filepath = path; bpy.ops.render.render(write_still=True); print('done', f, flush=True)
