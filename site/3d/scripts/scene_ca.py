"""The CA's desk from straight above: one large statement sheet the page writes on, other clients' sheets under it. 1 unit = 100 page pixels, flat camera.
Args: outdir width samples [phone]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
A = sys.argv[sys.argv.index('--') + 1:]; out, W, S = A[0], int(A[1]), int(A[2]); PHONE = len(A) > 3
PW, PHT = (390, 1060) if PHONE else (1440, 900)
sc = reset(); X = lambda x: (x - PW / 2) / 100; Y = lambda y: (PHT / 2 - y) / 100
# ---- desk top: the same painted steel as the owner's desk, in the wall's cream
top = plane('top', 40, 30, (0, 0, 0)); m = bpy.data.materials.new('top'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
d = tex(nt, 'blue_metal_plate', 'Diffuse', .11, 'sRGB'); bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(d.outputs[0], bw.inputs[0]); rng = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(bw.outputs[0], rng.inputs[0]); [setattr(rng.inputs[i], 'default_value', v) for i, v in ((1, .05), (2, .5), (3, .84), (4, 1.10))]
gr = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(rng.outputs[0], gr.inputs[i]) for i in range(3)]
nt.links.new(mix(nt, 1.0, lin('#D9C7A2'), gr.outputs[0], 'MULTIPLY'), b.inputs['Base Color']); ro = tex(nt, 'blue_metal_plate', 'Rough', .11); nt.links.new(math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', ro.outputs[0], .5), .34), b.inputs['Roughness'])
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .5; nt.links.new(tex(nt, 'blue_metal_plate', 'nor_gl', .11).outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal']); top.data.materials.append(m)
def P(n, x, y, z, rot, scale, keep=None):
    e = load(n, (0, 0, 0), keep=keep); s = scale if isinstance(scale, tuple) else (scale,) * 3
    e.matrix_world = Matrix.Translation((X(x), Y(y), z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Diagonal((*s, 1)) @ e.matrix_world; return e
def sheet(x, y, w, h, z, rot, thick=3): return P('office_notepads', x, y, z, rot, (w / 21, h / 29, thick), ['office_notepads_a4_stack'])
if PHONE:
    sheet(200, 700, 366, 640, .0, 2.6); sheet(195, 696, 362, 660, .07, 0, 4)
else:
    sheet(1066, 470, 690, 800, .0, 3.4); sheet(1030, 462, 690, 800, .06, -2.2); sheet(1040, 450, 700, 804, .12, 0, 4)
    P('binder_notebook', 128, 884, 0, 14, 17, ['binder_notebook_closed']); P('stationery_supplies', 520, 800, .0, 24, 26, ['stationery_supplies_pen_red'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 6.4; sun.angle = math.radians(1.1); sun.color = (1, .86, .68); so = bpy.data.objects.new('sun', sun); bpy.context.collection.objects.link(so)
SD = Vector((.74, -.42, -.62)).normalized(); so.rotation_euler = SD.to_track_quat('-Z', 'Y').to_euler()
gm = bpy.data.materials.new('blk'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .02, 1)
def bar(x, y, w, h, a=0):
    H = 14; t = H / -SD.z; o = plane('gobo', w, h, (x - SD.x * t, y - SD.y * t, H), (0, 0, math.radians(a))); o.data.materials.append(gm); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
if PHONE: bar(0, Y(330), 60, .20, -14); bar(X(500), 0, 1.2, 60, -14)
else: bar(X(610), 0, .30, 60, -14); bar(0, Y(80), 60, .30, -14); bar(X(1500), 0, 1.4, 60, -14)
area((-9, 9, 14), (0, 0, 0), 9, 760, (1, .95, .86)); area((9, -8, 16), (0, 0, 0), 12, 520, (.90, .95, 1)); world('empty_warehouse_01', .32, 40)
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'AREA': o.visible_glossy = False
setup(W, round(W * PHT / PW), S, exposure=.2); c = camera((0, 0, 30), (0, 0, 0)); c.rotation_euler = (0, 0, 0); c.data.type = 'ORTHO'; c.data.ortho_scale = max(PW, PHT) / 100
render(os.path.join(out, ('cp' if PHONE else 'c') + '.png'))
