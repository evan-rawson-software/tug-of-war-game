# "Carved Idol": Magra Thousand-Tents as a carved, painted and gilded wooden figurehead.
#
#   python3 carved_idol.py                   build, light, render final.png (1024 x 1280, clear background)
#   python3 carved_idol.py --only head --half --s 16      quick look at one part; --crop x0,y0,x1,y1 a detail; --save f.blend / --load f.blend skip the build (--relight: new lights)
#
# needs bust_core.py beside it and portrait_kit.py. How it is carved: a signed-distance sculpt gives the block-out; carve() turns it into a mesh about one
# pixel fine, cuts it into flat planes, runs gouge strokes over them and lays V-cuts along drawn curves, and notes where paint is worn and wax sits.
# For a second commander: keep carve(), strand(), scale rows, beads, wood(), gilt() and the lights; rewrite the block-out, the V-cut curves and the paint map.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bust_core import *
HERE = os.path.dirname(os.path.abspath(__file__))

ONLY = opt('--only', 'all')
PAL = dict(moss='#6f8240', moss_dk='#3f5a30', moss_lt='#8ca052', oxide='#a5341f', black='#2b2019', soot='#3b2c22', ochre='#c98d34', chalk='#e8dcc0', blue='#47707a', wood='#b98650', wood_dk='#7d4c26', wax='#160d07')

# ---------------------------------------------------------------- materials
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new
    def put(n, i, v):
        if v is None: return
        if isinstance(v, (int, float, tuple)): n.inputs[i].default_value = v
        else: L(v, n.inputs[i])
    def M(op, x, y=None, z=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((x, y, z)): put(n, i, v)
        return n.outputs[0]
    def attr(k): n = N('ShaderNodeAttribute'); n.attribute_name = k; return n
    def ramp(x, a, b_, c=0.0, d=1.0): n = N('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [put(n, i, v) for i, v in enumerate((x, a, b_, c, d))]; return n.outputs[0]
    def mixc(t, a, b_, kind='MIX'):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = kind; put(n, 0, t); put(n, 6, a); put(n, 7, b_); return n.outputs[2]
    def noise_(vec, s, det=2, dist=0.0): n = N('ShaderNodeTexNoise'); L(vec, n.inputs['Vector']); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dist; return n.outputs[0]
    P = N('ShaderNodeNewGeometry').outputs['Position']
    def scaled(v): n = N('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; L(P, n.inputs[0]); n.inputs[1].default_value = v; return n.outputs[0]
    return m, b, N, L, M, attr, ramp, mixc, noise_, P, scaled
rgba = lambda h: tuple(float(v) for v in lin(h)) + (1.0,)

def grain(N, L, M, ramp, mixc, noise_, P, scaled):
    """Lime wood, the grain upright: (colour, fine pores 0..1, rings 0..1)."""
    w = noise_(scaled((0.9, 0.9, 0.22)), 1.6, 2); sx = N('ShaderNodeSeparateXYZ'); L(P, sx.inputs[0])
    d = M('SQRT', M('ADD', M('POWER', M('SUBTRACT', sx.outputs[0], 0.7), 2.0), M('POWER', M('SUBTRACT', sx.outputs[1], 1.6), 2.0)))
    ring = M('FRACT', M('ADD', M('MULTIPLY', d, 7.0), M('MULTIPLY', w, 5.0))); ring = M('POWER', ring, 2.2)
    pores = noise_(scaled((38, 38, 2.2)), 1.0, 3)
    c = mixc(ring, rgba(PAL['wood']), rgba(PAL['wood_dk'])); c = mixc(ramp(pores, 0.45, 0.75, 0.0, 0.55), c, rgba('#5a3318')); return c, pores, ring

def wood(name, rough=0.62, chip=1.0):
    """Milk paint over wood: attribute Col is the paint, Wear shows the wood, Wax darkens the cuts."""
    m, b, N, L, M, attr, ramp, mixc, noise_, P, scaled = nodes(name); wc, pores, ring = grain(N, L, M, ramp, mixc, noise_, P, scaled)
    fine = noise_(scaled((14, 14, 5)), 1.0, 4); streak = noise_(scaled((30, 30, 2.5)), 1.0, 2)
    f = M('ADD', M('ADD', attr('Wear').outputs['Fac'], M('MULTIPLY', M('SUBTRACT', fine, 0.5), 1.1 * chip)), M('MULTIPLY', M('SUBTRACT', streak, 0.5), 0.7 * chip)); bare = ramp(f, 0.50, 0.60)
    paint = mixc(ramp(streak, 0.35, 0.75, 0.0, 0.22), attr('Col').outputs['Color'], rgba(PAL['wax'])); paint = mixc(M('MULTIPLY', ramp(f, 0.30, 0.50), 0.35), paint, rgba(PAL['wood']))
    c = mixc(bare, paint, wc); c = mixc(attr('Wax').outputs['Fac'], c, rgba(PAL['wax'])); L(c, b.inputs['Base Color'])
    L(M('SUBTRACT', rough, M('MULTIPLY', bare, 0.16)), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = 0.4
    h = M('ADD', M('MULTIPLY', pores, -0.004), M('MULTIPLY', bare, -0.004)); h = M('ADD', h, M('MULTIPLY', ring, -0.0015))
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 1.0; L(h, bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m

def gilt(name):
    """Gold leaf over red bole over wood: worn on the edges, dark wax in the cuts, the faint overlaps of the leaves."""
    m, b, N, L, M, attr, ramp, mixc, noise_, P, scaled = nodes(name); wc, pores, ring = grain(N, L, M, ramp, mixc, noise_, P, scaled)
    fine = noise_(scaled((16, 16, 9)), 1.0, 4); f = M('ADD', attr('Wear').outputs['Fac'], M('MULTIPLY', M('SUBTRACT', fine, 0.5), 1.0)); bole = ramp(f, 0.56, 0.66); bare = ramp(f, 0.78, 0.88)
    br = N('ShaderNodeTexBrick'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0.0); L(P, mp.inputs[0]); L(mp.outputs[0], br.inputs['Vector']); br.inputs['Scale'].default_value = 1.7; br.inputs['Mortar Size'].default_value = 0.006; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (0.90, 0.86, 0.80, 1); br.inputs['Mortar'].default_value = (0.86, 0.70, 0.52, 1)
    g = mixc(1.0, rgba('#ffba42'), br.outputs[0], 'MULTIPLY'); c = mixc(bole, g, rgba('#7c2616')); c = mixc(bare, c, wc); c = mixc(attr('Wax').outputs['Fac'], c, rgba('#2a1508')); L(c, b.inputs['Base Color'])
    mt = M('MULTIPLY', M('SUBTRACT', 1.0, bole), M('SUBTRACT', 1.0, attr('Wax').outputs['Fac'])); L(mt, b.inputs['Metallic']); L(M('ADD', 0.30, M('MULTIPLY', noise_(P, 6, 3), 0.18)), b.inputs['Roughness'])
    h = M('ADD', M('MULTIPLY', noise_(P, 24, 3), 0.004), M('MULTIPLY', bole, -0.003)); bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = 1.0; bp.inputs['Strength'].default_value = 1.0; L(h, bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m

def put_mesh(name, V, F, col, wear, wax, mat, smooth_=True):
    o = raw_mesh(name, V, F, np.clip(col, 0, 1), mat, smooth_); me = o.data
    for k, v in (('Wear', wear), ('Wax', wax)): a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(np.broadcast_to(v, len(V)), 0, 1).astype(np.float32))
    return o

class Parts:
    """Many small carved pieces in one object."""
    def __init__(s): s.V, s.F, s.C, s.W, s.X, s.n = [], [], [], [], [], 0
    def add(s, V, F, C, wear, wax):
        s.V.append(V); s.F.append(F + s.n); s.C.append(np.broadcast_to(C, V.shape)); s.W.append(np.broadcast_to(wear, len(V))); s.X.append(np.broadcast_to(wax, len(V))); s.n += len(V)
    def mesh(s, name, mat): return put_mesh(name, *[np.concatenate(q) for q in (s.V, s.F, s.C, s.W, s.X)], mat)

# ---------------------------------------------------------------- the carver
def subdivide(V, F):
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E.sort(1); key = E[:, 0].astype(np.int64) * len(V) + E[:, 1]; u, inv = np.unique(key, return_inverse=True)
    mid = (V[u // len(V)] + V[u % len(V)]) / 2; k = len(F); a, b, c = inv[:k] + len(V), inv[k:2 * k] + len(V), inv[2 * k:] + len(V)
    return np.vstack([V, mid]), np.vstack([np.stack([F[:, 0], a, c], 1), np.stack([a, F[:, 1], b], 1), np.stack([c, b, F[:, 2]], 1), np.stack([a, b, c], 1)])

def darts(P, N, w, l, dirs, seed):
    """Stroke middles spread over a surface: about w apart across the stroke and l along it."""
    rnd = np.random.RandomState(seed); n = min(len(P), 60000); i = rnd.choice(len(P), n, replace=False); Q, D, Nn = P[i], dirs[i], N[i]; S = np.cross(D, Nn); T = cKDTree(Q); dead = np.zeros(n, bool); out = []
    for j in range(n):
        if dead[j]: continue
        out.append(j); q = np.array(T.query_ball_point(Q[j], l)); d = Q[q] - Q[j]; dead[q[((d @ D[j]) / l) ** 2 + ((d @ S[j]) / w) ** 2 < 1]] = True
    return Q[out], D[out], Nn[out], S[out]

def carve(s, name, paint, mat, view, gap=0.24, flat_=1.0, stroke=(0.075, 0.24, 0.009), comb=None, cuts=(), levels=2, seed=1, keep=None, extra=None, wear=1.0):
    """The sculpt s as a carved mesh. gap: size of the flat planes (a number or a function of the points), flat_ how flat (0..1 or a function); stroke: gouge
    width, length, depth; comb(P) -> way the gouge runs; cuts: (points, width, depth) V-cuts; paint(P, N) -> colours; extra(P, N) -> (offset, wear, wax) more relief."""
    v, f, _, _ = measure.marching_cubes(np.pad(s.D, 1, constant_values=9.0), 0.0); lab = pk._components(len(v), f); cnt = np.bincount(lab); f = f[(cnt[lab] > 200)[f].all(1)]
    C3 = ndimage.spline_filter(s.D, order=3, output=np.float32); at = lambda Q: ndimage.map_coordinates(C3, ((Q - s.lo) / s.h).T, order=3, prefilter=False, mode='nearest')
    def grad(Q): e = 0.8 * s.h; g = np.stack([at(Q + e * k) - at(Q - e * k) for k in np.eye(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    V = ((v - 1) * s.h + s.lo).astype(np.float64); n0 = grad(V); front = (n0 @ A(view)) > -0.15
    if keep is not None: front &= keep(V)
    fr = front[f].any(1); back, f = f[~fr], f[fr]; u, inv = np.unique(f, return_inverse=True); Vb = V.copy(); V, f = V[u], inv.reshape(f.shape)
    for _ in range(levels - (1 if '--rough' in ARG else 0)): V, f = subdivide(V, f)
    for _ in range(2): N = grad(V); V = V - N * np.clip(at(V), -0.02, 0.02)[:, None]
    N = grad(V); off = np.zeros(len(V)); wr = np.zeros(len(V)); wx = np.zeros(len(V)); fl = flat_(V) if callable(flat_) else np.full(len(V), float(flat_))
    # flat planes: each point goes to the plane laid at the nearest site
    if gap is not None:
        rnd = np.random.RandomState(seed); i = rnd.choice(len(V), min(len(V), 40000), replace=False); Q = V[i]; g = gap(Q) if callable(gap) else np.full(len(Q), float(gap)); wd_ = max(float(np.median(g)) * 0.30, 1.5 * s.h); bw = ndimage.gaussian_filter(s.D, wd_ / s.h, truncate=2.5) - s.D
        bend = lambda q: np.clip(ndimage.map_coordinates(bw, ((q - s.lo) / s.h).T, order=1, mode='nearest') / (wd_ * wd_), 0, 9); g = np.clip(np.minimum(g, 0.62 / np.maximum(bend(Q), 1e-3)), 0.05, None); T = cKDTree(Q); dead = np.zeros(len(Q), bool); out = []
        for j in range(len(Q)):
            if dead[j]: continue
            out.append(j); dead[T.query_ball_point(Q[j], g[j])] = True
        gs = g[out]; dd, ii = cKDTree(Q[out]).query(V, k=2); curl = np.minimum(bend(V), 0.75 / gs[ii[:, 0]])      # 1 / radius: how far a flat cut stands off the round form
        off += fl * (dd[:, 0] ** 2 - 0.10 * gs[ii[:, 0]] ** 2) * (0.70 * curl + 0.22); wr += 0.42 * fl * smooth(0.075, 0.0, (dd[:, 1] - dd[:, 0]) / gs[ii[:, 0]]) * smooth(0.3, 0.9, curl)
    # gouge strokes: long shallow scoops that meet in crisp ridges
    if stroke:
        w, l, dp = stroke; d = comb(V) if comb else np.tile((0.1, 0.0, -1.0), (len(V), 1)); d = d - N * np.einsum('ij,ij->i', d, N)[:, None]; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
        q, qd, qn, qs = darts(V, N, w, l, d, seed + 7); r2 = np.random.RandomState(seed); an = r2.normal(0, 0.16, len(q))[:, None]; qd, qs = qd * np.cos(an) + qs * np.sin(an), qs * np.cos(an) - qd * np.sin(an); dk = dp * r2.uniform(0.6, 1.3, len(q))
        K = min(16, len(q)); _, ii = cKDTree(q).query(V, k=K); best = np.full(len(V), 9.0); two = np.full(len(V), 9.0); bi = np.zeros(len(V), int)
        for k in range(K): j = ii[:, k]; e = V - q[j]; m = (np.einsum('ij,ij->i', e, qd[j]) / l) ** 2 + (np.einsum('ij,ij->i', e, qs[j]) / w) ** 2; a = m < best; two = np.where(a, best, np.minimum(two, m)); bi = np.where(a, j, bi); best = np.where(a, m, best)
        fs = 0.35 + 0.65 * fl; off += fs * dk[bi] * (np.minimum(best, 1.0) - 0.6); wr += 0.26 * fs * smooth(0.18, 0.0, np.sqrt(two) - np.sqrt(best)); wx += 0.10 * smooth(0.3, 0.0, best)
    if extra is not None: a, b_, c = extra(V, N); off += a; wr += b_; wx += c
    for pts, w, dp in cuts:
        P = s.snap(spline(pts, 18)); lo, hi = P.min(0) - 2 * w, P.max(0) + 2 * w; j = np.where(((V > lo) & (V < hi)).all(1))[0]
        if not len(j): continue
        x = V[j].astype(np.float32); T = spline(P, 500); dist, k = cKDTree(T).query(x); u = k / 499.0; tap = np.minimum(1, np.minimum(u, 1 - u) / 0.22) ** 0.7; ww = w * (0.35 + 0.65 * tap); g = np.maximum(0, 1 - dist / ww)
        off[j] -= dp * tap * g; wx[j] = np.maximum(wx[j], 0.92 * smooth(0.30, 0.75, g) * smooth(0, 0.3, tap)); wr[j] += 0.42 * smooth(1.55, 1.15, dist / ww) * smooth(0.85, 1.05, dist / ww) * tap
    b1 = ndimage.gaussian_filter(s.D, 0.035 / s.h, truncate=3) - s.D; cv = ndimage.map_coordinates(b1, ((V - s.lo) / s.h).T, order=1, mode='nearest') / 0.00122      # 1 / radius of the bend
    wr += 0.34 * smooth(18, 40, cv); wx = np.maximum(wx, 0.80 * smooth(9, 26, -cv)); c = paint(V.astype(np.float32), N); V = V + N * off[:, None]
    wr = 0.10 + wear * wr
    o = put_mesh(name, V, f, c, wr, wx, mat)
    if len(back): put_mesh(name + '_back', Vb, back, flat(Vb, PAL['black']), 0, 0.5, mat)
    print(name, len(V)); return o

def strand(bag, P, r, col, ng=11, n=132, squash=0.8, depth=0.17, seed=0, ends=(0.6, 0.6), wear=1.0, twist=0.0, ref=(0.15, -1.0, 0.05)):
    """One strand of a plait: a flattened bar with parallel V-cuts running along it."""
    v = lambda U, AN: np.abs(((AN + twist * U) * ng / (2 * math.pi)) % 1 * 2 - 1)     # 1 in the cut, 0 on the ridge
    V, Q, u, a = solid(P, r, n, squash, prof=lambda U, AN: (1 - depth * v(U, AN) ** 1.3) * (1 + 0.05 * np.abs(np.cos(AN * 2))), endk=ends, ref=ref); g = v(u, a)
    nn = noise(V.astype(np.float32), 6, 2, seed); bag.add(V, Q, flat(V, col) * (0.8 + 0.4 * nn)[:, None], wear * (0.12 + 0.42 * smooth(0.35, 0.0, g)), 0.95 * smooth(0.55, 0.9, g))

def turned(bag, c, t, R_, prof, col, nf=0, n=96, seed=0, wear=1.0, groove=None):
    """A turned (nf = 0) or cut bead round the axis t: prof is a list of (height, radius); nf flat sides."""
    t = A(t, float) / np.linalg.norm(t); f = A((0.1, -1, 0.1)); f = f - t * (t @ f); f /= np.linalg.norm(f); s = np.cross(t, f); pr = A(prof, float); a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    d = np.linalg.norm(np.diff(pr, axis=0), axis=1); k = np.r_[0, np.cumsum(d)]; q = np.unique(np.r_[k, np.linspace(0, k[-1], 40)]); h, r = np.interp(q, k, pr[:, 0]), np.interp(q, k, pr[:, 1]); kk = np.ones(n)
    if nf: kk = math.cos(math.pi / nf) / np.cos((a + 0.3) % (2 * math.pi / nf) - math.pi / nf)
    V = (A(c) + (r[:, None] * kk * np.cos(a))[..., None] * s + (r[:, None] * kk * np.sin(a))[..., None] * f + np.repeat(h[:, None], n, 1)[..., None] * t).reshape(-1, 3)
    m = len(h); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % n; F = np.stack([i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j], 1)
    cv = np.zeros(m); cv[1:-1] = (r[1:-1] - (r[:-2] + r[2:]) / 2); e = np.repeat(cv / max(np.abs(cv).max(), 1e-6), n); rm = np.repeat((r - r.min()) / max(np.ptp(r), 1e-6), n)
    edge = np.tile(smooth(0.985, 1.0, kk / kk.max()), m) if nf else 0
    bag.add(V, F, flat(V, col) * (0.85 + 0.3 * noise(V.astype(np.float32), 5, 2, seed))[:, None], wear * (0.12 + 0.35 * np.clip(e, 0, 1) + 0.22 * edge + 0.14 * smooth(0.9, 1, rm)), 0.85 * np.clip(-e * 1.5, 0, 1) + 0.0)

def bead(wb, gb, c, t, w, kind, seed=0):
    k = w / 0.2
    if kind == 'brass': turned(gb, c, t, w, [(-0.16 * k, 0.6 * w), (-0.15 * k, w * 1.12), (-0.075 * k, w * 1.20), (-0.06 * k, w * 1.02), (-0.045 * k, w * 1.20), (0.045 * k, w * 1.24), (0.06 * k, w * 1.02), (0.075 * k, w * 1.20), (0.15 * k, w * 1.12), (0.16 * k, 0.6 * w)], '#ffffff', seed=seed)
    else: turned(wb, c, t, w, [(-0.115 * k, 0.7 * w), (-0.105 * k, w * 1.08), (-0.02 * k, w * 1.38), (0.02 * k, w * 1.38), (0.105 * k, w * 1.08), (0.115 * k, 0.7 * w)], PAL[{'blue': 'blue', 'red': 'oxide', 'bone': 'chalk'}[kind]], nf=9, seed=seed)

def plait(name, path, w, turns, beads, m=300, taper=0.3, tail=0.36, cols=('black', 'black', 'soot'), phase=0.0, ng=11, fat=0.60, ring=1.02):
    L, P, T, W = plait_paths(path, w, turns, m, taper, 0.66, 0.40, phase); hb, wb, gb = Parts(), Parts(), Parts()
    front = frames(P)[2]; L = [ndimage.gaussian_filter1d(q, m / 60, axis=0, mode='nearest') for q in L]
    for j in range(3): strand(hb, L[j], W * fat, PAL[cols[j]], ng, seed=j, ref=front)
    if tail:      # the end: a carved brush, cut to a point
        e, t = P[-1], T[-1]; u = np.linspace(0, 1, 40); strand(hb, e + t * (tail * u)[:, None], W[-1] * (0.85 + 0.35 * np.sin(u * 2.2)) * (1 - u ** 2.2) + 0.01, PAL['black'], 9, seed=9); bead(wb, gb, e, t, W[-1] * 0.98, 'brass', 3)
    for f, k in beads: i = int(f * (m - 1)); bead(wb, gb, P[i], T[i], W[i] * ring, k, int(f * 50))
    hb.mesh(name, M_WOOD)
    if wb.V: wb.mesh(name + '_beads', M_WOOD)
    if gb.V: gb.mesh(name + '_gilt', M_GILT)
    return P, T, W

def build():
    global M_WOOD, M_GILT
    start(5); M_WOOD = wood('wood'); M_GILT = gilt('gilt'); n0 = objs()
    if ONLY in ('all', 'head'): head(); hair(); pose(HEAD_M, n0)
    n0 = objs()
    if ONLY in ('all', 'body'): body(); pose(BODY_M, n0); long_plaits()

# ---------------------------------------------------------------- head
EX, EY, EZ = 0.335, -0.80, 1.20
def mouth_y(x): return -1.06 + 0.85 * x * x
def mouth_z(x): return 0.36 + 0.66 * x * x + 0.05 * x
HV = to_view()

def head():
    s = Sculpt((-2.0, -1.6, -1.35), (2.0, 1.0, 2.55), 0.0175)
    s.add(ell((0, 0.12, 1.55), (0.86, 0.98, 0.88)), 0)
    s.add(box((0, -0.12, 0.62), (0.80, 0.70, 0.62), (0.10, 0, 0), 0.28), 0.22)                             # a squared jaw block
    s.add(box((0, -0.70, -0.02), (0.42, 0.34, 0.24), (0.22, 0, 0), 0.20), 0.28)                             # chin
    s.add(ell((0, -0.60, 0.42), (0.68, 0.46, 0.42)), 0.18)
    s.add(cap((0, 0.25, 0.4), (0, 0.36, -1.3), 0.52, 0.62), 0.12); s.add(cap((0.55, 0.15, 0.5), (0.16, -0.32, -1.1), 0.13, 0.12), 0.08, sym=True)
    s.add(ell((0.53, -0.70, 0.90), (0.28, 0.24, 0.21), (0, 0.35, 0.45)), 0.05, sym=True)                    # cheeks, cut round
    s.push((0.33, -1.0, 1.57), (0.28, 0.25, 0.11), 0.075, sym=True); s.push((0.42, -0.9, 1.66), (0.26, 0.24, 0.12), 0.03)                    # brow shelf, her left one cocked
    s.add(box((0, -0.99, 1.27), (0.085, 0.14, 0.30), (-0.30, 0, 0), 0.06), 0.09)                            # nose: a wedge
    s.add(box((0, -1.12, 0.94), (0.15, 0.18, 0.14), (-0.25, 0, 0), 0.06), 0.04); s.add(ell((0.17, -1.06, 0.875), (0.135, 0.16, 0.115)), 0.04, sym=True)
    s.cut(ell((0.12, -1.20, 0.775), (0.06, 0.09, 0.05), (0.5, 0, 0.3)), 0.02, sym=True)
    FR = {}
    for sx in (1, -1):      # eyes: a bed, a shell of lid over the ball, an almond cut through it
        c = A((EX * sx, EY + 0.02, EZ)); d = HV * 0.55 + A((0.20 * sx, -0.6, 0)); d /= np.linalg.norm(d); sd = np.cross(d, (0, 0, 1)); sd /= np.linalg.norm(sd); sd = sd * (1 if sd[0] * sx > 0 else -1); upv = A((0, 0, 1)) - d * d[2]; upv /= np.linalg.norm(upv)
        an = 0.13; a_, b_ = sd * math.cos(an) + upv * math.sin(an), upv * math.cos(an) - sd * math.sin(an); FR[sx] = (c, d, a_, b_)
        s.cut(ell(c + d * 0.20, (0.30, 0.17, 0.20)), 0.05); s.add(ell(c, 0.272), 0.02)
        hu, hl, hw = 0.092 + 0.018 * sx, 0.086, 0.222; R1, R2 = (hw * hw + hu * hu) / (2 * hu), (hw * hw + hl * hl) / (2 * hl)
        def almond(x, y, z, c=c, d=d, a_=a_, b_=b_, hu=hu, hl=hl, R1=R1, R2=R2):
            x, y, z = x - c[0], y - c[1], z - c[2]; p, q, w = a_[0] * x + a_[1] * y + a_[2] * z, b_[0] * x + b_[1] * y + b_[2] * z, d[0] * x + d[1] * y + d[2] * z
            return np.maximum(np.maximum(np.sqrt(p * p + (q + R1 - hu) ** 2) - R1, np.sqrt(p * p + (q - R2 + hl) ** 2) - R2), 0.03 - w)
        s.cut((almond, c - 0.34, c + 0.34), 0.008)
    # grin
    x = np.linspace(-0.62, 0.62, 15); z = mouth_z(x); y = mouth_y(x); o = 0.150 * (1 - (x / 0.64) ** 2) ** 0.5 + 0.012
    s.push((0.65, -0.68, 0.64), (0.12, 0.16, 0.14), -0.05, sym=True)
    s.add(chain(np.stack([x, y + 0.005, z + o + 0.03], 1), [0.045] * 2 + [0.055] * 11 + [0.045] * 2), 0.03); s.add(chain(np.stack([x, y - 0.01, z - o - 0.035], 1), [0.045] * 2 + [0.072] * 11 + [0.045] * 2), 0.03)
    for dy in (-0.14, 0.0, 0.13, 0.24): s.cut(chain(np.stack([x * (1 - 0.2 * max(dy, 0)), y + dy, z], 1), o), 0.012)
    for sx in (1, -1):      # ears: blades with a scooped face
        m = lambda p: (p[0] * sx, p[1], p[2])
        s.add(chain([m((0.80, 0.12, 1.14)), m((1.16, 0.2, 1.30)), m((1.48, 0.32, 1.43)), m((1.72, 0.42, 1.52))], [0.17, 0.19, 0.115, 0.022], 18), 0.05)
        s.cut(chain([m((0.92, -0.05, 1.20)), m((1.2, 0.0, 1.32)), m((1.54, 0.18, 1.46))], [0.09, 0.115, 0.03], 8), 0.015)
    C = []; both = lambda pts, w, d: [C.append(([(p[0] * k, p[1], p[2]) for p in pts], w, d)) for k in (1, -1)]
    for zz, w in ((1.80, 0.52), (1.90, 0.50), (2.00, 0.42), (2.09, 0.30)): C.append(([(-w, -0.62, zz - 0.06), (-w * 0.45, -0.82, zz + 0.02), (0, -0.85, zz - 0.025), (w * 0.45, -0.80, zz + 0.05), (w * 1.05, -0.55, zz)], 0.024, 0.036))
    both([(0.06, -1.0, 1.44), (0.07, -0.95, 1.60)], 0.016, 0.022)
    for dx, d in ((0.0, 0.055), (0.085, 0.035), (0.16, 0.024)): both([(0.29 + dx * 0.3, -1.05, 0.90 - dx), (0.56 + dx, -0.90, 0.735 - dx * 0.3), (0.76 + dx * 0.9, -0.62, 0.60 - dx * 0.6), (0.82 + dx * 0.5, -0.50, 0.42 - dx * 0.5)], 0.03 - dx * 0.05, d)   # smile folds, three deep
    for a, b in (((0.65, -0.74, 1.25), (0.86, -0.40, 1.42)), ((0.66, -0.73, 1.19), (0.90, -0.36, 1.27)), ((0.65, -0.74, 1.13), (0.88, -0.4, 1.12)), ((0.62, -0.78, 1.07), (0.82, -0.5, 0.99))): both([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.05, (a[2] + b[2]) / 2 - 0.01), b], 0.020, 0.032)
    for sx in (1, -1):
        c, d, a_, b_ = FR[sx]; arc = lambda w, h, e=0.0: [c + d * 0.25 + a_ * (w * q) + b_ * (h * (1 - q * q) + e) for q in (-1, -0.5, 0, 0.5, 1)]
        C.append((arc(0.24, 0.17, 0.02), 0.020, 0.032)); C.append((arc(0.22, -0.15, -0.02), 0.018, 0.026)); C.append((arc(0.20, -0.19, -0.05), 0.014, 0.018))
    C.append(([(-0.27, -1.05, 0.11), (0, -1.10, 0.14), (0.27, -1.05, 0.11)], 0.026, 0.035))
    for xx in np.linspace(-0.42, 0.42, 8): C.append(([(xx, mouth_y(xx) - 0.05, mouth_z(xx) + 0.225), (xx * 1.06, mouth_y(xx) - 0.03, mouth_z(xx) + 0.315)], 0.013, 0.018))
    for sx in (1, -1):
        for dz in (-0.045, 0.03): C.append(([(1.0 * sx, -0.02, 1.24 + dz), (1.25 * sx, 0.05, 1.345 + dz), (1.50 * sx, 0.2, 1.445 + dz * 0.4)], 0.018, 0.024))
    for zz in (-0.34, -0.50, -0.68): C.append(([(-0.45, -0.3, zz + 0.10), (0, -0.45, zz), (0.45, -0.3, zz + 0.10)], 0.024, 0.03))
    C.append(([(-0.62, -0.62, 0.42), (-0.60, -0.62, 0.10), (-0.66, -0.5, -0.12)], 0.010, 0.05))       # a drying crack
    # paint map
    eye_d = lambda P: np.minimum(*[np.linalg.norm((P - A((EX * k, -0.98, EZ))) / A((1.25, 1, 0.85)), axis=1) for k in (1, -1)])
    mou = lambda P: np.abs(P[:, 2] - mouth_z(P[:, 0])) + 0.5 * np.maximum(np.abs(P[:, 0]) - 0.55, 0) + 0.8 * np.maximum(P[:, 1] + 0.55, 0)
    fine = lambda P: np.minimum(smooth(0.20, 0.42, eye_d(P)), smooth(0.20, 0.36, mou(P)))
    L_ = [[a, m_, b] for a, m_, b in (((0.44, -0.95, 0.90), (0.66, -0.80, 0.85), (0.87, -0.45, 0.79)), ((0.655, -0.80, 0.735), (0.77, -0.64, 0.71), (0.90, -0.42, 0.655)))]
    def skin(P, N):
        c = flat(P, PAL['moss']) * (0.82 + 0.36 * noise(P, 2.2, 3))[:, None]; c = mix(c, lin(PAL['moss_lt']), 0.45 * smooth(0.45, 0.7, noise(P, 1.3, 2, 4))); c = mix(c, lin(PAL['moss_dk']), 0.65 * smooth(0.0, -0.45, P[:, 2]))
        c = mix(c, lin(PAL['oxide']), 0.30 * near(P, (0.57, -0.86, 0.88), (0.24, 0.4, 0.2), True)); c = mix(c, lin(PAL['oxide']), 0.28 * near(P, (0, -1.30, 0.92), (0.24, 0.3, 0.2)))
        ax = np.abs(P[:, 0]); c = mix(c, lin(PAL['oxide']), 0.55 * ((ax > 1.0) & (N[:, 1] < -0.2) & (P[:, 1] < 0.16) & (P[:, 2] > 0.9)))
        for sx in (1, -1):      # kohl round the almond
            e, d, a_, b_ = FR[sx]; q = P - e; x, y, w = q @ a_, q @ b_, q @ d; h = np.where(y > 0, 0.092 + 0.018 * sx, 0.086); R = (0.222 ** 2 + h * h) / (2 * h); k = np.sqrt(x * x + (np.abs(y) + R - h) ** 2) - R; c = mix(c, lin(PAL['black']), (w > 0.05) * smooth(0.040, 0.034, k) * (y > -0.02) + (w > 0.05) * smooth(0.016, 0.010, k) * (y <= -0.02))
        lx = np.linspace(-0.6, 0.6, 13); lo = 0.150 * (1 - (lx / 0.64) ** 2) ** 0.5
        lip = np.maximum(line(P, np.stack([lx, mouth_y(lx) - 0.02, mouth_z(lx) + lo + 0.03], 1), 0.052, 0.12), line(P, np.stack([lx, mouth_y(lx) - 0.04, mouth_z(lx) - lo - 0.035], 1), 0.070, 0.12)); c = mix(c, lin('#7d3324'), 0.92 * lip)
        t = np.zeros(len(P))
        for q in L_: t = np.maximum(t, line(P, q, 0.052, 0.08, True, 10, s))
        for xx in (-0.155, 0, 0.155): t = np.maximum(t, line(P, [(xx, -1.13, 0.05), (xx * 0.95, -1.0, -0.20)], 0.044, 0.08, False, 8, s))
        t = np.maximum(t, line(P, [(0, -0.94, 1.70), (0, -0.84, 1.86), (0, -0.66, 2.15)], 0.075, 0.08, False, 14, s)); c = mix(c, lin(PAL['oxide']), t)
        ins = (P[:, 1] > mouth_y(P[:, 0]) + 0.045) & (np.abs(P[:, 0]) < 0.63) & (P[:, 1] < 0.0) & (np.abs(P[:, 2] - mouth_z(P[:, 0])) < 0.18) & (N[:, 1] > -0.75); c[ins] = lin('#1a0c08'); return c
    carve(s, 'head', skin, M_WOOD, HV, gap=lambda P: 0.10 + 0.17 * fine(P), flat_=lambda P: (0.12 + 0.80 * fine(P)) * smooth(1.05, 0.85, np.abs(P[:, 0])) * (1 - 0.75 * near(P, (0.36, -0.90, -0.14), (0.34, 0.45, 0.30), True)) * (1 - 0.65 * near(P, (0, -1.22, 0.95), (0.42, 0.4, 0.5))) * (1 - 0.8 * near(P, (0.05, -1.0, 1.55), (0.30, 0.4, 0.24))), stroke=(0.070, 0.26, 0.012), comb=lambda P: np.where(np.abs(P[:, :1]) > 0.9, np.stack([np.sign(P[:, 0]), np.zeros(len(P)), 0.42 * np.ones(len(P))], 1), np.stack([0.55 * P[:, 0], np.zeros(len(P)), -np.ones(len(P))], 1)), cuts=C, seed=3, keep=lambda V: V[:, 2] > -1.2)
    bw = Parts()      # brows: bars cut like the plaits, tapering to the temple
    for sx, z0 in ((1, 0.105), (-1, 0.0)):
        q = s.snap(spline([(0.13 * sx + 0.03 * (sx > 0), -1.05, 1.555 + z0 * 0.7), (0.31 * sx, -1.08, 1.695 + z0), (0.55 * sx, -0.90, 1.71 + z0), (0.78 * sx, -0.58, 1.53 + z0 * 0.5)], 90), 0.046); q = ndimage.gaussian_filter1d(q, 9, axis=0, mode='nearest'); t = np.linspace(0, 1, 90)
        strand(bw, q, 0.080 * np.clip((t + 0.06) / 0.34, 0, 1) ** 0.7 * (1 - 0.82 * t ** 2.0), PAL['black'], 9, 108, 0.75, 0.20, seed=3)
    bw.mesh('brows', M_WOOD)
    # inlaid eyes: amber set in a brass ring
    M_AMB = material('amber', 0.06, spec=0.8, coat=1.0); eg = Parts()
    for sx in (1, -1):
        c = A((EX * sx, EY + 0.02, EZ)); d = HV + A((0.08, 0, 0.0)); d /= np.linalg.norm(d); eye(c, 0.236, '#f0960f', M_AMB, M_AMB, d, 0.44, 0.50, white=PAL['chalk'])
        turned(eg, c + d * 0.206, d, 0.11, [(-0.02, 0.102), (0.022, 0.106), (0.032, 0.114), (0.022, 0.126), (-0.02, 0.130)], '#ffffff', wear=0.0)
    eg.mesh('eye_rings', M_GILT)
    # teeth: one carved row above, one below; tusks cut in planes
    tb = Parts()
    def block(c, h, rot, taper=0.86):
        M_ = np.array(Euler(rot).to_matrix()); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; e = 0.72
        V = [];
        for yy, k in ((1, 1), (-0.55, 1), (-1, e)):
            for a, b in q: V.append((a * h[0] * k, yy * h[1], b * h[2] * k))
        V = A(V) @ M_.T + A(c); F = [(0, 1, 2, 3)[::-1]] + [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j) for i in range(2) for j in range(4)] + [(8, 9, 10, 11)]; F = A(F); W_ = V[F].reshape(-1, 3); tb.add(W_, np.arange(len(W_)).reshape(-1, 4), flat(W_, PAL['chalk']), 0.12, 0.0)
    r2 = np.random.RandomState(2)
    for xx, w in ((-0.46, 0.058), (-0.33, 0.062), (-0.19, 0.068), (-0.045, 0.070), (0.10, 0.070), (0.24, 0.066), (0.37, 0.058)):
        oo = 0.150 * (1 - (xx / 0.64) ** 2) ** 0.5; block((xx, mouth_y(xx) + 0.085, mouth_z(xx) + oo * 0.62 + 0.02), (w, 0.05, 0.085), (0.1, r2.uniform(-0.05, 0.05), 1.3 * xx))
    for xx, w in ((-0.31, 0.058), (-0.185, 0.060), (-0.06, 0.060), (0.065, 0.060), (0.19, 0.060), (0.31, 0.056)):
        oo = 0.150 * (1 - (xx / 0.64) ** 2) ** 0.5; block((xx, mouth_y(xx) + 0.09, mouth_z(xx) - oo * 0.80 - 0.02), (w, 0.05, 0.068), (-0.1, r2.uniform(-0.06, 0.06), 1.3 * xx))
    tb.mesh('teeth', M_WOOD)
    for sx in (1, -1):
        t = Sculpt((-0.85 if sx < 0 else 0.25, -1.45, 0.1), (-0.25 if sx < 0 else 0.85, -0.7, 1.1), 0.014); t.add(chain([(0.45 * sx, -0.92, 0.34), (0.50 * sx, -1.10, 0.50), (0.535 * sx, -1.16, 0.68), (0.55 * sx, -1.09, 0.90 - 0.02 * sx)], [0.118, 0.118, 0.088, 0.016], 20), 0)
        carve(t, f'tusk{sx}', lambda P, N: mix(flat(P, PAL['chalk']), lin(PAL['ochre']), 0.55 * smooth(0.6, 0.35, P[:, 2])), M_WOOD, HV, gap=None, stroke=(0.060, 0.50, 0.011), comb=lambda P: np.tile((0.1 * sx, -0.25, 1.0), (len(P), 1)), levels=2, seed=5, wear=0.8)
    g = Parts(); ax = A((0.02, 0.24, 1)); turned(g, (0.538, -1.158, 0.70), ax, 0.1, [(-0.045, 0.085), (-0.04, 0.112), (0.0, 0.118), (0.02, 0.104), (0.03, 0.110), (0.045, 0.098), (0.13, 0.070), (0.215, 0.022), (0.23, 0.0)], '#ffffff', nf=8, seed=2); g.mesh('cap', M_GILT)
    g = Parts()
    for sx in (1, -1):      # earrings: flat gilded hoops
        t = Sculpt(A((1.30 * sx, 0.12, 1.02)) - 0.28, A((1.30 * sx, 0.12, 1.02)) + 0.28, 0.012); t.add(torus((1.30 * sx, 0.12, 1.02), 0.155, 0.040, (math.pi / 2, 0, 0.4 * sx)), 0); carve(t, f'hoop{sx}', lambda P, N: flat(P, '#ffffff'), M_GILT, HV, gap=None, stroke=(0.05, 0.05, 0.006), levels=1, wear=0.8)

def hair():
    # the combed-back hair: one shell with a hard hairline, cut in parallel grooves that run up under the plait
    cr = Sculpt((-1.25, -1.15, 0.9), (1.25, 0.9, 2.85), 0.02); cr.add(ell((0, 0.20, 1.62), (0.955, 1.05, 0.93)), 0); X, Y, Z = np.meshgrid(*cr.ax, indexing='ij', sparse=True)
    line_ = Y - np.abs(X) * 0.42 + 0.63; cr.D = np.maximum(cr.D, -line_).astype(np.float32)
    def grooves(P, N):
        a = np.arctan2(P[:, 0], P[:, 2] - 1.35 - 0.0 * P[:, 1]); q = a * 15.0; g = np.abs((q % 1) * 2 - 1); big = np.abs(((q / 4) % 1) * 2 - 1); return -0.032 * g ** 1.2 - 0.045 * smooth(0.80, 1.0, big), 0.38 * smooth(0.3, 0.0, g), 0.9 * np.maximum(smooth(0.6, 0.9, g), smooth(0.85, 1, big))
    carve(cr, 'swept', lambda P, N: flat(P, PAL['black']) * (0.8 + 0.5 * noise(P, 3, 2))[:, None], M_WOOD, HV, gap=None, stroke=None, extra=grooves, seed=2)
    cp = [(1.0 * math.sin(a), 0.06 - 0.22 * math.cos(a), 1.60 + 0.96 * math.cos(a)) for a in np.linspace(-1.66, 1.66, 13)]
    plait('crown', cp, 0.255, 3.0, ((0.13, 'brass'), (0.33, 'blue'), (0.69, 'red'), (0.88, 'brass')), m=420, tail=0, taper=0.0, phase=0.4, ring=1.10)
    # the tent: three gilded planes and a cut door
    c = A((0, -0.42, 2.62)); q = Sculpt(c - A((0.36, 0.25, 0.30)), c + A((0.36, 0.25, 0.36)), 0.0125); X, Y, Z = np.meshgrid(q.ax[0] - c[0], q.ax[1] - c[1], q.ax[2] - c[2], indexing='ij', sparse=True)
    tri = np.maximum(np.abs(X) * 0.88 + Z * 0.47 - 0.115, -Z - 0.19); b = np.abs(Y + 0.10 * np.abs(X) * 0) - 0.075 + 0.30 * np.abs(X); q.D = np.broadcast_to(np.maximum(tri, b), q.D.shape).astype(np.float32).copy()
    q.cut(chain([(0, c[1] - 0.25, c[2] - 0.15), (0, c[1] - 0.02, c[2] - 0.15)], 0.055), 0.0); q.cut(chain([(0, c[1] - 0.25, c[2] - 0.08), (0, c[1] - 0.02, c[2] - 0.08)], 0.032), 0.0)
    for sx in (1, -1): q.add(cap(c + A((0.05 * sx, 0, 0.20)), c + A((-0.055 * sx, 0, 0.30)), 0.024), 0.0)
    carve(q, 'tent', lambda P, N: flat(P, '#ffffff'), M_GILT, HV, gap=None, stroke=(0.05, 0.16, 0.004), levels=1, wear=0.8, cuts=[([(k * 0.06, c[1] - 0.1, c[2] + 0.10), (k * 0.165, c[1] - 0.06, c[2] - 0.17)], 0.014, 0.018) for k in (1, -1)])

# ---------------------------------------------------------------- body
BV = to_view(BODY_M)
def body():
    b = Sculpt((-2.9, -1.6, -3.7), (2.9, 1.0, -0.5), 0.03)
    b.add(ell((0, 0.35, -3.0), (1.95, 1.15, 1.9)), 0); b.add(ell((1.95, 0.4, -2.5), (0.85, 0.85, 1.2)), 0.4, True); b.add(ell((0.6, -0.45, -2.9), (0.75, 0.62, 0.7)), 0.35, True)
    base = b.D.copy(); GX, GY, GZ = np.meshgrid(*b.ax, indexing='ij', sparse=True); surf = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, b.h); surf.D = base; down = lambda P: np.stack([0.25 * P[:, 0], np.zeros(len(P)), -np.ones(len(P))], 1); low = lambda V: V[:, 2] > -3.45
    carve(b, 'tunic', lambda P, N: flat(P, PAL['oxide']) * (0.65 + 0.3 * noise(P, 2, 2))[:, None], M_WOOD, BV, gap=None, stroke=(0.12, 0.5, 0.026), comb=down, seed=4, keep=lambda V: low(V) & (np.abs(V[:, 0]) < 1.4))
    e1 = lambda P: P[:, 0] * 0.8 - (P[:, 2] + 2.35) * 0.6; e2 = lambda P: -(P[:, 0] * 0.75 + (P[:, 2] + 2.2) * 0.65)
    def slab(off, t, region):
        q = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, b.h); q.D = np.maximum(np.abs(base - off) - t, region(GX, GY, GZ)).astype(np.float32); return q
    h1 = slab(0.10, 0.06, lambda x, y, z: np.maximum(x * 0.8 - (z + 2.35) * 0.6, z + 1.5)); h2 = slab(0.26, 0.07, lambda x, y, z: np.maximum(-(x * 0.75 + (z + 2.2) * 0.65), z + 1.55))
    def border(P, e, along, w0, w1, n):      # a chip-carved band of tents along an edge: (offset, wear, wax, inside mask, tent mask)
        a = along * n; tri = np.abs((a % 1) - 0.5) * 2; h = (e - w0) / (w1 - w0); ins = (h > 0) & (h < 1); d = (1 - tri) - h; tent = ins & (d > 0); ln = np.minimum(np.abs(e - w0), np.abs(e - w1)); g = np.maximum(0, 1 - ln / 0.022)
        off = -0.03 * g - np.where(ins & ~tent, np.minimum(0.045, 0.16 * np.abs(d) * (w1 - w0)), 0); return off, 0.35 * (np.abs(d) < 0.07) * ins + 0.3 * ((ln > 0.02) & (ln < 0.035)), 0.9 * smooth(0.3, 0.8, g), ins, tent
    al1 = lambda P: P[:, 0] * 0.6 + P[:, 2] * 0.8; al2 = lambda P: P[:, 0] * 0.655 - P[:, 2] * 0.756
    def x1(P, N): o, w, x, _, _ = border(P, -e1(P), al1(P), 0.07, 0.30, 4.6); return o, w, x
    def x2(P, N): o, w, x, _, _ = border(P, -e2(P), al2(P), 0.09, 0.42, 3.1); return o, w, x
    def p1(P, N): _, _, _, ins, tent = border(P, -e1(P), al1(P), 0.07, 0.30, 4.6); c = flat(P, '#94602f') * (0.62 + 0.5 * noise(P, 1.6, 3))[:, None]; c[ins] = lin(PAL['black']); c[tent] = lin(PAL['ochre']); return c
    def p2(P, N): _, _, _, ins, tent = border(P, -e2(P), al2(P), 0.09, 0.42, 3.1); c = flat(P, '#6b4426') * (0.7 + 0.5 * noise(P, 1.6, 3))[:, None]; c[ins] = lin(PAL['oxide']); c[tent] = lin(PAL['chalk']); return c
    fl1 = lambda P: smooth(0.30, 0.42, -e1(P)); fl2 = lambda P: smooth(0.42, 0.55, -e2(P))
    carve(h1, 'hide1', p1, M_WOOD, BV, gap=None, flat_=fl1, stroke=(0.135, 0.55, 0.036), comb=lambda P: np.stack([-0.5 * np.ones(len(P)), np.zeros(len(P)), -np.ones(len(P))], 1), extra=x1, seed=6, keep=low)
    carve(h2, 'hide2', p2, M_WOOD, BV, gap=None, flat_=fl2, stroke=(0.135, 0.55, 0.036), wear=0.8, comb=lambda P: np.stack([0.5 * np.ones(len(P)), np.zeros(len(P)), -np.ones(len(P))], 1), extra=x2, seed=7, keep=low)
    # toggles across the edge
    st = Parts()
    for k in range(7):
        c = A((-0.06, -1.6, -2.13)) + A((0.655, 0, -0.756)) * 0.33 * k; u = A((0.756, 0, 0.655)); p, q = h2.snap(A([c + u * 0.11]), 0.02, 40)[0], surf.snap(A([c - u * 0.14]), 0.17, 40)[0]; m = (p + q) / 2 + A((0, -0.05, 0)); L = np.linalg.norm(p - q) / 2 + 0.02; turned(st, m, p - q, 0.04, [(-L, 0.0), (-L, 0.028), (-L * 0.3, 0.045), (L * 0.3, 0.045), (L, 0.028), (L, 0.0)], PAL['chalk'], nf=6, n=36)
    st.mesh('toggles', M_WOOD)
    # the mantle: rows of carved pointed scales laid outward from the collar
    m = Sculpt((-3.1, -1.7, -3.4), (3.1, 1.6, 0.3), 0.045); m.add(chain([(0.92, -0.95, -2.0), (0.92, -0.58, -1.22), (0.86, 0.25, -0.70), (0, 0.85, -0.45)], [0.26, 0.34, 0.42, 0.42], 14), 0.2, True)
    m.add(ell((1.75, 0.35, -1.75), (0.95, 0.95, 0.72), (0, 0.5, 0)), 0.3, True); m.add(ell((2.2, 0.35, -2.4), (0.66, 0.85, 1.05), (0, 0.1, 0)), 0.3, True)
    raw = m.mesh('mantle', lambda P, N, a, b_: flat(P, PAL['black']), M_WOOD); scales(m, surf)
    # necklace and disc
    a = np.linspace(-1.15, 1.15, 25); c1 = np.stack([0.95 * np.sin(a), -0.62 - 0.55 * np.cos(a), -0.95 - 0.65 * np.cos(a) ** 1.3], 1); c1 = A([surf.snap(p[None], 0.36, 30)[0] if p[2] < -1.35 else p for p in c1])
    hb = Parts(); strand(hb, spline(c1, 160), 0.055, PAL['black'], 6, 60, 1.0, 0.2, twist=60); fg, gb = Parts(), Parts()
    for i in (6, 9, 15, 18):
        p = c1[i] + A((0, -0.08, 0)); t = A((0.04, -0.06, -1)); turned(fg, p, t, 0.1, [(-0.03, 0.0), (-0.03, 0.07), (0.08, 0.098), (0.20, 0.080), (0.44, 0.0)], PAL['chalk'], nf=6, n=60, seed=i); turned(gb, p, t, 0.1, [(-0.05, 0.05), (-0.045, 0.095), (0.0, 0.112), (0.045, 0.095), (0.05, 0.05)], '#ffffff', seed=i)
    hb.mesh('cord', M_WOOD); fg.mesh('fangs', M_WOOD); gb.mesh('fang_caps', M_GILT)
    c = c1[12] + A((0, -0.17, -0.32)); q = Sculpt(c - A((0.45, 0.2, 0.45)), c + A((0.45, 0.2, 0.45)), 0.0135); X, Y, Z = np.meshgrid(q.ax[0] - c[0], q.ax[1] - c[1], q.ax[2] - c[2], indexing='ij', sparse=True); r = np.sqrt(X * X + Z * Z)
    q.D = np.broadcast_to(np.maximum(r - 0.365, np.abs(Y) - 0.055 - 0.05 * smooth(0.27, 0.285, r) * smooth(0.375, 0.32, r)), q.D.shape).astype(np.float32).copy()
    for p, e in (((-0.15, -0.13), (0.045, 0.17)), ((0.15, -0.13), (-0.045, 0.17)), ((-0.19, -0.13), (0.19, -0.13)), ((0, -0.13), (0, 0.0))): q.add(box(c + A(((p[0] + e[0]) / 2, -0.07, (p[1] + e[1]) / 2)), (math.hypot(e[0] - p[0], e[1] - p[1]) / 2 + 0.01, 0.035, 0.024), (0, -math.atan2(e[1] - p[1], e[0] - p[0]), 0), 0.006), 0.0)
    def rays(P, N):
        X, Z = P[:, 0] - c[0], P[:, 2] - c[2]; r = np.hypot(X, Z); a = np.arctan2(Z, X); g = np.abs((a * 28 / (2 * math.pi)) % 1 * 2 - 1); on = (r > 0.29) & (N[:, 1] < -0.5); return -0.022 * g * on, 0.15 * (g < 0.2) * on, 0.7 * smooth(0.75, 1, g) * on
    carve(q, 'disc', lambda P, N: flat(P, '#ffffff'), M_GILT, BV, gap=None, stroke=(0.06, 0.12, 0.004), levels=2, extra=rays, seed=8, wear=0.8)

def scales(m, surf):
    """Fur as a carver cuts it: rows of pointed scales, each with a keel and two side cuts, the rows running round the collar."""
    st = [(0.0, 0.50, 0.10), (0.30, 0.30, -0.05), (0.44, 0.0, -0.35), (0.46, -0.45, -0.75), (0.44, -0.85, -1.15), (0.42, -1.15, -1.50), (0.42, -1.25, -1.90)]; K = spline(st, 400); T = cKDTree(K); bag = Parts(); rnd = np.random.RandomState(4); step, wide = 0.235, 0.235
    v, f, _, _ = measure.marching_cubes(np.pad(m.D, 1, constant_values=9.0), 0.0); v = (v - 1) * m.h + m.lo; v = v[(v[:, 0] > 0.0) & (v[:, 1] < 0.9)]; psi = lambda Q: 0.60 * T.query(Q)[0] - 0.85 * Q[:, 2]; phi = psi(v); phi = phi - phi.min()
    e_ = np.eye(3); at = lambda Q: ndimage.map_coordinates(m.D, ((Q - m.lo) / m.h).T, order=1, mode='nearest'); unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6)
    nrm = lambda Q: unit(np.stack([at(Q + 0.06 * k) - at(Q - 0.06 * k) for k in e_], 1))
    def slope(Q, n): g = np.stack([psi(Q + 0.05 * k) - psi(Q - 0.05 * k) for k in e_], 1); return unit(g - n * (g * n).sum(1, keepdims=True))
    pts, rows = [], []
    for r in range(24):
        q = v[np.abs(phi - (0.06 + r * step)) < 0.03]; q = q[rnd.permutation(len(q))]
        if len(q) < 3: continue
        tr = cKDTree(q); dead = np.zeros(len(q), bool)
        for k in np.argsort(q[:, 2]):
            if not dead[k]: pts.append(q[k]); rows.append(r); dead[tr.query_ball_point(q[k], wide)] = True
    Q = m.snap(A(pts), 0.0, 8); n = nrm(Q); ok = n[:, 1] < 0.6; Q, rows, n = Q[ok], A(rows)[ok], n[ok]; ln = step * 2.0; ns = 9; sp, nn, dd = [], [], []      # each scale's spine follows the ground under it
    Q = m.snap(Q - slope(Q, n) * ln * 0.2, 0.0, 4)
    for k in range(ns): n = nrm(Q); d = slope(Q, n); sp.append(Q); nn.append(n); dd.append(d); Q = m.snap(Q + d * ln / (ns - 1), 0.0, 4)
    sp, nn, dd = (np.stack(a, 1) for a in (sp, nn, dd))
    nu, nv = 22, 25; u = np.linspace(0, 1, nu); v = np.linspace(-1, 1, nv); U, Vv = np.meshgrid(u, v, indexing='ij'); wd = np.where(U < 0.45, 0.80 + 0.20 * U / 0.45, np.sqrt(np.clip(1 - ((U - 0.45) / 0.55) ** 1.7, 0, 1)))
    av = np.abs(Vv); g = np.maximum(0, 1 - np.abs(av - 0.42) / 0.16) * (U < 0.93); keel = 0.050 * (1 - av) ** 0.9; H = 0.030 + 0.050 * U + keel - 0.028 * g
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); F = np.stack([i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1], 1)
    wear0 = 0.08 + 0.42 * smooth(0.12, 0.0, av) + 0.40 * smooth(0.86, 1.0, av) * smooth(0.3, 0.6, U) + 0.25 * smooth(0.85, 1, U); wax0 = np.maximum(0.9 * smooth(0.4, 0.9, g), 0.75 * smooth(0.45, 0.15, U))
    base = [PAL['ochre'], '#8a5a30', PAL['soot'], '#a06a34']
    w = wide * 0.62; uk = np.linspace(0, 1, ns); lerp = lambda a: np.stack([np.interp(u, uk, a[:, i]) for i in range(3)], 1)[:, None]
    for r, S_, N_, D_ in zip(rows, sp, nn, dd):
            c0, n = lerp(S_), lerp(N_); s_ = np.cross(lerp(D_), n)
            for sx in (1, -1):
                f = lambda P: P * A((sx, 1, 1)); k_ = ndimage.map_coordinates(surf.D, ((f(S_[::2]) - surf.lo) / surf.h).T, order=1, mode='nearest')
                if S_[0, 2] < -1.9 and k_[1:].min() < (0.40 if sx > 0 else 0.22): continue      # none half sunk in the hides
                X = c0 + (Vv * wd * w)[..., None] * s_ + (H + 0.085 * U)[..., None] * n; top = X.reshape(-1, 3); C = flat(top, '#5a3820') * rnd.uniform(0.8, 1.15); C = mix(C, lin((PAL['chalk'], PAL['ochre'], '#94602f')[r % 3]) * rnd.uniform(0.9, 1.05), smooth(0.44, 0.47, U - 0.10 * av).ravel())
                bag.add(f(top), F if sx > 0 else F[:, ::-1], C, wear0.ravel(), wax0.ravel())
                for col in (0, -1):      # the cut edge
                    e = X[:, col]; W_ = np.stack([e, e - n[:, 0] * 0.16], 1).reshape(-1, 3); ii = np.arange(nu - 1); G = np.stack([ii * 2, ii * 2 + 1, ii * 2 + 3, ii * 2 + 2], 1); bag.add(f(W_), G, flat(W_, PAL['wood_dk']) * 0.7, 0.3, np.tile((0.2, 0.9), nu))
    bag.mesh('scales', M_WOOD)

def long_plaits():
    plait('pl', [(1.02, 0.1, 0.45), (1.24, -0.45, -0.05), (1.32, -1.2, -0.85), (1.22, -1.78, -1.7), (1.10, -1.95, -2.55)], 0.225, 2.7, ((0.32, 'blue'), (0.55, 'brass'), (0.76, 'bone')))
    plait('pr', [(-0.80, -0.3, 0.42), (-1.02, -0.7, -0.1), (-1.16, -1.25, -0.85), (-1.07, -1.75, -1.6), (-0.92, -1.92, -2.40)], 0.225, 2.7, ((0.29, 'brass'), (0.52, 'red'), (0.76, 'blue')))
    plait('pl2', [(1.02, 0.3, 0.5), (1.5, 0.0, -0.15), (1.80, -0.75, -0.95), (1.80, -1.35, -1.80)], 0.14, 2.7, ((0.45, 'bone'), (0.72, 'red')), m=220, tail=0.28, ng=8)
    plait('pr2', [(-0.85, 0.0, 0.45), (-1.32, -0.15, -0.2), (-1.68, -0.8, -0.95), (-1.72, -1.35, -1.75)], 0.14, 2.7, ((0.42, 'blue'), (0.72, 'red')), m=220, tail=0.28, ng=8)

# ---------------------------------------------------------------- set
def lights():
    c = Vector((0.03, 0, -0.47))
    light('key', c + Vector((-8.5, -4.6, 5.5)), c + Vector((0, 0, 0.6)), 2.0, 3500, '#ffe6c4')
    light('fill', c + Vector((6, -11, 1.5)), c, 7, 640, '#c9cdd6')
    light('rim', c + Vector((6.5, 4.5, 4.5)), c + Vector((0, 0, 0.8)), 2.0, 2300, '#cfdcf4')
    bpy.data.objects['fill'].visible_glossy = False; g = light('glint', c + Vector((-3.2, -11, 6.0)), c + Vector((0, 0, 1.0)), 1.5, 500, '#fff4e0'); g.data.diffuse_factor = 0.0      # a clean spark in the eyes
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = 0.30
    g = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1
    nt.links.new(g.outputs['Generated'], s.inputs[0]); nt.links.new(s.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (1.0, 0.8, 0.55, 1); e[1].color = (0.10, 0.10, 0.14, 1); nt.links.new(r.outputs[0], bg.inputs[0])

if '--load' in ARG: bpy.ops.wm.open_mainfile(filepath=opt('--load'))
else: build(); camera()
if '--relight' in ARG or '--load' not in ARG:
    for o in list(bpy.context.scene.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
    lights()
if '--save' in ARG: bpy.ops.wm.save_as_mainfile(filepath=opt('--save'))
render(os.path.join(HERE, 'final.png'), samples=160)
