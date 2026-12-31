"""Light, camera and render for the valley. See scene_valley.py."""
import bpy, sys, math, json, pathlib, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index('--') + 1:]; OUT, W, H, SPP = A[0], int(A[1]), int(A[2]), int(A[3]); PHONE = 'phone' in A; S = bpy.context.scene; C = S.collection
land = np.load(pathlib.Path(bpy.data.filepath).parent / 'land.npz'); Z = land['Z']; X0, Y0, SZ, n = -70.0, -45.0, 140.0, 1024; FAC, BUY, STL, BNK, ORD = (-1.5, 5), (-15.5, 17), (13, 19), (9.5, -1.5), (-14, -1)
def at(px, py): i, j = int(np.clip((px - X0) / SZ * n, 0, n - 1)), int(np.clip((py - Y0) / SZ * n, 0, n - 1)); return Z[j, i]
# ---------- light: low sun from the back left, cool fill
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sk = nt.nodes.new('ShaderNodeTexSky'); d = Vector((.82, -.14, -.62)).normalized()
for a_, v_ in (('sky_type', 'MULTIPLE_SCATTERING'), ('sun_disc', False), ('sun_elevation', math.asin(-d.z)), ('sun_rotation', math.atan2(-d.x, -d.y)), ('air_density', 1.2), ('aerosol_density', 1.6), ('altitude', 300)):
    try: setattr(sk, a_, v_)
    except Exception as e: print('sky', a_, e)
hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .85; nt.links.new(sk.outputs[0], hs.inputs['Color']); nt.links.new(hs.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .21
q = bpy.data.lights.new('sun', 'SUN'); q.energy = 13; q.angle = .011; q.color = (1, .88, .72); o = bpy.data.objects.new('sun', q); C.objects.link(o); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.cameras.new('cam'); co_ = bpy.data.objects.new('cam', cam); C.objects.link(co_); S.camera = co_; cam.clip_end = 400
if PHONE: loc, aim, cam.lens = (-1.2, -44, 47), (-1.2, 6.2, 0), 46; cam.shift_y = .125
else: loc, aim, cam.lens = (1.8, -40, 32), (1.8, 4.2, 0), 28.2; cam.shift_x, cam.shift_y = -.052, .062
co_.location = loc; co_.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
S.render.threads_mode = 'FIXED'; S.render.threads = 6; S.cycles.volume_bounces = 0; S.render.engine = 'CYCLES'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.cycles.use_adaptive_sampling = True; S.cycles.sample_clamp_indirect = 4; S.render.resolution_x, S.render.resolution_y = W, H; S.render.resolution_percentage = 100
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .1; S.render.filepath = OUT; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_depth = '16'
bpy.context.view_layer.update()
def pr2(x, y, dz=0): v = world_to_camera_view(S, co_, Vector((x, y, float(at(x, y)) + dz))); return [round(v.x, 5), round(1 - v.y, 5)]
json.dump({'places': {k: pr2(*v, h) for k, v, h in (('factory', (FAC[0], FAC[1] + .6), 1.8), ('buyer', BUY, 1.4), ('steel', STL, 1.5), ('bank', BNK, 2.1), ('order', ORD, 1.3))}, 'routes': {k: [pr2(*p, .06) for p in land['r_' + k]] for k in ('buyer', 'steel', 'bank', 'order')}}, open(OUT.replace('.png', '.json'), 'w'))
# distance picture, for morning mist
yy, xx = np.mgrid[0:H // 4, 0:W // 4]; fr = [co_.matrix_world @ v for v in cam.view_frame(scene=S)]; org = co_.matrix_world.translation; tr, br, bl, tl = [np.array(v - org) for v in fr]; a, b = (xx + .5) / (W // 4), (yy + .5) / (H // 4)
dirs = tl[None, None] * ((1 - a) * (1 - b))[..., None] + tr * (a * (1 - b))[..., None] + bl * ((1 - a) * b)[..., None] + br * (a * b)[..., None]; dirs /= np.linalg.norm(dirs, axis=2, keepdims=True); t = -org.z / np.minimum(dirs[..., 2], -1e-3); np.save(OUT.replace('.png', '_dist.npy'), np.stack([t, org.x + t * dirs[..., 0], org.y + t * dirs[..., 1]]).astype(np.float32))
bpy.ops.render.render(write_still=True)
