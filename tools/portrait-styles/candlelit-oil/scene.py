"""Candlelit Oil, step 1: Magra sculpted with natural proportions (heavy lids, bagged eyes, soft nose, combed-back hair, soft fur) and lit by one candle at the upper right. Writes work/R.npz.
python3 scene.py [scale] [samples]      Uses portrait_kit.py of the game's commander scripts (KIT below). Based on the game's magra.py; the head, skin and hair are new."""
# Magra Thousand-Tents: an orc war-mother. Older, proud, a crown braid and long plaits hung with a token from every clan that owes her, layered hides
# under a great pelt, a gold-capped tusk, and a big warm grin that means trouble.
import sys, os
KIT = os.environ.get('KIT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'blender', 'v2', 'commanders')); sys.path.insert(0, KIT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(5)
SKIN, SKIN_D, SKIN_L, RED = lin('#74873f'), lin('#39461f'), lin('#a9b465'), lin('#a45a3c')

# ---------------------------------------------------------------- head
def mouth_y(x): return -1.03 + 0.95 * x * x

s = Sculpt((-2.0, -1.55, -1.5), (2.0, 1.5, 2.7), 0.0165)
s.add(ell((0, 0.16, 1.62), (0.86, 1.0, 0.84)), 0)
s.add(ell((0, -0.26, 1.0), (0.72, 0.62, 0.8)), 0.3)
s.add(chain([(0.68, 0.05, 0.85), (0.66, -0.25, 0.42), (0.42, -0.68, 0.12), (0, -0.84, 0.05)], [0.2, 0.24, 0.23, 0.24], 10), 0.25, sym=True)
s.add(ell((0, -0.92, 0.07), (0.27, 0.19, 0.18)), 0.18)                                # chin
s.add(ell((0.46, -0.72, 0.93), (0.25, 0.19, 0.17), (0, 0.35, 0.5)), 0.18, sym=True)   # cheeks, lifted by the grin
s.add(chain([(0.09, -0.9, 1.43), (0.34, -0.9, 1.535), (0.66, -0.62, 1.44)], [0.07, 0.085, 0.06], 8), 0.2, sym=True)   # brow ridge, low at its inner end
s.add(ell((0, -0.62, 0.52), (0.55, 0.42, 0.32)), 0.2)                                 # muzzle
# neck and the slope of the shoulders
s.add(cap((0, 0.3, 0.5), (0, 0.42, -1.2), 0.55, 0.74), 0.25)
s.add(cap((0.55, 0.15, 0.55), (0.14, -0.35, -1.0), 0.12, 0.11), 0.2, sym=True)
s.add(cap((0.3, 0.45, -0.6), (1.9, 0.5, -1.5), 0.45, 0.5), 0.3, sym=True)
# nose: broad and soft, with wide wings
s.add(chain([(0, -0.9, 1.4), (0, -1.05, 1.17), (0, -1.18, 0.96)], [0.08, 0.085, 0.115], 8), 0.15)
s.add(ell((0, -1.19, 0.93), (0.135, 0.135, 0.105)), 0.1)
s.add(ell((0.15, -1.07, 0.9), (0.085, 0.13, 0.085), (0.35, 0, 0)), 0.1, sym=True); s.crease([(0.2, -1.1, 1.0), (0.262, -1.0, 0.92), (0.24, -1.02, 0.83)], 0.02, 0.03, sym=True, n=8)
s.cut(ell((0.09, -1.2, 0.8), (0.055, 0.08, 0.045), (0.5, 0, 0.3)), 0.03, sym=True)
# eyes: a lid laid over the ball, an almond cut in it, narrowed from below by the smile
EC, ER = (0.33, -0.765, 1.2), 0.172
s.push((0.33, -0.98, 1.24), (0.21, 0.2, 0.13), -0.09, sym=True)
s.add(ell(EC, ER + 0.034), 0.05, sym=True)
s.cut(inter(ell((0.335, -0.98, 1.054), (0.225, 0.24, 0.185), (0, 0.1, 0)), ell((0.335, -0.98, 1.306), (0.225, 0.24, 0.175), (0, 0.04, 0))), 0.018, sym=True)
s.crease([(0.14, -0.99, 1.27), (0.31, -1.02, 1.325), (0.5, -0.9, 1.28), (0.64, -0.78, 1.16)], 0.024, 0.06, sym=True)     # fold over the lid, falling at the outer corner
s.crease([(0.15, -0.98, 1.12), (0.32, -1.0, 1.055), (0.5, -0.86, 1.1)], 0.018, 0.036, sym=True)
s.push((0.34, -1.02, 1.03), (0.17, 0.2, 0.04), 0.035, sym=True)                          # the bag under the eye, and the crease it hangs over
s.crease([(0.15, -0.99, 1.07), (0.24, -1.0, 0.99), (0.37, -0.98, 0.955), (0.5, -0.87, 0.985), (0.59, -0.8, 1.06)], 0.026, 0.066, sym=True)
for p, q, d in (((0.6, -0.8, 1.21), (0.84, -0.50, 1.36), 0.055), ((0.6, -0.8, 1.17), (0.88, -0.44, 1.22), 0.065), ((0.6, -0.8, 1.13), (0.85, -0.48, 1.08), 0.06), ((0.57, -0.82, 1.09), (0.76, -0.6, 0.98), 0.045)):
    s.crease([p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 0.05, (p[2] + q[2]) / 2 - 0.015), q], 0.02, d, sym=True, n=6)
# her left brow (on the picture's right) cocked, the other lowered
s.push((0.42, -0.9, 1.6), (0.24, 0.2, 0.09), 0.07); s.push((-0.3, -1.0, 1.43), (0.24, 0.2, 0.06), 0.04)
for z, w, d in ((1.73, 0.5, 0.044), (1.87, 0.44, 0.04), (2.0, 0.34, 0.026)):
    s.crease([(-w, -0.62, z - 0.02), (-w * 0.4, -0.82, z + 0.01), (0, -0.85, z - 0.02), (w * 0.5, -0.8, z + 0.05), (w * 1.1, -0.55, z + 0.03)], 0.026, d)
s.crease([(0.055, -1.0, 1.33), (0.085, -0.98, 1.55)], 0.022, 0.05, sym=True, n=5)
s.crease([(-0.11, -1.06, 1.24), (0.11, -1.06, 1.24)], 0.02, 0.012, n=5)
# the grin: an open crescent, lips stretched round it
XM = 0.54
gx = np.linspace(-0.47, 0.47, 15); gz = 0.40 + 0.95 * gx ** 2 + 0.05 * gx
arch = np.maximum(1 - (gx / XM) ** 2, 0) ** 0.6
up = [(x, mouth_y(x) - 0.015, z + 0.13 * k + 0.035) for x, z, k in zip(gx, gz, arch)]
dn = [(x, mouth_y(x) + 0.0, z - 0.13 * k - 0.03) for x, z, k in zip(gx, gz, arch)]
s.add(chain(up, [0.05] * 2 + [0.055] * 11 + [0.05] * 2), 0.08); s.add(chain(dn, [0.05] * 2 + [0.066] * 11 + [0.05] * 2), 0.08)
s.add(ell((0.63, -0.66, 0.7), (0.1, 0.13, 0.14)), 0.12, sym=True)                        # the bunched cheek at the corner of the mouth
op = 0.122 * np.maximum(1 - (gx / 0.49) ** 2, 0) ** 0.6 + 0.02
for dy in (-0.12, 0.0, 0.12, 0.22): s.cut(chain([(x * (1 - 0.3 * max(dy, 0)), mouth_y(x) + dy, z) for x, z in zip(gx, gz)], op), 0.02)
# folds from the nose round the smile, chin
s.crease([(0.25, -1.04, 1.0), (0.44, -0.96, 0.85), (0.62, -0.78, 0.66), (0.66, -0.7, 0.46)], 0.032, 0.105, sym=True, n=18)
s.crease([(0.74, -0.52, 0.74), (0.8, -0.42, 0.5), (0.68, -0.5, 0.26)], 0.045, 0.045, sym=True, n=18)
s.crease([(-0.24, -1.02, 0.16), (0, -1.1, 0.2), (0.24, -1.02, 0.16)], 0.035, 0.035)
s.crease([(0.3, -0.35, -0.12), (0.0, -0.45, -0.2), (-0.3, -0.35, -0.12)], 0.05, 0.035); s.crease([(0.4, -0.3, -0.42), (0, -0.42, -0.5), (-0.4, -0.3, -0.42)], 0.045, 0.03)
# ears: long and leaf-shaped, a notch out of the left one
for sx in (1, -1):
    m = lambda p: (p[0] * sx, p[1], p[2])
    s.add(chain([m((0.8, 0.12, 1.14)), m((1.15, 0.2, 1.3)), m((1.72, 0.42, 1.52))], [0.16, 0.17, 0.02], 10), 0.08)
    s.cut(chain([m((0.92, -0.02, 1.2)), m((1.2, 0.02, 1.33)), m((1.52, 0.2, 1.46))], [0.09, 0.1, 0.03], 8), 0.04)
s.cut(cap((1.36, 0.0, 1.2), (1.4, 0.6, 1.24), 0.07), 0.02)
s.push((0.62, -0.55, 0.20), (0.17, 0.2, 0.14), 0.085, sym=True)                         # jowls
for k in range(5): x = -0.24 + 0.12 * k; s.crease([(x, -1.1, 0.72), (x * 1.08, -1.1, 0.84)], 0.014, 0.022, n=5)
s.rough(0.007, 3.2, 3)

PAINT_RED = lin('#a5301c')
def skin(P, N, cav, wide):
    c = flat(P, '#6d7a38') * (0.8 + 0.4 * noise(P, 2.6, 4))[:, None]; c = mix(c, lin('#55704c'), 0.4 * smooth(0.5, 0.75, noise(P, 1.9, 3, 9)))
    c = mix(c, lin('#8f7a3e'), 0.5 * smooth(0.45, 0.75, noise(P, 1.4, 2, 3)))
    ax = np.abs(P[:, 0])
    c = mix(c, lin('#a9663c'), 0.5 * near(P, (0.46, -0.85, 0.92), (0.36, 0.5, 0.24), True))         # ruddy cheeks, nose and ears
    c = mix(c, lin('#a9603e'), 0.5 * near(P, (0, -1.25, 0.92), (0.26, 0.3, 0.2)))
    c = mix(c, lin('#a8643f'), 0.55 * smooth(1.0, 1.6, ax) * (P[:, 2] > 0.8))
    c = mix(c, lin('#4a4420'), 0.5 * near(P, (0.33, -0.98, 1.2), (0.3, 0.3, 0.17), True))            # kohl round the eyes
    c = mix(c, lin('#4e5a2b'), 0.45 * smooth(0.1, -0.5, P[:, 2]))
    lip = np.maximum(line(P, up, 0.055, 0.5), line(P, dn, 0.07, 0.5)); c = mix(c, lin('#7d3a30'), 0.75 * lip)
    ins = (P[:, 1] > mouth_y(P[:, 0]) + 0.05) & (np.abs(P[:, 0]) < 0.56) & (P[:, 1] < 0.2) & near(P, (0, -0.8, 0.5), (0.62, 0.7, 0.36)).astype(bool) & (N[:, 1] > -0.3) & (np.abs(P[:, 2] - (0.40 + 0.95 * P[:, 0] ** 2)) < 0.17)
    c = mix(c, lin('#35100f'), ins * 0.95)
    c = worn(P, c, cav * 1.1, wide, lin('#2a2410'), lin('#aeb05f'), 0.8)
    wob = 0.05 * (noise(P, 6, 2, 2) - 0.5) * 2
    t = np.zeros(len(P))
    for a, b in (((0.40, -0.95, 0.955), (0.8, -0.45, 0.84)), ((0.45, -0.95, 0.85), (0.8, -0.5, 0.70))):
        t = np.maximum(t, line(P + wob[:, None], [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.08, (a[2] + b[2]) / 2 + 0.01), b], 0.04, 0.35, True, 8, s))
    for x in (-0.13, 0, 0.13): t = np.maximum(t, line(P + wob[:, None], [(x, -1.13, 0.13), (x * 0.95, -1.06, -0.1)], 0.036, 0.35, False, 6, s))
    t = np.maximum(t, line(P + wob[:, None], [(0, -0.9, 1.6), (0, -0.84, 1.82), (0, -0.66, 2.05)], 0.06, 0.35, False, 10, s))
    return mix(c, PAINT_RED, 0.92 * t * smooth(0.2, 0.42, noise(P, 9, 2, 5)))

M_SKIN = material('skin', 0.46, sss=0.12, sss_col=(0.9, 0.5, 0.2), bump=0.12, bump_scale=19, spec=0.4)
HEAD = [s.mesh('head', skin, M_SKIN)]
M_EYE = material('eye', 0.12, spec=0.5, coat=0.3, emit=0.02)
LOOK = (0.0, -1, 0.02)
HEAD += [eye((sx * EC[0], EC[1], EC[2]), ER - 0.007, '#c9821c', M_EYE, M_EYE, LOOK, 0.42, 0.62, '#cdbf9c') for sx in (1, -1)]

# teeth: broad and a little crooked, a gap in the middle; the lower tusks big, the one on the picture's right capped in gold
M_TOOTH = material('tooth', 0.3, bump=0.08, bump_scale=20, spec=0.6, sss=0.1, coat=0.3)
t = Sculpt((-0.8, -1.5, 0.1), (0.8, -0.3, 1.2), 0.012)
rnd = np.random.RandomState(4)
for i, x in enumerate((-0.4, -0.29, -0.175, -0.066, 0.06, 0.175, 0.29, 0.4)):
    z = 0.40 + 0.95 * x * x + 0.05 * x; o = 0.125 * (1 - (x / 0.56) ** 2) ** 0.6
    w = 0.06 if abs(x) < 0.3 else 0.05
    t.add(box((x, mouth_y(x) + 0.075, z + o * 0.62 + 0.02), (w, 0.045, 0.09), (0.1, rnd.uniform(-0.1, 0.1), 1.5 * x), 0.03), 0.004)
    t.add(box((x * 0.94, mouth_y(x) + 0.09, z - o * 0.72 - 0.02), (w * 0.95, 0.045, 0.07), (-0.1, rnd.uniform(-0.12, 0.12), 1.5 * x), 0.028), 0.004)
for sx in (1, -1):
    t.add(chain([(0.4 * sx, -0.88, 0.38), (0.45 * sx, -1.03, 0.54), (0.49 * sx, -1.06, 0.72), (0.5 * sx, -1.0, 0.86 - 0.03 * sx)], [0.09, 0.09, 0.065, 0.012], 14), 0.02)
def tooth(P, N, cav, wide):
    c = flat(P, '#c4ad7c'); tusk = np.abs(P[:, 0]) > 0.36
    c = mix(c, lin('#f3e9cb'), smooth(0.5, 0.95, P[:, 2])); c = mix(c, lin('#8d6a35'), 0.7 * smooth(0.62, 0.42, P[:, 2]) * tusk)
    c = mix(c, lin('#a98c50'), 0.5 * noise(P, 7, 2)); return worn(P, c, cav, wide, lin('#4a3018'), lin('#fff6dc'), 0.9)
HEAD.append(t.mesh('teeth', tooth, M_TOOTH))
M_GOLD = material('gold', 0.28, 0.92, bump=0.1, bump_scale=9)
def gold(P, N, cav, wide): return worn(P, flat(P, '#d99a35') * (0.8 + 0.4 * noise(P, 5, 2))[:, None], cav, wide, lin('#4a2510'), lin('#ffe39a'), 1.0)
g = Sculpt((0.2, -1.4, 0.5), (0.8, -0.8, 1.2), 0.01)
g.add(chain([(0.488, -1.06, 0.69), (0.498, -1.005, 0.82)], [0.084, 0.028]), 0); g.add(torus((0.488, -1.06, 0.68), 0.077, 0.02, (0.25, 0, 0)), 0.01)
HEAD.append(g.mesh('cap', gold, M_GOLD))

# ---------------------------------------------------------------- hair
H_MAT = hair_material('hair', '#1c1512', '#54402f', '#b9ab92', 0.16)
CORE = material('core', 0.9, color='#120d0c')
def scalp(P, N): return np.ones(len(P))
cr = Sculpt((-1.1, -1.1, 0.9), (1.1, 1.4, 2.8), 0.03)
cr.add(ell((0, 0.2, 1.66), (0.9, 1.0, 0.85)), 0)
HL = lambda x, y: 2.0 - 0.95 * np.abs(x) ** 1.7 - 1.5 * np.maximum(y + 0.5, 0) ** 1.3
cx, cy, cz = np.meshgrid(*cr.ax, indexing='ij', sparse=True); cr.D = np.maximum(cr.D, (HL(cx, cy) - cz) * 0.7).astype(np.float32)
capo = cr.mesh('cap_hair', lambda P, N, a, b: flat(P, '#1a1311'), CORE); HEAD.append(capo)
def combed(n, step, m, lift, radius, seed=0):
    """Hair combed back from the hairline to the crown plait: every strand creeps over the skull, lifted in soft ridges so that it lies in locks."""
    P, N = on_surface(capo, n, lambda P, N: (P[:, 2] > HL(P[:, 0], P[:, 1]) + 0.01) & (P[:, 1] < 0.7) & (np.linalg.norm((P - A((0, 0.2, 1.66))) / A((0.9, 1.0, 0.85)), axis=1) > 0.97)); c, r = A((0, 0.2, 1.66)), A((0.9, 1.0, 0.85))
    a = np.arctan2(P[:, 0], P[:, 2] - 1.2); k = np.round(a * 9) / 9; Q = P.copy(); out = []
    rid = lift * (0.5 + 0.5 * np.cos((a * 9) * 2 * np.pi)) + 0.012 * np.random.rand(n); gather = 0.35 * (k - a)
    for j in range(m):
        d = np.stack([-0.30 * Q[:, 0], np.full(n, 0.75), 0.9 - 0.9 * np.maximum(Q[:, 1] + 0.6, 0)], 1); nn = (Q - c) / r ** 2; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        d += np.cross(nn, (0, 1, 0)) * gather[:, None] * (j / m); d -= nn * (d * nn).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True)
        h = 1.0 + rid * min(1, (j + 1) / 5); q = (Q - c) / r; q /= np.linalg.norm(q, axis=1, keepdims=True); Q = c + q * r * h[:, None]; out.append(Q.copy()); Q = Q + d * step
    return strands('combed', np.stack(out, 1), radius, H_MAT, 0.5)
HEAD.append(combed(26000, 0.045, 14, 0.07, 0.0065))
fly = []
for i in range(2):   # loose strands round the hairline
    a = random.uniform(-1.6, 1.6); x = 0.88 * math.sin(a); z0 = 1.66 + 0.6 * math.cos(a); p = A((x, -0.6 * math.cos(a), z0)); q = p + A((0.3 * math.sin(a) + random.uniform(-0.1, 0.1), 0.05, random.uniform(-0.1, 0.16)))
    fly.append(spline([p, (p + q) / 2 + A((0, 0, 0.08)), q], 10))
HEAD.append(strands('fly', np.stack(fly), 0.005, H_MAT))
# the crown: a thick plait from ear to ear
cp = [(1.0 * math.sin(a), 0.12 - 0.16 * math.cos(a), 1.6 + 1.0 * math.cos(a)) for a in np.linspace(-1.5, 1.5, 11)]
n0 = set(bpy.context.scene.objects); cP, cT, cW = braid('crown', cp, 0.25, H_MAT, CORE, turns=4.2, n=130, tail=0, m=110)

# clan tokens: beads, rings and small charms, each clan its own
M_BONE = material('bone', 0.5, bump=0.1, bump_scale=14, sss=0.1); M_BEAD = material('bead', 0.38, coat=0.25); M_WOOD = material('wood', 0.6, bump=0.3, bump_scale=10, stretch=(1, 1, 0.15)); M_BRASS = material('brass', 0.32, 0.9, bump=0.12, bump_scale=8)
def pnt(h, d='#2a1a12', l='#fff0d0', k=1.0): return lambda P, N, cav, wide: worn(P, flat(P, h) * (0.8 + 0.4 * noise(P, 7, 2))[:, None], cav, wide, lin(d), lin(l), k)
BRASS = pnt('#c98a35', '#3d2010', '#ffd98a')

def small(name, c, r, build, paint, mat, h=0.014):
    c = A(c, float); q = Sculpt(c - r, c + r, h); build(q, c); return q.mesh(name, paint, mat)

def ring(name, c, t, w, kind='brass'):
    """A bead threaded on a plait at c along t."""
    r = Vector(t).to_track_quat('Z', 'Y').to_euler()
    if kind == 'brass':
        def b(q, c):
            for k in (-0.075, 0, 0.075): q.add(torus(c + A(t) * k, w * 0.86, 0.05, r), 0.02)
        return small(name, c, w + 0.3, b, BRASS, M_BRASS)
    col = {'blue': ('#2f6f8e', '#0b1f2b', '#8fd0e6'), 'red': ('#96301f', '#2a0a06', '#e88a62'), 'bone': ('#d9c79c', '#4d3618', '#fff7e0')}[kind]
    def b(q, c):
        q.add(torus(c, w * 0.74, 0.105, r), 0.02)
        for k in (-0.03, 0.03): q.cut(torus(c + A(t) * k, w * 0.74 + 0.105, 0.012, r), 0.012)
    return small(name, c, w + 0.3, b, pnt(*col), M_BONE if kind == 'bone' else M_BEAD)

for i, k in ((14, 'brass'), (95, 'brass'), (38, 'blue'), (72, 'red')): ring(f'crown_{i}', cP[i], cT[i], cW[i] * 1.12, k)
def tent(q, c):   # her own mark over the brow: a little brass tent with a door
    q.add(box(c, (0.2, 0.05, 0.2), r=0.01), 0)
    for sx in (1, -1): q.D = np.maximum(q.D, half((sx * 0.87, 0, 0.5), 0.5 * (c[2] + 0.2) )[0](*np.meshgrid(q.ax[0] - c[0], q.ax[1], q.ax[2], indexing='ij', sparse=True)))
    q.cut(cap(c + A((0, -0.3, -0.2)), c + A((0, 0.0, -0.05)), 0.07, 0.05), 0.02)
    for sx in (1, -1): q.add(cap(c + A((0.04 * sx, -0.02, 0.16)), c + A((-0.05 * sx, -0.02, 0.27)), 0.02), 0.01)
HEAD_NEW = [small('tent', (0, -0.36, 2.72), 0.36, tent, BRASS, M_BRASS)]
HEAD += [o for o in bpy.context.scene.objects if o not in n0 and o not in HEAD]

# earrings
n0 = set(bpy.context.scene.objects)
for sx in (1, -1):
    for j, (x, y, z) in enumerate(((1.05, 0.12, 1.08), (1.22, 0.18, 1.17))):
        small(f'ear{sx}{j}', (x * sx, y, z - 0.1), 0.24, lambda q, c: q.add(torus(c, 0.12, 0.026, (math.pi / 2, 0, 0.6 * sx)), 0), BRASS, M_BRASS)
HEAD += [o for o in bpy.context.scene.objects if o not in n0]
group_turn(0.42, (0, 0.2, 0), 0.03, -0.07, HEAD)
DROP = 0.62   # the head sits low between her shoulders
for o in HEAD: o.matrix_world = Matrix.Translation((0, -0.12, -DROP)) @ o.matrix_world

# ---------------------------------------------------------------- body: layered hides under a pelt
BODY0 = set(bpy.context.scene.objects)
M_HIDE = material('hide', 0.82, bump=0.55, bump_scale=7, spec=0.25); M_CLOTH = material('cloth', 0.85, bump=0.25, bump_scale=30, spec=0.2, sheen=0.2)
b = Sculpt((-3.0, -1.6, -4.4), (3.0, 1.9, -0.5), 0.03)
b.add(ell((0, 0.35, -3.0), (1.95, 1.15, 1.9)), 0); b.add(ell((1.95, 0.4, -2.5), (0.85, 0.85, 1.2)), 0.4, True); b.add(ell((0.6, -0.45, -2.9), (0.75, 0.62, 0.7)), 0.35, True)
torso = (lambda x, y, z: 0, None, None); base = b.D.copy()
b.mesh('tunic', pnt('#7a2d1d', '#260b08', '#c96a42'), M_CLOTH)
GX, GY, GZ = np.meshgrid(*b.ax, indexing='ij', sparse=True)
def layer(name, off, t, region, paint, mat, seed, edge=0.06):
    q = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, 0.03); 
    P = np.stack(np.broadcast_arrays(GX, GY, GZ), -1).reshape(-1, 3); w = edge * 2 * (noise(P, 2.2, 3, seed) - 0.5).reshape(b.D.shape)
    d = np.abs(base - off) - t; r = region(GX, GY, GZ) + w; q.D = (np.maximum(d, r) + 0.0).astype(np.float32); q.D = ndimage.gaussian_filter(q.D, 0.7)
    q.rough(0.03, 1.6, 3, seed); return q.mesh(name, paint, mat, clean=True)
def hide_paint(h, d, l, seed, edge_line, along=None):
    def f(P, N, cav, wide):
        c = flat(P, h) * (0.45 + 1.0 * noise(P, 1.7, 5, seed))[:, None]; c = mix(c, lin(d), 0.8 * smooth(0.6, 0.72, noise(P, 3.1, 5, seed + 3))); cr = np.abs(noise(P, 2.4, 4, seed + 1) - 0.5); c = mix(c, lin(d), 0.7 * smooth(0.016, 0.0, cr)); e = edge_line(P[:, 0], P[:, 1], P[:, 2]); c = mix(c, lin(l), 0.35 * smooth(-0.12, -0.02, e))
        if along is not None:   # painted along the edge: a red band with a row of cream tents, worn thin
            a = along(P) * 2.6 + 0.1 * noise(P, 3, 2); tri = np.abs((a % 1) - 0.5) * 2; h_ = (-e - 0.2) / 0.34; w = smooth(0.2, 0.45, noise(P, 7, 3, 4))
            band_ = smooth(0.14, 0.17, -e) * smooth(0.62, 0.59, -e); c = mix(c, lin('#8f2c1a') * (0.7 + 0.6 * noise(P, 6, 2))[:, None], 0.9 * band_ * w)
            c = mix(c, lin('#e6d3a2'), 0.92 * w * smooth(0.0, 0.06, 1 - tri - h_) * (h_ > 0)); c = mix(c, lin('#4a140c'), 0.9 * w * (tri < 0.24) * smooth(0.0, 0.08, 0.42 - tri * 1.4 - h_) * (h_ > 0))
        return worn(P, c, cav * 1.4, wide, lin(d), lin(l), 1.0)
    return f
r1 = lambda x, y, z: np.maximum(-(x * 0.75 + (z + 2.2) * 0.65), z + 1.55)       # a hide wrapped over from her left
r2 = lambda x, y, z: np.maximum((x * 0.6 - (z + 2.6) * -0.8), z + 1.7) if False else np.maximum(x * 0.8 - (z + 2.35) * 0.6 - 0.0, z + 1.5)
layer('hide1', 0.08, 0.05, r2, hide_paint('#7d5030', '#24120a', '#d9a566', 2, r2), M_HIDE, 2)
layer('hide2', 0.2, 0.055, r1, hide_paint('#5d3a24', '#1c0e08', '#b27a4a', 6, r1, lambda P: 0.65 * P[:, 0] - 0.75 * P[:, 2]), M_HIDE, 6)
# a painted band with a row of tents along the wrapped hide's edge, and big stitches
def on_body(p, lift):   # push a point out from the body to a height over it
    p = A(p, float)
    for _ in range(30):
        i = (p - b.lo) / b.h; d = ndimage.map_coordinates(base, i[:, None], order=1)[0]; g = A([ndimage.map_coordinates(np.gradient(base[max(int(i[0]) - 3, 0):int(i[0]) + 4, max(int(i[1]) - 3, 0):int(i[1]) + 4, max(int(i[2]) - 3, 0):int(i[2]) + 4], axis=a), [[3], [3], [3]], order=1)[0] for a in range(3)])
        g /= max(np.linalg.norm(g), 1e-6); p = p - g * (d - lift) * 0.8
    return p, g
for k in range(9):
    x = -0.85 + 0.27 * k; z = -2.2 - x * 0.75 / 0.65 + 0.0; p, g = on_body((x - 0.02, -1.4, z - 0.06), 0.13); q, _ = on_body((x + 0.1, -1.4, z + 0.1), 0.27)
    tube(f'st{k}', [p, (p + q) / 2 + g * 0.05, q], 0.028, M_BONE, 8, '#d8c391')

# the pelt over her shoulders: a grey-brown wolfish mantle, the ruff up round the neck
m = Sculpt((-3.1, -1.6, -3.4), (3.1, 2.0, 0.3), 0.045)
m.add(chain([(0.95, -0.95, -2.0), (1.0, -0.55, -1.25), (0.9, 0.3, -0.75), (0, 0.85, -0.45)], [0.28, 0.36, 0.42, 0.42], 14), 0.2, True)
m.add(ell((1.75, 0.35, -1.75), (0.95, 0.95, 0.72), (0, 0.5, 0)), 0.3, True); m.add(ell((2.2, 0.35, -2.4), (0.62, 0.85, 0.95), (0, 0.1, 0)), 0.3, True)
FUR_CORE = material('furcore', 0.95, color='#2a1d15')
mo = m.mesh('mantle', lambda P, N, a, b_: flat(P, '#33241a'), FUR_CORE)
def comb(P):
    d = np.stack([np.sign(P[:, 0]) * (0.35 + 0.25 * np.abs(P[:, 0])), -0.35 - 0.2 * (P[:, 1] < 0), np.full(len(P), -0.8)], 1); near_neck = np.abs(P[:, 0]) < 1.15; d[near_neck] = np.stack([np.sign(P[near_neck, 0]) * 0.8, np.full(near_neck.sum(), -0.45), np.full(near_neck.sum(), -0.25)], 1); return d
F1 = hair_material('fur1', '#3a281c', '#93704e', '#d9c3a0', 0.2, rough=0.6, spec=0.2); F2 = hair_material('fur2', '#8a6c4c', '#e4d0a8', rough=0.6, spec=0.2)
fur('pelt', mo, 110000, 0.55, 0.0075, F1, comb, clump=0.55, clumps=700, lift=0.28, droop=0.3, wild=0.08)
fur('ruff', mo, 42000, 0.6, 0.0075, F2, comb, keep=lambda P, N: (np.abs(P[:, 0]) < 1.28) * smooth(-1.9, -1.4, P[:, 2]), clump=0.55, clumps=240, lift=0.4, droop=0.25, wild=0.08)

# necklace: a cord with teeth and tokens
def cord(rx, drop, n, z0=-0.95):
    a = np.linspace(-1.15, 1.15, n); return np.stack([rx * np.sin(a), -0.62 - 0.55 * np.cos(a), z0 - drop * np.cos(a) ** 1.3], 1)
c1 = cord(0.95, 0.65, 25); c1 = A([on_body(p, 0.30)[0] if p[2] < -1.35 else p for p in c1]); tube('cord', spline(c1, 60), 0.035, M_HIDE, 8, '#3a2216')
for k in range(5):
    i = 6 + 3 * k; p = c1[i]; L = 0.42 if k != 2 else 0.0
    if k == 2: continue
    small(f'fang{k}', p + A((0, -0.05, -0.22)), 0.42, lambda q, c, p=p: (q.add(chain([p + A((0, -0.05, 0.02)), p + A((0.02, -0.1, -0.2)), p + A((0.05, -0.05, -0.42))], [0.085, 0.075, 0.012], 8), 0), q.add(torus(p + A((0, -0.04, -0.02)), 0.085, 0.024), 0.0)), pnt('#e2d0a0', '#54391a', '#fffaea'), M_BONE, 0.016)
def disc(q, c):   # a brass sun-disc with a tent stamped on it
    q.add(inter(ell(c + A((0, 0.55, 0)), (0.66, 0.66, 0.66)), box(c, (0.36, 0.13, 0.36), r=0.02), (cap(c + A((0, -1, 0)), c + A((0, 1, 0)), 0.33))), 0); q.add(torus(c + A((0, -0.03, 0)), 0.31, 0.04, (math.pi / 2, 0, 0)), 0.02)
    for a, b_ in (((-0.19, -0.13), (0.035, 0.2)), ((0.19, -0.13), (-0.035, 0.2)), ((-0.21, -0.13), (0.21, -0.13)), ((0, -0.13), (0, 0.0))): q.add(cap(c + A((a[0], -0.115, a[1])), c + A((b_[0], -0.115, b_[1])), 0.024), 0.01)
pd = c1[12] + A((0, -0.12, -0.32)); small('disc', pd, 0.46, disc, BRASS, M_BRASS, 0.012)
group_turn(0.16, (0, 0.2, 0), only=[o for o in bpy.context.scene.objects if o not in BODY0])

# the long plaits: two thick in front, thin ones beside them, with the clans' tokens
def plait(name, pts, w, toks, n=70, tail=0.4):
    P, T, W = braid(name, pts, w, H_MAT, CORE, n=n, tail=tail, m=100)
    for f, k in toks: i = int(f * 99); ring(f'{name}_{f}', P[i], T[i], W[i] * 1.12, k)
    e = P[-1]; ring(name + '_end', e, T[-1], W[-1] * 1.0, 'brass'); return P, T, W
plait('pl', [(1.02, 0.1, 0.55), (1.22, -0.3, -0.05), (1.3, -0.95, -0.85), (1.2, -1.5, -1.7), (1.08, -1.72, -2.6)], 0.2, ((0.32, 'blue'), (0.55, 'brass'), (0.74, 'bone')), 90)
plait('pr', [(-0.78, -0.3, 0.45), (-1.0, -0.6, -0.1), (-1.14, -1.05, -0.85), (-1.05, -1.5, -1.6), (-0.9, -1.7, -2.45)], 0.2, ((0.3, 'brass'), (0.52, 'red'), (0.76, 'blue')), 90)
plait('pl2', [(1.02, 0.3, 0.5), (1.5, 0.0, -0.15), (1.76, -0.55, -0.95), (1.76, -1.1, -1.85)], 0.115, ((0.45, 'bone'), (0.7, 'red')), 45, 0.3)
plait('pr2', [(-0.85, 0.0, 0.45), (-1.32, -0.15, -0.2), (-1.64, -0.6, -0.95), (-1.68, -1.1, -1.75)], 0.115, ((0.42, 'blue'), (0.7, 'brass')), 45, 0.3)


# ---------------------------------------------------------------- light, camera, passes
stage((0.03, 0, -0.47), 5.6)      # the camera every commander shares; its lights are taken out again
for o in list(bpy.context.scene.objects):
    if o.type == 'LIGHT': bpy.data.objects.remove(o)
for i, o in enumerate(o for o in bpy.context.scene.objects if o.type != 'CAMERA'): o.pass_index = i + 1
import render_passes
render_passes.shoot(dict(world=['#4a4632', 0.10], lights=[      # place, aim, size, power, colour
    [[4.6, -6.0, 2.6], [0, 0, 0.9], 1.3, 1500, '#ffd29a'],       # the candle
    [[-7, -6, -1], [0, 0, 0], 6, 70, '#7d8a58'],                 # a breath of green in the shadow
    [[-6, 5, 3], [0, 0, 1], 2, 160, '#b98a50']]),                # a thin warm edge from behind
    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work', 'R.npz'), float(sys.argv[1]) if len(sys.argv) > 1 else 1, int(sys.argv[2]) if len(sys.argv) > 2 else 32)
