"""Draws the new bank into the still pictures that show it (bank, road): blender -b valley.blend -P patch_places.py -- <places folder> <w> <h> <samples> [name ...]
Writes <name>_new.png (only that part) and <name>_new.box."""
import sys, pathlib, bpy
A = sys.argv[sys.argv.index('--') + 1:]; TO = A[0]; HERE = pathlib.Path(__file__).parent
exec(compile((HERE / 'bank.py').read_text(), 'bank', 'exec'), {}); import ctypes; k32 = ctypes.windll.kernel32; k32.GetCurrentProcess.restype = ctypes.c_void_p; k32.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_ulong); k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)
code = (HERE / 'shoot_places.py').read_text().replace('__file__', repr(str(HERE / 'shoot_places.py')))
code = code.replace("bpy.ops.render.render(write_still=True); print('done', name, flush=True)", "part(name)").replace("exec(compile(tail, 'shoot', 'exec')); ", "")
def part(name):
    P = [Vector((x, y, h)) for x in (7.7, 11.6) for y in (-2.75, .75) for h in (-.1, 2.1)] + [Vector((14.3, y, 0)) for y in (-2.6, .4)]; v = [q for q in (world_to_camera_view(S, co_, p) for p in P) if q.z > .1]
    x0, x1, y0, y1 = max(0, min(q.x for q in v) - .012), min(1, max(q.x for q in v) + .012), max(0, min(q.y for q in v) - .012), min(1, max(q.y for q in v) + .012)
    if x1 - x0 < .004 or y1 - y0 < .004: print('done', name, 'bank not in view', flush=True); return
    S.render.use_border = True; S.render.use_crop_to_border = False; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = x0, x1, y0, y1
    S.render.filepath = f'{TO}/{name}_new.png'; bpy.ops.render.render(write_still=True); open(f'{TO}/{name}_new.box', 'w').write(f'{x0} {1 - y1} {x1} {1 - y0}'); print('done', name, flush=True)
exec(compile(code, 'places', 'exec'))
