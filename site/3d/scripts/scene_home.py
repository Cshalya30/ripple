"""Home hero: the painted wall with the enamel signs hung on it. Args: outdir width samples passes(comma: full,bg,fg,white) [phone]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from signs import *
A = sys.argv[sys.argv.index('--') + 1:]; out, W, S, passes = A[:4]; W, S = int(W), int(S); PHONE = len(A) > 4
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
wall = plane('wall', 24, 16, (0, 0, 8), (math.pi/2, 0, 0)); wall.data.materials.append(wall_mat())
floor = plane('floor', 24, 10, (0, -5, 0)); fm = bpy.data.materials.new('floor'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']
d = tex(nt, 'concrete_floor_worn_001', 'Diffuse', .4, 'sRGB'); nt.links.new(mix(nt, .55, d.outputs[0], (.60, .56, .47), 'MIX'), b.inputs['Base Color'])
nt.links.new(tex(nt, 'concrete_floor_worn_001', 'Rough', .4).outputs[0], b.inputs['Roughness']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(nt, 'concrete_floor_worn_001', 'nor_gl', .4).outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal']); floor.data.materials.append(fm)
sets = [wall, floor]
# ---- the four stations, left to right
props = []
def P(*a, **k): e = load(*a, **k); props.append(e); return e
if PHONE:
    P('metal_office_desk', (-1.52, -.62, 0)); P('metal_stool_01', (-1.75, -1.30, 0), 20, .72); P('clipboard', (-1.32, -.70, .79), 14)
    P('worn_metal_rack', (.10, -.36, 0)); P('tool_cart', (1.36, -.52, 0)); P('drill_press_01', (1.14, -.50, .955), 0)
else:
    P('metal_office_desk', (-3.12, -.62, 0)); P('metal_stool_01', (-3.35, -1.30, 0), 20, .72)
    P('binder_notebook', (-3.62, -.66, .79), -12, .8, keep=['binder_notebook_closed']); P('clipboard', (-2.92, -.70, .79), 14)
    P('office_notepads', (-2.45, -.62, .79), 6, 1, keep=['office_notepads_a4_stack'])
    P('worn_metal_rack', (-1.10, -.36, 0)); P('worn_metal_rack', (-.16, -.36, 0)); P('hand_truck', (.66, -.48, 0), 172)
    P('tool_cart', (1.72, -.52, 0)); P('drill_press_01', (1.50, -.50, .955), 0); P('portable_welding_cart', (2.75, -.5, 0), -18)
    P('power_box_01', (3.62, -.16, 1.62), 90, 1.7, ground=False)
# ---- the four signs, read like a page: late payment, no steel / order slips, limit crossed
# 1 leads to 2, and 2 forks: wait (3) or buy (4). So 3 and 4 hang on either side of 2, each from one of its bottom hooks.
if PHONE: SG, SC = [('1', -1.44, 4.33, -.5), ('2', .48, 4.33, .4), ('3', -.48, 2.77, .5), ('4', 1.44, 2.76, -1.4)], 1.21
else: SG, SC = [('1', 1.22, 4.20, -.5), ('2', 2.80, 4.20, .4), ('3', 2.01, 2.85, .5), ('4', 3.59, 2.84, -1.6)], .987
hung = [board(n, (x, -.24 if n in '12' else -.27, z), 0, roll, SC) for n, x, z, roll in SG]; bpy.context.view_layer.update(); cs = [corners(o) for o in hung]; links = []
for hook, dn in ((1, 2), (3, 3)):
    for t in (0, 2): links += chain(cs[1][hook], cs[dn][t], .02)
for dz in (-.12, .12): links += chain(hung[0].matrix_world @ Vector((BW/2 - .03, 0, dz)), hung[1].matrix_world @ Vector((.03 - BW/2, 0, dz)), .02)
if not PHONE:
    for up in (0, 1):
        for t in (0, 2): links += chain(cs[up][t], (cs[up][t].x, cs[up][t].y, 5.6))
# ---- 6:58 AM: low sun through a steel window behind the camera, cool sky fill
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 5.2; sun.angle = math.radians(.9); sun.color = (1, .80, .56); so = bpy.data.objects.new('sun', sun); bpy.context.collection.objects.link(so)
SD = Vector((.62, .72, -.36)).normalized(); so.rotation_euler = SD.to_track_quat('-Z', 'Y').to_euler()
gm = bpy.data.materials.new('blk'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .02, 1)
def bar(x, z, w, h):
    D = 6.0; t = D / SD.y; o = plane('gobo', w, h, (x - SD.x * t, -D, z - SD.z * t), (math.pi/2, 0, 0)); o.data.materials.append(gm); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
# window opening on the wall: left, right, bottom, top in metres; block the sun everywhere else
L, R, B, T = (-1.0, 2.0, .2, 4.9) if PHONE else (-.15, 4.05, .3, 4.75)
bar(L - 8, 5, 16, 40); bar(R + 8, 5, 16, 40); bar(1, T + 10, 40, 20); bar(1, B - 5.5, 40, 11)
for i in range(1, 4): bar(L + (R - L) * i / 4, 3, .07, 12)
for i in range(1, 5): bar(1, B + (T - B) * i / 5, 12, .06)
area((-6, -6, 6), (0, 0, 1.4), 5, 560, (1, .93, .80)); area((5, -7, 5), (1, 0, 1), 6, 260, (1, .92, .80)); world('empty_warehouse_01', .30, 40)
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'AREA': o.visible_glossy = False  # keep the fill lights from glaring off the enamel
# ---- 8.8 m wide elevation, long lens, vertical shift so uprights stay upright
if PHONE: H = round(W * 844 / 390); setup(W, H, S, exposure=.42); camera((0, -16, 1.45), (0, 0, 1.45), lens=16 * 36 / 4.875, shift=(0, (668 - 422 + .17 * 80) / 844)); sc.camera.data.sensor_fit = 'HORIZONTAL'; sc.camera.data.shift_y *= 844 / 390
else: H = round(W * 900 / 1440); setup(W, H, S, exposure=.42); camera((.05, -16, 1.45), (.05, 0, 1.45), lens=16 * 36 / 8.8, shift=(0, .112))
if passes == 'where':  # no render: only say where the signs and chains land, for the page's flip sides
    bpy.context.view_layer.update()
    import json; from bpy_extras.object_utils import world_to_camera_view as w2c
    pt = lambda v: [round(k, 2) for k in (w2c(sc, sc.camera, v).x * 100, 100 - w2c(sc, sc.camera, v).y * 100)]
    q = {o.name[5:]: [pt(o.matrix_world @ Vector((a * BW/2, 0, b * BH/2))) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for o in hung}
    q['forks'] = [[pt(cs[1][h]), pt(cs[d][t])] for h, d in ((1, 2), (3, 3)) for t in (0, 2)]; json.dump(q, open(os.path.join(out, f'signs_{"phone" if PHONE else "desktop"}.json'), 'w')); print('WHERE', json.dumps(q)); sys.exit()
objs = [m for p in props for m in meshes(p)] + hung + links
def vis(os_, v):
    for o in os_: o.visible_camera = v
for p in passes.split(','):
    vis(objs, p in ('full', 'fg')); vis(sets, p != 'fg'); sc.render.film_transparent = p == 'fg'; sc.render.image_settings.color_mode = 'RGBA' if p == 'fg' else 'RGB'
    if p == 'white': wall.data.materials[0] = wall_mat(True)
    render(os.path.join(out, f'{"p" if PHONE else "a"}_{p}.png'))
