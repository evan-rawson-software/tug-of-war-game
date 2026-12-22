# Shared modelling and animation helpers for the two newest factions (Beastkin, Automata), on top of kit.py:
#   - smooth lofted shapes (loft), cloth draped over a back (drape), marks painted onto whatever is already built (decal);
#   - planted feet: poses say where each foot is, and a two-bone solver bends the leg to reach it, so a foot that stands
#     on the ground stays there while the body coils, lunges or sways (Rig, resolve);
#   - gaits built from foot paths (gait).
# Poses are kit poses plus pseudo-bones: 'ik:<chain>' {'l': offset of the foot (or hand) from its rest place,
# 'r': (pitch, roll, yaw) of the foot in the unit's frame}, and 'follow' {'l': (w, 0, 0)}: 0 = feet planted in the
# world, 1 = feet carried along with the body (leaps, falls).
import math, os
import kit
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
from kit import R, Lo, Sc, merge
from race_orcbeasts import animate, timeline, S

if os.environ.get('DRAFT'):   # DRAFT=1: a quick look (a quarter of the texture's pixels); build again without it to finish
    _init = kit.Unit.__init__
    def _draft(self, *a, **k): _init(self, *a, **k); self.tex = 512
    kit.Unit.__init__ = _draft

V = Vector
PI = math.pi


# ---------------- shapes ----------------
def _mesh(u, mat, bone, bm, smooth=True, solid=0.0):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('rk'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('rk', me); u.scn.collection.objects.link(o)
    if solid:
        s = o.modifiers.new('so', 'SOLIDIFY'); s.thickness = solid; s.offset = 1
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='so')
    return u._finish(o, mat, bone, smooth=smooth)


def _frames(cs, side):
    fr = []
    for i in range(len(cs)):
        a, b = cs[max(0, i - 1)], cs[min(len(cs) - 1, i + 1)]
        T = (b - a).normalized()
        X = side - T * side.dot(T)
        X = X.normalized() if X.length > 1e-4 else V((0, 1, 0))
        fr.append((X, T.cross(X)))
    return fr


def loft(u, mat, bone, rings, n=12, side=(1, 0, 0), smooth=True, power=2.0, tip=False):
    """A smooth tube through rings [(centre, rx, rz_top, rz_bottom=rz_top)]: rx across `side`, rz along the other axis.
    power > 2 squares the section off. tip=True closes the last ring to a point."""
    cs = [V(r[0]) for r in rings]; fr = _frames(cs, V(side))
    bm = bmesh.new(); vs = []
    for r, c, (X, Y) in zip(rings, cs, fr):
        rx, rt = r[1], r[2]; rb = r[3] if len(r) > 3 else rt
        ring = []
        for j in range(n):
            a = 2 * PI * j / n; ca, sa = math.cos(a), math.sin(a)
            if power != 2.0:
                ca = math.copysign(abs(ca) ** (2 / power), ca); sa = math.copysign(abs(sa) ** (2 / power), sa)
            ring.append(bm.verts.new(c + X * (rx * ca) + Y * ((rt if sa > 0 else rb) * sa)))
        vs.append(ring)
    for a, b in zip(vs, vs[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    bm.faces.new(vs[0][::-1])
    if tip:
        t = bm.verts.new(cs[-1] + (cs[-1] - cs[-2]).normalized() * max(rings[-1][1], rings[-1][2]) * 1.2)
        for j in range(n): bm.faces.new((vs[-1][j], vs[-1][(j + 1) % n], t))
    else: bm.faces.new(vs[-1])
    return _mesh(u, mat, bone, bm, smooth)


def lock(u, mat, bone, base, d0, d1, L, w, t=None, n=6, k=4):
    """A curved, pointed lock of fur, a leaf or a tongue of flame: leaves base along d0 and bends toward d1."""
    base = V(base); d0 = V(d0).normalized(); d1 = V(d1).normalized(); t = t or w * 0.6
    pts = [base]
    for i in range(k):
        d = d0.lerp(d1, (i + 0.5) / k).normalized(); pts.append(pts[-1] + d * (L / k))
    prof = [0.62, 1.0, 0.86, 0.5, 0.0][:k + 1] if k == 4 else [math.sin(PI * (0.2 + 0.8 * i / k)) for i in range(k + 1)]
    side = d0.cross(d1)
    if side.length < 1e-3: side = d0.cross(V((0, 0, 1)))
    if side.length < 1e-3: side = V((1, 0, 0))
    rings = [(p, w * f + 0.0012, t * f + 0.0012) for p, f in zip(pts, prof)]
    return loft(u, mat, bone, rings, n=n, side=side.normalized())


def drape(u, mat, bone, rings, half=2.0, off=0.02, hang=0.12, jag=0.05, cols=9, thick=0.018):
    """Cloth laid over a back: rings [(centre, rx, rz)] along the body. half: how far round each side (radians from the
    top); past the widest point it hangs straight down by `hang`, with a jagged hem."""
    bm = bmesh.new(); g = []
    for i, (c, rx, rz) in enumerate(rings):
        c = V(c); row = []
        for j in range(-cols, cols + 1):
            t = j / cols * half; sg = 1 if t >= 0 else -1
            a = min(abs(t), PI / 2)
            p = c + V((sg * math.sin(a) * (rx + off), 0, math.cos(a) * (rz + off)))
            extra = max(0.0, abs(t) - PI / 2) / max(1e-6, half - PI / 2) if half > PI / 2 else 0
            p.z -= extra * (hang + (jag if i % 2 else 0.0)); p.x += sg * extra * 0.02
            row.append(bm.verts.new(p))
        g.append(row)
    for a, b in zip(g, g[1:]):
        for j in range(len(a) - 1): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    return _mesh(u, mat, bone, bm, True, solid=thick)


def bvh(u, objs=None):
    vs, fs = [], []
    for o in (objs or u.parts):
        k = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]
        fs += [[k + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)


def decal(u, mat, bone, pts, dirv, w=0.02, on=None, lift=0.006, closed=False, taper=True, max_d=2.0):
    """A painted line lying on the surface: each point is shot along dirv onto the parts built so far (or `on`) and the
    ribbon follows what it hits. Points that miss are dropped."""
    tree = on if isinstance(on, BVHTree) else bvh(u, on)
    D = V(dirv).normalized(); hit = []
    for p in pts:
        loc, nor, _, _ = tree.ray_cast(V(p), D, max_d)
        if loc is None: continue
        if nor.dot(D) > 0: nor = -nor
        hit.append((loc + nor * lift, nor))
    if len(hit) < 2: return None
    bm = bmesh.new(); L, Rr = [], []; m = len(hit)
    for i, (p, nor) in enumerate(hit):
        a = hit[(i - 1) % m if closed else max(0, i - 1)][0]; b = hit[(i + 1) % m if closed else min(m - 1, i + 1)][0]
        T = (b - a).normalized(); sd = nor.cross(T).normalized()
        k = 1.0 if closed or not taper else 0.35 + 0.65 * math.sin(PI * (0.12 + 0.76 * i / (m - 1)))
        L.append(bm.verts.new(p + sd * w * 0.5 * k)); Rr.append(bm.verts.new(p - sd * w * 0.5 * k))
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        try: bm.faces.new((L[i], L[j], Rr[j], Rr[i]))
        except ValueError: pass
    return _mesh(u, mat, bone, bm, False, solid=0.008)


def spiral(c, r, axis='X', turns=1.6, k=18, r0=0.12, ph=0.0, flip=1):
    """Points of a spiral round c in the plane facing `axis` ('X': the YZ plane, 'Y': the XZ plane, 'Z': the XY plane)."""
    c = V(c); out = []
    for i in range(k + 1):
        t = i / k; a = ph + flip * 2 * PI * turns * t; q = r * (r0 + (1 - r0) * t)
        x, y = math.cos(a) * q, math.sin(a) * q
        out.append(c + (V((0, x, y)) if axis == 'X' else V((x, 0, y)) if axis == 'Y' else V((x, y, 0))))
    return out


def gear(u, mat, bone, c, r, t=0.05, teeth=10, axis=(0, 1, 0), hole=0.35, depth=0.18, spokes=0, bevel=0.004, phase=0.0):
    """A cog lying across `axis`: a toothed ring with an open middle (hole = its share of r) and optional spokes."""
    c = V(c); A = V(axis).normalized()
    X = A.cross(V((0, 0, 1)));  X = X.normalized() if X.length > 1e-3 else V((1, 0, 0)); Y = A.cross(X)
    bm = bmesh.new(); k = teeth * 4
    def rad(i):
        return r if i % 4 in (1, 2) else r * (1 - depth)
    rows = []
    for s in (-1, 1):
        outer, inner = [], []
        for i in range(k):
            a = phase + 2 * PI * (i + (0.18 if i % 4 in (1,) else -0.18 if i % 4 == 2 else 0)) / k
            d = X * math.cos(a) + Y * math.sin(a)
            outer.append(bm.verts.new(c + d * rad(i) + A * s * t / 2)); inner.append(bm.verts.new(c + d * r * hole + A * s * t / 2))
        rows.append((outer, inner))
    (o0, i0), (o1, i1) = rows
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((o0[i], o0[j], o1[j], o1[i])); bm.faces.new((i0[j], i0[i], i1[i], i1[j]))
        bm.faces.new((o1[i], o1[j], i1[j], i1[i])); bm.faces.new((o0[j], o0[i], i0[i], i0[j]))
    ob = _mesh(u, mat, bone, bm, False)
    for s in range(spokes):
        a = phase + 2 * PI * s / spokes; d = X * math.cos(a) + Y * math.sin(a)
        u.limb(mat, bone, c, c + d * r * (hole + 0.12), r * 0.09, n=5, smooth=False)
    if spokes: u.limb(mat, bone, c - A * t * 0.75, c + A * t * 0.75, r * 0.2, n=8)
    return ob


def inflate(u, bones, pivot, s):
    """Scale everything on these bones (and the bones themselves) about a pivot: bigger heads, paws and fists."""
    s = V(s) if not isinstance(s, (int, float)) else V((s, s, s))
    c = V(u.BONES[pivot][1]) if isinstance(pivot, str) else V(pivot)
    def f(p): d = V(p) - c; return c + V((d.x * s.x, d.y * s.y, d.z * s.z))
    for o in u.parts:
        if o.vertex_groups[0].name in bones:
            for v in o.data.vertices: v.co = f(v.co)
    for b in bones:
        par, h = u.BONES[b]; u.BONES[b] = (par, tuple(f(h)))


# ---------------- planted feet ----------------
def _loc(p, b):
    d = p.get(b, {})
    M = Matrix.Translation(d.get('l', (0, 0, 0))) @ Euler(d.get('r', (0, 0, 0)), 'XYZ').to_matrix().to_4x4()
    s = d.get('s')
    return M @ Matrix.Diagonal((s[0], s[1], s[2], 1)) if s else M


class Rig:
    """chains: {name: (upper, lower, end, bend)}; bend +1 folds the end back (a knee, a foreleg), -1 folds it forward
    (an elbow, a hock). A fifth entry names a bone the end belongs to (hands: 'chest'); without it the end is a foot,
    planted in the world."""
    def __init__(self, bones, chains, body='body'):
        self.B, self.chains, self.body = bones, chains, body
        self.H = {k: V(v[1]) for k, v in bones.items()}

    def fk(self, P, bone):
        par = self.B[bone][0]
        if par is None: return Matrix.Translation(self.H[bone]) @ _loc(P, bone)
        return self.fk(P, par) @ Matrix.Translation(self.H[bone] - self.H[par]) @ _loc(P, bone)

    def resolve(self, P):
        P = dict(P); fol = P.pop('follow', {}).get('l', (0, 0, 0))[0]
        iks = {k[3:]: P.pop(k) for k in [k for k in P if k.startswith('ik:')]}
        Mb = self.fk(P, self.body) if fol else None
        for name, ch in self.chains.items():
            up, lo, en, bend = ch[:4]; home = ch[4] if len(ch) > 4 else None
            d = iks.get(name, {}); off = V(d.get('l', (0, 0, 0))); rot = d.get('r', (0, 0, 0))
            rest = self.H[en] + off
            tgt = rest
            want = Euler(rot, 'XYZ').to_matrix()
            if home:
                Mh = self.fk(P, home); tgt = Mh @ (rest - self.H[home]); want = Mh.to_3x3().normalized() @ want
            elif fol:
                tgt = rest.lerp(Mb @ (rest - self.H[self.body]), fol)
                q = want.to_quaternion().slerp((Mb.to_3x3().normalized() @ want).to_quaternion(), fol); want = q.to_matrix()
            par = self.B[up][0]
            Mp = self.fk(P, par) @ Matrix.Translation(self.H[up] - self.H[par])
            t = Mp.inverted() @ tgt
            a = self.H[lo] - self.H[up]; b = self.H[en] - self.H[lo]
            A = a.x * b.x; Bc = a.y * b.y + a.z * b.z; C = a.z * b.y - a.y * b.z
            K = (t.length_squared - a.length_squared - b.length_squared) / 2
            h = math.hypot(Bc, C); q = max(-1.0, min(0.9995, (K - A) / h))
            th = math.atan2(C, Bc) + bend * math.acos(q)
            v = a + Matrix.Rotation(th, 3, 'X') @ b
            Q = v.rotation_difference(t)
            P[up] = {**P.get(up, {}), 'r': tuple(Q.to_euler('XYZ'))}
            P[lo] = {**P.get(lo, {}), 'r': (th if th < PI else th - 2 * PI, 0, 0)}
            Ml = self.fk(P, lo).to_3x3().normalized()
            P[en] = {**P.get(en, {}), 'r': tuple((Ml.inverted() @ want).to_euler('XYZ'))}
        return P


def scatter(rig, P, pile, prog, arc=0.0):
    """Take a solved pose apart: every bone in pile {bone: ((x, y, z) of its head, (rx, ry, rz))} flies from its place in P to its
    place in the pile by prog(bone) 0..1, over a hop of height arc. Bones not in the pile ride on their parents."""
    out, W = {}, {}
    for b, (par, h) in rig.B.items():
        d = P.get(b, {}); base = (W[par] @ Matrix.Translation(rig.H[b] - rig.H[par]) if par else Matrix.Translation(rig.H[b]))
        if b in pile:
            k = max(0.0, min(1.0, prog(b))); M0 = rig.fk(P, b); pos, rot = pile[b]; q0 = M0.to_3x3().normalized().to_quaternion()
            p = M0.to_translation().lerp(V(pos), k) + V((0, 0, arc * math.sin(PI * k)))
            M = Matrix.Translation(p) @ q0.slerp(Euler(rot, 'XYZ').to_quaternion(), k).to_matrix().to_4x4()
            L = base.inverted() @ M; out[b] = {'l': tuple(L.to_translation()), 'r': tuple(L.to_euler('XYZ'))}
            if 's' in d: out[b]['s'] = d['s']
            W[b] = M
        else:
            out[b] = d; W[b] = base @ _loc(P, b)
    return out


def play(u, rig, pose_at, n, loop=False, sec=(), step=1):
    """animate() with the feet solved on every key."""
    cache = {}
    def at(f):
        if f not in cache: cache[f] = rig.resolve(pose_at(f))
        return cache[f]
    animate(u, at, n, loop=loop, sec=sec, step=step)


def gait(t, stride, lift, duty=0.5, pitch=0.6, drop=0.0):
    """One foot of a walk in place at phase t (0..1): on the ground it slides back from -stride/2 to +stride/2, then
    swings forward in an arc. Returns an 'ik:' entry."""
    t %= 1.0
    if t < duty:
        k = t / duty; return {'l': (0, stride * (k - 0.5), drop), 'r': (0, 0, 0)}
    k = (t - duty) / (1 - duty); e = k * k * (3 - 2 * k)
    up = math.sin(PI * k ** 0.85)
    return {'l': (0, stride * (0.5 - e), lift * up), 'r': (pitch * math.sin(2 * PI * k) * (1 if k < 0.5 else 0.5), 0, 0)}
