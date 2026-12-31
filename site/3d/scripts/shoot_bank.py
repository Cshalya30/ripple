"""Draws only the part of each frame that holds the new bank and its shadow. film_files.py lays it over the full frame.
blender -b valley.blend -P shoot_bank.py -- <frames folder> <out folder> <w> <h> <samples> <frames> [only these: 67,40]"""
import sys, pathlib, bpy, math
A = sys.argv[sys.argv.index('--') + 1:]; SRC, DEST, WW, HH, NN, FR = *A[:5], int(A[5]); ONLY = [int(k) for k in A[6].split(',')] if len(A) > 6 else range(FR); HERE = pathlib.Path(__file__).parent; import ctypes; k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p; k32.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_ulong); k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)  # lowest priority, so the computer stays usable
pathlib.Path(DEST).mkdir(exist_ok=True)
exec(compile((HERE / 'bank.py').read_text(), 'bank', 'exec'), {})
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [DEST, WW, HH, NN, str(FR)]; code = (HERE / 'shoot_flight.py').read_text().replace('__file__', repr(str(HERE / 'shoot_flight.py'))).split("S.render.use_persistent_data")[0]; exec(compile(code, 'flight', 'exec'))
S.render.use_persistent_data = True; S.render.use_border = True; S.render.use_crop_to_border = False
P = [Vector((x, y, h)) for x in (7.7, 11.6) for y in (-2.75, .75) for h in (-.1, 2.1)] + [Vector((14.3, y, 0)) for y in (-2.6, .4)]
for f in ONLY:
    path = f'{DEST}/{f:03d}.png'
    if pathlib.Path(path).exists(): continue
    t = f / (FR - 1); loc = spline(t, [k[1] for k in K]); aim = spline(t, [k[2] for k in K]); cam.lens = spline(t, [(k[3],) for k in K])[0]
    loc[2] = max(loc[2], float(at(loc[0], loc[1])) + 5); co_.location = loc; co_.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    v = [world_to_camera_view(S, co_, p) for p in P]; v = [q for q in v if q.z > .1]
    if not v: continue
    x0, x1, y0, y1 = max(0, min(q.x for q in v) - .012), min(1, max(q.x for q in v) + .012), max(0, min(q.y for q in v) - .012), min(1, max(q.y for q in v) + .012)
    if x1 - x0 < .004 or y1 - y0 < .004: print('done', f, 'not in view', flush=True); continue
    S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0, x1, y0, y1; S.render.filepath = path; bpy.ops.render.render(write_still=True)
    open(path.replace('.png', '.box'), 'w').write(f'{x0} {1 - y1} {x1} {1 - y0}'); print('done', f, round((x1 - x0) * (y1 - y0), 3), flush=True)
