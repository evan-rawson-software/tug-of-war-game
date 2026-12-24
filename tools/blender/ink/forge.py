"""forge.py: the low-level shape helpers of the Ink Legend models (Blender 5 as a Python module). ink.py builds on it; model scripts import ink, not this.

  from forge import *
  F = Forge()                         # empties the scene
  F.use('base', 'steel')              # current node group and material (slot) for the parts that follow
  tube([...], [...]); shell(fn, 12, 8, .03) ...
  F.export('knight.glb')              # one glTF node per group, one primitive per material, COLOR_0 baked

Blender axes: Z up, the figure faces -Y, its own right hand (sword) is at -X. glTF turns that into Y up, facing +Z. Metres, feet on z = 0.
COLOR_0 (linear, per vertex): R = ambient occlusion (0 buried .. 1 open), G = edge (0 crevice, .5 flat, 1 sharp outer edge),
B = a random number per part (for small shade differences), A = free channel (`free=` on any part or paint_free(o, fn); 0 by default).
Every helper returns the object, so you can deform it afterwards with warp(o, fn).
"""
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector as V, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
pi = math.pi
_F = None

class Forge:
    def __init__(self, seed=5, reset=True):
        global _F
        if reset: bpy.ops.wm.read_factory_settings(use_empty=True)
        random.seed(seed); self.groups = {}; self.g, self.m = 'base', 'main'; self.mats = {}; self.noao = set(); _F = self
        self.bone = None; self.new = []; self.wts = {}      # the bone parts follow, the parts made since last asked, soft weights {object name: fn(co) -> {bone: w}}
    def use(self, group=None, mat=None):
        if group: self.g = group
        if mat: self.m = mat
        return self
    def mat(self, n):
        if n not in self.mats: self.mats[n] = bpy.data.materials.new(n)
        return self.mats[n]
    def tris(self, groups=None):
        t = 0
        for g, os_ in self.groups.items():
            if groups is None or g in groups:
                for o in os_: t += sum(len(p.vertices) - 2 for p in o.data.polygons)
        return t
    def bake(self, rays=40, dist=0.4, occluders=None):
        """occluders: {group: [groups that shade it]}; by default a group is shaded by itself and by 'base'."""
        dirs = []
        for i in range(rays):      # cosine-weighted
            u = (i + .5) / rays; a = i * 2.399963; r = math.sqrt(u); dirs.append(V((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u))))
        cache = {}
        def tree(gs):
            k = tuple(sorted(gs))
            if k not in cache:
                vs, ps = [], []
                for g in k:
                    for o in self.groups.get(g, []):
                        b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
                cache[k] = BVHTree.FromPolygons(vs, ps) if ps else None
            return cache[k]
        for g, os_ in self.groups.items():
            T = tree(set((occluders or {}).get(g, [g, 'base'])) | {g})
            for o in os_:
                me = o.data; n = len(me.vertices)
                ca = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
                old = o.get('free', 0.0); rnd = random.random()
                fr = o.get('freev')
                edge = np.zeros(n); cnt = np.zeros(n)
                co = [v.co for v in me.vertices]; no = [v.normal for v in me.vertices]
                for e in me.edges:
                    a, b = e.vertices; d = co[b] - co[a]; L = d.length
                    if L < 1e-7: continue
                    d /= L; edge[a] += -d.dot(no[a]); edge[b] += d.dot(no[b]); cnt[a] += 1; cnt[b] += 1
                edge = np.clip(.5 + .9 * edge / np.maximum(cnt, 1), 0, 1)
                for i in range(n):
                    N = no[i]; ao = 1.0
                    if g not in self.noao and T and N.length > .5:
                        q = N.to_track_quat('Z', 'Y'); p = co[i] + N * .004; hit = 0
                        for d in dirs:
                            h = T.ray_cast(p, q @ d, dist)
                            if h[0] is not None: hit += 1 - .6 * h[3] / dist
                        ao = 1 - hit / rays
                    ca.data[i].color = (ao, edge[i], rnd, fr[i] if fr else old)
    def export(self, path, bake=True, **kw):
        if bake: self.bake(**kw)
        bpy.ops.object.select_all(action='DESELECT'); out = []; stats = {}
        for g, os_ in self.groups.items():
            if not os_: continue
            stats[g] = self.tris([g])
            bpy.ops.object.select_all(action='DESELECT')
            for o in os_: o.select_set(True)
            bpy.context.view_layer.objects.active = os_[0]
            if len(os_) > 1: bpy.ops.object.join()
            j = bpy.context.active_object; j.name = g; j.data.name = g; self.groups[g] = [j]; out.append(j)
            for k in ('freev', 'free'):
                if k in j: del j[k]
        for o in out: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.abspath(path), export_format='GLB', use_selection=True, export_yup=True, export_normals=True,
            export_texcoords=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_animations=False, export_extras=False)
        print('GROUPS', stats, 'TOTAL', sum(stats.values()), 'BYTES', os.path.getsize(path))
        return stats

def _add(verts, faces, smooth=35, free=0.0, uvs=None):
    me = bpy.data.meshes.new('p'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return adopt(bpy.data.objects.new('p', me), smooth, free)

def adopt(o, smooth=35, free=0.0):
    """Takes any mesh object into the current group and material. smooth: the angle (degrees) above which an edge stays sharp; 0 = faceted."""
    if o.name not in bpy.context.scene.collection.objects: 
        for c in list(o.users_collection): c.objects.unlink(o)
        bpy.context.scene.collection.objects.link(o)
    o.data.materials.clear(); o.data.materials.append(_F.mat(_F.m)); o['free'] = float(free)
    _F.groups.setdefault(_F.g, []).append(o); _F.new.append(o); o['bone'] = _F.bone or ''; sharpen(o, smooth); return o

def sharpen(o, ang=35):
    me = o.data
    for p in me.polygons: p.use_smooth = ang > 0
    if ang <= 0: return o
    bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)) and len(e.link_faces) == 2
    bm.to_mesh(me); bm.free(); return o

def apply(o):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(False); return o

def bevel(o, w=.01, seg=2, ang=30, smooth=35):
    b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(ang); b.harden_normals = False
    apply(o); return sharpen(o, smooth)

def subdiv(o, n=1, smooth=60):
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = n; apply(o); return sharpen(o, smooth)

def decimate(o, ratio, smooth=35):
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio; apply(o); return sharpen(o, smooth)

def warp(o, fn):
    """fn(Vector) -> Vector for every vertex."""
    for v in o.data.vertices: v.co = fn(v.co.copy())
    o.data.update(); return o

def paint_free(o, fn):
    """fn(Vector) -> 0..1, written to COLOR_0's alpha."""
    o['freev'] = [float(max(0, min(1, fn(v.co)))) for v in o.data.vertices]; return o

def move(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, pivot=(0, 0, 0)):
    """rot in radians, XYZ, about pivot."""
    s = scale if hasattr(scale, '__len__') else (scale,) * 3
    M = Matrix.Translation(V(loc) + V(pivot)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*s, 1)) @ Matrix.Translation(-V(pivot))
    o.data.transform(M)
    if s[0] * s[1] * s[2] < 0: o.data.flip_normals()
    o.data.update(); return o

def copy(o, mirror=False, **kw):
    n = bpy.data.objects.new('c', o.data.copy()); bpy.context.scene.collection.objects.link(n)
    for k in ('free', 'freev'):
        if k in o: n[k] = o[k]
    _F.groups.setdefault(_F.g, []).append(n); _F.new.append(n); n['bone'] = _F.bone or ''
    if o.name in _F.wts: _F.wts[n.name] = _F.wts[o.name]
    if mirror: move(n, scale=(-1, 1, 1))
    return move(n, **kw) if kw else n

def both(fn):
    """fn(s) for s = -1 (the figure's right, sword side) and s = +1 (its left, shield side)."""
    return [fn(-1), fn(1)]

# ------------------------------------------------------------------ shapes
def ring(c, rx, ry=None, n=12, p=2.0, X=(1, 0, 0), Y=(0, 1, 0), phase=0.0):
    """A ring of n points round c: an ellipse (p = 2), a rounded box (p = 4 and up) or a diamond (p = 1)."""
    ry = rx if ry is None else ry; X, Y, c = V(X), V(Y), V(c); out = []
    for i in range(n):
        a = 2 * pi * i / n + phase; ca, sa = math.cos(a), math.sin(a)
        k = (abs(ca) ** p + abs(sa) ** p) ** (-1 / p); out.append(c + X * (ca * k * rx) + Y * (sa * k * ry))
    return out

def loft(rings, cap=(True, True), smooth=40, free=0.0, closed=False):
    """Skin over a list of rings with the same number of points. A ring may be a single repeated point (a tip)."""
    n = len(rings[0]); vs = [q for r in rings for q in r]; fs = []; m = len(rings)
    for i in range(m if closed else m - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n; c, d = ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j; fs.append((a, b, c, d))
    if not closed:
        if cap[0]: fs.append(tuple(range(n - 1, -1, -1)))
        if cap[1]: fs.append(tuple((m - 1) * n + j for j in range(n)))
    return _add(vs, fs, smooth, free)

def body(sections, n=16, smooth=60, free=0.0, cap=(True, True)):
    """A limb or torso from horizontal sections (x, y, z, rx, ry[, p])."""
    return loft([ring(s[:3], s[3], s[4], n, s[5] if len(s) > 5 else 2.0) for s in sections], cap, smooth, free)

def spline(pts, n):
    """n points on a smooth curve (Catmull-Rom) through pts. Works for points and for plain numbers."""
    num = not hasattr(pts[0], '__len__') and not isinstance(pts[0], V); P = [V((p, 0, 0)) if num else V(p) for p in pts]
    if len(P) == 1: P = P * 2
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(n):
        t = i / (n - 1) * (len(P) - 3); k = min(int(t), len(P) - 4); t -= k; a, b, c, d = P[k:k + 4]
        q = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); out.append(q.x if num else q)
    return out

def tube(pts, radii, n=10, steps=None, flat=1.0, p=2.0, up=(0, 0, 1), smooth=50, free=0.0, cap=(True, True), twist=0.0):
    """A sweep along a smooth curve through pts with the given radii (0 at an end = a point). flat < 1 squashes it across `up`
    (blades of hair, leaves, horns); twist in radians over the whole length. steps = rings (default 3 per segment)."""
    steps = steps or max(2, (len(pts) - 1) * 3 + 1); C = spline(pts, steps); Rr = [max(0, r) for r in spline(radii, steps)]
    rs = []; Yp = None
    for i, c in enumerate(C):
        T = (C[min(i + 1, steps - 1)] - C[max(i - 1, 0)]).normalized()
        if Yp is None: U = V(up); U = U if abs(U.normalized().dot(T)) < .95 else V((0, 1, .01)); Yp = (U - T * U.dot(T)).normalized()
        else: Yp = (Yp - T * Yp.dot(T)).normalized()
        X = T.cross(Yp); a = twist * i / (steps - 1); Xa, Ya = X * math.cos(a) + Yp * math.sin(a), Yp * math.cos(a) - X * math.sin(a)
        rs.append(ring(c, max(Rr[i], 1e-4), max(Rr[i] * flat, 1e-4), n, p, Xa, Ya))
    return loft(rs, cap, smooth, free)

def shell(fn, nu=12, nv=8, thick=.03, smooth=45, free=0.0, closed_u=False, rim=0.0):
    """A curved plate or cloth: fn(u, v) -> point, u and v from 0 to 1, given a thickness (inward). Pauldrons, helmets, skirts, capes, shields.
    closed_u joins u = 1 to u = 0. rim > 0 thickens the border outward by that much (a rolled edge)."""
    mu = nu if closed_u else nu + 1; P = [[V(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(mu)]
    N = [[None] * (nv + 1) for _ in range(mu)]
    for i in range(mu):
        for j in range(nv + 1):
            a = P[(i + 1) % mu if closed_u else min(i + 1, mu - 1)][j] - P[(i - 1) % mu if closed_u else max(i - 1, 0)][j]
            b = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]; k = a.cross(b); N[i][j] = k.normalized() if k.length > 1e-9 else V((0, 0, 1))
    vs, fs = [], []; idx = lambda i, j, s: ((i % mu) * (nv + 1) + j) * 2 + s
    for i in range(mu):
        for j in range(nv + 1):
            e = rim if (j in (0, nv) or (not closed_u and i in (0, mu - 1))) else 0; vs += [P[i][j] + N[i][j] * e, P[i][j] - N[i][j] * thick]
    for i in range(mu if closed_u else mu - 1):
        for j in range(nv):
            fs += [(idx(i, j, 0), idx(i + 1, j, 0), idx(i + 1, j + 1, 0), idx(i, j + 1, 0)), (idx(i, j, 1), idx(i, j + 1, 1), idx(i + 1, j + 1, 1), idx(i + 1, j, 1))]
        for j, w in ((0, 0), (nv, 1)):
            q = [idx(i, j, 0), idx(i, j, 1), idx(i + 1, j, 1), idx(i + 1, j, 0)]; fs.append(q if not w else q[::-1])
    if not closed_u:
        for j in range(nv):
            for i, w in ((0, 0), (mu - 1, 1)):
                q = [idx(i, j, 0), idx(i, j + 1, 0), idx(i, j + 1, 1), idx(i, j, 1)]; fs.append(q if not w else q[::-1])
    return _add(vs, fs, smooth, free)

def lathe(profile, n=20, loc=(0, 0, 0), smooth=40, free=0.0, sx=1, sy=1):
    """Spins (radius, z) points round Z."""
    return loft([ring(V(loc) + V((0, 0, z)), max(r, 1e-4) * sx, max(r, 1e-4) * sy, n) for r, z in profile], (True, True), smooth, free)

def plate(outline, thick=.03, loc=(0, 0, 0), rot=(0, 0, 0), bev=0.0, seg=1, crown=0.0, smooth=35, free=0.0):
    """A flat shape drawn as (x, z) points, facing -Y, then turned by rot and moved. bev bevels its edge; crown bulges its middle toward -Y."""
    n = len(outline); c = V((sum(p[0] for p in outline) / n, 0, sum(p[1] for p in outline) / n)); f = [V((x, -thick / 2, z)) for x, z in outline]; b = [V((x, thick / 2, z)) for x, z in outline]
    vs, fs = f + b, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if crown:
        inn = [q.lerp(c + V((0, -thick / 2, 0)), .5) + V((0, -crown * .75, 0)) for q in f]; vs += inn + [c + V((0, -thick / 2 - crown, 0))]
        for i in range(n): j = (i + 1) % n; fs += [(i, j, 2 * n + j, 2 * n + i), (2 * n + i, 2 * n + j, 3 * n)]
    else: fs.append(tuple(range(n)))
    fs.append(tuple(range(2 * n - 1, n - 1, -1))); o = _add(vs, fs, smooth, free)
    if bev: bevel(o, bev, seg, 30, smooth)
    return move(o, loc, rot)

def box(size, loc=(0, 0, 0), rot=(0, 0, 0), bev=.02, seg=2, taper=(1, 1), smooth=35, free=0.0):
    x, y, z = (s / 2 for s in size); vs = [V((sx * x * (taper[0] if sz > 0 else 1), sy * y * (taper[1] if sz > 0 else 1), sz * z)) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    o = _add(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], smooth, free)
    if bev: bevel(o, bev, seg, 30, smooth)
    return move(o, loc, rot)

def ball(r, loc=(0, 0, 0), scale=1, n=14, rings=9, smooth=60, rot=(0, 0, 0), free=0.0, p=2.0):
    """p > 2 makes a rounded block (superellipsoid)."""
    sc = scale if hasattr(scale, '__len__') else (scale,) * 3; rs = []
    for i in range(rings + 1):
        a = -pi / 2 + pi * i / rings; ca, sa = math.cos(a), math.sin(a); k = (abs(ca) ** p + abs(sa) ** p) ** (-1 / p); rs.append(ring((0, 0, sa * k * r), max(ca * k * r, 1e-4), None, n, p))
    return move(loft(rs, (True, True), smooth, free), loc, rot, sc)

def gem(a, b, r, n=6, belly=.35, smooth=0, free=0.0, flat=1.0, jag=0.0):
    """A cut crystal from a to b, widest (r) at `belly` of its length, faceted."""
    a, b = V(a), V(b); T = (b - a).normalized(); X = T.orthogonal().normalized(); Y = T.cross(X); q = random.random() * pi
    def rr(t, k): return [c + (c - a.lerp(b, t)) * jag * random.uniform(-1, 1) + T * jag * r * random.uniform(-1, 1) for c in ring(a.lerp(b, t), r * k, r * k * flat, n, 2, X, Y, q)]
    return loft([rr(0, .45), rr(belly, 1), rr(1, 1e-3)], (True, False), smooth, free)

def rock(r, loc=(0, 0, 0), scale=1, seed=0, cuts=9, smooth=0, free=0.0):
    """A lump of stone: a convex hull of scattered points, faceted."""
    rng = random.Random(seed); bm = bmesh.new()
    for i in range(cuts * 2):
        a = V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * r * rng.uniform(.8, 1.05); bm.verts.new(a)
    bmesh.ops.convex_hull(bm, input=bm.verts); me = bpy.data.meshes.new('r'); 
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return move(adopt(bpy.data.objects.new('r', me), smooth, free), loc, (0, 0, 0), scale)

def disp(o, amount, size=.1, seed=0):
    """Pushes the surface in and out with noise."""
    me = o.data; N = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, N): v.co += n * amount * noise.noise(v.co / size + V((seed * 7.3, 0, 0)))
    me.update(); return o
