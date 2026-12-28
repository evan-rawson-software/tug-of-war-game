# "Clay Puppet": Magra Thousand-Tents as a stop-motion puppet in plasticine.
#
#   python3 clay_puppet.py                   build, light, render final.png (1024 x 1280, clear background)
#   python3 clay_puppet.py --only head --half --s 16     quick look at one part; --crop x0,y0,x1,y1 looks at a detail; --save f.blend / --load f.blend skip the build
#
# needs bust_core.py beside it and portrait_kit.py. For a second commander: keep clay(), roll(), doughnut(), plait(), fur drops, lights; rewrite the head
# sculpt, the colours and the outfit list.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bust_core import *
HERE = os.path.dirname(os.path.abspath(__file__))

ONLY = opt('--only', 'all')
PAL = dict(skin='#7fae3a', skin_dk='#4c8238', skin_lt='#b4cf5c', blush='#d9774a', lid='#5d9540', red='#d8321f', plum='#4a2a3c', choc='#6a3f36', mauve='#7d5560', grey='#bba898',
           mustard='#eda52a', blue='#2a9fc4', bone='#f4e6c4', toffee='#b06630', cream='#f0d2a0', caramel='#d08a45', cocoa='#70422f', fur0='#4b3230', fur1='#7d5746', fur2='#b98a62', fur3='#ecd0a2', brow='#6a4a58', berry='#a5414c', cherry='#9c1f2a', gum='#7a2030')

# ---------------------------------------------------------------- clay
def clay(name, rough=0.52, sss=0.12, prints=0.5, lumps=0.5, scuff=0.35, metal=0.0, coat=0.0, scale=1.0, sss_col=(1.0, 0.45, 0.25)):
    """Plasticine: soft light inside, a waxy sheen, slow lumps, thumbprints in patches, fine scuffs."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; L = nt.links.new
    a = N('ShaderNodeAttribute'); a.attribute_name = 'Col'; L(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = 0.42; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.25
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = sss_col; b.inputs['Subsurface Scale'].default_value = 0.09
    g = N('ShaderNodeNewGeometry'); P = g.outputs['Position']
    def math_(op, x, y=None, z=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((x, y, z)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    def tex(s, detail=2, dist=0.0):
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = detail; n.inputs['Distortion'].default_value = dist; L(P, n.inputs['Vector']); return n
    # thumbprints: rings round the middle of scattered cells, bent by noise, each cell on or off
    w = tex(3.2, 1); mx = N('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY_ADD'; L(w.outputs['Color'], mx.inputs[0]); mx.inputs[1].default_value = (0.32, 0.32, 0.32); L(P, mx.inputs[2])
    v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 2.3 * scale; L(mx.outputs[0], v.inputs['Vector'])
    rings = math_('SINE', math_('MULTIPLY', v.outputs['Distance'], 2 * math.pi / 0.040))
    sp = N('ShaderNodeSeparateColor'); L(v.outputs['Color'], sp.inputs[0])
    mr = N('ShaderNodeMapRange'); L(v.outputs['Distance'], mr.inputs[0]); mr.inputs[1].default_value = 0.5; mr.inputs[2].default_value = 0.2
    patch = tex(5, 2); pm = N('ShaderNodeMapRange'); L(patch.outputs[0], pm.inputs[0]); pm.inputs[1].default_value = 0.45; pm.inputs[2].default_value = 0.62
    on = math_('MULTIPLY', math_('MULTIPLY', math_('GREATER_THAN', sp.outputs[0], 0.45), mr.outputs[0]), pm.outputs[0])
    h = math_('MULTIPLY', math_('MULTIPLY', rings, on), 0.0017 * prints)
    nick = N('ShaderNodeMapRange'); L(tex(9, 1, 0.5).outputs[0], nick.inputs[0]); nick.inputs[1].default_value = 0.66; nick.inputs[2].default_value = 0.76; h = math_('ADD', h, math_('MULTIPLY', nick.outputs[0], -0.012 * scuff))
    h = math_('ADD', h, math_('MULTIPLY', tex(4.5, 1).outputs[0], 0.06 * lumps)); h = math_('ADD', h, math_('MULTIPLY', tex(13, 2).outputs[0], 0.012 * lumps))
    h = math_('ADD', h, math_('MULTIPLY', tex(60, 3, 0.6).outputs[0], 0.0035 * scuff))
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 1.0; L(h, bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    rg = N('ShaderNodeMapRange'); L(tex(9, 3).outputs[0], rg.inputs[0]); rg.inputs[1].default_value = 0.3; rg.inputs[2].default_value = 0.7; rg.inputs[3].default_value = rough - 0.09; rg.inputs[4].default_value = rough + 0.12; L(rg.outputs[0], b.inputs['Roughness'])
    return m

def tint(P, h, k=0.10, seed=0, scale=1.6):
    """One clay colour, not quite kneaded through."""
    c = flat(P, h); n = noise(P, scale, 3, seed, (1, 1, 2.2)); return c * (1 - k + 2 * k * smooth(0.3, 0.7, n))[:, None]
def plain(h, k=0.10): return lambda P, N, cav, wide: mix(tint(P, h, k), lin(h) * 0.55, 0.55 * np.clip(cav, 0, 1))

def roll(bag, path, r, col, n=26, m=40, seed=0, lump=0.05, squash=1.0, ends=(1.0, 1.0), col2=None):
    """A rolled sausage of clay: a little uneven along its length. col2: a second clay twisted through it."""
    P = spline(path, m) if len(path) != m else A(path); R = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, np.size(r)), np.atleast_1d(r))
    V, Q, u, a = solid(P, R, n, squash, endk=ends); Nn = normals(V, Q); d = (noise(V.astype(np.float32), 3.2, 2, seed) - 0.5) * 2; d2 = (noise(V.astype(np.float32), 8, 1, seed + 5) - 0.5) * 2
    V = V + Nn * (R.max() * (lump * 1.5 * d + lump * 0.6 * d2))[:, None]; c = tint(V.astype(np.float32), col, 0.12, seed)
    if col2: c = mix(c, tint(V.astype(np.float32), col2, 0.1, seed), smooth(0.45, 0.62, 0.5 + 0.5 * np.sin(a + u * 16) + 0.5 * d))
    bag.add(V, Q, c)

def doughnut(bag, c, t, R_, r, col, seed=0, n=44, k=20, sq=1.0):
    t = A(t, float) / np.linalg.norm(t); f = A((0.1, -1, 0.1)); f = f - t * (t @ f); f /= np.linalg.norm(f); s = np.cross(t, f)
    a, b = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(0, 2 * math.pi, k, endpoint=False), indexing='ij')
    rr = r * (1 + 0.10 * np.sin(a * 2 + seed) + 0.06 * np.sin(a * 5 + seed * 3)); q = R_ + rr * np.cos(b)
    V = (A(c) + (q * np.cos(a))[..., None] * s + (q * np.sin(a))[..., None] * f + (rr * sq * np.sin(b) + 0.03 * R_ * np.sin(a * 3 + seed))[..., None] * t).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n), np.arange(k), indexing='ij'); i, j = i.ravel(), j.ravel(); i2, j2 = (i + 1) % n, (j + 1) % k
    bag.add(V, np.stack([i * k + j, i2 * k + j, i2 * k + j2, i * k + j2], 1), tint(V.astype(np.float32), col, 0.1, seed))

def bead(bag, c, t, w, kind, seed=0):
    if kind == 'brass':
        for i, k in enumerate((-0.095, 0.0, 0.095)): doughnut(bag, A(c) + A(t) * k * w / 0.2, t, w * 0.92, 0.055 * w / 0.2, PAL['mustard'], seed + i)
    else: doughnut(bag, c, t, w * 0.86, 0.105 * w / 0.2, PAL[kind], seed)

HAIR = [PAL['plum'], PAL['choc'], PAL['grey']]
def plait(name, path, w, turns, beads, m=110, tail=0.34, taper=0.3, cols=None, fat=0.56, phase=0.0):
    L, P, T, W = plait_paths(path, w, turns, m, taper, 0.70, 0.45, phase); bag = Bag(); cols = cols or HAIR; d = Bag()
    for j in range(3): roll(bag, L[j], W * fat, cols[j], m=m, seed=j * 3 + len(name), lump=0.06)
    if tail:
        e, t = P[-1], T[-1]
        for j, x in enumerate((-0.6, 0.55, 0.0)):
            q = A((x * W[-1], -0.03 - 0.03 * (j == 2), 0)); roll(bag, [e + q * 0.6, e + t * tail * 0.5 + q * 1.25, e + t * tail * (0.86 + 0.14 * (j == 2)) + q * 0.9], [W[-1] * 0.45, W[-1] * 0.55, W[-1] * 0.1], cols[(j + 1) % 3], m=24, seed=j)
        bead(d, e, t, W[-1] * 1.12, 'brass', 3)
    for f, k in beads: i = int(f * (m - 1)); bead(d, P[i], T[i], W[i] * 1.16, k, int(f * 50))
    bag.mesh(name, M_HAIR)
    if d.V: d.mesh(name + '_beads', M_BEAD)
    return P, T, W

def build():
    global M_SKIN, M_HAIR, M_BEAD, M_BONE, M_FUR, M_CLOTH
    start(5)
    M_SKIN = clay('skin', 0.58, 0.14, 1.2, 0.7, 0.7, sss_col=(0.9, 0.7, 0.25)); M_HAIR = clay('hair', 0.56, 0.08, 1.5, 0.5, 0.6); M_BEAD = clay('bead', 0.46, 0.12, 1.2, 0.5, 0.6, coat=0.15)
    M_BONE = clay('bone', 0.42, 0.25, 0.5, 0.35, 0.35, coat=0.15); M_FUR = clay('fur', 0.62, 0.12, 1.0, 0.5, 0.7); M_CLOTH = clay('cloth', 0.64, 0.1, 1.2, 0.9, 1.0)
    M_WET = material('wet', 0.12, spec=0.6, coat=1.0); M_WET.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = 0.03
    n0 = objs()
    if ONLY in ('all', 'head'): head(M_WET); hair(); pose(HEAD_M, n0)
    n0 = objs()
    if ONLY in ('all', 'body'): body(); pose(BODY_M, n0); long_plaits()

# ---------------------------------------------------------------- head
EX, EY, EZ, ER = 0.335, -0.80, 1.2, 0.235
def mouth_y(x): return -1.05 + 0.80 * x * x
def mouth_z(x): return 0.36 + 0.62 * x * x + 0.06 * x

def head(M_WET):
    s = Sculpt((-2.1, -1.65, -1.7), (2.1, 1.5, 2.6), 0.0175)
    s.add(ell((0, 0.12, 1.55), (0.88, 0.98, 0.86)), 0)                                         # skull
    s.add(ell((0, -0.18, 0.52), (0.93, 0.80, 0.66)), 0.35)                                     # one big soft jaw
    s.add(ell((0, -0.62, 0.40), (0.72, 0.44, 0.44)), 0.25)                                     # muzzle
    s.add(ell((0, -0.80, -0.02), (0.40, 0.30, 0.25)), 0.16)                                    # chin
    s.add(cap((0, 0.25, 0.4), (0, 0.38, -1.3), 0.52, 0.66), 0.2)                               # neck
    s.add(cap((0.3, 0.45, -0.75), (1.9, 0.5, -1.6), 0.42, 0.5), 0.3, sym=True)
    s.add(ell((0.56, -0.70, 0.86), (0.27, 0.24, 0.22), (0, 0.3, 0.4)), 0.10, sym=True)         # apple cheeks, stuck on and smoothed in
    s.add(chain([(0.10, -0.86, 1.56), (0.36, -0.90, 1.62), (0.64, -0.62, 1.50)], [0.13, 0.14, 0.09], 8), 0.14, sym=True)    # brow shelf
    s.push((0.42, -0.9, 1.68), (0.26, 0.24, 0.12), 0.05)
    s.add(cap((0, -0.90, 1.50), (0, -1.10, 1.08), 0.095, 0.14), 0.09)                          # nose: bridge, a big soft bulb, two wings
    s.add(ell((0, -1.20, 0.90), (0.235, 0.22, 0.185)), 0.07)
    s.add(ell((0.225, -1.08, 0.855), (0.13, 0.15, 0.115)), 0.045, sym=True)
    s.cut(ell((0.125, -1.23, 0.74), (0.065, 0.09, 0.06), (0.5, 0, 0.3)), 0.05, sym=True)
    s.crease([(-0.55, -0.35, -0.30), (0, -0.62, -0.42), (0.55, -0.35, -0.30)], 0.05, 0.05); s.crease([(-0.5, -0.3, -0.56), (0, -0.5, -0.66), (0.5, -0.3, -0.56)], 0.045, 0.045); s.add(ell((0.70, -0.46, 0.30), (0.25, 0.30, 0.27)), 0.12, sym=True)      # a soft second chin, jowls
    for sx in (1, -1): s.cut(ell((EX * sx, EY, EZ), ER + 0.012), 0.03)                         # beds for the eyeballs
    # grin
    x = np.linspace(-0.64, 0.64, 15); z = mouth_z(x); y = mouth_y(x); o = 0.165 * (1 - (x / 0.66) ** 2) ** 0.55 + 0.012
    s.push((0.66, -0.66, 0.66), (0.12, 0.16, 0.14), -0.05, sym=True)
    s.add(chain(np.stack([x, y + 0.005, z + o + 0.03], 1), [0.05] * 2 + [0.062] * 11 + [0.05] * 2), 0.05); s.add(chain(np.stack([x, y - 0.01, z - o - 0.035], 1), [0.05] * 2 + [0.078] * 11 + [0.05] * 2), 0.05)
    for dy in (-0.14, 0.0, 0.13, 0.26, 0.38): s.cut(chain(np.stack([x * (1 - 0.2 * max(dy, 0)), y + dy, z], 1), o), 0.025)
    s0 = Sculpt(s.lo, s.lo + (s.n - 1) * s.h, s.h / (1.7 if pk.QUICK else 1)); s0.D = s.D.copy()      # the face before its wrinkles: what the paint strips lie on
    def wire(pts, r, sym=False, n=16):      # a line pressed in with a wire tool: round bottom, soft lips
        P = s0.snap(spline(pts, n)); t = np.linspace(0, 1, n); s.cut(chain(P, r * np.minimum(1, 0.35 + 2.6 * np.minimum(t, 1 - t))), 0.010, sym)
    s.crease([(0.30, -1.06, 0.86), (0.55, -0.93, 0.70), (0.76, -0.68, 0.72), (0.80, -0.55, 0.85)], 0.034, 0.075, sym=True)      # smile folds, pressed with a round tool
    wire([(0.80, -0.62, 0.60), (0.86, -0.50, 0.44), (0.82, -0.52, 0.28)], 0.026, True)
    s.crease([(-0.26, -1.05, 0.11), (0, -1.10, 0.135), (0.26, -1.05, 0.11)], 0.035, 0.035)
    for zz, w, d in ((1.80, 0.50, 0.031), (1.91, 0.46, 0.033), (2.015, 0.36, 0.028)): wire([(-w, -0.62, zz - 0.02), (-w * 0.4, -0.80, zz + 0.025), (0, -0.84, zz), (w * 0.5, -0.78, zz + 0.05), (w * 1.05, -0.58, zz + 0.03)], d)
    s.crease([(0.075, -1.0, 1.42), (0.09, -0.95, 1.58)], 0.022, 0.035, sym=True, n=5)
    for z0, z1 in ((1.20, 1.31), (1.12, 1.15), (1.04, 1.00)): wire([(0.635, -0.56, z0), (0.72, -0.40, (z0 + z1) / 2 + 0.01), (0.80, -0.20, z1)], 0.026, True)   # crow's feet
    s.crease([(-0.13, -1.08, 1.13), (0, -1.16, 1.10), (0.13, -1.08, 1.13)], 0.012, 0.012, n=6); s.crease([(0.82, -0.40, 1.0), (0.90, -0.25, 0.72), (0.86, -0.22, 0.42)], 0.016, 0.022, sym=True)
    for xx in (-0.40, -0.24, -0.08, 0.08, 0.24, 0.40): s.crease([(xx, mouth_y(xx) - 0.06, mouth_z(xx) + 0.235), (xx * 1.05, mouth_y(xx) - 0.04, mouth_z(xx) + 0.33)], 0.014, 0.018, n=4)
    wire([(0.15, -1.02, 0.945), (0.33, -1.04, 0.885), (0.52, -0.92, 0.94)], 0.020, True)
    for sx in (1, -1):                                                                          # ears: a leaf of clay with a thumb pushed along it
        m = lambda p: (p[0] * sx, p[1], p[2])
        s.add(chain([m((0.80, 0.12, 1.16)), m((1.16, 0.2, 1.30)), m((1.48, 0.32, 1.43)), m((1.70, 0.42, 1.52))], [0.17, 0.20, 0.125, 0.045], 14), 0.07)
        s.cut(chain([m((0.94, -0.06, 1.21)), m((1.2, 0.0, 1.32)), m((1.48, 0.16, 1.44))], [0.085, 0.115, 0.05], 8), 0.06)
    rnd = np.random.RandomState(3)
    for _ in range(26):                                                                         # flat dabs where thumbs smoothed it
        p = A((rnd.uniform(-0.95, 0.95), -0.9, rnd.uniform(-0.2, 2.0))); p = s.snap(p[None], steps=20)[0]
        if np.linalg.norm(p - A((0, -1.1, 1.0))) > 0.45 and min(np.linalg.norm(p - A((q, EY, EZ))) for q in (EX, -EX)) > 0.36: s.push(p, 0.13, -0.018)
    s.rough(0.012, 2.6, 2)

    def skin(P, N, cav, wide):
        c = tint(P, PAL['skin'], 0.10, 2, 1.2); c = mix(c, lin(PAL['skin_lt']), 0.35 * smooth(0.52, 0.72, noise(P, 1.1, 3, 4, (1, 1, 2))))
        c = mix(c, lin(PAL['blush']), 0.50 * near(P, (0.60, -0.84, 0.86), (0.30, 0.5, 0.26), True)); c = mix(c, lin(PAL['blush']), 0.45 * near(P, (0, -1.36, 0.93), (0.30, 0.34, 0.24)))
        c = mix(c, lin(PAL['blush']), 0.45 * smooth(1.1, 1.7, np.abs(P[:, 0])) * (P[:, 2] > 0.8))
        c = mix(c, lin(PAL['skin_dk']), 0.4 * smooth(0.0, -0.5, P[:, 2]))
        lx = np.linspace(-0.6, 0.6, 13); lo = 0.165 * (1 - (lx / 0.66) ** 2) ** 0.55
        lip = np.maximum(line(P, np.stack([lx, mouth_y(lx) - 0.02, mouth_z(lx) + lo + 0.03], 1), 0.055, 0.35), line(P, np.stack([lx, mouth_y(lx) - 0.04, mouth_z(lx) - lo - 0.035], 1), 0.075, 0.35)); c = mix(c, lin(PAL['berry']), 0.80 * lip)
        ins = (P[:, 1] > mouth_y(P[:, 0]) + 0.055) & (np.abs(P[:, 0]) < 0.64) & (P[:, 1] < 0.1) & (np.abs(P[:, 2] - mouth_z(P[:, 0])) < 0.2) & (N[:, 1] > -0.5)
        c = mix(c, lin('#3d1018'), ins * 0.97); return mix(c, lin(PAL['skin_dk']) * 0.55, 0.65 * np.clip(cav, 0, 1) * (1 - ins))
    s.mesh('head', skin, M_SKIN)
    # war paint: thin strips of red clay pressed on
    pr = lambda P, N, a, b: tint(P, PAL['red'], 0.08)
    strip(s0, [(0.0, -0.98, 1.60), (0.01, -0.85, 1.80), (-0.01, -0.70, 2.12)], (0.050, 0.075, 0.085), 0.040, 'paint_brow', pr, M_BEAD, wob=0.012, seed=1)
    for sx in (1, -1):
        strip(s0, [(0.46 * sx, -0.94, 0.86), (0.66 * sx, -0.80, 0.83), (0.86 * sx, -0.5, 0.78)], (0.04, 0.062, 0.05), 0.034, f'paint_a{sx}', pr, M_BEAD, wob=0.012, seed=2)
        strip(s0, [(0.60 * sx, -0.86, 0.665), (0.74 * sx, -0.7, 0.655), (0.88 * sx, -0.5, 0.60)], (0.04, 0.058, 0.045), 0.034, f'paint_b{sx}', pr, M_BEAD, wob=0.012, seed=3)
    for k, xx in enumerate((-0.155, 0, 0.155)): strip(s0, [(xx, -1.13, 0.06), (xx * 0.97, -1.09, -0.06), (xx * 0.93, -1.0, -0.20)], (0.036, 0.048, 0.034), 0.034, f'paint_c{k}', pr, M_BEAD, wob=0.01, seed=4 + k)
    # eyes: glossy balls, clay lids
    LOOK = to_view()
    for sx in (1, -1):
        e = eye((sx * EX, EY, EZ), ER, '#f09a12', M_WET, M_WET, LOOK + A((0.0, 0, 0)), 0.46, 0.66, white='#fbf4e2')
        q = Sculpt(A((sx * EX, EY, EZ)) - 0.36, A((sx * EX, EY, EZ)) + 0.36, 0.0095); c = A((sx * EX, EY, EZ))
        X, Y, Z = np.meshgrid(*q.ax, indexing='ij', sparse=True); R = np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2)
        def lid(R0, t, n, h, name, col, k=0.045):
            n = A(n, float); n /= np.linalg.norm(n); a = np.abs(R - R0) - t; b = h - ((X - c[0]) * n[0] + (Y - c[1]) * n[1] + (Z - c[2]) * n[2]); g = np.maximum(k - np.abs(a - b), 0) / k
            q.D = np.broadcast_to(np.maximum(a, b) + g * g * k / 4, q.D.shape).astype(np.float32); q.rough(0.006, 5, 2, 3 + sx); q.mesh(name, plain(col), M_SKIN, clean=False)
        lid(ER + 0.028, 0.036, (0.20 * sx, 0.30, 1), 0.075 + 0.02 * sx, f'lid_up{sx}', PAL['lid']); lid(ER + 0.026, 0.036, (-0.05 * sx, 0.25, -1), 0.130, f'lid_dn{sx}', PAL['lid'])
        n = A((0.20 * sx, 0.30, 1.0)); n /= np.linalg.norm(n); f = A((0, -1, 0.0)); f -= n * (f @ n); f /= np.linalg.norm(f); si = np.cross(n, f) * sx; hh = 0.072 + 0.02 * sx; ra = math.sqrt((ER + 0.045) ** 2 - hh ** 2)      # a dark roll along the lash line, flicked up at the end
        if (si[0] * sx) < 0: si = -si
        an = np.linspace(-1.15, 1.10, 14); pts = c + n * hh + ra * (np.cos(an)[:, None] * f + np.sin(an)[:, None] * si); pts = np.vstack([pts, pts[-1] + si * 0.07 + n * 0.055 - f * 0.02, pts[-1] + si * 0.12 + n * 0.12 - f * 0.05])
        bag = Bag(); roll(bag, pts, [0.012, 0.022, 0.028, 0.030, 0.026, 0.010], PAL['plum'], m=50, n=16, seed=sx + 3, lump=0.05); bag.mesh(f'lash{sx}', M_HAIR)
    # brows: two pressed rolls each
    bag = Bag()
    roll(bag, [(-0.13, -1.03, 1.52), (-0.30, -1.08, 1.635), (-0.54, -0.92, 1.66), (-0.78, -0.64, 1.50)], [0.040, 0.075, 0.066, 0.020], PAL['brow'], m=44, seed=2, lump=0.09, squash=0.8)
    roll(bag, [(0.14, -1.01, 1.60), (0.32, -1.05, 1.765), (0.56, -0.88, 1.79), (0.78, -0.60, 1.60)], [0.040, 0.075, 0.066, 0.020], PAL['brow'], m=44, seed=7, lump=0.09, squash=0.8)
    bag.mesh('brows', M_HAIR)
    # teeth: pillows of white clay; tusks big and blunt
    t = Sculpt((-0.95, -1.6, -0.1), (0.95, -0.3, 1.2), 0.0125); r2 = np.random.RandomState(4)
    for xx, w in ((-0.47, 0.062), (-0.315, 0.074), (-0.13, 0.086), (0.085, 0.086), (0.275, 0.076), (0.435, 0.064)):
        oo = 0.165 * (1 - (xx / 0.66) ** 2) ** 0.55; t.add(box((xx, mouth_y(xx) + 0.095, mouth_z(xx) + oo * 0.60 + 0.02), (w, 0.055, 0.088), (0.08, r2.uniform(-0.08, 0.08), 1.3 * xx), 0.045), 0.0)
    for xx, w in ((-0.27, 0.07), (-0.10, 0.072), (0.075, 0.074), (0.25, 0.07)):
        oo = 0.165 * (1 - (xx / 0.66) ** 2) ** 0.55; t.add(box((xx, mouth_y(xx) + 0.10, mouth_z(xx) - oo * 0.78 - 0.015), (w, 0.055, 0.07), (-0.08, r2.uniform(-0.1, 0.1), 1.3 * xx), 0.045), 0.0)
    for sx in (1, -1): t.add(chain([(0.46 * sx, -0.92, 0.36), (0.50 * sx, -1.10, 0.50), (0.535 * sx, -1.16, 0.68), (0.545 * sx, -1.11, 0.86 - 0.02 * sx)], [0.115, 0.118, 0.095, 0.046], 16), 0.0)
    t.rough(0.01, 4, 2)
    t.mesh('teeth', lambda P, N, a, b: mix(mix(tint(P, PAL['bone'], 0.06), lin('#d9b878'), 0.6 * smooth(0.55, 0.34, P[:, 2]) * (np.abs(P[:, 0]) > 0.38)), lin('#8a5a35'), 0.5 * np.clip(a, 0, 1)), M_BONE)
    g = Sculpt((0.2, -1.6, 0.5), (0.95, -0.8, 1.2), 0.012); g.add(chain([(0.537, -1.16, 0.70), (0.547, -1.105, 0.85)], [0.112, 0.066], 0), 0)
    g.mesh('cap', plain(PAL['mustard']), M_BEAD); bag = Bag(); doughnut(bag, (0.535, -1.16, 0.69), (0.03, 0.2, 1), 0.098, 0.034, PAL['mustard'], 2); bag.mesh('cap_ring', M_BEAD)
    # earrings
    bag = Bag()
    for sx in (1, -1): doughnut(bag, (1.32 * sx, 0.12, 1.0), (0.35 * sx, 1, 0.1), 0.165, 0.048, PAL['mustard'], 4)
    bag.mesh('earrings', M_BEAD)

# ---------------------------------------------------------------- hair on the head
def hair():
    cr = Sculpt((-1.2, -1.1, 0.7), (1.2, 1.4, 2.9), 0.02); cr.add(ell((0, 0.22, 1.66), (0.93, 1.0, 0.88)), 0); X, Y, Z = np.meshgrid(*cr.ax, indexing='ij', sparse=True)
    cr.D = np.maximum(cr.D, -(Y * 0.75 + np.abs(X) * 0.5 + 0.20)); cr.mesh('scalp', plain(PAL['plum']), M_HAIR)
    bag = Bag(); cols = [0, 1, 0, 0, 1, 0, 2, 0, 1, 0, 0, 1, 0, 2, 0, 1, 0, 0, 1, 0, 0, 1, 0]; n = 23
    H = spline([(-0.93, 0.02, 1.22), (-0.86, -0.26, 1.50), (-0.72, -0.52, 1.80), (-0.42, -0.73, 2.06), (0, -0.82, 2.17), (0.42, -0.73, 2.06), (0.72, -0.52, 1.80), (0.86, -0.26, 1.50), (0.93, 0.02, 1.22)], n)
    for i in range(n):   # combed back from the hairline in thick rolls, up under the crown plait
        a = -1.60 + 3.2 * i / (n - 1); C = A((0.96 * math.sin(a), 0.16 - 0.12 * math.cos(a), 1.62 + 0.92 * math.cos(a))); M_ = (H[i] + C) / 2; o = M_ - A((0, 0.22, 1.5)); M_ = M_ + o / np.linalg.norm(o) * 0.08
        roll(bag, [H[i], M_, C, C + A((-0.2 * math.sin(a), 0.4, -0.1))], [0.045, 0.082, 0.088, 0.07], HAIR[cols[i]], m=34, seed=i, lump=0.07)
    bag.mesh('swept', M_HAIR)
    cp = [(1.0 * math.sin(a), 0.06 - 0.22 * math.cos(a), 1.60 + 0.97 * math.cos(a)) for a in np.linspace(-1.66, 1.66, 13)]
    P, T, W = plait('crown', cp, 0.25, 3.0, ((0.13, 'brass'), (0.33, 'blue'), (0.69, 'red'), (0.88, 'brass')), m=190, tail=0, taper=0.0, fat=0.60, phase=0.4)
    # her tent over the brow: two leaning slabs and a door, pressed out of yellow clay
    q = Sculpt((-0.36, -0.62, 2.35), (0.36, 0.0, 2.95), 0.0125); c = (0, -0.40, 2.62)
    X, Y, Z = np.meshgrid(q.ax[0], q.ax[1] - c[1], q.ax[2] - c[2], indexing='ij', sparse=True)
    tri = np.maximum(np.abs(X) * 0.88 + Z * 0.47 - 0.098, -Z - 0.17); k = 0.05; b = np.abs(Y) - 0.055; g = np.maximum(k - np.abs(tri - b), 0) / k; q.D = np.broadcast_to(np.maximum(tri, b) + g * g * k / 4 - 0.018, q.D.shape).astype(np.float32).copy()
    q.cut(chain([(0, -0.62, 2.47), (0, -0.30, 2.47)], 0.062), 0.03); q.cut(chain([(0, -0.62, 2.53), (0, -0.30, 2.53)], 0.035), 0.03)
    for sx in (1, -1): q.add(cap((0.05 * sx, -0.40, 2.80), (-0.055 * sx, -0.40, 2.915), 0.026), 0.015)
    q.rough(0.01, 5, 2); q.mesh('tent', plain(PAL['mustard']), M_BEAD)

# ---------------------------------------------------------------- body
def body():
    b = Sculpt((-3.0, -1.6, -4.4), (3.0, 1.9, -0.5), 0.034)
    b.add(ell((0, 0.35, -3.0), (1.95, 1.15, 1.9)), 0); b.add(ell((1.95, 0.4, -2.5), (0.85, 0.85, 1.2)), 0.4, True); b.add(ell((0.6, -0.45, -2.9), (0.75, 0.62, 0.7)), 0.35, True)
    base = b.D.copy(); b.rough(0.02, 2, 2); b.mesh('tunic', plain(PAL['cherry'], 0.14), M_CLOTH); GX, GY, GZ = np.meshgrid(*b.ax, indexing='ij', sparse=True)
    surf = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, b.h); surf.D = base
    def slab(name, off, t, region, col, seed):   # a rolled-out sheet with a soft thick edge
        P = np.stack(np.broadcast_arrays(GX, GY, GZ), -1).reshape(-1, 3); q = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, b.h); d = np.abs(base - off) - t; r = region(GX, GY, GZ) + (0.10 * (noise(P, 1.6, 2, seed) - 0.5)).reshape(base.shape)
        k = 0.12; g = np.maximum(k - np.abs(d - r), 0) / k; q.D = (np.maximum(d, r) + g * g * k / 4).astype(np.float32); q.rough(0.03, 1.8, 2, seed)
        if name != 'hide1': q.mesh(name, plain(col, 0.16), M_CLOTH)
        return q
    r1 = lambda x, y, z: np.maximum(-(x * 0.75 + (z + 2.2) * 0.65), z + 1.55); r2 = lambda x, y, z: np.maximum(x * 0.8 - (z + 2.35) * 0.6, z + 1.5)
    h1 = slab('hide1', 0.09, 0.07, r2, PAL['toffee'], 2); h2 = slab('hide2', 0.25, 0.075, r1, PAL['cocoa'], 6)
    e1, i1 = A((0.6, 0, 0.8)), A((-0.8, 0, 0.6))      # a row of clay dots along the other hide's edge, pats of dark clay for its spots
    h1p = [h1.snap(A([A((0.0, -1.38, -2.35)) + e1 * (k * 0.155) + i1 * 0.17]), 0.0, 40)[0] for k in range(-9, 6)]
    dot = Bag()
    for k, p in enumerate(h1p): n = A((0, -1, 0.1)); doughnut(dot, p + n * 0.012, n, 0.014, 0.040, PAL['cream'], k, 24, 14)
    dot.mesh('dots', M_BONE)
    h1.mesh('hide1', plain(PAL['toffee'], 0.16), M_CLOTH)
    for k, (x, z, w) in enumerate(((-1.55, -3.15, 0.17), (-1.02, -2.92, 0.13), (-0.95, -3.55, 0.20), (-1.95, -3.62, 0.15), (-1.32, -3.66, 0.09), (-0.62, -2.55, 0.09))): strip(h1, [(x, -1.6, z), (x + 0.05 + 0.1 * (k % 2), -1.6, z + 0.07)], (w, w * 0.8), 0.028, f'spot{k}', plain(PAL['cocoa']), M_CLOTH, n=6, h=0.02, wob=0.05, seed=k)
    # cream tents pressed along the wrapped hide, and stitches of rolled bone clay
    bag = Bag()
    for k in range(7):
        c = A((-0.10, -1.6, -2.085)) + A((0.655, 0, -0.756)) * 0.31 * k; u = A((0.756, 0, 0.655)); a_, b_ = h2.snap(A([c + u * 0.13]), 0.02, 40)[0], surf.snap(A([c - u * 0.13]), 0.17, 40)[0]
        roll(bag, [a_, (a_ + b_) / 2 + A((0, -0.06, 0)), b_], [0.034, 0.042, 0.034], PAL['bone'], m=14, n=16, seed=k)
    bag.mesh('stitch', M_BONE)
    ed, up = A((0.655, 0, -0.756)), A((0.756, 0, 0.655))
    for k in range(5):      # cream tents pressed on in a row
        c = h2.snap(A([A((-0.02, -1.6, -2.2)) + ed * (0.10 + 0.40 * k) + up * 0.40]), 0.0, 40)[0]; q = Sculpt(c - 0.32, c + 0.32, 0.015); X = np.stack(np.meshgrid(*q.ax, indexing='ij'), -1).reshape(-1, 3); a_, b_ = (X - c) @ ed, (X - c) @ up
        d0 = np.abs(ndimage.map_coordinates(h2.D, ((X - h2.lo) / h2.h).T, order=1, mode='nearest')) - 0.032; tri = np.maximum(np.abs(a_) * 0.87 + b_ * 0.5 - 0.09, -b_ - 0.13); door = 0.016 - np.maximum(np.abs(a_) * 1.0 + b_ * 0.35, 0) ; tri = np.maximum(tri, np.where(b_ < -0.03, door, -1)); K = 0.04; g = np.maximum(K - np.abs(tri - d0), 0) / K
        q.D = (np.maximum(tri, d0) + g * g * K / 4 - 0.008).reshape(q.D.shape).astype(np.float32); q.mesh(f'mark{k}', plain(PAL['cream']), M_BONE, clean=False)
    # mantle and its fur of pressed drops
    m = Sculpt((-3.1, -1.7, -3.4), (3.1, 2.0, 0.3), 0.045)
    m.add(chain([(0.95, -0.95, -2.0), (0.94, -0.58, -1.22), (0.86, 0.25, -0.70), (0, 0.85, -0.45)], [0.28, 0.36, 0.42, 0.42], 14), 0.2, True)
    m.add(ell((1.75, 0.35, -1.75), (0.95, 0.95, 0.72), (0, 0.5, 0)), 0.3, True); m.add(ell((2.2, 0.35, -2.4), (0.66, 0.85, 1.05), (0, 0.1, 0)), 0.3, True)
    mo = m.mesh('mantle', plain(PAL['fur0']), M_FUR); drops(mo, surf)
    # necklace and disc
    a = np.linspace(-1.15, 1.15, 25); c1 = np.stack([0.95 * np.sin(a), -0.62 - 0.55 * np.cos(a), -0.95 - 0.65 * np.cos(a) ** 1.3], 1); c1 = A([surf.snap(p[None], 0.34, 30)[0] if p[2] < -1.35 else p for p in c1])
    bag = Bag(); roll(bag, c1, 0.05, PAL['choc'], m=25, seed=3); bag.mesh('cord', M_HAIR); bag = Bag(); d = Bag()
    for i in (6, 9, 15, 18):
        p = c1[i]; roll(bag, [p + A((0, -0.05, 0.03)), p + A((0.02, -0.13, -0.17)), p + A((0.05, -0.07, -0.38))], [0.075, 0.088, 0.016], PAL['bone'], m=18, n=20, seed=i, lump=0.07); doughnut(d, p + A((0, -0.06, 0.02)), (0.05, 0.25, 1), 0.075, 0.036, PAL['mustard' if i % 2 else 'red'], i)
    bag.mesh('fangs', M_BONE)
    c = c1[12] + A((0, -0.17, -0.32)); q = Sculpt(c - 0.5, c + 0.5, 0.014); X, Y, Z = np.meshgrid(q.ax[0] - c[0], q.ax[1] - c[1], q.ax[2] - c[2], indexing='ij', sparse=True)
    r = np.sqrt(X * X + Z * Z) - 0.32; y = np.abs(Y) - 0.04; k = 0.05; g = np.maximum(k - np.abs(r - y), 0) / k; q.D = np.broadcast_to(np.maximum(r, y) + g * g * k / 4 - 0.02, q.D.shape).astype(np.float32).copy(); q.rough(0.012, 4, 2); q.mesh('disc', plain(PAL['mustard']), M_BEAD)
    doughnut(d, c + A((0, -0.045, 0)), (0, 1, 0), 0.315, 0.05, PAL['mustard'], 7, 70); d.mesh('rings', M_BEAD); bag = Bag()
    for i, (p, e) in enumerate((((-0.17, -0.14), (0.05, 0.20)), ((0.17, -0.14), (-0.05, 0.20)), ((-0.20, -0.135), (0.20, -0.135)), ((0, -0.12), (0, 0.01)))): roll(bag, [c + A((p[0], -0.085, p[1])), c + A(((p[0] + e[0]) / 2, -0.09, (p[1] + e[1]) / 2)), c + A((e[0], -0.085, e[1]))], 0.034, PAL['toffee'], m=14, n=16, seed=i)
    bag.mesh('sign', M_BEAD)

def drops(mo, surf):
    """Fur: hand-pressed teardrops in overlapping rows, each with the dent of a fingertip."""
    def size(P): return np.where(np.abs(P[:, 0]) < 1.25, 0.86, 1.0)
    P, N = scatter(mo, lambda P: 0.185 * size(P), lambda P, N: (P[:, 1] < 0.75) * (N[:, 1] < 0.45)); bag = Bag(); rnd = np.random.RandomState(8)
    ok = ndimage.map_coordinates(surf.D, ((P - surf.lo) / surf.h).T, order=1, mode='nearest') > np.where(P[:, 2] < -2.05, np.where(P[:, 0] > 0, 0.36, 0.20), -9); P, N = P[ok], N[ok]; sz = size(P)      # none under the hides
    nu, na = 18, 20; u = np.linspace(0, 1, nu); an = np.linspace(0, 2 * math.pi, na, endpoint=False); U, AN = np.meshgrid(u, an, indexing='ij')
    prof = np.sin(np.pi * np.clip(U, 0, 1) ** 0.70) ** 0.80 * (1 - 0.30 * U); prof[0] = 0.02; prof[-1] = 0.02
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(na), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % na; Q = np.stack([i * na + j, i * na + j2, (i + 1) * na + j2, (i + 1) * na + j], 1)
    cl = [lin(PAL[k]) for k in ('fur0', 'fur1', 'fur2', 'fur3')]
    for p, n, z in zip(P, N, sz):
        ax = abs(p[0]); sgn = 1 if p[0] > 0 else -1; near_neck = smooth(1.35, 1.0, ax)
        d = A((sgn * (0.30 + 0.25 * ax), -0.35, -0.85)) * (1 - near_neck) + A((sgn * 0.45, -0.45, -0.75)) * near_neck + rnd.normal(0, 0.10, 3); d -= n * (d @ n); d /= np.linalg.norm(d); sd = np.cross(d, n)
        L = z * rnd.uniform(0.50, 0.62); w = z * rnd.uniform(0.125, 0.150); t = 0.075; lift = rnd.uniform(0.24, 0.32); tw = rnd.uniform(-0.12, 0.12)
        x = np.cos(AN) * prof * w; h = np.sin(AN); y = h * prof ** 0.6 * t * (1 - 0.35 * U); y = y - (h > 0) * 0.050 * np.exp(-((U - 0.50) / 0.24) ** 2 - (np.cos(AN) / 0.62) ** 2)     # the fingertip's dent
        y = y + tw * x + lift * L * U ** 1.4 + 0.01; al = L * (U - 0.22) * (1 - 0.12 * U)
        V = (p + al[..., None] * d + x[..., None] * sd + y[..., None] * n).reshape(-1, 3)
        k = rnd.uniform(0, 1) * 0.45 + near_neck * 0.42 + 0.10; k = np.clip(k, 0, 0.999) * 3; q = int(k); c = cl[q] * (1 - (k - q)) + cl[min(q + 1, 3)] * (k - q)
        c = c * rnd.uniform(0.86, 1.1); C = np.tile(c, (len(V), 1)); bag.add(V, Q, mix(C, lin(PAL['fur3']), 0.30 * smooth(0.55, 1.0, U.ravel())))
    print('drops', len(P)); bag.mesh('fur', M_FUR)

def long_plaits():
    plait('pl', [(1.02, 0.1, 0.45), (1.24, -0.45, -0.05), (1.32, -1.2, -0.85), (1.22, -1.78, -1.7), (1.10, -1.95, -2.55)], 0.225, 2.6, ((0.32, 'blue'), (0.55, 'brass'), (0.76, 'bone')), m=130)
    plait('pr', [(-0.80, -0.3, 0.42), (-1.02, -0.7, -0.1), (-1.16, -1.25, -0.85), (-1.07, -1.75, -1.6), (-0.92, -1.92, -2.40)], 0.225, 2.6, ((0.29, 'brass'), (0.52, 'red'), (0.76, 'blue')), m=130)
    plait('pl2', [(1.02, 0.3, 0.5), (1.5, 0.0, -0.15), (1.80, -0.75, -0.95), (1.80, -1.35, -1.80)], 0.14, 2.6, ((0.45, 'bone'), (0.72, 'red')), m=100, tail=0.28)
    plait('pr2', [(-0.85, 0.0, 0.45), (-1.32, -0.15, -0.2), (-1.68, -0.8, -0.95), (-1.72, -1.35, -1.75)], 0.14, 2.6, ((0.42, 'blue'), (0.72, 'red')), m=100, tail=0.28)

# ---------------------------------------------------------------- set
def lights():
    c = Vector((0.03, 0, -0.47))
    light('key', c + Vector((-6.0, -8.0, 7.5)), c + Vector((0, 0, 1.0)), 5.5, 2100, '#ffe2bd')
    light('fill', c + Vector((8, -8, -1.0)), c, 8, 430, '#c9a5e8')
    bpy.data.objects['fill'].visible_glossy = False
    light('rim', c + Vector((6.0, 5.5, 4.0)), c + Vector((0, 0, 0.8)), 3.0, 2300, '#4fd6e0')
    light('rim2', c + Vector((-7.0, 6.0, 3.0)), c + Vector((0, 0, 0.8)), 3.0, 900, '#ff9a5c')
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.42, 0.33, 0.36, 1); bg.inputs[1].default_value = 0.45

if '--load' in ARG: bpy.ops.wm.open_mainfile(filepath=opt('--load'))
else:
    build(); camera(focus=23.0, fstop=0.35); 
if '--relight' in ARG or '--load' not in ARG:
    for o in list(bpy.context.scene.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o)
    lights()
if '--save' in ARG: bpy.ops.wm.save_as_mainfile(filepath=opt('--save'))
if '--marks' in ARG:
    for n, p in dict(eyeR=(0.33, -0.8, 1.2), eyeL=(-0.33, -0.8, 1.2), nose=(0, -1.4, 0.92), mouth=(0, -1.1, 0.36), tuskL=(-0.53, -1.16, 0.62), tuskR=(0.53, -1.16, 0.62), chin=(0, -1.05, -0.2), earL=(-1.72, 0.42, 1.52), earR=(1.72, 0.42, 1.52), tent=(0, -0.4, 2.62)).items(): print(n, px(p, HEAD_M))
render(os.path.join(HERE, 'final.png'), samples=160)
