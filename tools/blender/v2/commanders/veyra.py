# Veyra Coinkeeper: the dragon who runs the hoard like a bank. An old matriarch with a long muzzle and a half smile round one gold fang, looking over her
# half-moon spectacles at whatever you have brought to sell. Rings on her horns, a collar of coins on a wine red coat, and on her shoulder the newest
# clerk of the house: a hatchling coinwyrm, testing a silver coin with its teeth.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *
from scipy.spatial import cKDTree

start(12)
DROP = 1.13; q_ = 1.6 if QUICK else 1.0
def turned(rz, rx, ry, move):
    pv = Vector((0, 0.2, 0)); return Matrix.Translation(move) @ Matrix.Translation(pv) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-pv)
HM = turned(0.66, 0.09, -0.03, (-0.44, -0.10, -DROP)) @ Matrix.Scale(1.13, 4)

def pnt(h, d='#2a1a12', l='#fff0d0', k=1.0, var=0.4): return lambda P, N, cav, wide: worn(P, flat(P, h) * (1 - var / 2 + var * noise(P, 7, 2))[:, None], cav, wide, lin(d), lin(l), k)
def small(name, r, build, paint, mat, h=0.012, M=None):
    """A small thing sculpted round the origin."""
    r = (r,) * 3 if np.isscalar(r) else r; q = Sculpt(-A(r), A(r), h); build(q); o = q.mesh(name, paint, mat)
    if M is not None: o.matrix_world = M
    return o
def put(o, M, s=1.0):
    """A copy of o at M."""
    c = bpy.data.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(c); c.matrix_world = M @ Matrix.Scale(s, 4); return c
def facing(p, out, up=(0, 0, 1)):
    """A frame at p whose -Y looks along out."""
    y = -Vector(out).normalized(); x = y.cross(Vector(up)).normalized(); z = x.cross(y)
    return Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()
def grad(S, P, w=2.0):
    f = lambda Q: ndimage.map_coordinates(S.D, ((Q - S.lo) / S.h).T, order=1, mode='nearest'); e = w * S.h
    g = np.stack([f(P + e * v) - f(P - e * v) for v in np.eye(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
AWAY = Matrix.Translation((0, 60, 0))

# ---------------------------------------------------------------- scales: laid like tiles, each a little over the one behind it
class Scales:
    """Scales of about size sz on a sculpt where keep(P) > 0, their tips along comb(P). at(P): height 0..1, how far in from the edge, a number for each."""
    def __init__(self, s, sz, keep, comb, seed=1):
        i = np.argwhere(np.abs(s.D) < s.h * 0.8); P = (i * s.h + s.lo).astype(np.float32); k = keep(P) > 0.05; P = P[k]; rs = np.random.RandomState(seed); P = P[rs.permutation(len(P))]
        T = cKDTree(P); free = np.ones(len(P), bool); out = []; gap = sz * 0.80
        for j in range(len(P)):
            if free[j]: out.append(j); free[T.query_ball_point(P[j], gap)] = False
        self.S = s.snap(P[out]); self.C = comb(self.S).astype(np.float64); n = grad(s, self.S); self.C -= n * (self.C * n).sum(1, keepdims=True); self.C /= np.maximum(np.linalg.norm(self.C, axis=1, keepdims=True), 1e-6)
        self.n = n; self.X = np.cross(n, self.C); self.sz = sz; self.T = cKDTree(self.S); self.r = rs.rand(len(out))
    def at(self, P):
        _, j = self.T.query(P, k=9); v = P[:, None] - self.S[j]; a = (v * self.C[j]).sum(2) / self.sz; b = (v * self.X[j]).sum(2) / self.sz
        d = np.sqrt((b / 0.68) ** 2 + np.where(a > 0, a / 1.18, a / 0.7) ** 2); q = np.where(d < 1, a, -9); m = q.argmax(1); i = np.arange(len(P)); on = q[i, m] > -8
        return np.where(on, np.clip(0.4 + 0.55 * a[i, m], 0, 1), 0), np.where(on, 1 - d[i, m], 0), self.r[j[i, m]]
def lay(s, sc, keep, h):
    i = np.argwhere(np.abs(s.D) < 0.12); P = (i * s.h + s.lo).astype(np.float32); k = keep(P); m = k > 0.02; i, P, k = i[m], P[m], k[m]; H, E, _ = sc.at(P); s.D[tuple(i.T)] -= (k * h * H * smooth(0, 0.22, E)).astype(np.float32)

# ---------------------------------------------------------------- head
EC = A((0.405, -0.47, 1.47))
s = Sculpt((-1.75, -2.25, -2.2), (1.75, 1.55, 2.75), 0.0165)
s.add(ell((0, 0.20, 1.52), (0.62, 0.78, 0.58)), 0)
s.add(chain([(0, -0.15, 1.30), (0, -0.62, 1.13), (0, -1.15, 0.985), (0, -1.72, 0.90)], [0.49, 0.35, 0.245, 0.215], 16), 0.24)                # the long upper jaw
s.add(ell((0, -1.86, 0.92), (0.230, 0.22, 0.185)), 0.10); s.add(ell((0.125, -1.90, 1.02), (0.105, 0.15, 0.085), (0.25, 0, 0.2)), 0.07, True)       # the nose and its two proud nostrils
s.add(chain([(0, 0.05, 0.72), (0, -0.55, 0.60), (0, -1.15, 0.565), (0, -1.68, 0.60)], [0.38, 0.26, 0.175, 0.140], 14), 0.10)                     # lower jaw
s.add(ell((0, -1.66, 0.53), (0.13, 0.17, 0.12)), 0.08)
s.add(ell((0.44, -0.02, 0.90), (0.24, 0.40, 0.34), (0, 0, -0.15)), 0.20, True)                                                            # jowls
s.add(ell((0.44, -0.42, 1.12), (0.17, 0.32, 0.14), (0.12, 0, 0.15)), 0.20, True)                                                          # cheekbones
s.add(chain([(0.20, -1.25, 0.93), (0.31, -0.85, 0.93), (0.44, -0.45, 1.00), (0.52, -0.15, 1.05)], [0.10, 0.17, 0.19, 0.20], 12), 0.16, True)      # full cheeks, so that the light finds her smile
s.add(chain([(0.14, -0.84, 1.50), (0.30, -0.76, 1.74), (0.50, -0.50, 1.82), (0.70, -0.06, 1.75), (0.86, 0.32, 1.80)], [0.045, 0.085, 0.105, 0.085, 0.02], 16), 0.09, True)      # brow ridges that end in a point
s.add(chain([(0, -0.55, 1.50), (0, -0.95, 1.27), (0, -1.38, 1.13)], [0.09, 0.075, 0.05], 10), 0.13)                                          # ridge of the muzzle
s.add(chain([(0, 0.18, 1.30), (0, 0.46, 0.55), (0, 0.42, -0.30), (0.10, 0.25, -1.3), (0.16, 0.2, -2.1)], [0.50, 0.50, 0.52, 0.54, 0.56], 16), 0.22)       # neck
# eyes: big, under heavy lids
s.push(EC + (0.02, -0.18, 0), (0.24, 0.24, 0.18), -0.10, True)
s.add(ell(EC, 0.262), 0.05, True)
s.add(chain([EC + (-0.22, -0.16, -0.02), EC + (-0.06, -0.265, 0.135), EC + (0.17, -0.16, 0.155), EC + (0.27, 0.06, 0.06)], [0.028, 0.055, 0.052, 0.03], 14), 0.03, True)     # upper lid
s.add(chain([EC + (-0.21, -0.17, -0.06), EC + (-0.02, -0.25, -0.155), EC + (0.20, -0.12, -0.10)], [0.022, 0.040, 0.030], 12), 0.03, True)       # lower lid
s.cut(ell(EC + (0.0, -0.30, -0.012), (0.220, 0.27, 0.130), (0, -0.08, 0.35)), 0.014, True)
s.crease([EC + (-0.16, -0.24, -0.20), EC + (0.02, -0.25, -0.255), EC + (0.22, -0.10, -0.19)], 0.024, 0.045, True); s.crease([EC + (-0.10, -0.28, -0.28), EC + (0.06, -0.24, -0.34), EC + (0.24, -0.06, -0.27)], 0.020, 0.030, True)
s.push((-0.40, -0.66, 1.88), (0.24, 0.26, 0.10), 0.075)       # the near brow up: is that all you want for it?
# nostrils, wrinkles on the muzzle
s.cut(ell((0.170, -2.015, 1.035), (0.045, 0.085, 0.036), (0.5, 0.2, 0.55)), 0.02, True)
s.crease([(0.10, -1.76, 1.14), (0.21, -1.78, 1.06), (0.26, -1.88, 0.96)], 0.024, 0.045, True)
for y, d in ((-1.46, 0.032), (-1.32, 0.034)): s.crease([(0.02, y - 0.05, 1.22), (0.16, y, 1.16), (0.27, y + 0.10, 1.02)], 0.022, d, True)
# the mouth runs back in a long wave and turns up; more on the near side
def lip(t, sx):
    """The parting of the lips at t (0: tip of the muzzle, 1: corner)."""
    P = [(0, -2.08, 0.735), (0.17, -1.95, 0.750), (0.235, -1.68, 0.710), (0.26, -1.32, 0.775), (0.32, -0.95, 0.735), (0.43, -0.62, 0.745), (0.58, -0.36, 0.84), (0.66, -0.20, 1.03 if sx < 0 else 0.95)]
    q = spline(P, 60); return np.stack([np.interp(t, np.linspace(0, 1, 60), q[:, i]) * (sx if i == 0 else 1) for i in range(3)], -1)
LT = np.linspace(0, 1, 40); LIPS = {}
for sx in (1, -1):
    L_ = s.snap(lip(LT, sx)); LIPS[sx] = L_
    s.add(chain(L_ + (0, 0, 0.045), 0.034 * (1 - 0.8 * smooth(0.5, 1, LT))), 0.05); s.add(chain(L_ - (0, 0, 0.048), 0.030 * (1 - 0.8 * smooth(0.5, 1, LT))), 0.05)
for sx in (1, -1): L_ = s.snap(LIPS[sx]); s.cut(chain(L_, 0.024 - 0.012 * smooth(0.45, 0.8, LT)), 0.012); LIPS[sx] = L_
s.push((-0.62, -0.20, 1.22), (0.13, 0.18, 0.09), 0.05)
MOUTH = np.concatenate([LIPS[1], LIPS[-1]]); MT = cKDTree(MOUTH)
def lipd(P): return MT.query(P)[0]
def eyed(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return np.sqrt((((Q - (EC + A((0, -0.15, 0)))) / A((0.33, 0.36, 0.25))) ** 2).sum(1))
def under(P):
    """The pale underside: her lower jaw, throat and the front of her neck."""
    x = np.abs(P[:, 0] - 0.10 * smooth(0, -1.4, P[:, 2])); w = 0.03 * np.sin(P[:, 1] * 7); jaw = smooth(0.02, -0.02, P[:, 2] - np.interp(P[:, 1], (-2.05, -1.3, -0.6, -0.15), (0.66, 0.62, 0.57, 0.40)) + w) * (P[:, 1] < 0.12)
    neck = smooth(0.40, 0.34, x) * smooth(0.60, 0.50, P[:, 2]) * (P[:, 1] < 0.15); return np.maximum(jaw, neck)
def plates(P): f = np.where(P[:, 2] > 0.34, 0.0, (0.34 - P[:, 2]) / 0.215); f = f + 0.35 * np.abs(P[:, 0]); return f % 1, np.floor(f)
def keep(P):
    k = (1 - under(P)) * smooth(-1.02, -0.72, P[:, 1] + 0.25 * np.abs(P[:, 0])) * smooth(0.13, 0.20, lipd(P)) * smooth(1.0, 1.25, eyed(P)); return k * smooth(0.10, 0.2, np.linalg.norm(np.stack([np.abs(P[:, 0]) - 0.80, P[:, 1] - 0.22, P[:, 2] - 1.83], 1), axis=1))
def comb(P): h = smooth(0.35, 0.95, P[:, 2])[:, None]; return h * A((0, 1.0, 0.10)) + (1 - h) * A((0, 0.45, -1.0)) + np.stack([0.25 * np.sign(P[:, 0]) * (P[:, 1] < 0), P[:, 0] * 0, P[:, 0] * 0], 1)
s.rough(0.007, 3.2, 3)
SC = Scales(s, 0.185, keep, comb)
i_ = np.argwhere(np.abs(s.D) < 0.10); P_ = (i_ * s.h + s.lo).astype(np.float32); u_ = under(P_) * (P_[:, 2] < 0.36); s.D[tuple(i_.T)] -= (u_ * 0.070 * smooth(0.0, 0.14, plates(P_)[0]) * (0.3 + 0.7 * plates(P_)[0])).astype(np.float32)
lay(s, SC, keep, 0.060)

def skin(P, N, cav, wide):
    n1 = noise(P, 2.4, 4); k = keep(P); H, E, I = SC.at(P); un = under(P)
    c = flat(P, '#175c49') * (0.72 + 0.56 * n1)[:, None]; c = mix(c, lin('#23835a'), 0.6 * near(P, (0, -1.3, 1.15), (0.5, 0.9, 0.35))); c = mix(c, lin('#14463f'), 0.65 * smooth(0.48, 0.70, noise(P, 1.6, 3, 9)) + 0.3 * smooth(0.2, 0.8, P[:, 1]))
    c = mix(c, lin('#a8843a'), 0.60 * smooth(0.55, 0.75, noise(P, 2.0, 3, 21)) * smooth(-1.7, -0.4, P[:, 1]))                      # bronze, as if rubbed
    c = mix(c, mix(flat(P, '#1c6e54'), lin('#7f7a30'), 0.7 * (I > 0.72)), k * 0.7); c = mix(c, lin('#06201f'), k * 0.95 * smooth(0.17, 0.02, E)); c = mix(c, lin('#c0b050'), k * 0.45 * smooth(0.6, 1.0, H) * smooth(0.10, 0.2, E) * smooth(0.5, 0.3, E))
    c = mix(c, lin('#c99a3c'), 0.55 * near(P, (0.44, -0.62, 1.80), (0.38, 0.45, 0.13), True))                                  # brow ridges gone gold with age
    b = flat(P, '#dcc08a') * (0.80 + 0.40 * n1)[:, None]; f, _ = plates(P); b = mix(b, lin('#a8703c'), 0.6 * smooth(0.65, 1.0, f) * (P[:, 2] < 0.36)); b = mix(b, lin('#4a2a1c'), 0.95 * smooth(0.13, 0.04, f) * (P[:, 2] < 0.34)); c = mix(c, b, un)
    c = worn(P, c, cav * 1.3, wide * 1.1, lin('#0c2422') * (1 - un[:, None]) + lin('#4a2418') * un[:, None], lin('#c9d08a'), 0.8)
    e = eyed(P); c = mix(c, lin('#0e2a2e'), 0.80 * smooth(0.95, 0.72, e)); c = mix(c, lin('#0a0c12'), 0.95 * smooth(0.040, 0.028, lipd(P))); c = mix(c, lin('#7a4a34'), 0.5 * smooth(0.13, 0.08, lipd(P)) * smooth(0.05, 0.07, lipd(P)))
    return mix(c, lin('#0a1216'), 0.9 * near(P, (0.170, -2.03, 1.035), (0.075, 0.12, 0.055), True))
M_SKIN = material('skin', 0.42, bump=0.2, bump_scale=22, spec=0.5)
HEAD = [s.mesh('head', skin, M_SKIN)]

def eye2(c, r, iris, rim, look, size, pupil, slit, white, mat):
    """As eye() in the kit, with a slit pupil."""
    c = A(c, float); d = A(look, float); d /= np.linalg.norm(d); bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=1); o = bpy.context.active_object; me = o.data
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); side = np.cross(d, (0, 0, 1)); side /= np.linalg.norm(side); up_ = np.cross(side, d); X, Y = V @ side, V @ up_
    R_ = np.where(V @ d > 0, np.sqrt(X * X + Y * Y), 2) / size; an = np.arctan2(Y, X); rays = 0.8 + 0.4 * noise(np.stack([np.cos(an) * 3, np.sin(an) * 3, R_], 1), 3.0, 2)
    col = mix(flat(V, white), lin('#4a1a1a'), 0.6 * smooth(1.2, 2.2, R_)); ic = mix(flat(V, rim), lin(iris), smooth(1.0, 0.60, R_)) * rays[:, None]; ic = mix(ic, np.clip(lin(iris) * 1.6 + 0.12, 0, 1), 0.75 * smooth(0.75, 0.35, R_)); ic = mix(ic, lin(rim) * 0.25, smooth(0.86, 1.0, R_))
    pr = np.sqrt((X / slit) ** 2 + (Y / 2.1) ** 2) / size if slit != 1 else R_; ic = mix(ic, lin('#060305'), smooth(pupil + 0.05, pupil - 0.05, pr)); col = mix(col, ic, smooth(1.05, 0.97, R_))
    hl = d - 0.27 * side + 0.17 * up_; hl /= np.linalg.norm(hl); col = mix(col, np.array([1, 0.98, 0.94], np.float32), smooth(0.19, 0.14, np.arccos(np.clip(V @ hl, -1, 1))))
    me.vertices.foreach_set('co', (V * r + c).astype(np.float32).ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(V), 4), np.float32); q[:, :3] = col; a.data.foreach_set('color', q.ravel()); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o
M_EYE = material('eye', 0.22, spec=0.3, coat=0.2, emit=0.45)
HEAD += [eye2(EC * (sx, 1, 1), 0.232, '#ffc21a', '#d8580a', (-0.40, -1, -0.02), 0.66, 0.40, 0.46, '#f0d68a', M_EYE) for sx in (1, -1)]

# ---------------------------------------------------------------- horns, spikes, ears
M_HORN = material('horn', 0.42, bump=0.35, bump_scale=10, spec=0.5); M_GOLD = material('gold', 0.30, 0.92, bump=0.12, bump_scale=9); M_SILVER = material('silver', 0.30, 0.9, bump=0.1, bump_scale=9)
GOLD = pnt('#e0a030', '#4a2008', '#ffeaa0', 1.0, 0.35); SILVER = pnt('#c3ccd6', '#2c3444', '#ffffff', 1.0, 0.25)
RINGS = []
for sx in (1, -1):
    HP = spline([(0.30 * sx, 0.12, 1.86), (0.42 * sx, 0.30, 2.18), (0.62 * sx, 0.52, 2.50), (0.95 * sx, 0.66, 2.70), (1.32 * sx, 0.60, 2.78), (1.58 * sx, 0.42, 2.95)], 120); ht = np.linspace(0, 1, 120); hr = np.interp(ht, (0, 0.10, 0.6, 1), (0.21, 0.215, 0.135, 0.012)); hk = (ht ** 0.9 * 17) % 1
    q = Sculpt(HP.min(0) - 0.3, HP.max(0) + 0.3, 0.015); q.add(chain(HP, hr * (1 + 0.10 * (hk ** 1.5 - 0.5) * (ht < 0.80))), 0); q.rough(0.008, 6, 2); HT = cKDTree(HP)
    def horn(P, N, cav, wide, HT=HT):
        i = HT.query(P)[1]; f = ht[i]; c = mix(flat(P, '#6a4a34'), lin('#f0dcae'), smooth(0.05, 0.75, f)); c = c * (0.75 + 0.5 * noise(P, 5, 4))[:, None]; c = mix(c, lin('#3a2016'), 0.7 * smooth(0.25, 0.0, hk[i]) * (f < 0.80)); return worn(P, c, cav * 1.3, wide, lin('#2a1610'), lin('#fff4d4'), 0.9)
    HEAD.append(q.mesh(f'horn{sx}', horn, M_HORN)); T_ = np.gradient(HP, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); RINGS.append((HP, T_, hr))
def ring(HP, T_, hr, i, w=0.085):
    r = Vector(T_[i]).to_track_quat('Z', 'Y').to_euler(); c = HP[i]; R_ = hr[i]
    q = Sculpt(c - R_ - 0.2, c + R_ + 0.2, 0.011)
    q.add(inter(cap(c - T_[i] * 1, c + T_[i] * 1, R_ + 0.050), half(T_[i], float(T_[i] @ c) + w), half(-T_[i], -float(T_[i] @ c) + w)), 0)
    for d in (-w, w): q.add(torus(c + T_[i] * d, R_ + 0.035, 0.030, tuple(r)), 0.012)
    return q.mesh('hring', GOLD, M_GOLD)
for HP, T_, hr in RINGS: HEAD += [ring(HP, T_, hr, 32), ring(HP, T_, hr, 62, 0.05)]
def spikes(name, L, h=0.014):
    for sx in (1, -1):
        for j, (pts, r) in enumerate(L):
            P = spline([(p[0] * sx, p[1], p[2]) for p in pts], 16); q = Sculpt(P.min(0) - r - 0.05, P.max(0) + r + 0.05, h); q.add(chain(P, r * (1 - np.linspace(0, 1, 16) ** 1.3 * 0.95)), 0); a0 = P[0]; L_ = np.linalg.norm(P[-1] - P[0])
            HEAD.append(q.mesh(f'{name}{sx}{j}', lambda P_, N, a, b, a0=a0, L_=L_: worn(P_, mix(flat(P_, '#7a5a3c'), lin('#f6e6bc'), smooth(0.15, 0.75, np.linalg.norm(P_ - a0, axis=1) / L_)), a * 1.2, b, lin('#2a1610'), lin('#fff8e0'), 0.9), M_HORN))
spikes('spike', [([(0.60, 0.02, 1.28), (0.86, 0.26, 1.34), (1.12, 0.62, 1.52)], 0.105), ([(0.64, 0.10, 1.00), (0.88, 0.34, 0.98), (1.14, 0.70, 1.06)], 0.100), ([(0.56, 0.14, 0.72), (0.76, 0.36, 0.60), (0.98, 0.66, 0.56)], 0.088)])
for i, (y, z, l) in enumerate(((-0.42, 1.80, 0.20), (-0.16, 2.02, 0.30), (0.14, 2.10, 0.36))):       # a small crest between the horns
    P = spline([(0, y, z), (0, y + 0.12, z + l * 0.6), (0, y + 0.34, z + l)], 12); q = Sculpt(P.min(0) - 0.16, P.max(0) + 0.16, 0.013); q.add(chain(P, 0.095 * (1 - np.linspace(0, 1, 12) ** 1.3 * 0.94)), 0); HEAD.append(q.mesh('crest', pnt('#e0c890', '#3a2016', '#fff6dc'), M_HORN))

# the line of her smile, inked in, with a dimple where it ends
for sx in (1, -1):
    P = s.snap(LIPS[sx][8:], 0.004); e = np.linspace(0, 1, len(P)); P = np.concatenate([P, s.snap(P[-1:] + A([(-0.0 * sx, 0.02, 0.07), (0, 0.075, 0.125)]), 0.004)]) if sx < 0 else P; e = np.linspace(0, 1, len(P))
    HEAD.append(tube('smile', spline(P, 60), 0.009 + 0.015 * np.sin(np.pi * np.clip(np.linspace(0.12, 1, 60), 0, 1)) ** 0.7, material('ink', 0.9, color='#0a0b12'), 8, '#0a0b12'))

# teeth: a gold fang over the lip on the near side, small ivory ones by it
M_TOOTH = material('tooth', 0.3, bump=0.08, bump_scale=20, spec=0.6, coat=0.3); TOOTH = pnt('#efe2bc', '#6a4a2a', '#ffffff', 0.9)
def fang(sx, t, L, r, name, paint, mat):
    p = A([np.interp(t, LT, LIPS[sx][:, i]) for i in range(3)]); n = grad(s, p[None] + A((0.03 * sx, 0, 0)), 5)[0]; n[2] = 0; n /= np.linalg.norm(n); q = Sculpt(p - 0.36, p + 0.36, 0.0085)
    q.add(chain([p + n * 0.000 + (0, 0, 0.050), p + n * 0.045 + (0, -0.005, -0.25 * L), p + n * 0.045 + (0, 0.012, -0.70 * L), p + n * 0.020 + (0, 0.03, -L)], [r, r * 0.98, r * 0.55, 0.005], 14), 0); HEAD.append(q.mesh(name, paint, mat))
fang(-1, 0.36, 0.33, 0.080, 'goldfang', pnt('#f09a10', '#5a2408', '#ffd860', 0.9), M_GOLD); fang(-1, 0.24, 0.12, 0.040, 'tooth', TOOTH, M_TOOTH); fang(-1, 0.48, 0.13, 0.042, 'tooth', TOOTH, M_TOOTH); fang(-1, 0.57, 0.10, 0.036, 'tooth', TOOTH, M_TOOTH); fang(1, 0.30, 0.16, 0.05, 'tooth', TOOTH, M_TOOTH)

# ---------------------------------------------------------------- half-moon spectacles, low on the muzzle, on a chain
M_LENS = material('lens', 0.1, spec=0.8, emit=0.10)
def moon(R_):      # flat on top, round below, in the plane of x and z
    a = np.linspace(math.pi, 2 * math.pi, 26); P = [(R_ * math.cos(t), 0, R_ * 0.92 * math.sin(t)) for t in a]; return P + [P[0]]
GR = 0.265; GM = {}
for sx in (1, -1):
    M = facing((0.300 * sx, -1.10, 1.285), (0.36 * sx, -1, 0.10)); GM[sx] = M
    HEAD.append(small('specs', (0.33, 0.06, 0.34), lambda q: q.add(chain(moon(GR), 0.028), 0), GOLD, M_GOLD, 0.0085, M))
    def glass(q): q.add(inter(cap((0, -1, 0), (0, 1, 0), GR), half((0, 0, 1), 0.0), half((0, 1, 0), 0.012), half((0, -1, 0), 0.012)), 0)
    HEAD.append(small('glass', (0.33, 0.06, 0.34), glass, lambda P, N, a, b: mix(mix(flat(P, '#5fb0a8'), lin('#c8f4ec'), smooth(-0.22, 0.0, P[:, 2])), lin('#ffffff'), 1.0 * ((np.abs(P[:, 0] + 0.6 * P[:, 2] + 0.12) < 0.035) | (np.abs(P[:, 0] + 0.6 * P[:, 2] + 0.03) < 0.014))), M_LENS, 0.0085, M))
HEAD.append(tube('bridge', spline([tuple(GM[-1] @ Vector((GR, 0, 0.0))), (-0.06, -1.20, 1.335), (0.06, -1.20, 1.335), tuple(GM[1] @ Vector((-GR, 0, 0)))], 16), 0.030, M_GOLD, 10, '#e0a030'))
LINK = small('link', (0.08, 0.04, 0.08), lambda q: q.add(torus((0, 0, 0), 0.048, 0.016, (math.pi / 2, 0, 0), 0.75), 0), GOLD, M_GOLD, 0.006, AWAY)
def links(P, size=1.0, out=(0, -1, 0)):
    """A chain along points."""
    P = A(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(L[-1] / (0.072 * size))); r = []
    Q = np.stack([np.interp(np.linspace(0, L[-1], n + 1), L, P[:, i]) for i in range(3)], 1)
    for i in range(n):
        d = Vector(Q[i + 1] - Q[i]); o_ = Vector(out) if i % 2 else Vector(out).cross(d.normalized()) + Vector(out) * 0.6; o_ = o_ - d.normalized() * o_.dot(d.normalized()); r.append(put(LINK, facing((Q[i] + Q[i + 1]) / 2, o_, d), size))
    return r
g0 = A(GM[-1] @ Vector((-GR - 0.01, 0, 0))); gc = s.snap(spline([g0, (-0.60, -0.62, 1.13), (-0.70, -0.20, 1.21), (-0.72, 0.10, 1.36)], 30), 0.05); gc[0] = g0; HEAD.append(tube('cord', gc, 0.021, M_GOLD, 8, '#e0a030')); BEAD = small('bead', 0.06, lambda q: q.add(ell((0, 0, 0), 0.042), 0), GOLD, M_GOLD, 0.007, AWAY); HEAD += [put(BEAD, Matrix.Translation(gc[i])) for i in (4, 9, 14, 19, 24)]

# ---------------------------------------------------------------- coins
def coin(q):
    """Radius 1/4, facing -Y: a dragon's eye in a ring."""
    q.add(inter(cap((0, -1, 0), (0, 1, 0), 0.25), half((0, -1, 0), 0.022), half((0, 1, 0), 0.030)), 0); q.add(torus((0, -0.024, 0), 0.225, 0.024, (math.pi / 2, 0, 0)), 0.012)
    q.cut(ell((0, -0.04, 0), (0.040, 0.05, 0.125)), 0.004)
    for sx in (1, -1): q.cut(cap((0.115 * sx, -0.045, 0.045), (0.115 * sx, -0.045, -0.045), 0.016), 0.004)
COIN = small('coin', (0.27, 0.10, 0.27), coin, GOLD, M_GOLD, 0.0062, AWAY); SCOIN = small('scoin', (0.27, 0.10, 0.27), coin, SILVER, M_SILVER, 0.0062, AWAY)
# a coin swings from the near horn
hp = RINGS[1][0]; c0 = hp[62] - A((0, 0.05, 0.13)); HEAD += links([c0, c0 - (0, 0, 0.26)], 1.0); HEAD.append(put(COIN, facing(c0 - (0, 0, 0.46), (-0.45, -1, 0)), 0.86))
for o in HEAD: o.matrix_world = HM @ o.matrix_world

# ---------------------------------------------------------------- body: a wine red coat, open over the plates of her chest, with dark lapels piped in gold
CX = 0.10
b = Sculpt((-2.8, -1.7, -4.2), (2.8, 1.8, -0.7), 0.026)
b.add(ell((0, 0.35, -3.1), (1.30, 0.85, 1.70)), 0); b.add(chain([(0, 0.32, -1.80), (0.80, 0.32, -1.90), (1.45, 0.32, -2.20)], [0.50, 0.42, 0.36], 10), 0.40, True); b.add(cap((1.55, 0.3, -2.3), (1.95, 0.08, -4.1), 0.42, 0.36), 0.25, True)
b.add(ell((0.42, -0.25, -2.95), (0.62, 0.42, 0.70)), 0.4, True); b.add(chain([(-0.36, 0.34, -1.05), (-0.22, 0.28, -1.55), (0.04, 0.22, -2.2)], [0.50, 0.62, 0.72], 10), 0.35); b.add(ell((1.60, 0.24, -2.42), (0.60, 0.62, 0.62)), 0.15, True); base = b.D.copy(); GX, GY, GZ = np.meshgrid(*b.ax, indexing='ij', sparse=True)
def chest_h(P): f = ((-P[:, 2]) / 0.215 + 0.35 * np.abs(P[:, 0] - CX)) % 1; return f
i_ = np.argwhere(np.abs(b.D) < 0.10); P_ = (i_ * b.h + b.lo).astype(np.float32); f_ = chest_h(P_); b.D[tuple(i_.T)] -= (0.070 * smooth(0, 0.14, f_) * (0.3 + 0.7 * f_)).astype(np.float32)
def chest(P, N, cav, wide):
    f = chest_h(P); c = flat(P, '#dcc08a') * (0.80 + 0.40 * noise(P, 2.4, 4))[:, None]; c = mix(c, lin('#a8703c'), 0.6 * smooth(0.65, 1.0, f)); c = mix(c, lin('#4a2a1c'), 0.95 * smooth(0.13, 0.04, f)); return worn(P, c, cav, wide, lin('#4a2418'), lin('#fff0c0'), 0.9)
b.mesh('chest', chest, M_SKIN)
M_VELVET = material('velvet', 0.8, bump=0.25, bump_scale=34, spec=0.25, sheen=0.4)
def vee(x, z): return np.abs(x - np.interp(z, (-2.6, -1.5), (CX, -0.14))) - np.interp(z, (-4.2, -3.5, -2.4, -1.4, -0.7), (0.04, 0.10, 0.40, 0.62, 0.72))      # < 0 inside the open front
def layer(name, off, t, region, paint, seed, folds=None):
    q = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, 0.026); q.D = np.full(base.shape, 9, np.float32); q.h, q.n, q.ax, q.lo = b.h, b.n, b.ax, b.lo
    q.D = np.maximum(np.abs(base - off) - t, region(GX, GY, GZ)).astype(np.float32); q.D = ndimage.gaussian_filter(q.D, 0.6)
    if folds: folds(q)
    q.rough(0.018, 2.0, 3, seed); return q.mesh(name, paint, M_VELVET)
def coat(P, N, cav, wide): return worn(P, flat(P, '#5c0f2a') * (0.65 + 0.7 * noise(P, 1.7, 3, 4))[:, None], cav * 1.3, wide, lin('#1c0612'), lin('#b03a58'), 0.9)
bb = Sculpt.__new__(Sculpt); bb.__dict__.update(b.__dict__); bb.D = ndimage.gaussian_filter(np.minimum(base, 9), 2.0)
def on_body(P, lift): return bb.snap(A(P, float), lift, 30)
layer('coat', 0.080, 0.075, lambda x, y, z: np.maximum(np.where(y < 0.3, -vee(x, z), -9), z + 1.55), coat, 3)
M_INK = material('ink', 0.9, color='#1a0410')
for sx in (1, -1):      # sleeves gathered at the shoulder: pleats laid on in ink
    for i, (l, w) in enumerate(((0.62, 0.8), (0.95, 1.1), (0.70, 0.8), (1.05, 1.1), (0.75, 0.9), (0.9, 0.9))):
        a0 = -1.05 + 0.40 * i; c_ = A((1.58, 0.24)); d = A((math.sin(a0), -math.cos(a0))); P = [(*(c_ + d * r_), z) for r_, z in ((0.36, -1.90), (0.60, -2.18), (0.74, -2.18 - 0.45 * l), (0.72, -2.18 - l))]
        P = on_body([(x * sx, y, z) for x, y, z in spline(P, 14)], 0.160); tube('pleat', spline(P, 40), 0.004 + 0.024 * w * np.sin(np.pi * np.linspace(0.12, 1, 40)) ** 1.3, M_INK, 8, '#1a0410')
def lapel(P, N, cav, wide):
    c = flat(P, '#33102e') * (0.75 + 0.5 * noise(P, 2.6, 3))[:, None]; e = vee(P[:, 0], P[:, 2]) - LW(P[:, 2]); c = worn(P, c, cav, wide, lin('#14040e'), lin('#a84a78'), 1.0); return mix(c, lin('#eaae3c'), 1.0 * (np.abs(e + 0.045) < 0.034))
def LW(z): return np.interp(z, (-4.2, -3.6, -2.5, -1.9, -1.3), (0.10, 0.22, 0.44, 0.50, 0.30))
layer('lapel', 0.185, 0.040, lambda x, y, z: np.maximum(np.maximum(-vee(x, z) - 0.05, vee(x, z) - LW(z)), np.maximum(y - 0.45, z + 1.50)), lapel, 5)
# the collar stands up behind her neck and opens in front
def collar(u, v):
    a = (u * 2 - 1) * 2.05; bk = 0.5 + 0.5 * np.cos(a); r = 0.86 + (0.26 + 0.10 * bk) * v; z = -1.62 - 0.10 * (1 - bk) + (0.42 + 0.55 * bk) * v
    return np.stack([-0.10 + r * 1.12 * np.sin(a), 0.36 + r * 0.80 * np.cos(a), z], -1)
def collar_p(P, u, v): c = flat(P, '#5a1236') * (0.75 + 0.5 * noise(P, 3, 3))[:, None]; e = np.minimum(1 - v, np.minimum(u, 1 - u) * 4.2); return mix(c, lin('#eaae3c'), 1.0 * (e < 0.10))
sheet('collar', collar, 120, 40, collar_p, M_VELVET, 0.07)

# the coins she is owed by, on two chains: big, so that they read as a collar
def swag(z0, rx, drop, n, sc, lift, tilt, kind=COIN):
    a = np.linspace(-1.30, 1.30, 80); P = np.stack([0.08 + rx * np.sin(a) / math.sin(1.30), np.full(80, -0.9), z0 - drop * (np.cos(a) - math.cos(1.30)) / (1 - math.cos(1.30))], 1); lf = lift * (1 - np.abs(a / 1.30) ** 4 * 1.2); links(on_body(P, lf), 1.35); P = on_body(P, lift + 0.05)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for j in range(n):
        t = np.interp((j + 0.5) / n * L[-1], L, np.arange(80)); p = A([np.interp(t, np.arange(80), P[:, i]) for i in range(3)]); x = p[0]; put(kind if j % 3 != 1 or kind is SCOIN else kind, facing(p + A((0, -0.08 - 0.12 * (j % 2), -0.25 * sc)), (0.45 * x, -1, 0.12)) @ Euler((0, 0.25 * math.sin(j * 5 + tilt), 0)).to_matrix().to_4x4(), sc)
swag(-1.50, 0.76, 0.42, 5, 1.10, 0.20, 0); swag(-1.76, 1.02, 0.80, 6, 1.42, 0.22, 2)

# ---------------------------------------------------------------- the hatchling, with a silver coin between its teeth
C0 = set(bpy.context.scene.objects)
c = Sculpt((-1.0, -0.95, -1.5), (1.0, 0.95, 0.85), 0.0135)
c.add(ell((0, 0, 0), (0.36, 0.36, 0.32)), 0); c.add(ell((0, -0.32, -0.08), (0.22, 0.26, 0.15)), 0.12); c.add(ell((0.085, -0.52, 0.0), (0.06, 0.07, 0.045)), 0.05, True)      # head, snout, nostrils
CE = A((0.20, -0.20, 0.09)); c.push(CE + (0.03, -0.15, 0), (0.13, 0.15, 0.13), -0.04, True); c.add(ell(CE, 0.175), 0.03, True); c.cut(ell(CE + (0.02, -0.19, 0), (0.135, 0.19, 0.135)), 0.014, True)
c.add(ell((0, -0.26, -0.25), (0.16, 0.20, 0.07)), 0.05); c.cut(ell((0, -0.46, -0.175), (0.22, 0.26, 0.050)), 0.02)       # the open mouth
c.add(chain([(0, 0.12, -0.10), (0, 0.24, -0.50), (0, 0.10, -0.85)], [0.24, 0.21, 0.30], 12), 0.12)
c.add(ell((0, 0.08, -0.95), (0.36, 0.34, 0.32)), 0.12); c.add(chain([(0.24, -0.05, -0.70), (0.28, -0.26, -0.92), (0.20, -0.36, -1.14)], [0.10, 0.08, 0.08], 10), 0.05, True); c.add(ell((0.20, -0.42, -1.18), (0.10, 0.12, 0.07)), 0.04, True)
c.add(chain([(0.1, 0.35, -1.10), (0.52, 0.22, -1.20), (0.70, -0.20, -1.18), (0.45, -0.52, -1.24), (0.02, -0.62, -1.28), (-0.34, -0.56, -1.22)], [0.18, 0.15, 0.125, 0.10, 0.07, 0.02], 30), 0.03)      # the tail goes round its feet
for sx in (1, -1): c.add(chain([(0.17 * sx, 0.10, 0.24), (0.26 * sx, 0.24, 0.42), (0.30 * sx, 0.42, 0.52)], [0.075, 0.055, 0.008], 10), 0.03); c.add(chain([(0.30 * sx, 0.10, 0.0), (0.48 * sx, 0.20, 0.06), (0.62 * sx, 0.30, 0.16)], [0.09, 0.075, 0.01], 8), 0.03)
for i in range(5): y, z = [(-0.02, 0.33), (0.20, 0.26), (0.34, 0.05), (0.42, -0.18), (0.46, -0.42)][i]; c.add(chain([(0, y - 0.03, z - 0.05), (0, y + 0.10, z + 0.10)], [0.06, 0.008]), 0.03)
c.rough(0.006, 5, 3, 3)
def wyrm(P, N, cav, wide):
    q = flat(P, '#e07a12') * (0.78 + 0.44 * noise(P, 3.5, 3))[:, None]; q = mix(q, lin('#f8b030'), 0.5 * near(P, (0, -0.35, 0.12), (0.4, 0.5, 0.3))); q = mix(q, lin('#a8400e'), 0.7 * smooth(0.05, 0.3, P[:, 1]) * smooth(0.45, 0.6, noise(P, 4, 2, 6)))
    bl = (np.abs(P[:, 0]) < 0.17) * (P[:, 1] < 0.1) * smooth(-0.36, -0.42, P[:, 2]) * (N[:, 1] < -0.2) * (P[:, 2] > -1.08); q = mix(q, lin('#fff0b8'), bl); q = mix(q, lin('#b06a20'), bl * 0.8 * smooth(0.14, 0.0, (P[:, 2] / 0.10) % 1)); q = mix(q, lin('#fff0c4'), smooth(0.36, 0.44, P[:, 2]) * (np.abs(P[:, 0]) > 0.12))
    q = worn(P, q, cav * 1.3, wide, lin('#4a1404'), lin('#fff2b0'), 1.0); q = mix(q, lin('#3a0c10'), 0.95 * (np.abs(P[:, 2] + 0.175) < 0.075) * (P[:, 1] < -0.10) * (P[:, 1] > -0.50) * smooth(-0.2, 0.2, N[:, 1] + 0.3)); return mix(q, lin('#2a0a08'), 0.95 * (near(P, CE + A((0.02, -0.15, 0)), (0.185, 0.25, 0.185), True) > 0.35))
M_WYRM = material('wyrm', 0.36, bump=0.2, bump_scale=26, spec=0.5); c.mesh('wyrm', wyrm, M_WYRM)
for sx in (1, -1): eye2(CE * (sx, 1, 1), 0.163, '#4fe0c0', '#0c7a74', (0.0, -1, 0.10), 0.74, 0.52, 1, '#f6f0d0', M_EYE)
def wing(u, v): x = u; return np.stack([0.24 + 0.72 * x, 0.30 + 0.28 * x, -0.42 + 0.62 * x * (1 - 0.25 * x) - v * (0.62 * (1 - x) ** 0.6 * (0.7 + 0.3 * np.abs(np.cos(x * math.pi * 3))) + 0.02)], -1)
def wing_p(P, u, v): c = mix(flat(P, '#f4a03a'), lin('#c2401c'), 0.8 * v); return mix(c, lin('#fbe08a'), (v < 0.10) | (np.abs(np.sin(u * math.pi * 3)) < 0.10))
for sx in (1, -1): sheet('wing', lambda u, v, sx=sx: wing(u, v) * A((sx, 1, 1)) + A((0, 0.12, 0.25)), 40, 20, wing_p, M_WYRM, 0.03)
put(SCOIN, Matrix.Translation((0.02, -0.55, -0.34)) @ Euler((-0.28, 0.35, 0.10)).to_matrix().to_4x4(), 0.98)
tq = Sculpt((-0.3, -0.75, -0.4), (0.3, -0.3, 0.05), 0.008)
for x in (-0.11, 0.0, 0.11): tq.add(chain([(x, -0.52 + 0.9 * x * x, -0.10), (x, -0.60 + 0.9 * x * x, -0.16), (x, -0.60 + 0.9 * x * x, -0.235)], [0.036, 0.032, 0.005], 8), 0)
tq.mesh('wteeth', TOOTH, M_TOOTH)
CM = Matrix.Translation((1.56, -1.45, -1.28)) @ Euler((0.02, -0.06, -0.36)).to_matrix().to_4x4() @ Matrix.Scale(0.94, 4)
for o in [o for o in bpy.context.scene.objects if o not in C0]: o.matrix_world = CM @ o.matrix_world

stage((0.0, 0, -0.45), 5.6, key=2700, fill=420, rim=2300, rim_col='#ffd890', rim2=1300, fill_col='#8fb0e8')
shoot('veyra')
