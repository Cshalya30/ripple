"""Close views of single places in the valley, for the tops of the app's pages. One Blender run draws them all.
blender -b renders/valley2/valley.blend -P scripts/shoot_places.py -- <out folder> <w> <h> <samples> [name ...]"""
import sys, pathlib, json, bpy
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; DEST, WW, HH, NN, ONLY = A[0], A[1], A[2], A[3], A[4:]
src = (pathlib.Path(__file__).parent / 'shoot_valley2.py').read_text().replace('bpy.ops.render.render(write_still=True)', '')  # same light, same colours
head, tail = src.split('def pr2', 1); tail = 'def pr2' + tail
# name: camera, what it looks at, lens. The place sits right of the middle, so a title fits on the left.
VIEWS = {
    'factory': ((-8.5, -11, 7.6), (-4.4, 5, 1.2), 34),
    'bank': ((3.2, -13.5, 5.2), (6.6, -1.5, 1.1), 38),
    'buyer': ((-25, 4, 7.0), (-18.6, 17, .9), 36),
    'orders': ((-23.5, -14, 6.4), (-17.4, -1, .9), 36),
    'steel': ((2.5, 7.5, 6.6), (9.6, 19, 1), 36),
    'road': ((22, -22, 8.5), (12.6, 6, 1.6), 34),
    'river': ((-13, -30, 13), (-19, 8, 0), 32),
}
first = True
for name, view in VIEWS.items():
    if ONLY and name not in ONLY: continue
    sys.argv = sys.argv[:sys.argv.index('--') + 1] + [f'{DEST}/{name}.png', WW, HH, NN]
    if first: exec(compile(head, 'shoot', 'exec'))
    first = False; loc, aim, lens = view
    z = float(at(aim[0], aim[1])); g = float(at(loc[0], loc[1])); cam.shift_x = cam.shift_y = 0; cam.lens = lens
    co_.location = (loc[0], loc[1], max(z, g) + loc[2]); co_.rotation_euler = (Vector((aim[0], aim[1], z + aim[2])) - co_.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    OUT = f'{DEST}/{name}.png'; exec(compile(tail, 'shoot', 'exec')); S.render.filepath = OUT; S.render.use_persistent_data = True; bpy.ops.render.render(write_still=True); print('done', name, flush=True)
