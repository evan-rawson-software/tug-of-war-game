# Helpers for the commanders' bust portraits: sculpt a person out of soft shapes, paint them by hand rules, light and
# render them in Cycles, and finish the picture as a painting. Each portrait is a script here (magra.py, odrane.py ...):
#
#   BL_THREADS=2 /home/claude/bl/bin/python magra.py [--quick] [--out DIR]
#
# needs: pip install bpy numpy pillow scikit-image (which brings scipy)
#
# Units: 1 = 10 cm. The person faces -Y, up is +Z, their own left is +X. A human head goes from the chin at z 0 to the
# crown at z 2.3, eyes at z 1.15.
#
# - Sculpt: a distance field on a grid. add / cut melt shapes (ell, cap, chain, box, torus) in or out with a soft seam k; push, ridge and
#   crease work like brushes on the surface near them. mesh() turns it into an object and gives every vertex a colour from a paint function.
# - strands / fur / braid: real hair curves.
# - stage: camera, key light top left, soft rim, the same for every commander. shoot: render, paint filter, 512 x 640 webp.
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Euler
from scipy import ndimage
from skimage import measure

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
QUICK = '--quick' in sys.argv     # rough shapes, small picture; --mid: fine shapes, small picture
MID = QUICK or '--mid' in sys.argv
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else '/tmp/bw/portraits'
A = np.asarray


def start(seed=5):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed); np.random.seed(seed)


def lin(h):
    """'#rrggbb' to linear rgb."""
    h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


# ---------- noise ----------
_LAT = np.random.RandomState(11).rand(32, 32, 32).astype(np.float32)

def noise(P, scale=1.0, octaves=3, seed=0, stretch=(1, 1, 1)):
    """Smooth noise in 0..1 at points P (n, 3)."""
    Q = P * A(stretch) * scale + seed * 7.31
    out = np.zeros(len(P), np.float32); a, t = 1.0, 0.0
    for _ in range(octaves):
        out += a * ndimage.map_coordinates(_LAT, (Q % 32).T, order=1, mode='grid-wrap'); t += a
        a *= 0.5; Q = Q * 2.03 + 3.7
    return out / t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---------- shapes: (distance function, low corner, high corner) ----------
def _rot(rot): return np.array(Euler(rot, 'XYZ').to_matrix(), np.float32)

def ell(c, r, rot=(0, 0, 0)):
    c = A(c, np.float32); r = A(r if np.ndim(r) else (r, r, r), np.float32); M = _rot(rot); m = float(max(r))
    def f(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        a = M[0, 0] * x + M[1, 0] * y + M[2, 0] * z; b = M[0, 1] * x + M[1, 1] * y + M[2, 1] * z; d = M[0, 2] * x + M[1, 2] * y + M[2, 2] * z
        k0 = np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2 + (d / r[2]) ** 2)
        k1 = np.sqrt((a / r[0] ** 2) ** 2 + (b / r[1] ** 2) ** 2 + (d / r[2] ** 2) ** 2)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-5)
    return f, c - m, c + m

def cap(a, b, ra, rb=None):
    a, b = A(a, np.float32), A(b, np.float32); rb = ra if rb is None else rb; d = b - a; L = max(float(d @ d), 1e-9)
    def f(x, y, z):
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / L, 0, 1)
        return np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)
    m = max(ra, rb); return f, np.minimum(a, b) - m, np.maximum(a, b) + m

def spline(pts, n=16):
    """A smooth curve through pts (Catmull-Rom)."""
    P = A(pts, np.float64); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); k = len(P) - 3; out = []
    for t in np.linspace(0, k, n):
        i = min(int(t), k - 1); u = t - i; a, b, c, d = P[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return A(out)

def chain(pts, r, n=0):
    """A tube through pts. r: one radius or one for each point. n > 0: smoothed to n points."""
    P = A(pts, np.float32); R_ = np.broadcast_to(A(r, np.float32), (len(P),)).copy()
    if n:
        R_ = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(P)), R_); P = spline(P, n).astype(np.float32)
    seg = [cap(P[i], P[i + 1], float(R_[i]), float(R_[i + 1]))[0] for i in range(len(P) - 1)]
    def f(x, y, z):
        d = seg[0](x, y, z)
        for s in seg[1:]: d = np.minimum(d, s(x, y, z))
        return d
    m = R_.max(); return f, P.min(0) - m, P.max(0) + m

def box(c, half, rot=(0, 0, 0), r=0.02):
    c = A(c, np.float32); h = A(half, np.float32) - r; M = _rot(rot); m = float(np.linalg.norm(half))
    def f(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        q = [np.abs(M[0, i] * x + M[1, i] * y + M[2, i] * z) - h[i] for i in range(3)]
        return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
    return f, c - m, c + m

def torus(c, R_, r, rot=(0, 0, 0), sq=1.0):
    """A ring round its own z. sq < 1 squashes it along its y."""
    c = A(c, np.float32); M = _rot(rot); m = R_ + r
    def f(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        a, b, d = [M[0, i] * x + M[1, i] * y + M[2, i] * z for i in range(3)]
        return np.sqrt((np.sqrt(a * a + (b / sq) ** 2) - R_) ** 2 + d * d) - r
    return f, c - m, c + m

def shell(p, t):
    """The skin of a shape, t thick on either side."""
    f, lo, hi = p; return (lambda x, y, z: np.abs(f(x, y, z)) - t), lo - t, hi + t

def inter(p, *qs):
    """Where all the shapes overlap."""
    def f(x, y, z):
        d = p[0](x, y, z)
        for q in qs: d = np.maximum(d, q[0](x, y, z))
        return d
    return f, p[1], p[2]

def minus(p, *qs):
    def f(x, y, z):
        d = p[0](x, y, z)
        for q in qs: d = np.maximum(d, -q[0](x, y, z))
        return d
    return f, p[1], p[2]

def half(n, d):
    """The side of a plane where p . n < d."""
    n = A(n, np.float32); n = n / np.linalg.norm(n)
    return (lambda x, y, z: x * n[0] + y * n[1] + z * n[2] - d), A((-99,) * 3), A((99,) * 3)


class Sculpt:
    def __init__(self, lo, hi, h=0.02):
        h = h * (1.7 if QUICK else 1.0)
        self.h, self.lo = h, A(lo, np.float32)
        self.n = np.ceil((A(hi) - A(lo)) / h).astype(int) + 1
        self.ax = [self.lo[i] + h * np.arange(self.n[i], dtype=np.float32) for i in range(3)]
        self.D = np.full(self.n, 9.0, np.float32)

    def _at(self, p, pad, sx):
        f, lo, hi = p
        lo, hi = A(lo, float).copy(), A(hi, float).copy()
        if sx < 0: lo[0], hi[0] = -hi[0], -lo[0]
        a = np.clip(np.floor((lo - pad - self.lo) / self.h).astype(int), 0, self.n); b = np.clip(np.ceil((hi + pad - self.lo) / self.h).astype(int) + 1, 0, self.n)
        if (b <= a).any(): return None, None
        s = tuple(slice(i, j) for i, j in zip(a, b))
        X, Y, Z = np.meshgrid(*[ax[k] for ax, k in zip(self.ax, s)], indexing='ij', sparse=True)
        return s, np.broadcast_to(f(X * sx, Y, Z), self.D[s].shape)

    def add(self, p, k=0.1, sym=False):
        for sx in (1, -1) if sym else (1,):
            s, d = self._at(p, k + 0.12, sx)
            if s is None: continue
            a = self.D[s]; h = np.maximum(k - np.abs(a - d), 0) / max(k, 1e-6)
            self.D[s] = np.minimum(a, d) - h * h * k / 4
        return self

    def cut(self, p, k=0.05, sym=False):
        for sx in (1, -1) if sym else (1,):
            s, d = self._at(p, k + 0.12, sx)
            if s is None: continue
            a = self.D[s]; h = np.maximum(k - np.abs(a + d), 0) / max(k, 1e-6)
            self.D[s] = np.maximum(a, -d) + h * h * k / 4
        return self

    def push(self, c, r, amt, sym=False):
        """Swell (amt > 0) or sink (amt < 0) the surface round c, soft over r (one radius or three)."""
        r = A(r if np.ndim(r) else (r, r, r), np.float32); c = A(c, np.float32)
        p = (lambda x, y, z: np.exp(-((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2 - ((z - c[2]) / r[2]) ** 2)), c - 2.4 * r, c + 2.4 * r
        for sx in (1, -1) if sym else (1,):
            s, d = self._at(p, 0, sx)
            if s is not None: self.D[s] -= amt * d
        return self

    def snap(self, pts, lift=0.0, steps=14):
        """Points moved onto the surface nearest to them."""
        P = A(pts, np.float64).copy(); f = lambda Q: ndimage.map_coordinates(self.D, ((Q - self.lo) / self.h).T, order=1, mode='nearest'); e = 1.5 * self.h
        for _ in range(steps):
            d = f(P) - lift; g = np.stack([f(P + e * v) - f(P - e * v) for v in np.eye(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
            P -= g * np.clip(d, -0.15, 0.15)[:, None] * 0.8
        return P

    def crease(self, pts, w, depth, sym=False, n=12, snap=True):
        """A groove along a curve laid on the surface, w wide, fading at both ends (depth < 0: a ridge)."""
        P = spline(pts, n); P = (self.snap(P) if snap else P).astype(np.float32); f = chain(P, 0.0)[0]
        a, b = P[0], P[-1]; L = max(np.linalg.norm(b - a), 1e-3)
        def g(x, y, z):
            e = np.minimum((x - a[0]) ** 2 + (y - a[1]) ** 2 + (z - a[2]) ** 2, (x - b[0]) ** 2 + (y - b[1]) ** 2 + (z - b[2]) ** 2)
            return np.exp(-(f(x, y, z) / w) ** 2) * (0.25 + 0.75 * np.minimum(np.sqrt(e) / (0.3 * L), 1))
        p = g, P.min(0) - 2.4 * w, P.max(0) + 2.4 * w
        for sx in (1, -1) if sym else (1,):
            s, d = self._at(p, 0, sx)
            if s is not None: self.D[s] += depth * d
        return self

    def rough(self, amt, scale, octaves=3, seed=0, stretch=(1, 1, 1)):
        """Uneven the whole surface."""
        m = np.abs(self.D) < 3 * self.h + 3 * amt
        i = np.argwhere(m); P = i * self.h + self.lo
        self.D[m] += amt * 2 * (noise(P.astype(np.float32), scale, octaves, seed, stretch) - 0.5)
        return self

    def mesh(self, name, paint, mat, cav=(0.035, 0.1), clean=True):
        """Turn it into an object. paint(P, N, cav, wide) -> (n, 3) linear colours; cav > 0 in creases, < 0 on edges (about -1..1), wide the same over a
        broader reach."""
        v, f, nrm, _ = measure.marching_cubes(np.pad(self.D, 1, constant_values=9.0), 0.0)
        if clean:  # drop crumbs
            lab = _components(len(v), f); cnt = np.bincount(lab); keep = cnt[lab] > 60; f = f[keep[f].all(1)]
        g = []
        for s in cav:
            b = ndimage.gaussian_filter(self.D, s / self.h, truncate=2.5) - self.D
            c = ndimage.map_coordinates(b, np.clip((v - 1).T, 0, None), order=1, mode='nearest'); g.append(np.clip(-c / (s * 0.45), -1, 1))
        P = (v - 1) * self.h + self.lo
        gr = np.stack([ndimage.map_coordinates(np.gradient(self.D, axis=i), np.clip((v - 1).T, 0, None), order=1, mode='nearest') for i in range(3)], 1)
        N = gr / np.maximum(np.linalg.norm(gr, axis=1, keepdims=True), 1e-6)
        col = np.clip(paint(P.astype(np.float32), N, g[0], g[1]), 0, 1)
        return raw_mesh(name, P, f, col, mat)


def _components(n, f):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    i = np.r_[f[:, 0], f[:, 1]]; j = np.r_[f[:, 1], f[:, 2]]
    return connected_components(coo_matrix((np.ones(len(i), np.int8), (i, j)), shape=(n, n)), directed=False)[1]


def raw_mesh(name, P, F, col, mat, smooth_=True):
    me = bpy.data.meshes.new(name); P = A(P, np.float32); F = A(F, np.int32); k = F.shape[1]
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(F), smooth_))
    me.update(calc_edges=True); me.validate()
    if len(me.vertices) == len(P):
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(P), 4), np.float32); c[:, :3] = col; a.data.foreach_set('color', c.ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
    return o


# ---------- paint ----------
def mix(a, b, t):
    t = np.clip(t, 0, 1)[:, None] if np.ndim(t) else t
    return a * (1 - t) + b * t

def flat(P, h): return np.tile(lin(h), (len(P), 1))

def near(P, c, r, sym=False):
    """1 at c fading to 0 at distance r (one radius or three)."""
    r = A(r if np.ndim(r) else (r,) * 3, np.float32); Q = P.copy()
    if sym: Q[:, 0] = np.abs(Q[:, 0])
    return smooth(1, 0, np.sqrt((((Q - A(c)) / r) ** 2).sum(1)))

def line(P, pts, w, soft=0.5, sym=False, n=16, on=None):
    """1 within w of a curve, soft at its edge: war paint, scars, stitches."""
    Q = P.copy()
    if sym: Q[:, 0] = np.abs(Q[:, 0])
    C = spline(pts, n); C = C if on is None else on.snap(C)   # on: the sculpt to lay the curve on
    d = chain(C, 0.0)[0](Q[:, 0], Q[:, 1], Q[:, 2]); return smooth(w * (1 + soft), w * (1 - soft), d)

def worn(P, c, cav, wide, dark, lite, k=1.0):
    """The painted look: dark in the creases, bright on the edges."""
    c = mix(c, dark, k * np.clip(cav * 1.0, 0, 0.85)); c = mix(c, dark, 0.55 * k * np.clip(wide, 0, 1))
    return mix(c, lite, k * np.clip(-cav * 0.75, 0, 0.7))


# ---------- materials ----------
def material(name, rough=0.6, metal=0.0, sss=0.0, sss_col=(1, 0.35, 0.2), bump=0.0, bump_scale=40.0, spec=0.5, coat=0.0, color=None, emit=0.0, sheen=0.0, stretch=(1, 1, 1), bump_kind='noise'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if color is None:
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
        if emit: nt.links.new(a.outputs['Color'], b.inputs['Emission Color'])
    else:
        b.inputs['Base Color'].default_value = tuple(lin(color)) + (1,)
        if emit: b.inputs['Emission Color'].default_value = tuple(lin(color)) + (1,)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.08
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Emission Strength'].default_value = emit
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = sss_col; b.inputs['Subsurface Scale'].default_value = 0.09
    if bump:
        t = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
        nt.links.new(t.outputs['Object'], mp.inputs[0])
        if bump_kind == 'cells':
            z = nt.nodes.new('ShaderNodeTexVoronoi'); z.inputs['Scale'].default_value = bump_scale; o = z.outputs['Distance']
        else:
            z = nt.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = bump_scale; z.inputs['Detail'].default_value = 5; o = z.outputs[0]
        nt.links.new(mp.outputs[0], z.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.03
        nt.links.new(o, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def hair_material(name, dark, lite, streak=None, streak_part=0.0, rough=0.42, spec=0.35):
    """Hair with a colour of its own for every strand, darker at the root. streak: a second colour for part of the strands."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    i = nt.nodes.new('ShaderNodeHairInfo'); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].color = tuple(lin(dark)) + (1,); e[1].color = tuple(lin(lite)) + (1,)
    if streak:
        e[1].position = 1 - streak_part - 0.02; x = e.new(1 - streak_part); x.color = tuple(lin(streak)) + (1,)
    nt.links.new(i.outputs['Random'], r.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    g = nt.nodes.new('ShaderNodeValToRGB'); g.color_ramp.elements[0].color = (0.35, 0.3, 0.32, 1); g.color_ramp.elements[1].color = (1, 1, 1, 1); g.color_ramp.elements[1].position = 0.45
    nt.links.new(i.outputs['Intercept'], g.inputs[0])
    nt.links.new(r.outputs[0], mx.inputs[6]); nt.links.new(g.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    return m


# ---------- hair ----------
def strands(name, C, radius, mat, tip=0.15):
    """C: (n strands, m points, 3). radius at the root, tapering to tip of it."""
    C = A(C, np.float32); n, m, _ = C.shape
    h = bpy.data.hair_curves.new(name); h.add_curves([m] * n)
    h.attributes['position'].data.foreach_set('vector', C.ravel())
    r = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT')
    t = np.linspace(0, 1, m); w = radius * (1 - (1 - tip) * t ** 1.6)
    r.data.foreach_set('value', np.tile(w, n).astype(np.float32) * np.repeat(0.7 + 0.6 * np.random.rand(n), m).astype(np.float32))
    o = bpy.data.objects.new(name, h); bpy.context.scene.collection.objects.link(o); h.materials.append(mat); return o


def on_surface(obj, n, keep=None):
    """n random points on an object: (points, normals). keep(P, N) -> bool or a chance."""
    me = obj.data; me.calc_loop_triangles(); nv = len(me.vertices)
    V_ = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', V_); V_ = V_.reshape(-1, 3)
    T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
    a, b, c = V_[T[:, 0]], V_[T[:, 1]], V_[T[:, 2]]; cr = np.cross(b - a, c - a); ar = np.linalg.norm(cr, axis=1)
    if keep is not None: ar = ar * np.clip(A(keep((a + b + c) / 3, cr / np.maximum(ar, 1e-9)[:, None]), np.float32), 0, 1)
    i = np.random.choice(len(T), n, p=ar / ar.sum()); u = np.sqrt(np.random.rand(n, 1)); w = np.random.rand(n, 1)
    N = cr[i] / np.maximum(np.linalg.norm(cr[i], axis=1, keepdims=True), 1e-9)
    return a[i] * (1 - u) + b[i] * u * (1 - w) + c[i] * u * w, N


def fur(name, obj, n, length, radius, mat, comb, keep=None, m=6, lift=0.35, clump=0.6, clumps=None, droop=0.5, wild=0.25):
    """A pelt on obj: strands that rise by lift, lie along comb (a direction or a function of the points) and gather in clumps."""
    if QUICK: n = n // 3; radius *= 1.6
    P, N = on_surface(obj, n, keep); L = length * (0.55 + 0.7 * np.random.rand(n))[:, None]
    d = A(comb(P) if callable(comb) else np.tile(A(comb, float), (n, 1)), float); d -= N * (d * N).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    d = d + wild * np.random.randn(n, 3) + lift * N; d /= np.linalg.norm(d, axis=1, keepdims=True)
    t = np.linspace(0, 1, m)[None, :, None]
    C = P[:, None] + d[:, None] * (L[:, None] * t) + A((0, 0, -1.0)) * droop * L[:, None] * t ** 2.2
    if clump:
        from scipy.spatial import cKDTree
        k = clumps or max(8, n // 60); g = np.random.choice(n, k, replace=False); _, j = cKDTree(P[g]).query(P)
        C += (C[g][j] - C) * (clump * t ** 1.4)
    return strands(name, C, radius, mat)


def lock(path, width, n, wave=0.03, taper=0.35, flat_=1.0, m=22, seed=None):
    """Strands gathered in one lock along a path (for strands()): width at the root, thinner at the end."""
    if QUICK: n = max(6, n // 3)
    P = spline(path, m); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = np.cross(T, (0.13, 0.2, 1.0)); U /= np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-6); W = np.cross(T, U)
    a = np.random.rand(n) * 2 * math.pi; r = np.sqrt(np.random.rand(n)) * width; t = np.linspace(0, 1, m)
    k = (1 - (1 - taper) * t ** 1.5) * (0.55 + 0.45 * np.minimum(t * 5, 1)); ph = np.random.rand(n) * 6
    x = (np.cos(a) * r)[:, None] * k + wave * np.sin(t * 9 + ph[:, None]) * t; y = (np.sin(a) * r * flat_)[:, None] * k + wave * np.cos(t * 7 + ph[:, None]) * t
    ln = 1 - 0.12 * np.random.rand(n)[:, None] * t ** 6
    return P[None] + x[..., None] * U[None] + y[..., None] * W[None] + (ln[..., None] - 1) * T[None] * 0.8


def braid(name, path, width, mat, core_mat, turns=None, n=70, tail=0.35, m=90):
    """A three-strand plait along a path, with a loose brush of hair at the end. Gives (centre points, tangents) back for beads and rings."""
    P = spline(path, m); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    F = A((0.15, -1.0, 0.05)); F = F - T * (T @ F)[:, None]; F /= np.linalg.norm(F, axis=1, keepdims=True); S = np.cross(T, F)
    w = width * (1 - 0.35 * s / s[-1]); turns = turns or s[-1] / (width * 5.2)
    allc = []
    if QUICK: n = n // 3
    for j in range(3):
        a = 2 * math.pi * (turns * s / s[-1] + j / 3)
        c = P + S * (w * 0.72 * np.sin(a))[:, None] + F * (w * 0.42 * np.sin(2 * a))[:, None]
        t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = np.cross(t, F); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(t, u)
        R_ = w * 0.5
        tube(f'{name}_core{j}', c, R_ * 0.86, core_mat, n=8)
        ang = np.random.rand(n) * 2 * math.pi; rad = 0.82 + 0.26 * np.random.rand(n); tw = np.random.randn(n) * 0.5
        an = ang[:, None] + tw[:, None] * np.linspace(0, 1, m)
        allc.append(c[None] + (np.cos(an) * R_ * rad[:, None])[..., None] * u[None] + (np.sin(an) * R_ * rad[:, None])[..., None] * v[None] * 1.0)
    strands(name, np.concatenate(allc), 0.011 * (1.7 if QUICK else 1), mat, tip=0.8)
    if tail:
        e, d = P[-1], T[-1]; q = lock([e - d * 0.05, e + d * tail * 0.5, e + d * tail + A((0, 0, -0.1 * tail))], w[-1] * 0.95, n * 2, wave=0.05, taper=0.5, m=10)
        strands(name + '_tail', q, 0.011 * (1.7 if QUICK else 1), mat)
    return P, T, w


def tube(name, P, r, mat, n=10, col=None):
    P = A(P, float); m = len(P); r = np.broadcast_to(A(r, float), (m,)); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    U = np.cross(T, (0.21, 0.13, 1.0)); U /= np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-6); W = np.cross(T, U)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V_ = (P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    return raw_mesh(name, V_, F, np.tile(lin(col or '#888888'), (len(V_), 1)), mat)


def sheet(name, fn, nu, nv, paint, mat, thick=0.03, hole=None):
    """Cloth: fn(u, v) -> points for u, v in 0..1 arrays; hole(P, u, v) -> True where it is torn away."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P = fn(u, v).reshape(-1, 3).astype(np.float32)
    i = np.arange((nu - 1) * nv).reshape(nu - 1, nv)[:, :-1].ravel(); F = np.stack([i, i + nv, i + nv + 1, i + 1], 1)
    if hole is not None: h = hole(P, u.ravel(), v.ravel()); F = F[~h[F].any(1)]
    col = paint(P, u.ravel(), v.ravel()); o = raw_mesh(name, P, F, col, mat)
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; s.offset = 0; return o


def eye(c, r, iris, mat_white, mat_iris, look=(0, -1, 0), pupil=0.42, size=0.52, white='#e9dfcf'):
    """An eyeball with a painted iris looking along look."""
    c = A(c, float); d = A(look, float); d /= np.linalg.norm(d)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=1); o = bpy.context.active_object; me = o.data
    V_ = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V_); V_ = V_.reshape(-1, 3); R_ = np.arccos(np.clip(V_ @ d, -1, 1)) / math.asin(min(size, 0.99))
    side = np.cross(d, (0, 0, 1)); up = np.cross(side, d); an = np.arctan2(V_ @ up, V_ @ side)
    col = np.tile(lin(white), (len(V_), 1)); col = mix(col, lin('#c98a78'), 0.55 * smooth(1.2, 2.6, R_))
    ir = lin(iris); rays = 0.75 + 0.5 * noise(np.stack([np.cos(an) * 3, np.sin(an) * 3, R_], 1), 3.0, 2)
    ic = np.clip(ir[None] * rays[:, None] * (0.75 + 1.1 * smooth(0.95, 0.45, R_))[:, None], 0, 1); ic = mix(ic, ir * 0.12, smooth(0.8, 1.0, R_)); ic = mix(ic, lin('#050406'), smooth(pupil + 0.05, pupil - 0.05, R_))
    col = mix(col, ic, smooth(1.04, 0.97, R_))
    hl = d - 0.26 * side + 0.27 * up; hl /= np.linalg.norm(hl); col = mix(col, np.array([1, 0.97, 0.9], np.float32), smooth(0.13, 0.09, np.arccos(np.clip(V_ @ hl, -1, 1))))   # the painted glint
    P = V_ * r + c + d[None] * (0.06 * r * np.exp(-(R_ / 0.9) ** 2))[:, None]
    me.vertices.foreach_set('co', P.astype(np.float32).ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(P), 4), np.float32); q[:, :3] = col
    a.data.foreach_set('color', q.ravel()); me.materials.append(mat_white)
    for p in me.polygons: p.use_smooth = True
    return o


# ---------- the picture ----------
def group_turn(rz, pivot=(0, 0, 0), rx=0.0, ry=0.0, only=None):
    """Turn everything made so far (or the objects named in only)."""
    M = Matrix.Translation(pivot) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-Vector(pivot))
    for o in list(bpy.context.scene.objects) if only is None else only: o.matrix_world = M @ o.matrix_world


def area(name, loc, target, size, power, col):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = tuple(lin(col)); l.size = size; o = bpy.data.objects.new(name, l)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o


def stage(center=(0, 0, -0.3), height=6.0, key=2300, fill=300, rim=2400, key_col='#ffe3bd', fill_col='#8fa8e0', rim_col='#a9c8ff', rim2=900, rim2_col='#ffb070', world=0.35):
    """The same for every commander: a long lens in front (from -Y), a warm key from the top left, a cool fill from the right, a soft rim from behind
    on both sides. The person is turned by group_turn(+0.4) or so, which makes them face a little to the picture's right."""
    sc = bpy.context.scene; c = Vector(center); dist = 24.0
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
    cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24; cam.lens = 24 * dist / height
    co.location = c + Vector((0, -dist, 0.8)); co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
    area('key', c + Vector((-6.5, -7.5, 8.0)), c + Vector((0, 0, 1.2)), 3.2, key, key_col)
    area('fill', c + Vector((8, -8, 0.5)), c, 7, fill, fill_col)
    area('rim', c + Vector((6.0, 7.0, 5.5)), c + Vector((0, 0, 1.0)), 2.5, rim, rim_col)
    area('rim2', c + Vector((-7.0, 6.0, 3.0)), c + Vector((0, 0, 0.8)), 2.5, rim2, rim2_col)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = world
    g = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; nt.links.new(g.outputs['Generated'], s.inputs[0]); nt.links.new(s.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].color = (0.05, 0.035, 0.04, 1); e[1].color = (0.75, 0.85, 1.0, 1); x = e.new(0.5); x.color = (0.28, 0.22, 0.22, 1); nt.links.new(r.outputs[0], bg.inputs[0])


def shoot(slug, samples=56, crop=None):
    """Render large, paint it over, and save <slug>.webp for the game (unless --quick or --mid) and <slug>.png in OUT."""
    from PIL import Image
    sc = bpy.context.scene; os.makedirs(OUT, exist_ok=True); sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    n = int(os.environ.get('BL_THREADS', '0') or 0)
    if n: sc.render.threads_mode = 'FIXED'; sc.render.threads = n
    k = 1 if MID else 1.75
    sc.render.resolution_x, sc.render.resolution_y = int(512 * k), int(640 * k); sc.render.film_transparent = True
    sc.cycles.samples = 20 if MID else samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles_curves.shape = 'RIBBONS'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    if '--crop' in sys.argv:  # x0,x1,y0,y1 in 0..1 from the bottom left, at twice the size: to look at a detail
        a = [float(v) for v in sys.argv[sys.argv.index('--crop') + 1].split(',')]; r = sc.render; r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = a; r.resolution_x, r.resolution_y = 1024, 1280
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
    p = os.path.join(OUT, slug + '_raw.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    if '--crop' in sys.argv: return
    im = finish(Image.open(p).convert('RGBA')); im.save(os.path.join(OUT, slug + '.png'))
    if not MID:
        d = os.path.join(REPO, 'godot', 'ui', 'commanders'); os.makedirs(d, exist_ok=True); im.save(os.path.join(d, slug + '.webp'), quality=92, method=6)
    print('PORTRAIT', slug, im.size)


def paint_filter(a, radius=5, q=8.0, sectors=8):
    """A Kuwahara filter: every pixel takes the calmest of the wedges round it, which leaves strokes with firm edges. a: (h, w, 4) floats, premultiplied."""
    y, x = np.mgrid[-radius:radius + 1, -radius:radius + 1].astype(np.float32); d2 = x * x + y * y; an = np.arctan2(y, x); g = np.exp(-d2 / (2 * (radius * 0.55) ** 2)) * (d2 <= radius * radius + 1)
    num = 0; den = 0; lum = a[..., :3].mean(2)
    for i in range(sectors):
        c = 2 * math.pi * i / sectors; da = np.angle(np.exp(1j * (an - c))); w = g * np.clip(1.25 - np.abs(da) / (math.pi / sectors), 0, 1); w[radius, radius] = g.max() * 0.35; w /= w.sum()
        m = np.stack([ndimage.convolve(a[..., j], w, mode='nearest') for j in range(4)], 2); v = ndimage.convolve(lum * lum, w, mode='nearest') - ndimage.convolve(lum, w, mode='nearest') ** 2
        k = 1 / (1 + (np.sqrt(np.maximum(v, 0)) * 255) ** (q * 0.5)); num = num + m * k[..., None]; den = den + k
    return num / den[..., None]


def finish(im, stroke=0.75):
    from PIL import Image, ImageFilter
    a = np.asarray(im, np.float32) / 255; big = a.shape[1] > 600
    a[..., :3] *= a[..., 3:]
    p = paint_filter(a, 5 if big else 3); a = a * (1 - stroke) + p * stroke
    al = np.clip(a[..., 3:], 1e-4, 1); c = np.clip(a[..., :3] / al, 0, 1)
    # firmer lights and darks over the broad shapes, then a touch of colour
    L = c.mean(2, keepdims=True); m = a[..., 3]; s = 14 if big else 7
    bl = ndimage.gaussian_filter(L[..., 0] * m, s) / np.maximum(ndimage.gaussian_filter(m, s), 1e-3); c = np.clip(c + 0.28 * (L - bl[..., None]), 0, 1)
    c = c * c * (3 - 2 * c) * 0.35 + c * 0.65; L = c.mean(2, keepdims=True); c = np.clip(L + (c - L) * 1.14, 0, 1)
    o = Image.fromarray((np.concatenate([c, a[..., 3:]], 2) * 255 + 0.5).astype(np.uint8), 'RGBA')
    o = Image.fromarray(np.asarray(o)); 
    if big: o = o.resize((512, 640), Image.LANCZOS)
    r, g, b, al = o.split(); rgb = Image.merge('RGB', (r, g, b)).filter(ImageFilter.UnsharpMask(1.0, 70, 2)); return Image.merge('RGBA', (*rgb.split(), al))
