# Shared Warband parts and motion helpers for the elf units (Stormbow, Nightblade, Flame Adept, Frostwing).
#   shapes   tube, sheet, curved cloak panels, open surfaces of revolution
#   armour   swept_pauldron: big crescent shoulder plates fanned up and back, trimmed, with a gem and team cloth under
#   heads    elf_head: the races.py face, ears and circlet, pushed (big swept ears, a slightly big head), short hair cap
#            ponytail: a long tail of hair on two bones so it can swing
#   motion   follow: a spring pass that makes cloth, hair and feather bones trail and overshoot the body
#            world_keys: key a bone at given unit-space spots (a weapon that flies loose)
#   fast     FAST=1 in the environment bakes a quick, rough texture (for checking poses only)
import os, math
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion, Euler
from kit import R, Lo, Sc, merge
from races import elf_face, elf_ears, elf_circlet, flat, leaf, curve, bez

V = Vector


# ---------- shapes ----------
def fixn(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o


def tube(u, mat, bone, pts, radii, n=8, side=(1, 0, 0), flat_=1.0, smooth=True):
    """A tube along a polyline, its radius varying point by point; flat_ squashes it across `side`."""
    pts = [V(p) for p in pts]; m = len(pts)
    verts, faces = [], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        s = V(side); s = s - t * s.dot(t)
        if s.length < 1e-6: s = t.orthogonal()
        s.normalize(); w = t.cross(s)
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append(p + s * (radii[i] * math.cos(a)) + w * (radii[i] * flat_ * math.sin(a)))
    for i in range(m - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range(n))[::-1]); faces.append(tuple(range((m - 1) * n, m * n)))
    return fixn(u.poly(mat, bone, verts, faces, smooth=smooth))


def sheet(u, mat, bone, fn, nu, nv, thick=0.02, smooth=True):
    """A cloth sheet: fn(s, t) gives the point for s, t in 0..1."""
    verts = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return fixn(u.poly(mat, bone, verts, faces, solid=thick, smooth=smooth))


def surf(u, mat, bone, prof, a0, a1, n, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.02, fold=0.0, folds=8, hem=0.0, closed=False, dag=0.0):
    """An open surface of revolution about Z: profile [(r, z)], from angle a0 to a1 (0 = +X, pi/2 = +Y).
    fold adds vertical folds that grow toward the last ring; hem waves the last ring; dag cuts it into points."""
    verts, faces = [], []
    W = n if closed else n + 1
    m = len(prof)
    for i, (r, z) in enumerate(prof):
        k = i / max(1, m - 1)
        for j in range(W):
            a = a0 + (a1 - a0) * j / n
            rr = r * (1 + fold * k * k * math.sin(folds * a))
            zz = z + (hem * k ** 3 * math.sin(folds * a + 0.7) if hem else 0)
            if dag and i == m - 1: zz -= dag * (j % 2)
            verts.append((rr * math.cos(a), rr * math.sin(a), zz))
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % W if closed else j + 1
            faces.append([i * W + j, i * W + j2, (i + 1) * W + j2, (i + 1) * W + j])
    return fixn(u.poly(mat, bone, verts, faces, loc=loc, rot=rot, scale=scale, solid=solid, smooth=True))


def crescent(L, W, back=0.35):
    """A crescent blade outline (a along the length, b across): base at 0, tip at L curling toward -b by `back`."""
    return [(0, -W * 0.5), (L * 0.3, -W * 0.62), (L * 0.62, -W * 0.5 - back * W * 0.4), (L * 0.88, -W * 0.2 - back * W * 0.9),
            (L, -back * W * 1.4), (L * 0.8, -back * W * 0.5), (L * 0.6, W * 0.12), (L * 0.32, W * 0.42), (0, W * 0.5)]


def swept_pauldron(u, mat, trim, bone, sh, sx, s=1.0, gem='glow', under='team', fins=2, matD=None):
    """A big elven shoulder: two layered domed shells with a bright trim rim, and tall crescent fins rising out of the
    top, sweeping up and back (the elf silhouette); a gem on the shell; a leaf of team cloth hanging under it down the
    upper arm. s=1 is about 0.4 m across."""
    sh = V(sh); matD = matD or mat
    c = sh + V((0.05 * sx * s, 0.0, 0.05 * s))
    u.ball(matD, bone, 0.16 * s, c + V((0.05 * sx * s, 0.01 * s, -0.1 * s)), scale=(1.15, 1.18, 0.62), seg=10, rings=6)   # lower lame
    u.torus(trim, bone, 0.158 * s, 0.016 * s, c + V((0.05 * sx * s, 0.01 * s, -0.115 * s)), rot=(0, 0.35 * sx, 0), seg=12, rseg=3)
    u.ball(mat, bone, 0.17 * s, c, scale=(1.2, 1.16, 0.66), seg=12, rings=6)                                              # top shell
    u.torus(trim, bone, 0.172 * s, 0.026 * s, c + V((0.01 * sx * s, 0, -0.03 * s)), rot=(0, 0.25 * sx, 0), seg=14, rseg=3)
    flat(u, trim, bone, c + V((-0.02 * sx * s, 0.0, 0.1 * s)), (sx, 0, -0.3), (0, -1, 0), leaf(0.24 * s, 0.13 * s), thick=0.02 * s)   # a leaf emblem on top
    for i in range(fins):
        root = c + V((0.07 * sx * s - 0.03 * sx * i * s, (0.02 + 0.06 * i) * s, 0.06 * s - 0.03 * i * s))
        d = V((0.42 * sx, 0.42 + 0.25 * i, 0.82 - 0.2 * i)); up = V((0, -1, 0.2))
        L = (0.36 - 0.08 * i) * s; W = (0.17 - 0.03 * i) * s
        X = d.normalized(); Y = (up - X * X.dot(up)).normalized(); Z = X.cross(Y)
        out = crescent(L, W, 0.45)
        flat(u, trim, bone, root - X * 0.012 * s, d, up, [(a * 1.05, b * 1.12) for a, b in out], thick=0.026 * s, smooth=True)
        flat(u, mat, bone, root + Z * 0.0, d, up, out, thick=0.036 * s, smooth=True)
    if gem: u.ball(gem, bone, 0.042 * s, c + V((0.12 * sx * s, -0.08 * s, 0.02 * s)), scale=(0.8, 0.7, 1.2), seg=6, rings=4)
    if under:
        flat(u, under, bone, sh + V((0.15 * sx * s, 0.0, -0.06 * s)), (0.2 * sx, 0.0, -1.0), (0, -1, 0), leaf(0.36 * s, 0.24 * s), thick=0.025)


# ---------- heads ----------
def hair_cap(u, mat, bone, hc, r, fringe=True, locks=True, lock_len=1.5):
    """The hair over the crown, leaving the ears bare: a cap, two swept wings over the brow, locks before the ears."""
    hc = V(hc)
    u.ball(mat, bone, r * 1.07, hc + V((0, 0.16 * r, 0.2 * r)), scale=(0.95, 1.02, 0.96), seg=12, rings=7)
    if fringe:
        for sx in (-1, 1):
            u.box(mat, bone, (0.66 * r, 0.32 * r, 0.26 * r), hc + V((0.34 * r * sx, -0.66 * r, 0.64 * r)), rot=(0.5, 0.35 * sx, -0.25 * sx), bevel=0.02, seg=1)
    if locks:
        for sx in (-1, 1):
            u.limb(mat, bone, hc + V((0.72 * r * sx, -0.42 * r, 0.3 * r)), hc + V((0.8 * r * sx, -0.5 * r, -0.7 * r)), 0.24 * r, 0.12 * r, n=6)
            u.limb(mat, bone, hc + V((0.8 * r * sx, -0.5 * r, -0.7 * r)), hc + V((0.7 * r * sx, -0.6 * r, -lock_len * r)), 0.12 * r, 0.03 * r, n=5)


def ponytail(u, mat, head, b1, b2, k, p1, p2, p3, r0=0.06, ring='gold'):
    """A long tail of hair: a knot at k on the head bone with a ring, then a tapering lock through p1 (on bone b1)
    and p2 to p3 (on bone b2). b1's head should sit at k, b2's at p2."""
    k, p1, p2, p3 = V(k), V(p1), V(p2), V(p3)
    u.ball(mat, head, r0 * 1.25, k, seg=8, rings=5)
    d = (p1 - k).normalized()
    u.cyl(ring, head, r0 * 0.95, r0 * 0.95, r0 * 0.8, k + d * r0 * 0.9, rot=tuple(d.to_track_quat('Z', 'Y').to_euler()), n=8)
    curve(u, mat, b1, bez(k + d * r0, p1, p2, 3), r0 * 1.05, r0 * 0.75, n=7)
    q = p2 + (p2 - p1) * 0.5
    curve(u, mat, b2, bez(p2, q, p3, 3), r0 * 0.75, r0 * 0.12, n=6)


def elf_head(u, bone, hc, r, skin='skin', skinD='skinD', eye='eye', hair='hair', ink='ink', circlet='gold', gem='glow', ears=2.6, lips=True):
    """The Warband elf head: the race face with glowing eyes, very long swept ears (ears x the head's radius), a circlet."""
    elf_face(u, bone, hc, r, skin=skin, eye=eye, brow=hair, ink=ink, lips=skinD if lips else None)
    elf_ears(u, bone, hc, r, mat=skin, inner=skinD, L=r * ears)
    if circlet: elf_circlet(u, bone, hc, r, mat=circlet, gem=gem)


# ---------- motion ----------
def follow(u, n, specs, loop=False, cycles=3):
    """Make cloth, hair and feather bones trail their parents. Run it after the action is keyed.
    specs: [(bone, hang, k, d, maxang)], parents before children; hang is the rest vector from the bone's head to the
    middle of what it carries (unit frame); k is the spring's pull per frame (0.1 soft .. 0.5 stiff), d its damping
    (0.2 bouncy .. 0.6 heavy); maxang caps the lag angle. Each bone is keyed on every frame from 0 to n."""
    ao, scn = u.ao, u.scn; pbs = ao.pose.bones
    names = [s[0] for s in specs]
    K, PW, HD = {b: [] for b in names}, {b: [] for b in names}, {b: [] for b in names}
    for f in range(n + 1):
        scn.frame_set(f); bpy.context.view_layer.update()
        for b in names:
            pb = pbs[b]
            K[b].append(pb.rotation_euler.to_quaternion())
            PW[b].append(pb.parent.matrix.to_quaternion())
            HD[b].append(pb.head.copy())
    steps = list(range(cycles * n + 1)) if loop else list(range(n + 1))
    state = {}
    out = {b: [None] * (n + 1) for b in names}
    for i in steps:
        f = (i % n) if loop else i
        if loop and i == cycles * n: f = n
        corr = {}
        for (b, hang, k, d, maxang) in specs:
            hang = V(hang); Lh = hang.length
            par = pbs[b].parent.name
            head0 = HD[b][f]; Pw = PW[b][f]; Kq = K[b][f]
            if par in corr:
                Qp, hp0, hp1 = corr[par]
                head = hp1 + Qp @ (head0 - hp0); Pw = Qp @ Pw
            else:
                Qp = Quaternion(); head = head0
            T = head + (Pw @ Kq) @ hang
            if b not in state: state[b] = [T.copy(), T.copy()]
            P, Pprev = state[b]
            vel = (P - Pprev) * (1 - d)
            Pn = P + vel + (T - P) * k
            dv = Pn - head
            if dv.length < 1e-6: dv = T - head
            Pn = head + dv.normalized() * Lh
            q = (T - head).rotation_difference(Pn - head)
            ang = q.angle
            if ang > maxang:
                ax = q.axis; q = Quaternion(ax, maxang); Pn = head + q @ (T - head)
            state[b] = [Pn, P]
            Kn = Pw.inverted() @ q @ Pw @ Kq
            corr[b] = (q @ Qp, head0, head)
            if (not loop) or i >= (cycles - 1) * n:
                out[b][f] = Kn
    for b in names:
        pb = pbs[b]; prev = None
        for f in range(n + 1):
            q = out[b][f]
            if q is None: continue
            e = q.to_euler('XYZ', prev) if prev is not None else q.to_euler('XYZ')
            prev = e
            pb.rotation_euler = e
            pb.keyframe_insert('rotation_euler', frame=f)


def world_keys(u, bone, frames, fn):
    """Key bone at each frame so that it sits at fn(f) -> (location, (rx, ry, rz)) in the unit's frame, whatever its
    parents do (a dropped weapon). Run it after the action is keyed; frames in rising order."""
    pb = u.ao.pose.bones[bone]; prev = None
    for f in frames:
        u.scn.frame_set(f); bpy.context.view_layer.update()
        loc, rot = fn(f)
        sc = pb.scale.copy()
        pb.matrix = Matrix.Translation(V(loc)) @ Euler(rot, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal(tuple(sc) + (1,))
        bpy.context.view_layer.update()
        e = pb.rotation_euler.copy()
        if prev is not None: e.make_compatible(prev)
        pb.rotation_euler = e; prev = e.copy()
        pb.keyframe_insert('rotation_euler', frame=f); pb.keyframe_insert('location', frame=f)


def wave(t, *amps):
    """A smooth loop signal: sum of a * sin(k * t + phase) for (a, k, phase) in amps."""
    return sum(a * math.sin(k * t + ph) for a, k, ph in amps)


# ---------- quick look ----------
def fast(u):
    """With FAST=1 set, bake a small rough texture so a pose check builds in a fraction of the time."""
    if not os.environ.get('FAST'): return
    import types
    u.tex = 256
    def _bake(self, o):
        img = bpy.data.images.new(self.slug + '_paint', self.tex, self.tex, alpha=False)
        zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
        self._bake_mats(img, min(zs), max(zs))
        self.scn.render.engine = 'CYCLES'; self.scn.cycles.device = 'CPU'; self.scn.cycles.samples = 2
        n = int(os.environ.get('BL_THREADS', '0') or 0)
        if n > 0: self.scn.render.threads_mode = 'FIXED'; self.scn.render.threads = n
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='EMIT', margin=4, use_clear=True)
        return img
    u._bake = types.MethodType(_bake, u)
