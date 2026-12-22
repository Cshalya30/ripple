"""The enamel signs and steel chain, shared by any scene that hangs them. Call after reset()."""
from kit import *
def make_steel():
    steel = bpy.data.materials.new('steel'); steel.use_nodes = True; b = steel.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .38; b.inputs['Base Color'].default_value = (.30, .29, .27, 1); return steel
def enamel(n):
    m = bpy.data.materials.new('en' + n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(HERE, '..', 'textures_own', f'board_{n}.png')); uv = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(uv.outputs[0], i.inputs[0])
    # chips: rust shows through near the rim and in a few random spots
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], s.inputs[0]); ed = [math_node(nt, 'ABSOLUTE', math_node(nt, 'SUBTRACT', s.outputs[k], .5)) for k in (0, 1)]
    e = math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', math_node(nt, 'MAXIMUM', *ed), .43), 5.2, True)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5.5; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .68; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs[1].default_value = (int(n) * 3.7, 0, 0); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0])
    chip = math_node(nt, 'GREATER_THAN', math_node(nt, 'ADD', nz.outputs[0], e), .775)
    rust = tex(nt, 'rusty_metal_02', 'Diffuse', 1.2, 'sRGB').outputs[0]
    nt.links.new(mix(nt, chip, i.outputs[0], rust), b.inputs['Base Color'])
    nt.links.new(math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', chip, .6), .17), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .06
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .004; bp.inputs['Strength'].default_value = .6; nt.links.new(math_node(nt, 'SUBTRACT', 1, chip), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
BW, BH = 1.5, .975
def board(n, loc, yaw=0, roll=0, scale=1):
    """Pressed-steel sign: a dished grid with rounded corners and a rolled rim, UVs matching the painted face."""
    N, M = 60, 40; vs = []; fs = []; R = .075
    for j in range(M + 1):
        for i in range(N + 1):
            u, v = i / N - .5, j / M - .5; x, z = u * BW, v * BH; dx, dz = max(abs(x) - (BW/2 - R), 0), max(abs(z) - (BH/2 - R), 0); q = math.hypot(dx, dz)
            if q > R: x = math.copysign(BW/2 - R + dx * R / q, x); z = math.copysign(BH/2 - R + dz * R / q, z)
            rim = min(BW/2 - abs(x), BH/2 - abs(z)); y = -.020 * (1 - (2*u)**4) * (1 - (2*v)**4) + (.012 if rim < .012 else 0); vs.append((x, y, z))
    for j in range(M):
        for i in range(N): k = j * (N + 1) + i; fs.append((k, k + 1, k + N + 2, k + N + 1))
    me = bpy.data.meshes.new('b' + n); me.from_pydata(vs, [], fs); uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li, vi in zip(p.loop_indices, p.vertices): uv.data[li].uv = ((vi % (N + 1)) / N, (vi // (N + 1)) / M)
    o = bpy.data.objects.new('board' + n, me); bpy.context.collection.objects.link(o); o.data.materials.append(enamel(n)); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012; so.offset = 1
    o.scale = (scale,) * 3; o.location = loc; o.rotation_euler = (0, math.radians(roll), math.radians(yaw)); bpy.context.view_layer.update(); return o
def link_mesh():
    steel = make_steel()
    bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.0058, major_segments=20, minor_segments=8); o = bpy.context.object; o.scale = (1, 1.55, 1); bpy.ops.object.transform_apply(scale=True)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(steel); m = o.data; bpy.data.objects.remove(o); return m
LM = None
def chain(p, q, sag=0):
    global LM; made = []
    if LM is None: LM = link_mesh()
    p, q = Vector(p), Vector(q); n = max(2, int((q - p).length * (1 + sag) / .054)); pts = [p.lerp(q, t / n) - Vector((0, 0, 4 * sag * (t / n) * (1 - t / n))) for t in range(n + 1)]
    for k in range(n):
        o = bpy.data.objects.new('l', LM); bpy.context.collection.objects.link(o); o.location = (pts[k] + pts[k + 1]) / 2
        made.append(o); o.rotation_euler = ((pts[k + 1] - pts[k]).to_track_quat('Y', 'Z') @ Matrix.Rotation(math.pi / 2 * (k % 2), 4, 'Y').to_quaternion()).to_euler()
    return made
def corners(o):
    """Hook points of a hung board: top-left, bottom-left, top-right, bottom-right."""
    return [o.matrix_world @ Vector((s * (BW/2 - .13), 0, t * (BH/2 - .03))) for s in (-1, 1) for t in (1, -1)]
