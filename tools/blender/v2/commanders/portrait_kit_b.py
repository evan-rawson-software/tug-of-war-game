# Shared helpers for the commander portraits (Ilvane, Hadrum): busts made for one picture, not game models.
#   shapes    a head or a hand is a distance field (ball, seg, blend ...) turned into a smooth mesh, so a face has real
#             eyelids, lips and folds; everything else is plain Blender geometry (sheet, tube, lathe, gem)
#   colour    painted on the vertices by a function of the place (warm nose and ears, cool eye sockets)
#   hair      thousands of strands: guides grown along a flow, kept outside the head and shoulders, gathered into locks
#   picture   Cycles, key light top left, cool rim behind right; then a painter's filter (flat dabs with firm edges,
#             finer on the face), a warm and cool grade, and a cut-out 512 x 640 picture
# World: Blender Z up, the camera stands at -Y looking at +Y, picture right is +X. One head is about 2 units tall and its eyes are
# at z = 0 of its own frame, facing -Y.
import bpy, math, os, sys, random
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
OUT = os.path.join(REPO, 'godot', 'ui', 'commanders')
QUICK = '--quick' in sys.argv
F = np.float32


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([(x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], F)


# ---------- distance fields: every function takes arrays x, y, z ----------
def ball(c, r, rot=None):
    """An ellipsoid (or a sphere) of radii r at c."""
    c = np.array(c, F); r = np.array((r, r, r) if np.isscalar(r) else r, F)
    M = np.array(Euler(rot, 'XYZ').to_matrix().inverted(), F) if rot else None
    def f(x, y, z):
        a, b, d = x - c[0], y - c[1], z - c[2]
        if M is not None: a, b, d = (M[i, 0] * a + M[i, 1] * b + M[i, 2] * d for i in range(3))
        k0 = np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2 + (d / r[2]) ** 2)
        k1 = np.sqrt((a / r[0] ** 2) ** 2 + (b / r[1] ** 2) ** 2 + (d / r[2] ** 2) ** 2) + 1e-6
        return k0 * (k0 - 1.0) / k1
    return f


def seg(a, b, ra, rb=None, flat=(1, 1, 1)):
    """A capsule from a to b, its radius going from ra to rb. flat squashes space first (values above 1 make it thinner)."""
    rb = ra if rb is None else rb
    s = np.array(flat, F); a, b = np.array(a, F) * s, np.array(b, F) * s
    d = b - a; L = float(d @ d) + 1e-9; m = float(min(1 / s))
    def f(x, y, z):
        px, py, pz = x * s[0] - a[0], y * s[1] - a[1], z * s[2] - a[2]
        t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / L, 0, 1)
        return (np.sqrt((px - d[0] * t) ** 2 + (py - d[1] * t) ** 2 + (pz - d[2] * t) ** 2) - (ra + (rb - ra) * t)) * m
    return f


def path(pts, radii, flat=(1, 1, 1), k=0.0):
    """Capsules through points."""
    fs = [seg(pts[i], pts[i + 1], radii[i], radii[i + 1], flat) for i in range(len(pts) - 1)]
    return join(k, *fs)


def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def join(k, *fs):
    def f(x, y, z):
        d = fs[0](x, y, z)
        for g in fs[1:]: d = smin(d, g(x, y, z), k)
        return d
    return f


def cut(k, a, *bs):
    """a with the others carved out."""
    def f(x, y, z):
        d = a(x, y, z)
        for g in bs: d = -smin(-d, g(x, y, z), k)
        return d
    return f


def both(fn):
    """fn(sx) for both sides, joined hard."""
    return join(0.0, fn(-1), fn(1))


def bump(base, amount, at, r):
    """Swell (or dent, amount < 0) a surface softly round a point."""
    at = np.array(at, F); r = np.array((r, r, r) if np.isscalar(r) else r, F)
    def f(x, y, z):
        q = ((x - at[0]) / r[0]) ** 2 + ((y - at[1]) / r[1]) ** 2 + ((z - at[2]) / r[2]) ** 2
        return base(x, y, z) - amount * np.exp(-q * 1.5)
    return f


def crease(base, depth, pts, w):
    """A drawn wrinkle: a soft groove along points (depth < 0: a ridge)."""
    line = path(pts, [0.0] * len(pts))
    def f(x, y, z):
        d = line(x, y, z)
        return base(x, y, z) + depth * np.exp(-(d / w) ** 2)
    return f


def near(x, y, z, at, r):
    """1 at a point, fading to 0 at about r: for painting."""
    at = np.array(at, F); r = np.array((r, r, r) if np.isscalar(r) else r, F)
    return np.exp(-2.0 * (((x - at[0]) / r[0]) ** 2 + ((y - at[1]) / r[1]) ** 2 + ((z - at[2]) / r[2]) ** 2))


def mix(c, d, t): return c + (d - c) * np.clip(t, 0, 1)[..., None]


def moved(f, dx=0.0, dy=0.0, dz=0.0):
    return lambda x, y, z: f(x - dx, y - dy, z - dz)


def noise3(x, y, z, scale=4.0, seed=0, octaves=3):
    """A smooth noise in 0..1, cheap and without lattice lines."""
    rs = np.random.RandomState(seed); out = 0; amp = 1; tot = 0
    for o in range(octaves):
        for _ in range(4):
            v = rs.normal(size=3) * scale; ph = rs.uniform(0, 6.28)
            w = rs.normal(size=3) * scale * 0.6; q = rs.uniform(0, 6.28)
            out = out + amp * np.sin(x * v[0] + y * v[1] + z * v[2] + ph + 1.3 * np.sin(x * w[0] + y * w[1] + z * w[2] + q)); tot += amp
        scale *= 2.1; amp *= 0.55
    return 0.5 + 0.5 * out / tot * 1.6


def mesh_field(name, fn, lo, hi, h, mat, colour=None, M=None):
    """The surface of a distance field as a mesh. colour(x, y, z, normal) -> linear colours for the vertices."""
    from skimage.measure import marching_cubes
    if QUICK: h *= 1.7
    ax = [np.arange(lo[i], hi[i] + h, h, dtype=F) for i in range(3)]
    vol = np.empty([len(a) for a in ax], F)
    def slab(r):
        i0, i1 = r
        X, Y, Z = np.meshgrid(ax[0][i0:i1], ax[1], ax[2], indexing='ij')
        vol[i0:i1] = fn(X, Y, Z)
    cuts = list(range(0, len(ax[0]), 12)) + [len(ax[0])]
    with ThreadPoolExecutor(4) as ex: list(ex.map(slab, zip(cuts[:-1], cuts[1:])))
    v, f, n, _ = marching_cubes(vol, 0.0, spacing=(h, h, h), gradient_direction='ascent')
    v = v + np.array(lo, F)
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f[:, ::-1].tolist()); me.update()
    e = h * 0.5
    g = np.stack([fn(v[:, 0] + e, v[:, 1], v[:, 2]) - fn(v[:, 0] - e, v[:, 1], v[:, 2]), fn(v[:, 0], v[:, 1] + e, v[:, 2]) - fn(v[:, 0], v[:, 1] - e, v[:, 2]),
                  fn(v[:, 0], v[:, 1], v[:, 2] + e) - fn(v[:, 0], v[:, 1], v[:, 2] - e)], 1)
    g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
    if colour is not None: paint(me, colour(v[:, 0], v[:, 1], v[:, 2], g))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if g.shape[0] and (np.einsum('ij,ij->i', np.array([p.normal for p in me.polygons][:50]), g[f[:50, 0]]).mean() < 0): me.flip_normals()
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.normals_split_custom_set_from_vertices(g.tolist())
    me.materials.append(mat)
    if M is not None: o.matrix_world = M
    return o


def paint(me, cols):
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    rgba = np.ones((len(me.vertices), 4), F); rgba[:, :3] = np.clip(cols, 0, 1)
    a.data.foreach_set('color', rgba.ravel())


# ---------- plain geometry ----------
def obj(name, verts, faces, mat, M=None, smooth=True, sub=0, solid=0.0, bevel=0.0, weld=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth = smooth
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5) if weld else None; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if solid: s = o.modifiers.new('so', 'SOLIDIFY'); s.thickness = solid; s.offset = 0
    if bevel: b = o.modifiers.new('bv', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35)
    if bevel and smooth: o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    if sub: s = o.modifiers.new('su', 'SUBSURF'); s.levels = s.render_levels = sub
    if M is not None: o.matrix_world = M
    return o


def spline(pts, n):
    """n points on a smooth curve through pts (any number of columns)."""
    from scipy.interpolate import CubicSpline
    p = np.array(pts, float); d = np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1) ** 0.6
    t = np.concatenate([[0], np.cumsum(d)]) / d.sum()
    return CubicSpline(t, p, bc_type='natural')(np.linspace(0, 1, n))


def frames_of(P, up=(0, 0, 1)):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    n = np.cross(T[0], up); n = n if np.linalg.norm(n) > 1e-3 else np.cross(T[0], (1, 0, 0)); N = []
    for t in T:
        n = n - t * (n @ t); n = n / (np.linalg.norm(n) + 1e-9); N.append(n)
    N = np.array(N); return T, N, np.cross(T, N)


def tube(name, mat, pts, radii, n=48, m=16, flat=1.0, M=None, up=(0, 0, 1), twist=0.0):
    P = spline(pts, n); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
    T, A, B = frames_of(P, up); verts = []
    for i in range(n):
        for j in range(m):
            a = 2 * math.pi * j / m + twist * i / n
            verts.append(P[i] + A[i] * math.cos(a) * r[i] + B[i] * math.sin(a) * r[i] * flat)
    faces = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
    faces += [tuple(range(m)), tuple(range((n - 1) * m, n * m))]
    return obj(name, verts, faces, mat, M)


def sheet(name, mat, fn, nu, nv, M=None, solid=0.03, sub=1, closed=False):
    """fn(s, t) -> a point, s and t in 0..1; closed joins s = 0 to s = 1."""
    W = nu if closed else nu + 1
    verts = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(W)]
    faces = [(j * W + i, j * W + (i + 1) % W, (j + 1) * W + (i + 1) % W, (j + 1) * W + i) for j in range(nv) for i in range(nu)]
    return obj(name, verts, faces, mat, M, solid=solid, sub=sub)


def plate(name, mat, outline, M=None, thick=0.05, bevel=0.015, curve_r=0.0, inset=0):
    """A flat outline (x, z) facing -Y with thickness; curve_r wraps it round a vertical axis that far behind."""
    from mathutils.geometry import tessellate_polygon
    n = len(outline); verts = [(x, -thick / 2, z) for x, z in outline] + [(x, thick / 2, z) for x, z in outline]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if curve_r:
        verts = [((curve_r - y) * math.sin(x / curve_r), curve_r - (curve_r - y) * math.cos(x / curve_r), z) for x, y, z in verts]
    return obj(name, verts, faces, mat, M, smooth=True, bevel=bevel)


def lathe(name, mat, prof, M=None, n=64, sub=1, wob=None):
    verts = []; m = len(prof)
    for r, z in prof:
        for j in range(n):
            a = 2 * math.pi * j / n; q = r * (1 + (wob(a, z) if wob else 0))
            verts.append((q * math.cos(a), q * math.sin(a), z))
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    return obj(name, verts, faces, mat, M, sub=sub)


def gem(name, mat, r, M, sides=8, flat=0.6):
    """A cut stone facing -Y of its own frame."""
    ring = lambda k, y, o=0.0: [(k * r * math.cos(2 * math.pi * (j + o) / sides), y * r, k * r * math.sin(2 * math.pi * (j + o) / sides)) for j in range(sides)]
    v = ring(0.55, -flat) + ring(1.0, -flat * 0.35, 0.5) + ring(0.9, flat * 0.4)
    f = [tuple(range(sides))]
    for j in range(sides):
        k = (j + 1) % sides
        f += [(j, k, sides + j), (k, sides + k, sides + j), (sides + j, sides + k, 2 * sides + k, 2 * sides + j)]
    return obj(name, v, f, mat, M, smooth=False)


def at(loc, rot=(0, 0, 0), s=1.0): return Matrix.Translation(loc) @ Euler(rot, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1) if np.isscalar(s) else (*s, 1))


def facing(p, out, up=(0, 0, 1)):
    """A frame at p whose -Y points along out."""
    y = -Vector(out).normalized(); x = Vector(up).cross(y) * -1; x = (y.cross(Vector(up))).normalized(); z = x.cross(y)
    return Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()


# ---------- materials ----------
def _nodes(name):
    m = bpy.data.materials.new(name); nt = m.node_tree if m.node_tree else None
    if nt is None: m.use_nodes = True; nt = m.node_tree
    return m, nt, nt.nodes['Principled BSDF']


def _paintwork(nt, col_socket, amount=0.35, scale=2.5, ao=0.7, dark=(0.25, 0.16, 0.3)):
    """Broad brush variation and ink-dark hollows over a colour."""
    N, L = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord'); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 5; nz.inputs['Distortion'].default_value = 1.2
    L(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = 1 - amount; mr.inputs['To Max'].default_value = 1 + amount; L(nz.outputs['Fac'], mr.inputs['Value'])
    vm = N('ShaderNodeVectorMath'); vm.operation = 'SCALE'; L(col_socket, vm.inputs[0]); L(mr.outputs[0], vm.inputs['Scale'])
    a = N('ShaderNodeAmbientOcclusion'); a.samples = 8; a.inputs['Distance'].default_value = 0.35
    inv = N('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L(a.outputs['AO'], inv.inputs[1])
    k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = ao; k.use_clamp = True; L(inv.outputs[0], k.inputs[0])
    mul = N('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'; L(vm.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = dark
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(k.outputs[0], mx.inputs['Factor']); L(vm.outputs[0], mx.inputs['A']); L(mul.outputs[0], mx.inputs['B'])
    return mx.outputs['Result']


def _set(b, **kw):
    for k, v in kw.items():
        k = k.replace('_', ' ')
        if k in b.inputs: b.inputs[k].default_value = v


def _edge(nt, radius=0.03, gain=14.0):
    """1 on worn edges."""
    N, L = nt.nodes.new, nt.links.new
    bv = N('ShaderNodeBevel'); bv.samples = 6; bv.inputs['Radius'].default_value = radius; g = N('ShaderNodeNewGeometry')
    d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(bv.outputs[0], d.inputs[0]); L(g.outputs['Normal'], d.inputs[1])
    s = N('ShaderNodeMath'); s.operation = 'SUBTRACT'; s.inputs[0].default_value = 0.99; L(d.outputs['Value'], s.inputs[1])
    m = N('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = gain; m.use_clamp = True; L(s.outputs[0], m.inputs[0])
    return m.outputs[0]


def m_skin(name='skin', sss=0.12, rough=0.48, bump_=0.02, scale=0.25):
    m, nt, b = _nodes(name); N, L = nt.nodes.new, nt.links.new
    a = N('ShaderNodeVertexColor'); a.layer_name = 'Col'
    L(_paintwork(nt, a.outputs['Color'], 0.07, 3.0, 0.55, (0.55, 0.28, 0.3)), b.inputs['Base Color'])
    _set(b, Roughness=rough, Subsurface_Weight=sss, Subsurface_Scale=scale, Specular_IOR_Level=0.35)
    b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
    if bump_:
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 26; nz.inputs['Detail'].default_value = 4
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = bump_; L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    return m


def m_eye(name='eyeball', glow=0.0):
    m, nt, b = _nodes(name); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); _set(b, Roughness=0.08, Specular_IOR_Level=0.5, Coat_Weight=0.6, Coat_Roughness=0.03)
    if glow:   # what the alpha-free colour alone can't say: brighter than white where the painted colour is vivid
        nt.links.new(a.outputs['Color'], b.inputs['Emission Color']); _set(b, Emission_Strength=glow)
    return m


def m_cloth(name, colour, trim=None, sheen=0.4, amount=0.35, scale=2.5, weave=70.0, rough=0.85):
    m, nt, b = _nodes(name); N, L = nt.nodes.new, nt.links.new
    c = N('ShaderNodeRGB'); c.outputs[0].default_value = (*lin(colour), 1)
    L(_paintwork(nt, c.outputs[0], amount, scale, 0.95, (0.3, 0.2, 0.42)), b.inputs['Base Color'])
    _set(b, Roughness=rough, Sheen_Weight=sheen, Sheen_Roughness=0.4, Specular_IOR_Level=0.2)
    nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = weave; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.2; bp.inputs['Distance'].default_value = 0.01
    L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    return m


def m_metal(name, colour, edge='#fff0c0', rough=0.32, dust=None, scratch=0.4, dent=0.02, dark=(0.22, 0.12, 0.16)):
    """Worn metal: dark in the hollows, bright on its edges; dust = a colour that settles on what faces up."""
    m, nt, b = _nodes(name); N, L = nt.nodes.new, nt.links.new
    c = N('ShaderNodeRGB'); c.outputs[0].default_value = (*lin(colour), 1)
    base = _paintwork(nt, c.outputs[0], 0.3, 4.0, 1.1, dark)
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(_edge(nt), mx.inputs['Factor']); L(base, mx.inputs['A']); mx.inputs['B'].default_value = (*lin(edge), 1)
    col = mx.outputs['Result']; _set(b, Metallic=1.0, Roughness=rough)
    nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 6
    mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough - 0.12; mr.inputs['To Max'].default_value = rough + 0.22; L(nz.outputs['Fac'], mr.inputs['Value'])
    ro = mr.outputs[0]; met = None
    if dust:
        g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], s.inputs[0])
        ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.9; ad.inputs[2].default_value = -0.75
        q = N('ShaderNodeMath'); q.operation = 'ADD'; L(s.outputs['Z'], q.inputs[0]); L(ad.outputs[0], q.inputs[1])
        r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = 0.0; r.inputs['From Max'].default_value = 0.55; r.inputs['To Max'].default_value = 0.85; L(q.outputs[0], r.inputs['Value'])
        dm = N('ShaderNodeMix'); dm.data_type = 'RGBA'; L(r.outputs[0], dm.inputs['Factor']); L(col, dm.inputs['A']); dm.inputs['B'].default_value = (*lin(dust), 1); col = dm.outputs['Result']
        iv = N('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; L(r.outputs[0], iv.inputs[1]); L(iv.outputs[0], b.inputs['Metallic'])
        rr = N('ShaderNodeMix'); L(r.outputs[0], rr.inputs['Factor']); L(ro, rr.inputs['A']); rr.inputs['B'].default_value = 0.95; ro = rr.outputs['Result']
    L(col, b.inputs['Base Color']); L(ro, b.inputs['Roughness'])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = scratch; bp.inputs['Distance'].default_value = dent; L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    return m


def m_gem(name, colour, glow=1.2):
    m, nt, b = _nodes(name); c = (*lin(colour), 1)
    _set(b, Base_Color=c, Roughness=0.08, Coat_Weight=1.0, Emission_Color=c, Emission_Strength=glow, Specular_IOR_Level=0.8)
    return m


def m_glow(name, colour, strength=4.0, alpha=1.0):
    m, nt, b = _nodes(name); N, L = nt.nodes.new, nt.links.new
    e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(colour), 1); e.inputs[1].default_value = strength
    out = nt.nodes['Material Output']
    if alpha < 1:
        t = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); x.inputs[0].default_value = alpha; L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs['Surface'])
    else: L(e.outputs[0], out.inputs['Surface'])
    return m


def m_plain(name, colour, rough=0.6, spec=0.3, amount=0.3, scale=5.0, bump_=0.0):
    m, nt, b = _nodes(name); N, L = nt.nodes.new, nt.links.new; c = N('ShaderNodeRGB'); c.outputs[0].default_value = (*lin(colour), 1)
    L(_paintwork(nt, c.outputs[0], amount, scale, 0.9, (0.3, 0.2, 0.25)), b.inputs['Base Color']); _set(b, Roughness=rough, Specular_IOR_Level=spec)
    if bump_:
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 7
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = bump_; L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    return m


def m_hair(name, root, tip, rough=0.32, shine=0.5, vary=0.35):
    """Hair as painted strands: root to tip colour, each strand a little lighter or darker."""
    m, nt, b = _nodes(name); N, L = nt.nodes.new, nt.links.new
    h = N('ShaderNodeHairInfo'); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(h.outputs['Intercept'], mx.inputs['Factor'])
    mx.inputs['A'].default_value = (*lin(root), 1); mx.inputs['B'].default_value = (*lin(tip), 1)
    mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1 - vary; mr.inputs['To Max'].default_value = 1 + vary; L(h.outputs['Random'], mr.inputs['Value'])
    v = N('ShaderNodeVectorMath'); v.operation = 'SCALE'; L(mx.outputs['Result'], v.inputs[0]); L(mr.outputs[0], v.inputs['Scale']); L(v.outputs[0], b.inputs['Base Color'])
    _set(b, Roughness=rough, Specular_IOR_Level=shine, Anisotropic=0.7, Sheen_Weight=0.15)
    return m


# ---------- hair ----------
def grow(roots, flow, inside, steps=40, step=0.07, lift=0.02):
    """Guides: from each root follow flow(p, i, k) (k = 0..1 along it), pushed out of inside(x, y, z) (a distance field)."""
    p = np.array(roots, float); out = [p.copy()]; n = len(p); st = np.full(n, step) if np.isscalar(step) else np.asarray(step)
    for s in range(1, steps):
        d = flow(p, np.arange(n), s / steps); d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
        p = p + d * st[:, None]
        for _ in range(3):
            e = 0.01; q = p.astype(F); v = inside(q[:, 0], q[:, 1], q[:, 2])
            g = np.stack([inside(q[:, 0] + e, q[:, 1], q[:, 2]) - v, inside(q[:, 0], q[:, 1] + e, q[:, 2]) - v, inside(q[:, 0], q[:, 1], q[:, 2] + e) - v], 1)
            g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
            need = np.maximum((lift if np.isscalar(lift) else lift) - v, 0)
            p = p + g * need[:, None]
        out.append(p.copy())
    return np.stack(out, 1)   # guides x steps x 3


def onto(field, pts, lift=0.004, k=8):
    """Points moved onto a field's surface, lift above it."""
    p = np.array(pts, float).reshape(-1, 3); e = 0.004
    for _ in range(k):
        q = p.astype(F); f = lambda dx, dy, dz: field(q[:, 0] + dx, q[:, 1] + dy, q[:, 2] + dz)
        g = np.stack([f(e, 0, 0) - f(-e, 0, 0), f(0, e, 0) - f(0, -e, 0), f(0, 0, e) - f(0, 0, -e)], 1) / (2 * e); L = np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
        p = p - g / L * (f(0, 0, 0)[:, None] - lift) * 0.8
    return p.reshape(np.shape(pts))


def smooth_guides(G, k=2):
    for _ in range(k):
        G[:, 1:-1] = 0.25 * G[:, :-2] + 0.5 * G[:, 1:-1] + 0.25 * G[:, 2:]
    return G


def lock_strands(G, per, r0, r1=0.15, seed=1, wave_=0.0, wave_n=3.0, frizz=0.0, shape=None, shorten=0.25):
    """Strands round every guide: a lock r0 across at the root that narrows to r1 * r0 at the tip."""
    rs = np.random.RandomState(seed); n, m = G.shape[:2]; t = np.linspace(0, 1, m)
    prof = shape(t) if shape else (r1 + (1 - r1) * np.sin(np.clip(t * 1.15 + 0.35, 0, 1) * math.pi) ** 0.8)
    out = []; r0 = np.broadcast_to(np.asarray(r0, float), (n,))
    for i in range(n):
        T, A, B = frames_of(G[i])
        a = rs.uniform(0, 2 * math.pi, per); q = np.sqrt(rs.uniform(0, 1, per)); tw = rs.uniform(-0.5, 0.5) * 2
        ph = rs.uniform(0, 6.28)
        ang = a[:, None] + tw * t[None]
        rad = q[:, None] * prof[None] * r0[i]
        S = G[i][None] + (np.cos(ang) * rad)[..., None] * A[None] + (np.sin(ang) * rad)[..., None] * B[None] * 0.7
        if wave_: S = S + (np.sin(t * wave_n * 6.28 + ph) * t * wave_)[None, :, None] * A[None]
        if frizz:
            f = rs.normal(size=(per, 1, 3)) * np.sin(t * 3.0 + rs.uniform(0, 6, (per, 1)))[..., None] * frizz * t[None, :, None]; S = S + f
        out.append(S)
    S = np.concatenate(out); 
    if shorten:   # tips end at different places
        k = 1 - rs.uniform(0, shorten, len(S)); idx = t[None] * k[:, None] * (m - 1); i0 = np.minimum(idx.astype(int), m - 2); fr = (idx - i0)[..., None]
        r = np.arange(len(S))[:, None]; S = S[r, i0] * (1 - fr) + S[r, i0 + 1] * fr
    return S


def strands(name, mat, S, radius=0.006, tip=0.25):
    n, m = S.shape[:2]; hc = bpy.data.hair_curves.new(name); hc.add_curves([m] * n)
    hc.attributes['position'].data.foreach_set('vector', S.reshape(-1, 3).astype(F).ravel())
    t = np.linspace(0, 1, m); r = radius * (1 - (1 - tip) * t ** 2); r = np.tile(r, n) * np.repeat(np.random.RandomState(3).uniform(0.7, 1.3, n), m)
    a = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', r.astype(F))
    hc.materials.append(mat); o = bpy.data.objects.new(name, hc); bpy.context.scene.collection.objects.link(o)
    return o


# ---------- eyes ----------
def eyeball(name, mat, c, r, gaze, iris, iris_edge, pupil=0.36, iris_r=0.52, M=None, white='#e9e2dc', shade='#8d6f78', glow=None, lid_shadow=0.5, hl=(-0.32, 0.36)):
    """A painted eye: the iris with its dark ring and rays, the white shaded under the lid, one window of light top left."""
    nu, nv = 200, 120; gz = Vector(gaze).normalized(); X = Vector((0, 0, 1)).cross(gz) * -1; X = gz.cross(Vector((0, 0, 1))) * -1; X.normalize(); Z = Vector((0, 0, 1)); Z = (Z - gz * Z.dot(gz)).normalized()
    v, f = [], []
    for j in range(nv + 1):
        th = math.pi * j / nv
        for i in range(nu):
            a = 2 * math.pi * i / nu
            v.append(gz * math.cos(th) + (X * math.cos(a) + Z * math.sin(a)) * math.sin(th))
    f = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
    d = np.array(v); q = np.stack([d @ np.array(X), d @ np.array(Z)], 1); front = d @ np.array(gz)
    rr = np.linalg.norm(q, axis=1) + 10 * (front < 0); ang = np.arctan2(q[:, 1], q[:, 0])
    col = np.tile(lin(white), (len(d), 1)); col = mix(col, lin(shade), np.clip(rr * 0.9 - 0.25, 0, 1) * 0.8); col = mix(col, lin(shade) * 0.5, np.clip(d[:, 2] * 1.6, 0, 1) * lid_shadow)
    rays = 0.5 + 0.5 * np.sin(ang * 23 + 2 * np.sin(ang * 7)) * np.sin(ang * 11 + 1)
    k = rr / iris_r; ic = mix(np.tile(lin(iris), (len(d), 1)) * (0.75 + 0.5 * rays[:, None]), lin(iris_edge), np.clip((k - 0.72) / 0.25, 0, 1))
    ic = ic * np.where(q[:, 1:2] > 0, 0.72, 1.25)   # darker under the lid, lit from below: the glassy look
    col = mix(col, ic, np.clip((1 - k) * 14, 0, 1)); col = mix(col, lin('#0c0810'), np.clip((pupil - k) * 16, 0, 1))
    o = obj(name, [Vector(c) + p * r for p in v], f, mat, weld=False); paint(o.data, col)
    if M is not None: o.matrix_world = M
    # the light's reflection, a small painted window lifted off the eye
    h = Vector(c) + (gz + X * hl[0] * iris_r * -1 * -1 + Z * hl[1] * iris_r).normalized() * r * 1.012
    s = obj(name + '_hl', [h + X * (math.cos(a) * r * 0.105) + Z * (math.sin(a) * r * 0.13) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], [tuple(range(12))], m_glow(name + 'hl', '#ffffff', 2.2))
    if M is not None: s.matrix_world = M
    return o


# ---------- light, camera, picture ----------
def scene(world=('#6d7fa6', '#2a2238', 0.5)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], s.inputs[0])
    # a painter's studio for the metal to reflect: a warm window top left, cool sky, a dark violet floor
    r = N('ShaderNodeValToRGB'); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; L(s.outputs['Z'], mr.inputs['Value']); L(mr.outputs[0], r.inputs['Fac'])
    r.color_ramp.elements[0].color = (*lin(world[1]), 1); r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[1].color = (*lin(world[0]), 1); r.color_ramp.elements[1].position = 0.75
    bg = N('ShaderNodeBackground'); L(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = world[2]; o = N('ShaderNodeOutputWorld'); L(bg.outputs[0], o.inputs[0])
    return sc


def light(loc, target, power, size, colour, name='light'):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = tuple(lin(colour)); o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o


def point(loc, power, size, colour):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.shadow_soft_size = size; l.color = tuple(lin(colour)); o = bpy.data.objects.new('p', l); bpy.context.scene.collection.objects.link(o); o.location = loc; return o


def studio(target=(0, 0, -0.2), key=1100, fill=140, rim=1300, rim2=350, key_col='#ffe2b8', rim_col='#9cc4ff', fill_col='#b9a6e8', rim2_col='#ffb98a'):
    """The common light of every commander: a warm key top left, a soft violet fill, a cool rim behind right, a small warm one behind left."""
    T = Vector(target)
    light(T + Vector((-4.2, -5.0, 5.2)), T, key, 1.8, key_col, 'key'); light(T + Vector((5.5, -5.5, -0.5)), T, fill, 5.0, fill_col, 'fill')
    light(T + Vector((4.6, 4.2, 3.2)), T, rim, 1.6, rim_col, 'rim'); light(T + Vector((-4.8, 4.0, 1.2)), T, rim2, 1.6, rim2_col, 'rim2')


def shoot(name, target, width, samples=36, res=(1024, 1280), dist=16.0, faces=(), up=0.0):
    """Render, paint and save. target: the picture's centre; width: units across. faces: [(x, z, r)] places kept finer (world units on the picture plane)."""
    sc = bpy.context.scene; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
    T = Vector(target); cam.location = T + Vector((0, -dist, up)); cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 36 * dist / width; cam.data.clip_end = 100
    if QUICK: res, samples = (512, 640), 24
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03; c.use_denoising = True
    c.max_bounces = 5; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 4.0
    try: sc.cycles_curves.shape = 'RIBBONS'
    except Exception: pass
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    work = os.path.join(os.environ.get('BLEND_WORK', '/tmp/bw/modB'), 'portraits'); os.makedirs(work, exist_ok=True)
    raw = os.path.join(work, name + '_raw.exr'); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'; sc.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(raw); a = np.empty(res[0] * res[1] * 4, F); im.pixels.foreach_get(a); a = a.reshape(res[1], res[0], 4)[::-1].copy()
    np.save(os.path.join(work, name + '_raw.npy'), a.astype(np.float16))
    k = res[0] / width; fc = [(res[0] / 2 + (x - T.x) * k, res[1] / 2 - (z - T.z) * k, r * k) for x, z, r in faces]
    np.save(os.path.join(work, name + '_faces.npy'), np.array(fc, F))
    return finish(name, a, fc)


def kuwahara(rgb, r, q=6.0):
    """Each pixel takes the calmest of eight soft wedges round it: flat dabs with firm edges, like a loaded brush."""
    from scipy.signal import fftconvolve
    n = int(math.ceil(r * 1.6)); Y, X = np.mgrid[-n:n + 1, -n:n + 1].astype(F); g = np.exp(-(X ** 2 + Y ** 2) / (2 * (r * 0.62) ** 2)); a = np.arctan2(Y, X)
    num = 0; den = 0; pad = n + 2; P = np.pad(rgb, ((pad, pad), (pad, pad), (0, 0)), 'edge')
    for s in range(8):
        d = np.abs((a - s * math.pi / 4 + math.pi) % (2 * math.pi) - math.pi); w = g * np.clip(1.25 - d / (math.pi / 5), 0, 1); w[n, n] = g[n, n] * 0.4; w /= w.sum()
        m = np.stack([fftconvolve(P[..., c], w, 'same') for c in range(3)], -1); m2 = np.stack([fftconvolve(P[..., c] ** 2, w, 'same') for c in range(3)], -1)
        v = np.sqrt(np.maximum((m2 - m * m).sum(-1), 0)); k = 1.0 / (1.0 + (v * 60) ** q); k = k[..., None] + 1e-9
        num = num + m * k; den = den + k
    return (num / den)[pad:-pad, pad:-pad]


def finish(name, a, faces=(), gain=1.0, r=5.0):
    from scipy.ndimage import gaussian_filter, zoom
    from PIL import Image
    H, W = a.shape[:2]; S = W / 1024.0; al = np.clip(a[..., 3:], 0, 1); rgb = a[..., :3] * gain
    fill = rgb / np.maximum(al, 1e-3) * (al > 0.02)   # colour without the cut-out edge, spread outward a little so the filter sees no black
    for s in (2, 6, 20):
        w = gaussian_filter(al[..., 0], s) + 1e-4; b = np.stack([gaussian_filter(rgb[..., c], s) for c in range(3)], -1) / w[..., None]
        fill = np.where(al > 0.5, fill, np.where(w[..., None] > 0.02, b, fill))
    # soft shoulder instead of clipping, then to the screen's curve
    x = np.maximum(fill, 0); lum = x.max(-1, keepdims=True); k = np.where(lum > 0.7, (0.7 + 0.3 * (1 - np.exp(-(lum - 0.7) / 0.45))) / np.maximum(lum, 1e-4), 1.0); x = x * k
    x = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - 0.055).astype(F)
    fine = kuwahara(x, max(1.5, r * 0.42 * S)); broad = kuwahara(x, max(2.0, r * S))
    mk = np.zeros((H, W), F); Y, X = np.mgrid[0:H, 0:W]
    for fx, fy, fr in faces: mk = np.maximum(mk, np.exp(-(((X - fx) ** 2 + (Y - fy) ** 2) / fr ** 2) ** 2))
    y = broad + (fine - broad) * mk[..., None]
    y = y + (x - gaussian_filter(x, (2 * S, 2 * S, 0))) * (0.35 + 0.35 * mk[..., None])   # a little of the drawing back
    # grade: cool violet in the shadows, warm in the lights, a firm contrast curve, rich colour
    L = (y @ np.array([0.3, 0.59, 0.11], F))[..., None]
    y = y + (1 - np.clip(L / 0.45, 0, 1)) * np.array([0.012, -0.004, 0.035], F) + np.clip((L - 0.55) / 0.45, 0, 1) * np.array([0.02, 0.008, -0.02], F)
    y = np.clip(y, 0, 1); y = y + 0.55 * (y * y * (3 - 2 * y) - y); L = (y @ np.array([0.3, 0.59, 0.11], F))[..., None]; y = L + (y - L) * 1.16
    big = gaussian_filter(y, (14 * S, 14 * S, 0)); y = np.clip(y + (y - big) * 0.18, 0, 1)
    out = (np.concatenate([y, al], -1) * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA'); p = np.asarray(im).astype(F); p[..., :3] *= p[..., 3:] / 255; f = W // 512
    p = p.reshape(640, f, 512, f, 4).mean((1, 3)); p[..., :3] /= np.maximum(p[..., 3:], 1) / 255; im = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8), 'RGBA')
    work = os.path.join(os.environ.get('BLEND_WORK', '/tmp/bw/modB'), 'portraits'); im.save(os.path.join(work, name + '.png'))
    if not QUICK: os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, name + '.webp'), quality=94, method=6)
    contact(name, im, os.path.join(work, name + '_look.png'))
    print('PORTRAIT', name)
    return im


def contact(name, im, out):
    """The picture as the game shows it: large on a dark and a light card, and at 180, 90 and 45 pixels."""
    from PIL import Image
    s = Image.new('RGB', (1300, 680), '#23262f'); s.paste(Image.new('RGB', (540, 680), '#c9b88e'), (540, 0))
    s.paste(im, (14, 20), im); b = im.resize((400, 500), Image.LANCZOS); s.paste(b, (610, 90), b); y = 20
    for h, bg in ((225, '#3a4356'), (113, '#3a4356'), (113, '#6d5a3a'), (56, '#3a4356')):
        w = int(h * 0.8); c = Image.new('RGB', (w, h), bg); t = im.resize((w, h), Image.LANCZOS); c.paste(t, (0, 0), t); s.paste(c, (1110, y)); y += h + 14
    s.save(out)


# ---------- shared pieces ----------
def leaf_sheet(name, mat, root, along, out, L, W, curl=0.3, cup=0.25, rib=0.05, tip=0.9, M=None, solid=0.03, n=(10, 18), waist=0.35, skew=0.0):
    """A leaf of metal or cloth: from root along `along`, its face toward `out`, bending toward out by curl, cupped, with a raised midrib."""
    a = V3(along).normalized(); o = V3(out); o = (o - a * o.dot(a)).normalized(); s = a.cross(o); root = V3(root)
    def f(u, t):
        q = (u - 0.5) * 2; w = W * 0.5 * (math.sin(math.pi * min(1, t * 0.93 + 0.07) ** tip) ** 0.85 * (1 - waist * (1 - t) ** 2) + 0.02 * (1 - t))
        p = root + a * (L * t * (1 - 0.25 * abs(curl) * t)) + s * (q * w + skew * t * t * L) + o * (curl * L * t * t + cup * w * q * q * -1 * -1 + rib * max(0, 1 - abs(q) * 3.0) * (1 - t))
        return p
    return sheet(name, mat, f, n[0], n[1], M, solid=solid, sub=1)


def leaf_rim(name, mat, root, along, out, L, W, r, curl=0.3, cup=0.25, tip=0.9, M=None, waist=0.35, skew=0.0):
    """A wire round the edge of the same leaf."""
    a = V3(along).normalized(); o = V3(out); o = (o - a * o.dot(a)).normalized(); s = a.cross(o); root = V3(root); P = []
    ts = list(np.linspace(0, 1, 15))
    for q, T in ((-1, ts), (1, ts[::-1][1:])):
        for t in T:
            w = W * 0.5 * (math.sin(math.pi * min(1, t * 0.93 + 0.07) ** tip) ** 0.85 * (1 - waist * (1 - t) ** 2) + 0.02 * (1 - t))
            P.append(tuple(root + a * (L * t * (1 - 0.25 * abs(curl) * t)) + s * (q * w + skew * t * t * L) + o * (curl * L * t * t + cup * w)))
    return tube(name, mat, P, [r, r * 1.1, r * 0.8, r * 1.1, r], n=90, m=8, M=M)


V3 = Vector



def block(name, mat, size, M, bevel=0.03, taper=(1, 1), peak=0.0):
    """A cut block standing on its own z = 0; peak lifts the middle of its top into a ridge."""
    x, y, z = size[0] / 2, size[1] / 2, size[2]; tx, ty = x * taper[0], y * taper[1]
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-tx, -ty, z), (0, -ty, z + peak), (tx, -ty, z), (tx, ty, z), (0, ty, z + peak), (-tx, ty, z)]
    f = [(3, 2, 1, 0), (0, 1, 6, 5, 4), (1, 2, 7, 6), (2, 3, 9, 8, 7), (3, 0, 4, 9), (4, 5, 8, 9), (5, 6, 7, 8)]
    return obj(name, v, f, mat, M, bevel=bevel)


def braid(pts, turns, a, b, n=160):
    """Three guides that plait round a line."""
    P = spline(pts, n); T, A, B = frames_of(P, (0, 1, 0.01)); t = np.linspace(0, 1, n); w = np.interp(t, [0, 0.12, 0.85, 1], [0.4, 1, 0.85, 0.5]); out = []
    for j in range(3):
        th = 2 * math.pi * (turns * t + j / 3); out.append(P + A * (np.sin(th) * a * w)[:, None] + B * (np.sin(2 * th) * b * w)[:, None])
    return np.stack(out)


RUNES = {   # our own strokes, (x, z) in a unit box
    'hold': [[(0, 0), (0, 1)], [(0, 0.75), (0.45, 0.45)], [(0, 0.45), (0.45, 0.15)]], 'wait': [[(-0.35, 0), (0, 0.5), (-0.35, 1)], [(0.35, 0), (0, 0.5), (0.35, 1)]],
    'deep': [[(-0.4, 1), (0, 0.55), (0.4, 1)], [(0, 0), (0, 0.55)], [(-0.3, 0.2), (0.3, 0.2)]], 'king': [[(-0.4, 0), (-0.4, 1), (0, 0.6), (0.4, 1), (0.4, 0)]], 'rock': [[(-0.35, 0.15), (0, 0.5), (0.35, 0.15)], [(-0.35, 0.55), (0, 0.9), (0.35, 0.55)]]}


def rune(kind, mat, M, s, r):
    """A rune facing -Y of M, s tall, drawn with strokes r thick."""
    for st in RUNES[kind]: tube('rune', mat, [tuple(V3((x * s, 0, (z - 0.5) * s))) for x, z in st], [r, r, r], n=max(3, 8 * (len(st) - 1)) if len(st) < 3 else 24, m=6, M=M)
