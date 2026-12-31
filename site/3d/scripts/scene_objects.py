"""The things in the ripple as single pictures with their own shadow, for the app: bill, steel, part, bank book, stamp. Stand-ins until the factory hero is built.
blender -b --factory-startup -P scene_objects.py -- <out dir> <name ...>"""
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
out, *names = sys.argv[sys.argv.index('--') + 1:]

def mat(name, col, rough=.5, metal=0, bump=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*(lin(col) if isinstance(col, str) else col), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if bump:
        n = m.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 90; k = m.node_tree.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = .002
        m.node_tree.links.new(n.outputs[0], k.inputs['Height']); m.node_tree.links.new(k.outputs[0], b.inputs['Normal'])
    return m

def put(o, m, bev=.002, seg=3):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev: d = o.modifiers.new('b', 'BEVEL'); d.width = bev; d.segments = seg; d.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = True
    s = o.modifiers.new('w', 'WEIGHTED_NORMAL'); s.keep_sharp = True; return o

def box(size, loc, m, rot=0, bev=.002):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, math.radians(rot))); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False); return put(o, m, bev)

def rod(r, l, loc, m, rot=(0, 0, 0), bev=.0015, v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=l, location=loc, rotation=rot, vertices=v); return put(bpy.context.object, m, bev)

def cut(o, tool):
    d = o.modifiers.new('c', 'BOOLEAN'); d.object = tool; d.operation = 'DIFFERENCE'; d.solver = 'EXACT'; o.modifiers.move(len(o.modifiers) - 1, 0); tool.hide_render = True

def bill():
    paper, ink, gold = mat('paper', '#F8F3E6', .85), mat('ink', '#3b4a42', .8), mat('gold', '#E09A2C', .6)
    a = -12
    def at(x, y, z): r = math.radians(a); return (x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r), z)
    for i, d in enumerate((7, 3)): box((.21, .29, .0012), (.006 * (i + 1), -.004 * i, .001 + .0015 * i), paper, a + d, 0)
    box((.21, .29, .0014), at(0, 0, .0052), paper, a, 0)
    for k, w in enumerate((.09, .06)): box((w, .007 if k else .013, .0004), at(-.045 - (.09 - w) / 2, .118 - k * .02, .0062), mat('g', '#14503B', .7) if not k else ink, a, 0)
    for k in range(6): box((.17, .0011, .0003), at(0, .06 - k * .022, .0061), ink, a, 0); box((.03, .005, .0003), at(.068, .068 - k * .022, .0061), ink, a, 0); box((.05 + .012 * (k % 3), .005, .0003), at(-.055, .068 - k * .022, .0061), ink, a, 0)
    box((.075, .017, .0004), at(.045, -.095, .0062), gold, a, 0)
    steel = mat('wt', '#C9CDC8', .22, 1)
    # a turned steel slug holding the bills down
    rod(.02, .034, at(-.062, -.085, .0235), steel, bev=.003)

def steel():
    m = mat('bar', '#8d8f8b', .34, 1, .35); e = mat('end', '#d2d3ce', .28, 1, .2); r = .02
    n = 0
    for row, c in enumerate((4, 3, 2)):
        for i in range(c):
            x = (i - (c - 1) / 2) * 2 * r * 1.01; z = r + row * r * math.sqrt(3) * 1.01; n += 1
            o = rod(r, .30, (x, .006 * ((n * 7) % 3 - 1), z), m, (math.pi / 2, 0, 0)); o.data.materials.append(e)
            for p in o.data.polygons:
                if len(p.vertices) > 4: p.material_index = 1
    st = mat('strap', '#14503B', .4, 0)
    # one flat strap round the lot
    c = bpy.data.curves.new('s', 'CURVE'); c.dimensions = '3D'; c.extrude = .007; c.bevel_depth = .0009; s = c.splines.new('POLY'); k = 2 * r * 1.01; top = r + 2 * r * math.sqrt(3) * 1.01; pts = []
    for cx, cz, a0, a1 in ((-1.5 * k, r, 270, 150), (-.5 * k, top, 150, 90), (.5 * k, top, 90, 30), (1.5 * k, r, 30, -90)):
        for t in range(9): a = math.radians(a0 + (a1 - a0) * t / 8); pts.append((cx + (r + .001) * math.cos(a), 0, cz + (r + .001) * math.sin(a)))
    s.points.add(len(pts) - 1); s.use_cyclic_u = True
    for p, q in zip(s.points, pts): p.co = (*q, 1); p.tilt = 0
    o = bpy.data.objects.new('strap', c); bpy.context.collection.objects.link(o); o.data.materials.append(st); o.location.y = -.07
    for o in list(bpy.context.collection.objects):
        if o.type in ('MESH', 'CURVE') and o.name != 'catch': o.matrix_world = Matrix.Rotation(math.radians(-34), 4, 'Z') @ o.matrix_world

def part():
    m = mat('mach', '#b9bcb6', .3, 1, .12); hole = mat('h', '#6d706c', .4, 1)
    def one(loc, rot):
        b = box((.12, .10, .016), (0, 0, .008), m, bev=.0025); u = box((.016, .10, .095), (-.052, 0, .0475), m, bev=.0025); g = box((.07, .012, .06), (-.02, 0, .035), m, bev=.0015)
        for x, y in ((.032, .03), (.032, -.03)):
            t = rod(.0085, .06, (x, y, .008), hole, bev=0); cut(b, t); t.name = 'cut'
        t = rod(.017, .06, (-.052, 0, .066), hole, (0, math.pi / 2, 0), bev=0); cut(u, t); t2 = rod(.03, .1, (.025, 0, .075), hole, (math.pi / 2, 0, 0), bev=0); cut(g, t2)
        M = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rot), 4, 'Z')
        bpy.context.view_layer.update()
        for o in (b, u, g, t, t2, *[o for o in bpy.data.objects if o.name.startswith('cut') and 'done' not in o]): 
            if 'done' in o: continue
            o['done'] = 1; o.matrix_world = M @ o.matrix_world
    one((-.055, .045, 0), 28); one((.08, -.01, 0), -38)

def bank():
    cover, page, gold = mat('cloth', '#14503B', .7, 0, .5), mat('page', '#EFE6D0', .9), mat('gold', '#D8942B', .35, .6)
    def book(z, a, h=.026, w=.17, d=.235, x=0):
        box((w, d, .003), (x, 0, z + .0015), cover, a); box((w - .008, d - .008, h - .006), (x + .002, 0, z + h / 2), page, a, .001); box((w, d, .003), (x, 0, z + h - .0015), cover, a)
        r = math.radians(a); box((.004, d, h), (x - (w / 2) * math.cos(r), -(w / 2) * math.sin(r), z + h / 2), cover, a)
        return z + h
    z = book(0, 8, .034, .19, .25); z = book(z, -14, .018)
    r = math.radians(-14); box((.085, .045, .0008), (.03 * math.sin(-r), .045, z + .0004), mat('lab', '#F6EFDF', .8), -14, 0); box((.055, .005, .0004), (.012, .05, z + .001), mat('i', '#14503B', .8), -14, 0); box((.05, .003, .0004), (.01, .038, z + .001), mat('i2', '#14503B', .8), -14, 0)
    box((.012, .006, .06), (.02, -.123, z - .03), gold, -14, .0005)

def stamp():
    wood, blk, st = mat('wood', '#7a4524', .32, 0, .1, .6), mat('blk', '#0B2E22', .35, 0, 0, .5), mat('st', '#C9CDC8', .25, 1); red = mat('red', '#A92B17', .6)
    rod(.034, .012, (0, 0, .008), red, bev=.001); rod(.036, .02, (0, 0, .022), blk, bev=.003); rod(.016, .03, (0, 0, .045), st, bev=.002)
    prof = [(.0, .056), (.013, .056), (.0125, .07), (.010, .085), (.0115, .1), (.019, .118), (.022, .132), (.019, .146), (.01, .154), (0, .156)]
    me = bpy.data.meshes.new('t'); bm = bmesh.new(); vs = [bm.verts.new((x, 0, z)) for x, z in prof]; es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, angle=2 * math.pi, steps=64, axis=(0, 0, 1), cent=(0, 0, 0)); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0001); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('turned', me); bpy.context.collection.objects.link(o); put(o, wood, 0); d = o.modifiers.new('s', 'SUBSURF'); d.render_levels = 2

for n in names:
    reset(); globals()[n](); g = plane('catch', 3, 3, (0, 0, 0)); g.is_shadow_catcher = True
    world('small_workshop', .55, 60); area((-1.1, -.35, .95), (0, 0, .03), .35, 26, (1, .87, .7)); area((.9, -.9, .7), (0, 0, .05), .8, 3.2, (.86, .95, 1))
    setup(760, 591, 48, exposure=.15, transparent=True); camera((0, -.86, .62), (0, 0, .045 if n != 'stamp' else .07), 78)
    render(os.path.join(out, n + '.png'))
