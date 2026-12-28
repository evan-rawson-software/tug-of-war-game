"""The bust for "Broad Brush": a stylised rebuild of Magra (big jaw, big eyes, fat plaits, hair and fur as a few carved shapes) and its light layers.
python3 sculpt.py [--quick] [--half]  ->  work/L.npz (light from the left / from behind right / sky, normals, object ids, own colour)."""
import sys, os
sys.path.insert(0, os.environ.get('KIT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'blender', 'v2', 'commanders')))      # portrait_kit.py of the game's commander scripts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *
start(5); HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; os.makedirs(HERE + 'work', exist_ok=True)
M = {}
def mat(kind): 
    if kind not in M: M[kind] = material(kind, 1.0, spec=0.0); M[kind].name = kind
    return M[kind]
def plain(P, N, a, b): return np.full((len(P), 3), .5, np.float32)
def mouth_y(x): return -1.05 + 0.9 * x * x

def tube(name, P, r, m_, n=16):
    """A closed tube whose frame is carried along the path, so that it never twists."""
    P = A(P, float); k = len(P); r = np.broadcast_to(A(r, float), (k,)); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    u = np.cross(T[0], (0.9, 0.3, 0.1)); u /= np.linalg.norm(u); U = []
    for t_ in T: u = u - t_ * (u @ t_); u /= np.linalg.norm(u); U.append(u)
    U = A(U); W = np.cross(T, U); a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = (P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3); V = np.vstack([V, P[:1], P[-1:]]); e = k * n
    F = [f for i in range(k - 1) for j in range(n) for f in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))] + [(e, (j + 1) % n, j) for j in range(n)] + [(e + 1, (k - 1) * n + j, (k - 1) * n + (j + 1) % n) for j in range(n)]
    return raw_mesh(name, V, F, np.full((len(V), 3), .5), m_)
# ---- head
s = Sculpt((-2.1, -1.6, -1.5), (2.1, 1.5, 2.7), 0.02)
s.add(ell((0, 0.16, 1.62), (0.84, 1.0, 0.82)), 0); s.add(ell((0, -0.26, 1.0), (0.70, 0.62, 0.8)), 0.25)
s.add(chain([(0.72, 0.05, 0.85), (0.74, -0.22, 0.38), (0.50, -0.70, 0.05), (0, -0.90, -0.02)], [0.24, 0.29, 0.27, 0.26], 10), 0.2, sym=True)
s.add(box((0, -0.98, 0.03), (0.30, 0.16, 0.16), r=0.1), 0.15)
s.add(ell((0.50, -0.74, 0.90), (0.27, 0.22, 0.20), (0, 0.35, 0.5)), 0.12, sym=True)
s.add(chain([(0.08, -0.95, 1.47), (0.36, -0.96, 1.62), (0.70, -0.62, 1.50)], [0.09, 0.115, 0.08], 8), 0.14, sym=True)
s.add(ell((0, -0.62, 0.52), (0.58, 0.44, 0.34)), 0.2)
s.add(cap((0, 0.3, 0.5), (0, 0.42, -1.2), 0.55, 0.74), 0.25); s.add(cap((0.55, 0.15, 0.55), (0.14, -0.35, -1.0), 0.13, 0.12), 0.15, sym=True); s.add(cap((0.3, 0.45, -0.6), (1.9, 0.5, -1.5), 0.45, 0.5), 0.3, sym=True)
s.add(chain([(0, -0.92, 1.42), (0, -1.08, 1.17), (0, -1.24, 0.95)], [0.10, 0.11, 0.155], 8), 0.1); s.add(ell((0.18, -1.11, 0.885), (0.11, 0.15, 0.10)), 0.07, sym=True)
EC, ER = (0.345, -0.78, 1.2), 0.215
s.push((0.345, -0.98, 1.24), (0.25, 0.2, 0.17), -0.10, sym=True); s.add(ell(EC, ER + 0.045), 0.04, sym=True)
s.cut(inter(ell((0.35, -0.98, 1.075), (0.265, 0.3, 0.24), (0, 0.09, 0)), ell((0.35, -0.98, 1.33), (0.27, 0.3, 0.24), (0, 0.04, 0))), 0.012, sym=True)
s.push((0.42, -0.9, 1.68), (0.26, 0.2, 0.1), 0.06)
s.crease([(0.07, -1.0, 1.36), (0.10, -0.98, 1.56)], 0.03, 0.045, sym=True, n=5)
s.crease([(0.15, -0.99, 1.02), (0.36, -1.0, 0.925), (0.58, -0.80, 0.99)], 0.032, 0.055, sym=True, n=10)      # bags, crow's feet, a frown
for p, q, d in (((0.63, -0.76, 1.24), (0.86, -0.46, 1.36), 0.05), ((0.63, -0.76, 1.17), (0.90, -0.42, 1.18), 0.055), ((0.61, -0.78, 1.10), (0.84, -0.50, 1.00), 0.045)): s.crease([p, q], 0.026, d, sym=True, n=5)
for z, w, d in ((1.80, 0.5, 0.055), (1.94, 0.42, 0.045)): s.crease([(-w, -0.62, z - 0.02), (0, -0.85, z - 0.02), (w * 1.1, -0.55, z + 0.03)], 0.04, d)
XM = 0.56; gx = np.linspace(-0.49, 0.49, 15); gz = 0.40 + 0.95 * gx ** 2 + 0.06 * gx; arch = np.maximum(1 - (gx / XM) ** 2, 0) ** 0.6
up = [(x, mouth_y(x) - 0.015, z + 0.15 * k + 0.035) for x, z, k in zip(gx, gz, arch)]; dn = [(x, mouth_y(x), z - 0.15 * k - 0.03) for x, z, k in zip(gx, gz, arch)]
s.add(chain(up, 0.06), 0.07); s.add(chain(dn, 0.075), 0.07); s.add(ell((0.66, -0.66, 0.7), (0.11, 0.14, 0.16)), 0.1, sym=True)
op = 0.142 * np.maximum(1 - (gx / 0.51) ** 2, 0) ** 0.6 + 0.02
for dy in (-0.12, 0.0, 0.12, 0.22): s.cut(chain([(x * (1 - 0.3 * max(dy, 0)), mouth_y(x) + dy, z) for x, z in zip(gx, gz)], op), 0.015)
s.crease([(0.28, -1.06, 1.0), (0.48, -0.98, 0.84), (0.66, -0.78, 0.62), (0.68, -0.7, 0.42)], 0.045, 0.09, sym=True, n=18)
for sx in (1, -1):
    m = lambda p: (p[0] * sx, p[1], p[2]); s.add(chain([m((0.8, 0.12, 1.12)), m((1.18, 0.2, 1.3)), m((1.74, 0.42, 1.52))], [0.2, 0.21, 0.02], 10), 0.08); s.cut(chain([m((0.92, -0.06, 1.2)), m((1.22, -0.02, 1.33)), m((1.54, 0.18, 1.46))], [0.1, 0.12, 0.03], 8), 0.03)
s.cut(cap((1.36, 0.0, 1.17), (1.4, 0.6, 1.2), 0.08), 0.02)
HEAD = [s.mesh('head', plain, mat('skin'))]
for sx in (1, -1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=ER, location=(EC[0] * sx, EC[1], EC[2])); o = bpy.context.active_object; o.name = f'eye{sx}'; o.data.materials.append(mat('eye')); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; HEAD.append(o)
t = Sculpt((-0.8, -1.55, 0.0), (0.8, -0.3, 1.3), 0.014)
for i, x in enumerate((-0.38, -0.21, 0.0, 0.21, 0.38)):
    z = 0.40 + 0.95 * x * x + 0.06 * x; o_ = 0.142 * (1 - (x / 0.56) ** 2) ** 0.6; w = 0.100 if abs(x) < 0.3 else 0.075
    t.add(box((x, mouth_y(x) + 0.075, z + o_ * 0.62 + 0.03), (w, 0.045, 0.10), (0.1, 0, 1.5 * x), 0.03), 0.0); t.add(box((x * 0.97 + .03, mouth_y(x) + 0.09, z - o_ * 0.72 - 0.03), (w * .93, 0.045, 0.075), (-0.1, 0, 1.5 * x), 0.028), 0.0)
HEAD.append(t.mesh('teeth', plain, mat('teeth')))
t = Sculpt((-0.8, -1.55, 0.0), (0.8, -0.3, 1.3), 0.014)
for sx in (1, -1): t.add(chain([(0.42 * sx, -0.90, 0.36), (0.48 * sx, -1.06, 0.54), (0.52 * sx, -1.09, 0.74), (0.51 * sx, -1.02, 0.90 - 0.03 * sx)], [0.10, 0.108, 0.08, 0.012], 14), 0.02)
HEAD.append(t.mesh('tusks', plain, mat('tusk')))
g = Sculpt((0.2, -1.4, 0.5), (0.8, -0.8, 1.2), 0.012); g.add(chain([(0.515, -1.09, 0.70), (0.515, -1.03, 0.86)], [0.10, 0.035]), 0); g.add(torus((0.515, -1.09, 0.69), 0.088, 0.03, (0.25, 0, 0)), 0.01); HEAD.append(g.mesh('cap', plain, mat('brass')))
# ---- hair: a cap (the combed strokes on it are laid in hands.py) and a fat crown plait: leaf-shaped lobes in two rows, left and right in turn, both halves climbing to the brow tent
h = Sculpt((-1.3, -1.2, 0.6), (1.3, 1.5, 3.0), 0.03); h.add(ell((0, 0.24, 1.66), (0.88, 0.98, 0.84)), 0)
hy = lambda x: 2.05 - 0.95 * abs(x) ** 1.7
HEAD.append(h.mesh('hair', plain, mat('hair')))
def plait(name, path, w, turns, toks, core='hair', taper=0.35, end=True):
    m_ = 110; P = spline(path, m_); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); S_ = np.r_[0, np.cumsum(seg)]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    F = A((0.15, -1.0, 0.05)); F = F - T * (T @ F)[:, None]; F /= np.linalg.norm(F, axis=1, keepdims=True); Si = np.cross(T, F); W_ = w * (1 - taper * S_ / S_[-1]); out = []
    for j in range(3):
        a = 2 * math.pi * (turns * S_ / S_[-1] + j / 3); c = P + Si * (W_ * 0.70 * np.sin(a))[:, None] + F * (W_ * 0.42 * np.sin(2 * a))[:, None]; out.append(tube(f'{name}_{j}', c, W_ * 0.60, mat(core), n=20))
    for f, k in toks:
        i = int(f * (m_ - 1)); r = Vector(T[i]).to_track_quat('Z', 'Y').to_euler(); q = Sculpt(P[i] - W_[i] * 1.9, P[i] + W_[i] * 1.9, 0.02)
        if k == 'brass': [q.add(torus(P[i] + T[i] * e, W_[i] * 0.98, 0.075, r), 0.02) for e in (-0.075, 0.075)]
        else: q.add(torus(P[i], W_[i] * 0.88, W_[i] * .52, r), 0.02)
        q.add(ell(P[i], W_[i] * 0.95), 0.0); out.append(q.mesh(f'{name}_{f}', plain, mat(k)))
    if end:
        e, d = P[-1], T[-1]; q = Sculpt(e - .7, e + .7, 0.025); q.add(chain([e, e + d * .22, e + d * .5], [W_[-1] * .8, W_[-1] * 1.05, 0.02], 8), 0); out.append(q.mesh(name + '_tail', plain, mat(core)))
    return out
def crown(path, w, n, toks):
    m_ = 200; P = spline(path, m_); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); F = A((0.15, -1.0, 0.05)); F = F - T * (T @ F)[:, None]; F /= np.linalg.norm(F, axis=1, keepdims=True); S_ = np.cross(T, F); out = [tube('crowncore', P, w * .62, mat('hair'))]
    at = lambda t_, s_, f_: (lambda i_: P[i_] + S_[i_] * w * s_ + F[i_] * w * f_)(int(np.clip(t_, 0, 1) * (m_ - 1)))
    for half in (0, 1):
        for k in range(n):
            u = k / n * .5; d = .5 / n; g = (lambda v: v) if half == 0 else (lambda v: 1 - v); s_ = 1 if k % 2 else -1; q = [at(g(u - d * .8), s_ * 1.0, -.10), at(g(u + d * .15), s_ * .88, .34), at(g(u + d * 1.0), s_ * .34, .66), at(g(u + d * 1.75), -s_ * .22, .52)]
            out.append(tube(f'pc{half}{k}', spline(q, 14), np.interp(np.linspace(0, 1, 14), [0, .35, .7, 1], [.32, .60, .50, .08]) * w, mat('hair'), 14))
    for f, k in toks:
        i = int(f * (m_ - 1)); r = Vector(T[i]).to_track_quat('Z', 'Y').to_euler(); q = Sculpt(P[i] - w * 2.1, P[i] + w * 2.1, 0.02); c = P[i] + F[i] * w * .12
        if k == 'brass': [q.add(torus(c + T[i] * e, w * 1.02, 0.075, r), 0.02) for e in (-0.075, 0.075)]
        else: q.add(torus(c, w * 0.92, w * .50, r), 0.02)
        q.add(ell(c, w * .9), 0.0); out.append(q.mesh(f'crown_{f}', plain, mat(k)))
    return out
HEAD += crown([(1.02 * math.sin(a), 0.02 - 0.30 * math.cos(a), 1.6 + 0.90 * math.cos(a)) for a in np.linspace(-1.66, 1.66, 11)], 0.265, 9, ((.13, 'brass'), (.34, 'blue'), (.67, 'red'), (.88, 'brass')))
for sx in (1, -1): c = A((1.08 * sx, 0.1, 0.94)); q = Sculpt(c - .3, c + .3, 0.016); q.add(torus(c, 0.15, 0.04, (math.pi / 2, 0, 0.6 * sx)), 0); HEAD.append(q.mesh(f'ring{sx}', plain, mat('brass')))
group_turn(0.42, (0, 0.2, 0), 0.03, -0.07, HEAD)
for o in HEAD: o.matrix_world = Matrix.Translation((0, -0.12, -0.62)) @ o.matrix_world
# ---- body
BODY0 = set(bpy.context.scene.objects)
b = Sculpt((-3.0, -1.6, -4.4), (3.0, 1.9, -0.5), 0.035); b.add(ell((0, 0.35, -3.0), (1.95, 1.15, 1.9)), 0); b.add(ell((1.95, 0.4, -2.5), (0.85, 0.85, 1.2)), 0.4, True); b.add(ell((0.6, -0.45, -2.9), (0.75, 0.62, 0.7)), 0.35, True); base = b.D.copy(); b.mesh('tunic', plain, mat('tunic'))
GX, GY, GZ = np.meshgrid(*b.ax, indexing='ij', sparse=True)
def layer(name, off, t, reg, k):
    q = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, 0.035 / (1.7 if QUICK else 1)); q.h = b.h; q.ax = b.ax; q.n = b.n; q.D = np.maximum(np.abs(base - off) - t, reg(GX, GY, GZ)).astype(np.float32); q.D = ndimage.gaussian_filter(q.D, 0.7); q.mesh(name, plain, mat(k))
layer('hide1', 0.08, 0.05, lambda x, y, z: np.maximum(x * 0.8 - (z + 2.35) * 0.6, z + 1.5), 'hide1'); layer('hide2', 0.2, 0.055, lambda x, y, z: np.maximum(-(x * 0.75 + (z + 2.2) * 0.65), z + 1.55), 'hide2')
m = Sculpt((-3.1, -1.6, -3.4), (3.1, 2.0, 0.3), 0.05); m.add(chain([(0.95, -0.95, -2.0), (1.0, -0.55, -1.25), (0.9, 0.3, -0.75), (0, 0.85, -0.45)], [0.28, 0.36, 0.42, 0.42], 14), 0.2, True); m.add(ell((1.75, 0.35, -1.75), (0.95, 0.95, 0.72), (0, 0.5, 0)), 0.3, True); m.add(ell((2.2, 0.35, -2.4), (0.62, 0.85, 0.95), (0, 0.1, 0)), 0.3, True); mo = m.mesh('mantle', plain, mat('fur'))
P, N = on_surface(mo, 5000, lambda P, N: (N[:, 1] < 0.45)); keep = []
for i in range(len(P)):
    if all(np.sum((P[i] - P[j]) ** 2) > (0.27 if abs(P[i, 0]) > 1.1 else 0.23) ** 2 for j in keep): keep.append(i)
P, N = P[keep], N[keep]; d = np.stack([np.sign(P[:, 0]) * (0.35 + 0.25 * np.abs(P[:, 0])), np.full(len(P), -0.45), np.full(len(P), -0.8)], 1); nk = np.abs(P[:, 0]) < 1.15; d[nk] = np.stack([np.sign(P[nk, 0]) * 0.8, np.full(nk.sum(), -0.45), np.full(nk.sum(), -0.4)], 1); d -= N * (d * N).sum(1, keepdims=True) * .9; d /= np.linalg.norm(d, axis=1, keepdims=True)
for i in range(len(P)):   # the pelt: big leaf-shaped tufts
    L = 0.62 * random.uniform(.85, 1.25); dd = d[i] + N[i] * .30 + np.random.randn(3) * .14; q = [P[i] - dd * .1, P[i] + dd * L * .4 + N[i] * .05, P[i] + dd * L * .75 + A((0, 0, -.04)), P[i] + dd * L + A((0, 0, -.14))]; tube(f'tuft{i}', spline(q, 12), np.interp(np.linspace(0, 1, 12), [0, .4, 1], [0.08, 0.155, 0.004]), mat('fur'), n=10)
def on_body(p, lift):
    p = A(p, float)
    for _ in range(30):
        i = np.clip(((p - b.lo) / b.h), 3, A(b.D.shape) - 5); e = 1.0; f = lambda v: ndimage.map_coordinates(base, v[:, None], order=1)[0]; g = A([f(i + e * v) - f(i - e * v) for v in np.eye(3)]); g /= max(np.linalg.norm(g), 1e-6); p = p - g * (f(i) - lift) * 0.8
    return p
an = np.linspace(-1.15, 1.15, 25); c1 = np.stack([0.95 * np.sin(an), -0.62 - 0.55 * np.cos(an), -0.95 - 0.65 * np.cos(an) ** 1.3], 1); c1 = A([on_body(p, 0.30) if p[2] < -1.35 else p for p in c1]); tube('cord', spline(c1, 60), 0.045, mat('cord'), 8)
for k in (0, 1, 3, 4):
    p = c1[6 + 3 * k]; q = Sculpt(p - .55, p + .55, 0.02); q.add(chain([p + A((0, -0.05, 0.02)), p + A((0.02, -0.1, -0.2)), p + A((0.05, -0.05, -0.42))], [0.10, 0.09, 0.015], 8), 0); q.mesh(f'fang{k}', plain, mat('bone'))
c = c1[12] + A((0, -0.14, -0.32)); q = Sculpt(c - .46, c + .46, 0.015); q.add(inter(ell(c + A((0, 0.55, 0)), 0.66), box(c, (0.38, 0.13, 0.38), r=0.02), cap(c + A((0, -1, 0)), c + A((0, 1, 0)), 0.35)), 0); q.add(torus(c + A((0, -0.03, 0)), 0.33, 0.055, (math.pi / 2, 0, 0)), 0.02); q.mesh('disc', plain, mat('brass'))
q = Sculpt(c - .46, c + .46, 0.015); [q.add(cap(c + A((a[0], -0.115, a[1])), c + A((e[0], -0.115, e[1])), 0.033), 0.01) for a, e in (((-0.17, -0.12), (0.035, 0.2)), ((0.17, -0.12), (-0.035, 0.2)), ((-0.19, -0.12), (0.19, -0.12)))]; q.mesh('sign', plain, mat('sign'))
for k in range(8):
    x = -0.7 + 0.30 * k; z = -2.2 - x * 0.75 / 0.65; p = on_body((x - 0.03, -1.4, z - 0.08), 0.16); e = on_body((x + 0.12, -1.4, z + 0.11), 0.30); tube(f'st{k}', [p, (p + e) / 2 + A((0, -.05, 0)), e], 0.04, mat('bone'), 8)
group_turn(0.16, (0, 0.2, 0), only=[o for o in bpy.context.scene.objects if o not in BODY0])
plait('pl', [(1.02, 0.1, 0.55), (1.24, -0.3, -0.05), (1.32, -0.95, -0.85), (1.22, -1.5, -1.7), (1.08, -1.72, -2.45)], 0.25, 3.3, ((.32, 'blue'), (.56, 'brass'), (.78, 'boneb'), (.985, 'brass')))
plait('pr', [(-0.80, -0.3, 0.45), (-1.04, -0.6, -0.1), (-1.18, -1.05, -0.85), (-1.08, -1.5, -1.6), (-0.9, -1.7, -2.3)], 0.25, 3.3, ((.27, 'brass'), (.52, 'red'), (.78, 'blue'), (.985, 'brass')))
plait('pl2', [(1.05, 0.3, 0.5), (1.52, 0.0, -0.15), (1.78, -0.55, -0.95), (1.76, -1.1, -1.75)], 0.155, 3, ((.45, 'boneb'), (.7, 'red'), (.985, 'brass')))
plait('pr2', [(-0.9, 0.0, 0.45), (-1.36, -0.15, -0.2), (-1.68, -0.6, -0.95), (-1.70, -1.1, -1.65)], 0.155, 3, ((.42, 'blue'), (.7, 'brass'), (.985, 'brass')))
# ---- light layers: red = the sun from the upper left, green = a cool light from behind right, blue = the open sky
stage((0.03, 0, -0.47), 5.6); sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'LIGHT': bpy.data.objects.remove(o)
def sun(d, e, c, ang):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = ang; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
sun((0.75, 0.75, -0.80), 3.2, (1, 0, 0), .06); sun((-0.9, -0.55, -0.15), 3.2, (0, 1, 0), .1)
bg = sc.world.node_tree.nodes['Background']; [sc.world.node_tree.links.remove(k) for k in list(bg.inputs[0].links)]; bg.inputs[0].default_value = (0, 0, 1, 1); bg.inputs[1].default_value = 1
for i, o in enumerate(o for o in sc.objects if o.type == 'MESH'): o.pass_index = i + 1
for v in M.values():
    n_ = v.node_tree.nodes['Principled BSDF']; [v.node_tree.links.remove(k) for k in list(n_.inputs['Base Color'].links)]; n_.inputs['Base Color'].default_value = (.8, .8, .8, 1)
import exr; k = .5 if '--half' in sys.argv else 1; r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x, r.resolution_y = int(1024 * k), int(1280 * k); r.threads_mode = 'FIXED'; r.threads = 2; cy = sc.cycles; cy.samples = 24; cy.use_denoising = False; cy.max_bounces = 1; cy.diffuse_bounces = 1; sc.view_settings.view_transform = 'Standard'
v = bpy.context.view_layer; v.use_pass_normal = v.use_pass_object_index = v.use_pass_z = True; i = r.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.exr_codec = 'NONE'; i.use_exr_interleave = True; i.color_depth = '16'
r.filepath = HERE + 'work/L.exr'; bpy.ops.render.render(write_still=True); e = exr.read_exr(r.filepath); os.remove(r.filepath); g = {k_.split('.', 1)[1]: v_ for k_, v_ in e.items()}
import json; names = {o.pass_index: o.data.materials[0].name for o in sc.objects if o.type == 'MESH'}; onames = {o.pass_index: o.name for o in sc.objects if o.type == 'MESH'}
np.savez(HERE + 'work/L.npz', L=np.stack([g['Combined.' + c_] for c_ in 'RGBA'], 2), n=np.stack([g['Normal.' + c_] for c_ in 'XYZ'], 2), z=g['Depth.Z' if 'Depth.Z' in g else 'Depth.V'], id=np.round(g[[k_ for k_ in g if k_.startswith(('IndexOB', 'Object Index'))][0]]).astype('i4'), kinds=json.dumps(names), names=json.dumps(onames))
from PIL import Image; q = np.stack([g['Combined.' + c_] for c_ in 'RGBA'], 2); o_ = q[..., :1] * [.75, .7, .55] + q[..., 1:2] * [.1, .2, .3] + q[..., 2:3] * [.18, .22, .3]; Image.fromarray((np.clip(o_, 0, 1) ** (1 / 2.2) * 255).astype('u1')).save(HERE + 'work/L.png')
