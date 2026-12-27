# Fenja Wildwhistle: a beast tamer of the Beastkin, lynx in the ears and fox in the colours. The bone whistle she calls with sits in the corner of
# her half smile, and on her shoulder is the last thing somebody sent to kill her: a horned cub, purple as a bruise, with her collar on and very pleased about it.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(11)
DROP = 0.90
def turned(rz, rx, ry, move):
    pv = Vector((0, 0.2, 0)); return Matrix.Translation(move) @ Matrix.Translation(pv) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-pv)
HM = turned(0.33, 0.03, 0.06, (0.22, -0.12, -DROP))

def pnt(h, d='#2a1a12', l='#fff0d0', k=1.0, var=0.4): return lambda P, N, cav, wide: worn(P, flat(P, h) * (1 - var / 2 + var * noise(P, 7, 2))[:, None], cav, wide, lin(d), lin(l), k)
def small(name, c, r, build, paint, mat, h=0.014):
    c = A(c, float); r = A((r,) * 3 if np.isscalar(r) else r, float); q = Sculpt(c - r, c + r, h); build(q, c); return q.mesh(name, paint, mat)
def facing(p, out, up=(0, 0, 1)):
    """A frame at p whose -Y looks along out."""
    y = -Vector(out).normalized(); x = y.cross(Vector(up)).normalized(); z = x.cross(y)
    return Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()

# ---------------------------------------------------------------- fur that takes its colour from where it grows
def pelt_material(name, rough=0.55, spec=0.22, root=0.55):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']
    a = N('ShaderNodeAttribute'); a.attribute_name = 'Col'; i = N('ShaderNodeHairInfo'); mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = root; mr.inputs['To Max'].default_value = 1.12; mr.inputs['From Max'].default_value = 0.6
    L(i.outputs['Intercept'], mr.inputs['Value']); v = N('ShaderNodeVectorMath'); v.operation = 'SCALE'; L(a.outputs['Color'], v.inputs[0]); L(mr.outputs[0], v.inputs['Scale']); L(v.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; return m
M_PELT = pelt_material('pelt')

def coat(name, obj, n, length, radius, colour, comb, keep=None, m=6, lift=0.3, clump=0.6, clumps=None, droop=0.2, wild=0.15, vary=0.35, tip=0.15):
    """fur() of the kit, but length and colour are functions of the root."""
    if QUICK: n = n // 3; radius = radius * 1.6
    P, N = on_surface(obj, n, keep); L = (length(P) if callable(length) else np.full(n, length)) * (0.6 + 0.6 * np.random.rand(n)); L = L[:, None]
    d = A(comb(P), float); d -= N * (d * N).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    d = d + wild * np.random.randn(n, 3) + lift * N; d /= np.linalg.norm(d, axis=1, keepdims=True); t = np.linspace(0, 1, m)[None, :, None]
    C = P[:, None] + d[:, None] * (L[:, None] * t) + A((0, 0, -1.0)) * droop * L[:, None] * t ** 2.2; col = colour(P.astype(np.float32))
    if clump:
        from scipy.spatial import cKDTree
        g = np.random.choice(n, clumps or max(8, n // 60), replace=False); _, j = cKDTree(P[g]).query(P); C += (C[g][j] - C) * (clump * t ** 1.4) * np.clip(1.6 - np.linalg.norm(P[g][j] - P, axis=1) / (0.7 * L[:, 0] + 0.03), 0, 1)[:, None, None]
        col = col * (0.82 + 0.36 * np.random.rand(len(g))[j])[:, None]
    o = strands(name, C, radius, M_PELT, tip); c4 = np.ones((n, 4), np.float32); c4[:, :3] = np.clip(col * (1 - vary / 2 + vary * np.random.rand(n))[:, None], 0, 1)
    o.data.attributes.new('Col', 'FLOAT_COLOR', 'CURVE').data.foreach_set('color', c4.ravel()); return o

# ---------------------------------------------------------------- head: a cat's short muzzle on a woman's skull
EX, EZ = 0.325, 1.185
def E_(x, y, z, sx=1): return (sx * (EX + x), y, EZ + z)
s = Sculpt((-1.35, -1.55, -1.3), (1.35, 1.3, 3.15), 0.0155)
s.add(ell((0, 0.16, 1.60), (0.80, 0.93, 0.79)), 0)
s.add(ell((0, -0.22, 1.00), (0.62, 0.58, 0.68)), 0.28)
s.add(chain([(0.50, 0.02, 0.86), (0.41, -0.20, 0.56), (0.21, -0.55, 0.31), (0, -0.69, 0.25)], [0.12, 0.10, 0.09, 0.09], 12), 0.18, sym=True)
s.add(ell((0.46, -0.52, 0.92), (0.22, 0.18, 0.15), (0, 0.3, 0.5)), 0.16, sym=True)                                            # cheekbones
s.add(chain([(0.07, -0.76, 1.42), (0.32, -0.77, 1.50), (0.60, -0.50, 1.46)], [0.06, 0.075, 0.05], 10), 0.16, sym=True)          # brow bone
s.add(ell((0, -0.66, 0.62), (0.29, 0.38, 0.23)), 0.18)                                                                        # muzzle
s.add(ell((0.135, -0.93, 0.625), (0.165, 0.16, 0.135)), 0.09, sym=True)
s.add(ell((0, -0.80, 0.345), (0.110, 0.15, 0.10)), 0.12)                                                                       # chin
s.add(chain([(0, -0.72, 1.46), (0, -0.84, 1.20), (0, -0.99, 0.96), (0, -1.07, 0.85)], [0.095, 0.095, 0.085, 0.075], 12), 0.13)
s.add(cap((0, 0.18, 0.5), (0, 0.24, -1.2), 0.42, 0.48), 0.2)
# eyes: long, tilted up, half lidded
s.push(E_(0, -0.80, 0), (0.19, 0.2, 0.14), -0.11, sym=True)
s.add(ell((EX, -0.55, EZ), 0.224), 0.05, sym=True)
s.add(chain([E_(-0.20, -0.70, -0.055), E_(-0.02, -0.785, 0.092), E_(0.22, -0.60, 0.105)], [0.022, 0.044, 0.030], 12), 0.04, sym=True)
s.cut(ell(E_(0.005, -0.78, -0.010), (0.212, 0.21, 0.098), (0, -0.30, 0)), 0.014, sym=True)
s.crease([E_(-0.17, -0.74, 0.07), E_(0.0, -0.78, 0.185), E_(0.25, -0.58, 0.165)], 0.020, 0.040, sym=True)
s.crease([E_(-0.17, -0.74, -0.12), E_(0.02, -0.74, -0.155), E_(0.20, -0.62, -0.05)], 0.022, 0.030, sym=True)
s.push((0.55, -0.55, 1.50), (0.13, 0.16, 0.09), -0.06); s.push((-0.36, -0.78, 1.60), (0.2, 0.2, 0.07), 0.05)      # one brow up
# nose leather
s.add(ell((0, -1.110, 0.840), (0.150, 0.068, 0.072)), 0.03); s.add(ell((0, -1.105, 0.775), (0.055, 0.055, 0.055)), 0.03)
s.cut(ell((0.066, -1.165, 0.805), (0.030, 0.045, 0.018), (0.2, 0.55, 0.3)), 0.016, sym=True)
s.crease([(0, -1.17, 0.74), (0, -1.15, 0.66), (0, -1.12, 0.565)], 0.020, 0.045, n=6)
# the half smile: up on the picture's left, open a little round the whistle on the right
mx = np.linspace(-0.47, 0.33, 21)
def mz(x): return 0.535 - 0.075 * np.minimum(np.abs(x) / 0.13, 1) ** 1.5 + np.where(x < 0, 0.95, 1.05) * np.maximum(np.abs(x) - 0.12, 0) ** 1.45
s.push((-0.56, -0.58, float(mz(-0.47)) + 0.10), (0.13, 0.16, 0.12), 0.080)      # the cheek it lifts
s.add(ell((-0.37, -0.60, 0.60), (0.17, 0.22, 0.17)), 0.16); s.add(ell((0.34, -0.62, 0.60), (0.14, 0.20, 0.14)), 0.14)      # no pit beside the muzzle
def front(P):
    """Points moved straight back or forth onto the face."""
    P = A(P, float).copy(); ys = np.linspace(-1.4, 0.2, 400)
    for p in P: d = ndimage.map_coordinates(s.D, ((np.stack([np.full(400, p[0]), ys, np.full(400, p[2])], 1) - s.lo) / s.h).T, order=1); p[1] = ys[np.argmax(d < 0)]
    return P
seam = front(np.stack([mx, mx * 0, mz(mx)], 1)); s.crease([tuple(p) for p in seam], 0.026, 0.085, n=60, snap=False)
def mouth(P, w, soft=0.4):
    """1 within w of the line of her mouth, seen from the front."""
    return line(A(P, np.float32) * (1, 0, 1), [(x, 0, z) for x, _, z in seam], w, soft, False, 40) * (P[:, 1] < -0.35)
low = front(np.stack([mx[8:-2] * 0.85, mx[8:-2] * 0, mz(mx[8:-2]) - 0.060], 1)); s.add(chain(low, 0.030, 0), 0.05)
s.cut(ell((0.205, -1.02, float(mz(0.205)) - 0.005), (0.062, 0.12, 0.045)), 0.02)      # where the whistle goes in
# ears: tall, tufted, the picture's right one notched
def ear(q, sx):
    m = lambda x, y, z: (sx * x, y, z)
    q.add(inter(ell(m(0.62, 0.10, 2.10), (0.37, 0.19, 0.80), (0, 0.34 * sx, -0.25 * sx)), half((0, 0, 1), 9)), 0.12)
    q.cut(ell(m(0.625, -0.115, 2.14), (0.245, 0.155, 0.60), (0, 0.34 * sx, -0.25 * sx)), 0.03)
for sx in (1, -1): ear(s, sx)
s.cut(cap((1.06, -0.4, 2.42), (1.06, 0.6, 2.42), 0.085), 0.02)
s.rough(0.006, 3.5, 3)

RUST, DEEP, CREAM, INK = '#b8501f', '#6b2412', '#f0d9b0', '#2a120e'
def fur_col(P):
    """Russet on top, cream below, ink where a lynx has it."""
    x = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; w = 0.05 * (noise(P, 5, 2, 4) - 0.5)
    c = flat(P, RUST) * (0.78 + 0.50 * noise(P, 2.4, 3))[:, None]; c = mix(c, lin('#dd7a2c'), 0.55 * near(P, (0, -0.95, 1.25), (0.26, 0.5, 0.55))); c = mix(c, lin(DEEP), 0.85 * smooth(1.80, 2.12, z + w + 0.08 * x) * (x < 0.62)); 
    cr = np.maximum.reduce([smooth(0.02, -0.05, z + w - 0.76) * smooth(0.40, 0.30, x + w) * smooth(-0.35, -0.55, y), smooth(0.02, -0.06, z + w - 0.24),          # muzzle, jaw, throat
                            near(P, (0.44, -0.55, 0.90), (0.25, 0.32, 0.17), True) * 1.5, near(P, (0.20, -0.85, 1.43), (0.12, 0.3, 0.07), True) * 0.9, near(P, (0.20, -0.86, 1.02), (0.12, 0.2, 0.12), True) * 0.8])
    c = mix(c, lin(CREAM), np.clip(cr, 0, 1) * 0.95)
    ink = np.zeros(len(P))
    for pts, r in (([(0.18, -0.80, 1.10), (0.15, -0.93, 0.95), (0.20, -0.96, 0.80)], 0.030), ([(0.56, -0.55, 1.28), (0.72, -0.35, 1.36), (0.82, -0.05, 1.30)], 0.055), ([(0.50, -0.58, 0.98), (0.66, -0.42, 0.86), (0.74, -0.15, 0.66)], 0.055), ([(0.46, -0.58, 0.76), (0.58, -0.44, 0.62), (0.62, -0.2, 0.44)], 0.046),
                   ([(0.09, -0.80, 1.58), (0.12, -0.74, 1.78), (0.10, -0.55, 2.05)], 0.036), ([(0.26, -0.76, 1.68), (0.32, -0.64, 1.86), (0.32, -0.42, 2.08)], 0.034)):
        ink = np.maximum(ink, line(P + w[:, None], pts, r, 0.5, True, 12, s))
    for sg, dz in ((-1, 0.075), (1, 0.0)): ink = np.maximum(ink, line(P + 0.4 * w[:, None], [(0.12 * sg, -0.84, 1.40 + dz * 0.2), (0.30 * sg, -0.82, 1.535 + dz), (0.46 * sg, -0.68, 1.575 + dz), (0.62 * sg, -0.48, 1.52 + dz)], 0.036, 0.4, False, 14, s))      # brows
    c = mix(c, lin(INK), 0.92 * ink); up = np.minimum(np.linalg.norm(P - A((0.90, 0.08, 2.75)), axis=1), np.linalg.norm(P - A((-0.90, 0.08, 2.75)), axis=1)); return mix(c, lin(INK), 0.9 * smooth(0.42, 0.24, up))
def liner(P):
    """The dark round her eyes, drawn out to a point."""
    u, v = np.abs(P[:, 0]) - EX - 0.005, P[:, 2] - EZ; a, b = u * 0.955 + v * 0.296, v * 0.955 - u * 0.296; f = (P[:, 1] < -0.2)
    wing = np.clip((a - 0.10) / 0.28, 0, 1); k = np.maximum(smooth(1.0, 0.90, np.hypot(a / 0.275, (b - 0.012) / 0.158)), (a > 0.08) * (a < 0.40) * smooth(0.012, 0.0, np.abs(b - 0.055 - 0.10 * wing ** 1.3) - 0.055 * (1 - wing))); return k * f
def nose_(P): return near(P, (0, -1.14, 0.825), (0.27, 0.20, 0.165))
def skin(P, N, cav, wide):
    c = fur_col(P) * 0.75; x = np.abs(P[:, 0])
    inn = (N[:, 1] < -0.2) * smooth(1.80, 1.95, P[:, 2]) * near(P, (0.70, -0.05, 2.2), (0.42, 0.5, 0.75), True) * 1.6; c = mix(c, lin('#c9826a'), np.clip(inn, 0, 0.9))
    c = worn(P, c, cav * 1.2, wide, lin('#3a1510'), lin('#ffe0b0'), 0.8)
    c = mix(c, worn(P, flat(P, '#1c0a10'), cav, wide, lin('#080204'), lin('#6a3a48'), 0.7), smooth(0.25, 0.55, nose_(P)))
    c = mix(c, lin('#1c0b0c'), 0.97 * np.maximum(mouth(P, 0.030), mouth(P, 0.044, 0.3) * smooth(-0.14, -0.22, P[:, 0]))); c = mix(c, lin('#7c3434'), 0.75 * line(P, [tuple(p) for p in low[::2]], 0.036, 0.4, False, 20))
    return mix(c, lin('#170a0c'), 0.97 * liner(P))
M_SKIN = material('skin', 0.5, sss=0.05, sss_col=(0.9, 0.4, 0.2), bump=0.2, bump_scale=22, spec=0.45)
face = s.mesh('head', skin, M_SKIN); HEAD = [face]
M_EYE = material('eye', 0.22, spec=0.3, coat=0.2, emit=0.35)
HEAD += [eye((sx * EX, -0.565, EZ - 0.002), 0.188, '#58d8a8', M_EYE, M_EYE, (-0.23, -1, 0.0), 0.40, 0.78, white='#b9c4b0') for sx in (1, -1)]

NOSE = A((0, -1.18, 0.88))
def comb_face(P):
    d = P - NOSE; d[:, 2] *= 1.0; low_ = smooth(1.0, 0.5, P[:, 2])[:, None]; d = d / np.linalg.norm(d, axis=1, keepdims=True); d = d + low_ * A((0, 0.15, -0.55)); e = smooth(1.95, 2.2, P[:, 2])[:, None]; return d * (1 - e) + A((0, -0.1, 1.0)) * e
def face_len(P):
    return (1 - 0.75 * mouth(P, 0.12)) * (0.022 + 0.110 * smooth(-0.62, 0.05, P[:, 1]) + 0.10 * smooth(1.75, 2.1, P[:, 2]) * (np.abs(P[:, 0]) < 0.6))
def face_keep(P, N):
    k = 1 - smooth(0.22, 0.34, nose_(P)); k = k * (1 - np.clip(liner(P) * 2, 0, 1))
    k = k * (np.maximum(mouth(P, 0.042, 0.2), mouth(P, 0.058, 0.2) * (P[:, 0] < -0.17)) < 0.5) * (line(P, [tuple(p) for p in low[::2]], 0.032, 0.2, False, 20) < 0.5) * (P[:, 1] < 0.75) * (P[:, 2] > -1.0)
    ear_in = (N[:, 1] < -0.2) & (P[:, 2] > 1.95) & (np.abs(P[:, 0]) > 0.42) & (near(P, (0.70, -0.05, 2.2), (0.36, 0.4, 0.65), True) > 0.25); return k * (1 - 0.93 * ear_in)
HEAD.append(coat('fur', face, 200000, face_len, 0.0052, fur_col, comb_face, face_keep, clump=0.45, clumps=9000, lift=0.16, wild=0.10, droop=0.05))
# cheek ruffs: long, swept out and down, ink at the lower edge
def ruff_keep(P, N): return near(P, (0.66, 0.04, 0.70), (0.22, 0.30, 0.50), True)
def ruff_comb(P): return np.stack([np.sign(P[:, 0]) * 1.0, np.full(len(P), -0.05), -0.25 - 0.9 * smooth(1.0, 0.35, P[:, 2])], 1)
def ruff_col(P): c = mix(fur_col(P), lin(CREAM), 0.75 * smooth(1.05, 0.72, P[:, 2])); return mix(c, lin(INK), 0.8 * smooth(0.60, 0.68, noise(P, 4.5, 2, 9)) * smooth(0.25, 0.5, P[:, 2]))
HEAD.append(coat('ruff', face, 15000, lambda P: 0.24 + 0.22 * smooth(1.0, 0.45, P[:, 2]), 0.0085, ruff_col, ruff_comb, ruff_keep, m=8, clump=0.80, clumps=150, lift=0.55, wild=0.07, droop=0.28))
fg = Sculpt((-0.45, -1.35, 0.25), (0.1, -0.6, 0.75), 0.008); f0 = seam[6]; fg.add(chain([f0 + (0, 0.03, 0.02), f0 + (0.004, -0.024, -0.015), f0 + (0.014, -0.024, -0.105)], [0.034, 0.030, 0.005], 8), 0)
HEAD.append(fg.mesh('fang', pnt('#f4ead0', '#6a4a2a', '#ffffff'), material('tooth', 0.25, spec=0.6, coat=0.3)))
# inside the ears, tufts on their tips, whiskers
inear = lambda P, N: (P[:, 2] > 1.98) * (np.abs(P[:, 0]) > 0.50 + 0.6 * np.maximum(2.2 - P[:, 2], 0)) * (N[:, 1] < -0.1) * near(P, (0.54, -0.05, 2.02), (0.26, 0.4, 0.62), True)
HEAD.append(coat('earfur', face, 7000, 0.20, 0.0060, lambda P: mix(flat(P, CREAM), lin('#a8602c'), 0.25 + 0.6 * smooth(0.60, 0.74, np.abs(P[:, 0]) - 0.20 * (P[:, 2] - 2.0))), lambda P: np.stack([np.sign(P[:, 0]) * 0.30, np.full(len(P), -0.2), np.full(len(P), 1.0)], 1), inear, m=8, clump=0.55, clumps=420, lift=0.40, wild=0.16, droop=0.0))
TUFT = hair_material('tuft', '#120808', '#3a1a14', rough=0.5, spec=0.25); tf = []
ET = []
for sx in (1, -1):
    top = A((sx * 0.885, 0.08, 2.80)); ET.append(top)
    for j in range(6): tf.append(lock([top + (sx * -0.03, 0, -0.16), top + (sx * (0.02 + 0.01 * j), 0, 0.05), top + (sx * (0.02 + 0.03 * j), 0.02 * j - 0.05, 0.30 - 0.025 * j)], 0.060, 60, 0.008, 0.2, 1, m=12))
HEAD.append(strands('tufts', np.concatenate(tf), 0.0075 * (1.6 if QUICK else 1), TUFT, 0.3))
wh = []
for sx in (1, -1):
    for j, (z, a) in enumerate(((0.69, 0.20), (0.64, 0.05), (0.66, 0.12))):
        p = s.snap(A([(sx * (0.20 + 0.02 * (j % 2)), -1.05, z)]))[0]; wh.append(spline([p, p + (sx * 0.30, -0.06, a * 0.4 + 0.05), p + (sx * 0.62, 0.08, a - 0.04)], 14))
HEAD.append(strands('whiskers', np.stack(wh), 0.0062, hair_material('whisker', '#e8dcc8', '#fffaf0'), 0.2))

# ---------------------------------------------------------------- the mane: swept back between the ears, one thick plait forward, a thin one at the temple
H_MAT = hair_material('hair', '#3c0f0a', '#a03418', '#e88f3c', 0.09, 0.40, 0.4); CORE = material('core', 0.9, color='#260a08'); q_ = 1.6 if QUICK else 1.0
rs = np.random.RandomState(4); locks = []
for i in range(58):
    k = (i % 29) / 28 * 2 - 1; row = i // 29; j = rs.normal(size=3) * 0.03
    a = k * 0.40; p0 = A((0.40 * k, -0.60 + 0.18 * abs(k) + 0.30 * row, 2.10 - 0.05 * abs(k) + 0.17 * row)); 
    p1 = p0 + (0.10 * k + 0.06, 0.10, 0.27 - 0.05 * row + j[2]); p2 = A((0.52 * k + 0.10 + j[0], 0.40 + 0.2 * row, 2.62 + j[2] - 0.10 * abs(k))); p3 = A((0.70 * k + 0.10, 1.00, 2.10 + j[1])); p4 = A((0.95 * k + 0.05, 1.10, 1.0)); p5 = A((1.05 * k + j[0], 0.9, -0.2))
    locks.append(lock([p0 - (0, -0.05, 0.05), p0 + (0.02 * k, -0.02, 0.07), p1, p2, p3, p4, p5], 0.085, 70, 0.02, 0.5, 0.6, m=30))
for i in range(26):      # short hair that hides the parting
    k = i / 25 * 2 - 1; j = rs.normal(size=3) * 0.05; locks.append(lock([(0.44 * k, -0.60 + 0.16 * abs(k), 2.02 - 0.04 * abs(k)), (0.46 * k + 0.03, -0.60 + 0.16 * abs(k) + j[0], 2.18 + j[1]), (0.48 * k + 0.08, -0.42, 2.38 + j[2]), (0.52 * k + 0.12, -0.10, 2.52)], 0.060, 60, 0.02, 0.2, 0.6, m=30))
for x, z, l in ((-0.36, 1.98, 0.30), (-0.24, 2.02, 0.42), (-0.12, 2.03, 0.34), (0.02, 2.04, 0.46), (0.14, 2.03, 0.36)):      # wisps over the hairline
    locks.append(lock([(x - 0.02, -0.52, z + 0.16), (x, -0.70, z + 0.08), (x + 0.10, -0.80, z - 0.10), (x + 0.22, -0.86, z - l)], 0.034, 34, 0.01, 0.1, 0.6, m=30))
for i in range(13):      # the forelock falls across one brow
    k = i / 12; j = rs.normal(size=3) * 0.02; locks.append(lock([(-0.30 + 0.42 * k, -0.36, 2.26), (-0.18 + 0.40 * k, -0.62, 2.36 + 0.03 * k + j[2]), (0.14 + 0.34 * k, -0.86, 2.18 + 0.04 * k), (0.42 + 0.26 * k + j[0], -0.80, 1.84 + 0.10 * k), (0.62 + 0.18 * k, -0.62, 1.46 + 0.18 * k + j[1]), (0.70 + 0.20 * k + 2 * j[0], -0.56, 1.00 + 0.30 * k + 5 * j[1])], 0.060, 60, 0.02, 0.15, 0.6, m=30))
HEAD.append(strands('mane', np.concatenate(locks), 0.0075 * q_, H_MAT, 0.35))
back = []
for sx in (1, -1):      # the mass behind her neck, seen on both sides of it
    for i in range(34):
        k = i / 33; j = rs.normal(size=3); back.append(lock([(sx * 0.55, 0.45 + 0.3 * k, 1.9), (sx * (0.88 + 0.08 * k), 0.45 + 0.3 * k, 1.35), (sx * (1.00 + 0.12 * k) + 0.04 * j[0], 0.40 + 0.3 * k, 0.65), (sx * (1.02 + 0.22 * k) + 0.06 * j[1], 0.36 + 0.3 * k, -0.05), (sx * (1.00 + 0.36 * k) + 0.10 * j[2], 0.30 + 0.3 * k, -0.75 - 0.5 * rs.rand())], 0.095, 60, 0.05, 0.25, 0.8, m=26))
HEAD.append(strands('back', np.concatenate(back), 0.0075 * q_, H_MAT, 0.2))
n0 = set(bpy.context.scene.objects)
M_BONE = material('bone', 0.45, bump=0.10, bump_scale=14, sss=0.08); M_BRASS = material('brass', 0.32, 0.9, bump=0.12, bump_scale=8); M_BEAD = material('bead', 0.30, coat=0.4); M_WRAP = material('wrap', 0.7, bump=0.5, bump_scale=30, spec=0.3)
BRASS = pnt('#cf9238', '#3d2010', '#ffdf96'); BONE = pnt('#e4d3a8', '#4a3018', '#fffbea'); ICE = pnt('#4fb8d8', '#0c3850', '#d8f8ff', 0.9); TEAL = pnt('#1f8a80', '#062a2c', '#9ff0dc', 0.9)
def ring(name, c, t, w, kind):
    r = Vector(t).to_track_quat('Z', 'Y').to_euler(); c = A(c, float)
    if kind == 'wrap':
        def b(q, c):
            for k in np.linspace(-0.13, 0.13, 5): q.add(torus(c + A(t) * k, w * 0.88, 0.036, r), 0.012)
        return small(name, c, w + 0.3, b, TEAL, M_WRAP, 0.012)
    def b(q, c): q.add(torus(c, w * 0.74, 0.10, r), 0.02)
    return small(name, c, w + 0.3, b, ICE if kind == 'ice' else BRASS, M_BEAD if kind == 'ice' else M_BRASS)
P_, T_, W_ = braid('thin', [(-0.70, -0.02, 1.95), (-0.86, -0.20, 1.55), (-0.93, -0.32, 1.02), (-0.92, -0.38, 0.50), (-0.86, -0.46, 0.02)], 0.105, H_MAT, CORE, n=44, tail=0.22, m=70)
for i, k in ((34, 'ice'), (68, 'brass')): ring(f'thin{i}', P_[i], T_[i], W_[i] * 1.12, k)
# her earring, frost blue on a brass hoop
small('hoop', (-0.98, 0.02, 2.02), 0.2, lambda q, c: q.add(torus(c, 0.115, 0.022, (math.pi / 2, 0, 0.3)), 0), BRASS, M_BRASS, 0.011); small('hoop2', (-1.02, -0.02, 1.86), 0.12, lambda q, c: q.add(ell(c, (0.05, 0.05, 0.075)), 0), ICE, M_BEAD, 0.010)
HEAD += [o for o in bpy.context.scene.objects if o not in n0]

# ---------------------------------------------------------------- the whistle: a hollow bone, carved and bound, in the corner of her mouth
W0, W1 = A((0.17, -1.00, float(mz(0.205)) - 0.00)), A((0.98, -1.50, 0.24)); WL = float(np.linalg.norm(W1 - W0))
def whistle(q, c):      # along x from 0 to 1.12
    q.add(chain([(0, 0, 0), (0.16, 0, 0), (0.30, 0, 0.0), (0.62, 0, 0), (0.88, 0, 0)], [0.048, 0.066, 0.108, 0.088, 0.100], 20), 0)
    for z in (-0.082, 0.082): q.add(ell((0.965 + 0.25 * z, -0.01, z), (0.112, 0.105, 0.098)), 0.045)                       # the joint of the bone
    q.cut(box((0.335, -0.100, 0.045), (0.060, 0.06, 0.045), (0.4, 0, 0), 0.008), 0.010)                          # the lip that sings
    for x in (0.56, 0.68): q.cut(ell((x, -0.090, 0.015), (0.030, 0.05, 0.030)), 0.010)
    for x in (0.215, 0.455, 0.80): q.cut(torus((x, 0, 0), 0.100, 0.010, (0, math.pi / 2, 0)), 0.008)
def bone_p(P, N, cav, wide):
    c = BONE(P, N, cav * 1.3, wide); hole = np.maximum.reduce([near(P, (0.335, -0.085, 0.045), (0.085, 0.075, 0.065)), near(P, (0.56, -0.085, 0.015), 0.046), near(P, (0.68, -0.085, 0.015), 0.046)]); c = mix(c, lin('#1c0e08'), 0.95 * smooth(0.10, 0.45, hole))
    return mix(c, lin('#8a5a2a'), 0.45 * smooth(0.18, 0.0, P[:, 0]))
W_M = Matrix.Translation(W0) @ Vector(W1 - W0).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Euler((-0.35, 0, 0)).to_matrix().to_4x4() @ Matrix.Scale(WL / 1.0, 4)
wq = Sculpt((-0.08, -0.2, -0.24), (1.16, 0.2, 0.24), 0.0085); whistle(wq, None); wo = wq.mesh('whistle', bone_p, M_BONE)
bq = Sculpt((0.3, -0.2, -0.2), (0.95, 0.2, 0.2), 0.009)
for x in (0.44, 0.475, 0.51, 0.80, 0.835): bq.add(torus((x, 0, 0), 0.092, 0.022, (0, math.pi / 2, 0)), 0.008)
bo = bq.mesh('binding', ICE, M_WRAP)
for o in (wo, bo): o.matrix_world = W_M
HEAD += [wo, bo]
for o in HEAD: o.matrix_world = HM @ o.matrix_world
WT = W_M; tipw = HM @ (W_M @ Vector((0.82, 0, -0.11)))      # where its cord is tied

# ---------------------------------------------------------------- body: a hunter's jerkin over a green shirt, a wide cowl
NX = 0.16
b = Sculpt((-2.7, -1.5, -4.0), (2.7, 1.7, -0.9), 0.026)
b.add(ell((0, 0.32, -3.1), (1.28, 0.80, 1.65)), 0); b.add(chain([(0, 0.30, -1.80), (0.80, 0.30, -1.86), (1.50, 0.30, -2.10)], [0.42, 0.36, 0.34], 10), 0.35, True); b.add(cap((1.58, 0.3, -2.15), (1.95, 0.10, -4.0), 0.37, 0.30), 0.22, True)
b.add(ell((1.66, 0.28, -2.36), (0.46, 0.46, 0.56)), 0.2, True); b.add(ell((0.48, -0.30, -2.95), (0.50, 0.38, 0.48)), 0.35, True); base = b.D.copy(); GX, GY, GZ = np.meshgrid(*b.ax, indexing='ij', sparse=True)
M_CLOTH = material('cloth', 0.85, bump=0.28, bump_scale=34, spec=0.2, sheen=0.3); M_HIDE = material('hide', 0.62, bump=0.5, bump_scale=9, spec=0.35)
b.rough(0.05, 2.2, 3, 7); b.mesh('shirt', pnt('#1d6a60', '#062022', '#7fd8c0', 1.0, 0.6), M_CLOTH)
bb = Sculpt.__new__(Sculpt); bb.__dict__.update(b.__dict__); bb.D = ndimage.gaussian_filter(base, 2.0)
def layer(name, off, t, region, paint, mat, seed, edge=0.02, extra=None):
    q = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, 0.026 / (1.0)); P = np.stack(np.broadcast_arrays(GX, GY, GZ), -1).reshape(-1, 3); w = edge * 2 * (noise(P, 2.2, 3, seed) - 0.5).reshape(b.D.shape)
    q.D = np.maximum(np.abs(base - off) - t, region(GX, GY, GZ) + w).astype(np.float32); q.D = ndimage.gaussian_filter(q.D, 0.6); 
    if extra: extra(q)
    q.rough(0.016, 2.0, 3, seed); return q.mesh(name, paint, mat)
r_j = lambda x, y, z: np.maximum(np.abs(x) - 1.22 + 0.16 * (z + 2.1) ** 2 * (z > -2.1) + 0.10 * (z + 2.1) * (z < -2.1) * -0.6, z + 1.52)
def jerkin(P, N, cav, wide):
    c = flat(P, '#83461f') * (0.55 + 0.9 * noise(P, 1.9, 5, 2))[:, None]; c = mix(c, lin('#3a1a0e'), 0.6 * smooth(0.58, 0.72, noise(P, 3.0, 4, 5))); e = r_j(P[:, 0], P[:, 1], P[:, 2]); c = mix(c, lin('#2c6f78'), 0.85 * smooth(-0.13, -0.11, e) * (N[:, 1] < 0.6))
    c = mix(c, lin('#d9b277'), 0.8 * line(np.stack([e, e * 0, e * 0], 1).astype(np.float32), [(-0.165, 0, 0), (-0.165, 0, 0.001)], 0.012, 0.5) * (np.sin(P[:, 2] * 45 + P[:, 0] * 30) > -0.2)); return worn(P, c, cav * 1.3, wide, lin('#1a0b06'), lin('#efb878'), 1.0)
layer('jerkin', 0.075, 0.045, r_j, jerkin, M_HIDE, 3, extra=lambda q: (q.crease([(-0.42, -0.9, -1.7), (-0.42, -0.9, -2.4), (-0.42, -0.9, -3.6)], 0.030, 0.07, n=20), q.crease([(0.62, -0.9, -1.75), (0.80, -0.9, -2.5), (0.78, -0.9, -3.6)], 0.022, 0.03, n=20)))
def sd(x, z): return ((x - 0.95) * 0.68 - (z + 1.75) * 0.73)      # across the baldric
r_s = lambda x, y, z: np.maximum(np.maximum(np.abs(sd(x, z)) - 0.165, z + 1.55), y - 0.4)
def strap(P, N, cav, wide):
    c = flat(P, '#4a2412') * (0.65 + 0.7 * noise(P, 3, 4, 2))[:, None]; e = np.abs(sd(P[:, 0], P[:, 2])); al = P[:, 0] * 0.73 + P[:, 2] * 0.68; c = mix(c, lin('#e2bd84'), 0.85 * smooth(0.012, 0.006, np.abs(e - 0.125)) * (np.sin(al * 42) > -0.1)); return worn(P, c, cav * 1.2, wide, lin('#140806'), lin('#d89a62'), 1.0)
layer('baldric', 0.155, 0.04, r_s, strap, M_HIDE, 5, 0.006)
def on_body(p, lift): return bb.snap(A([p], float), lift, 30)[0]

# lacing down the front
LX = -0.42
M_THONG = material('thong', 0.7, bump=0.4, bump_scale=30, spec=0.3)
for i in range(4):
    z = -2.10 - 0.22 * i
    for sx in (1, -1): tube('lace', spline([on_body((LX - 0.15 * sx, -1.2, z), 0.10), on_body((LX, -1.2, z - 0.07), 0.17 + 0.02 * sx), on_body((LX + 0.15 * sx, -1.2, z - 0.14), 0.10)], 10), 0.026, M_THONG, 8, '#e6d2a6')
# small whistles for small animals, in loops on the baldric
def pipe(L_, r): return lambda q, c: (q.add(chain([c + (0, 0, L_ / 2), c - (0, 0, L_ / 2)], [r, r * 0.8]), 0), q.add(ell(c + (0, 0, L_ / 2), r * 1.35), 0.03), q.cut(box(c + (0, -r, L_ * 0.16), (r * 0.6, r * 0.6, 0.035), r=0.004), 0.008), q.cut(torus(c - (0, 0, L_ * 0.22), r * 0.95, 0.010), 0.006))
for i, (x, L_, r, h, m_, pt) in enumerate(((0.62, 0.42, 0.070, 0, M_BONE, BONE), (0.32, 0.36, 0.060, 0, M_BRASS, BRASS), (0.02, 0.44, 0.066, 0, M_BONE, BONE))):
    z = -1.75 + (x - 0.95) * 0.68 / 0.73 ; p = on_body((x, -1.3, z), 0.27); o = small(f'pipe{i}', (0, 0, 0), (0.14, 0.14, 0.34), pipe(L_, r), pt, m_, 0.0095); o.matrix_world = Matrix.Translation(p) @ Euler((0.12, 0.0 + 0.75, 0)).to_matrix().to_4x4()
    t = small(f'loop{i}', (0, 0, 0), 0.16, lambda q, c, r=r: [q.add(torus(c + (0, 0, k), r + 0.012, 0.020), 0.01) for k in (-0.05, -0.02)], pnt('#6e3a1c', '#1a0b06', '#e0a870'), M_THONG, 0.0095); t.matrix_world = o.matrix_world

# the cowl: thick folds of green wool round her neck, a frost blue hem
def fold(z, rx, ry, dip, r, ph): a = np.linspace(-math.pi, math.pi, 37); return [(NX + rx * math.sin(t), 0.18 - ry * math.cos(t), z - dip * (0.5 + 0.5 * math.cos(t)) + 0.035 * math.sin(3 * t + ph)) for t in a]
cw = Sculpt((-1.5, -1.45, -2.4), (1.7, 1.6, -0.6), 0.021); F_ = [((-1.12, 0.62, 0.66, 0.24, 0), 0.125), ((-1.28, 0.78, 0.82, 0.30, 1.3), 0.150), ((-1.47, 0.92, 0.96, 0.36, 2.9), 0.155)]
for f_, r in F_: cw.add(chain(fold(*f_[:4], r, f_[4]), r * (1 + 0.22 * np.sin(np.linspace(0, 19, 37) + f_[4]))), 0.07)
rs2 = np.random.RandomState(2); cw.add(chain(fold(-1.36, 0.70, 0.72, 0.32, 0, 0), 0.20), 0.05)
for i in range(11): a = rs2.uniform(-1.7, 1.2); r_ = rs2.choice([0.0, 0.5, 1.0]); d_ = rs2.uniform(0.35, 0.7); P = [(NX + (0.75 + 0.30 * r_) * math.sin(a + d_ * k), 0.10 - (0.80 + 0.30 * r_) * math.cos(a + d_ * k), -1.13 - 0.33 * r_ - 0.31 * (0.5 + 0.5 * math.cos(a + d_ * k)) - 0.10 * k) for k in (0, 0.33, 0.67, 1)]; cw.crease(P, 0.042, 0.050, n=14)
cw.rough(0.03, 3, 3, 2)
def cowl(P, N, cav, wide):
    c = flat(P, '#1c7a70') * (0.62 + 0.76 * noise(P, 2.4, 4))[:, None]; a = np.arctan2(P[:, 0] - NX, -(P[:, 1] - 0.18)); zz = P[:, 2] + 0.18 * (1 + np.cos(a)) + 1.47 - 0.035 * np.sin(3 * a + 2.9); hem = smooth(-0.015, -0.03, zz) * smooth(-0.13, -0.115, zz)
    tri = np.abs((a * 4.6) % 1 - 0.5) * 2; c = mix(c, lin('#8fdcf0'), 0.9 * hem * smooth(0.0, 0.12, tri - (zz + 0.12) / 0.10) * smooth(0.22, 0.4, noise(P, 8, 3, 5))); return worn(P, c, cav * 1.3, wide, lin('#05201f'), lin('#8fe6cc'), 1.0)
cw.mesh('cowl', cowl, M_CLOTH)
# a string on the whistle: beads and a jay's feather
tw = A(tipw); tube('cord', spline([tw + (0, 0, 0.03), tw + (0.01, -0.01, -0.12), tw + (0.0, 0, -0.32)], 20), 0.016, M_THONG, 8, '#3a1c10')
for k, (d, kind, m_) in enumerate(((0.12, ICE, M_BEAD), (0.225, BRASS, M_BRASS))): small(f'cb{k}', tw + (0.01, -0.005, -d), 0.12, lambda q, c: q.add(ell(c, (0.055, 0.055, 0.058)), 0), kind, m_, 0.010)
def vane(u, v):
    w = 0.115 * np.sin(np.pi * np.clip(v * 0.93 + 0.07, 0, 1)) ** 0.7 * (1 - 0.25 * v); x = (u * 2 - 1); return np.stack([tw[0] + x * w + 0.10 * v ** 2, tw[1] - 0.02 + 0.05 * np.abs(x) - 0.06 * v, tw[2] - 0.28 - 0.62 * v + 0.06 * np.abs(x) - 0.04 * np.abs(x) ** 2], -1)
def vane_p(P, u, v):
    x = np.abs(u * 2 - 1); c = mix(flat(P, '#3aa0e0'), lin('#0f2f6a'), 0.9 * (np.sin(v * 58 + x * 5) > 0.35) * (v < 0.72) * (u > 0.5)); c = mix(c, lin('#f2f8ff'), 0.95 * smooth(0.80, 0.84, v)); c = mix(c, lin('#10203c'), smooth(0.70, 0.73, v) * smooth(0.81, 0.79, v)); return mix(c, lin('#fff2d8'), smooth(0.09, 0.05, x))
sheet('feather', vane, 24, 90, vane_p, material('feather', 0.6, sheen=0.3), 0.010, lambda P, u, v: (np.abs(u * 2 - 1) > 0.55) & (np.abs(((v + 0.2 * np.abs(u * 2 - 1)) * 7) % 1 - 0.5) < 0.05))
# the great plait over her shoulder, bound in green
P_, T_, W_ = braid('plait', [(1.02, 0.30, -0.10), (1.20, -0.10, -0.75), (1.32, -0.66, -1.45), (1.26, -1.02, -2.2), (1.10, -1.18, -3.0)], 0.235, H_MAT, CORE, n=130, tail=0.5, m=100)
for i, k in ((30, 'wrap'), (52, 'ice'), (70, 'brass')): ring(f'plait{i}', P_[i], T_[i], W_[i] * 1.12, k)

# ---------------------------------------------------------------- the shoulder pad the cub sits on
def pad(sx, col, d, l):
    q = Sculpt((-2.6, -0.95, -3.0), (-0.6, 1.3, -1.3), 0.019); q.add(inter(shell(ell((-1.62, 0.26, -2.42), (0.78, 0.72, 0.80), (0, -0.40, 0)), 0.05), half((0.25, 0, -1), 2.12)), 0); q.add(inter(shell(ell((-1.58, 0.26, -2.36), (0.66, 0.66, 0.80), (0, -0.40, 0)), 0.05), half((0.25, 0, -1), 1.78)), 0.02)
    for i in range(7): q.crease([(-1.05 - 0.17 * i, -0.60, -1.90 - 0.03 * i), (-1.08 - 0.17 * i, -0.66, -2.06 - 0.03 * i)], 0.018, 0.035, n=5)
    q.rough(0.012, 3, 3, 5); f = pnt(col, d, l, 1.1, 0.7)
    def paint_(P, N, cav, wide):
        c = f(P, N, cav, wide); e = 2.12 - (0.25 * P[:, 0] - P[:, 2]) / 1.031; e = np.where(P[:, 2] < -2, e, 9); c = mix(c, lin('#7fd4ee'), 0.85 * smooth(0.055, 0.062, e) * smooth(0.10, 0.093, e)); return c
    o = q.mesh(f'pad{sx}', paint_, M_HIDE)
    if sx > 0: o.matrix_world = Matrix.Diagonal((-1, 1, 1, 1)); 
    return o
pad(-1, '#a4632c', '#2a1208', '#f4c488'); pad(1, '#7a3f1c', '#1c0b06', '#e0a468')

# ---------------------------------------------------------------- the cub
C0 = set(bpy.context.scene.objects)
c = Sculpt((-1.05, -0.75, -1.55), (1.05, 0.85, 0.80), 0.0135)
c.add(ell((0, 0.02, 0), (0.50, 0.42, 0.40)), 0); c.add(ell((0.26, -0.16, -0.15), (0.24, 0.22, 0.20)), 0.12, True)                         # a round head, all cheeks
c.add(ell((0, -0.36, -0.115), (0.19, 0.13, 0.115)), 0.12); c.add(ell((0, -0.33, -0.27), (0.17, 0.11, 0.07)), 0.09)                       # snout, underjaw
CE = [(0.215, -0.245, 0.055), (-0.215, -0.245, 0.055)]
c.push((0.215, -0.42, 0.055), (0.13, 0.15, 0.12), -0.05, True); c.add(ell(CE[0], 0.185), 0.03, True); c.cut(ell((0.220, -0.45, 0.052), (0.142, 0.19, 0.142)), 0.014, True)
c.add(ell((0, -0.485, -0.055), (0.060, 0.035, 0.036)), 0.03); c.cut(ell((0.033, -0.52, -0.06), (0.014, 0.03, 0.011)), 0.008, True)
smx = np.linspace(-0.31, 0.31, 11); sm = c.snap(np.stack([smx, -0.52 + 1.3 * smx ** 2, -0.225 + 1.7 * smx ** 2], 1)); c.crease([tuple(p) for p in sm], 0.017, 0.060, n=20)
for sx in (1, -1):      # leaf ears: one up, one flopped
    e_ = [(0.42, 0.08, 0.10), (0.66, 0.10, 0.28), (0.92, 0.16, 0.40)] if sx < 0 else [(0.42, 0.08, 0.10), (0.68, 0.06, 0.20), (0.90, 0.02, 0.02)]
    m = lambda p, dx=0: (p[0] * sx, p[1] + dx, p[2]); c.add(chain([m(p) for p in e_], [0.10, 0.125, 0.015], 12), 0.05); c.cut(chain([m(e_[0], -0.10), m(e_[1], -0.105), m(((e_[1][0] + e_[2][0]) / 2 + 0.03, e_[2][1], (e_[1][2] + e_[2][2]) / 2), -0.06)], [0.05, 0.085, 0.02], 10), 0.03)
c.add(ell((0, 0.14, -0.78), (0.42, 0.38, 0.46)), 0.10); c.add(ell((0, -0.08, -0.80), (0.30, 0.24, 0.34)), 0.12)                          # the body and a round belly
c.add(ell((0.34, 0.02, -1.10), (0.22, 0.32, 0.22)), 0.08, True); c.add(ell((0.36, -0.28, -1.24), (0.15, 0.20, 0.10)), 0.06, True)          # haunches, hind feet
c.add(chain([(0.29, -0.05, -0.50), (0.30, -0.28, -0.80), (0.17, -0.42, -1.14)], [0.115, 0.095, 0.10], 10), 0.05, True); c.add(ell((0.165, -0.47, -1.20), (0.115, 0.13, 0.085)), 0.04, True)
for x in (0.105, 0.165, 0.225): c.crease([(x, -0.60, -1.14), (x, -0.59, -1.24)], 0.010, 0.022, True, 4)
c.add(chain([(0.15, 0.42, -1.05), (0.52, 0.20, -1.20), (0.66, -0.20, -1.26), (0.60, -0.44, -1.42)], [0.11, 0.085, 0.065, 0.05], 16), 0.05)      # the tail comes round to the front
c.rough(0.008, 5, 3, 3)
def cub(P, N, cav, wide):
    q = flat(P, '#6f4fb4') * (0.72 + 0.56 * noise(P, 3.5, 3))[:, None]; q = mix(q, lin('#b48af0'), 0.45 * near(P, (0, -0.4, 0.1), (0.5, 0.4, 0.4))); q = mix(q, lin('#34206e'), 0.75 * smooth(0.60, 0.68, noise(P, 5.5, 2, 6)) * smooth(-0.15, 0.15, P[:, 1] + 0.1 * P[:, 2]))
    q = mix(q, lin('#f0dcd8'), 0.9 * np.maximum.reduce([near(P, (0, -0.42, -0.25), (0.27, 0.2, 0.17)), 1.2 * near(P, (0, -0.32, -0.80), (0.27, 0.3, 0.42)) * (np.abs(P[:, 0]) < 0.26)]).clip(0, 1)); q = mix(q, lin('#d77f9a'), 0.6 * near(P, (0.36, -0.33, -0.16), (0.12, 0.2, 0.08), True))
    q = mix(q, lin('#e08aa8'), 0.75 * smooth(0.55, 0.65, np.abs(P[:, 0])) * (P[:, 2] > -0.3) * (N[:, 1] < -0.3) * smooth(0.0, 0.25, cav + wide + 0.15)); q = mix(q, lin('#34206e'), 0.8 * smooth(-1.22, -1.32, P[:, 2]) * (P[:, 0] > 0.45))
    q = worn(P, q, cav * 1.3, wide, lin('#1a0c38'), lin('#ecd8ff'), 1.0); q = mix(q, lin('#0a1024'), 0.95 * np.maximum(near(P, (0.22, -0.40, 0.055), (0.19, 0.25, 0.18), True) > 0.35, 0)); q = mix(q, lin('#101426'), 0.9 * smooth(0.3, 0.6, near(P, (0, -0.51, -0.055), (0.08, 0.06, 0.055))))
    return mix(q, lin('#0a0c1c'), 0.95 * line(P, [tuple(p) for p in sm], 0.015, 0.5, False, 20))
M_CUB = material('cub', 0.42, sss=0.08, sss_col=(0.7, 0.4, 0.8), bump=0.25, bump_scale=26, spec=0.45); cubo = c.mesh('cub', cub, M_CUB)
for p in CE: eye(p, 0.172, '#ffae1e', M_EYE, M_EYE, (0.10, -1, 0.05), 0.56, 0.70, white='#f2e6c0')
M_HORN = material('horn', 0.42, bump=0.3, bump_scale=10, spec=0.5); hq = Sculpt((-0.8, -0.4, 0.15), (0.8, 0.4, 0.95), 0.011)
hz = np.linspace(0, 1, 26); HP = spline([(0.23, -0.05, 0.28), (0.34, -0.09, 0.47), (0.36, -0.13, 0.64), (0.27, -0.17, 0.78)], 26); hq.add(chain(HP, (0.115 * (1 - hz) ** 0.8 + 0.008) * (1 + 0.10 * np.sin(hz * 34))), 0, True)
hq.mesh('horns', lambda P, N, a, b_: worn(P, mix(flat(P, '#8a5a3a'), lin('#fff0cc'), smooth(0.32, 0.66, P[:, 2])), a * 1.3, b_, lin('#2a1410'), lin('#fff8e4'), 1.0), M_HORN)
tq = Sculpt((-0.3, -0.7, -0.35), (0.3, -0.2, 0.0), 0.007)
for sx in (1, -1): p = sm[5 + 2 * sx]; tq.add(chain([p + (0, 0.01, -0.02), p + (0, -0.025, 0.030), p + (0, -0.02, 0.085)], [0.026, 0.022, 0.004], 8), 0)
tq.mesh('fangs', BONE, M_BONE)
# a wisp on its crown, blue-black
wl = [lock([(x, -0.10 + 0.06 * j, 0.36), (x * 1.2, -0.18 + 0.05 * j, 0.50), (x * 1.6 + 0.05, -0.28 + 0.06 * j, 0.60 - 0.04 * j)], 0.045, 50, 0.01, 0.2, 1, m=12) for j in range(3) for x in (-0.07, 0, 0.07)]
strands('wisp', np.concatenate(wl), 0.0065 * q_, hair_material('wisp', '#180c30', '#4a2f96', '#c8a8ff', 0.15), 0.25)
# tail tip, a spade
small('spade', (0.57, -0.47, -1.50), 0.22, lambda q, k: (q.add(ell(k, (0.115, 0.05, 0.10)), 0), q.add(chain([k, k + (-0.02, -0.02, -0.18)], [0.07, 0.006]), 0.05)), pnt('#3a2478', '#140a2c', '#c8a8ff'), M_CUB, 0.010)
# her collar: leather, brass studs, a tag with a paw on it
COL = (0, 0.03, -0.425)
small('collar', COL, (0.5, 0.5, 0.2), lambda q, k: (q.add(minus(inter(cap(k - (0, 0, 1), k + (0, 0, 1), 0.375), half((0, 0, 1), k[2] + 0.075), half((0, 0, -1), -k[2] + 0.075)), cap(k - (0, 0, 1), k + (0, 0, 1), 0.29)), 0), [q.cut(torus(k + (0, 0, d), 0.378, 0.010), 0.008) for d in (0.050, -0.050)]), pnt('#b4481c', '#2a0c06', '#ffb070', 1.0), M_HIDE, 0.011)
for a in np.linspace(-1.35, 1.35, 8): small('stud', A(COL) + (0.38 * math.sin(a), -0.38 * math.cos(a), 0), 0.06, lambda q, k: q.add(ell(k, 0.034), 0), BRASS, M_BRASS, 0.008)
def tag(q, k):
    q.add(inter(cap(k + (0, -1, 0), k + (0, 1, 0), 0.155), half((0, 1, 0), k[1] + 0.022), half((0, -1, 0), -k[1] + 0.022)), 0); q.add(torus(k + (0, -0.02, 0), 0.142, 0.020, (math.pi / 2, 0, 0)), 0.01); q.add(torus(k + (0, 0, 0.175), 0.042, 0.014, (math.pi / 2, 0, 0)), 0.004)
    q.cut(ell(k + (0, -0.03, -0.035), (0.055, 0.03, 0.042)), 0.006)
    for x, z in ((-0.065, 0.025), (-0.024, 0.060), (0.024, 0.060), (0.065, 0.025)): q.cut(ell(k + (x, -0.03, z), (0.019, 0.03, 0.024)), 0.004)
small('tag', A(COL) + (0, -0.46, -0.215), (0.2, 0.06, 0.26), tag, BRASS, M_BRASS, 0.0065)
CM = Matrix.Translation((-1.25, -0.50, -0.50)) @ Euler((0.02, 0.10, 0.16)).to_matrix().to_4x4() @ Matrix.Scale(1.06, 4)
for o in [o for o in bpy.context.scene.objects if o not in C0]: o.matrix_world = CM @ o.matrix_world

stage((0.0, 0, -0.47), 5.6, key=2700, fill=420, rim=1800, rim2=1300, rim2_col='#ffb070', fill_col='#8fb0e8')
shoot('fenja')
