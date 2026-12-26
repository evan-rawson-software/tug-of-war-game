# Ozrith Manyskin: a demon who wears what he has beaten. His face is sewn together from other creatures' hides: his own ember red in the middle, green
# scales on one cheek, a violet shell on the other, frost over one eye, a striped beast's pelt on the crown, a spotted chin. One ram's horn, one of
# ice; two eyes that never matched; and the grin of a collector who has just seen something he wants.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(9)
DROP = 0.62
def turned(rz, rx, ry, move):
    pv = Vector((0, 0.2, 0)); return Matrix.Translation(move) @ Matrix.Translation(pv) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-pv)
HM = turned(0.27, 0.0, -0.06, (0, -0.12, -DROP)) @ Matrix.Scale(1.08, 4)

def pnt(h, d='#2a1a12', l='#fff0d0', k=1.0, var=0.4): return lambda P, N, cav, wide: worn(P, flat(P, h) * (1 - var / 2 + var * noise(P, 7, 2))[:, None], cav, wide, lin(d), lin(l), k)
def small(name, c, r, build, paint, mat, h=0.014):
    c = A(c, float); r = A((r,) * 3 if np.isscalar(r) else r, float); q = Sculpt(c - r, c + r, h); build(q, c); return q.mesh(name, paint, mat)
def grad(S, P, w=1.5):
    f = lambda Q: ndimage.map_coordinates(S.D, ((Q - S.lo) / S.h).T, order=1, mode='nearest'); e = w * S.h
    g = np.stack([f(P + e * v) - f(P - e * v) for v in np.eye(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)

# ---------------------------------------------------------------- the quilt: which hide lies where
RED, SCALE, FROST, SHELL, FUR, SPOT = range(6)
class Quilt:
    """Hides laid out round seeds (hide, place, how far it reaches). at(P) gives each point its hide, its distance to the seam and the way across it."""
    def __init__(self, seeds, warp=0.09, seed=3):
        self.lab = A([s[0] for s in seeds]); self.c = A([s[1] for s in seeds], np.float32); self.w = A([s[2] for s in seeds], np.float32); self.warp = warp; self.seed = seed
    def at(self, P):
        P = A(P, np.float32); Q = P + self.warp * 2 * np.stack([noise(P, 1.7, 2, self.seed + i) - 0.5 for i in range(3)], 1)
        n = self.lab.max() + 1; best = np.full((n, len(P)), 99.0, np.float32); U = np.zeros((n, len(P), 3), np.float32)
        for l, c, w in zip(self.lab, self.c, self.w):
            v = Q - c; d = np.linalg.norm(v, axis=1); k = d - w < best[l]; best[l][k] = (d - w)[k]; U[l][k] = (v / np.maximum(d, 1e-4)[:, None])[k]
        o = np.argsort(best, axis=0)[:3]; i = np.arange(len(P)); a, b, c = best[o[0], i], best[o[1], i], best[o[2], i]; x = U[o[0], i] - U[o[1], i]; g = np.maximum(np.linalg.norm(x, axis=1), 0.35)
        return o[0], (b - a) / g, x / g[:, None], c - a
FACE = Quilt([(RED, (0, -1.25, 0.95), 0.16), (RED, (0.05, -1.25, 1.20), 0.10), (RED, (-0.30, -1.05, 1.20), 0.14), (RED, (-0.25, -1.0, 1.58), 0.10), (RED, (0, -1.1, 0.55), 0.12), (RED, (-0.36, -1.0, 0.60), 0.14), (RED, (0.28, -1.0, 0.50), 0.08), (RED, (-0.50, -0.80, 0.78), 0.14), (RED, (0.0, -1.05, 0.10), 0.14), (RED, (-0.12, -0.98, -0.02), 0.10), (RED, (0, -0.3, -0.75), 0.1), (RED, (-1.3, 0.2, 0.95), 0.12),
              (FROST, (0.36, -1.0, 1.28), 0.13), (FROST, (0.40, -0.85, 1.72), 0.14), (FROST, (0.45, -0.3, 2.15), 0.1),
              (FUR, (-0.28, -0.60, 2.12), 0.10), (FUR, (-0.80, -0.30, 1.72), 0.10), (FUR, (-0.1, 0.4, 2.4), 0.4), (FUR, (-0.7, 0.6, 1.6), 0.3),
              (SCALE, (-0.78, -0.60, 0.72), 0.12), (SCALE, (-0.62, -0.68, 0.25), 0.12), (SCALE, (-0.85, 0.0, 0.70), 0.1), (SCALE, (-0.4, -0.2, -0.2), 0.05),
              (SHELL, (0.68, -0.68, 0.78), 0.14), (SHELL, (0.62, -0.70, 0.58), 0.10), (SHELL, (0.9, 0.1, 0.9), 0.2), (SHELL, (1.3, 0.2, 1.2), 0.2),
              (SPOT, (0.52, -0.74, 0.16), 0.13)], 0.07)

def scales(P, sz):
    """Overlapping scales on the side of the face: (height 0..1, distance in from the edge, a number for each)."""
    u = np.arctan2(P[:, 0], -(P[:, 1] - 0.1)) * 0.92 / sz; v = -P[:, 2] / sz / 0.72; H = np.zeros(len(P)); E = np.zeros(len(P)); I = np.zeros(len(P)); done = np.zeros(len(P), bool)
    for r in (-1, 0, 1):       # the row above lies over the one below
        k = np.floor(v) + r; s = 0.5 * (k % 2); cx = np.round(u - s) + s; dx = np.abs(u - cx); dv = v - k + 0.25; d = np.sqrt((dx / 0.56) ** 2 + (np.maximum(dv, 0) / 1.35) ** 2)
        m = (d < 1) & (dv > -0.6) & ~done; H[m] = np.clip(0.25 + 0.6 * dv, 0, 1)[m]; E[m] = (1 - d)[m]; I[m] = (np.sin(k * 12.9 + cx * 78.2) * 43758.5 % 1)[m]; done |= m
    return H, E, I
def cracks(P, sc, seed=0):
    """Distance to the cracks of a broken surface."""
    rs = np.random.RandomState(seed); from scipy.spatial import cKDTree
    d, _ = cKDTree(rs.uniform(-1.4, 2.8, (int(74 * sc ** 3), 3))).query(P + 0.05 * (noise(P, 5, 2)[:, None] - 0.5), k=2); return d[:, 1] - d[:, 0]

def spots(P):
    rs = np.random.RandomState(6); from scipy.spatial import cKDTree
    d, i = cKDTree(rs.uniform((0, -1.3, -0.4), (1.0, 0.0, 0.6), (260, 3))).query(P); return smooth(0.062, 0.045, d / (0.6 + 0.7 * ((i * 0.618) % 1)))

def sew(s, quilt, thick, lift, extra):
    """Lay the hides on: each with its own thickness and grain, a groove and a puckered lip along the seam."""
    i = np.argwhere(np.abs(s.D) < 0.13); P = (i * s.h + s.lo).astype(np.float32); lab, e, _, _ = quilt.at(P); h = A([thick.get(l, 0) for l in range(quilt.lab.max() + 1)], np.float32)[lab]
    k = smooth(0.0, 0.05, e); h = h * k + lift * np.exp(-((e - 0.075) / 0.035) ** 2) - 0.055 * np.exp(-(e / 0.030) ** 2) + extra(P, lab, e) * k; s.D[tuple(i.T)] -= h.astype(np.float32)

M_THREAD = material('thread', 0.7, bump=0.4, bump_scale=30, spec=0.3)
def stitch(s, obj, quilt, gap, L, r, skip, col='#efd9a4', seed=1):
    """Thick thread over every seam, one stitch every gap, a little uneven."""
    rs = np.random.RandomState(seed); V = np.empty(len(obj.data.vertices) * 3, np.float32); obj.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    lab, e, X, third = quilt.at(V); V, X = V[(e < 0.02) & (third > 0.10) & ~skip(V)], X[(e < 0.02) & (third > 0.10) & ~skip(V)]; o = rs.permutation(len(V)); V, X = V[o], X[o]; out = []; res = []
    while len(V):       # walk outwards from the last one so that the spacing stays even
        if out: d = np.linalg.norm(V - out[-1], axis=1); j = int(np.argmin(d)) if d.min() < gap * 1.6 else 0
        else: j = 0
        p, x = V[j], X[j]; out.append(p); m = np.linalg.norm(V - p, axis=1) > gap; V, X = V[m], X[m]
        n = grad(s, p[None], 3)[0]; x = x - n * (x @ n); x /= max(np.linalg.norm(x), 1e-6); y = np.cross(n, x); a = rs.normal() * 0.16 + 0.22; x = x * math.cos(a) + y * math.sin(a); l = L * rs.uniform(0.85, 1.15)
        q = s.snap(A([p - x * l, p - x * l * 0.72, p + x * l * 0.72, p + x * l]), 0.0, 8); q[1] += n * r * 0.8; q[2] += n * r * 0.8; c = s.snap(((q[1] + q[2]) / 2)[None], 0.0, 3)[0] * 0.3 + (q[1] + q[2]) * 0.35 + n * r * 0.5
        res.append(tube('st', spline([q[0] - n * r, q[1], c, q[2], q[3] - n * r], 12), r, M_THREAD, 8, col))
    return res

# ---------------------------------------------------------------- head: long, high cheekbones, a hooked nose, a strong pointed chin
EL, ER = A((-0.335, -0.80, 1.20)), A((0.335, -0.79, 1.235))       # his right eye (picture left): narrow and yellow. his left: wide, frost blue
def mouth_y(x): return -1.0 + 0.95 * x * x
def mouth_z(x): return 0.43 + 0.65 * x * x - 0.12 * x + 0.5 * np.maximum(-x - 0.2, 0) ** 1.5

s = Sculpt((-1.75, -1.6, -1.5), (1.75, 1.4, 2.75), 0.0155)
s.add(ell((0, 0.16, 1.64), (0.84, 1.0, 0.84)), 0)
s.add(ell((0, -0.28, 0.98), (0.70, 0.62, 0.80)), 0.3)
s.add(chain([(0.68, 0.05, 0.85), (0.62, -0.22, 0.40), (0.36, -0.68, 0.04), (0, -0.88, -0.05)], [0.20, 0.22, 0.20, 0.19], 10), 0.22, sym=True)
s.add(ell((0, -0.96, -0.02), (0.165, 0.18, 0.18)), 0.16); s.add(chain([(0, -1.02, -0.05), (0, -1.12, -0.17)], [0.12, 0.07]), 0.14)          # the chin juts
s.add(ell((0.52, -0.70, 0.93), (0.25, 0.20, 0.15), (0, 0.30, 0.5)), 0.13, sym=True)                                                       # cheekbones
s.add(chain([(0.05, -0.92, 1.42), (0.34, -0.95, 1.53), (0.70, -0.60, 1.50)], [0.105, 0.12, 0.08], 8), 0.16, sym=True)                     # brow bone
s.add(ell((0, -0.62, 0.50), (0.52, 0.42, 0.32)), 0.2)
s.push((0.60, -0.55, 0.52), (0.16, 0.22, 0.16), -0.07, sym=True)
s.add(cap((0, 0.3, 0.5), (0, 0.42, -1.2), 0.55, 0.74), 0.25); s.add(cap((0.55, 0.15, 0.55), (0.14, -0.35, -1.0), 0.13, 0.12), 0.18, sym=True)
# nose: a high bridge, a hook, flared wings
s.add(chain([(0, -0.90, 1.44), (0, -1.12, 1.22), (0, -1.27, 1.02), (0, -1.30, 0.86)], [0.095, 0.10, 0.105, 0.10], 12), 0.11)
s.add(ell((0.135, -1.12, 0.88), (0.115, 0.15, 0.10), (0, -0.3, 0)), 0.12, sym=True); s.cut(ell((0.095, -1.19, 0.785), (0.045, 0.09, 0.04), (0.4, 0, 0.3)), 0.035, sym=True)
s.crease([(0.10, -1.24, 1.00), (0.20, -1.14, 0.99), (0.27, -1.00, 0.90)], 0.022, 0.05, sym=True)
s.crease([(-0.10, -1.08, 1.26), (0.10, -1.08, 1.26)], 0.02, 0.022, n=5); s.crease([(-0.09, -1.02, 1.36), (0.09, -1.02, 1.36)], 0.02, 0.02, n=5)
# eyes
for E, sg, wd, op, tl in ((EL, -1, 0.205, 0.105, 0.16), (ER, 1, 0.200, 0.140, 0.02)):
    m = lambda x, y, z: (E[0] + x * sg, y, E[2] + z)
    s.push(m(0, -1.0, 0.02), (0.22, 0.2, 0.15), -0.11); s.add(ell(E, 0.232), 0.06)
    s.add(chain([m(-0.20, -0.95, -0.02 - tl * 0.35), m(-0.02, -1.03, op * 1.02 + 0.03), m(0.21, -0.86, 0.05 + tl * 0.4)], [0.03, 0.05, 0.035], 10), 0.05)
    s.cut(ell(m(0, -1.03, 0), (wd, 0.21, op), (0, -sg * tl, 0)), 0.02)
    s.crease([m(-0.2, -0.99, 0.07 - tl * 0.3), m(0, -1.05, op + 0.105), m(0.23, -0.84, 0.12 + tl * 0.3)], 0.022, 0.05)
    s.crease([m(-0.19, -0.98, -0.10), m(0, -1.0, -op - 0.075), m(0.20, -0.86, -0.07)], 0.025, 0.045); s.crease([m(-0.13, -0.99, -0.19), m(0.04, -0.97, -op - 0.15), m(0.2, -0.86, -0.15)], 0.02, 0.025)
# brows: one down hard, one up
s.add(chain([(-0.08, -1.06, 1.365), (-0.30, -1.09, 1.47), (-0.60, -0.84, 1.66)], [0.075, 0.09, 0.04], 10), 0.07)
s.add(chain([(0.10, -1.03, 1.47), (0.32, -1.00, 1.65), (0.62, -0.74, 1.62)], [0.05, 0.06, 0.035], 10), 0.12)
s.crease([(0.05, -1.04, 1.36), (0.06, -0.98, 1.60)], 0.024, 0.045, n=5); s.crease([(-0.05, -1.04, 1.34), (-0.07, -0.98, 1.54)], 0.024, 0.045, n=5)
for z, d in ((1.84, 0.03), (1.97, 0.022)): s.crease([(0.04, -0.86, z - 0.04), (0.35, -0.80, z + 0.05), (0.66, -0.52, z - 0.02)], 0.024, d)
# the grin, up on the picture's left
gx = np.linspace(-0.55, 0.47, 16); u_ = (gx + 0.04) / 0.52; gz = mouth_z(gx); op = 0.012 + 0.125 * np.clip(1 - np.abs(u_) ** 2.2, 0, 1) ** 0.65 * (1 - 0.25 * u_)
up = [(x, mouth_y(x) - 0.02, z + o + 0.03) for x, z, o in zip(gx, gz, op)]; dn = [(x, mouth_y(x) - 0.005, z - o - 0.03) for x, z, o in zip(gx, gz, op)]
lr = 0.040 + 0.030 * np.clip(1 - np.abs(u_) ** 3, 0, 1); s.add(chain(up, lr), 0.06); s.add(chain(dn, lr * 1.2), 0.06)
for dy in (-0.14, 0.0, 0.12, 0.24, 0.34): s.cut(chain([(x * (1 - 0.25 * max(dy, 0)), mouth_y(x) + dy, z) for x, z in zip(gx, gz)], op), 0.02)
s.push((-0.63, -0.70, mouth_z(-0.55) + 0.04), (0.08, 0.14, 0.11), -0.05); s.push((-0.66, -0.66, mouth_z(-0.55) + 0.19), (0.12, 0.15, 0.10), 0.07)
s.crease([(-0.24, -1.08, 0.97), (-0.46, -0.98, 0.90), (-0.66, -0.74, 0.80), (-0.70, -0.62, 0.60)], 0.034, 0.06); s.crease([(0.24, -1.08, 0.97), (0.44, -0.95, 0.80), (0.60, -0.78, 0.56), (0.56, -0.78, 0.36)], 0.034, 0.075)
s.crease([(0.015, -1.13, 0.06), (0.0, -1.14, -0.10)], 0.022, 0.03, n=6)
for a, b in (((-0.17, -1.05, 0.10), (-0.24, -0.98, -0.08)), ((0.17, -1.05, 0.10), (0.22, -0.98, -0.06))): s.crease([a, tuple((A(a) + A(b)) / 2 + (0.03 * np.sign(a[0]), 0, 0)), b], 0.018, 0.022, n=6)
s.crease([(-0.22, -1.03, 0.16), (0, -1.09, 0.20), (0.22, -1.03, 0.15)], 0.030, 0.02)
# ears: a long one hung with rings, its edge bitten; a small torn one
s.add(chain([(-0.76, 0.10, 1.02), (-1.12, 0.10, 1.00), (-1.62, 0.22, 0.80)], [0.15, 0.17, 0.02], 12), 0.07); s.cut(chain([(-0.86, -0.06, 1.04), (-1.12, -0.08, 1.02), (-1.45, 0.06, 0.89)], [0.08, 0.095, 0.03], 8), 0.04)
s.cut(cap((-1.30, -0.3, 1.11), (-1.34, 0.6, 1.13), 0.075), 0.02)
s.add(chain([(0.78, 0.12, 1.06), (1.08, 0.2, 1.22), (1.45, 0.4, 1.46)], [0.15, 0.16, 0.02], 10), 0.07); s.cut(chain([(0.9, -0.03, 1.14), (1.1, 0.02, 1.25), (1.32, 0.2, 1.38)], [0.08, 0.085, 0.03], 8), 0.04)
for x0, x1, z, d in ((-0.62, -0.30, 1.72, 0.024), (-0.50, -0.14, 1.64, 0.020)): s.crease([(x0, -0.72, z + 0.06), ((x0 + x1) / 2, -0.90, z), (x1, -0.96, z - 0.05)], 0.018, d)
for a, b in (((-0.55, -0.90, 1.24), (-0.70, -0.70, 1.33)), ((-0.56, -0.90, 1.17), (-0.72, -0.68, 1.18)), ((-0.54, -0.90, 1.10), (-0.68, -0.72, 1.03))): s.crease([a, tuple((A(a) + A(b)) / 2 - (0, 0.03, 0)), b], 0.017, 0.030, n=5)
s.crease([(-0.36, -1.02, 0.94), (-0.52, -0.90, 0.98), (-0.64, -0.75, 1.02)], 0.020, 0.025); s.crease([(-0.14, -1.16, 1.02), (-0.18, -1.10, 1.14)], 0.018, 0.022, n=5)
for k in range(6): x = -0.27 + 0.10 * k; s.crease([(x, -1.10, mouth_z(x) + 0.27), (x * 1.05, -1.08, mouth_z(x) + 0.36)], 0.013, 0.016, n=5)
for x, z, w in ((-0.40, 0.92, 0.030), (-0.30, 0.87, 0.022), (0.10, 1.10, 0.026), (-0.10, 0.02, 0.024), (0.10, -0.06, 0.028), (0.06, 0.09, 0.018), (-0.46, 1.62, 0.026), (-0.12, 1.62, 0.024), (-0.22, 1.72, 0.018)): q = s.snap(A([(x, -1.15, z)]))[0]; s.add(ell(q, w), 0.03)
s.rough(0.010, 3.2, 3); s.rough(0.007, 9, 2, 4)

def quiet(P):   # where the grain must keep off: eyes and lips
    d = np.minimum(near(P, EL + (0, -0.2, 0), (0.27, 0.4, 0.17)), 1) + near(P, ER + (0, -0.2, 0), (0.27, 0.4, 0.2)); return 1 - np.clip(np.maximum(d * 1.6, line(P, [(x, mouth_y(x), z) for x, z in zip(gx, gz)], 0.17, 0.25)), 0, 1)
def plates(P): return (P[:, 2] * 0.92 + 0.55 * np.abs(P[:, 0]) + 0.10 * np.sin(P[:, 1] * 5)) / 0.27
def grain(P, lab, e):
    h = np.zeros(len(P)); q = quiet(P)
    m = lab == SCALE; H, E, _ = scales(P[m], 0.155); h[m] = q[m] * (0.045 * H * smooth(0, 0.25, E) + 0.0)
    m = lab == SHELL; f = plates(P[m]) % 1; h[m] = q[m] * (0.055 * (1 - f) ** 1.0 * smooth(0, 0.10, f) - 0.0)
    m = lab == FROST; c = cracks(P[m], 1.7, 2); h[m] = q[m] * 0.020 * (smooth(0.0, 0.05, c) - 1)
    m = lab == SPOT; h[m] = 0.022 * q[m] * spots(P[m]); return h
sew(s, FACE, {RED: 0.0, SCALE: 0.018, FROST: 0.012, SHELL: 0.04, FUR: 0.0, SPOT: 0.014}, 0.020, grain)

def skin(P, N, cav, wide):
    lab, e, _, _ = FACE.at(P); q = quiet(P); n1 = noise(P, 2.6, 4); c = np.zeros((len(P), 3), np.float32); w = np.clip(wide, 0, 1)
    m = lab == RED; p = P[m]; a = flat(p, '#c23a1c') * (0.70 + 0.60 * n1[m])[:, None]; a = mix(a, lin('#ef7a2a'), 0.55 * near(p, (0, -1.28, 1.0), (0.22, 0.4, 0.40))); a = mix(a, lin('#6e1518'), 0.5 * smooth(0.5, 0.75, noise(p, 1.9, 3, 9))); a = mix(a, lin('#e8662a'), 0.4 * near(p, (-0.45, -0.9, 0.95), 0.3)); a = mix(a, lin('#7c1a18'), 0.55 * smooth(0.52, 0.66, noise(p, 6.5, 3, 12))); a = mix(a, lin('#f59a4a'), 0.40 * smooth(0.60, 0.74, noise(p, 9, 2, 15))); a = mix(a, lin('#4c0e14'), 0.6 * smooth(0.66, 0.74, noise(p, 15, 2, 18))); a = mix(a, lin('#5a1018'), 0.55 * smooth(0.0, -0.6, p[:, 2]))
    c[m] = worn(p, a, cav[m] * 1.5, w[m] * 1.2, lin('#3a0a10'), lin('#ffab62'), 1.0)
    m = lab == SCALE; p = P[m]; H, E, I = scales(p, 0.155); a = mix(flat(p, '#5c7a24'), lin('#a9b82e'), I * 0.8); a = a * (0.75 + 0.5 * n1[m])[:, None]; k = q[m]; a = mix(a, lin('#1c2c12'), k * 0.85 * smooth(0.16, 0.0, E)); a = mix(a, lin('#e2ea78'), k * 0.65 * smooth(0.5, 1.0, H) * smooth(0.10, 0.25, E) * smooth(0.55, 0.30, E))
    c[m] = worn(p, a, cav[m] * 0.8, w[m], lin('#1a2610'), lin('#e6ee8a'), 1.0)
    m = lab == FROST; p = P[m]; ck = cracks(p, 1.7, 2); a = flat(p, '#7fbfd6') * (0.80 + 0.45 * n1[m])[:, None]; a = mix(a, lin('#dff8ff'), 0.6 * smooth(0.50, 0.72, noise(p, 4, 4, 5))); a = mix(a, lin('#eefcff'), 0.55 * smooth(1.75, 2.2, p[:, 2])); a = mix(a, lin('#f6feff'), 0.7 * smooth(0.60, 0.70, noise(p, 13, 3, 21))); a = mix(a, lin('#3f86b4'), 0.45 * smooth(0.55, 0.7, noise(p, 5, 3, 24))); a = mix(a, lin('#1f5f8c'), 0.85 * q[m] * smooth(0.035, 0.0, ck)); c[m] = worn(p, a, cav[m] * 1.4, w[m], lin('#123a5e'), lin('#f4feff'), 1.0)
    m = lab == SHELL; p = P[m]; f = plates(p) % 1; a = flat(p, '#5a45a0') * (0.75 + 0.5 * n1[m])[:, None]; a = mix(a, lin('#c5b8ff'), q[m] * 0.75 * smooth(0.40, 0.06, f)); a = mix(a, lin('#1a1038'), q[m] * 0.85 * np.maximum(smooth(0.07, 0.0, f), smooth(0.90, 1.0, f))); c[m] = worn(p, a, cav[m], w[m], lin('#150c30'), lin('#dcd2ff'), 0.9)
    m = lab == FUR; c[m] = flat(P[m], '#6b4a28') * (0.6 + 0.6 * n1[m])[:, None]
    m = lab == SPOT; p = P[m]; a = flat(p, '#c4486e') * (0.8 + 0.4 * n1[m])[:, None]; a = mix(a, lin('#5a1436'), 0.9 * spots(p)); c[m] = worn(p, a, cav[m] * 1.4, w[m], lin('#4a1230'), lin('#ffc0d0'), 1.0)
    # eyes in dark rings, the lips, the inside of the mouth, the seam
    c = mix(c, lin('#2a0a12'), 0.85 * near(P, EL + (0, -0.2, -0.01), (0.33, 0.4, 0.20))); c = mix(c, lin('#0e2c4c'), 0.75 * near(P, ER + (0, -0.2, 0), (0.33, 0.4, 0.23)))
    lip = np.maximum(line(P, up, 0.050, 0.4), line(P, dn, 0.062, 0.4)); c = mix(c, lin('#4a0f1a'), 0.85 * lip)
    ins = (P[:, 1] > mouth_y(P[:, 0]) + 0.05) & (np.abs(P[:, 0] + 0.05) < 0.6) & (P[:, 1] < 0.2) & (N[:, 1] > -0.3) & (np.abs(P[:, 2] - mouth_z(P[:, 0])) < 0.19); c = mix(c, lin('#230609'), ins * 0.96)
    seam = smooth(0.034, 0.012, e) * (1 - ins); return mix(c, lin('#1a0a0c'), 0.9 * seam)

M_SKIN = material('skin', 0.52, sss=0.05, sss_col=(0.9, 0.4, 0.2), bump=0.25, bump_scale=19, spec=0.45)
face = s.mesh('head', skin, M_SKIN); HEAD = [face]
def off(V): return (np.linalg.norm((V - EL) * (1, 0.6, 1.25), axis=1) < 0.235) | (np.linalg.norm((V - ER) * (1, 0.6, 1.2), axis=1) < 0.255) | (line(V, [(x, mouth_y(x), z) for x, z in zip(gx, gz)], 0.14, 0.05) > 0.5) | (V[:, 1] > 0.5) | (V[:, 2] < -1.1)
HEAD += stitch(s, face, FACE, 0.150, 0.115, 0.0275, off)

# ---------------------------------------------------------------- eyes
def eye2(c, r, iris, rim, look, size, pupil, slit, white, mat):
    """As eye() in the kit, with a slit pupil if wanted."""
    c = A(c, float); d = A(look, float); d /= np.linalg.norm(d); bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=1); o = bpy.context.active_object; me = o.data
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); side = np.cross(d, (0, 0, 1)); side /= np.linalg.norm(side); up_ = np.cross(side, d); X, Y = V @ side, V @ up_
    R_ = np.where(V @ d > 0, np.sqrt(X * X + Y * Y), 2) / size; an = np.arctan2(Y, X); rays = 0.7 + 0.6 * noise(np.stack([np.cos(an) * 3, np.sin(an) * 3, R_], 1), 3.0, 2)
    col = mix(flat(V, white), lin('#4a1a1a'), 0.6 * smooth(1.2, 2.2, R_)); ic = mix(flat(V, rim), lin(iris), smooth(1.0, 0.60, R_)) * rays[:, None]; ic = mix(ic, np.clip(lin(iris) * 1.6 + 0.12, 0, 1), 0.75 * smooth(0.75, 0.35, R_)); ic = mix(ic, lin(rim) * 0.25, smooth(0.84, 1.0, R_))
    pr = np.sqrt((X / slit) ** 2 + (Y / (1.0 if slit == 1 else 2.1)) ** 2) / size if slit != 1 else R_; ic = mix(ic, lin('#060305'), smooth(pupil + 0.05, pupil - 0.05, pr)); col = mix(col, ic, smooth(1.05, 0.97, R_))
    hl = d - 0.24 * side * np.sign(-side[0] or 1) * -1 + 0.26 * up_; hl /= np.linalg.norm(hl); col = mix(col, np.array([1, 0.98, 0.94], np.float32), smooth(0.15, 0.10, np.arccos(np.clip(V @ hl, -1, 1))))
    me.vertices.foreach_set('co', (V * r + c).astype(np.float32).ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(V), 4), np.float32); q[:, :3] = col; a.data.foreach_set('color', q.ravel()); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o
M_EYE = material('eye', 0.22, spec=0.3, coat=0.2, emit=0.55)
LOOK = (-0.16, -1, 0.0)       # a glance back at whoever holds the card
HEAD += [eye2(EL + (0, -0.005, 0), 0.206, '#ffd42a', '#e06a0c', LOOK, 0.64, 0.42, 0.42, '#5a2216', M_EYE), eye2(ER + (0, -0.005, 0), 0.208, '#6fe6ff', '#1a62b8', LOOK, 0.60, 0.36, 1, '#e4eef2', M_EYE)]
def halo(name, r_, col, k):
    """A soft bloom, added over whatever is behind it; it looks along -Y."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; nt.nodes.clear()
    tc = N('ShaderNodeTexCoord'); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(tc.outputs['Object'], ln.inputs[0]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'
    mr.inputs['From Min'].default_value = r_; mr.inputs['From Max'].default_value = 0.0; mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = k; L(ln.outputs['Value'], mr.inputs['Value'])
    e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(col), 1); L(mr.outputs[0], e.inputs[1]); t = N('ShaderNodeBsdfTransparent'); a = N('ShaderNodeAddShader'); L(e.outputs[0], a.inputs[0]); L(t.outputs[0], a.inputs[1])
    o = N('ShaderNodeOutputMaterial'); L(a.outputs[0], o.inputs['Surface']); x = r_
    ob = raw_mesh(name, [(-x, 0, -x), (x, 0, -x), (x, 0, x), (-x, 0, x)], [(0, 1, 2, 3)], np.ones((4, 3)), m); ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False; return ob
HALO = [(halo('haloL', 0.30, '#ffb02a', 0.16), EL), (halo('haloR', 0.30, '#7fe6ff', 0.14), ER)]

# ---------------------------------------------------------------- teeth: from as many mouths as the hides
M_TOOTH = material('tooth', 0.3, bump=0.08, bump_scale=20, spec=0.6, sss=0.1, coat=0.3); M_GOLD = material('gold', 0.28, 0.92, bump=0.1, bump_scale=9)
TOOTH = pnt('#d9c491', '#4a3018', '#fff8e2', 0.9); GOLD = pnt('#dc9c36', '#4a2510', '#ffe39a')
t = Sculpt((-0.85, -1.5, 0.0), (0.85, -0.3, 1.3), 0.012); t2 = Sculpt((-0.85, -1.5, 0.0), (0.85, -0.3, 1.3), 0.012)
O = lambda x: float(np.interp(x, gx, op))
for x, kind in ((-0.50, 'p'), (-0.40, 'f'), (-0.285, 's'), (-0.17, 'gold'), (-0.05, 's'), (0.065, 's'), (0.17, 'p'), (0.27, 'f'), (0.37, 'p')):
    z = float(mouth_z(x)); o = O(x); y = mouth_y(x) + 0.07; tt = t2 if kind == 'gold' else t
    if kind in 's gold': tt.add(box((x, y, z + o * 0.55 + 0.03), (0.050, 0.04, 0.085), (0.1, 0.12 * math.sin(x * 40), 1.5 * x), 0.03), 0.004)
    else: L_ = {'p': 0.16, 'f': 0.27}[kind]; tt.add(chain([(x, y, z + o + 0.05), (x, y - 0.02, z + o + 0.05 - L_ * 0.55), (x + 0.01, y - 0.01, z + o + 0.05 - L_)], [0.055, 0.045, 0.008], 8), 0.004)
for x, kind in ((-0.44, 'p'), (-0.33, 's'), (-0.22, 'p'), (-0.11, 's'), (0.10, 'p'), (0.205, 's'), (0.31, 'p')):       # one missing below
    z = float(mouth_z(x)); o = O(x); y = mouth_y(x) + 0.09
    if kind == 's': t.add(box((x, y, z - o * 0.75 - 0.01), (0.045, 0.04, 0.06), (-0.1, 0.1 * math.sin(x * 30), 1.5 * x), 0.028), 0.004)
    else: t.add(chain([(x, y, z - o - 0.05), (x, y - 0.02, z - o + 0.03), (x, y, z - o + 0.13)], [0.05, 0.042, 0.008], 8), 0.004)
t.add(chain([(0.41, -0.90, mouth_z(0.41) - 0.06), (0.45, -1.02, mouth_z(0.41) + 0.10), (0.47, -1.00, mouth_z(0.41) + 0.30)], [0.075, 0.07, 0.010], 12), 0.02)      # a boar's tusk that isn't his
HEAD += [t.mesh('teeth', TOOTH, M_TOOTH), t2.mesh('goldtooth', GOLD, M_GOLD)]

# ---------------------------------------------------------------- the beast's crown, striped
def swept(P): return np.stack([-0.55 * np.ones(len(P)) * (P[:, 0] < -0.2) - 0.05, 0.35 + 0.65 * smooth(-0.9, 0.2, P[:, 1]), 1.0 - 0.9 * smooth(-0.3, 0.7, P[:, 1])], 1)
def stripe(P): return smooth(0.42, 0.56, np.abs(((P[:, 0] * 1.0 + 0.55 * P[:, 1] + 0.35 * noise(P, 2.5, 2, 3)) / 0.30) % 1 - 0.5) * 2)
def on(l): return lambda P, N: (lambda q: (q[0] == l) * smooth(0.02, 0.05, q[1]))(FACE.at(P))
F_TAN = hair_material('tan', '#7a4e22', '#d9a960', '#f4dcaa', 0.2, rough=0.55, spec=0.25); F_DARK = hair_material('dark', '#2c1810', '#7a4a2a', rough=0.55, spec=0.25)
HEAD += [fur('crown', face, 30000, 0.29, 0.0085, F_TAN, swept, keep=lambda P, N: on(FUR)(P, N) * (1 - stripe(P)), clump=0.62, clumps=420, lift=0.42, droop=0.10, wild=0.10, m=8),
         fur('crown2', face, 15000, 0.29, 0.0085, F_DARK, swept, keep=lambda P, N: on(FUR)(P, N) * stripe(P), clump=0.62, clumps=240, lift=0.42, droop=0.10, wild=0.10, m=8)]
F_BROW = hair_material('brow', '#160807', '#5a2014', rough=0.5, spec=0.25); bl = []
for i in range(26):       # a black brow like a drawn line, whiskers on the end
    k = i / 25; p = s.snap(A([spline([(-0.08, -1.10, 1.40), (-0.30, -1.14, 1.51), (-0.60, -0.88, 1.70)], 26)[i]]), 0.0)[0]; q = p + A((-0.16 - 0.10 * k, -0.05, 0.08 + 0.12 * k)); bl.append(lock([p, (p + q) / 2 + A((0, -0.05, 0.03)), q], 0.042, 26, 0.008, 0.3, 1, m=9))
gl = []      # a pointed beard, bound in gold
for i in range(9): x = -0.12 + 0.03 * i; gl.append(lock([(x, -1.08, -0.12), (x * 0.8, -1.26, -0.28), (x * 0.25, -1.30, -0.52), (x * 0.5 + 0.02, -1.26, -0.86)], 0.055, 60, 0.02, 0.25, 1, m=18))
HEAD.append(strands('beard', np.concatenate(gl), 0.0085 * (1.6 if QUICK else 1), hair_material('beard', '#1a0907', '#6e2414', '#c4541e', 0.12), 0.3)); HEAD.append(small('ringb', (0.0, -1.30, -0.50), 0.18, lambda q, c: [q.add(torus(c + A((0, 0, k)), 0.075, 0.030, (0.1, 0, 0)), 0.01) for k in (-0.04, 0.04)], GOLD, M_GOLD, 0.01))
HEAD.append(strands('brow', np.concatenate(bl), 0.0065 * (1.6 if QUICK else 1), F_BROW, 0.3))

# ---------------------------------------------------------------- horns
M_HORN = material('horn', 0.42, bump=0.35, bump_scale=10, spec=0.5)
cam_l, cam_f = A((-0.90, 0.42, 0)), A((-0.40, -0.90, 0))
hc = A((-1.08, 0.34, 1.68)); an = np.radians(np.linspace(118, -205, 40)); rr = np.linspace(0.57, 0.26, 40)
sp = [(-0.42, 0.02, 1.86), (-0.60, 0.13, 2.07)] + [tuple(hc + r * (math.cos(a) * cam_l + math.sin(a) * A((0, 0, 1))) + cam_f * (0.45 * i / 39)) for i, (a, r) in enumerate(zip(an, rr))]
HP = spline(sp, 150); ht = np.linspace(0, 1, 150); hr = np.interp(ht, (0, 0.12, 0.6, 1), (0.25, 0.27, 0.19, 0.02)); hk = (ht ** 0.85 * 21) % 1; hr = hr * (1 + 0.13 * (hk ** 1.5 - 0.5) * (ht < 0.93))
h_ = Sculpt((-2.3, -0.75, 0.6), (-0.2, 1.1, 2.75), 0.016); h_.add(chain(HP, hr), 0); h_.rough(0.010, 6, 2)
from scipy.spatial import cKDTree
HT = cKDTree(HP)
def horn(P, N, cav, wide):
    i = HT.query(P)[1]; f = ht[i]; c = mix(flat(P, '#54403c'), lin('#c98a4e'), smooth(0.45, 1.0, f)); c = c * (0.65 + 0.7 * noise(P, 5, 4))[:, None]; c = mix(c, lin('#1c1012'), 0.85 * smooth(0.28, 0.0, hk[i]) * (f < 0.93)); return worn(P, c, cav * 1.3, wide, lin('#170c0e'), lin('#e8c59a'), 0.9)
HEAD.append(h_.mesh('ram', horn, M_HORN))
M_ICE = material('ice', 0.12, spec=0.8, coat=0.5, emit=0.16)
def crystal(a, b, r, sides=6, seed=0, waist=0.78, foot=0.9):
    """A shard from a to b, flat faces, each a little different."""
    rs = np.random.RandomState(seed); a, b = A(a, float), A(b, float); T = (b - a) / np.linalg.norm(b - a); U = np.cross(T, (0.3, 1, 0.2)); U /= np.linalg.norm(U); W = np.cross(T, U); an = np.linspace(0, 2 * math.pi, sides, endpoint=False) + rs.rand() * 2 + rs.uniform(-0.2, 0.2, sides)
    ring = lambda k, w: [a + (b - a) * (k + 0.05 * rs.normal() * (0 < k < 1)) + r * w * (math.cos(x) * U + math.sin(x) * W) for x in an]
    R0, R1 = ring(0, foot), ring(waist, 0.86); V, F, C = [], [], []
    for i in range(sides):
        j = (i + 1) % sides; k = rs.uniform(0.65, 1.2); lo, hi, tip = lin('#2f86c4') * k, lin('#84dcf8') * k, np.clip(lin('#e8fcff') * k, 0, 1)
        n = len(V); V += [R0[i], R0[j], R1[j], R1[i]]; C += [lo, lo, hi, hi]; F += [(n, n + 1, n + 2), (n, n + 2, n + 3)]; n = len(V); V += [R1[i], R1[j], b]; C += [hi, hi, tip]; F += [(n, n + 1, n + 2)]
    return raw_mesh('ice', V, F, np.clip(A(C), 0, 1), M_ICE, False)
for i, (a, b, r, w) in enumerate((((0.48, -0.10, 1.95), (0.88, -0.12, 2.46), 0.26, 0.80), ((0.74, -0.10, 2.24), (1.14, -0.05, 2.72), 0.185, 0.55), ((0.62, 0.05, 2.2), (1.42, 0.10, 2.40), 0.15, 0.6), ((0.44, -0.18, 2.05), (0.50, -0.30, 2.54), 0.13, 0.6), ((0.60, -0.28, 1.95), (0.98, -0.50, 2.26), 0.11, 0.6), ((0.66, 0.02, 1.95), (1.16, 0.08, 2.16), 0.12, 0.6), ((0.28, -0.30, 2.12), (0.20, -0.44, 2.44), 0.085, 0.6))): HEAD.append(crystal(a, b, r, 6, i + 2, w))
for i, x in enumerate((0.16, 0.25, 0.345, 0.44, 0.53, 0.62)):       # icicles for a brow
    p = s.snap(A([(x, -1.12 + 0.6 * max(x - 0.3, 0), 1.50 + 0.24 * math.sin(min(x / 0.42, 1.25) * 1.57))]), -0.02)[0]; HEAD.append(crystal(p, p + A((0.09 + 0.10 * x, -0.09, 0.13 + 0.05 * (i % 2))), 0.052, 5, i + 20, 0.5))

M_BONE = material('bone', 0.5, bump=0.12, bump_scale=14, sss=0.08); BONE = pnt('#dccba0', '#47301c', '#fffbe8')
for j, (x, y, z) in enumerate(((-1.12, 0.0, 0.87), (-1.30, 0.06, 0.82), (-1.45, 0.12, 0.80))): HEAD.append(small(f'er{j}', (x, y, z - 0.07), 0.2, lambda q, c, j=j: q.add(torus(c, 0.105 - 0.015 * j, 0.024, (math.pi / 2, 0, 0.5)), 0), GOLD, M_GOLD, 0.011))
for o in HEAD: o.matrix_world = HM @ o.matrix_world
for o, E in HALO: o.location = HM @ Vector(E + (0, -0.17, 0)) + Vector((0, -0.7, 0.024))

# ---------------------------------------------------------------- body: a coat sewn from hides, a great collar of pelts
b = Sculpt((-3.0, -1.6, -4.4), (3.0, 1.9, -0.5), 0.028)
b.add(ell((0, 0.35, -3.0), (1.95, 1.15, 1.9)), 0); b.add(ell((1.95, 0.4, -2.5), (0.85, 0.85, 1.2)), 0.4, True); b.add(ell((0.6, -0.45, -2.9), (0.75, 0.62, 0.7)), 0.35, True); base = b.D.copy()
COAT = Quilt([(0, (-0.1, -0.9, -2.1), 0.1), (0, (1.1, -0.7, -3.3), 0.1), (1, (-0.95, -0.8, -2.75), 0.15), (2, (0.75, -0.9, -2.5), 0.12), (3, (-0.1, -1.1, -3.2), 0.1), (0, (-1.6, -0.5, -3.5), 0.1), (4, (1.7, -0.3, -2.5), 0.2)], 0.14, 8)
sew(b, COAT, {1: 0.03, 2: 0.02, 3: 0.04}, 0.03, lambda P, lab, e: 0.03 * (noise(P, 4, 3) - 0.5) + (lab == 1) * 0.04 * scales(P, 0.22)[0])
def coat(P, N, cav, wide):
    lab, e, _, _ = COAT.at(P); c = A([lin(h) for h in ('#8a2a18', '#5f6e26', '#3f6f86', '#a35f2a', '#4a3a7a')])[lab] * (0.55 + 0.9 * noise(P, 2.0, 4))[:, None]; H, E, I = scales(P, 0.22); m = lab == 1; c = mix(c, lin('#1c2610'), m * 0.7 * smooth(0.2, 0, E)); m = lab == 3; c = mix(c, lin('#2a130a'), m * 0.8 * smooth(0.55, 0.62, noise(P, 5, 2, 7)))
    c = mix(c, lin('#170a0a'), 0.9 * smooth(0.045, 0.015, e)); return worn(P, c, cav * 1.3, wide, lin('#1a0b0a'), lin('#f0a868'), 0.9)
M_HIDE = material('hide', 0.72, bump=0.5, bump_scale=8, spec=0.3); body = b.mesh('coat', coat, M_HIDE)
st_ = stitch(b, body, COAT, 0.22, 0.15, 0.034, lambda V: (V[:, 1] > -0.1) | (V[:, 2] > -1.5) | (V[:, 2] < -3.5), seed=4)

m = Sculpt((-3.1, -1.8, -3.4), (3.1, 2.0, 0.3), 0.045)
m.add(chain([(0.0, -1.08, -1.72), (0.52, -1.00, -1.55), (1.0, -0.62, -1.18), (0.95, 0.3, -0.75), (0, 0.85, -0.45)], [0.17, 0.24, 0.36, 0.44, 0.44], 18), 0.2, True)
m.add(ell((1.75, 0.30, -1.75), (0.98, 0.95, 0.70), (0, 0.5, 0)), 0.3, True); m.add(ell((2.2, 0.35, -2.4), (0.62, 0.85, 0.95), (0, 0.1, 0)), 0.3, True)
mo = m.mesh('mantle', lambda P, N, a, b_: flat(P, '#2a1512'), material('furcore', 0.95, color='#241210'))
def comb(P):
    x = np.abs(P[:, 0]); nk = near_neck(P)[:, None]; sg = np.sign(P[:, 0]); d = np.stack([sg * (0.35 + 0.25 * x), -0.35 - 0.2 * (P[:, 1] < 0), np.full(len(P), -0.8)], 1); r = np.stack([sg * (0.25 + 0.55 * np.minimum(x, 1)), np.full(len(P), -0.45), np.full(len(P), -0.45)], 1); return d * (1 - nk) + r * nk
def near_neck(P): return smooth(1.50, 1.25, np.abs(P[:, 0]) + 0.10 * np.sin(P[:, 2] * 9)) 
def st2(P): return smooth(0.35, 0.55, np.abs(((P[:, 2] * 0.8 - 0.55 * P[:, 0] + 0.3 * noise(P, 1.8, 2, 3)) / 0.46) % 1 - 0.5) * 2)
F_EMB = hair_material('ember', '#4e120c', '#c4451c', '#f49440', 0.13, rough=0.55, spec=0.25); F_SLATE = hair_material('slate', '#262a44', '#6f7cab', '#c9d4f4', 0.18, rough=0.55, spec=0.25)
fur('ruff', mo, 30000, 0.48, 0.0135, F_EMB, comb, keep=lambda P, N: near_neck(P), clump=0.66, clumps=520, lift=0.42, droop=0.22, wild=0.15, m=8)
fur('peltL', mo, 26000, 0.50, 0.0130, F_TAN, comb, keep=lambda P, N: (1 - near_neck(P)) * (P[:, 0] < 0) * (1 - st2(P)), clump=0.62, clumps=560, lift=0.30, droop=0.25, wild=0.14)
fur('peltL2', mo, 13000, 0.50, 0.0130, F_DARK, comb, keep=lambda P, N: (1 - near_neck(P)) * (P[:, 0] < 0) * st2(P), clump=0.62, clumps=300, lift=0.30, droop=0.25, wild=0.14)
fur('peltR', mo, 26000, 0.56, 0.0130, F_SLATE, comb, keep=lambda P, N: (1 - near_neck(P)) * (P[:, 0] > 0), clump=0.66, clumps=520, lift=0.30, droop=0.25, wild=0.16)

# ---------------------------------------------------------------- trophies
def skull(q, c):       # some horned beast's, long in the snout, facing -Y
    f = lambda x, y, z: c + A((x, y, z))
    q.add(ell(f(0, 0.10, 0.08), (0.30, 0.34, 0.27)), 0); q.add(chain([f(0, -0.12, 0.02), f(0, -0.34, -0.12), f(0, -0.52, -0.24)], [0.19, 0.145, 0.105], 8), 0.10); q.add(chain([f(0.10, -0.20, 0.16), f(0.25, -0.12, 0.17), f(0.31, 0.05, 0.02)], [0.05, 0.06, 0.05], 8), 0.05, False)
    q.add(chain([f(-0.10, -0.20, 0.16), f(-0.25, -0.12, 0.17), f(-0.31, 0.05, 0.02)], [0.05, 0.06, 0.05], 8), 0.05)
    for sx in (1, -1):
        q.cut(ell(f(0.165 * sx, -0.22, 0.06), (0.085, 0.13, 0.075), (0, 0.3 * sx, 0)), 0.02); q.cut(ell(f(0.045 * sx, -0.62, -0.21), (0.03, 0.09, 0.045)), 0.015)
        q.add(chain([f(0.20 * sx, 0.08, 0.26), f(0.42 * sx, 0.06, 0.42), f(0.44 * sx, -0.02, 0.62)], [0.075, 0.06, 0.008], 12), 0.02)
        for k in range(4): q.add(chain([f((0.135 - 0.012 * k) * sx, -0.26 - 0.075 * k, -0.17 - 0.045 * k), f((0.130 - 0.012 * k) * sx, -0.29 - 0.075 * k, -0.30 - 0.045 * k - 0.05 * (k == 3))], [0.030, 0.006]), 0.01)
    q.crease([f(0, -0.2, 0.30), f(0.02, -0.06, 0.40)], 0.012, 0.025, snap=True)
def skull_paint(P, N, cav, wide):
    c = flat(P, '#d9c69a') * (0.7 + 0.6 * noise(P, 4, 4))[:, None]; hn = smooth(0.30, 0.42, P[:, 2]) * smooth(0.12, 0.2, np.abs(P[:, 0])); c = mix(c, lin('#4a2f22'), 0.0 * hn); c = worn(P, c, cav * 1.5, wide * 1.4, lin('#2a1810'), lin('#f4e6bc'), 0.9); return mix(c, lin('#4a2c1c') * (0.6 + 0.9 * noise(P, 7, 3))[:, None], 0.9 * hn)
sk = small('skull', (0, 0, 0), (0.56, 0.74, 0.72), skull, skull_paint, M_BONE, 0.012); sk.matrix_world = Matrix.Translation((-1.52, -1.02, -1.18)) @ Euler((0.10, 0.12, -0.22)).to_matrix().to_4x4() @ Matrix.Scale(1.12, 4)

b2 = Sculpt.__new__(Sculpt); b2.__dict__.update(b.__dict__); b2.D = ndimage.gaussian_filter(base, 2.0)
a_ = np.linspace(-1.2, 1.2, 40); cp = np.stack([1.25 * np.sin(a_) + 0.02, np.full(40, -1.2), -1.98 - 0.40 * np.cos(a_) ** 1.2], 1); cp = b2.snap(cp, 0.42, 30); tube('cord', spline(cp, 90), 0.040, M_THREAD, 8, '#4a2a1a')
def fang(L, r): return lambda q, c: (q.add(chain([c + A((0, 0, L / 2)), c + A((0.01, -0.03, 0)), c + A((0.06, 0, -L / 2))], [r, r * 0.85, 0.008], 10), 0), 0)
def fangp(P, N, cav, wide): return BONE(P, N, cav, wide)
def paw(q, c):      # a shell claw
    q.add(chain([c + A((0, 0, 0.2)), c + A((-0.02, -0.04, 0.02)), c + A((0.10, -0.03, -0.24))], [0.075, 0.115, 0.008], 12), 0); q.add(chain([c + A((-0.02, -0.02, 0.05)), c + A((-0.13, -0.03, -0.05)), c + A((-0.08, -0.02, -0.19))], [0.06, 0.05, 0.006], 10), 0.03); q.add(torus(c + A((0, 0, 0.2)), 0.07, 0.022), 0)
M_SHELL = material('shell', 0.28, coat=0.5, bump=0.1, bump_scale=9)
for i, k in ((7, 'fang'), (12, 'ice'), (16, 'fang2'), (20, 'paw'), (24, 'eye'), (28, 'fang'), (32, 'ice2')):
    p = cp[i] + A((0, -0.10, 0))
    if not k in ('paw', 'eye'): small('cap', p, 0.16, lambda q, c: (q.add(cap(c - A((0, 0, 0.06)), c + A((0, 0, 0.04)), 0.098, 0.05), 0), q.add(torus(c - A((0, 0, 0.06)), 0.09, 0.022), 0.01)), GOLD, M_GOLD, 0.012)
    if k.startswith('fang'): small(k, p - (0, 0, 0.29), 0.34, fang(0.46 if k == 'fang' else 0.36, 0.080), fangp, M_BONE)
    elif k.startswith('ice'): crystal(p + A((0, 0, 0.0)), p + A((0.03, -0.03, -0.46)), 0.095, 6, i, 0.6)
    elif k == 'paw': small('claw', p - (0, 0, 0.20), 0.36, paw, pnt('#6a52b8', '#1a1038', '#d8ccff'), M_SHELL)
    else: small('disc', p - (0, 0, 0.18), 0.26, lambda q, c: (q.add(ell(c, (0.19, 0.055, 0.19)), 0), q.add(torus(c, 0.18, 0.026, (math.pi / 2, 0, 0)), 0.01), q.cut(ell(c + A((0, -0.06, 0)), (0.05, 0.05, 0.12)), 0.01)), GOLD, M_GOLD)

stage((-0.02, 0, -0.27), 5.62, key=2900, fill=400, rim=2800, rim2=1500, rim2_col='#ff8a40', fill_col='#9a90e0')
shoot('ozrith')
