# Magra Thousand-Tents: an orc war-mother. Older, proud, a crown braid and long plaits hung with a token from every clan that owes her, layered hides
# under a great pelt, a gold-capped tusk, and a big warm grin that means trouble.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(5)
SKIN, SKIN_D, SKIN_L, RED = lin('#74873f'), lin('#39461f'), lin('#a9b465'), lin('#a45a3c')

# ---------------------------------------------------------------- head
def mouth_y(x): return -1.03 + 0.95 * x * x

s = Sculpt((-2.0, -1.55, -1.5), (2.0, 1.5, 2.7), 0.0165)
s.add(ell((0, 0.16, 1.62), (0.86, 1.0, 0.84)), 0)
s.add(ell((0, -0.28, 0.98), (0.74, 0.62, 0.8)), 0.3)
s.add(chain([(0.68, 0.05, 0.85), (0.66, -0.25, 0.42), (0.42, -0.68, 0.12), (0, -0.84, 0.05)], [0.22, 0.25, 0.24, 0.24], 10), 0.25, sym=True)
s.add(ell((0, -0.9, 0.08), (0.27, 0.2, 0.19)), 0.18)                                  # chin
s.add(ell((0.47, -0.7, 0.95), (0.27, 0.2, 0.19), (0, 0.35, 0.5)), 0.16, sym=True)     # cheeks, lifted by the grin
s.add(chain([(0.06, -0.88, 1.43), (0.34, -0.9, 1.52), (0.66, -0.62, 1.42)], [0.095, 0.105, 0.07], 8), 0.18, sym=True)
s.add(ell((0, -0.62, 0.52), (0.55, 0.42, 0.32)), 0.2)                                 # muzzle
# neck and the slope of the shoulders
s.add(cap((0, 0.3, 0.5), (0, 0.42, -1.2), 0.55, 0.74), 0.25)
s.add(cap((0.55, 0.15, 0.55), (0.14, -0.35, -1.0), 0.13, 0.12), 0.18, sym=True)
s.add(cap((0.3, 0.45, -0.6), (1.9, 0.5, -1.5), 0.45, 0.5), 0.3, sym=True)
# nose: broad and soft, with wide wings
s.add(chain([(0, -0.88, 1.42), (0, -1.03, 1.16), (0, -1.17, 0.95)], [0.1, 0.115, 0.15], 8), 0.12)
s.add(ell((0, -1.2, 0.92), (0.17, 0.15, 0.13)), 0.08)
s.add(ell((0.175, -1.08, 0.88), (0.115, 0.14, 0.1)), 0.06, sym=True)
s.cut(ell((0.1, -1.2, 0.8), (0.055, 0.09, 0.05), (0.5, 0, 0.3)), 0.04, sym=True)
# eye sockets, eyes narrowed by the smile
s.push((0.33, -0.98, 1.24), (0.2, 0.2, 0.13), -0.1, sym=True)
s.add(ell((0.33, -0.76, 1.2), 0.2), 0.07, sym=True)
s.add(chain([(0.13, -0.95, 1.21), (0.3, -1.0, 1.31), (0.53, -0.86, 1.25)], [0.028, 0.05, 0.035], 10), 0.05, sym=True)   # upper lids
s.cut(ell((0.33, -0.99, 1.195), (0.17, 0.2, 0.076), (0, 0.1, 0)), 0.025, sym=True)
s.crease([(0.14, -0.99, 1.3), (0.32, -1.02, 1.385), (0.56, -0.84, 1.3)], 0.024, 0.05, sym=True)
s.crease([(0.14, -0.98, 1.1), (0.32, -0.99, 1.045), (0.52, -0.84, 1.1)], 0.025, 0.035, sym=True)
s.crease([(0.2, -0.99, 1.02), (0.36, -0.97, 0.985), (0.5, -0.86, 1.02)], 0.02, 0.016, sym=True)
for a, b, d in (((0.58, -0.83, 1.24), (0.8, -0.55, 1.36), 0.03), ((0.59, -0.82, 1.19), (0.84, -0.5, 1.23), 0.034), ((0.58, -0.82, 1.14), (0.8, -0.55, 1.08), 0.03)):
    s.crease([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.05, (a[2] + b[2]) / 2), b], 0.022, d * 1.3, sym=True, n=6)
# her left brow (on the picture's right) cocked
s.push((0.42, -0.9, 1.6), (0.24, 0.2, 0.09), 0.09); s.push((-0.28, -1.0, 1.39), (0.2, 0.2, 0.07), 0.06)
for z, w, d in ((1.72, 0.5, 0.045), (1.85, 0.46, 0.04), (1.97, 0.36, 0.026)):
    s.crease([(-w, -0.62, z - 0.02), (-w * 0.4, -0.82, z + 0.02), (0, -0.85, z - 0.01), (w * 0.5, -0.8, z + 0.05), (w * 1.1, -0.55, z + 0.03)], 0.024, d)
s.crease([(0.06, -1.0, 1.34), (0.075, -0.98, 1.5)], 0.02, 0.03, sym=True, n=5)
s.crease([(-0.12, -1.06, 1.18), (0.12, -1.06, 1.18)], 0.02, 0.018, n=5)
# the grin: an open crescent, lips stretched round it
gx = np.linspace(-0.54, 0.54, 13); gz = 0.40 + 0.95 * gx ** 2 + 0.05 * gx
s.push((0.56, -0.74, 0.72), (0.12, 0.14, 0.12), -0.05, sym=True)
up = [(x, mouth_y(x) - 0.015, z + 0.13 * (1 - (x / 0.56) ** 2) ** 0.6 + 0.035) for x, z in zip(gx, gz)]
dn = [(x, mouth_y(x) + 0.0, z - 0.13 * (1 - (x / 0.56) ** 2) ** 0.6 - 0.03) for x, z in zip(gx, gz)]
s.add(chain(up, [0.045] * 2 + [0.055] * 9 + [0.045] * 2), 0.07); s.add(chain(dn, [0.045] * 2 + [0.068] * 9 + [0.045] * 2), 0.07)
op = 0.125 * (1 - (gx / 0.56) ** 2) ** 0.6 + 0.012
for dy in (-0.12, 0.0, 0.12, 0.24, 0.34): s.cut(chain([(x * (1 - 0.25 * max(dy, 0)), mouth_y(x) + dy, z) for x, z in zip(gx, gz)], op), 0.02)
# folds from the nose round the smile, dimples, chin
s.crease([(0.27, -1.04, 0.97), (0.47, -0.94, 0.8), (0.63, -0.76, 0.6), (0.6, -0.74, 0.42)], 0.036, 0.085, sym=True)
s.crease([(0.68, -0.62, 0.78), (0.78, -0.45, 0.55), (0.72, -0.48, 0.34)], 0.03, 0.035, sym=True)
s.crease([(-0.24, -1.02, 0.15), (0, -1.1, 0.19), (0.24, -1.02, 0.15)], 0.035, 0.035)
s.crease([(0.3, -0.35, -0.12), (0.0, -0.45, -0.2), (-0.3, -0.35, -0.12)], 0.05, 0.035); s.crease([(0.4, -0.3, -0.42), (0, -0.42, -0.5), (-0.4, -0.3, -0.42)], 0.045, 0.03)
# ears: long and leaf-shaped, a notch out of the left one
for sx in (1, -1):
    m = lambda p: (p[0] * sx, p[1], p[2])
    s.add(chain([m((0.8, 0.12, 1.14)), m((1.15, 0.2, 1.3)), m((1.72, 0.42, 1.52))], [0.16, 0.17, 0.02], 10), 0.08)
    s.cut(chain([m((0.92, -0.02, 1.2)), m((1.2, 0.02, 1.33)), m((1.52, 0.2, 1.46))], [0.09, 0.1, 0.03], 8), 0.04)
s.cut(cap((1.36, 0.0, 1.2), (1.4, 0.6, 1.24), 0.07), 0.02)
# years: bags, jowls, lines round the mouth and down the cheeks
s.crease([(0.22, -1.0, 0.95), (0.42, -0.95, 0.9), (0.6, -0.8, 0.98)], 0.03, 0.03, sym=True); s.push((0.62, -0.55, 0.24), (0.16, 0.2, 0.14), 0.05, sym=True)
for k in range(5): x = -0.24 + 0.12 * k; s.crease([(x, -1.1, 0.72), (x * 1.08, -1.1, 0.84)], 0.013, 0.014, n=5)
s.crease([(0.5, -0.8, 0.78), (0.66, -0.68, 0.68), (0.7, -0.6, 0.5)], 0.018, 0.02, sym=True)
s.rough(0.012, 3.2, 3)

PAINT_RED = lin('#a5301c')
def skin(P, N, cav, wide):
    c = flat(P, '#667334') * (0.72 + 0.56 * noise(P, 2.6, 4))[:, None]; c = mix(c, lin('#4d6a4a'), 0.45 * smooth(0.5, 0.75, noise(P, 1.9, 3, 9)))
    c = mix(c, lin('#8a7038'), 0.6 * smooth(0.45, 0.75, noise(P, 1.4, 2, 3)))
    ax = np.abs(P[:, 0])
    c = mix(c, lin('#a9663c'), 0.55 * near(P, (0.46, -0.85, 0.92), (0.36, 0.5, 0.24), True))         # ruddy cheeks, nose and ears
    c = mix(c, lin('#a9603e'), 0.5 * near(P, (0, -1.25, 0.92), (0.26, 0.3, 0.2)))
    c = mix(c, lin('#a8643f'), 0.55 * smooth(1.0, 1.6, ax) * (P[:, 2] > 0.8))
    c = mix(c, lin('#41401f'), 0.6 * near(P, (0.33, -0.98, 1.2), (0.3, 0.3, 0.17), True))            # kohl round the eyes
    c = mix(c, lin('#4e5a2b'), 0.45 * smooth(0.1, -0.5, P[:, 2]))
    lip = np.maximum(line(P, up, 0.065, 0.4), line(P, dn, 0.085, 0.4)); c = mix(c, lin('#7a3030'), 0.85 * lip)
    c = mix(c, lin('#231a12'), 0.95 * line(P, [(0.13, -1.0, 1.2), (0.32, -1.02, 1.285), (0.54, -0.86, 1.23), (0.66, -0.74, 1.31)], 0.042, 0.4, True, 14, s))   # lash line
    ins = (P[:, 1] > mouth_y(P[:, 0]) + 0.05) & (np.abs(P[:, 0]) < 0.56) & (P[:, 1] < 0.2) & near(P, (0, -0.8, 0.5), (0.62, 0.7, 0.36)).astype(bool) & (N[:, 1] > -0.3) & (np.abs(P[:, 2] - (0.40 + 0.95 * P[:, 0] ** 2)) < 0.17)
    c = mix(c, lin('#35100f'), ins * 0.95)
    c = worn(P, c, cav * 1.5, wide * 1.3, lin('#241f0e'), lin('#b5b568'), 1.0)
    # war paint: a red band across the eyes' outer corners and three dabs on the chin, thumbed on by hand
    wob = 0.05 * (noise(P, 6, 2, 2) - 0.5) * 2
    t = np.zeros(len(P))
    for a, b in (((0.42, -0.95, 0.93), (0.8, -0.45, 0.78)), ((0.42, -0.95, 0.83), (0.76, -0.5, 0.66))):
        t = np.maximum(t, line(P + wob[:, None], [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.08, (a[2] + b[2]) / 2 + 0.01), b], 0.045, 0.35, True, 8, s))
    for x in (-0.13, 0, 0.13): t = np.maximum(t, line(P + wob[:, None], [(x, -1.13, 0.13), (x * 0.95, -1.06, -0.1)], 0.04, 0.35, False, 6, s))
    t = np.maximum(t, line(P + wob[:, None], [(0, -0.9, 1.6), (0, -0.84, 1.82), (0, -0.66, 2.05)], 0.065, 0.35, False, 10, s))
    c = mix(c, PAINT_RED, 0.92 * t * smooth(0.2, 0.42, noise(P, 9, 2, 5)))
    sp = noise(P, 11, 2, 8); return mix(c, SKIN_D, 0.35 * smooth(0.66, 0.8, sp) * smooth(0.6, 1.4, P[:, 2]))

M_SKIN = material('skin', 0.5, sss=0.07, sss_col=(0.9, 0.5, 0.2), bump=0.3, bump_scale=19, spec=0.4)
HEAD = [s.mesh('head', skin, M_SKIN)]
M_EYE = material('eye', 0.3, spec=0.25, coat=0.15, emit=0.06)
LOOK = (0.0, -1, 0.02)
HEAD += [eye((sx * 0.33, -0.765, 1.2), 0.165, '#e79a1f', M_EYE, M_EYE, LOOK, 0.36, 0.58) for sx in (1, -1)]

# teeth: broad and a little crooked, a gap in the middle; the lower tusks big, the one on the picture's right capped in gold
M_TOOTH = material('tooth', 0.3, bump=0.08, bump_scale=20, spec=0.6, sss=0.1, coat=0.3)
t = Sculpt((-0.8, -1.5, 0.1), (0.8, -0.3, 1.2), 0.012)
rnd = np.random.RandomState(4)
for i, x in enumerate((-0.4, -0.29, -0.175, -0.066, 0.06, 0.175, 0.29, 0.4)):
    z = 0.40 + 0.95 * x * x + 0.05 * x; o = 0.125 * (1 - (x / 0.56) ** 2) ** 0.6
    w = 0.052 if abs(x) < 0.3 else 0.045
    t.add(box((x, mouth_y(x) + 0.075, z + o * 0.62 + 0.02), (w, 0.04, 0.075), (0.1, rnd.uniform(-0.1, 0.1), 1.5 * x), 0.03), 0.004)
    t.add(box((x * 0.94, mouth_y(x) + 0.09, z - o * 0.72 - 0.02), (w * 0.95, 0.04, 0.055), (-0.1, rnd.uniform(-0.12, 0.12), 1.5 * x), 0.028), 0.004)
for sx in (1, -1):
    t.add(chain([(0.4 * sx, -0.88, 0.38), (0.45 * sx, -1.03, 0.54), (0.49 * sx, -1.06, 0.72), (0.5 * sx, -1.0, 0.86 - 0.03 * sx)], [0.09, 0.09, 0.065, 0.012], 14), 0.02)
def tooth(P, N, cav, wide):
    c = flat(P, '#cdb684'); tusk = np.abs(P[:, 0]) > 0.36
    c = mix(c, lin('#f3e9cb'), smooth(0.5, 0.95, P[:, 2])); c = mix(c, lin('#8d6a35'), 0.7 * smooth(0.62, 0.42, P[:, 2]) * tusk)
    c = mix(c, lin('#a98c50'), 0.5 * noise(P, 7, 2)); return worn(P, c, cav, wide, lin('#4a3018'), lin('#fff6dc'), 0.9)
HEAD.append(t.mesh('teeth', tooth, M_TOOTH))
M_GOLD = material('gold', 0.28, 0.92, bump=0.1, bump_scale=9)
def gold(P, N, cav, wide): return worn(P, flat(P, '#d99a35') * (0.8 + 0.4 * noise(P, 5, 2))[:, None], cav, wide, lin('#4a2510'), lin('#ffe39a'), 1.0)
g = Sculpt((0.2, -1.4, 0.5), (0.8, -0.8, 1.2), 0.01)
g.add(chain([(0.488, -1.06, 0.69), (0.498, -1.005, 0.82)], [0.084, 0.028]), 0); g.add(torus((0.488, -1.06, 0.68), 0.077, 0.02, (0.25, 0, 0)), 0.01)
HEAD.append(g.mesh('cap', gold, M_GOLD))

# ---------------------------------------------------------------- hair
H_MAT = hair_material('hair', '#17110f', '#4a3226', '#c2bcae', 0.34)
CORE = material('core', 0.9, color='#120d0c')
def scalp(P, N): return np.ones(len(P))
cr = Sculpt((-1.1, -1.1, 0.9), (1.1, 1.4, 2.8), 0.03)
cr.add(ell((0, 0.2, 1.66), (0.9, 1.0, 0.85)), 0)
cr.D = np.maximum(cr.D, -(np.add.outer(np.add.outer(np.abs(cr.ax[0]) * 0.55, cr.ax[1] * 0.75), cr.ax[2] * 0.0) + 0.42 - 0.0) + 0.0)
capo = cr.mesh('cap_hair', lambda P, N, a, b: flat(P, '#1a1311'), CORE); HEAD.append(capo)
def back(P): return np.stack([-0.35 * P[:, 0], np.full(len(P), 1.0), 1.15 - 0.55 * np.maximum(P[:, 1] + 0.5, 0)], 1)
HEAD.append(fur('scalp', capo, 42000, 0.42, 0.006, H_MAT, back, clump=0.8, clumps=300, lift=0.02, droop=0.12, wild=0.03, m=8))
locks = []
for i in range(46):   # swept back from the hairline, over the skull
    a = -1.75 + 3.5 * i / 45; x = 0.86 * math.sin(a); z0 = 1.62 + 0.55 * math.cos(a) if abs(a) < 1.6 else 1.35
    p0 = (x * 0.93, -0.66 * math.cos(a) + 0.02 * random.random(), z0 + 0.0)
    p1 = (x * 1.02, -0.2 * math.cos(a) + 0.2, z0 + 0.36 * math.cos(a) + 0.02); p2 = (x * 0.8, 0.75, z0 + 0.22 * math.cos(a)); p3 = (x * 0.5, 1.15, 1.3)
    locks.append(lock([p0, p1, p2, p3], 0.085, 70, 0.012, 0.8, 0.45))
HEAD.append(strands('swept', np.concatenate(locks), 0.0075, H_MAT, 0.7))
fly = []
for i in range(60):   # loose strands round the hairline
    a = random.uniform(-1.6, 1.6); x = 0.88 * math.sin(a); z0 = 1.66 + 0.6 * math.cos(a); p = A((x, -0.62 * math.cos(a), z0)); q = p + A((0.25 * math.sin(a) + random.uniform(-0.1, 0.1), -0.12, random.uniform(0.02, 0.2)))
    fly.append(spline([p, (p + q) / 2 + A((0, 0, 0.05)), q], 10))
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
fur('pelt', mo, 42000, 0.5, 0.0125, F1, comb, clump=0.62, clumps=900, lift=0.3, droop=0.25, wild=0.16)
fur('ruff', mo, 15000, 0.55, 0.0125, F2, comb, keep=lambda P, N: (np.abs(P[:, 0]) < 1.28) * smooth(-1.9, -1.4, P[:, 2]), clump=0.62, clumps=320, lift=0.42, droop=0.2, wild=0.16)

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

stage((0.03, 0, -0.47), 5.6, key=2800, fill=340)
shoot('magra')
