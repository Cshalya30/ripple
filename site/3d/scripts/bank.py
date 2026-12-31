"""The bank in the valley: an Indian branch office in place of the first one, which looked like a temple. It is swapped in after valley.blend is opened; the file itself stays as it was.
No real bank's name, colours or sign. 1 unit is about 10 metres."""
import bpy, math
M = bpy.data.materials; COL = bpy.context.scene.collection; KX, KY = 9.5, -1.5; Z0 = 0.0
def new_mat(name, rgb, rough=.6, glow=0):
    m = M.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if glow: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = glow
    return m
for o in [o for o in COL.all_objects if o.type == 'MESH' and 7.9 < o.location.x < 11.1 and -2.3 < o.location.y < -.1 and o.location.z < 2.4 and max(o.dimensions) < 3.2 and o.name.split('.')[0] in ('b', 'c', 'roof', 'ridge', 'mesh', 'stain', 'gable')]: bpy.data.objects.remove(o)
WALL, TRIM, SIGN, INK = M['wall'], new_mat('bk_trim', (.80, .78, .72), .7), new_mat('bk_sign', (.018, .055, .17), .4), new_mat('bk_text', (.95, .95, .92), .5, .6)
def cube(x, y, z, sx, sy, sz, m):   # centre on the ground plan, z is the foot
    v = [(a * sx / 2, b * sy / 2, c * sz) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me = bpy.data.meshes.new('bk'); me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(M[m] if isinstance(m, str) else m); o = bpy.data.objects.new('bk', me); o.location = (x, y, z); COL.objects.link(o); return o
def cyl(x, y, z, r, h, m, n=20):
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), c * h) for c in (0, 1) for i in range(n)]; me = bpy.data.meshes.new('bk'); me.from_pydata(v, [], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]); me.materials.append(M[m] if isinstance(m, str) else m); o = bpy.data.objects.new('bk', me); o.location = (x, y, z); COL.objects.link(o); return o
def text(s, x, y, z, size, m):
    c = bpy.data.curves.new('bk_t', 'FONT'); c.body = s; c.size = size; c.extrude = .006; c.offset = .0035; c.align_x = 'CENTER'; c.space_character = 1.15; c.materials.append(m); o = bpy.data.objects.new('bk_t', c); o.location = (x, y, z); o.rotation_euler = (math.pi / 2, 0, 0); COL.objects.link(o)
W, D, H = 2.5, 1.4, 1.36; cx, cy = KX, KY + .32; fy = cy - D / 2; z = Z0
cube(cx, cy - .12, z - .2, W + .5, D + .55, .24, 'conc'); cube(cx, fy - .32, z + .04, 1.0, .34, .035, 'stone'); cube(cx, fy - .24, z + .075, .9, .22, .03, 'stone')
cube(cx, cy, z + .04, W, D, H, WALL)
# street level: glass, a lit entrance, a canopy on two posts, the board
cube(cx, fy - .006, z + .08, W - .34, .02, .32, 'glass'); cube(cx, fy - .012, z + .08, .46, .02, .30, 'win'); [cube(cx + a, fy - .022, z + .08, .014, .02, .32, TRIM) for a in [-1.08 + .18 * i for i in range(13)]]; cube(cx, fy - .022, z + .29, W - .34, .02, .012, TRIM)
cube(cx, fy - .22, z + .43, 1.25, .46, .045, TRIM); [cyl(cx + a, fy - .40, z + .06, .018, .38, 'steel', 12) for a in (-.52, .52)]
cube(cx, fy - .045, z + .475, W + .06, .09, .19, SIGN); text('BANK', cx, fy - .096, z + .515, .165, INK)
# two floors above: long windows, upright fins, a sun shade over each row
for f in (0, 1):
    q = z + .76 + .33 * f; cube(cx - .12, fy - .004, q, W - .62, .02, .20, 'glass'); [cube(cx - .12 - (W - .62) / 2 + .235 * i + .11, fy - .012, q + .01, .16, .02, .18, 'win') for i in ((2, 5) if f else (1, 4, 6))]
    cube(cx - .12, fy - .07, q + .205, W - .54, .16, .022, TRIM); cube(cx - .12, fy - .02, q - .022, W - .56, .05, .02, TRIM); [cube(cx - .12 - (W - .62) / 2 + .235 * i, fy - .045, q - .02, .022, .10, .235, TRIM) for i in range(9)]
    for s in (-1, 1):
        for t in (-.42, -.08, .26): cube(cx + s * (W / 2 + .003), cy + t, q, .02, .20, .18, 'glass'); cube(cx + s * (W / 2 + .05), cy + t, q + .185, .11, .26, .018, TRIM); cube(cx + s * (W / 2 + .012), cy + t, q, .02, .012, .18, TRIM)
for s in (-1, 1): cube(cx + s * (W / 2 + .003), cy + .1, z + .14, .02, .8, .2, 'glass'); cube(cx + s * (W / 2 + .04), cy + .1, z + .36, .09, .9, .018, TRIM)
# the stair tower, taller than the rest, with one long pane
cube(cx + W / 2 - .19, cy - .30, z + .04, .44, .92, H + .30, TRIM); cube(cx + W / 2 - .19, cy - .765, z + .72, .16, .02, .84, 'glass'); [cube(cx + W / 2 - .19, cy - .775, z + .72 + .14 * i, .16, .015, .01, TRIM) for i in range(1, 6)]; cube(cx + W / 2 - .19, cy - .30, z + H + .34, .52, 1.0, .03, 'conc')
# the roof: low wall, water tanks, air units, solar
r = z + H + .04
for a, b, c, d in ((0, -D / 2 + .02, W, .04), (0, D / 2 - .02, W, .04), (-W / 2 + .02, 0, .04, D), (W / 2 - .02, 0, .04, D)): cube(cx + a, cy + b, r, c, d, .08, TRIM)
cube(cx, cy, r, W - .08, D - .08, .008, 'conc'); [cyl(cx + .62 + .24 * i, cy + .46, r + .05, .095, .17, 'tank') for i in (0, 1)]; cube(cx + .74, cy + .46, r, .5, .24, .05, 'conc'); [(cube(cx - 1.08 + .2 * i, cy + .54, r + .02, .15, .10, .11, 'white'), cube(cx - 1.08 + .2 * i, cy + .486, r + .04, .09, .008, .07, 'dark')) for i in range(4)]
for j in (0, 1):
    for i in range(5): o = cube(cx - 1.0 + .31 * i, cy - .42 + .42 * j, r + .07, .29, .34, .012, 'solar'); o.rotation_euler = (.24, 0, 0)
# the ATM room beside the door, and green along the front
ax, ay = cx - W / 2 - .02, fy - .16; cube(ax + .16, ay - .02, z + .04, .46, .40, .36, TRIM); cube(ax + .16, ay - .226, z + .07, .34, .02, .24, 'win'); cube(ax + .16, ay - .236, z + .07, .012, .02, .24, TRIM); cube(ax + .16, ay - .24, z + .325, .48, .05, .11, SIGN); text('ATM', ax + .16, ay - .268, z + .345, .095, INK)
[cube(cx + a, fy - .30, z + .04, .34, .11, .08, 'hedge') for a in (.72, 1.08)]; cube(cx + W / 2 + .32, cy + .3, z, .30, .55, .26, 'steel')
