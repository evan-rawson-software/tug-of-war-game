# Shared bones of the sculpted commander portraits (clay_puppet.py, carved_idol.py): pose, camera, solid tubes, plaits, shingles, strips laid on a sculpt,
# and the render call. Sits on portrait_kit.py (signed-distance sculpting). Head parts are made in head space (face to -Y, chin z 0, eyes z 1.2) and
# posed by pose_head(); body parts in body space, turned by pose_body().
import sys, os, math, random
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'blender', 'v2', 'commanders')
sys.path.insert(0, KIT)
import portrait_kit as pk
from portrait_kit import *
from scipy.spatial import cKDTree
ARG = sys.argv
def opt(n, d=None): return ARG[ARG.index(n) + 1] if n in ARG else d

HEAD_M = Matrix.Translation((0, -0.12, -0.62)) @ Matrix.Translation((0, 0.2, 0)) @ Euler((0.03, -0.07, 0.42)).to_matrix().to_4x4() @ Matrix.Translation((0, -0.2, 0))
BODY_M = Matrix.Translation((0, 0.2, 0)) @ Euler((0, 0, 0.16)).to_matrix().to_4x4() @ Matrix.Translation((0, -0.2, 0))
def objs(): return set(bpy.context.scene.objects)
def pose(M, before):
    for o in objs() - before: o.matrix_world = M @ o.matrix_world
def to_view(M=HEAD_M):
    """The direction to the viewer, seen from inside a posed part."""
    d = M.to_3x3().inverted() @ Vector((0, -1, 0.033)); return A(d) / np.linalg.norm(A(d))

def camera(center=(0.03, 0, -0.47), height=5.6, focus=None, fstop=None):
    sc = bpy.context.scene; c = Vector(center); cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = 24 * 24.0 / height
    co.location = c + Vector((0, -24.0, 0.8)); co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 1024, 1280
    if fstop: cam.dof.use_dof = True; cam.dof.focus_distance = focus; cam.dof.aperture_fstop = fstop
def px(p, M=None):
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); q = Vector(p); q = M @ q if M is not None else q; v = wc(bpy.context.scene, bpy.context.scene.camera, q); return round(v.x * 1024), round((1 - v.y) * 1280)

# ---------- solid tubes ----------
def frames(P, ref=(0.15, -1.0, 0.05)):
    """Tangent, side and front along a curve; the front keeps near ref without twisting. ref may be one front for each point."""
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); F = np.zeros_like(P); f = A(ref, float) if np.ndim(ref) == 1 else None
    if np.ndim(ref) == 2: F = A(ref, float) - T * (T * A(ref, float)).sum(1, keepdims=True); F /= np.maximum(np.linalg.norm(F, axis=1, keepdims=True), 1e-6); return T, np.cross(T, F), F
    for i in range(len(P)): f = f - T[i] * (T[i] @ f); f /= max(np.linalg.norm(f), 1e-9); F[i] = f; f = 0.92 * f + 0.08 * A(ref, float)
    return T, np.cross(T, F), F

def solid(P, r, n=28, squash=1.0, cap_=6, prof=None, ref=(0.15, -1.0, 0.05), endk=(1.0, 1.0)):
    """A closed roll along P: (vertices, quads, u along 0..1, angle). squash flattens it front to back. prof(u, a) scales the radius. Round ends, endk long."""
    P = A(P, float); m = len(P); r = np.broadcast_to(A(r, float), (m,)).copy(); T, S, F = frames(P, ref); a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s /= max(s[-1], 1e-9)
    k = np.linspace(math.pi / 2, 0, cap_ + 1)[:-1]
    C = [P[0] - T[0] * r[0] * endk[0] * math.sin(q) for q in k] + list(P) + [P[-1] + T[-1] * r[-1] * endk[1] * math.sin(q) for q in k[::-1]]
    R = [r[0] * max(math.cos(q), 0.02) for q in k] + list(r) + [r[-1] * max(math.cos(q), 0.02) for q in k[::-1]]
    idx = [0] * cap_ + list(range(m)) + [m - 1] * cap_; C, R = A(C), A(R); S, F, u = S[idx], F[idx], s[idx]
    U, AN = np.meshgrid(u, a, indexing='ij'); q = np.ones_like(U) if prof is None else prof(U, AN)
    V = C[:, None] + (R[:, None] * q)[..., None] * (np.cos(a)[None, :, None] * S[:, None] + squash * np.sin(a)[None, :, None] * F[:, None])
    M = len(C); i, j = np.meshgrid(np.arange(M - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % n
    Q = np.stack([i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j], 1); V = V.reshape(-1, 3)
    return V, Q, U.ravel(), AN.ravel()

def normals(V, Q):
    n = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]); N = np.zeros_like(V)
    for k in range(4): np.add.at(N, Q[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

class Bag:
    """Many small meshes put in one object."""
    def __init__(s): s.V, s.Q, s.C, s.n = [], [], [], 0
    def add(s, V, Q, C): s.V.append(V); s.Q.append(Q + s.n); s.C.append(np.broadcast_to(C, V.shape)); s.n += len(V)
    def mesh(s, name, mat): return raw_mesh(name, np.concatenate(s.V), np.concatenate(s.Q), np.clip(np.concatenate(s.C), 0, 1), mat)

def plait_paths(path, w, turns, m, taper=0.35, wide=0.72, deep=0.42, phase=0.0):
    """The three strands of a plait: ([three centre lines], centre line, tangents, width along it)."""
    P = spline(path, m); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T, S, F = frames(P); W = w * (1 - taper * s / s[-1]); L = []
    for j in range(3):
        a = 2 * math.pi * (turns * s / s[-1] + j / 3) + phase; L.append(P + S * (W * wide * np.sin(a))[:, None] + F * (W * deep * np.sin(2 * a))[:, None])
    return L, P, T, W

def strip(s, pts, w, t, name, paint, mat, sym=False, n=24, h=None, wob=0.0, seed=0, k=0.03):
    """A flat strip w wide and t thick laid on the sculpt s along pts. w may be one width for each point."""
    P = s.snap(spline(pts, n)).astype(np.float32); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, np.size(w)), np.atleast_1d(w)); hh = h or s.h * 0.6; pad = float(W.max()) + t + 0.08
    q = Sculpt(P.min(0) - pad, P.max(0) + pad, hh); X = np.stack(np.meshgrid(*q.ax, indexing='ij'), -1).reshape(-1, 3)
    d0 = ndimage.map_coordinates(s.D, ((X - s.lo) / s.h).T, order=1, mode='nearest'); d1 = chain(P, W)[0](X[:, 0], X[:, 1], X[:, 2])
    if wob: d1 = d1 + wob * 2 * (noise(X, 5, 2, seed) - 0.5)
    a, b = np.abs(d0) - t, d1; hk = np.maximum(k - np.abs(a - b), 0) / k; q.D = (np.maximum(a, b) + hk * hk * k / 4).reshape(q.D.shape).astype(np.float32)
    return q.mesh(name, paint, mat, clean=False)

def scatter(obj, gap, keep=None, tries=60000, seed=1):
    """Points spread evenly on an object, at least gap (a number or a function of the points) apart: (points, normals)."""
    st = np.random.get_state(); np.random.seed(seed); P, N = on_surface(obj, tries, keep); np.random.set_state(st)
    g = gap(P) if callable(gap) else np.full(len(P), gap); T = cKDTree(P); dead = np.zeros(len(P), bool); out = []
    for i in range(len(P)):
        if dead[i]: continue
        out.append(i); dead[T.query_ball_point(P[i], g[i])] = True
    return P[out], N[out]

# ---------- the picture ----------
def light(name, loc, target, size, power, col, spread=None, size_y=None):
    o = area(name, loc, target, size, power, col)
    if size_y: o.data.shape = 'RECTANGLE'; o.data.size_y = size_y
    if spread: o.data.spread = spread
    return o

def render(out, samples=48, look='Khronos PBR Neutral', exposure=0.0, bounces=6):
    """--half: half size. --crop x0,y0,x1,y1: only that box, in pixels of the full 1024 x 1280. --s N: samples. --o FILE."""
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; r.threads_mode = 'FIXED'; r.threads = 2
    r.resolution_x, r.resolution_y = 1024, 1280; r.resolution_percentage = 50 if '--half' in ARG else int(opt('--scale', 100)); r.film_transparent = True
    c = sc.cycles; c.samples = int(opt('--s', samples)); c.use_adaptive_sampling = True; c.adaptive_threshold = float(opt('--thr', 0.03)); c.use_denoising = True; c.max_bounces = bounces; c.sample_clamp_indirect = 4
    sc.view_settings.view_transform = look; sc.view_settings.exposure = exposure
    if '--crop' in ARG:
        x0, y0, x1, y1 = [float(v) for v in opt('--crop').split(',')]; r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1024, x1 / 1024, 1 - y1 / 1280, 1 - y0 / 1280
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'; r.filepath = opt('--o', out); bpy.ops.render.render(write_still=True)
