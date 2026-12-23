# Ser Odrane: a human knight past his best years, with an empty army and one good lance left. A scarred, weathered face with a broken nose and a grey
# beard, once-fine plate full of dents with its gilding rubbed off, a tattered blue cloak over one shoulder, and the great lance, snapped, at his back.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(8)
# ---------------------------------------------------------------- head
s = Sculpt((-1.1, -1.55, -1.5), (1.1, 1.5, 2.55), 0.0145)
s.add(ell((0, 0.14, 1.55), (0.76, 0.95, 0.78)), 0)
s.add(ell((0, -0.3, 0.95), (0.6, 0.56, 0.78)), 0.28)
s.add(chain([(0.6, 0.0, 0.8), (0.58, -0.18, 0.44), (0.33, -0.66, 0.12), (0, -0.82, 0.07)], [0.17, 0.2, 0.19, 0.19], 10), 0.2, sym=True)
s.add(ell((0, -0.88, 0.12), (0.24, 0.17, 0.17)), 0.14); s.push((0, -1.05, 0.12), (0.06, 0.1, 0.1), -0.03)
s.add(ell((0.47, -0.55, 0.96), (0.2, 0.2, 0.14), (0, 0.5, 0.6)), 0.26, sym=True)          # cheekbones
s.push((0.5, -0.66, 0.62), (0.2, 0.25, 0.2), -0.09, sym=True)                               # hollow cheeks
s.add(chain([(0.09, -0.9, 1.37), (0.34, -0.9, 1.44), (0.6, -0.6, 1.35)], [0.09, 0.09, 0.05], 8), 0.2, sym=True)
s.add(ell((0, -0.7, 0.52), (0.4, 0.3, 0.27)), 0.16)
s.push((0.62, -0.45, 1.55), (0.12, 0.25, 0.22), -0.05, sym=True)                            # temples
# neck
s.add(cap((0, 0.28, 0.5), (0, 0.38, -1.2), 0.5, 0.6), 0.2); s.add(cap((0.5, 0.12, 0.55), (0.12, -0.28, -0.95), 0.12, 0.1), 0.12, sym=True); s.add(ell((0, -0.24, -0.25), (0.1, 0.12, 0.13)), 0.1)
# nose: long, with a hump where it was broken, knocked a little to one side
s.add(chain([(0, -0.88, 1.36), (0.03, -1.04, 1.18), (0.045, -1.12, 1.0), (0.01, -1.22, 0.8)], [0.085, 0.1, 0.09, 0.105], 10), 0.09)
s.add(ell((0.01, -1.24, 0.79), (0.11, 0.11, 0.095)), 0.05); s.add(ell((0.12, -1.07, 0.76), (0.075, 0.12, 0.075)), 0.05, sym=True)
s.cut(ell((0.07, -1.16, 0.69), (0.04, 0.075, 0.04), (0.5, 0, 0.3)), 0.03, sym=True)
# eyes: deep set, the lids heavy
s.push((0.31, -0.96, 1.17), (0.2, 0.2, 0.13), -0.12, sym=True); s.push((0.13, -0.98, 1.2), (0.07, 0.12, 0.1), -0.07, sym=True)
EX, EY, EZ, ER = 0.315, -0.695, 1.15, 0.155
s.add(ell((EX, EY, EZ), ER + 0.032), 0.05, sym=True)
s.add(chain([(0.145, -0.85, 1.13), (0.3, -0.905, 1.235), (0.5, -0.77, 1.16)], [0.02, 0.04, 0.03], 10), 0.045, sym=True)
s.cut(ell((EX, -0.9, 1.142), (0.15, 0.2, 0.053), (0, 0.13, 0)), 0.02, sym=True)
s.crease([(0.14, -0.88, 1.2), (0.31, -0.92, 1.295), (0.53, -0.75, 1.2)], 0.02, 0.045, sym=True)
s.crease([(0.15, -0.88, 1.06), (0.3, -0.9, 0.99), (0.48, -0.78, 1.04)], 0.022, 0.04, sym=True)
s.crease([(0.17, -0.9, 0.99), (0.33, -0.9, 0.93), (0.5, -0.76, 0.99)], 0.022, 0.026, sym=True)
for a, b, d in (((0.54, -0.76, 1.19), (0.72, -0.48, 1.27), 0.026), ((0.55, -0.75, 1.13), (0.74, -0.45, 1.12), 0.032), ((0.53, -0.76, 1.07), (0.71, -0.5, 0.98), 0.028)):
    s.crease([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.05, (a[2] + b[2]) / 2), b], 0.02, d, sym=True, n=6)
s.push((0.2, -0.98, 1.36), (0.16, 0.2, 0.07), 0.035, sym=True)                              # brows drawn down and in
for z, w, d in ((1.6, 0.44, 0.036), (1.71, 0.44, 0.036), (1.83, 0.36, 0.024)):
    s.crease([(-w, -0.62, z - 0.03), (-w * 0.4, -0.82, z + 0.015), (0, -0.85, z - 0.015), (w * 0.5, -0.8, z + 0.02), (w, -0.6, z - 0.02)], 0.022, d)
s.crease([(0.055, -1.0, 1.28), (0.08, -0.95, 1.47)], 0.018, 0.045, sym=True, n=6); s.crease([(-0.1, -1.03, 1.27), (0.1, -1.03, 1.27)], 0.018, 0.025, n=5)
# mouth: shut, level, one corner tucked
lu = [(-0.25, -0.92, 0.475), (-0.12, -1.02, 0.515), (0, -1.04, 0.5), (0.12, -1.02, 0.515), (0.25, -0.92, 0.485)]
ll = [(-0.22, -0.93, 0.43), (-0.1, -1.0, 0.4), (0, -1.02, 0.395), (0.1, -1.0, 0.4), (0.22, -0.93, 0.435)]
s.add(chain(lu, [0.02, 0.036, 0.034, 0.036, 0.02], 14), 0.05); s.add(chain(ll, [0.02, 0.042, 0.046, 0.042, 0.02], 14), 0.05)
s.crease([(-0.29, -0.9, 0.44), (-0.12, -1.04, 0.462), (0.12, -1.04, 0.462), (0.3, -0.9, 0.47)], 0.014, 0.05)
s.crease([(0.17, -1.0, 0.82), (0.33, -0.9, 0.62), (0.39, -0.82, 0.4), (0.36, -0.8, 0.26)], 0.03, 0.06, sym=True)
s.crease([(-0.16, -0.98, 0.28), (0, -1.03, 0.31), (0.16, -0.98, 0.28)], 0.035, 0.04); s.crease([(0.55, -0.6, 0.82), (0.55, -0.6, 0.6), (0.46, -0.65, 0.38)], 0.022, 0.026, sym=True)
# ears
s.add(ell((0.76, 0.1, 1.0), (0.07, 0.17, 0.27), (0.15, 0.12, 0.35)), 0.05, sym=True); s.cut(ell((0.82, 0.02, 1.03), (0.05, 0.1, 0.17), (0.15, 0.12, 0.35)), 0.03, sym=True); s.add(ell((0.78, 0.07, 0.99), (0.04, 0.06, 0.09)), 0.03, sym=True)
# an old scar down through his right brow and over the cheek
SCARS = [[(-0.26, -0.84, 1.7), (-0.33, -0.9, 1.5), (-0.39, -0.9, 1.36)], [(-0.43, -0.82, 0.98), (-0.48, -0.75, 0.84), (-0.5, -0.68, 0.66), (-0.47, -0.66, 0.54)]]
for q in SCARS: s.crease(q, 0.022, 0.045, n=14)
s.rough(0.011, 3.0, 3)
bald = lambda P: smooth(-0.40, -0.16, P[:, 1] * 0.9 + 0.30 * np.maximum(1.9 - P[:, 2], 0) - 0.22 * smooth(0.3, 0.55, np.abs(P[:, 0])) * (P[:, 2] > 1.6) + 0.12 * noise(P, 4, 2))

def beard_zone(P):   # 1 where the beard and moustache grow
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    jaw = smooth(0.42, 0.24, z - 0.6 * smooth(0.36, 0.7, x) + 0.12 * noise(P, 5, 2)) * smooth(0.28, 0.1, y) * smooth(-0.42, -0.2, z - 0.1 * (y > -0.3))
    tash = smooth(0.09, 0.04, np.abs(z - 0.6 + 0.3 * x)) * smooth(0.36, 0.28, x) * (y < -0.75)
    lips = np.maximum(line(P, lu, 0.05, 0.3), line(P, ll, 0.055, 0.3)); return np.clip(np.maximum(jaw, tash) - 1.2 * lips * (x < 0.24), 0, 1)

def skin(P, N, cav, wide):
    c = flat(P, '#a97f63') * (0.76 + 0.48 * noise(P, 2.6, 4))[:, None]; x = np.abs(P[:, 0])
    c = mix(c, lin('#a9543c'), 0.6 * near(P, (0.44, -0.8, 0.92), (0.36, 0.5, 0.26), True)); c = mix(c, lin('#a8503a'), 0.6 * near(P, (0, -1.22, 0.82), (0.22, 0.26, 0.2)))
    c = mix(c, lin('#a5583f'), 0.6 * smooth(0.72, 0.8, x)); c = mix(c, lin('#c79a70'), 0.5 * near(P, (0, -0.8, 1.75), (0.6, 0.5, 0.35)))
    c = mix(c, lin('#6d4438'), 0.6 * near(P, (0.31, -0.92, 1.13), (0.27, 0.3, 0.17), True))
    c = mix(c, lin('#6b5145'), 0.55 * smooth(-0.1, -0.7, P[:, 2]))
    c = mix(c, lin('#7a6f66'), 0.55 * np.maximum(beard_zone(P), 0)); c = mix(c, lin('#8f4f43'), 0.7 * np.maximum(line(P, lu, 0.04, 0.4), line(P, ll, 0.05, 0.4)))
    c = worn(P, c, cav * 1.4, wide * 1.2, lin('#3a1a14'), lin('#e4bd9a'), 1.0)
    
    for q in SCARS: c = mix(c, lin('#8a3f36'), 0.5 * line(P, q, 0.045, 0.6, n=14, on=s)); c = mix(c, lin('#eebfae'), 0.95 * line(P, q, 0.02, 0.5, n=14, on=s))
    sp = noise(P, 12, 2, 8); return mix(c, lin('#7c4a34'), 0.4 * smooth(0.66, 0.78, sp) * smooth(0.7, 1.4, P[:, 2]))
M_SKIN = material('skin', 0.52, sss=0.08, sss_col=(1, 0.4, 0.25), bump=0.26, bump_scale=20, spec=0.4)
ho = s.mesh('head', skin, M_SKIN); HEAD = [ho]
M_EYE = material('eye', 0.3, spec=0.25, coat=0.15, emit=0.06)
HEAD += [eye((sx * EX, EY, EZ), ER, '#4d7f9e', M_EYE, M_EYE, (0.02, -1, 0.0), 0.42, 0.52, '#d3c7b8') for sx in (1, -1)]

GREY = hair_material('grey', '#3d3834', '#8d8780', '#dcd8cf', 0.4); WHITE = hair_material('white', '#6b645d', '#cfc9be', '#f0ece2', 0.3)
def down(P): return np.stack([0.25 * P[:, 0], -0.25 - 0.3 * smooth(-0.3, -0.9, P[:, 1]), np.full(len(P), -1.0)], 1)
HEAD.append(fur('beard', ho, 30000, 0.19, 0.0055, WHITE, down, keep=lambda P, N: beard_zone(P) * (P[:, 2] < 0.52), clump=0.5, clumps=520, lift=0.22, droop=0.1, wild=0.14, m=7))
def tash(P): return np.stack([np.sign(P[:, 0]) * 0.9, np.full(len(P), -0.2), np.full(len(P), -0.75)], 1)
HEAD.append(fur('tash', ho, 5200, 0.2, 0.0055, WHITE, tash, keep=lambda P, N: beard_zone(P) * (P[:, 2] > 0.5) * (np.abs(P[:, 0]) < 0.36) * (P[:, 1] < -0.75), clump=0.6, clumps=70, lift=0.25, droop=0.1, wild=0.1, m=7))
def brows(P, N): return line(P, [(0.11, -0.98, 1.36), (0.33, -0.98, 1.47), (0.54, -0.76, 1.41)], 0.026, 0.5, True, 12, s)
HEAD.append(fur('brow', ho, 1100, 0.095, 0.0055, GREY, lambda P: np.stack([np.sign(P[:, 0]) * 1.0, np.full(len(P), -0.2), np.full(len(P), 0.25)], 1), keep=brows, clump=0.4, clumps=80, lift=0.4, droop=0.1, wild=0.16, m=6))
# hair: thin on top, swept back and hanging to the collar
def back(P): return np.stack([0.12 * P[:, 0], np.full(len(P), 1.0), 0.55 - 1.15 * smooth(-0.3, 0.6, P[:, 1]) - 0.9 * smooth(1.9, 1.2, P[:, 2])], 1)
HEAD.append(fur('scalp', ho, 46000, 0.7, 0.0052, GREY, back, keep=lambda P, N: bald(P) * (P[:, 2] > 1.02) * ((np.abs(P[:, 0]) < 0.79) | (P[:, 2] > 1.35)) * ~((np.abs(P[:, 0]) > 0.52) & (P[:, 1] < 0.12) & (P[:, 2] < 1.45)), clump=0.62, clumps=420, lift=0.03, droop=0.22, wild=0.035, m=10))
L = []
for i in range(34):
    a = random.uniform(-1, 1); sx = 1 if i % 2 else -1; y = random.uniform(-0.1, 0.8); z = 1.75 - 0.35 * random.random(); x = sx * (0.72 - 0.25 * max(0, y))
    L.append(lock([(x * 0.92, y - 0.15, z), (x * 1.1 + 0.03 * sx, y + 0.1, z - 0.5), (x * 1.18, y + 0.12 + 0.05 * a, z - 1.15), (x * (1.22 + 0.1 * a), y + 0.02, z - 1.75 - 0.25 * random.random())], 0.075, 60, 0.03, 0.4, 0.6, m=20))
HEAD.append(strands('locks', np.concatenate(L), 0.0065, GREY))
group_turn(0.42, (0, 0.2, 0), 0.05, 0.03, HEAD)
DROP = 0.42
for o in HEAD: o.matrix_world = Matrix.Translation((0, -0.1, -DROP)) @ o.matrix_world

# ---------------------------------------------------------------- plate
BODY0 = set(bpy.context.scene.objects)
LO, HI = (-3.0, -1.7, -4.0), (3.0, 1.7, 0.5)
M_STEEL = material('steel', 0.36, 0.82, bump=0.22, bump_scale=6, spec=0.6); M_GILT = material('gilt', 0.34, 0.88, bump=0.18, bump_scale=8)
def steel(seed):
    def f(P, N, cav, wide):
        c = flat(P, '#8f98a6') * (0.62 + 0.76 * noise(P, 1.9, 4, seed))[:, None]; c = mix(c, lin('#5c4a3c'), 0.55 * smooth(0.55, 0.75, noise(P, 2.7, 4, seed + 4)))   # tarnish
        c = worn(P, c, cav * 1.3, wide, lin('#1d1c24'), lin('#eef3fa'), 1.0)
        rs = np.random.RandomState(seed)
        for _ in range(34):   # scratches: bright, with a dark lip
            a = A((rs.uniform(-2.7, 0.7), -1.2, rs.uniform(-3.3, -0.9))); b = a + A((rs.uniform(-0.3, 0.3), 0, rs.uniform(-0.35, 0.1))); L_ = p.snap([a, (a + b) / 2, b]); n = np.linalg.norm(P - L_[1], axis=1) < 0.5
            if n.any(): c[n] = mix(c[n], lin('#1d1c24'), 0.5 * line(P[n], L_ + A((0.012, 0, -0.016)), 0.012, 0.6, n=6)); c[n] = mix(c[n], lin('#f4f8ff'), 0.85 * line(P[n], L_, 0.009, 0.6, n=6))
        return c
    return f
def gilt(P, N, cav, wide):   # gold leaf rubbed through to the steel
    c = flat(P, '#cf9637') * (0.75 + 0.5 * noise(P, 4, 2))[:, None]; c = mix(c, lin('#7d7f86'), 0.75 * smooth(0.55, 0.63, noise(P, 3.4, 4, 5))); return worn(P, c, cav, wide, lin('#33190c'), lin('#ffe6a6'), 1.0)
def dents(q, pts):
    for c, r, d in pts: q.push(q.snap([c])[0], r, -d)
p = Sculpt(LO, HI, 0.027); t = Sculpt(LO, HI, 0.022)     # plates, gilded trim
CH = ell((0, 0.22, -2.85), (1.72, 1.2, 1.75)); p.add(CH, 0); p.add(cap((0, -0.86, -1.75), (0, -0.98, -3.4), 0.12, 0.2), 0.3)
G = cap((0, 0.32, 0.4), (0, 0.24, -1.5), 0.6, 1.02)
gor = lambda a, b, o=0.0, w=0.05: inter(shell(cap((0, 0.32, 0.4), (0, 0.24, -1.5), 0.6 + o, 1.02 + o), w), half((0, 0.35, 1), a), half((0, -0.35, -1), -b))
p.add(gor(-0.62, -1.35), 0); p.add(gor(-1.1, -1.75, 0.07), 0); t.add(gor(-0.6, -0.7, 0.0, 0.075), 0); t.add(gor(-1.62, -1.75, 0.07, 0.08), 0)
def pauldron(sx, c, s_, haute):
    c = A(c, float); n = A((0.62 * sx, -0.08, -0.78)); n /= np.linalg.norm(n); k = c @ n; rot = (0, 0.32 * sx, 0); r = A((1.02, 0.98, 0.82)) * s_
    for i, (a, b, g) in enumerate(((-2, 0.12, 0.0), (0.06, 0.46, 0.05), (0.38, 0.8, 0.1), (0.7, 1.15, 0.13))):
        cc = c + n * (0.05 * i); e = ell(cc, r + g, rot); pl = [half(n, k + b * s_), half(-n, -(k + a * s_))]
        p.add(inter(e, *pl), 0.0); t.add(inter(shell(ell(cc, r + g + 0.02, rot), 0.06), half(n, k + b * s_ + 0.015), half(-n, -(k + (b - 0.085) * s_))), 0.0)
        for j in range(-2, 3):   # rivets
            q = cc + Matrix.Rotation(j * 0.42, 3, Vector(n)) @ Vector((0, -1.0, 0)) * r[1] + n * ((b - 0.2) * s_); q = A(q); v = q - cc; f = ell(cc, r + g, rot)[0]
            for _ in range(6): q = q - v / np.linalg.norm(v) * f(*q)
            if i: t.add(ell(q, 0.045), 0)
    if haute:   # a tall guard beside the neck
        P = [(c[0] - sx * 0.62, -0.62, c[2] + 0.42), (c[0] - sx * 0.7, -0.2, c[2] + 0.78), (c[0] - sx * 0.66, 0.35, c[2] + 0.86), (c[0] - sx * 0.55, 0.85, c[2] + 0.55)]
        for a_, b_ in zip(spline(P, 14)[:-1], spline(P, 14)[1:]):
            m_ = (a_ + b_) / 2; p.add(box(m_ - A((0, 0, 0.22)), (0.045, 0.1, 0.24), (0, -0.16 * sx, 0), 0.03), 0.03)
        t.add(chain(P, 0.055, 16), 0)
pauldron(-1, (-1.72, 0.1, -1.72), 1.0, True); pauldron(1, (1.72, 0.12, -1.72), 0.95, False)
dents(p, (((-2.1, -0.8, -1.35), (0.24, 0.24, 0.2), 0.13), ((-1.45, -0.95, -1.75), (0.14, 0.14, 0.2), 0.08), ((-2.45, -0.4, -2.0), 0.2, 0.08), ((-0.7, -1.1, -2.6), (0.26, 0.3, 0.22), 0.13), ((0.45, -1.2, -2.35), (0.12, 0.2, 0.3), 0.07), ((-1.9, -0.3, -0.95), 0.18, 0.07), ((-0.45, -0.95, -1.25), 0.14, 0.05)))
CUTS = [[(-2.35, -0.6, -1.2), (-1.9, -1.0, -1.55), (-1.5, -0.95, -1.95)], [(-0.95, -1.0, -2.1), (-0.55, -1.2, -2.55), (-0.3, -1.25, -3.0)], [(-2.3, -0.75, -1.65), (-2.0, -0.95, -1.95)], [(-0.6, -0.9, -1.05), (-0.3, -1.0, -1.35)]]
for c in CUTS: p.crease(c, 0.022, 0.06, n=16)
p.rough(0.02, 1.5, 3, 3); p.mesh('plate', steel(1), M_STEEL)
# a rising sun over the heart, half its rays gone
def on(pt, lift=0.03): return p.snap([pt], lift)[0]
SC = A((-0.28, -1.2, -2.2)); hub = on(SC, 0.03); t.add(ell(hub, (0.19, 0.07, 0.19)), 0)
for i in range(12):
    a = 2 * math.pi * i / 12 + 0.13; L_ = (0.62 if i % 2 else 0.46) * (0.45 if i in (1, 2, 7) else 1); d = A((math.cos(a), 0, math.sin(a)))
    if i in (3,): continue
    t.add(chain([on(hub + d * 0.24 * 1.0), on(hub + d * (0.24 + (L_ - 0.2) * 0.5)), on(hub + d * L_)], [0.046, 0.036, 0.006], 6), 0)
t.mesh('trim', gilt, M_GILT)

# ---------------------------------------------------------------- the cloak: blue, faded, torn, over his left shoulder and bunched round the neck
M_CLOTH = material('cloth', 0.86, bump=0.35, bump_scale=34, spec=0.15, sheen=0.15)
def cloth(P, N, cav, wide):
    c = flat(P, '#1f3f7d') * (0.6 + 0.8 * noise(P, 1.6, 4, 2))[:, None]; c = mix(c, lin('#4a5f80'), 0.4 * smooth(0.5, 0.72, noise(P, 2.1, 4, 6))); c = mix(c, lin('#4b4038'), 0.6 * smooth(-2.4, -3.8, P[:, 2] + 0.8 * noise(P, 2, 3)))
    return worn(P, c, cav * 1.3, wide * 1.7, lin('#080e26'), lin('#6f97d0'), 1.0)
q = Sculpt(LO, HI, 0.027); GX, GY, GZ = np.meshgrid(*q.ax, indexing='ij', sparse=True)
body = Sculpt(LO, HI, 0.027); body.add(CH, 0); body.add(ell((1.75, 0.12, -1.85), (1.12, 1.05, 0.95), (0, 0.32, 0)), 0.45); body.add(ell((2.0, 0.2, -3.0), (0.95, 0.95, 1.4)), 0.5); body.add(ell((-1.2, 1.0, -1.7), (1.6, 0.55, 0.9)), 0.4); body.add(cap((0, 0.45, -0.7), (0, 0.4, -1.5), 0.85, 1.1), 0.5)
CL = A((0.35, -1.0, -1.28)); an = np.arctan2(GZ - CL[2] - 0.35, GX - CL[0] + 0.5); rad = np.sqrt((GX - CL[0]) ** 2 + (GZ - CL[2]) ** 2)
Pg = np.stack(np.broadcast_arrays(GX, GY, GZ), -1).reshape(-1, 3); n1 = noise(Pg, 0.9, 3, 4).reshape(q.D.shape); n2 = noise(Pg, 2.6, 4, 9).reshape(q.D.shape)
fold = np.sin(an * 11 + 7 * n1); fold = (np.sign(fold) * np.abs(fold) ** 0.8) * np.clip(rad * 0.75, 0.3, 1.35)
d = np.abs(body.D - (0.2 + 0.105 * fold + 0.1 * n1)) - 0.036
front = -((GX - 0.42) * 0.93 + (GZ + 1.3) * 0.30); back_ = -(GY - 0.35)                       # over the left shoulder; and behind the other
reg = np.minimum(front, np.maximum(back_, GZ + 0.95)) + 0.42 * (n2 - 0.5)
top = 1.12 - np.sqrt(GX ** 2 + (GY - 0.3) ** 2) - 0.5 * np.maximum(-1.0 - GZ, 0)     # open round the neck
q.D = ndimage.gaussian_filter(np.maximum(np.maximum(d, reg), top).astype(np.float32), 0.8)
for c, r in (((1.6, -1.1, -2.75), (0.11, 0.7, 0.42)), ((1.0, -1.2, -3.15), (0.09, 0.7, 0.36))):   # ragged rents
    e = ell(c, r, (0, 0.35, 0))[0](GX, GY, GZ) + 0.3 * (n2 - 0.5); q.D = np.maximum(q.D, -np.broadcast_to(e, q.D.shape)).astype(np.float32)
q.rough(0.018, 5, 2, 3); q.mesh('cloak', cloth, M_CLOTH)
sc = Sculpt((-1.7, -1.6, -1.9), (1.8, 1.6, 0.1), 0.022)      # the bunched collar: rolls of cloth
for i, (z, rr, w, th) in enumerate(((-0.62, 0.92, 0.17, 0.1), (-0.8, 1.05, 0.19, 0.02), (-1.0, 1.14, 0.17, -0.05))):
    a = np.linspace(-0.6 * math.pi, 1.32 * math.pi, 40); w_ = w * (1 + 0.25 * np.sin(a * 5 + i * 2)); 
    P = np.stack([0.02 + rr * np.cos(a) * 1.04, 0.3 + rr * 0.98 * np.sin(a) , z - 0.42 * np.clip(-np.sin(a), 0, 1) ** 1.5 + 0.05 * np.sin(a * 3 + i)], 1); sc.add(chain(P, w_), 0.05)
    for j in range(3): sc.crease(P[::3] + A((0.0, 0.0, 0.0)) + (j - 1) * A((0, 0, 0.09)), 0.03, 0.05, n=60)
sc.rough(0.03, 2.4, 3, 6); sc.rough(0.015, 6, 2, 1); sc.mesh('collar', cloth, M_CLOTH)
cl = Sculpt((0.0, -2.0, -2.0), (1.2, -0.6, -0.9), 0.012); cc = A((0.5, -1.12, -1.36))
cl.add(inter(ell(cc + A((0, 0.42, 0)), 0.56), cap(cc + A((0, -1, 0)), cc + A((0, 1, 0)), 0.25)), 0); cl.add(torus(cc + A((0, -0.05, 0)), 0.235, 0.04, (math.pi / 2, 0, 0)), 0.02)
for i in range(8): a = i * math.pi / 4; cl.add(cap(cc + A((0.07 * math.cos(a), -0.14, 0.07 * math.sin(a))), cc + A((0.17 * math.cos(a), -0.11, 0.17 * math.sin(a))), 0.024, 0.01), 0.01)
cl.mesh('clasp', gilt, M_GILT)

# ---------------------------------------------------------------- the great lance, snapped
M_WOOD = material('wood', 0.55, bump=0.35, bump_scale=9, stretch=(1, 1, 0.12))
B0, B1 = A((-1.28, 0.75, -4.0)), A((-1.72, 0.55, 1.55)); ax = B1 - B0; ax /= np.linalg.norm(ax)
w = Sculpt((-2.3, 0.1, -2.6), (-1.0, 1.2, 2.6), 0.018); w.add(cap(B0, B1, 0.36, 0.2), 0)
rnd = np.random.RandomState(3); U = np.cross(ax, (0, 1, 0)); U /= np.linalg.norm(U); W = np.cross(ax, U)
for i in range(13):
    a = i * 2.4; rr = 0.15 * math.sqrt((i + 0.5) / 13); o = B1 + (U * math.cos(a) + W * math.sin(a)) * rr; L_ = rnd.uniform(0.15, 0.75) * (1.25 if i in (3, 7) else 1)
    w.add(cap(o - ax * 0.35, o + ax * L_ + (U * math.cos(a) + W * math.sin(a)) * 0.12 * L_, 0.07, 0.006), 0.015)
for i in range(16): a = i * math.pi / 8; o = (U * math.cos(a) + W * math.sin(a)); w.crease([B1 + o * 0.2 - ax * rnd.uniform(0.3, 0.9), B1 + o * 0.19], 0.016, 0.03, n=6)
def lance(P, N, cav, wide):
    v = P - B0; h = v @ ax; a = np.arctan2(v @ W, v @ U); L_ = np.linalg.norm(B1 - B0); s_ = ((a / (2 * math.pi) + h * 0.62) % 1.0)
    pc = mix(flat(P, '#cdbb95'), lin('#2c5596'), smooth(0.0, 0.03, s_) * smooth(0.53, 0.5, s_)) * (0.7 + 0.6 * noise(P, 3, 3))[:, None]
    raw = flat(P, '#a8743f') * (0.6 + 0.8 * noise(P, 5, 3, 1, (1, 1, 0.15)))[:, None]; chip = smooth(0.62, 0.68, noise(P, 3.0, 4, 3, (1, 1, 0.5)) + 0.5 * smooth(L_ - 0.8, L_ - 0.05, h)); c = mix(pc, raw, chip)
    c = mix(c, lin('#e2b878'), 0.8 * smooth(L_ - 0.02, L_ + 0.12, h)); return worn(P, c, cav * 1.2, wide, lin('#2a160c'), lin('#ffe9c0'), 1.0)
w.mesh('lance', lance, M_WOOD)
ir = Sculpt((-2.3, 0.0, -2.6), (-0.9, 1.3, 2.6), 0.018)
for h in (3.45, 4.75):
    c = B0 + ax * h; r_ = 0.36 - 0.16 * h / 5.57; ro = tuple(Vector(ax).to_track_quat('Z', 'Y').to_euler())
    for k in (-0.07, 0, 0.07): ir.add(torus(c + ax * k, r_ + 0.01, 0.045, ro), 0.02)
ir.mesh('bands', gilt, M_GILT)
c = B0 + ax * 4.55   # a strip of the old banner tied on below the break
def rag(u, v): k = u * 1.7; return np.stack([c[0] - 0.12 - 0.42 * k ** 0.8 - 0.05 * np.sin(k * 6), c[1] - 0.3 - 0.1 * np.sin(k * 5 + v), c[2] - 0.15 - 0.55 * k ** 1.4 + (v - 0.5) * (0.34 - 0.08 * u) + 0.06 * np.sin(k * 5)], -1)
sheet('rag', rag, 90, 40, lambda P, u, v: worn(P, cloth(P, None, np.zeros(len(P)), np.zeros(len(P))), 0.4 * np.sin(u * 22), np.zeros(len(P)), lin('#0b1330'), lin('#8fb4e6')), M_CLOTH, 0.02, lambda P, u, v: (u > 0.86 + 0.12 * np.sin(v * 17)) | (np.abs(v - 0.5) > 0.5 - 0.1 * noise(P, 6, 2)))
kn = Sculpt(c - 0.5, c + 0.5, 0.016)
for k in (-0.05, 0.05): kn.add(torus(c + ax * k, 0.245, 0.055, tuple(Vector(ax).to_track_quat('Z', 'Y').to_euler())), 0.03)
kn.add(ell(c + A((-0.1, -0.25, 0)), (0.1, 0.09, 0.1)), 0.05); kn.rough(0.02, 6, 2); kn.mesh('knot', cloth, M_CLOTH)
group_turn(0.14, (0, 0.2, 0), only=[o for o in bpy.context.scene.objects if o not in BODY0])

stage((0.0, 0, -0.62), 5.6, key=2800, fill=340)
shoot('odrane')
