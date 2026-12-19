# Shared parts and motion for the Warband humans (paladin, winterguard_knight, pikeman, ember_archer, thunder_rider).
# Human language: blued and polished plate with gold trim, cream and crimson-brown linen, warm oak, heraldic tabards,
# crested or plumed helms, big layered pauldrons, upright proud stances and a disciplined march.
#
# Motion helpers:
#   ik(u, side, target, pole)    two-bone arm IK by aims (the fist's centre lands on target)
#   KP(u, f, P, iks, aimfn)      key a pose, then place fists by IK and aim weapons from the posed rig
#   wdir(d, roll)                aim euler pointing a bone (built along +Z) along d, turned by roll about itself
#   follow(u, specs, n, loop)    spring follow-through for cloth, plume and tail bones: they trail the body and
#                                overshoot when it stops; a floor keeps them off the ground in a fall
#   march(t, ...)                the human march for one leg pair at phase t
import math
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
from kit import R, Lo, Sc, merge
from races import flat, curve, bez

V = Vector
GRIP = V((0, -0.02, -0.08))     # the middle of a big fist, from the wrist


def side(sx, name):
    return name + ('_L' if sx > 0 else '_R')


# ---------------------------------------------------------------- shapes
def fixn(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o


def tube(u, mat, bone, pts, radii, n=8, sidev=(1, 0, 0), flatk=1.0, smooth=True):
    """A tube along a polyline, its radius varying point by point; flatk squashes it across sidev."""
    pts = [V(p) for p in pts]; m = len(pts)
    verts, faces = [], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        s = V(sidev); s = s - t * s.dot(t)
        if s.length < 1e-6: s = t.orthogonal()
        s.normalize(); w = t.cross(s)
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append(p + s * (radii[i] * math.cos(a)) + w * (radii[i] * flatk * math.sin(a)))
    for i in range(m - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range(n))[::-1]); faces.append(tuple(range((m - 1) * n, m * n)))
    return fixn(u.poly(mat, bone, verts, faces, smooth=smooth))


def sheet(u, mat, bone, fn, nu, nv, thick=0.03, smooth=True):
    """A cloth sheet with thickness: fn(s, t) gives the point for s, t in 0..1."""
    verts = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return fixn(u.poly(mat, bone, verts, faces, solid=thick, smooth=smooth))


def cloak(u, mat, bone, xh0, xh1, ztop, zbot, y0, y1, bulge=0.08, cols=8, rows=2, jag=None, thick=0.05, folds=0.03, wrap=0.0):
    """A cloak segment from ztop down to zbot, half width xh0 at the top to xh1 at the bottom, its middle at y0 at the
    top and y1 at the bottom, curving round the back (bulging toward +Y), deep vertical folds, an optional hem.
    wrap > 0 bends the side edges forward (toward -Y) round the body."""
    def fn(s, t):
        xh = xh0 + (xh1 - xh0) * t
        x = (2 * s - 1) * xh
        y = y0 + (y1 - y0) * t + bulge * (1 - (2 * s - 1) ** 2) + folds * math.sin(s * math.pi * 6) * (0.3 + t) - wrap * (2 * s - 1) ** 4
        z = ztop + (zbot - ztop) * t
        if jag and t > 0.999: z += jag(s)
        return (x, y, z)
    return sheet(u, mat, bone, fn, cols, rows, thick=thick)


def sunburst(u, mat, bone, c, rot, r0, r1, n=8, thick=0.02, phase=0.0):
    """A flat star of n rays from radius r0 to r1, drawn in the XZ plane facing -Y, turned by rot."""
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + phase + i * math.pi / n; r = r1 if i % 2 == 0 else r0
        pts.append((r * math.cos(a), 0, r * math.sin(a)))
    return u.poly(mat, bone, pts, [list(range(2 * n))[::-1]], loc=c, rot=rot, solid=thick, smooth=False)


def sun_emblem(u, bone, c, rot, s, gold='gold', light='light', glow='glow', thick=0.02):
    """The Warband humans' sun: eight long rays and eight short ones round a ring with a glowing heart (original)."""
    c = V(c)
    sunburst(u, gold, bone, c, rot, 0.38 * s, 1.0 * s, n=8, thick=thick)
    sunburst(u, light, bone, c, rot, 0.32 * s, 0.68 * s, n=8, thick=thick * 1.3, phase=math.pi / 8)
    Rm = _rotm(rot)
    u.lathe(gold, bone, [(0.36 * s, 0.0), (0.34 * s, -0.035)], c, rot=_compose(rot, (math.pi / 2, 0, 0)), n=10)
    u.ball(glow, bone, 0.22 * s, c + Rm @ V((0, -0.03, 0)), scale=_scl(Rm, (1, 0.45, 1)), rot=rot, seg=8, rings=4)


def _rotm(rot):
    from mathutils import Euler
    return Euler(rot, 'XYZ').to_matrix()


def _compose(rot, local):
    from mathutils import Euler
    return tuple((Euler(rot, 'XYZ').to_matrix() @ Euler(local, 'XYZ').to_matrix()).to_euler('XYZ'))


def _scl(Rm, s):
    return s   # ball() applies scale before rotation, so the local scale is right as it is


# ---------------------------------------------------------------- faces and bodies
def face(u, bone, hc, r, skin='skin', skinD=None, ink='ink', white='white', hair='hair', beard=None, brow=None, neck=True, ears=True):
    """A heroic human face facing -Y: a square jaw, a heavy brow, a strong nose, deep-set eyes with a glint.
    beard: None, 'stubble', 'short' or 'full'."""
    hc = V(hc); skinD = skinD or skin; brow = brow or hair
    u.ball(skin, bone, r, hc, scale=(0.92, 0.98, 1.04), seg=10, rings=7)
    u.box(skin, bone, (1.22 * r, 0.95 * r, 0.8 * r), hc + V((0, -0.26 * r, -0.5 * r)), taper=(1.12, 1.0), bevel=0.3 * r, seg=1)   # square jaw
    u.box(skinD, bone, (1.2 * r, 0.36 * r, 0.24 * r), hc + V((0, -0.78 * r, 0.2 * r)), rot=(0.3, 0, 0), bevel=0.1 * r, seg=1)      # brow ridge
    u.box(skin, bone, (0.3 * r, 0.42 * r, 0.56 * r), hc + V((0, -0.98 * r, -0.12 * r)), rot=(0.18, 0, 0), taper=(0.7, 0.55), bevel=0.1 * r, seg=1)  # nose
    for sx in (-1, 1):
        e = hc + V((0.36 * r * sx, -0.84 * r, 0.04 * r))
        u.box(ink, bone, (0.3 * r, 0.1 * r, 0.15 * r), e, rot=(0, 0.12 * sx, 0), bevel=0.04 * r, seg=1)
        u.ball(white, bone, 0.055 * r, e + V((0.05 * r * sx, -0.06 * r, 0.02 * r)), seg=5, rings=3)
        u.box(brow, bone, (0.42 * r, 0.14 * r, 0.12 * r), hc + V((0.38 * r * sx, -0.86 * r, 0.3 * r)), rot=(0.2, 0.22 * sx, 0), bevel=0.04 * r, seg=1)
        if ears: u.ball(skin, bone, 0.24 * r, hc + V((0.92 * r * sx, 0.02 * r, -0.02 * r)), scale=(0.45, 0.8, 1.2), seg=6, rings=4)
    u.box(ink, bone, (0.4 * r, 0.06 * r, 0.06 * r), hc + V((0, -0.9 * r, -0.5 * r)), bevel=0.02 * r, seg=1)   # mouth line
    if neck: u.cyl(skin, bone, 0.55 * r, 0.62 * r, 0.9 * r, hc + V((0, 0.12 * r, -1.0 * r)), n=8)
    if beard == 'full':
        u.box(hair, bone, (1.35 * r, 0.8 * r, 0.9 * r), hc + V((0, -0.5 * r, -0.86 * r)), taper=(1.15, 1.0), bevel=0.3 * r, seg=1)
        u.box(hair, bone, (0.8 * r, 0.55 * r, 0.55 * r), hc + V((0, -0.7 * r, -1.35 * r)), taper=(1.5, 1.2), bevel=0.2 * r, seg=1)
    elif beard == 'short':
        u.box(hair, bone, (1.3 * r, 0.7 * r, 0.55 * r), hc + V((0, -0.48 * r, -0.72 * r)), taper=(1.12, 1.0), bevel=0.22 * r, seg=1)
    if beard in ('full', 'short', 'moustache'):
        for sx in (-1, 1):
            u.limb(hair, bone, hc + V((0.04 * r * sx, -1.0 * r, -0.38 * r)), hc + V((0.5 * r * sx, -0.92 * r, -0.62 * r)), 0.14 * r, 0.07 * r, n=5)


def pauldron(u, bone, sh, sx, s=1.0, metal='steel', metalD='steelD', trim='gold', pad='team', rivet=None, lames=3,
             spikes=0, stud=None, panel='team', panel_trim=None, panel_len=0.32, ridge=True):
    """A great layered pauldron: a padded team roll, a big dome, lames stepping down and out over the upper arm, a
    trim band, rivets, a raised ridge, and a team cloth panel hanging under it. sh: the shoulder joint."""
    sh = V(sh); rivet = rivet or trim
    if pad: u.ball(pad, bone, 0.17 * s, sh + V((0.03 * sx * s, 0, -0.03 * s)), scale=(1.1, 1.15, 1.0), seg=8, rings=5)
    for i in range(lames)[::-1]:   # lames: each lower one a bit bigger and further out, banded with trim
        c = sh + V(((0.12 + 0.045 * i) * sx * s, 0, (-0.1 - 0.085 * i) * s))
        u.ball(metalD if i % 2 == 0 else metal, bone, (0.215 + 0.014 * i) * s, c, scale=(1.05, 1.18, 0.36), rot=(0, (0.35 + 0.14 * i) * sx, 0), seg=10, rings=4)
        u.ball(trim, bone, (0.228 + 0.014 * i) * s, c + V((0.005 * sx, 0, -0.018 * s)), scale=(1.05, 1.18, 0.12), rot=(0, (0.35 + 0.14 * i) * sx, 0), seg=10, rings=2)
    dome = sh + V((0.1 * sx * s, 0, 0.06 * s))
    u.ball(metal, bone, 0.25 * s, dome, scale=(1.1, 1.16, 0.72), rot=(0, 0.2 * sx, 0), seg=12, rings=6)
    u.ball(trim, bone, 0.262 * s, dome + V((0.012 * sx * s, 0, -0.035 * s)), scale=(1.1, 1.16, 0.2), rot=(0, 0.2 * sx, 0), seg=12, rings=2)
    if ridge:   # a raised ridge front to back over the top
        u.box(metalD, bone, (0.06 * s, 0.5 * s, 0.07 * s), dome + V((0.04 * sx * s, 0, 0.17 * s)), rot=(0, 0.18 * sx, 0), bevel=0.02 * s, seg=1)
        u.box(trim, bone, (0.065 * s, 0.4 * s, 0.03 * s), dome + V((0.04 * sx * s, 0, 0.21 * s)), rot=(0, 0.18 * sx, 0), bevel=0.01 * s, seg=1)
    for k in range(5):   # rivets round the rim, front, outside and back
        a = math.pi * (-0.75 + 1.5 * k / 4)
        p = dome + V((sx * 0.25 * s * math.cos(a) * 0.95 + 0.03 * sx * s, 0.28 * s * math.sin(a), -0.02 * s))
        u.ball(rivet, bone, 0.026 * s, p, seg=4, rings=2)
    for k in range(spikes):
        a = (k - (spikes - 1) / 2) * 0.55
        b = dome + V((0.12 * sx * s, 0.16 * s * math.sin(a), 0.12 * s))
        u.spike(metalD, bone, b, b + V((0.12 * sx * s, 0.08 * s * math.sin(a), 0.16 * s)), 0.04 * s, n=5)
    if stud: u.ball(stud, bone, 0.045 * s, dome + V((0.1 * sx * s, -0.22 * s, 0.06 * s)), scale=(1, 0.6, 1), seg=6, rings=4)
    if panel:   # team cloth hanging from under the pauldron down the outside of the upper arm
        root = sh + V((0.21 * sx * s, 0, -0.14 * s))
        w = 0.13 * s; L = panel_len * s
        flat(u, panel, bone, root, (0.18 * sx, 0, -1), (0, 1, 0), [(0, -w), (0, w), (L * 0.9, w * 0.95), (L, 0.0), (L * 0.9, -w * 0.95)], thick=0.03)
        if panel_trim:
            flat(u, panel_trim, bone, root + V((0.012 * sx, 0, 0)), (0.18 * sx, 0, -1), (0, 1, 0),
                 [(L * 0.78, -w * 1.02), (L * 0.78, w * 1.02), (L * 0.9, w * 1.0), (L + 0.025, 0.0), (L * 0.9, -w * 1.0)], thick=0.036)
    return dome


def plate_leg(u, sx, H, s=1.0, metal='steel', metalD='steelD', trim='gold', under='leather', boot='steelD', stud=None, fur=None):
    """An armoured leg on thigh/shin/foot: a cuisse, a big knee cop with a fan wing, a greave, a broad sabaton."""
    th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
    hip, knee, ank = H[th], H[sh], H[ft]
    u.limb(under, th, hip + V((0, 0, 0.04)), knee, 0.12 * s, 0.1 * s, n=10)
    u.box(metal, th, (0.25 * s, 0.17 * s, 0.34 * s), hip.lerp(knee, 0.48) + V((0.01 * sx, -0.07 * s, 0)), taper=(0.88, 0.85), bevel=0.05 * s)
    u.box(trim, th, (0.255 * s, 0.175 * s, 0.035 * s), hip.lerp(knee, 0.12) + V((0.01 * sx, -0.075 * s, 0)), bevel=0.012 * s, seg=1)
    u.ball(metal, sh, 0.13 * s, knee + V((0, -0.065 * s, 0.01)), scale=(1.0, 0.85, 0.95), seg=10, rings=6)
    flat(u, metalD, sh, knee + V((0.07 * sx * s, -0.05 * s, 0.02)), (sx, -0.2, 0.25), (0, -1, 0.2), [(0, -0.07 * s), (0.1 * s, -0.08 * s), (0.15 * s, 0.0), (0.1 * s, 0.08 * s), (0, 0.07 * s)], thick=0.03)
    if stud: u.ball(stud, sh, 0.04 * s, knee + V((0, -0.19 * s, 0.01)), scale=(1, 0.6, 1), seg=8, rings=5)
    else: u.ball(trim, sh, 0.035 * s, knee + V((0, -0.185 * s, 0.01)), scale=(1, 0.6, 1), seg=6, rings=4)
    u.limb(under, sh, knee, ank + V((0, 0, 0.05)), 0.09 * s, 0.08 * s, n=8)
    u.box(metal, sh, (0.21 * s, 0.17 * s, 0.32 * s), knee.lerp(ank, 0.45) + V((0, -0.035 * s, 0)), taper=(1.15, 1.12), bevel=0.05 * s)
    u.box(metalD, sh, (0.04 * s, 0.03 * s, 0.3 * s), knee.lerp(ank, 0.45) + V((0, -0.125 * s, 0)), bevel=0.01, seg=1)
    if fur:
        u.cyl(fur, sh, 0.15 * s, 0.15 * s, 0.1 * s, ank + V((0, 0.0, 0.08 * s)), n=10)
    u.box(boot, ft, (0.24 * s, 0.42 * s, 0.15 * s), ank + V((0, -0.09 * s, -0.055 * s)), taper=(0.9, 0.82), bevel=0.05 * s, seg=1)
    u.box(metal, ft, (0.2 * s, 0.17 * s, 0.1 * s), ank + V((0, -0.25 * s, -0.06 * s)), rot=(0.3, 0, 0), bevel=0.035 * s, seg=1)
    u.box(trim, ft, (0.21 * s, 0.035 * s, 0.06 * s), ank + V((0, -0.17 * s, -0.02 * s)), rot=(0.4, 0, 0), bevel=0.01, seg=1)
    u.box('leatherD' if 'leatherD' in u.PAINT else boot, ft, (0.25 * s, 0.43 * s, 0.035 * s), ank + V((0, -0.09 * s, -0.12 * s)), bevel=0.012, seg=1)


def gauntlet(u, sx, H, s=1.0, metal='steel', metalD='steelD', trim='gold', glove='leatherD', cuff=True):
    """A big armoured fist and a flared cuff at the wrist."""
    fo, ha = side(sx, 'fore'), side(sx, 'hand')
    w = H[ha]
    if cuff:
        u.cyl(metal, fo, 0.085 * s, 0.125 * s, 0.14 * s, w + V((0, 0, 0.09 * s)), n=12, bevel=0.01)
        u.cyl(trim, fo, 0.13 * s, 0.13 * s, 0.03 * s, w + V((0, 0, 0.03 * s)), n=12)
    g = w + GRIP * s
    u.box(glove, ha, (0.15 * s, 0.17 * s, 0.16 * s), g + V((0, 0.01, 0.005)), bevel=0.05 * s, seg=1)
    u.box(metal, ha, (0.165 * s, 0.13 * s, 0.07 * s), g + V((0, -0.01, 0.06 * s)), bevel=0.02 * s, seg=1)
    u.box(metalD, ha, (0.165 * s, 0.07 * s, 0.11 * s), g + V((0, -0.08 * s, -0.005)), bevel=0.02 * s, seg=1)   # knuckles
    u.limb(glove, ha, g + V((-0.06 * sx * s, -0.04 * s, 0.02)), g + V((-0.07 * sx * s, -0.1 * s, -0.03 * s)), 0.03 * s, 0.025 * s, n=6)  # thumb


def belt(u, bone, c, w, d, mat='leatherD', buckle='gold', gem=None, pouches=(), s=1.0):
    """A thick belt round the waist (a bevelled band), a big buckle, pouches at the given x offsets."""
    c = V(c)
    u.box(mat, bone, (w, d, 0.075 * s), c, bevel=0.025 * s, seg=1)
    u.box(buckle, bone, (0.13 * s, 0.05 * s, 0.11 * s), c + V((0, -d / 2 - 0.01, 0)), bevel=0.02 * s, seg=1)
    if gem: u.ball(gem, bone, 0.032 * s, c + V((0, -d / 2 - 0.04, 0)), scale=(1, 0.5, 1), seg=8, rings=5)
    for px in pouches:
        p = c + V((px, -d * 0.35, -0.07 * s))
        u.box(mat, bone, (0.11 * s, 0.09 * s, 0.13 * s), p, bevel=0.03 * s, seg=1)
        u.box('leather' if 'leather' in u.PAINT else mat, bone, (0.12 * s, 0.1 * s, 0.04 * s), p + V((0, 0, 0.055 * s)), bevel=0.012, seg=1)
        u.ball(buckle, bone, 0.014 * s, p + V((0, -0.05 * s, 0.04 * s)), seg=5, rings=3)


def tabard(u, bone, top, w, L, mat='team', trim=None, emblem=None, back=False, thick=0.03, flare=1.12):
    """A big heraldic tabard panel hanging from top (its upper middle) to a pointed hem, a trim border."""
    top = V(top); tilt = 0.06 if back else -0.06; behind = -0.014 if back else 0.014
    out = [(-w, 0.0), (w, 0.0), (w * flare, -L * 0.82), (w * 0.5, -L * 0.9), (0.0, -L), (-w * 0.5, -L * 0.9), (-w * flare, -L * 0.82)]
    u.plate(mat, bone, out, top, rot=(tilt, 0, 0), thick=thick, bevel=0.008)
    if trim:
        big = [(x * 1.12 + (0.0), z * 1.05 + 0.01) for x, z in out]
        u.plate(trim, bone, big, top + V((0, behind, 0)), rot=(tilt, 0, 0), thick=thick * 0.7, bevel=0.005)
    if emblem: emblem(top + V((0, -behind * 1.6, -L * 0.42)))


# ---------------------------------------------------------------- motion
def wdir(d, roll=0.0):
    """Aim euler (for key()'s aims) pointing a bone built along +Z along d, turned by roll about its own axis."""
    q = V((0, 0, 1)).rotation_difference(V(d).normalized()) @ Quaternion((0, 0, 1), roll)
    return tuple(q.to_euler('XYZ'))


def posed(u, bone, p):
    """Where the rest-pose point p (unit frame), carried by bone, is now."""
    return u.ao.pose.bones[bone].matrix @ (V(p) - u.H[bone])


def ik(u, sd, target, pole, grip=GRIP, pre=''):
    """Two-bone IK by aims for arm/fore/hand + sd (prefix pre for riders): the fist's centre lands on target."""
    pbs, H = u.ao.pose.bones, u.H
    up, lo, ha = pre + 'arm' + sd, pre + 'fore' + sd, pre + 'hand' + sd
    S = pbs[up].matrix.to_translation()
    r1 = H[lo] - H[up]; r2 = (H[ha] + grip) - H[lo]
    l1, l2 = r1.length, r2.length
    d = V(target) - S
    D = max(abs(l1 - l2) + 1e-3, min(d.length, (l1 + l2) * 0.999)); dn = d.normalized()
    a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0.0, l1 * l1 - a * a))
    pv = V(pole); pv = (pv - dn * pv.dot(dn)).normalized()
    E = S + dn * a + pv * h; T = S + dn * D
    q1 = r1.normalized().rotation_difference((E - S).normalized())
    q2 = r2.normalized().rotation_difference((T - E).normalized())
    e1, e2 = tuple(q1.to_euler('XYZ')), tuple(q2.to_euler('XYZ'))
    return {up: e1, lo: e2, ha: e2}


def KP(u, f, P, iks=None, aimfn=None, grip=GRIP, pre=''):
    """Key a pose; iks {side: (target or fn(u), pole)} places the fists; aimfn {bone: fn(u) -> euler} aims bones
    from the posed rig (after the IK)."""
    P = dict(P)
    u.key(f, P)
    if iks:
        aims = {}
        for sd, (tf, pole) in iks.items():
            aims.update(ik(u, sd, tf(u) if callable(tf) else tf, pole, grip=grip, pre=pre))
        P2 = dict(P); A = dict(aims); A.update({k: v for k, v in P.get('aims', {}).items() if k not in aims}); P2['aims'] = A
        u.key(f, P2); P = P2
    if aimfn:
        extra = {k: fn(u) for k, fn in aimfn.items()}
        P3 = dict(P); A = dict(P.get('aims', {})); A.update(extra); P3['aims'] = A
        u.key(f, P3); P = P3
    return P


def follow(u, specs, n, loop=False, cycles=3, floor=0.035):
    """Spring follow-through. specs: [(bone, tip, k, damp, gravity)], parents before children. tip is the bone's
    hanging direction and length in the rest pose (e.g. (0, 0.05, -0.5) for a cape). Each frame the bone's tip is
    pulled toward where the keyed pose puts it (k), with damping; so it trails the body by a few frames and
    overshoots when the body stops. gravity pulls the target down (0..1). The tip never goes below floor."""
    scn = u.scn; pbs = u.ao.pose.bones
    for spec in specs:
        bone, tip = spec[0], V(spec[1])
        k = spec[2] if len(spec) > 2 else 0.3
        dmp = spec[3] if len(spec) > 3 else 0.3
        g = spec[4] if len(spec) > 4 else 0.0
        pb = pbs[bone]; L = tip.length
        heads, tips, mats, locs = [], [], [], []
        for f in range(n + 1):
            scn.frame_set(f); bpy.context.view_layer.update()
            m = pb.matrix.copy(); h = m.to_translation(); t = m @ tip
            if g:
                dd = (t - h).normalized() + V((0, 0, -g)); t = h + dd.normalized() * L
            heads.append(h); tips.append(t); mats.append(m); locs.append(pb.location.copy())
        total = cycles * n if loop else n
        p = tips[0].copy(); v = V((0, 0, 0)); out = [None] * (n + 1)
        for i in range(total + 1):
            fr = (i % n) if loop else i
            T, h = tips[fr], heads[fr]
            v = v + (T - p) * k - v * dmp
            p = p + v
            p = h + (p - h).normalized() * L
            if p.z < floor:
                p.z = floor; v.z = max(0.0, v.z); p = h + (p - h).normalized() * L
            if not loop or i >= total - n: out[fr] = p.copy()
        if loop: out[n] = out[0]
        last = None
        for f in range(n + 1):
            scn.frame_set(f); bpy.context.view_layer.update()
            h, M0 = heads[f], mats[f]
            q = (M0 @ tip - h).rotation_difference(out[f] - h)
            pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M0
            bpy.context.view_layer.update()
            pb.location = locs[f]
            e = pb.rotation_euler.copy()
            if last is not None: e.make_compatible(last)
            pb.rotation_euler = e; last = e.copy()
            pb.keyframe_insert('rotation_euler', frame=f)


def march(t, stride=0.55, knee=1.0, sides=('_R', '_L'), pre=''):
    """A firm march at phase t: thighs swing, knees lift on the forward swing, feet roll heel to toe."""
    s = math.sin(t)
    P = {}
    for sd, sg in zip(sides, (-1, 1)):
        leg = sg * stride * s
        kn = max(0.0, knee * math.sin(t + 1.4 + (0 if sg < 0 else math.pi))) + 0.1
        P[pre + 'thigh' + sd] = R(leg)
        P[pre + 'shin' + sd] = R(kn)
        P[pre + 'foot' + sd] = R(-leg * 0.45 - kn * 0.5)
    return P


def lerp_pose(a, b, w):
    """A pose part way (w) from a to b (rotations and locations; scales and aims from the nearer)."""
    out = {}
    for key in set(a) | set(b):
        if key == 'aims': continue
        da, db = a.get(key, {}), b.get(key, {})
        d = {}
        for kk in ('r', 'l'):
            va = da.get(kk, (0, 0, 0)); vb = db.get(kk, (0, 0, 0))
            d[kk] = tuple(x + (y - x) * w for x, y in zip(va, vb))
        sc = (db if w > 0.5 else da).get('s')
        if sc: d['s'] = sc
        out[key] = d
    return out
