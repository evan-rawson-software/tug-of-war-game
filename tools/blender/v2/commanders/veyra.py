# Veyra Coinkeeper: a dragon who found that a market is a better hoard than a cave. Golden scales gone rust red on the crown, a crimson fan behind each
# cheek, chains of other people's coins between her horns, heavy lids, half a smile, and one more coin held up to the light: yours.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(8)
DROP = 0.55
def turned(rz, rx, ry, move):
    pv = Vector((0, 0.2, 0)); return Matrix.Translation(move) @ Matrix.Translation(pv) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-pv)
HM = turned(0.66, 0.02, -0.07, (-0.18, -0.05, -DROP)) @ Matrix.Scale(1.14, 4)

def pnt(h, d='#2a1a12', l='#fff0d0', k=1.0, var=0.4): return lambda P, N, cav, wide: worn(P, flat(P, h) * (1 - var / 2 + var * noise(P, 7, 2))[:, None], cav, wide, lin(d), lin(l), k)
def small(name, c, r, build, paint, mat, h=0.014):
    c = A(c, float); r = A((r,) * 3 if np.isscalar(r) else r, float); q = Sculpt(c - r, c + r, h); build(q, c); return q.mesh(name, paint, mat)
M_GOLD = material('gold', 0.28, 0.92, bump=0.1, bump_scale=9); GOLD = pnt('#e0a02c', '#4a2510', '#ffe9a4')
M_HORN = material('horn', 0.42, bump=0.3, bump_scale=10, spec=0.5); M_SCALE = material('scale', 0.42, bump=0.15, bump_scale=19, spec=0.5)

def rows(u, v):
    """Overlapping scales on a plane, their round ends toward +v: (height 0..1, distance in from the edge, a number for each)."""
    H = np.zeros(len(u)); E = np.zeros(len(u)); I = np.zeros(len(u)); done = np.zeros(len(u), bool)
    for r in (-1, 0, 1):       # the row before lies over the next
        k = np.floor(v) + r; s = 0.5 * (k % 2); cx = np.round(u - s) + s; dx = np.abs(u - cx); dv = v - k + 0.25; d = np.sqrt((dx / 0.56) ** 2 + (np.maximum(dv, 0) / 1.35) ** 2)
        m = (d < 1) & (dv > -0.6) & ~done; H[m] = np.clip(0.25 + 0.6 * dv, 0, 1)[m]; E[m] = (1 - d)[m]; I[m] = (np.sin(k * 12.9 + cx * 78.2) * 43758.5 % 1)[m]; done |= m
    return H, E, I

# ---------------------------------------------------------------- head: a long fine snout, high lids, a jaw like a purse
EY = A((0.45, -0.60, 1.42))
s = Sculpt((-1.5, -2.35, -1.6), (1.5, 1.4, 2.4), 0.0165)
s.add(ell((0, 0.10, 1.42), (0.70, 0.84, 0.64)), 0)
s.add(chain([(0, -0.40, 1.30), (0, -1.00, 1.12), (0, -1.55, 0.98)], [0.46, 0.35, 0.26], 10), 0.22)                             # upper snout
s.add(ell((0, -1.72, 0.99), (0.27, 0.24, 0.17)), 0.12); s.add(ell((0.14, -1.72, 1.10), (0.11, 0.17, 0.09), (0.3, 0, 0.2)), 0.08, sym=True)
s.add(chain([(0, -0.55, 1.58), (0, -1.05, 1.43), (0, -1.50, 1.20)], [0.16, 0.12, 0.09], 10), 0.14)                             # the bridge
s.add(chain([(0, -0.20, 0.72), (0, -0.95, 0.66), (0, -1.50, 0.70)], [0.38, 0.28, 0.17], 10), 0.10)                             # lower jaw
s.add(ell((0.40, -0.12, 0.96), (0.32, 0.46, 0.38), (0.25, 0, 0)), 0.2, sym=True)                                               # jaw muscle
s.add(chain([(0, -1.48, 0.60), (0, -1.56, 0.42), (0, -1.50, 0.22)], [0.12, 0.07, 0.012], 10), 0.06); s.add(chain([(0.20, -1.12, 0.52), (0.24, -1.14, 0.36), (0.25, -1.06, 0.22)], [0.09, 0.05, 0.010], 8), 0.05, sym=True)
s.cut(ell((0.17, -1.88, 1.11), (0.045, 0.085, 0.035), (0.2, 0.3, 0.6)), 0.03, sym=True)
s.push((0.40, -1.05, 1.15), (0.14, 0.42, 0.12), -0.07, sym=True)                                                               # hollow beside the bridge
LIP = [(0.0, -2.00, 0.83), (0.18, -1.92, 0.80), (0.31, -1.55, 0.82), (0.38, -1.15, 0.79), (0.50, -0.72, 0.83), (0.62, -0.42, 1.02)]      # a line that knows something
s.crease(LIP, 0.035, 0.12, sym=True, n=24); s.crease([(0.30, -1.55, 0.89), (0.38, -1.12, 0.87), (0.50, -0.72, 0.92)], 0.04, -0.035, sym=True); s.crease([(0.66, -0.45, 0.92), (0.72, -0.28, 1.04), (0.70, -0.22, 1.16)], 0.03, 0.05, sym=True, n=8)
# eyes: a heavy lid over each, a ridge above
s.push(EY + (0, -0.2, 0), (0.22, 0.2, 0.17), -0.08, sym=True); s.add(ell(EY, 0.20), 0.06, sym=True)
s.cut(ell(EY + (0.10, -0.19, -0.035), (0.20, 0.17, 0.095), (0, -0.20, 0.55)), 0.02, sym=True)
s.add(chain([(0.17, -0.92, 1.38), (0.34, -0.90, 1.53), (0.56, -0.70, 1.56), (0.72, -0.40, 1.50)], [0.03, 0.055, 0.055, 0.03], 12), 0.05, sym=True)
s.add(chain([(0.13, -1.00, 1.50), (0.36, -0.86, 1.70), (0.62, -0.50, 1.80), (0.80, -0.02, 1.98)], [0.07, 0.105, 0.10, 0.015], 14), 0.10, sym=True)
s.crease([(0.26, -0.98, 1.22), (0.45, -0.88, 1.20), (0.66, -0.58, 1.30)], 0.026, 0.05, sym=True); s.crease([(0.30, -0.98, 1.12), (0.50, -0.82, 1.10)], 0.022, 0.028, sym=True, n=6)
for k in range(4): s.add(chain([(0.62 + 0.03 * k, -0.30 + 0.17 * k, 0.74 + 0.05 * k), (0.80 + 0.04 * k, -0.22 + 0.20 * k, 0.60 + 0.06 * k)], [0.085, 0.010]), 0.05, sym=True)      # spurs along the jaw
s.add(cap((0, 0.25, 0.7), (0, 0.50, -1.4), 0.48, 0.66), 0.28)
s.rough(0.006, 5, 2, 4)

def quiet(P):   # where the scales must keep off: eyes, lips, the snout's tip
    d = near(P, EY + (0.05, -0.15, 0), (0.30, 0.34, 0.24), True) * 1.6 + line(P, LIP, 0.09, 0.4, True, 20) + smooth(-1.45, -1.70, P[:, 1]); return 1 - np.clip(d, 0, 1)
def where(P):
    """The scales' own plane: round the snout and back along the head, and round the neck and down it."""
    nk = smooth(0.62, 0.40, P[:, 2] + 0.25 * P[:, 1]); a = np.arctan2(P[:, 0], P[:, 2] - 0.75); b = np.arctan2(P[:, 0], -(P[:, 1] - 0.4)); sz = 0.215
    h = nk < 0.5; H, E, I = rows(np.where(h, a * 0.62, b * 0.62) / sz, np.where(h, P[:, 1], -P[:, 2]) / sz / 0.74); return H, E, I, nk
def belly(P): return smooth(0.44, 0.38, np.abs(P[:, 0])) * smooth(0.62, 0.50, P[:, 2]) * (P[:, 1] < 0.1)      # broad plates under the jaw and down the throat
i = np.argwhere(np.abs(s.D) < 0.10); P = (i * s.h + s.lo).astype(np.float32); H, E, I, nk = where(P); by = belly(P); f = ((P[:, 2] + 0.6 * P[:, 1]) / 0.21) % 1
s.D[tuple(i.T)] -= (0.030 * quiet(P) * (1 - by) * (1 - 0.55 * smooth(0.95, 0.70, P[:, 2])) * H * smooth(0, 0.25, E) + by * 0.03 * f * smooth(1, 0.88, f)).astype(np.float32)

def skin(P, N, cav, wide):
    H, E, I, nk = where(P); q = quiet(P); by = belly(P); top = smooth(1.15, 1.75, P[:, 2] + 0.18 * np.abs(P[:, 1]) * (P[:, 1] < 0) + 0.25 * (noise(P, 2.2, 3) - 0.5)); ax = P * (-1, 1, 1)
    c = mix(flat(P, '#d99a24'), lin('#f0bd45'), I * 0.7) * (0.80 + 0.35 * noise(P, 2.6, 4))[:, None]; c = mix(c, lin('#a5341c') * (0.75 + 0.6 * I)[:, None], 0.92 * top); c = mix(c, lin('#c4601f'), 0.6 * smooth(-1.35, -1.9, P[:, 1]))
    c = mix(c, lin('#4a1c0c'), q * (1 - by) * 0.55 * smooth(0.11, 0.0, E)); c = mix(c, lin('#ffe48a'), q * (1 - by) * 0.55 * smooth(0.5, 1, H) * smooth(0.1, 0.25, E) * smooth(0.55, 0.3, E) * (1 - 0.6 * top))
    b = flat(P, '#f3dfae') * (0.85 + 0.3 * noise(P, 4, 2))[:, None]; f = ((P[:, 2] + 0.6 * P[:, 1]) / 0.21) % 1; b = mix(b, lin('#7a4a1e'), 0.85 * smooth(0.90, 1, f)); c = mix(c, b, by)
    c = mix(c, lin('#3a0f14'), 0.85 * near(P, EY + (0.10, -0.18, -0.02), (0.27, 0.27, 0.17), True)); c = mix(c, lin('#3a1010'), 0.92 * line(P, LIP, 0.026, 0.4, True, 24, s)); c = mix(c, lin('#f2d9a0'), 0.8 * smooth(0.50, 0.30, P[:, 2]) * (P[:, 1] < -1.0))
    c = mix(c, lin('#2a0c0c'), 0.9 * near(P, (0.17, -1.90, 1.11), (0.07, 0.1, 0.06), True)); return worn(P, c, cav * 1.2, wide, lin('#3a120a'), lin('#fff0b4'), 0.9)
HEAD = [s.mesh('head', skin, M_SCALE)]

def slit(c, r, look):
    """A green eye with a slit."""
    c = A(c, float); d = A(look, float); d /= np.linalg.norm(d); bpy.ops.mesh.primitive_uv_sphere_add(segments=120, ring_count=80, radius=1); o = bpy.context.active_object; me = o.data
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); side = np.cross(d, (0, 0, 1)); side /= np.linalg.norm(side); up_ = np.cross(side, d); X, Y = V @ side, V @ up_
    R_ = np.where(V @ d > 0, np.sqrt(X * X + Y * Y), 2) / 0.74; col = mix(flat(V, '#24b56a'), lin('#c8ff7a'), smooth(0.85, 0.25, R_)); col = mix(col, lin('#06331f'), smooth(0.80, 1.0, R_)); col = mix(col, lin('#050406'), smooth(1.15, 0.85, np.sqrt((X / 0.13) ** 2 + (Y / 0.62) ** 2)))
    hl = d - 0.30 * side + 0.22 * up_; hl /= np.linalg.norm(hl); col = mix(col, np.array([1, 1, 0.94], np.float32), smooth(0.17, 0.12, np.arccos(np.clip(V @ hl, -1, 1))))
    me.vertices.foreach_set('co', (V * r + c).astype(np.float32).ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(V), 4), np.float32); q[:, :3] = col; a.data.foreach_set('color', q.ravel()); me.materials.append(M_EYE)
    for p in me.polygons: p.use_smooth = True
    return o
M_EYE = material('eye', 0.22, spec=0.3, coat=0.2, emit=0.4)
HEAD += [slit(EY * (-1, 1, 1), 0.182, (-0.62, -1, 0.02)), slit(EY, 0.182, (0.10, -1, 0.02))]
# teeth over the lip, one of them gold
M_TOOTH = material('tooth', 0.3, spec=0.6, coat=0.3); t = Sculpt((-0.7, -2.1, 0.3), (0.7, -0.4, 1.2), 0.012); g = Sculpt((-0.7, -2.1, 0.3), (0.0, -0.4, 1.2), 0.012)
for x, y, z, L in ((0.17, -1.86, 0.86, 0.20), (0.285, -1.60, 0.86, 0.13), (0.335, -1.38, 0.85, 0.11), (0.375, -1.16, 0.84, 0.13), (0.43, -0.96, 0.85, 0.10)):
    for sx in (1, -1): (g if sx < 0 and L == 0.20 else t).add(chain([(x * sx, y, z), (x * 1.05 * sx, y - 0.02, z - L * 0.6), (x * 1.02 * sx, y, z - L)], [0.052, 0.036, 0.006], 8), 0.004)
HEAD += [t.mesh('teeth', pnt('#efe2bd', '#5a3c1c', '#fffdf0'), M_TOOTH), g.mesh('goldtooth', GOLD, M_GOLD)]

# ---------------------------------------------------------------- horns, swept up and back, ringed with gold; small ones behind the brow
from scipy.spatial import cKDTree
HP = spline([(0.36, 0.05, 1.86), (0.50, 0.24, 2.16), (0.74, 0.55, 2.42), (0.92, 0.95, 2.62), (0.95, 1.20, 2.98)], 100); ht = np.linspace(0, 1, 100); hr = np.interp(ht, (0, 0.5, 1), (0.215, 0.145, 0.012)); hk = (ht * 15) % 1; hr = hr * (1 + 0.10 * (hk ** 1.5 - 0.5) * (ht < 0.9))
h_ = Sculpt((-1.3, -0.3, 1.5), (1.3, 1.6, 3.1), 0.016); h_.add(chain(HP, hr), 0, True); h_.add(chain([(0.60, 0.25, 1.72), (0.88, 0.52, 1.92), (1.08, 0.86, 2.22)], [0.13, 0.09, 0.010], 14), 0.0, True); HT = cKDTree(HP)
def horn(P, N, cav, wide):
    i = HT.query(np.abs(P) * (1, 0, 1) + P * (0, 1, 0))[1]; f = ht[i]; c = mix(flat(P, '#3a2430'), lin('#f0dcae'), smooth(0.15, 0.85, f)) * (0.75 + 0.5 * noise(P, 5, 4))[:, None]; c = mix(c, lin('#1c1012'), 0.7 * smooth(0.25, 0, hk[i]) * (f < 0.9)); return worn(P, c, cav, wide, lin('#170c0e'), lin('#fff0c8'), 0.9)
HEAD.append(h_.mesh('horns', horn, M_HORN))
def hoop(name, c, t, r, w): e = Vector(t).to_track_quat('Z', 'Y').to_euler(); return small(name, c, r + w + 0.12, lambda q, c: [q.add(torus(c + A(t) * k, r, w, e), 0.015) for k in (-0.05, 0.05)], GOLD, M_GOLD, 0.012)
for sx in (1, -1):
    for j in (30, 52): T = HP[j + 1] - HP[j]; T /= np.linalg.norm(T); HEAD.append(hoop('hoop', HP[j] * (sx, 1, 1), T * (sx, 1, 1), hr[j] + 0.01, 0.040))
# spines down the middle of the crown
sp = Sculpt((-0.4, -0.7, 1.6), (0.4, 1.4, 2.8), 0.016)
for y, z, L in ((-0.42, 1.96, 0.20), (-0.18, 2.03, 0.28), (0.10, 2.05, 0.36), (0.40, 2.00, 0.42), (0.68, 1.85, 0.42)): sp.add(chain([(0, y, z - 0.08), (0, y + 0.08, z + L * 0.55), (0, y + 0.26, z + L)], [0.10, 0.065, 0.008], 10), 0.02)
HEAD.append(sp.mesh('spines', pnt('#b23a22', '#3a0d0c', '#ffb878'), M_HORN))

# ---------------------------------------------------------------- the fans behind the cheeks: ribs with skin between
M_FAN = material('fan', 0.6, bump=0.2, bump_scale=20)
def fan(sx):
    n = 5; lo, hi = -0.75, 1.02; root = lambda a: np.stack([0.60 + 0.06 * np.cos(a), 0.18 + 0.10 * np.sin(a), 1.12 + 0.36 * np.sin(a)], -1); L = lambda a: 0.95 + 0.22 * np.cos((a - 0.25) * 1.3)
    out = lambda a: np.stack([0.86 * np.cos(a), 0.42 * np.cos(a) + 0.12, np.sin(a)], -1)
    def fn(u, v):
        a = lo + (hi - lo) * u; k = u * n; web = 1 - 0.20 * np.sin(np.pi * (k % 1)) ** 0.8; r = L(a) * web * v; p = root(a) + out(a) * r[..., None]; p[..., 1] += 0.10 * np.sin(np.pi * (k % 1)) * v; p[..., 0] *= sx; return p
    def paint(P, u, v): c = mix(flat(P, '#7a1522'), lin('#e8492c'), smooth(0.1, 0.8, v)); c = mix(c, lin('#ffb04a'), 0.8 * smooth(0.82, 0.97, v)); return c * (0.8 + 0.4 * noise(P, 5, 3))[:, None]
    r = [sheet('fan', fn, 101, 26, paint, M_FAN, 0.022)]
    for k in range(n + 1): a = lo + (hi - lo) * k / n; q = np.stack([root(a) + out(a) * L(a) * t for t in np.linspace(0, 1.10, 12)]) * (sx, 1, 1); r.append(tube('rib', q, np.linspace(0.055, 0.012, 12), M_HORN, 10, '#c9701f'))
    return r
HEAD += fan(1) + fan(-1)

# ---------------------------------------------------------------- coins
def coin(name, c, n, r, h=0.012, mark=True):
    """A gold coin at c, its face toward n: a rim, and a dragon's eye struck on it."""
    q = Sculpt((-r - 0.05, -0.12, -r - 0.05), (r + 0.05, 0.12, r + 0.05), h); q.add(inter(cap((0, -1, 0), (0, 1, 0), r), box((0, 0, 0), (r + 0.1, 0.036, r + 0.1), r=0.012)), 0); q.add(torus((0, -0.03, 0), r * 0.90, 0.026, (math.pi / 2, 0, 0)), 0.01)
    if mark: q.add(inter(cap((0, -0.06, -r * 0.42), (0, -0.02, -r * 0.42), r * 0.84), cap((0, -0.06, r * 0.42), (0, -0.02, r * 0.42), r * 0.84), box((0, -0.03, 0), (r, 0.032, r))), 0.01); q.cut(ell((0, -0.07, 0), (r * 0.12, 0.05, r * 0.36)), 0.008)
    o = q.mesh(name, GOLD, M_GOLD, clean=False); o.matrix_world = Matrix.Translation(Vector(c)) @ Vector(n).to_track_quat('-Y', 'Z').to_matrix().to_4x4(); return o
def chain_of(name, pts, r=0.024, n=60):
    """A chain: beads on a line."""
    P = spline(pts, n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = max(4, int(L[-1] / (r * 2.5))); Q = np.stack([np.interp(np.linspace(0, L[-1], k), L, P[:, i]) for i in range(3)], 1)
    V, F = [], []; a = np.linspace(0, 2 * math.pi, 8, endpoint=False); b = np.linspace(0, math.pi, 6)
    ball = A([(math.cos(x) * math.sin(y), math.sin(x) * math.sin(y), math.cos(y)) for y in b for x in a]); fc = A([(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(5) for j in range(8)])
    for i, p in enumerate(Q): V.append(p + ball * r * (1.25 if i % 2 else 0.95)); F.append(fc + 48 * i)
    V = np.concatenate(V); return raw_mesh(name, V, np.concatenate(F), np.tile(lin('#e2a838'), (len(V), 1)), M_GOLD), P
# across the brow, from horn to horn, a coin in the middle
A1 = HP[16] * (-1, 1, 1) + A((0.06, -0.20, -0.06)); B1 = HP[16] + A((-0.06, -0.20, -0.06)); bp = s.snap(A([(-0.36, -0.50, 2.0), (-0.20, -0.72, 1.86), (0, -0.84, 1.74), (0.20, -0.72, 1.86), (0.36, -0.50, 2.0)]), 0.12); o, cp = chain_of('brow', [A1, *bp, B1], 0.030); HEAD.append(o)
for k, r in ((13, 0.115), (21, 0.125), (30, 0.185), (39, 0.125), (47, 0.115)): p = cp[k]; HEAD.append(coin('bc', p + A((0, -0.09, -r * 0.80)), (0.9 * p[0], -1, 0.35), r, 0.011, r > 0.15))
# hung from the near horn's ring, with coins at the ends
for j, L, x in ((30, 0.62, 0.05), (30, 0.42, -0.10), (52, 0.50, 0.0)):
    for sx in (1, -1): a = (HP[j] + A((x + hr[j] * 0.7, -0.10, -hr[j]))) * (sx, 1, 1); o, q = chain_of('hang', [a, a + A((0.02 * sx, -0.02, -L * 0.5)), a + A((0, 0, -L))], 0.020, 20); HEAD += [o, coin('hc', q[-1] - A((0, 0, 0.12)), (-0.4, -1, 0), 0.125, 0.012, False)]
for o in HEAD: o.matrix_world = HM @ o.matrix_world

# ---------------------------------------------------------------- body: a merchant's robe, wine red, with a broad gold-worked collar
M_ROBE = material('robe', 0.8, bump=0.3, bump_scale=26, spec=0.2, sheen=0.2)
b = Sculpt((-3.0, -1.7, -4.4), (3.0, 1.9, -0.3), 0.026)
b.add(ell((0, 0.35, -3.0), (1.75, 1.10, 1.8)), 0); b.add(ell((1.72, 0.4, -2.45), (0.80, 0.82, 1.15)), 0.4, True); b.add(ell((0.5, -0.45, -2.9), (0.70, 0.60, 0.8)), 0.35, True)
for x, d in ((1.05, 0.06), (1.35, 0.05), (1.75, 0.06), (2.1, 0.05)): b.crease([(x * 0.72, -0.8, -1.9), (x, -0.95, -2.7), (x * 1.05, -0.8, -3.9)], 0.07, d, sym=True)
b.crease([(0.62, -0.95, -1.9), (0.05, -1.15, -2.9), (-0.25, -1.1, -4.0)], 0.03, 0.07)
def robe(P, N, cav, wide):
    c = flat(P, '#8a1c2e') * (0.65 + 0.7 * noise(P, 1.8, 4))[:, None]; e = np.abs(P[:, 0] - np.interp(-P[:, 2], (1.9, 2.9, 4.0), (0.62, 0.05, -0.25)) - 0.10); band = smooth(0.17, 0.155, e) * (P[:, 1] < 0); c = mix(c, lin('#d99a2c'), band); f = (P[:, 2] / 0.26) % 1; c = mix(c, lin('#6a1526'), band * smooth(0.30, 0.24, np.abs(f - 0.5) + e * 1.6)); return worn(P, c, cav * 1.4, wide, lin('#2c0812'), lin('#e8745a'), 0.9)
b.mesh('robe', robe, M_ROBE); BODY = Sculpt.__new__(Sculpt); BODY.__dict__.update(b.__dict__); BODY.D = ndimage.gaussian_filter(b.D, 2.0)
# the collar stands open round the neck
def collar(u, v):
    a = -math.pi + 2 * math.pi * u; r = 0.86 + 0.30 * v; z = -1.62 + 0.92 * v ** 0.8 * (0.42 + 0.58 * smooth(0.6, 1.7, np.abs(a))) - 0.34 * np.cos(a) * (1 - 0.3 * v); return np.stack([-0.02 + r * np.sin(a) * 1.05, 0.40 - r * np.cos(a) * 0.95, z], -1)
def cpaint(P, u, v):
    c = flat(P, '#b52a34') * (0.75 + 0.5 * noise(P, 3, 3))[:, None]; f = (u * 26) % 1; g_ = np.maximum(smooth(0.86, 0.89, v), smooth(0.70, 0.73, v) * smooth(0.79, 0.76, v)); tri = (np.abs(f - 0.5) * 2 < (v - 0.25) / 0.40) & (v < 0.66) & (v > 0.25); c = mix(c, lin('#e6ab3a'), np.maximum(g_, tri * 0.95)); return c
sheet('collar', collar, 200, 40, cpaint, M_ROBE, 0.07)
for a in (-0.92, 0.92): p = collar(A([(a + math.pi) / (2 * math.pi)]), A([0.02]))[0]; coin('clasp', p + A((0, -0.18, 0.16)), (0.35 * a, -1, 0.2), 0.24, 0.012)
# chains of coins down her front
for w, d, r, k, off in ((0.80, 0.42, 0.13, 7, 0.0), (1.10, 1.02, 0.155, 9, 0.04)):
    a = np.linspace(-1.25, 1.25, 30); P = np.stack([w * np.sin(a) + 0.06, np.full(30, -1.3), -1.78 - d * np.cos(a) ** 1.1 + 0.0], 1); P = BODY.snap(P, 0.10 + off, 30); o, q = chain_of('ch', P, 0.030, 90)
    for i in np.linspace(9, 80, k).astype(int): coin('cc', q[i] + A((0, -0.07, -r * 0.9)), (0.45 * q[i][0], -1, 0.25), r, 0.012, r > 0.14)

# ---------------------------------------------------------------- the hand and the coin it holds up
W0 = A((-1.80, -1.45, -2.35)); CO = A((-1.52, -1.80, -0.98))
q = Sculpt((-2.7, -2.4, -4.2), (-0.7, -0.8, -0.4), 0.015)
q.add(chain([(-2.10, -1.05, -4.1), (-1.98, -1.25, -3.1), W0], [0.40, 0.33, 0.24], 10), 0); q.add(ell(W0 + (0.04, -0.03, 0.36), (0.33, 0.20, 0.36), (0.1, 0.1, 0.1)), 0.16)
TIP = []
def finger(p, r0, r1):
    q.add(chain(p[:-1], np.linspace(r0, r1, len(p) - 1), 14), 0.05)
    for m in p[1:-2]: q.add(ell(m, r0 * 1.14), 0.05)
    TIP.append((p[-2], p[-1], r1))
finger([W0 + (0.24, -0.08, 0.40), (-1.30, -1.72, -1.72), (-1.24, -1.96, -1.42), (-1.38, -2.00, -1.20), (-1.44, -1.97, -1.02)], 0.125, 0.085)       # the thumb, in front of the coin
finger([W0 + (0.08, 0.02, 0.62), (-1.72, -1.52, -1.34), (-1.66, -1.52, -1.00), (-1.58, -1.60, -0.80), (-1.54, -1.68, -0.62)], 0.118, 0.080)      # behind it
finger([W0 + (-0.12, 0.02, 0.60), (-1.98, -1.55, -1.36), (-2.06, -1.62, -1.02), (-2.02, -1.74, -0.78), (-1.98, -1.86, -0.62)], 0.112, 0.075)
finger([W0 + (-0.27, 0.0, 0.46), (-2.22, -1.58, -1.56), (-2.34, -1.68, -1.28), (-2.33, -1.82, -1.08), (-2.29, -1.94, -0.94)], 0.100, 0.066)
i = np.argwhere(np.abs(q.D) < 0.08); P = (i * q.h + q.lo).astype(np.float32); hs = lambda P: rows(np.arctan2(P[:, 0] + 1.9, -(P[:, 1] + 1.2)) * 0.30 / 0.12 + P[:, 0] * 2, -P[:, 2] / 0.10); H, E, I = hs(P); q.D[tuple(i.T)] -= (0.022 * H * smooth(0, 0.25, E) * smooth(-1.35, -1.75, P[:, 2])).astype(np.float32)
def hand(P, N, cav, wide):
    H, E, I = hs(P); k = smooth(-1.25, -1.7, P[:, 2]); c = mix(flat(P, '#d99a24'), lin('#f0bd45'), I * 0.7) * (0.8 + 0.35 * noise(P, 3, 3))[:, None]; c = mix(c, lin('#4a1c0c'), 0.75 * k * smooth(0.13, 0, E)); c = mix(c, lin('#c4601f'), 0.6 * smooth(-1.3, -0.8, P[:, 2])); f = (P[:, 2] / 0.085) % 1; c = mix(c, lin('#6a2c10'), 0.6 * (1 - k) * smooth(0.80, 0.98, f)); return worn(P, c, cav * 1.3, wide, lin('#3a120a'), lin('#fff0b4'), 0.9)
q.mesh('hand', hand, M_SCALE)
cl = Sculpt((-2.7, -2.4, -1.6), (-0.7, -1.2, -0.2), 0.012)
for a, b_, r in TIP: a, b_ = A(a, float), A(b_, float); d = (b_ - a) / np.linalg.norm(b_ - a); cl.add(chain([a + d * 0.02, a + d * 0.16, b_ + d * 0.10], [r * 0.92, r * 0.66, 0.008], 8), 0.0)
cl.mesh('claws', pnt('#2c1a22', '#0c0609', '#c9a0a8'), M_HORN)
coin('held', CO, (0.28, -1, 0.12), 0.40, 0.011)
def cuff(u, v): a = 2 * math.pi * u; r = 0.40 + 0.30 * v; c = A((-1.94, -1.30, -2.72)); ax = A((-0.10, 0.18, -1.0)); return np.stack([c[0] + ax[0] * v * 1.2 + r * np.cos(a), c[1] + ax[1] * v * 1.2 + r * np.sin(a) * 0.9, c[2] + ax[2] * v * 1.6 + 0.05 * np.sin(3 * a)], -1)
sheet('cuff', cuff, 90, 30, lambda P, u, v: mix(mix(flat(P, '#8a1c2e') * (0.7 + 0.6 * noise(P, 2.5, 3))[:, None], lin('#e0a436'), smooth(0.16, 0.13, v)), lin('#e0a436'), smooth(0.03, 0.02, np.abs(v - 0.24))), M_ROBE, 0.07)
for z, r in ((-2.42, 0.285), (-2.54, 0.30)): small('bangle', (-1.86, -1.40, z), 0.45, lambda q, c, r=r: q.add(torus(c, r, 0.038, (0.15, 0.1, 0)), 0), GOLD, M_GOLD)

stage((-0.08, 0, -0.33), 5.75, key=2800, fill=380, rim2_col='#ff9a50')
shoot('veyra')
