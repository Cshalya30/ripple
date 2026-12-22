"""Direction A: the painted wall. Args: outdir width samples passes(comma: full,bg,fg,white)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
out, W, S, passes = sys.argv[sys.argv.index('--') + 1:][:4]; W, S = int(W), int(S)
sc = reset(); LINE = 1.62; X0 = 0
# ---- wall: cream above, factory green below, painted by hand so the edge wavers a few mm
def wall_mat(white=False):
    m = bpy.data.materials.new('wall' + str(white)); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    dif = tex(nt, 'painted_plaster_wall', 'Diffuse', .42, 'sRGB'); nor = tex(nt, 'painted_plaster_wall', 'nor_gl', .42); rou = tex(nt, 'painted_plaster_wall', 'Rough', .42)
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(dif.outputs[0], bw.inputs[0])
    rng = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(bw.outputs[0], rng.inputs[0]); [setattr(rng.inputs[i], 'default_value', v) for i, v in ((1, .25), (2, .75), (3, .80), (4, 1.06))]
    g = nt.nodes.new('ShaderNodeNewGeometry'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], x.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 4; nt.links.new(g.outputs['Position'], n.inputs[0])
    wob = math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', n.outputs[0], .5), .012)
    z = math_node(nt, 'ADD', x.outputs[2], wob)
    below = math_node(nt, 'LESS_THAN', z, LINE); band = math_node(nt, 'MULTIPLY', math_node(nt, 'GREATER_THAN', z, LINE - .035), below)
    if white: col = (.86, .86, .86)
    else:
        col = mix(nt, below, lin('#FBEFD3'), lin('#1B5B43')); col = mix(nt, band, col, lin('#0B2E22'))
    gr = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(rng.outputs[0], gr.inputs[i]) for i in range(3)]
    col = mix(nt, 1.0, col, gr.outputs[0], 'MULTIPLY'); nt.links.new(col, b.inputs['Base Color'])
    # oil paint below is glossier than the distemper above
    r = math_node(nt, 'SUBTRACT', rou.outputs[0], math_node(nt, 'MULTIPLY', below, .28), True); nt.links.new(r, b.inputs['Roughness'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .55; nt.links.new(nor.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal']); return m
wall = plane('wall', 24, 9, (0, 0, 4.5), (math.pi/2, 0, 0)); wall.data.materials.append(wall_mat())
floor = plane('floor', 24, 10, (0, -5, 0)); fm = bpy.data.materials.new('floor'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']
d = tex(nt, 'concrete_floor_worn_001', 'Diffuse', .4, 'sRGB'); nt.links.new(mix(nt, .55, d.outputs[0], (.60, .56, .47), 'MIX'), b.inputs['Base Color'])
nt.links.new(tex(nt, 'concrete_floor_worn_001', 'Rough', .4).outputs[0], b.inputs['Roughness']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(nt, 'concrete_floor_worn_001', 'nor_gl', .4).outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal']); floor.data.materials.append(fm)
sets = [wall, floor]
# ---- the four stations, left to right
props = []
def P(*a, **k): e = load(*a, **k); props.append(e); return e
P('metal_office_desk', (-3.12, -.62, 0)); P('metal_stool_01', (-3.35, -1.30, 0), 20, .72)
P('binder_notebook', (-3.62, -.66, .79), -12, .8, keep=['binder_notebook_closed']); P('clipboard', (-2.92, -.70, .79), 14)
P('office_notepads', (-2.45, -.62, .79), 6, 1, keep=['office_notepads_a4_stack'])
P('worn_metal_rack', (-1.10, -.36, 0)); P('worn_metal_rack', (-.16, -.36, 0)); P('hand_truck', (.66, -.48, 0), 172)
P('tool_cart', (1.72, -.52, 0)); P('drill_press_01', (1.50, -.50, .955), 0); P('portable_welding_cart', (2.75, -.5, 0), -18)
P('power_box_01', (3.62, -.16, 1.62), 90, 1.7, ground=False)
lamp = P('hanging_industrial_lamp', (1.55, -.75, 2.62), 0, .9)
def chain_up(e, n=22):
    """Carry the lamp's own chain links on up past the top of the frame."""
    import bmesh
    o = meshes(e)[0]; c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data)
    inv = e.matrix_world.inverted() @ o.matrix_world; base = min((inv @ v.co).z for v in bm.verts); seen = set(); keep = set()
    for v in bm.verts:
        if v in seen: continue
        st = [v]; seen.add(v); part = []
        while st:
            a = st.pop(); part.append(a)
            for ed in a.link_edges:
                b = ed.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        zs = [(inv @ q.co) for q in part]; lo = min(q.z for q in zs) - base; w = max(abs(q.x) for q in zs)
        if len(part) == 40 and w < .013 and 1.17 < lo < 1.24: keep.update(part)
    assert len(keep) == 160, len(keep)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS'); bm.to_mesh(c.data); bm.free()
    up = (o.matrix_world.to_3x3().inverted() @ Vector((0, 0, .0965 * .9))); a = c.modifiers.new('up', 'ARRAY'); a.count = n; a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = up
    m = c.matrix_world.copy(); m.translation += Vector((0, 0, .0965 * .9)); c.parent = e; c.matrix_world = m
bpy.context.view_layer.update(); chain_up(lamp)
# ---- 6:58 AM: low sun through a steel window behind the camera, cool sky fill
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 5.2; sun.angle = math.radians(.9); sun.color = (1, .80, .56); so = bpy.data.objects.new('sun', sun); bpy.context.collection.objects.link(so)
SD = Vector((.62, .72, -.36)).normalized(); so.rotation_euler = SD.to_track_quat('-Z', 'Y').to_euler()
gm = bpy.data.materials.new('blk'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .02, 1)
def bar(x, z, w, h):
    D = 6.0; t = D / SD.y; o = plane('gobo', w, h, (x - SD.x * t, -D, z - SD.z * t), (math.pi/2, 0, 0)); o.data.materials.append(gm); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
# opening on the wall spans x -1.3..3.4, z .3..3.55 with mullions; block everything else
bar(-9.3, 3, 16, 20); bar(11.6, 3, 16, 20); bar(1, 9.0, 30, 10.6); bar(1, -5.2, 30, 10.4)
for i in range(1, 5): bar(-1.3 + i * .98, 2, .07, 8)
for z in (1.05, 1.88, 2.71): bar(1, z, 12, .06)
area((-6, -6, 6), (0, 0, 1.4), 5, 560, (1, .93, .80)); area((5, -7, 5), (1, 0, 1), 6, 260, (1, .92, .80)); world('empty_warehouse_01', .30, 40)
# ---- 8.8 m wide elevation, long lens, vertical shift so uprights stay upright
H = round(W * 900 / 1440); setup(W, H, S, exposure=.42)
camera((.05, -16, 1.45), (.05, 0, 1.45), lens=16 * 36 / 8.8, shift=(0, .112))
objs = [m for p in props for m in meshes(p)]
def vis(os_, v):
    for o in os_: o.visible_camera = v
for p in passes.split(','):
    vis(objs, p in ('full', 'fg')); vis(sets, p != 'fg'); sc.render.film_transparent = p == 'fg'; sc.render.image_settings.color_mode = 'RGBA' if p == 'fg' else 'RGB'
    if p == 'white': wall.data.materials[0] = wall_mat(True)
    render(os.path.join(out, f'a_{p}.png'))
