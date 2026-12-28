"""Render the open Blender scene under a set of lights and keep the passes a painter needs: light, normals, own colour, hair direction, object ids (an .npz)."""
import bpy, os, struct, json
import numpy as np
from mathutils import Vector
def read_exr(p):
    b = open(p, 'rb').read(); i = 8; h = {}
    def s(i): j = b.index(b'\0', i); return b[i:j].decode(), j + 1
    while b[i]:
        n, i = s(i); t, i = s(i); L = struct.unpack_from('<i', b, i)[0]; h[n] = (t, b[i + 4:i + 4 + L]); i += 4 + L
    i += 1; x0, y0, x1, y1 = struct.unpack('<4i', h['dataWindow'][1]); W, H = x1 - x0 + 1, y1 - y0 + 1
    ch = []; d = h['channels'][1]; j = 0
    while d[j]:
        k = d.index(b'\0', j); ch.append((d[j:k].decode(), struct.unpack_from('<i', d, k + 1)[0])); j = k + 17
    assert h['compression'][1][0] == 0, 'want uncompressed'
    sz = sum({1: 2, 2: 4, 0: 4}[t] for _, t in ch) * W; off = np.frombuffer(b, '<u8', H, i); out = {n: np.empty((H, W), 'f4') for n, _ in ch}
    for y in range(H):
        o = int(off[y]); yy = struct.unpack_from('<i', b, o)[0] - y0; o += 8
        for n, t in ch: dt = {1: '<f2', 2: '<f4', 0: '<u4'}[t]; out[n][yy] = np.frombuffer(b, dt, W, o); o += W * (2 if t == 1 else 4)
    return out
def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def area(p, t, size, power, col):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = lin(col); o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o)
    o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
def shoot(S, out, scale=1, spp=32):
    sc = bpy.context.scene; r = sc.render; os.makedirs(os.path.dirname(out), exist_ok=True)
    for l in S['lights']: area(*l)
    bg = sc.world.node_tree.nodes['Background']
    for k in list(bg.inputs[0].links): sc.world.node_tree.links.remove(k)
    bg.inputs[0].default_value = (*lin(S['world'][0]), 1); bg.inputs[1].default_value = S['world'][1]
    r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x, r.resolution_y = int(1024 * float(scale)), int(1280 * float(scale)); r.resolution_percentage = 100
    r.threads_mode = 'FIXED'; r.threads = 2; c = sc.cycles; c.samples = int(spp); c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.max_bounces = 4; sc.cycles_curves.shape = 'RIBBONS'
    sc.view_settings.view_transform = 'Standard'
    v = bpy.context.view_layer; v.use_pass_normal = v.use_pass_object_index = v.use_pass_z = v.use_pass_diffuse_color = v.use_pass_glossy_direct = True
    aov = v.aovs.add(); aov.name = 'Tan'; aov.type = 'COLOR'
    for m in bpy.data.materials:
        nt = m.node_tree; g = nt.nodes.new('ShaderNodeNewGeometry'); a = nt.nodes.new('ShaderNodeOutputAOV'); a.aov_name = 'Tan'; nt.links.new(g.outputs['Tangent'], a.inputs['Color'])
    i = r.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.exr_codec = 'NONE'; i.use_exr_interleave = True; i.color_depth = '16'
    r.filepath = out + '.exr'; bpy.ops.render.render(write_still=True)
    e = read_exr(out + '.exr'); os.remove(out + '.exr'); L = 'ViewLayer.'
    g = {k.split('.', 1)[1] if '.' in k else k: v_ for k, v_ in e.items()}
    st = lambda n, cs: np.stack([g[n + '.' + c_] for c_ in cs], 2)
    d = dict(rgb=st('Combined', 'RGBA'), n=st('Normal', 'XYZ'), z=g['Depth.Z' if 'Depth.Z' in g else 'Depth.V'], col=st('Diffuse Color', 'RGB') if 'Diffuse Color.R' in g else st('DiffCol', 'RGB'), tan=st('Tan', 'RGB'), gl=st('Glossy Direct', 'RGB') if 'Glossy Direct.R' in g else st('GlossDir', 'RGB'))
    ik = [k for k in g if k.startswith(('IndexOB', 'Object Index'))][0]; d['id'] = np.round(g[ik]).astype('i4')
    names = {o.pass_index: o.name for o in sc.objects}; d['names'] = json.dumps(names)
    np.savez(out, **{k: (v_.astype('f2') if getattr(v_, 'dtype', None) == np.float32 and k != 'z' else v_) for k, v_ in d.items()})
    from PIL import Image
    a = d['rgb']; q = a[..., :3]; s = np.where(q <= .0031308, q * 12.92, 1.055 * np.maximum(q, 1e-6) ** (1 / 2.4) - .055) + (1 - a[..., 3:]) * .12
    Image.fromarray((np.clip(s, 0, 1) * 255).astype('u1')).save(out.replace('.npz', '.png'))
