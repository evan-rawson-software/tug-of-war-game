"""The commanders' portraits in Ink Legend: the people of tools/blender/v2/commanders/, drawn instead of painted.

  python portrait_ink.py magra odrane ...  [--quick] [--out DIR]     (pip install bpy numpy pillow scipy scikit-image)

A commander's own script builds the person as before; only its last step, shoot, is another one here. It takes five flat pictures of the scene: the bare colours, what shines by itself,
which way each surface looks, how far it is and what it belongs to, and how a white clay copy takes the light. From those it draws: flat colours in three steps
of light with dry-brushed borders, a coloured rim from behind, a heavy pen line round the person, lighter ones where one thing ends on another, and in hair the
gaps between the locks. Without --quick it writes godot/ui/commanders/<id>.webp, 512 x 640 with a clear background, like the painted ones."""
import json, math, os, runpy, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..')); PEOPLE = os.path.join(HERE, '..', 'v2', 'commanders')
QUICK = '--quick' in sys.argv; OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else '/tmp/portrait_ink'
W, H = (512, 640) if QUICK else (1024, 1280)
INK = np.array([.082, .070, .110], np.float32); F = np.float32
# the light from behind on each: the colour their models are lit by in the game's own ink
RIM = {'fenja': '#bfeaff', 'magra': '#ffb45a', 'odrane': '#9fd0ff', 'ilvane': '#8fe6ff', 'hadrum': '#ff9a4a', 'ozrith': '#ff7a4a', 'pell': '#7af0e0', 'ysolt': '#9dffb0', 'veyra': '#ff9a5a', 'oren': '#8fe0ff'}
# faces, drawn finer: middle and radius as parts of the picture's width and height
FACE = {'fenja': (.50, .40, .26), 'magra': (.52, .36, .26), 'odrane': (.55, .34, .24), 'ilvane': (.47, .42, .22), 'hadrum': (.52, .42, .20), 'ozrith': (.45, .40, .28), 'pell': (.52, .38, .26), 'ysolt': (.50, .38, .24), 'veyra': (.55, .36, .26), 'oren': (.50, .38, .26)}


def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)

# ---------- the five pictures ----------
def take(who):
    import bpy
    sc = bpy.context.scene; vl = bpy.context.view_layer; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; r.film_transparent = True
    n = int(os.environ.get('BL_THREADS', '0') or 0)
    if n: r.threads_mode = 'FIXED'; r.threads = n
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_border = False
    s = r.image_settings; s.file_format = 'OPEN_EXR'; s.color_mode = 'RGBA'; s.color_depth = '32'; sc.view_settings.view_transform = 'Raw' if False else 'Standard'
    for o in [o for o in sc.objects if o.type == 'LIGHT' or o.name.startswith('halo')]: bpy.data.objects.remove(o)      # (a halo: a soft glow on a card before an eye)
    if sc.world and sc.world.node_tree:
        for nd in sc.world.node_tree.nodes:
            if nd.type == 'BACKGROUND':
                for l in list(nd.inputs[1].links): sc.world.node_tree.links.remove(l)
                nd.inputs[1].default_value = 0.0
    k = 1
    for o in sc.objects:
        hair = o.type in ('CURVES', 'CURVE') and o.type == 'CURVES'
        o.pass_index = 2 * k + int(hair); k += 1
    json.dump({o.pass_index: o.name for o in sc.objects}, open(os.path.join(OUT, who + '.json'), 'w'))
    if '--names' in sys.argv: sys.exit()

    def render(name, samples, sharp, denoise=False):
        c.samples = samples; c.use_adaptive_sampling = False; c.use_denoising = denoise; c.pixel_filter_type = 'BOX' if sharp else 'BLACKMAN_HARRIS'; c.filter_width = 0.01 if sharp else 1.5
        p = os.path.join(OUT, '%s_%s.exr' % (who, name)); r.filepath = p; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p, check_existing=False); im.colorspace_settings.name = 'Non-Color'; a = np.empty(W * H * 4, F); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)[::-1].copy()

    def over(build):
        m = bpy.data.materials.new('over'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); sh = build(t); t.links.new(sh.outputs[0], out.inputs[0]); vl.material_override = m

    c.max_bounces = 0
    def normals(t):
        g = t.nodes.new('ShaderNodeNewGeometry'); a = t.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = (.5, .5, .5); a.inputs[2].default_value = (.5, .5, .5)
        t.links.new(g.outputs['Normal'], a.inputs[0]); e = t.nodes.new('ShaderNodeEmission'); t.links.new(a.outputs[0], e.inputs[0]); return e
    over(normals); N = render('normal', 16, False)
    def which(t):
        cd = t.nodes.new('ShaderNodeCameraData'); oi = t.nodes.new('ShaderNodeObjectInfo'); x = t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(cd.outputs['View Z Depth'], x.inputs[0]); t.links.new(oi.outputs['Object Index'], x.inputs[1])
        e = t.nodes.new('ShaderNodeEmission'); t.links.new(x.outputs[0], e.inputs[0]); return e
    over(which); D = render('which', 1, True)
    # clay: the key in red, the light from behind in green, the open sky in blue
    c.max_bounces = 1; cam = sc.camera; T = cam.location.copy(); fw = cam.matrix_world.to_quaternion() @ __import__('mathutils').Vector((0, 0, -1)); dist = abs(T.y); T = T + fw * dist
    size = dist * 24 / cam.data.lens if cam.data.sensor_fit == 'VERTICAL' else dist * 36 / cam.data.lens * 1.25; u = size / 5.6
    from mathutils import Vector
    def lamp(loc, col, power, wide):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = power * u * u; l.size = wide * u; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); loc = Vector(loc) * u; o.location = T + loc; o.rotation_euler = (-loc).to_track_quat('-Z', 'Y').to_euler()
    lamp((-6.5, -7.5, 8.0), (1, 0, 0), 2600, 1.4); lamp((6.5, 6.0, 4.0), (0, 1, 0), 3000, 1.4); lamp((7.0, -9.0, -1.0), (0, 0, 1), 1500, 6.0)
    def clay(t): d = t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.8, .8, .8, 1); return d
    over(clay); L = render('clay', 24 if QUICK else 48, False, True)
    # the bare colours: each material's own colour, without light, sheen or shine
    vl.material_override = None; bare = []; c.max_bounces = 0; c.transparent_max_bounces = 8
    for m in bpy.data.materials:
        t = m.node_tree
        if not t or m.name.startswith('over'): continue
        for b in [n for n in t.nodes if n.type in ('BSDF_PRINCIPLED', 'BSDF_HAIR_PRINCIPLED', 'BSDF_DIFFUSE')]:
            i = b.inputs.get('Base Color') or b.inputs.get('Color'); e = t.nodes.new('ShaderNodeEmission')
            if i is None: continue
            if i.links: t.links.new(i.links[0].from_socket, e.inputs[0])
            else: e.inputs[0].default_value = i.default_value
            for l in list(b.outputs[0].links): t.links.new(e.outputs[0], l.to_socket)
            bare.append(e)
    C = render('colour', 24 if QUICK else 48, False)
    for e in bare: e.inputs[1].default_value = 0.0                      # what is left shines by itself
    G = render('glow', 24, False)
    np.savez_compressed(os.path.join(OUT, who + '.npz'), N=N.astype(np.float16), D=D, L=L.astype(np.float16), C=C.astype(np.float16), G=G.astype(np.float16)); return N, D, L, C, G

# ---------- drawing ----------
def calm(a, r, q=8.):
    """A Kuwahara filter: each pixel takes the calmest of the eight wedges round it, which makes flat dabs with firm edges."""
    from scipy.signal import fftconvolve
    n = int(math.ceil(r * 1.6)); Y, X = np.mgrid[-n:n + 1, -n:n + 1].astype(F); g = np.exp(-(X ** 2 + Y ** 2) / (2 * (r * .62) ** 2)); an = np.arctan2(Y, X); one = a.ndim == 2
    if one: a = a[..., None]
    P = np.pad(a, ((n, n), (n, n), (0, 0)), 'edge'); num = 0; den = 0
    for s in range(8):
        d = np.abs((an - s * math.pi / 4 + math.pi) % (2 * math.pi) - math.pi); w = g * np.clip(1.25 - d / (math.pi / 5), 0, 1); w[n, n] = g[n, n] * .4; w /= w.sum()
        m = np.stack([fftconvolve(P[..., c], w, 'same') for c in range(P.shape[2])], -1); m2 = np.stack([fftconvolve(P[..., c] ** 2, w, 'same') for c in range(P.shape[2])], -1)
        k = 1. / (1. + (np.sqrt(np.maximum((m2 - m * m).sum(-1), 0)) * 60) ** q); k = k[..., None] + 1e-9; num = num + m * k; den = den + k
    o = (num / den)[n:-n, n:-n]; return (o[..., 0] if one else o).astype(F)

def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)

def draw(who, N, D, L, C, G):
    from PIL import Image
    from scipy import ndimage as nd
    N, D, L, C, G = (q.astype(F) for q in (N, D, L, C, G)); S = W / 1024.; al = np.clip(C[..., 3], 0, 1); solid = D[..., 3] > .5
    shine = np.clip(G[..., :3].max(-1) * 1.6, 0, 1); own = np.unique(np.round(D[..., 1])[(shine > .8) & solid]).astype(int); idn = np.round(D[..., 1]).astype(int); own = [i for i in own if (shine[(idn == i) & solid] > .5).mean() > .7]
    ghost = np.isin(idn, own) & solid; solid = solid & ~ghost; real = solid      # rings of sound, sparks: they are drawn at the end, over the rest, without a pen line
    solid = nd.binary_closing(np.pad(solid, 12), np.ones((3, 3)), int(5 * S))[12:-12, 12:-12] if ghost.any() else solid
    g = lambda a, s: nd.gaussian_filter(a, s * S)
    fill = lambda a: a[tuple(nd.distance_transform_edt(~real, return_distances=False, return_indices=True))]      # what is outside takes the nearest inside, so no filter sees an edge
    un = lambda a: fill(a[..., :3] / np.maximum(a[..., 3:], 1e-3))
    col = np.clip(un(C), 0, 1); col = np.where(col <= .0031308, col * 12.92, 1.055 * np.maximum(col, 1e-6) ** (1 / 2.4) - .055).astype(F)
    lit = un(L); nrm = un(N) * 2 - 1; ids = fill(np.round(D[..., 1] / np.maximum(D[..., 3], 1e-3))); z = fill(D[..., 0]); hair = (ids.astype(int) % 2 == 1); hs = g(hair.astype(F), 3) > .5
    y, x = np.mgrid[0:H, 0:W].astype(F); fx, fy, fr = FACE.get(who, (.5, .4, .25)); face = np.exp(-(((x / W - fx) ** 2 + ((y / H - fy) * 1.25) ** 2) / fr ** 2) ** 2)
    # flat colours: calmed, then pulled to a few of their own
    c = mix(calm(col, 9 * S), calm(col, 3.2 * S), np.maximum(face * (~hs), 0)); c = few(c, solid, 30)
    # light: broad in hair, close on the rest; a brush's streaks along its borders
    rs = np.random.RandomState(7); st = nd.gaussian_filter(rs.rand(H, W).astype(F), (1.1 * S, 15 * S)); st = nd.rotate(np.pad(st, 300, 'wrap'), 38, reshape=False, order=1)[300:300 + H, 300:300 + W]; st = (st - st.mean()) / st.std()
    key = mix(calm(lit[..., 0], 5 * S)[..., None], calm(lit[..., 0], 11 * S)[..., None], hs.astype(F))[..., 0]
    q = np.quantile(key[solid], .93); key = key / max(q, 1e-3); t = key + st * .028 * (1 - .75 * face * (~hs)); e = .012
    sky = calm(lit[..., 2], 7 * S); sky = sky / max(np.quantile(sky[solid], .9), 1e-3)
    fs = face * (~hs); mid = tidy(ss(.33 - e, .33 + e, t), 900 * S * S); low = tidy(ss(.085 - e, .085 + e, t + .10 * sky + .05 * fs), 900 * S * S); hi = ss(.97 - e, .97 + e, t) * (~hs)
    lumc = c.max(-1, keepdims=True); sat = lumc + (c - lumc) * 1.30; c = np.clip(sat, 0, 1); c = np.clip(c ** np.clip(.74 + .30 * lumc, 0, 1) + .22 * c * (1 - c), 0, 1)
    shade = c * np.array([.64, .57, .70], F); deep = mix(c * np.array([.20, .17, .27], F), INK, .55)
    deep = mix(deep, c * np.array([.36, .28, .40], F), .7 * fs); o = mix(mix(deep, shade, low), c, mid); o = mix(o, np.clip(c * 1.06 + .05, 0, 1), hi)
    # eyes and flames hold their own colour in any shade: they are what the picture is about
    names = json.load(open(os.path.join(OUT, who + '.json'))); bright = [int(i) for i, n in names.items() if n.startswith(('Sphere', 'eye', 'flame'))]; bright = nd.binary_erosion(np.isin(ids.astype(int), bright) & solid, iterations=max(1, int(S)))
    ec = np.clip(col ** .80, 0, 1); el = ec.max(-1, keepdims=True); ec = np.clip(el + (ec - el) * 1.35, 0, 1) * mix(np.full((H, W, 1), .80, F), np.ones((H, W, 1), F), mid); o = mix(o, ec, bright.astype(F))
    # from behind: a hard rim in one bright colour
    back = calm(lit[..., 1], 3 * S); back = back / max(np.quantile(back[solid], .985), 1e-3); near = nd.distance_transform_edt(solid) < np.where(hs, 20, 46) * S
    rim = ss(.50 - e, .50 + e, back + st * .05) * near * ~bright * (1 - .6 * mid); o = mix(o, mix(c, hexc(RIM.get(who, '#ffd9a0')), .72) , rim)
    # lines
    def jump(a, d): return np.maximum.reduce([np.abs(a - np.roll(a, s, ax)) for s, ax in ((d, 0), (-d, 0), (d, 1), (-d, 1))])
    other = np.zeros((H, W), bool)
    for s, ax in ((1, 0), (1, 1)): other |= (ids != np.roll(ids, s, ax)) & ~(hair & np.roll(hair, s, ax))
    far = jump(z, 1); px = (z[solid].max() - z[solid].min()) / 60.
    step = (far > px * 1.6) & ~hs; other &= (far > px * .35) | (np.abs(g(col.mean(-1), 1) - np.roll(g(col.mean(-1), 1), 2, 1)) > .10)
    sn = np.stack([g(nrm[..., i], 1.6) for i in range(3)], -1); crease = np.sqrt(sum(jump(sn[..., i], max(1, int(2 * S))) ** 2 for i in range(3))) > .62; crease &= ~hs
    fold = g(lit[..., 0] + .6 * lit[..., 2], 1.5) - g(lit[..., 0] + .6 * lit[..., 2], 7); fold = ss(.055, .085, -fold * (1 + .6 * face)) * (~hs)      # wrinkles, seams, the edge of an eyelid
    raw = lit[..., 0] + .45 * lit[..., 2]; raw = raw / (g(raw, 16) + .06 * np.quantile(raw[solid], .98)); dark = col.max(-1) * .5 + np.clip(raw, 0, 2) * .22
    band = lambda a, b: g(dark, a) - g(dark, b)
    strand = np.maximum(ss(.030, .050, -band(1.7, 7.5)), ss(.034, .056, -band(3.6, 13))) * hs                    # the gaps between locks, fine ones and the ones between plaits
    o = mix(o, np.clip(shade * 1.05, 0, 1), ss(.026, .044, band(1.7, 7.5)) * hs * (1 - low) * .85)      # and in the dark, the locks that catch some light
    press = .55 + .45 * np.clip(.5 + g(rs.rand(H, W).astype(F) - .5, 34) * 34 * S * 3.2, 0, 1)
    def pen(m, w): d = nd.distance_transform_edt(~clean(m, int(44 * S))); return np.clip(w * S * press + .6 - d, 0, 1)
    ln = np.maximum.reduce([pen(other & solid, 3.4), pen(step & solid, 3.0), pen(crease & solid, 1.5) * .9, clean_soft(fold, int(110 * S * S)) * .92, clean_soft(strand, int(46 * S)) * .9])
    o = mix(o, INK, ln)
    # round everything: a heavy line outside, heavier below and away from the light
    grown = g(solid.astype(F), 1.2) > .5; dout = nd.distance_transform_edt(~grown); din = nd.distance_transform_edt(grown); gx = g(solid.astype(F), 6); vy, vx = np.gradient(gx); w = (6.2 + 3.0 * np.clip((-vx * .6 - vy * .8) * 26, -1, 1)) * S * (.75 + .5 * press)
    a = np.clip(w + .5 - dout, 0, 1); o = mix(o, INK, np.clip(np.maximum((~grown).astype(F), 2.2 * S + .5 - din), 0, 1)); a = np.where(grown, 1, a)
    if ghost.any():
        tint = G[..., :3] / np.maximum(G[..., :3].max(-1, keepdims=True), 1e-3); tint = np.where(tint <= .0031308, tint * 12.92, 1.055 * np.maximum(tint, 1e-6) ** (1 / 2.4) - .055); tint = tint[tuple(nd.distance_transform_edt(~ghost, return_distances=False, return_indices=True))]
        d = nd.distance_transform_edt(~ghost); inn = nd.distance_transform_edt(ghost); k = np.clip(2.2 * S + .5 - d, 0, 1); o = mix(o, mix(tint, np.ones(3, F), np.clip(inn / (3.5 * S), .25, .85)), k); a = np.maximum(a, k)
    a[-2:] = a[-3]; im = np.concatenate([np.clip(o, 0, 1), a[..., None]], -1)
    if W > 512:
        p = im.copy(); p[..., :3] *= p[..., 3:]; f = W // 512; p = p.reshape(640, f, 512, f, 4).mean((1, 3)); p[..., :3] /= np.maximum(p[..., 3:], 1e-3); im = np.clip(p, 0, 1)
    im = Image.fromarray((im * 255 + .5).astype(np.uint8), 'RGBA'); im.save(os.path.join(OUT, who + '.png'))
    if not QUICK and '--try' not in sys.argv: im.save(os.path.join(REPO, 'godot', 'ui', 'commanders', who + '.webp'), quality=94, method=6)
    print('PORTRAIT', who, im.size)

def clean(m, least):
    from scipy import ndimage as nd
    n, k = nd.label(m, np.ones((3, 3))); s = np.bincount(n.ravel()); s[0] = 0; return s[n] >= least
def tidy(a, least): b = a > .5; keep = clean(b, least) & ~(clean(~b, least) ^ ~b) | (~b & ~clean(~b, least)); return np.where(keep == b, a, keep.astype(F))      # no specks of light in shade or of shade in light
def clean_soft(a, least): return a * clean(a > .35, least)

def few(c, solid, k):
    """The picture in k of its own colours (k-means), so that big shapes are one flat colour; colours that differ a lot keep apart."""
    rs = np.random.RandomState(3); P = c[solid][::7]; M = P[rs.choice(len(P), k, False)]
    for _ in range(14):
        i = ((P[:, None] - M[None]) ** 2).sum(-1).argmin(1); M = np.stack([P[i == j].mean(0) if (i == j).any() else P[rs.randint(len(P))] for j in range(k)])
    out = np.empty_like(c)
    for y in range(0, c.shape[0], 64): b = c[y:y + 64].reshape(-1, 3); out[y:y + 64] = M[((b[:, None] - M[None]) ** 2).sum(-1).argmin(1)].reshape(-1, c.shape[1], 3)
    return (out * .82 + c * .18).astype(F)

def one(who):
    os.makedirs(OUT, exist_ok=True); saved = os.path.join(OUT, who + '.npz')
    if '--redraw' in sys.argv and os.path.exists(saved): q = np.load(saved); draw(who, *(q[k] if k in q else q['C'] * 0 for k in 'NDLCG')); return
    sys.path.insert(0, PEOPLE); script = os.path.join(PEOPLE, who + '.py'); kit = __import__('portrait_kit_b' if 'portrait_kit_b' in open(script).read() else 'portrait_kit')
    def a(slug, *_, **__): draw(who, *take(who))
    def b(name, target, width, *_, dist=16., up=0., **__):
        import bpy
        from mathutils import Vector
        sc = bpy.context.scene; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; T = Vector(target); cam.location = T + Vector((0, -dist, up))
        cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 36 * dist / width; cam.data.clip_end = 100; bpy.context.view_layer.update(); draw(who, *take(who))
    kit.shoot = b if kit.__name__.endswith('_b') else a; runpy.run_path(script, run_name='__main__')

if __name__ == '__main__':
    names = [q for i, q in enumerate(sys.argv[1:], 1) if not q.startswith('--') and sys.argv[i - 1] != '--out']
    if len(names) == 1: one(names[0])
    else:
        import subprocess
        for q in names: subprocess.run([sys.executable, os.path.abspath(__file__), q] + [v for v in sys.argv[1:] if v not in names], check=True)      # a fresh Blender for each
