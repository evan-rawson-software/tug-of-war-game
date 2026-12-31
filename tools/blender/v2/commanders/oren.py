# Oren Highwater: harbor master of the Tidefolk, and in no hurry. A broad old face the green of deep water, a wide mouth that has nearly smiled since the
# last tide, long barbels for a moustache, fins for ears, barnacles where another man would have a scar. The cap and the oilskin of his office, and the
# great shell at his shoulder that he will blow when it is time and not before.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(12)
DROP = 0.60
def turned(rz, rx, ry, move):
    pv = Vector((0, 0.2, 0)); return Matrix.Translation(move) @ Matrix.Translation(pv) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-pv)
HM = turned(0.40, 0.03, -0.04, (0.05, -0.10, -DROP)) @ Matrix.Scale(1.06, 4)

def pnt(h, d='#2a1a12', l='#fff0d0', k=1.0, var=0.4): return lambda P, N, cav, wide: worn(P, flat(P, h) * (1 - var / 2 + var * noise(P, 7, 2))[:, None], cav, wide, lin(d), lin(l), k)
def small(name, c, r, build, paint, mat, h=0.014):
    c = A(c, float); r = A((r,) * 3 if np.isscalar(r) else r, float); q = Sculpt(c - r, c + r, h); build(q, c); return q.mesh(name, paint, mat)
M_GOLD = material('gold', 0.28, 0.92, bump=0.1, bump_scale=9); GOLD = pnt('#dda03a', '#4a2510', '#ffe39a')
M_SKIN = material('skin', 0.40, sss=0.06, sss_col=(0.3, 0.8, 0.7), bump=0.22, bump_scale=19, spec=0.5, coat=0.2); M_SHELL = material('shell', 0.4, bump=0.2, bump_scale=9, spec=0.5)

# ---------------------------------------------------------------- head: broad and low, eyes set wide, hardly a nose, a mouth from cheek to cheek
E = A((0.44, -0.80, 1.20))
def mouth_y(x): return -1.10 + 0.72 * x * x
def mouth_z(x): return 0.50 + 0.34 * x * x + 0.05 * x + 0.10 * np.maximum(np.abs(x) - 0.45, 0)
s = Sculpt((-1.7, -1.6, -1.6), (1.7, 1.4, 2.5), 0.0165)
s.add(ell((0, 0.14, 1.42), (0.92, 0.98, 0.86)), 0); s.add(ell((0, -0.30, 0.86), (0.88, 0.68, 0.66)), 0.3)
s.add(ell((0, -0.60, 0.48), (0.74, 0.50, 0.38)), 0.25); s.add(ell((0.60, -0.42, 0.62), (0.34, 0.36, 0.34)), 0.22, sym=True)                 # muzzle, cheeks gone heavy
s.add(ell((0, -0.72, 0.10), (0.56, 0.36, 0.26)), 0.22); s.add(ell((0, -0.30, -0.18), (0.70, 0.55, 0.36)), 0.25)                          # the chin and the bag under it
s.add(chain([(0, -0.98, 1.36), (0, -1.12, 1.12), (0, -1.18, 0.95)], [0.13, 0.14, 0.15], 8), 0.16); s.add(ell((0.12, -1.12, 0.90), (0.10, 0.11, 0.07)), 0.08, sym=True)
s.cut(ell((0.085, -1.26, 0.90), (0.026, 0.07, 0.050), (0, 0, 0.3)), 0.02, sym=True)
# eyes: heavy lids above and pouches below
s.push(E + (0, -0.22, 0.02), (0.24, 0.2, 0.17), -0.07, sym=True); s.add(ell(E, 0.255), 0.07, sym=True)
s.cut(ell(E + (0, -0.24, -0.035), (0.215, 0.20, 0.105), (0, 0.06, 0)), 0.02, sym=True)
s.add(chain([E + (-0.23, -0.14, -0.02), E + (-0.02, -0.25, 0.10), E + (0.24, -0.06, -0.01)], [0.035, 0.062, 0.04], 12), 0.05, sym=True)
s.crease([E + (-0.22, -0.14, 0.12), E + (0, -0.20, 0.24), E + (0.26, -0.02, 0.12)], 0.028, 0.055, sym=True); s.crease([E + (-0.20, -0.16, -0.15), E + (0.02, -0.18, -0.24), E + (0.24, -0.02, -0.14)], 0.026, 0.05, sym=True); s.crease([E + (-0.14, -0.16, -0.26), E + (0.04, -0.16, -0.34), E + (0.24, -0.02, -0.25)], 0.024, 0.032, sym=True)
s.add(chain([(0.13, -1.03, 1.48), (0.42, -0.98, 1.58), (0.78, -0.62, 1.50)], [0.09, 0.115, 0.08], 10), 0.13, sym=True); s.push((-0.42, -1.0, 1.62), (0.22, 0.2, 0.09), 0.06)                       # one brow a little up
s.crease([(0.05, -1.08, 1.42), (0.06, -1.02, 1.60)], 0.022, 0.035, sym=True, n=5)
# the mouth: closed, long, up at the ends; fuller below
gx = np.linspace(-0.74, 0.74, 21); M = [(x, mouth_y(x) - 0.04, mouth_z(x)) for x in gx]
s.add(chain([(x, mouth_y(x) + 0.02, mouth_z(x) + 0.075) for x in gx], 0.055 + 0.035 * np.clip(1 - (gx / 0.74) ** 2, 0, 1)), 0.08); s.add(chain([(x, mouth_y(x) + 0.02, mouth_z(x) - 0.085) for x in gx], 0.055 + 0.055 * np.clip(1 - (gx / 0.74) ** 2, 0, 1)), 0.08)
s.crease(M, 0.030, 0.13, n=30); s.push((0.82, -0.52, 0.74), (0.12, 0.14, 0.14), 0.05, sym=True); s.crease([(0.80, -0.68, 0.94), (0.88, -0.52, 0.74), (0.83, -0.50, 0.54)], 0.03, 0.055, sym=True)
s.crease([(0.20, -1.14, 0.88), (0.50, -0.98, 0.84), (0.74, -0.74, 0.86)], 0.03, 0.045, sym=True); s.crease([(-0.40, -0.98, 0.18), (0, -1.08, 0.22), (0.40, -0.98, 0.18)], 0.035, 0.035); s.crease([(-0.5, -0.72, -0.10), (0, -0.88, -0.10), (0.5, -0.72, -0.10)], 0.035, 0.045)
s.add(cap((0, 0.25, 0.5), (0, 0.42, -1.3), 0.66, 0.84), 0.25)
for k in range(3): s.crease([(0.62 + 0.04 * k, -0.42 + 0.17 * k, 0.12 - 0.03 * k), (0.80 + 0.03 * k, -0.18 + 0.17 * k, -0.10), (0.72, -0.10 + 0.12 * k, -0.42)], 0.030, 0.075, sym=True, n=8)            # gills
for x, y, z, w in ((-0.62, -0.75, 1.72, 0.05), (-0.50, -0.85, 1.78, 0.035), (0.30, -1.08, 0.72, 0.030), (-0.36, -1.0, 0.74, 0.026), (0.64, -0.72, 0.98, 0.034), (0.20, -1.0, 0.30, 0.032), (-0.70, -0.72, 0.98, 0.028)): s.add(ell(s.snap(A([(x, y, z)]))[0], w), 0.03)
s.rough(0.010, 3.4, 3); s.rough(0.005, 9, 2, 4)

def skin(P, N, cav, wide):
    n1 = noise(P, 2.4, 4); c = flat(P, '#33a07c') * (0.72 + 0.55 * n1)[:, None]; c = mix(c, lin('#1c6a74'), 0.55 * smooth(1.35, 1.9, P[:, 2] + 0.4 * (n1 - 0.5))); c = mix(c, lin('#1e6a80'), 0.6 * smooth(0.55, 1.0, np.abs(P[:, 0]) + 0.3 * P[:, 1]))
    c = mix(c, lin('#c9dcae'), 0.75 * smooth(0.52, 0.10, P[:, 2] + 0.25 * np.abs(P[:, 0]) + 0.18 * (n1 - 0.5)) * (P[:, 1] < 0.2)); c = mix(c, lin('#e08a6a'), 0.42 * near(P, (0, -1.25, 0.94), (0.24, 0.3, 0.17))); c = mix(c, lin('#d98a70'), 0.30 * near(P, (0.62, -0.72, 0.84), 0.24, True))
    d = noise(P, 5.2, 2, 6); c = mix(c, lin('#123f52'), 0.65 * smooth(0.66, 0.72, d) * smooth(0.75, 1.1, P[:, 2])); c = mix(c, lin('#8fe0c0'), 0.5 * smooth(0.30, 0.25, noise(P, 8.5, 2, 9)) * smooth(0.6, 0.9, P[:, 2]))
    c = mix(c, lin('#16384a'), 0.55 * near(P, E + (0, -0.2, 0), (0.30, 0.34, 0.20), True)); c = mix(c, lin('#7c4a52'), 0.55 * line(P, [(x, mouth_y(x), mouth_z(x) - 0.02) for x in gx], 0.10, 0.4, n=24)); c = mix(c, lin('#1c1a26'), 0.9 * line(P, M, 0.024, 0.4, n=30, on=s))
    return worn(P, c, cav * 1.5, wide * 1.2, lin('#0b2a34'), lin('#c8f4d8'), 0.95)
HEAD = [s.mesh('head', skin, M_SKIN)]
M_EYE = material('eye', 0.25, spec=0.3, coat=0.2, emit=0.10); LOOK = (0.05, -1, 0.03)
HEAD += [eye(E * (sx, 1, 1) + (0, -0.015, 0), 0.215, '#f0b32a', M_EYE, M_EYE, LOOK, 0.42, 0.60, '#e8e6d2') for sx in (1, -1)]
# barbels: two long ones from the lip, short ones under the chin
M_BARB = material('barb', 0.4, bump=0.1, bump_scale=12, spec=0.5); bq = Sculpt((-1.9, -2.0, -1.9), (1.9, -0.2, 1.2), 0.016)
for sx, w in ((-1, 0.0), (1, 0.10)):
    bq.add(chain([(0.30 * sx, -1.10, 0.74), (0.60 * sx, -1.26, 0.70), (0.98 * sx, -1.12, 0.40), (1.15 * sx, -1.14, -0.18 - w), (1.04 * sx, -1.30, -0.72 - w), (1.24 * sx, -1.34, -1.12 - w)], [0.085, 0.085, 0.075, 0.06, 0.045, 0.015], 40), 0.0)
    bq.add(chain([(0.20 * sx, -1.14, 0.76), (0.42 * sx, -1.36, 0.62), (0.62 * sx, -1.34, 0.24), (0.60 * sx, -1.38, -0.20 + w), (0.72 * sx, -1.42, -0.52 + w)], [0.07, 0.068, 0.058, 0.042, 0.012], 30), 0.0)
    bq.add(chain([(0.26 * sx, -0.96, 0.02), (0.30 * sx, -1.10, -0.28), (0.24 * sx, -1.12, -0.62 - w), (0.32 * sx, -1.14, -0.86 - w)], [0.075, 0.062, 0.045, 0.012], 24), 0.0)
bq.add(chain([(0, -1.04, 0.02), (0.02, -1.18, -0.34), (-0.05, -1.20, -0.76), (0.03, -1.22, -1.08)], [0.085, 0.072, 0.052, 0.012], 26), 0.0)
def barb(P, N, cav, wide): t = smooth(0.7, -0.9, P[:, 2]); c = mix(flat(P, '#3f9c8c'), lin('#e2c98a'), t) * (0.8 + 0.4 * noise(P, 4, 3))[:, None]; f = (P[:, 2] / 0.13 + 0.3 * noise(P, 3, 2)) % 1; c = mix(c, lin('#1d5a66'), 0.7 * smooth(0.34, 0.26, np.abs(f - 0.5)) * (1 - 0.5 * t)); return worn(P, c, cav, wide, lin('#0b2a34'), lin('#f4f6d0'), 0.9)
HEAD.append(bq.mesh('barbels', barb, M_BARB))
def band(name, c, t, r): e = Vector(t).to_track_quat('Z', 'Y').to_euler(); return small(name, c, r + 0.16, lambda q, c: [q.add(torus(c + A(t) * k, r, 0.026, e), 0.012) for k in (-0.05, 0.0, 0.05)], GOLD, M_GOLD, 0.010)
HEAD += [band('band', (-1.145, -1.15, -0.22), (0.02, -0.1, -1), 0.062), band('band', (1.145, -1.14, -0.30), (0.02, -0.1, -1), 0.062), band('band', (-0.02, -1.20, -0.58), (-0.1, -0.05, -1), 0.062)]

# ---------------------------------------------------------------- fins for ears
M_FIN = material('fin', 0.5, bump=0.15, bump_scale=20)
def fin(sx, tear):
    n = 5; lo, hi = -0.62, 0.80; root = lambda a: np.stack([0.86 + 0.02 * np.cos(a), 0.12 + 0.05 * np.sin(a), 0.98 + 0.34 * np.sin(a)], -1); L = lambda a: 0.80 + 0.16 * np.cos((a - 0.35) * 1.5); out = lambda a: np.stack([0.90 * np.cos(a), 0.34 * np.cos(a) + 0.05, np.sin(a) * 0.95], -1)
    def fn(u, v): a = lo + (hi - lo) * u; k = u * n; r = L(a) * (1 - 0.26 * np.sin(np.pi * (k % 1)) ** 0.9) * v; p = root(a) + out(a) * r[..., None]; p[..., 1] += 0.09 * np.sin(np.pi * (k % 1)) * v; p[..., 0] *= sx; return p
    def paint(P, u, v): c = mix(flat(P, '#1f6f86'), lin('#58c9b4'), smooth(0.1, 0.65, v)); c = mix(c, lin('#f0a06a'), 0.85 * smooth(0.70, 0.92, v)); return c * (0.8 + 0.4 * noise(P, 5, 3))[:, None]
    r = [sheet('fin', fn, 101, 24, paint, M_FIN, 0.022, (lambda P, u, v: (np.abs(u * n - 3.55) < 0.16 * (v - 0.45) / 0.55) & (v > 0.45)) if tear else None)]
    for k in range(n + 1): a = lo + (hi - lo) * k / n; q = np.stack([root(a) + out(a) * L(a) * t for t in np.linspace(0, 1.10, 12)]) * (sx, 1, 1); r.append(tube('ray', q, np.linspace(0.050, 0.012, 12), M_BARB, 10, '#1d6276'))
    return r
HEAD += fin(1, False) + fin(-1, True)
HEAD.append(small('earring', (-1.22, 0.10, 0.44), 0.26, lambda q, c: q.add(torus(c, 0.125, 0.028, (math.pi / 2, 0, 0.5)), 0), GOLD, M_GOLD, 0.011))
# barnacles on his temple
def barnacle(c, r):
    n = grad(c); e = Vector(n).to_track_quat('Z', 'Y').to_euler(); a = lambda k: A(c) + n * k
    def b(q, _): q.add(cap(a(-0.03), a(r * 0.75), r, r * 0.52), 0); q.cut(cap(a(r * 0.55), a(r * 1.6), r * 0.34, r * 0.42), 0.015)
    return small('barnacle', c, r * 2.2, b, pnt('#d8cfae', '#4a4034', '#fffbe4', 1.0), M_SHELL, 0.011)
def grad(p): f = lambda Q: ndimage.map_coordinates(s.D, ((A(Q) - s.lo) / s.h).T, order=1, mode='nearest'); p = A([p], float); g = A([(f(p + 0.03 * v) - f(p - 0.03 * v))[0] for v in np.eye(3)]); return g / max(np.linalg.norm(g), 1e-6)
for x, y, z, r in ((-0.74, -0.62, 1.62, 0.105), (-0.86, -0.42, 1.50, 0.085), (-0.82, -0.50, 1.36, 0.062), (-0.62, -0.80, 1.72, 0.058), (0.80, -0.55, 0.40, 0.070), (0.70, -0.70, 0.32, 0.050)): HEAD.append(barnacle(s.snap(A([(x, y, z)]))[0], r))

# ---------------------------------------------------------------- the cap of his office: navy, a short peak, a gold wave
M_CLOTH = material('cloth', 0.85, bump=0.3, bump_scale=30, spec=0.2, sheen=0.2); M_PEAK = material('peak', 0.25, coat=0.5)
q = Sculpt((-1.6, -1.6, 1.3), (1.6, 1.6, 2.9), 0.018); T = _T = (0.10, 0.05, 0)
q.add(inter(ell((0, 0.16, 1.55), (0.99, 1.08, 1.0)), box((0, 0.1, 1.98), (1.4, 1.5, 0.22), (-0.10, 0, 0))), 0); q.add(ell((0.05, 0.22, 2.24), (1.24, 1.22, 0.30), (-0.12, 0.10, 0)), 0.06)
for a in np.linspace(0, 2 * math.pi, 9)[:-1] + 0.2: q.crease([(0.05 + 0.25 * math.cos(a), 0.2 + 0.25 * math.sin(a), 2.52), (0.05 + 0.8 * math.cos(a), 0.2 + 0.8 * math.sin(a), 2.48), (0.05 + 1.2 * math.cos(a), 0.2 + 1.2 * math.sin(a), 2.25)], 0.05, 0.03 + 0.02 * math.sin(a * 3))
q.push((-0.55, -0.75, 2.36), (0.35, 0.3, 0.16), -0.09); q.rough(0.014, 2.6, 3)
def capp(P, N, cav, wide):
    z = P[:, 2] + 0.10 * P[:, 1]; c = flat(P, '#27407a') * (0.65 + 0.7 * noise(P, 2.4, 4))[:, None]; bd = smooth(2.10, 2.07, z); c = mix(c, lin('#152348'), bd); c = mix(c, lin('#d99a35'), smooth(0.032, 0.022, np.abs(z - 2.06))); c = mix(c, lin('#d99a35'), smooth(0.026, 0.016, np.abs(z - 1.82))); c = mix(c, lin('#c9d8e0'), 0.5 * smooth(0.62, 0.75, noise(P, 4, 4, 7)) * (1 - bd)); return worn(P, c, cav * 1.2, wide, lin('#0a1024'), lin('#8fb0e8'), 0.8)
CAP = [q.mesh('cap', capp, M_CLOTH)]
def peak(u, v): a = -1.12 + 2.24 * u; r = 0.98 + 0.42 * v * np.cos(a * 1.30) ** 0.7; return np.stack([r * np.sin(a) * 1.0, 0.16 - r * np.cos(a) * 1.08, 1.86 - 0.26 * v * np.cos(a * 1.2) - 0.05 * np.abs(np.sin(a))], -1)
CAP.append(sheet('peak', peak, 90, 20, lambda P, u, v: mix(flat(P, '#1a1c2c') * (0.8 + 0.5 * noise(P, 4, 2))[:, None], lin('#d99a35'), smooth(0.90, 0.93, v)), M_PEAK, 0.045))
def badge(q, c):       # a wave about to break, on a gold ground
    q.add(inter(cap(c + A((0, -1, 0)), c + A((0, 1, 0)), 0.23), box(c, (0.3, 0.045, 0.3))), 0); q.add(torus(c + A((0, -0.03, 0)), 0.215, 0.028, (math.pi / 2, 0, 0)), 0.01)
    q.add(chain([c + A(p) for p in ((-0.17, -0.05, -0.09), (-0.04, -0.05, -0.06), (0.05, -0.05, 0.05), (0.00, -0.05, 0.14), (-0.09, -0.05, 0.10), (-0.06, -0.05, 0.03))], [0.04, 0.045, 0.045, 0.036, 0.028, 0.016], 24), 0.01); q.add(chain([c + A((-0.16, -0.05, -0.15)), c + A((0.0, -0.05, -0.16)), c + A((0.16, -0.05, -0.08))], 0.028, 10), 0.01)
CAP.append(small('badge', (0, -1.00, 2.10), 0.34, badge, GOLD, M_GOLD, 0.010))
for o in CAP: o.matrix_world = Matrix.Translation((0, 0, 0.0)) @ Euler((-0.03, 0.05, 0.0)).to_matrix().to_4x4() @ o.matrix_world
for o in HEAD + CAP: o.matrix_world = HM @ o.matrix_world

# ---------------------------------------------------------------- body: an oilskin the yellow of a warning light, collar up, brass clasps
M_OIL = material('oil', 0.42, bump=0.12, bump_scale=9, spec=0.5, coat=0.25)
b = Sculpt((-3.1, -1.8, -4.4), (3.1, 1.9, -0.3), 0.026)
b.add(ell((0, 0.35, -3.0), (2.05, 1.20, 1.9)), 0); b.add(ell((2.00, 0.4, -2.45), (0.88, 0.88, 1.2)), 0.4, True); b.add(ell((0.5, -0.55, -3.1), (0.95, 0.65, 1.0)), 0.35, True)
FL = lambda z: np.interp(-z, (1.6, 2.6, 4.4), (0.30, 0.18, 0.12))
b.crease([(0.30, -1.2, -1.6), (0.18, -1.5, -2.6), (0.12, -1.5, -4.2)], 0.035, 0.12, n=20); b.push((0.50, -1.1, -2.9), (0.26, 0.4, 1.4), 0.05)
for x, z, dx, d in ((0.95, -2.0, 0.45, 0.07), (1.3, -2.3, 0.4, 0.06), (1.0, -3.0, 0.6, 0.06), (1.9, -2.5, 0.3, 0.07)): b.crease([(x, -1.0, z), (x + dx * 0.5, -1.0, z - 0.4), (x + dx, -0.8, z - 1.1)], 0.07, d, sym=True)
b.rough(0.012, 2.2, 3)
def oil(P, N, cav, wide):
    n1 = noise(P, 1.7, 4); c = flat(P, '#dc9c1e') * (0.72 + 0.5 * n1)[:, None]; c = mix(c, lin('#a8651a'), 0.6 * smooth(0.55, 0.75, noise(P, 2.6, 4, 5))); e = P[:, 0] - FL(P[:, 2]); c = mix(c, lin('#5a2f10'), 0.8 * smooth(0.03, 0.01, np.abs(np.abs(e - 0.09) - 0.0)) * ((P[:, 2] / 0.11) % 1 > 0.4) * (P[:, 1] < 0)); return worn(P, c, cav * 1.4, wide, lin('#4a240c'), lin('#ffe69a'), 0.95)
b.mesh('oilskin', oil, M_OIL); BODY = Sculpt.__new__(Sculpt); BODY.__dict__.update(b.__dict__); BODY.D = ndimage.gaussian_filter(b.D, 2.0)
def collar(u, v): a = -math.pi + 0.42 + (2 * math.pi - 0.84) * u + math.pi; r = 1.02 + 0.34 * v; z = -1.62 + 0.86 * v ** 0.85 * (0.62 + 0.38 * smooth(0.2, 1.6, np.minimum(a, 2 * math.pi - a))) - 0.30 * np.cos(a); return np.stack([0.24 + r * np.sin(a) * 1.10 - 0.22 * smooth(0.4, 1.6, np.minimum(a, 2 * math.pi - a)), 0.38 - r * np.cos(a) * 0.98, z], -1)
sheet('collar', collar, 160, 34, lambda P, u, v: mix(mix(flat(P, '#e8aa28') * (0.75 + 0.45 * noise(P, 2.6, 4))[:, None], lin('#5a2f10'), 0.8 * smooth(0.018, 0.008, np.abs(v - 0.88)) * ((u * 70) % 1 > 0.4)), lin('#24406e') * 0.8, 0.0 * v), M_OIL, 0.09)
for z in (-2.05, -2.75):        # clasps
    p = BODY.snap(A([(float(FL(z)) + 0.02, -1.7, z)]), 0.05, 30)[0]
    small('clasp', p, (0.42, 0.2, 0.2), lambda q, c: (q.add(box(c + A((-0.17, -0.02, 0)), (0.13, 0.05, 0.13), r=0.03), 0), q.add(box(c + A((0.17, -0.02, 0)), (0.13, 0.05, 0.13), r=0.03), 0), q.add(torus(c + A((0.02, -0.06, 0)), 0.115, 0.028, (math.pi / 2, 0, 0), 1.0), 0.01), q.add(cap(c + A((-0.2, -0.08, 0)), c + A((0.16, -0.10, 0)), 0.035), 0.01)), GOLD, M_GOLD, 0.012)

# ---------------------------------------------------------------- the great shell, slung on a rope at his shoulder (picture left)
def conch():
    q = Sculpt((-1.0, -0.8, -1.3), (1.0, 0.8, 1.5), 0.016); t = np.linspace(0, 1, 170); a = t * 4.6 * 2 * math.pi; r = 0.36 * (1 - t) ** 1.25 + 0.012; z = 0.10 + 1.15 * t ** 0.80; tb = 0.30 * (1 - t) ** 1.15 + 0.030
    q.add(chain(np.stack([r * np.cos(a), r * np.sin(a) * 0.9, z], 1), tb), 0.02)
    q.add(chain([(0.20, -0.05, 0.25), (0.14, -0.02, -0.35), (-0.02, 0.0, -1.0)], [0.42, 0.33, 0.07], 14), 0.10); q.add(ell((0.36, -0.16, -0.12), (0.38, 0.14, 0.66), (0.05, 0.12, 0.35)), 0.12)      # the body whorl and the flared lip
    q.cut(ell((0.28, -0.36, -0.14), (0.17, 0.26, 0.50), (0.05, 0.14, 0.2)), 0.05)
    for k in range(9): x = 0.05 + 0.70 * k; w = 0.62 - 0.02 * k; q.add(cap((0.42 * math.cos(x), 0.38 * math.sin(x), 0.36), (w * math.cos(x), w * 0.9 * math.sin(x), 0.46), 0.10, 0.012), 0.05)
    q.rough(0.008, 5, 2)
    def paint(P, N, cav, wide):
        f = (P[:, 2] / 0.16 + 0.5 * np.sin(P[:, 0] * 4) + 0.5 * noise(P, 3, 2)) % 1; c = mix(flat(P, '#f0dcc0'), lin('#c96f52'), 0.8 * smooth(0.30, 0.20, np.abs(f - 0.5))) * (0.85 + 0.3 * noise(P, 4, 3))[:, None]; ins = near(P, (0.28, -0.22, -0.14), (0.30, 0.34, 0.62)); c = mix(c, lin('#e8627a'), np.clip(ins * 2.2, 0, 1)); c = mix(c, lin('#7a1c3a'), 0.9 * np.clip(ins * 2.4 - 1.5, 0, 1)); return worn(P, c, cav * 1.4, wide, lin('#5a2a1e'), lin('#fffaec'), 0.95)
    o = q.mesh('conch', paint, M_SHELL); o.matrix_world = Matrix.Translation((-1.50, -1.45, -1.80)) @ Euler((0.10, -0.42, 0.25)).to_matrix().to_4x4() @ Matrix.Scale(1.08, 4); return o
conch()
M_ROPE = material('rope', 0.85, bump=0.3, bump_scale=30, spec=0.2)
def rope(pts, r, n=120):
    P = spline(pts, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, (0.2, 1, 0.1)); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(T, U); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for j in range(3): a = L / (r * 5.5) * 2 * math.pi + j * 2.094; tube('rope', P + r * 0.52 * (np.cos(a)[:, None] * U + np.sin(a)[:, None] * W), r * 0.62, M_ROPE, 8, ('#d8bd86', '#c4a56c', '#b8965a')[j])
rp = BODY.snap(A([(-1.30, -1.2, -1.60), (-0.85, -1.4, -2.05), (-0.30, -1.6, -2.60), (0.45, -1.6, -3.15), (1.15, -1.4, -3.70)]), 0.10, 30); rope(rp, 0.085); rope([(-1.40, -1.62, -1.45), (-1.62, -1.86, -1.66), (-1.98, -1.84, -1.76), (-2.10, -1.40, -1.66)], 0.075, 60)

stage((0.0, 0, -0.42), 5.75, key=2800, fill=400, rim_col='#8fe0ff', fill_col='#86b8e8')
shoot('oren')
