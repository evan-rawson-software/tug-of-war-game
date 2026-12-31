# Oren Highwater: captain of the Tidefolk for longer than there have been charts. His beard is the sea itself, breaking in curls under a broad blue-grey
# face; his hat is the upturned boat he once went down with, and red coral has grown out of it like a crown. He looks at you as the tide does: calm, half
# lidded, and quite sure of when it will come in.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(14)
DROP = 1.10; q_ = 1.6 if QUICK else 1.0
def turned(rz, rx, ry, move):
    pv = Vector((0, 0.2, 0)); return Matrix.Translation(move) @ Matrix.Translation(pv) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-pv)
HM = turned(0.32, 0.02, -0.03, (-0.06, -0.12, -DROP))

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
M_BRASS = material('brass', 0.32, 0.9, bump=0.12, bump_scale=9); BRASS = pnt('#d99a34', '#3d1e0c', '#ffe8a0', 1.0, 0.35)
M_SHELL = material('shell', 0.35, coat=0.3, bump=0.1, bump_scale=12); SHELL = pnt('#f0dcc0', '#6a4038', '#ffffff', 1.0, 0.25); PEARL = pnt('#f2ece6', '#8a7a90', '#ffffff', 0.8, 0.1)

# ---------------------------------------------------------------- the head: broad, weathered, long used to the wet
EX, EZ = 0.345, 1.17
s = Sculpt((-1.25, -1.45, -1.3), (1.25, 1.3, 2.6), 0.0155)
s.add(ell((0, 0.16, 1.60), (0.84, 0.95, 0.84)), 0); s.add(ell((0, -0.22, 0.95), (0.74, 0.60, 0.80)), 0.3)
s.add(chain([(0.70, 0.05, 0.85), (0.64, -0.18, 0.42), (0.36, -0.58, 0.10), (0, -0.72, 0.02)], [0.17, 0.18, 0.18, 0.18], 12), 0.22, True)
s.add(ell((0.48, -0.62, 0.88), (0.24, 0.20, 0.17), (0, 0.3, 0.4)), 0.16, True)                                                             # cheeks
s.add(chain([(0.08, -0.80, 1.43), (0.34, -0.83, 1.50), (0.66, -0.52, 1.40)], [0.085, 0.10, 0.07], 10), 0.16, True)                          # brow
s.add(ell((0, -0.62, 0.55), (0.34, 0.26, 0.26)), 0.2)
s.add(cap((0, 0.2, 0.5), (0, 0.28, -1.3), 0.58, 0.66), 0.2)
# nose: broad and flat at the end, broken once
s.add(chain([(0, -0.80, 1.40), (0.015, -0.98, 1.16), (0.0, -1.12, 0.96), (0, -1.13, 0.86)], [0.085, 0.105, 0.135, 0.13], 12), 0.11)
s.add(ell((0.145, -1.00, 0.845), (0.105, 0.13, 0.095)), 0.08, True); s.cut(ell((0.085, -1.08, 0.755), (0.045, 0.08, 0.035), (0.3, 0, 0.3)), 0.03, True)
s.crease([(0.10, -1.14, 0.97), (0.21, -1.04, 0.95), (0.26, -0.92, 0.84)], 0.022, 0.045, True); s.crease([(-0.10, -1.0, 1.20), (0.10, -1.02, 1.22)], 0.02, 0.025, n=5)
# eyes: heavy lids over a very bright sea
s.push((EX, -0.92, EZ), (0.21, 0.2, 0.15), -0.12, True); s.add(ell((EX, -0.60, EZ), 0.232), 0.05, True)
s.add(chain([(EX - 0.21, -0.76, EZ - 0.02), (EX - 0.03, -0.86, EZ + 0.075), (EX + 0.22, -0.68, EZ + 0.01)], [0.030, 0.062, 0.040], 12), 0.04, True)
s.cut(ell((EX, -0.86, EZ - 0.030), (0.205, 0.21, 0.102), (0, 0.12, 0)), 0.014, True)
s.crease([(EX - 0.19, -0.80, EZ + 0.095), (EX, -0.86, EZ + 0.185), (EX + 0.25, -0.62, EZ + 0.075)], 0.022, 0.050, True)
s.crease([(EX - 0.18, -0.80, EZ - 0.12), (EX + 0.02, -0.82, EZ - 0.185), (EX + 0.21, -0.68, EZ - 0.12)], 0.024, 0.045, True); s.crease([(EX - 0.14, -0.82, EZ - 0.20), (EX + 0.05, -0.80, EZ - 0.265), (EX + 0.24, -0.64, EZ - 0.19)], 0.020, 0.032, True)
for a, b in (((0.58, -0.66, 1.18), (0.76, -0.38, 1.24)), ((0.59, -0.66, 1.12), (0.78, -0.38, 1.12)), ((0.57, -0.66, 1.06), (0.74, -0.40, 1.00))): s.crease([a, tuple((A(a) + A(b)) / 2 - (0, 0.03, 0)), b], 0.014, 0.020, True, 5)
s.push((-0.34, -0.84, 1.60), (0.22, 0.2, 0.07), 0.04)
s.crease([(0.045, -0.92, 1.36), (0.06, -0.86, 1.52)], 0.020, 0.030, True, 5)
s.crease([(0.22, -0.98, 0.90), (0.42, -0.86, 0.72), (0.52, -0.72, 0.52)], 0.030, 0.026, True)
for x, y, z, r_ in ((0.62, -0.52, 1.62, 0.030), (0.52, -0.62, 1.70, 0.022), (-0.66, -0.50, 1.58, 0.028), (0.20, -1.06, 1.04, 0.022), (-0.46, -0.72, 0.86, 0.022)): p = s.snap(A([(x, y, z)]))[0]; s.add(ell(p, r_), 0.03)
s.rough(0.009, 3.4, 3)
def skin(P, N, cav, wide):
    x = np.abs(P[:, 0]); c = flat(P, '#68b096') * (0.78 + 0.44 * noise(P, 2.6, 4))[:, None]; c = mix(c, lin('#a4cdb4'), 0.55 * near(P, (0, -1.0, 1.05), (0.55, 0.5, 0.5))); c = mix(c, lin('#3f7f84'), 0.55 * smooth(0.55, 0.85, x + 0.10 * noise(P, 3, 2)))
    c = mix(c, lin('#c09a94'), 0.50 * near(P, (0, -1.18, 0.90), (0.22, 0.22, 0.14))); c = mix(c, lin('#c0b49c'), 0.4 * near(P, (0.48, -0.75, 0.90), (0.2, 0.3, 0.13), True))
    sp = noise(P, 8.5, 2, 4); c = mix(c, lin('#2a6668'), 0.75 * smooth(0.62, 0.68, sp) * smooth(0.42, 0.62, x + 0.25 * (P[:, 2] > 1.5)))                      # mottled like a ray along the temples
    c = worn(P, c, cav * 1.4, wide * 1.2, lin('#12283c'), lin('#cfeef0'), 0.9); c = mix(c, lin('#1a3f48'), 0.60 * near(P, (EX, -0.82, EZ - 0.01), (0.25, 0.3, 0.14), True))
    return c
M_SKIN = material('skin', 0.40, bump=0.2, bump_scale=22, spec=0.5); HEAD = [s.mesh('head', skin, M_SKIN)]
def eye2(c, r, iris, rim, look, size, pupil, slit, white, mat):
    """As eye() in the kit, with a glint below the lid."""
    c = A(c, float); d = A(look, float); d /= np.linalg.norm(d); bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=1); o = bpy.context.active_object; me = o.data
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); side = np.cross(d, (0, 0, 1)); side /= np.linalg.norm(side); up_ = np.cross(side, d); X, Y = V @ side, V @ up_
    R_ = np.where(V @ d > 0, np.sqrt(X * X + Y * Y), 2) / size; an = np.arctan2(Y, X); rays = 0.8 + 0.4 * noise(np.stack([np.cos(an) * 3, np.sin(an) * 3, R_], 1), 3.0, 2)
    col = mix(flat(V, white), lin('#4a1a1a'), 0.6 * smooth(1.2, 2.2, R_)); ic = mix(flat(V, rim), lin(iris), smooth(1.0, 0.60, R_)) * rays[:, None]; ic = mix(ic, np.clip(lin(iris) * 1.6 + 0.12, 0, 1), 0.75 * smooth(0.75, 0.35, R_)); ic = mix(ic, lin(rim) * 0.25, smooth(0.86, 1.0, R_))
    pr = np.sqrt((X / slit) ** 2 + (Y / 2.1) ** 2) / size if slit != 1 else R_; ic = mix(ic, lin('#060305'), smooth(pupil + 0.05, pupil - 0.05, pr)); col = mix(col, ic, smooth(1.05, 0.97, R_))
    hl = d - 0.24 * side + 0.14 * up_; hl /= np.linalg.norm(hl); col = mix(col, np.array([1, 0.98, 0.94], np.float32), smooth(0.19, 0.14, np.arccos(np.clip(V @ hl, -1, 1))))
    me.vertices.foreach_set('co', (V * r + c).astype(np.float32).ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(V), 4), np.float32); q[:, :3] = col; a.data.foreach_set('color', q.ravel()); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o
M_EYE = material('eye', 0.22, spec=0.3, coat=0.2, emit=0.45)
HEAD += [eye2((sx * EX, -0.615, EZ - 0.008), 0.200, '#28e0ee', '#0a6f9c', (-0.22, -1, -0.01), 0.74, 0.46, 1, '#e6f2ea', M_EYE) for sx in (1, -1)]

# ears: webbed fins
M_FIN = material('fin', 0.45, bump=0.15, bump_scale=20, spec=0.5); NR = 5
for sx in (1, -1):
    def fin(u, v):
        a = np.radians(-38 + 112 * u); k = np.abs(np.sin(u * math.pi * (NR - 1))); L = (0.62 + 0.38 * np.sin(np.pi * (0.15 + 0.7 * u))) * (1 - 0.20 * k * v ** 3); r = 0.06 + v * L * 0.98
        return np.stack([sx * (0.74 + r * np.cos(a)), 0.02 + 0.40 * r * v - 0.035 * (1 - k), 1.12 + r * np.sin(a)], -1)
    def fin_p(P, u, v):
        k = np.abs(np.sin(u * math.pi * (NR - 1))); c = mix(flat(P, '#2f7f96'), lin('#f08a5a'), smooth(0.25, 0.95, v)); c = mix(c, lin('#ffd2a0'), 0.7 * smooth(0.90, 0.97, v)); return mix(c, lin('#1c4c68'), 0.0 * k)
    HEAD.append(sheet(f'fin{sx}', fin, 90, 34, fin_p, M_FIN, 0.035))
    for i in range(NR):
        a = np.radians(-38 + 112 * i / (NR - 1)); L = 0.62 + 0.38 * math.sin(math.pi * (0.15 + 0.7 * i / (NR - 1))); t = np.linspace(0, 1.10, 12); r = 0.02 + t * L
        HEAD.append(tube(f'rib{sx}{i}', np.stack([sx * (0.74 + r * math.cos(a)), 0.02 + 0.40 * r * t - 0.07, 1.12 + r * math.sin(a)], 1), 0.050 * (1 - 0.85 * t / 1.1) + 0.004, M_FIN, 10, '#8cc8d0'))

# ---------------------------------------------------------------- the sea: every lock of his beard is a wave, striped along its length, white along its crest, and breaks in a curl
M_WAVE = material('wave', 0.45, spec=0.4); BANDS = [lin(h) for h in ('#1f6f86', '#4fa6b0', '#a4dcd8', '#f6fdf8')]
def wave(name, pts, r0, R_, turn, y1=None, turns=1.15, foam=1.0, m=150, n=44):
    """A lock from the root through pts, then a curl of radius R_ to the side turn (+1: to the picture's left going down, -1: right). pts are (x, y, z)."""
    P = spline(pts, 60); d = P[-1] - P[-2]; a0 = math.atan2(d[2], d[0]); t = np.linspace(0, turns * 2 * math.pi, 90); rad = R_ * (1 - 0.70 * t / t[-1]); C = [P[-1]]; st = t[1] - t[0]
    for i in range(1, 90): a = a0 + turn * t[i]; C.append(C[-1] + A((math.cos(a), -0.05, math.sin(a))) * rad[i] * st)
    P = np.concatenate([P, A(C)[1:]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.linspace(0, L[-1], m); P = np.stack([np.interp(g, L, P[:, i]) for i in range(3)], 1); L0 = L[59]
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S_ = np.stack([T[:, 2], T[:, 0] * 0, -T[:, 0]], 1) * turn; S_ /= np.linalg.norm(S_, axis=1, keepdims=True); F = np.cross(T, S_); F *= np.sign(-F[:, 1:2]) + (F[:, 1:2] == 0)        # S_: away from the curl. F: to the front
    k = g / g[-1]; r = r0 * np.interp(k, (0, 0.12, 0.45, 0.8, 1.0), (0.65, 0.95, 1.0, 0.62, 0.26)); r = np.minimum(r, np.interp(g, (0, L0, g[-1]), (9, R_ * 1.1, R_ * 0.33)))
    th = np.linspace(0, 2 * math.pi, n, endpoint=False); co, si = np.cos(th), np.sin(th); u = np.arcsin(np.clip(co, -1, 1)) / (math.pi / 2)      # u: across the lock, -1 inside the curl to 1 on its crest
    gr = sum(np.exp(-((u - q) / 0.055) ** 2) for q in (-0.42, 0.0, 0.40)) * (si > -0.2); crest = smooth(0.50, 0.85, u)
    scal = np.abs(np.sin(g * math.pi / (r0 * 0.80)))[:, None] * crest[None] * foam; rr = r[:, None] * (1 - 0.13 * gr[None] + 0.17 * scal)
    V = P[:, None] + (rr * co)[..., None] * S_[:, None] + (rr * si * 0.85)[..., None] * F[:, None]; V = V.reshape(-1, 3)
    w = (np.tile(u, (m, 1)) + 0.05 * np.sin(g * 9)[:, None]).ravel(); col = np.tile(BANDS[0], (m * n, 1)); kk = np.repeat(k, n)
    for q, h in ((-0.42, BANDS[1]), (0.0, BANDS[2]), (0.40, BANDS[3])): col = mix(col, h, smooth(q - 0.03, q + 0.03, w))
    col = mix(col, BANDS[2], 0.45 * smooth(0.75, 1.0, kk) * (w < 0)); col = mix(col, lin('#1a4a5c'), 0.75 * (np.tile(gr, (m, 1)).ravel() > 0.5))
    Fc = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]; o = raw_mesh(name, V, Fc, col, M_WAVE); e = len(V)
    b_ = [small(name + 'tip', r[-1] * 1.5, lambda q: q.add(ell((0, 0, 0), (r[-1] * 1.05,) * 3), 0), lambda P, N, a, b: flat(P, '#f6fdf8'), M_WAVE, 0.012, Matrix.Translation(P[-1]))]; HEAD.extend([o] + b_); return P
# behind: long rollers. in front: shorter ones that break over them
for i, (pts, r0, R_, tn) in enumerate((
        ([(-0.66, -0.30, 0.52), (-0.88, -0.42, 0.05), (-1.02, -0.50, -0.45)], 0.27, 0.27, -1), ([(0.66, -0.30, 0.52), (0.88, -0.42, 0.05), (1.02, -0.50, -0.45)], 0.27, 0.27, 1),
        ([(-0.40, -0.62, 0.25), (-0.58, -0.74, -0.35), (-0.62, -0.80, -1.00)], 0.27, 0.27, -1), ([(0.40, -0.62, 0.25), (0.58, -0.74, -0.35), (0.62, -0.80, -1.00)], 0.27, 0.27, 1),
        ([(-0.22, -0.66, 0.20), (-0.26, -0.80, -0.40), (-0.24, -0.84, -0.84)], 0.28, 0.24, -1), ([(0.22, -0.66, 0.20), (0.28, -0.80, -0.40), (0.24, -0.84, -0.90)], 0.28, 0.24, 1), ([(0.0, -0.76, 0.20), (0.05, -0.92, -0.50), (0.0, -0.98, -1.22)], 0.31, 0.27, -1),
        ([(-0.34, -0.80, 0.44), (-0.46, -0.98, 0.05), (-0.46, -1.06, -0.32)], 0.26, 0.23, -1), ([(0.34, -0.80, 0.44), (0.46, -0.98, 0.05), (0.46, -1.06, -0.32)], 0.26, 0.23, 1),
        ([(0.0, -0.92, 0.50), (-0.05, -1.12, 0.10), (0.0, -1.20, -0.26)], 0.24, 0.20, 1))): wave(f'wave{i}', pts, r0, R_, tn)
# the moustache: two breakers running out from under his nose
wave('must0', [(-0.03, -1.10, 0.66), (-0.28, -1.14, 0.56), (-0.58, -0.98, 0.46), (-0.86, -0.78, 0.55)], 0.155, 0.175, -1); wave('must1', [(0.03, -1.10, 0.66), (0.28, -1.14, 0.56), (0.58, -0.98, 0.46), (0.86, -0.78, 0.55)], 0.155, 0.175, 1)
# what the tide left in it: a starfish
def star(q):
    for i in range(5): a = i * 2 * math.pi / 5 + 0.3; q.add(chain([(0, 0, 0), (0.12 * math.sin(a), -0.01, 0.12 * math.cos(a)), (0.235 * math.sin(a + 0.12), 0.03, 0.235 * math.cos(a + 0.12))], [0.085, 0.062, 0.022], 8), 0.03)
def star_p(P, N, cav, wide): c = flat(P, '#f08a1e') * (0.85 + 0.3 * noise(P, 6, 2))[:, None]; a = np.arctan2(P[:, 0], P[:, 2]) - 0.3; c = mix(c, lin('#ffe0a0'), 0.9 * (np.abs(np.sin(a * 2.5)) * np.hypot(P[:, 0], P[:, 2]) < 0.020) * (P[:, 1] < 0)); return worn(P, c, cav, wide, lin('#6a2408'), lin('#ffe8b0'), 0.8)
HEAD.append(small('star', (0.28, 0.12, 0.28), star, star_p, M_SHELL, 0.009, facing((0.50, -1.36, -0.02), (0.1, -1, 0.15)) @ Matrix.Scale(1.25, 4)))
# brows: spray blown back
wave('brow0', [(-0.10, -1.00, 1.42), (-0.34, -1.03, 1.500), (-0.64, -0.82, 1.405)], 0.095, 0.075, -1, m=90, n=30); wave('brow1', [(0.10, -1.00, 1.41), (0.34, -1.03, 1.465), (0.64, -0.82, 1.36)], 0.095, 0.075, 1, m=90, n=30)

# ---------------------------------------------------------------- the hat: a clinker boat, keel up, with coral growing out of it
M_WOOD = material('wood', 0.7, bump=0.5, bump_scale=10, stretch=(0.2, 1, 1), spec=0.3); NP = 4
def hull(off, k=1.0):
    def f(u, v):
        x = u * 2 - 1; b_ = 1.82 - 0.20 * np.abs(x) ** 2.4; t_ = 2.68 - 0.86 * np.abs(x) ** 1.35; z = b_ + (t_ - b_) * v; st = (v * NP) % 1 * (v < 0.999)
        y = -0.94 + 0.94 * np.abs(x) ** 2.2 + 0.30 * v ** 2 - 0.10 * np.sin(math.pi * v) + 0.075 * st - 0.02
        return np.stack([1.72 * x * k, y * 1.0 + off, z], -1)
    return f
def hull_p(P, u, v):
    st = (v * NP) % 1; i = np.floor(v * NP - 1e-4); Q = np.stack([u * 3, v * 40, i], 1).astype(np.float32); g = noise(Q, 1.0, 3, 3); c = mix(flat(P, '#5c4436'), lin('#a5866a'), smooth(0.35, 0.7, g)); c = c * (0.82 + 0.10 * ((i * 1.7) % 3))[:, None]
    c = mix(c, lin('#4f8a7c'), 0.65 * smooth(0.52, 0.62, noise(P.astype(np.float32), 2.2, 4, 8)) * smooth(0.8, 0.2, v)); c = mix(c, lin('#1c1210'), 0.9 * smooth(0.10, 0.03, st) * (v > 0.02)); return mix(c, lin('#dcbc8c'), 0.6 * smooth(0.90, 0.98, st))
HEAD.append(sheet('hull', hull(0.0), 160, 100, hull_p, M_WOOD, 0.06)); HEAD.append(sheet('hullb', lambda u, v: hull(0)(u, v) * A((0.97, -0.9, 0.99)) + A((0, 0.35, 0)), 60, 40, lambda P, u, v: flat(P, '#3a2620'), M_WOOD, 0.05))
hd = Sculpt((-1.3, -1.2, 1.2), (1.3, 1.4, 2.8), 0.03); hd.add(ell((0, 0.14, 1.85), (0.98, 1.0, 0.72)), 0); hd.cut(box((0, 0, 1.2), (2, 2, 0.42)), 0.02); HEAD.append(hd.mesh('lining', pnt('#2a1c1e', '#0c080c', '#6a5048'), M_WOOD))
u_ = np.linspace(0.0, 1.0, 80); top = hull(0)(u_, np.full(80, 0.985)); bot = hull(0)(u_, np.full(80, 0.02))
def rope(name, P, r, h, d, l, k=26.0):      # a twisted line along P
    P = spline(P, 200); g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, (0.1, 0.2, 1.0)); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(T, U); n = 24; a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ph = 1.5 * (a[None] - g[:, None] * k / 3 / r * 0.045); w = np.abs(np.sin(ph)); rr = r * (0.80 + 0.25 * w); V = P[:, None] + (rr * np.cos(a))[..., None] * U[:, None] + (rr * np.sin(a))[..., None] * W[:, None]
    col = mix(np.tile(lin(d), (200 * n, 1)), lin(h), smooth(0.15, 0.5, w.ravel())); col = mix(col, lin(l), smooth(0.8, 1.0, w.ravel())); Fc = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(199) for j in range(n)]; return raw_mesh(name, V.reshape(-1, 3), Fc, col, M_BRASS)
HEAD += [rope('gunwale', bot + A((0, -0.05, 0)), 0.080, '#dcb878', '#5a3418', '#fff0c8'), tube('keel', spline(top + A((0, -0.03, 0.02)), 60), 0.060, M_BRASS, 12, '#d99a34')]
# coral
M_CORAL = material('coral', 0.55, bump=0.3, bump_scale=24, spec=0.35); rs = np.random.RandomState(5); CORAL = []
def grow(p, d, L, r, depth):
    d = A(d, float); d /= np.linalg.norm(d); q = p + d * L * 0.5 + A((rs.normal() * 0.04, 0, 0)) * L; e = p + d * L; CORAL.append((spline([p, q, e], 7), np.linspace(r, r * 0.80, 7)))
    if depth == 0: return
    a0 = math.atan2(d[2], d[0]); k = 2 if depth < 3 else 3
    for a in np.linspace(-0.62, 0.62, k) + rs.normal(size=k) * 0.12: grow(e, (math.cos(a0 + a), rs.normal() * 0.18, math.sin(a0 + a)), L * rs.uniform(0.60, 0.80), r * 0.80, depth - 1)
for x, l, r, a, dp in ((-0.92, 0.17, 0.070, 0.60, 2), (-0.50, 0.25, 0.088, 0.30, 3), (0.06, 0.29, 0.098, 0.0, 3), (0.58, 0.24, 0.086, -0.32, 3), (0.96, 0.16, 0.068, -0.60, 2)):
    p = hull(0)(A([(x / 1.72 + 1) / 2]), A([0.9]))[0]; grow(p + A((0, 0.04, -0.05)), (-math.sin(a), 0, math.cos(a)), l, r, dp)
lo = np.min([c[0].min(0) for c in CORAL], 0) - 0.2; hi = np.max([c[0].max(0) for c in CORAL], 0) + 0.2; cq = Sculpt(lo, hi, 0.015)
for P, r in CORAL: cq.add(chain(P, r), 0.03)
cq.rough(0.012, 7, 2, 3); zc = float(hull(0)(A([0.5]), A([0.9]))[0][2])
from scipy.spatial import cKDTree
TIPS = cKDTree([c[0][-1] for c in CORAL if c[1][0] < 0.056] or [CORAL[-1][0][-1]])
def coral(P, N, cav, wide):
    c = flat(P, '#cc1a12') * (0.80 + 0.40 * noise(P, 3, 3))[:, None]; c = mix(c, lin('#ff9468'), 0.9 * smooth(0.10, 0.04, TIPS.query(P)[0])); c = mix(c, lin('#8a1420'), 0.7 * smooth(0.62, 0.70, noise(P, 14, 2, 6))); return worn(P, c, cav * 1.2, wide, lin('#4a0a18'), lin('#ff8a60'), 0.6)
HEAD.append(cq.mesh('coral', coral, M_CORAL))
# a scallop shell for a cockade, with a pearl in it
def scallop(q):
    q.add(inter(ell((0, 0.02, 0.0), (0.30, 0.10, 0.28)), half((0, 1, 0), 0.05)), 0); q.add(box((0, 0.0, -0.25), (0.13, 0.035, 0.055), r=0.02), 0.03)
    for i in range(9): a = (i - 4) * 0.30; q.crease([(0.03 * math.sin(a), -0.09, -0.20), (0.18 * math.sin(a), -0.10, -0.20 + 0.22 * math.cos(a)), (0.33 * math.sin(a), -0.05, -0.20 + 0.45 * math.cos(a))], 0.012, 0.026, n=10)
hp = lambda x, v: hull(0)(A([(x / 1.72 + 1) / 2]), A([v]))[0]
HEAD.append(small('scallop', (0.36, 0.16, 0.36), scallop, lambda P, N, a, b: SHELL(P, N, a * 1.3, b), M_SHELL, 0.0085, facing(hp(0.0, 0.50) + A((0, -0.10, 0)), (0, -1, 0.10)) @ Matrix.Scale(1.05, 4)))
HEAD.append(small('pearl', 0.12, lambda q: q.add(ell((0, 0, 0), 0.085), 0), PEARL, M_SHELL, 0.009, Matrix.Translation(hp(0.0, 0.50) + A((0, -0.24, -0.20)))))
# barnacles
def barn(q): q.add(chain([(0, 0.06, 0), (0, -0.03, 0), (0, -0.075, 0)], [0.135, 0.095, 0.066]), 0); q.cut(chain([(0, -0.22, 0), (0, -0.10, 0)], [0.062, 0.050]), 0.010)
def barn_p(P, N, cav, wide):
    a = np.arctan2(P[:, 2], P[:, 0]); r_ = np.hypot(P[:, 0], P[:, 2]); c = flat(P, '#efe8d4'); c = mix(c, lin('#a89c98'), 0.8 * (np.cos(a * 7) > 0.72) * (r_ > 0.085)); return mix(c, lin('#1c1822'), 0.97 * (r_ < 0.047) * (P[:, 1] < 0))
BN = small('barnacle', 0.18, barn, barn_p, M_SHELL, 0.008, AWAY)
for x, v, k in ((-0.86, 0.34, 1.35), (-0.64, 0.24, 0.95), (-1.06, 0.50, 0.95), (0.70, 0.62, 1.2), (0.90, 0.44, 0.9)): HEAD.append(put(BN, facing(hp(x, v) + A((0, -0.05, 0)), (0.5 * x, -1, 0.15)), k))
for p, k in (((0.52, -0.62, 1.66), 0.50), ((0.42, -0.72, 1.72), 0.36)): q0 = s.snap(A([p])); HEAD.append(put(BN, facing(q0[0], grad(s, q0)[0]), k))
for o in HEAD: o.matrix_world = HM @ o.matrix_world

# ---------------------------------------------------------------- body: a storm coat, buttoned up, its collar turned to the weather
b = Sculpt((-2.8, -1.7, -4.3), (2.8, 1.8, -0.8), 0.026)
b.add(ell((0, 0.35, -3.2), (1.55, 0.95, 1.75)), 0); b.add(chain([(0, 0.32, -1.95), (0.90, 0.32, -2.02), (1.62, 0.32, -2.25)], [0.50, 0.48, 0.46], 10), 0.35, True); b.add(cap((1.78, 0.3, -2.4), (2.10, 0.08, -4.2), 0.48, 0.42), 0.22, True); base = b.D.copy()
for x in (0.55, 1.05): b.crease([(x, -0.9, -2.3), (x * 1.08, -0.9, -3.0), (x, -0.9, -3.8)], 0.05, 0.055, True)
for i in range(3): b.crease([(1.50, -0.4, -2.75 - 0.32 * i), (1.95, -0.3, -2.95 - 0.32 * i), (2.4, 0.1, -2.9 - 0.32 * i)], 0.045, 0.055, True)
b.rough(0.03, 2.2, 3, 7); M_COAT = material('coat', 0.7, bump=0.25, bump_scale=30, spec=0.3)
def coat(P, N, cav, wide): return worn(P, flat(P, '#135a6e') * (0.65 + 0.7 * noise(P, 1.8, 3, 4))[:, None], cav * 1.3, wide, lin('#04141e'), lin('#4f9aac'), 0.9)
b.mesh('coat', coat, M_COAT); bb = Sculpt.__new__(Sculpt); bb.__dict__.update(b.__dict__); bb.D = ndimage.gaussian_filter(base, 2.0)
def on_body(P, lift): return bb.snap(A(P, float), lift, 30)
def collar(u, v):
    a = (u * 2 - 1) * 2.45; bk = 0.5 + 0.5 * np.cos(a); r = 0.88 + (0.34 - 0.06 * bk) * v; z = -1.85 - 0.12 * (1 - bk) + (0.95 + 0.10 * bk) * v * (1 - 0.35 * smooth(0.80, 1.0, np.abs(u * 2 - 1)))
    return np.stack([r * 1.22 * np.sin(a), 0.30 + r * 0.95 * np.cos(a), z], -1)
def collar_p(P, u, v): c = flat(P, '#0f4c60') * (0.75 + 0.5 * noise(P, 3, 3))[:, None]; e = np.minimum(1 - v, np.minimum(u, 1 - u) * 5.5); return mix(c, lin('#e2a63c'), 1.0 * ((e > 0.05) & (e < 0.13)))
sheet('collar', collar, 140, 40, collar_p, M_COAT, 0.08)
# epaulettes: brass boards with a fringe of rope
for sx in (1, -1):
    E0 = Matrix.Translation((1.70 * sx, 0.18, -1.80)) @ Euler((0.10, 0.34 * sx, 0)).to_matrix().to_4x4()
    small('board', (0.62, 0.62, 0.16), lambda q: (q.add(inter(cap((0, 0, -1), (0, 0, 1), 0.52), half((0, 0, 1), 0.045), half((0, 0, -1), 0.045)), 0), q.add(torus((0, 0, 0.02), 0.50, 0.062), 0.02), q.add(torus((0, 0, 0.04), 0.33, 0.026), 0.01)), BRASS, M_BRASS, 0.014, E0)
    for i in range(21):
        a = -math.pi * 0.98 + math.pi * 1.0 * i / 20 if sx > 0 else -math.pi * 0.02 - math.pi * 1.0 * i / 20; p = A(E0 @ Vector((0.50 * math.cos(a), 0.50 * math.sin(a), -0.03))); o_ = A((math.cos(a), math.sin(a), 0)); tube('fringe', spline([p, p + o_ * 0.09 + (0, 0, -0.16), p + o_ * 0.10 + (0, 0, -0.44)], 10), [0.045] * 9 + [0.030], M_BRASS, 8, '#e8b850' if i % 2 else '#c98a2c')
# the clasp: brass, a breaking wave
def clasp(q):
    q.add(inter(cap((0, -1, 0), (0, 1, 0), 0.34), half((0, 1, 0), 0.04), half((0, -1, 0), 0.04)), 0); q.add(torus((0, -0.04, 0), 0.315, 0.038, (math.pi / 2, 0, 0)), 0.012)
    t = np.linspace(0, 1.45 * math.pi * 2, 50); r = 0.215 * (1 - 0.80 * t / t[-1]); w = np.stack([-0.02 + r * np.cos(math.pi * 1.15 - t), np.full(50, -0.06), 0.02 + r * np.sin(math.pi * 1.15 - t)], 1); q.add(chain(w, 0.040 - 0.018 * np.linspace(0, 1, 50)), 0.008); q.add(chain([(-0.24, -0.05, -0.14), (-0.10, -0.06, -0.20), (0.06, -0.06, -0.17), (0.22, -0.05, -0.12)], [0.02, 0.036, 0.036, 0.02], 12), 0.01)
p = on_body([(-1.12, -1.1, -2.46)], 0.10)[0]; small('clasp', (0.38, 0.14, 0.38), clasp, BRASS, M_BRASS, 0.0085, facing(p + A((0, -0.10, 0)), (-0.30, -1, 0.10)) @ Matrix.Scale(1.0, 4))
for x, z in ((-0.50, -2.62), (0.62, -2.80), (-0.52, -3.10), (0.62, -3.28)): p = on_body([(x, -1.1, z)], 0.04)[0]; small('button', (0.16, 0.1, 0.16), lambda q: (q.add(ell((0, 0, 0), (0.13, 0.05, 0.13)), 0), q.add(torus((0, -0.02, 0), 0.115, 0.022, (math.pi / 2, 0, 0)), 0.01)), BRASS, M_BRASS, 0.009, facing(p, (0.3 * x, -1, 0.1)))

stage((0.0, 0, -0.45), 5.6, key=2700, fill=420, rim=2300, rim_col='#a8fff0', rim2=1300, fill_col='#8fb0e8')
shoot('oren')
