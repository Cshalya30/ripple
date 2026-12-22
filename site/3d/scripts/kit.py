"""Shared helpers: load Poly Haven CC0 assets, build tinted materials, render passes."""
import bpy, os, math, glob
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); PH = os.path.join(HERE, '..', 'polyhaven')
GREEN = (0.0048, 0.0953, 0.0497)   # #0F5A3F linear
DEEP = (0.0033, 0.0273, 0.0160)    # #0B2E22
CREAM = (0.8963, 0.8550, 0.7758)   # #F4EFE6-ish

def lin(h):
    v = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene

def load(name, loc=(0, 0, 0), rot=0, scale=1, drop=(), keep=None, ground=True, move=None):
    """Import one authored model, optionally keep/drop named parts, sit it on z=loc.z, centred in x/y."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PH, 'models', name, name + '.gltf'))
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.name.startswith('Icosphere') or any(o.name.startswith(d) for d in drop) or (keep and o.type == 'MESH' and not any(o.name.split('.')[0] == k for k in keep)):
            new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    lo = Vector(map(min, zip(*pts))); hi = Vector(map(max, zip(*pts)))
    e = bpy.data.objects.new('E_' + name, None); bpy.context.collection.objects.link(e)
    for o in new:
        if o.parent is None or o.parent not in new: o.parent = e
    c = (lo + hi) / 2; piv = Vector((c.x, c.y, lo.z if ground else c.z))
    e.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(scale, 4) @ Matrix.Translation(-piv)
    e['size'] = [v * scale for v in (hi - lo)]
    return e

def meshes(e): return [o for o in e.children_recursive if o.type == 'MESH']

def tex(nt, name, mp, scale, colorspace='Non-Color', coord='Object', rot=(0, 0, 0)):
    p = glob.glob(os.path.join(PH, 'textures', name, f'{name}_{mp}.*'))[0]
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p, check_existing=True); n.image.colorspace_settings.name = colorspace
    tc = nt.nodes.new('ShaderNodeTexCoord'); m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (scale,) * 3; m.inputs['Rotation'].default_value = rot
    nt.links.new(tc.outputs[coord], m.inputs[0]); nt.links.new(m.outputs[0], n.inputs[0]); return n

def math_node(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]

def mix(nt, f, a, b, mode='MIX'):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
    for s, v in ((n.inputs[0], f), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(v, (int, float)): s.default_value = v
        elif isinstance(v, tuple): s.default_value = (*v[:3], 1)
        else: nt.links.new(v, s)
    return n.outputs[2]

def plane(name, w, h, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o

def camera(loc, target, lens=50, shift=(0, 0)):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.shift_x, c.shift_y = shift
    bpy.context.scene.camera = o; return o

def area(loc, target, size, power, color=(1, 1, 1), sizey=None, spread=180):
    l = bpy.data.lights.new('area', 'AREA'); l.energy = power; l.color = color; l.size = size; l.spread = math.radians(spread)
    if sizey: l.shape = 'RECTANGLE'; l.size_y = sizey
    o = bpy.data.objects.new('area', l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def world(hdr, strength, rot=0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
    e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(PH, 'hdri', hdr + '.hdr'))
    tc = nt.nodes.new('ShaderNodeTexCoord'); m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = math.radians(rot)
    nt.links.new(tc.outputs['Generated'], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = strength

def setup(w, h, samples, look='AgX - Medium High Contrast', exposure=0, transparent=False):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure
    s.render.film_transparent = transparent; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    s.render.use_persistent_data = True; return s

def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); print('RENDERED', path, flush=True)
