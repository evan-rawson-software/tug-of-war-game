# Warband undead: shared parts and helpers for the undead units (wight, cinder ghoul, skeleton, bone colossus, wraith,
# pale priest, bonehurler). Keep these signatures stable: several unit scripts import them.
#
#   palette        UNDEAD_PAINT: yellowed bone, rusted black iron, black and plum grave cloth, tarnished gold
#   posing         fwd, over, place, loose, jerk
#   shapes         tube, long_bone, rag, rag_outline, chain, rivets, small_skull, skull, crack, onto, talons, pauldron
#   cloth motion   settle(): swings cloth, hair and chain bones like damped pendulums over an action that is already
#                  keyed, so they trail the body by a few frames and overshoot when it stops
import math, random
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
from kit import R, Lo, Sc, merge

V = Vector

UNDEAD_PAINT = {
    'bone':    ('#d8c9a0', 'bone'),      # yellowed ivory
    'boneD':   ('#a08c66', 'bone'),
    'iron':    ('#3e3a3e', 'metal'),     # rusted black iron
    'ironD':   ('#272328', 'metal'),
    'rust':    ('#7c4428', 'metal'),
    'rustL':   ('#a0602f', 'metal'),
    'gold':    ('#b88a3e', 'gold'),      # tarnished gold
    'grave':   ('#2c2531', 'fabric'),    # black grave cloth
    'plum':    ('#4c2a46', 'fabric'),
    'ink':     ('#18121c', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#4e3424', 'leather'),
    'leatherD': ('#33221a', 'leather'),
    'dirt':    ('#4a3e30', 'leather'),   # grave dirt
    'glow':    ('#f0ecff', 'glow'),
}


# ---------------- posing helpers ----------------
def fwd(ax, ay=0.0, az=0.0):
    """aims for a part built pointing forward (-Y), in the same angles as the kit's aims for a part built pointing
    up: ax = 0 points it up, pi/2 forward, pi down (negative tips it back over the shoulder); ay > 0 then tilts it
    toward the unit's left (+X); az > 0 swings it round toward the left."""
    D = Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(ay, 3, 'Y') @ Matrix.Rotation(ax, 3, 'X')
    e = (D @ Matrix.Rotation(-math.pi / 2, 3, 'X')).to_euler('XYZ')
    return (e.x, e.y, e.z)


def over(a, *bs):
    """a pose with some bones set outright: each later pose replaces the rotation, location or scale it gives"""
    out = {k: dict(v) for k, v in a.items() if k != 'aims'}
    out['aims'] = dict(a.get('aims', {}))
    for b in bs:
        for k, v in b.items():
            if k == 'aims': out['aims'].update(v)
            else: out.setdefault(k, {}).update(v)
    return out


def jerk(x, k=0.3):
    """a sine reshaped to snap from side to side and hold: the twitchy undead motion"""
    return math.copysign(abs(x) ** k, x)


def small_bevels(u, big=0.35):
    """small boxes get one bevel segment, which keeps the triangle count down"""
    box = u.box
    def b(mat, bone, size, loc, rot=(0, 0, 0), bevel=0.03, seg=None, **k):
        if seg is None: seg = 1 if max(size) < big else 2
        return box(mat, bone, size, loc, rot, bevel, seg, **k)
    u.box = b


def place(u, frame, bone, loc, rot):
    """key a bone at a spot and a turn in the unit's own frame (after the pose at that frame is keyed), so a loose
    part can land on the ground wherever its parents ended up."""
    bpy.context.view_layer.update()
    pb = u.ao.pose.bones[bone]
    pb.matrix = Matrix.LocRotScale(V(loc), rot if isinstance(rot, Euler) else Euler(rot, 'XYZ'), None)
    bpy.context.view_layer.update()
    pb.keyframe_insert('location', frame=frame); pb.keyframe_insert('rotation_euler', frame=frame)


def loose(u, bone, track, holds=()):
    """key a part that has come loose: track is [(frame, loc, rot)] in the unit's frame; holds are later frames at
    which the body was keyed, where the part has to be put back where it lies."""
    frames = sorted(set([f for f, _, _ in track] + [f for f in holds if f > track[0][0]]))
    for f in frames:
        hit = [t for t in track if t[0] == f]
        _, loc, rot = hit[0] if hit else max((t for t in track if t[0] <= f), key=lambda t: t[0])
        bpy.context.scene.frame_set(f)
        place(u, f, bone, loc, rot)


def where(u, frame, bone):
    """(location, euler) of a bone in the unit's frame at a frame: the starting point for a part that comes loose"""
    bpy.context.scene.frame_set(frame)
    m = u.ao.pose.bones[bone].matrix
    return tuple(m.to_translation()), tuple(m.to_euler('XYZ'))


# ---------------- cloth, hair and chains that lag ----------------
def settle(u, bones, n, loop=False, k=140.0, damp=8.0, length=0.4, bias=(0, 0, 0), limit=1.3, hang=(0, 0, -1),
           cycles=3, gain=1.0):
    """Swing hanging bones (capes, tabards, rags, hair, chains) like damped pendulums over the action that is keyed
    now, from frame 0 to n, so they trail the body 2 to 4 frames and overshoot when it stops. Call it at the end of an
    action, with parents before children (cape, then cape2). The keyed rotations stay the rest the cloth swings
    back to. bones: names, or (name, {k:, damp:, length:, bias:, hang:, gain:}) to tune one. bias: a direction
    added to where the cloth wants to hang, e.g. (0, 0.6, 0) to stream it backward in a walk. loop: the action loops,
    so the swing is run several cycles and the last one kept, which joins up."""
    ao = u.ao; scn = bpy.context.scene
    for item in bones:
        name, opt = (item, {}) if isinstance(item, str) else item
        kk = opt.get('k', k); cc = opt.get('damp', damp); Ln = opt.get('length', length)
        bi = V(opt.get('bias', bias)); hd = V(opt.get('hang', hang)).normalized(); gn = opt.get('gain', gain)
        pb = ao.pose.bones[name]
        rec = []
        for f in range(n + 1):
            scn.frame_set(f)
            W = pb.matrix.to_3x3().normalized()
            Lr = pb.rotation_euler.to_matrix()
            t = (W @ hd + bi).normalized()
            rec.append((pb.head.copy(), t, W, Lr, pb.rotation_euler.copy()))
        seq = (list(range(n)) * cycles + [0]) if loop else list(range(n + 1))
        a0, t0 = rec[seq[0]][0], rec[seq[0]][1]
        p = a0 + t0 * Ln; v = V((0, 0, 0))
        out = {}
        sub = 4; dt = 1.0 / 24 / sub
        prev = seq[0]
        for i, f in enumerate(seq):
            aA, tA = rec[prev][0], rec[prev][1]; aB, tB = rec[f][0], rec[f][1]
            for s in range(sub):
                w = (s + 1) / sub
                a = aA.lerp(aB, w); t = tA.lerp(tB, w).normalized()
                acc = (a + t * Ln - p) * kk - v * cc
                v = v + acc * dt; p = p + v * dt
                d = p - a
                if d.length < 1e-6: d = t.copy()
                dn = d.normalized(); p = a + dn * Ln; v = v - dn * v.dot(dn)
            prev = f
            if not loop or i >= len(seq) - n - 1:
                out[f if i < len(seq) - 1 or not loop else n] = (p - rec[f][0]).normalized()
        for f in range(n + 1):
            if f not in out: continue
            a, t, W, Lr, e0 = rec[f]
            d = out[f]
            q = t.rotation_difference(d)
            ang = q.angle * gn
            if ang > limit: ang = limit
            q = Quaternion(q.axis, ang) if q.angle > 1e-6 else Quaternion()
            B = W @ Lr.inverted()
            Ln_ = B.inverted() @ q.to_matrix() @ W
            e = Ln_.to_euler('XYZ', e0)
            pb.rotation_euler = e
            pb.keyframe_insert('rotation_euler', frame=f)


# ---------------- shapes ----------------
def tube(u, mat, bone, pts, radii, n=6, cap=True, smooth=True):
    """A tube swept along a list of points with a radius at each: ribs, curved bones, horns, hair, tendrils."""
    pts = [V(p) for p in pts]
    if isinstance(radii, (int, float)): radii = [radii] * len(pts)
    verts, faces = [], []
    prev_a = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if prev_a is None:
            up = V((0, 0, 1)) if abs(t.z) < 0.9 else V((1, 0, 0))
            a = t.cross(up).normalized()
        else:
            a = (prev_a - t * prev_a.dot(t)).normalized()
        prev_a = a
        b = t.cross(a).normalized()
        for j in range(n):
            ang = 2 * math.pi * j / n
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang)) * max(radii[i], 0.003))
    for i in range(len(pts) - 1):
        for j in range(n):
            faces.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
    if cap:
        faces.append(list(range(n))[::-1]); faces.append([(len(pts) - 1) * n + j for j in range(n)])
    import bmesh
    o = u.poly(mat, bone, verts, faces, smooth=smooth)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for pg in o.data.polygons: pg.use_smooth = smooth
    return o


def bez(p0, p1, p2, k=5):
    p0, p1, p2 = V(p0), V(p1), V(p2)
    return [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in (i / k for i in range(k + 1))]


def long_bone(u, mat, bone, a, b, r, knob=1.5, n=7, knobs=True):
    """a limb bone: a shaft with knobbly joint ends"""
    a, b = V(a), V(b)
    u.limb(mat, bone, a, b, r, r * 0.85, n=n)
    if not knobs: return
    d = (b - a).normalized(); side = d.cross(V((0, 1, 0)))
    if side.length < 0.1: side = V((1, 0, 0))
    side.normalize()
    for p in (a, b):
        for s in (-1, 1): u.ball(mat, bone, r * knob * 0.75, p + side * s * r * 0.55, seg=6, rings=4)


def rag_outline(w, length, teeth=5, jag=0.3, seed=0, flare=1.0):
    """A ragged strip of grave cloth in (x, z): the top edge (width w) at z = 0, hanging to a torn hem around
    z = -length, cut into teeth of uneven length. flare widens the hem."""
    rnd = random.Random(seed)
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    hw = w / 2 * flare
    pts.append((hw, -length * (0.72 + 0.1 * rnd.random())))
    for i in range(teeth):
        x0 = hw - (2 * hw) * (i + 0.5) / teeth
        x1 = hw - (2 * hw) * (i + 1.0) / teeth
        pts.append((x0, -length * (1.0 - jag * 0.4 * rnd.random())))
        if i < teeth - 1: pts.append((x1, -length * (1.0 - jag * (0.6 + 0.4 * rnd.random()))))
    pts.append((-hw, -length * (0.72 + 0.1 * rnd.random())))
    return pts


def rag(u, mat, bone, top, w, length, rot=(0, 0, 0), thick=0.022, teeth=5, jag=0.3, seed=0, flare=1.0, bevel=0.0):
    """A ragged hanging cloth: top edge centred at `top`, hanging down, facing -Y, turned by rot."""
    return u.plate(mat, bone, rag_outline(w, length, teeth, jag, seed, flare), top, rot=rot, thick=thick, bevel=bevel)


def chain(u, mat, bone, a, b, links=None, r=0.03, wire=0.008):
    """A chain of alternating links from a to b."""
    a, b = V(a), V(b); d = b - a; L = d.length
    links = links or max(2, int(L / (r * 1.6)))
    q = d.normalized().to_track_quat('Z', 'Y')
    for i in range(links):
        c = a + d * ((i + 0.5) / links)
        e = q.to_euler()
        rot = (Euler((math.pi / 2, 0, (math.pi / 2) * (i % 2)), 'XYZ').to_matrix())
        M = q.to_matrix() @ rot
        u.torus(mat, bone, r * 0.75, wire, c, rot=tuple(M.to_euler('XYZ')), seg=6, rseg=4)


def rivets(u, mat, bone, pts, r=0.016):
    for p in pts: u.ball(mat, bone, r, p, seg=5, rings=3)


def small_skull(u, bone, c, s, face=V((0, -1, 0)), mat='bone', matD='boneD', ink='ink', glow=None, jaw=True):
    """A small trophy skull at c of size s looking along face."""
    f = V(face).normalized(); side = f.cross(V((0, 0, 1)))
    if side.length < 0.1: side = V((1, 0, 0))
    side.normalize(); up = side.cross(f)
    u.ball(mat, bone, s, c, scale=(1, 1, 0.95), seg=7, rings=5)
    if jaw: u.ball(matD, bone, s * 0.62, c + f * s * 0.45 - up * s * 0.55, scale=(1, 1, 0.7), seg=5, rings=3)
    for k in (-1, 1):
        u.ball(ink, bone, s * 0.3, c + f * s * 0.8 + side * k * s * 0.36 + up * s * 0.05, seg=4, rings=3)
        if glow: u.ball(glow, bone, s * 0.15, c + f * s * 0.95 + side * k * s * 0.36 + up * s * 0.05, seg=4, rings=3)


def skull(u, bone, c, r, mat='bone', matD='boneD', ink='ink', glow='glow', jaw_bone=None, eye_bone=None, fangs=False,
          crack=True, lo=False, sockets=1.0):
    """A big Warband skull facing -Y at centre c, radius r: a domed cranium, a heavy overhanging brow, huge deep
    sockets with ghost-glow eyes on their own bone (so they can go out), sharp cheekbones, a grinning upper row of
    teeth and a lower jaw on jaw_bone (so it can gape). Returns the jaw hinge point."""
    c = V(c); eb = eye_bone or bone; jb = jaw_bone or bone
    sg, rg = (9, 6) if lo else (12, 8)
    u.ball(mat, bone, r, c + V((0, 0.06 * r, 0.08 * r)), scale=(0.92, 1.1, 0.98), seg=sg, rings=rg)
    u.box(mat, bone, (1.3 * r, 0.32 * r, 0.26 * r), c + V((0, -0.8 * r, 0.25 * r)), rot=(0.3, 0, 0), bevel=0.1 * r)   # brow
    u.box(mat, bone, (1.32 * r, 0.9 * r, 0.5 * r), c + V((0, -0.38 * r, -0.42 * r)), taper=(1.08, 1.0), bevel=0.16 * r)  # cheekbones
    u.box(matD, bone, (0.95 * r, 0.5 * r, 0.42 * r), c + V((0, -0.62 * r, -0.66 * r)), taper=(1.15, 1.0), bevel=0.1 * r)  # maxilla
    for sx in (-1, 1):
        u.ball(ink, bone, 0.34 * r * sockets, c + V((0.38 * r * sx, -0.74 * r, -0.04 * r)), scale=(1.0, 0.55, 1.05), seg=7 if lo else 8, rings=5)
        u.ball(glow, eb, 0.15 * r * sockets, c + V((0.38 * r * sx, -0.97 * r, -0.06 * r)), scale=(1.0, 0.45, 1.15), seg=6, rings=4)
        u.box(mat, bone, (0.2 * r, 0.75 * r, 0.25 * r), c + V((0.68 * r * sx, -0.42 * r, -0.36 * r)), rot=(0, 0, 0.2 * sx), bevel=0.07 * r)  # cheek arches
    u.poly(ink, bone, [(-0.12 * r, 0, 0.0), (0.12 * r, 0, 0.0), (0, 0, -0.3 * r)], loc=c + V((0, -1.0 * r, -0.28 * r)), solid=0.1 * r)  # nose
    # upper teeth
    u.box(mat, bone, (0.82 * r, 0.2 * r, 0.22 * r), c + V((0, -0.9 * r, -0.84 * r)), bevel=0.05 * r)
    if not lo:
        for i in range(-2, 3): u.box(ink, bone, (0.04 * r, 0.1 * r, 0.24 * r), c + V((i * 0.15 * r, -1.0 * r, -0.84 * r)), bevel=0)
    if fangs:
        for sx in (-1, 1): u.spike(mat, bone, c + V((0.3 * r * sx, -0.95 * r, -0.86 * r)), c + V((0.32 * r * sx, -0.98 * r, -1.18 * r)), 0.07 * r, n=4)
    if crack and not lo:
        for a, b in (((0.1, -0.5, 0.92), (0.32, -0.2, 0.96)), ((0.32, -0.2, 0.96), (0.28, 0.15, 1.02))):
            u.limb(ink, bone, c + V(a) * r, c + V(b) * r, 0.03 * r, 0.02 * r, n=4)
    # the jaw
    hinge = c + V((0, -0.2 * r, -0.85 * r))
    u.box(mat, jb, (1.0 * r, 0.85 * r, 0.24 * r), c + V((0, -0.55 * r, -1.12 * r)), taper=(1.15, 1.0), bevel=0.08 * r)
    u.box(mat, jb, (0.78 * r, 0.18 * r, 0.2 * r), c + V((0, -0.92 * r, -1.0 * r)), bevel=0.04 * r)
    if not lo:
        for i in range(-2, 3): u.box(ink, jb, (0.04 * r, 0.1 * r, 0.2 * r), c + V((i * 0.14 * r, -1.0 * r, -0.98 * r)), bevel=0)
    for sx in (-1, 1):
        u.box(mat, jb, (0.18 * r, 0.6 * r, 0.42 * r), c + V((0.48 * r * sx, -0.3 * r, -0.95 * r)), rot=(0.45, 0, 0), bevel=0.06 * r)
    return hinge


def onto(c, radii, pts, lift=1.01):
    """move points onto the surface of an ellipsoid (centre c, radii) along the line from its centre"""
    out = []
    for p in pts:
        d = V(p) - V(c)
        k = math.sqrt(sum((d[i] / radii[i]) ** 2 for i in range(3)))
        out.append(V(c) + d / k * lift)
    return out


def crack(u, bone, pts, w=0.018, out=(0, -1, 0), centre=None, char='char', glow='glow'):
    """a glowing crack running along a surface through the points: a scorched dark rim and a bright core strip,
    facing `out` (or facing away from `centre`, for a crack over a dome)"""
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); d = (b - a).normalized()
        o = ((a + b) / 2 - V(centre)).normalized() if centre is not None else V(out).normalized()
        s = d.cross(o).normalized() * w
        e = d * w * 0.8
        if char: u.poly(char, bone, [a - s * 2.2 - e, b - s * 1.6 + e, b + s * 1.6 + e, a + s * 2.2 - e], solid=0.01)
        u.poly(glow, bone, [a - s + o * 0.006, b - s * 0.6 + o * 0.006, b + s * 0.6 + o * 0.006, a + s + o * 0.006], solid=0.012)


def talons(u, mat, bone, base, fwd_, down, n=4, L=0.2, r=0.022, spread=0.05, curl=0.35, tip=None, tipL=0.35):
    """Long bony fingers ending in hooked talons from the knuckles at base, reaching along fwd_ and curling toward
    down. tip: a paint for the last segment (a glow claw). Returns nothing."""
    base, F, D = V(base), V(fwd_).normalized(), V(down).normalized()
    S = F.cross(D).normalized()
    for i in range(n):
        x = (i - (n - 1) / 2) * spread
        p0 = base + S * x
        d1 = (F + S * x * 1.5).normalized()
        p1 = p0 + d1 * L * 0.45
        d2 = (d1 + D * curl).normalized()
        p2 = p1 + d2 * L * 0.32
        d3 = (d2 + D * curl * 1.6).normalized()
        p3 = p2 + d3 * L * tipL
        u.limb(mat, bone, p0, p1, r, r * 0.85, n=5)
        u.ball(mat, bone, r * 0.95, p1, seg=5, rings=3)
        u.limb(mat, bone, p1, p2, r * 0.85, r * 0.7, n=5)
        u.spike(tip or mat, bone, p2, p3, r * 0.75, n=5)


def pauldron(u, bone, s, sx, size=0.26, plate='iron', plateD='ironD', trim='gold', spike='iron', team=None,
             rivet='gold', spikes=3, lames=2, drape=0.3):
    """A huge layered undead pauldron on the shoulder at s (sx = -1 right, +1 left): a high domed cap, lames
    stepping down over the upper arm, a trim band with rivets, spikes raking up and out, and a ragged team drape
    hanging under it."""
    s = V(s); z = size
    cap = s + V((0.05 * sx * z / 0.26, 0, 0.06 * z / 0.26))
    u.ball(plate, bone, z, cap, scale=(1.15, 1.12, 0.78), seg=10, rings=6)
    u.ball(trim, bone, z * 1.02, cap + V((0, 0, -0.02 * z / 0.26)), scale=(1.15, 1.12, 0.22), seg=12, rings=3)
    for i in range(lames):
        k = 1.0 - 0.06 * (i + 1)
        u.ball(plateD if i % 2 == 0 else plate, bone, z * k, cap + V((0.04 * sx * (i + 1), 0, -(0.1 + 0.09 * i) * z / 0.26)),
               scale=(1.12, 1.1, 0.5), seg=10, rings=4)
    # a raised ridge along the top
    u.box(plateD, bone, (0.05 * z / 0.26, z * 1.5, 0.09 * z / 0.26), cap + V((0.02 * sx, 0, z * 0.74)), rot=(0, 0.25 * sx, 0), bevel=0.02)
    for i in range(spikes):
        a = (i - (spikes - 1) / 2) * 0.75
        base = cap + V((0.35 * sx * z, math.sin(a) * z * 0.55, z * 0.55 + 0.1 * z * math.cos(a)))
        L = z * (1.45 if i == (spikes - 1) // 2 else 1.0)
        tip = base + V((0.55 * sx, math.sin(a) * 0.45, 0.85)).normalized() * L
        u.spike(spike, bone, base, tip, z * 0.17, n=5)
        u.cyl(plateD, bone, z * 0.2, z * 0.2, z * 0.06, base, rot=(V((0.55 * sx, math.sin(a) * 0.45, 0.85)).normalized().to_track_quat('Z', 'Y').to_euler()), n=6)
    if rivet:
        for i in range(4):
            a = -0.9 + 1.8 * i / 3
            u.ball(rivet, bone, 0.016 * z / 0.26 + 0.006, cap + V((z * 1.12 * sx * math.cos(a) * 0.98, -z * 1.12 * math.sin(a), -0.03 * z / 0.26)), seg=5, rings=3)
    if team:
        u.plate(team, bone, rag_outline(z * 1.6, drape, teeth=4, jag=0.35, seed=3 + (sx > 0)), cap + V((0.12 * sx * z / 0.26, 0, -0.18 * z / 0.26)),
                rot=(0, 0, math.pi / 2 * -sx + 0.0), thick=0.02)


# ---------------- legs that keep their feet on the ground ----------------
def leg_ik(u, sd, hip_off, foot, pitch=0.0, hx=0.0):
    """Rotations for thigh, shin and foot (side sd '_R' or '_L') that put the ankle at foot = (y, z) in the unit's
    frame with the hips moved by hip_off = (dy, dz). The knee bends forward. pitch > 0 points the toes down.
    hx: the hips' sideways shift, leaned out of the leg. Hips must not be pitched (lean the spine instead)."""
    th, sh, ft = 'thigh' + sd, 'shin' + sd, 'foot' + sd
    A, B, C = u.H[th], u.H[sh], u.H[ft]
    L1 = math.hypot(B.y - A.y, B.z - A.z); L2 = math.hypot(C.y - B.y, C.z - B.z)
    rt = math.atan2(B.y - A.y, -(B.z - A.z)); rs = math.atan2(C.y - B.y, -(C.z - B.z))
    hy, hz = A.y + hip_off[0], A.z + hip_off[1]
    dy, dz = foot[0] - hy, foot[1] - hz
    d = max(1e-3, min(math.hypot(dy, dz), L1 + L2 - 1e-3))
    base = math.atan2(dy, -dz)
    al = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    at = base - al
    ky, kz = hy + L1 * math.sin(at), hz - L1 * math.cos(at)
    as_ = math.atan2(foot[0] - ky, -(foot[1] - kz))
    lean = math.atan2(hx, A.z - C.z)
    return {th: R(at - rt, lean, 0), sh: R((as_ - rs) - (at - rt)), ft: R(pitch - (as_ - rs), -lean, 0)}


def legs(u, hip, fr, fl, hx=0.0):
    """Both legs: hip = (dy, dz) hips offset; fr, fl = (dy, dz, pitch) of each ankle from its rest spot."""
    out = {}
    for sd, f in (('_R', fr), ('_L', fl)):
        C = u.H['foot' + sd]
        out.update(leg_ik(u, sd, hip, (C.y + f[0], C.z + f[1]), f[2], hx))
    return out


def stride(ph, S=0.25, duty=0.6, lift=0.14, toe=0.22, drag=False):
    """(dy, dz, pitch) of an ankle at phase ph of a walk cycle: planted and sliding back under the body for `duty`
    of the cycle, then lifted and swung forward. drag=True: the foot barely lifts and its toes scrape along."""
    ph %= 1.0
    if ph < duty:
        s = ph / duty
        y, z, p = -S + 2 * S * s, 0.0, (0.0 if s < 0.8 else 0.35 * (s - 0.8) / 0.2)
    else:
        s = (ph - duty) / (1 - duty)
        e = s * s * (3 - 2 * s)
        y = S - 2 * S * e
        if drag:
            z, p = lift * math.sin(math.pi * s), 0.55 * math.sin(math.pi * min(1, s * 1.2)) + 0.35 * (1 - s) ** 2
        else:
            z, p = lift * math.sin(math.pi * s) + 0.03 * (1 - s), 0.35 * (1 - s) ** 2 - 0.3 * math.sin(math.pi * s) * s
    return (y, z + toe * math.sin(max(0.0, p)), p)


def flame(u, mat, bone, base, tip, w=0.05, wiggle=0.25, n=4, k=4):
    """A licking tongue of fire (or ghost-fire) from base to tip: a tapering tube with an S-bend, for glow paint."""
    base, tip = V(base), V(tip); d = tip - base
    side = d.cross(V((0, 0, 1)))
    if side.length < 1e-3: side = V((1, 0, 0))
    side = side.normalized() * d.length * wiggle
    pts = bez(base, base + d * 0.5 + side, tip - side * 0.4, k)
    tube(u, mat, bone, pts, [w * (1 - i / k) ** 0.8 + 0.004 for i in range(k + 1)], n=n, smooth=False)
