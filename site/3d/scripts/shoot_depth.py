"""How far away everything is on each frame, where the land ends and the sky begins, and which parts of the money routes are hidden behind something.
blender -b valley.blend -P shoot_depth.py -- <out folder> <w> <h> <frames> [only these: 67,40]
Writes NNN.npz: far (distance, half size), sky (0 land, 255 sky, full size), cam (where the camera is and how it is turned), and gap_<route> (how far past the point the picture reaches: well below 0 means something stands in front, 9 means outside the picture)."""
import sys, pathlib, bpy, math, os
import numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; DEST, WW, HH, FR = *A[:3], int(A[3]); ONLY = [int(k) for k in A[4].split(',')] if len(A) > 4 else range(FR); HERE = pathlib.Path(__file__).parent; pathlib.Path(DEST).mkdir(exist_ok=True)
import ctypes; k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p; k32.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_ulong); k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)
exec(compile((HERE / 'bank.py').read_text(), 'bank', 'exec'), {})
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [DEST, WW, HH, '8', str(FR)]; code = (HERE / 'shoot_flight.py').read_text().replace('__file__', repr(str(HERE / 'shoot_flight.py'))).split("S.render.use_persistent_data")[0]; exec(compile(code, 'flight', 'exec'))
m = bpy.data.materials.new('far'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); c, k, e, o = [nt.nodes.new(n) for n in ('ShaderNodeCameraData', 'ShaderNodeMath', 'ShaderNodeEmission', 'ShaderNodeOutputMaterial')]
k.operation = 'MULTIPLY'; k.inputs[1].default_value = .005; nt.links.new(c.outputs['View Distance'], k.inputs[0]); nt.links.new(k.outputs[0], e.inputs['Strength']); e.inputs['Color'].default_value = (1, 1, 1, 1); nt.links.new(e.outputs[0], o.inputs['Surface'])
bpy.context.view_layer.material_override = m; S.render.film_transparent = True; S.cycles.use_denoising = False; S.cycles.max_bounces = 0; S.cycles.use_adaptive_sampling = False; S.view_settings.view_transform = 'Raw'; S.view_settings.look = 'None'; S.view_settings.exposure = 0
S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '32'; S.render.use_persistent_data = True
# One animation render keeps the scene loaded between pictures; separate stills would load it again each time.
TODO = [f for f in ONLY if not os.path.exists(f'{DEST}/{f:03d}.npz')]; pose = {}; co_.rotation_mode = 'QUATERNION'
for num, f in enumerate(TODO, 1):
    t = f / (FR - 1); loc = spline(t, [q[1] for q in K]); aim = spline(t, [q[2] for q in K]); cam.lens = spline(t, [(q[3],) for q in K])[0]
    loc[2] = max(loc[2], float(at(loc[0], loc[1])) + 5); co_.location = loc; co_.rotation_quaternion = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y')
    co_.keyframe_insert('location', frame=num); co_.keyframe_insert('rotation_quaternion', frame=num); cam.keyframe_insert('lens', frame=num); bpy.context.view_layer.update(); pose[f] = (Vector(loc), np.array(co_.matrix_world), cam.lens)
if TODO: S.frame_start, S.frame_end, S.frame_step = 1, len(TODO), 1; S.render.filepath = f'{DEST}/tmp_####'; bpy.ops.render.render(animation=True)
path = {r: np.array([(q[0], q[1], float(at(*q)) + .10) for q in land['r_' + r]]) for r in ('buyer', 'steel', 'bank', 'order')}
for num, f in enumerate(TODO, 1):
    tmp = f'{DEST}/tmp_{num:04d}.exr'; im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im)
    p = p.reshape(h, w, 4)[::-1]; al = p[..., 3]; far = np.where(al > .01, p[..., 0] / np.maximum(al, .01) / .005, 400); seen = {}; org, mat, lens = pose[f]
    # A route point can be seen if nothing on the picture stands nearer than it does.
    near = far[::2, ::2]; hh, ww = near.shape; wide = lens / 36 * max(w, h)
    for r, pts in path.items():
        v = pts - np.array(org); L = np.linalg.norm(v, axis=1); c = v @ mat[:3, :3]; x = (w / 2 + c[:, 0] / -c[:, 2] * wide) / 2; y = (h / 2 - c[:, 1] / -c[:, 2] * wide) / 2; out = []
        for a, b, z, l in zip(x, y, c[:, 2], L):
            a, b = int(a), int(b); out.append(9 if z > -.1 or not (0 <= a < ww and 0 <= b < hh) else float(np.median(near[max(0, b - 1):b + 2, max(0, a - 1):a + 2])) - l)
        seen['gap_' + r] = np.array(out, np.float16)
    np.savez_compressed(f'{DEST}/{f:03d}.npz', far=far[::2, ::2].astype(np.float16), sky=((1 - al) * 255).clip(0, 255).astype(np.uint8), cam=mat, lens=lens, **seen); os.remove(tmp); print('done', f, w, h, round(float(far[al > .5].max()), 1), {a: int((b > -.35).sum()) for a, b in seen.items()}, flush=True)
