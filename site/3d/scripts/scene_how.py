"""How it works: a rack of steel and a press under a lamp, on the same painted wall.
Args: outdir width samples passes(comma: on,off,white) [phone]. on = steel in, lamp lit. off = rack empty, lamp dark."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
A = sys.argv[sys.argv.index('--') + 1:]; out, W, S, passes = A[:4]; W, S = int(W), int(S); PHONE = len(A) > 4
# picture size, pixels per metre, floor line and bank limit line, all in page pixels
PW, PH_, PPM, FLOOR, LIM = (390, 720, 110, 690, 290) if PHONE else (1440, 860, 240, 800, 330)
sc = reset(); LINE = (FLOOR - LIM) / PPM
px = lambda x: (x - PW / 2) / PPM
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
props = []
def P(*a, **k): e = load(*a, **k); props.append(e); return e
RX, CX = (px(112), px(272)) if PHONE else (px(1015), px(1262))
P('worn_metal_rack', (RX, -.36, 0), scale=.9); P('tool_cart', (CX, -.52, 0), scale=.85); P('drill_press_01', (CX - .1, -.50, .81), 0, .92)
bpy.context.view_layer.update()
# ---- the steel lot: tubes stacked on the rack's real shelves (heights found by dropping a ray)
dg = bpy.context.evaluated_depsgraph_get(); rack = meshes(props[0]); z = 1.9; shelves = []
while z > 0:
    hit, loc, nor, _, ob, _ = sc.ray_cast(dg, Vector((RX + .05, -.36, z)), Vector((0, 0, -1)))
    if not hit or loc.z < .02: break
    if nor.z > .7 and ob in rack and (not shelves or shelves[-1] - loc.z > .15): shelves.append(loc.z)
    z = loc.z - .03
print('SHELVES', [round(v, 2) for v in shelves], flush=True)
tubes = []; D = .115
for si, h in enumerate(shelves[1:4]):
    for row, n in enumerate((4, 3, 2) if si else (4, 3)):
        for i in range(n):
            e = load('modular_industrial_pipes_01', (0, 0, 0), keep=['modular_industrial_pipes_01_pipe01'], ground=False); tubes.append(e)
            k = D / .21; ln = .80 / .86
            e.matrix_world = Matrix.Translation((RX + .012 * ((i * 7 + row * 3 + si) % 3 - 1), -.36 + (i - (n - 1) / 2) * D, h + D / 2 + row * D * .87)) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Diagonal((k, k, ln, 1)) @ e.matrix_world
lampx = CX - .1; bulb = None
if not PHONE:
    lamp = P('hanging_industrial_lamp', (lampx, -.62, 2.12), 0, .9)
# ---- same low sun as the hero, falling on the machines and leaving the chart in even light
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.4; sun.angle = math.radians(.9); sun.color = (1, .80, .56); so = bpy.data.objects.new('sun', sun); bpy.context.collection.objects.link(so)
SD = Vector((.62, .72, -.36)).normalized(); so.rotation_euler = SD.to_track_quat('-Z', 'Y').to_euler()
gm = bpy.data.materials.new('blk'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .02, 1)
def bar(x, z, w, h):
    D = 6.0; t = D / SD.y; o = plane('gobo', w, h, (x - SD.x * t, -D, z - SD.z * t), (math.pi/2, 0, 0)); o.data.materials.append(gm); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
L, R, B, T = (px(40), px(230), .1, 1.9) if PHONE else (px(895), px(1205), .15, 1.85)
bar(L - 8, 5, 16, 40); bar(R + 8, 5, 16, 40); bar(1, T + 10, 40, 20); bar(1, B - 5.5, 40, 11); bar((L + R) / 2, 3, .06, 12); bar(1, (B + T) / 2, 12, .05)
area((-6, -6, 6), (0, 0, 1.4), 5, 640, (1, .93, .80)); area((5, -7, 5), (1, 0, 1), 6, 270, (1, .92, .80)); world('empty_warehouse_01', .30, 40)
# ---- the lamp over the press
sp = bpy.data.lights.new('lamp', 'SPOT'); sp.energy = 330 if PHONE else 420; sp.color = (1, .74, .42); sp.spot_size = math.radians(104); sp.spot_blend = .55; sp.shadow_soft_size = .07
lo = bpy.data.objects.new('lamp', sp); bpy.context.collection.objects.link(lo); lo.location = (lampx, -.62, 2.09)
lo.rotation_euler = Vector((0, .1, -1)).to_track_quat('-Z', 'Y').to_euler()
gl = bpy.data.materials.new('glow'); gl.use_nodes = True; gb = gl.node_tree.nodes['Principled BSDF']; gb.inputs['Emission Color'].default_value = (1, .78, .45, 1); gb.inputs['Emission Strength'].default_value = 9
H = round(W * PH_ / PW); setup(W, H, S, exposure=.42); camera((0, -16, 1.45), (0, 0, 1.45), lens=16 * 36 * PPM / PW, shift=(0, ((FLOOR - PH_ / 2) / PPM - 1.45) * PPM / max(PW, PH_)))
sc.camera.data.sensor_fit = 'HORIZONTAL'; sc.camera.data.shift_y *= max(PW, PH_) / PW
glass = [(o, i, s.material) for o in meshes(props[-1]) for i, s in enumerate(o.material_slots) if s.material and 'glass' in s.material.name] if not PHONE else []
for p in passes.split(','):
    lit = p == 'on'
    lo.hide_render = not lit
    for e in tubes:
        for m in meshes(e): m.hide_render = not lit
    for o, i, m in glass: o.material_slots[i].material = gl if lit else m
    if p == 'white': wall.data.materials[0] = wall_mat(True)
    render(os.path.join(out, f'{"hp" if PHONE else "h"}_{p}.png'))
