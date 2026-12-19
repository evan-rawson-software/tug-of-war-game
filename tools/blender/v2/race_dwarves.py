# Warband dwarves: shared parts and motion for the dwarf units (Frostbreaker, Runecaster, Firebrand, Earthshaker,
# Dawn Cannon). Dwarves are stocky (about 1.35 to 1.5 m to the helm), very wide, top-heavy, in bronze, brass and dark
# gunmetal with riveted plates, glowing rune channels, huge braided beards and horned or crested helms. They walk
# with short quick heavy stomps and a big side-to-side roll.
import math
import bpy
from mathutils import Vector, Matrix
from kit import R, Lo, Sc, merge
from races import flat, curve, bez, horn

V = Vector
GRIP = V((0, -0.02, -0.07))


# ---------- posing: two-handed grips (arm IK) and weapons aimed through both fists ----------
def apply_pose(u, P):
    for pb in u.ao.pose.bones:
        d = P.get(pb.name, {})
        pb.rotation_euler = d.get('r', (0, 0, 0)); pb.location = d.get('l', (0, 0, 0)); pb.scale = d.get('s', (1, 1, 1))
    bpy.context.view_layer.update()


def grip_at(u, hand, grip=GRIP):
    return u.ao.pose.bones[hand].matrix @ grip


def reach(u, P, sd, target, grip=GRIP, prefix=''):
    """Turn arm and forearm on side sd ('_R' or '_L') so the fist lands on target (unit frame). Returns the new pose."""
    a_n, f_n, h_n = prefix + 'arm' + sd, prefix + 'fore' + sd, prefix + 'hand' + sd
    arm, fore = u.ao.pose.bones[a_n], u.ao.pose.bones[f_n]
    P = merge(P)
    x = list(P.get(a_n, {}).get('r', (0, 0, 0))) + [P.get(f_n, {}).get('r', (0, 0, 0))[0]]
    apply_pose(u, P)
    T = V(target)

    def err(v):
        arm.rotation_euler = v[0:3]; fore.rotation_euler = (min(0.0, v[3]), 0, 0)
        bpy.context.view_layer.update()
        e = (grip_at(u, h_n, grip) - T).length
        return e + 0.02 * abs(v[2]) + 0.01 * abs(v[1])
    best = err(x); step = 0.4
    while step > 0.004:
        moved = False
        for i in range(4):
            for dv in (step, -step):
                y = list(x); y[i] += dv
                e = err(y)
                if e < best: best, x, moved = e, y, True
        if not moved: step *= 0.5
    P[a_n] = dict(P.get(a_n, {}), r=tuple(x[0:3]))
    P[f_n] = dict(P.get(f_n, {}), r=(min(0.0, x[3]), 0, 0))
    return P


def aim_euler(d):
    d = V(d).normalized()
    return (math.atan2(-d.y, d.z), math.asin(max(-1, min(1, d.x))), 0.0)


def rotz(v, a):
    return Matrix.Rotation(a, 3, 'Z') @ V(v)


def key2(u, f, P, right, dirv, gap=0.24, weapon='hammer', yaw=0.0, extra_aims=None, grip=GRIP, post=None):
    """Key a pose with the weapon in both fists: the right fist on `right`, the left `gap` further along `dirv`,
    the weapon pointing from the right fist through the left. yaw: the root's turn about Z in this pose (targets and
    directions are given as if unturned and turned with it)."""
    right = rotz(right, yaw); d = rotz(dirv, yaw).normalized()
    P = reach(u, P, '_R', right, grip)
    P = reach(u, P, '_L', right + d * gap, grip)
    apply_pose(u, P)
    d2 = grip_at(u, 'hand_L', grip) - grip_at(u, 'hand_R', grip)
    if d2.length < 0.08 or (grip_at(u, 'hand_L', grip) - (right + d * gap)).length > 0.09: d2 = d
    aims = {weapon: aim_euler(d2)}
    if extra_aims: aims.update(extra_aims)
    if post: P = post(P)
    u.key(f, merge(P, {'aims': aims}))
    return P


def lagged(t, lag, amp):
    return amp * math.sin(t - lag)


# ---------- shapes ----------
def curved(u, mat, bone, xh, ztop, zbot, y0, bulge, cols, rows, flare=0.0, jag=None, solid=0.06, folds=0.0, tilt=0.04):
    """A cloak panel: a sheet curving round the back (bulging toward +Y), widening toward the bottom, an optional ragged hem."""
    verts, faces = [], []
    for j in range(rows + 1):
        tj = j / rows
        for i in range(cols + 1):
            ti = i / cols
            x = (-xh + 2 * xh * ti) * (1 + flare * tj)
            y = y0 + bulge * (1 - (2 * ti - 1) ** 2) + tilt * tj + folds * math.sin(ti * math.pi * 5)
            z = ztop + (zbot - ztop) * tj + (jag[i] if (jag and j == rows) else 0)
            verts.append((x, y, z))
    W = cols + 1
    for j in range(rows):
        for i in range(cols):
            faces.append([j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, bevel=0.0, smooth=True)


def banner(u, mat, bone, top, w, h, y_out=-1, points=2, solid=0.03, flare=0.12, sag=0.04, rot=(0, 0, 0)):
    """A hanging cloth panel (tabard, pauldron flap): top edge centred on `top`, width w, length h, the hem cut in points."""
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    hw = w / 2 * (1 + flare)
    if points == 1:
        pts += [(hw, -h * 0.82), (0.0, -h), (-hw, -h * 0.82)]
    elif points == 2:
        pts += [(hw, -h), (hw * 0.35, -h * 0.84), (0.0, -h * 0.95), (-hw * 0.35, -h * 0.84), (-hw, -h)]
    else:
        pts += [(hw, -h), (-hw, -h)]
    return u.plate(mat, bone, pts, top, rot=rot, thick=solid, bevel=0.006)


def pauldron(u, bone, sh, sx, s=1.0, plate='steel', plateD='steelD', trim='gold', rivet='gold', rune='glow', team='team',
             spikes=0, crest=None, flap=True, layers=3, flap_len=0.26):
    """The dwarf signature: a huge layered shoulder guard. Three domed lames stepping down and out, each with a trim
    band at its rim, a riveted top, a glowing rune channel down the top lame, and a team cloth flap hanging under it."""
    sh = V(sh)
    top_c = None
    for i in range(layers):
        k = layers - 1 - i        # lowest first so upper ones overlap
        c = sh + V(((0.07 + 0.06 * k) * sx * s, 0.0, (0.12 - 0.085 * k) * s))
        r = (0.25 - 0.02 * k) * s
        tilt = (0.28 + 0.16 * k) * sx
        prof = [(0.0, (0.62 if k == 0 else 0.45) * r), (0.55 * r, (0.5 if k == 0 else 0.38) * r), (0.88 * r, 0.24 * r), (r, 0.0), (r * 1.02, -0.06 * r)]
        u.lathe(plate if k % 2 == 0 else plateD, bone, prof, c, rot=(0, tilt, 0), n=12)
        u.torus(trim, bone, r * 0.98, 0.022 * s, c + V((math.sin(tilt) * -0.02 * r, 0, -0.02 * r)), rot=(0, tilt, 0), seg=12, rseg=3)
        if k == 0: top_c, top_r, top_t = c, r, tilt
    # rivets round the top lame and a ridge with a glowing rune channel
    M = Matrix.Rotation(top_t, 3, 'Y')
    for j in range(6):
        a = -math.pi * 0.85 + j * math.pi * 1.7 / 5
        p = top_c + M @ V((0.8 * top_r * math.cos(a), 0.8 * top_r * math.sin(a), 0.27 * top_r))
        u.ball(rivet, bone, 0.022 * s, p, seg=5, rings=3)
    u.box(plateD, bone, (0.07 * s, 0.36 * s, 0.07 * s), top_c + M @ V((0, 0, 0.56 * top_r)), rot=(0, top_t, 0), bevel=0.02 * s, seg=1)
    if rune:
        u.box(rune, bone, (0.022 * s, 0.2 * s, 0.03 * s), top_c + M @ V((0, 0, 0.6 * top_r + 0.025 * s)), rot=(0, top_t, 0), bevel=0.004, seg=1)
        for sy in (-1, 1):
            u.box(rune, bone, (0.022 * s, 0.07 * s, 0.03 * s), top_c + M @ V((0.03 * sy * s, 0.06 * s, 0.58 * top_r + 0.02 * s)), rot=(0, top_t, 0.7 * sy), bevel=0.0, seg=1)
    for j in range(spikes):
        a = (j - (spikes - 1) / 2) * 0.55
        b = top_c + M @ V((0.15 * top_r, 0.5 * top_r * math.sin(a), 0.4 * top_r))
        u.spike(plateD, bone, b, b + V((0.1 * sx * s, 0.03 * math.sin(a) * s, 0.17 * s)), 0.045 * s, n=6)
    if crest:
        flat(u, crest, bone, top_c + M @ V((0, 0.2 * top_r, 0.42 * top_r)), (0, -1, 0.15), (sx * 0.4, 0, 1),
             [(0, 0), (0.08 * s, 0.1 * s), (0.3 * s, 0.13 * s), (0.42 * s, 0.05 * s), (0.4 * s, 0.0)], thick=0.03, bevel=0.006)
    if flap and team:
        # the team flap hangs from under the lames down the outside of the upper arm
        top = sh + V((0.2 * sx * s, -0.0, -0.05 * s))
        banner(u, team, bone, top, 0.24 * s, flap_len * s, points=1, solid=0.025, flare=0.1, rot=(0, 0, math.pi / 2 * sx))
        u.box(trim, bone, (0.03, 0.26 * s, 0.03), top + V((0.0, 0, 0.0)), bevel=0.008, seg=1)


def boot_leg(u, sx, th, sh, ft, hip_z=0.58, knee_z=0.32, x=0.17, s=1.0, cloth='leather', boot='leatherD', plate='steel',
             plateD='steelD', trim='gold', fur='fur', sole='ironD', rune='glow', greave=True):
    """A short thick dwarf leg: breeches, a riveted knee cop, a greave, a huge iron-toed boot with a fur cuff."""
    X = x * sx
    u.limb(cloth, th, (X, 0, hip_z + 0.02), (X, 0, knee_z + 0.02), 0.14 * s, 0.12 * s, n=10)
    u.ball(cloth, th, 0.14 * s, (X, 0, hip_z), seg=10, rings=6)
    u.limb(cloth, sh, (X, 0, knee_z), (X, 0.0, 0.16), 0.115 * s, 0.11 * s, n=10)
    if greave:
        u.box(plate, sh, (0.2 * s, 0.1 * s, 0.2 * s), (X, -0.08 * s, 0.24), taper=(1.1, 1.0), bevel=0.035)
        u.box(trim, sh, (0.21 * s, 0.11 * s, 0.03), (X, -0.08 * s, 0.335), bevel=0.01, seg=1)
    u.ball(plate, sh, 0.12 * s, (X, -0.07 * s, knee_z + 0.01), scale=(1.0, 0.8, 0.95), seg=10, rings=6)   # knee cop
    u.ball(plateD, sh, 0.06 * s, (X, -0.155 * s, knee_z + 0.01), scale=(1, 0.6, 1), seg=8, rings=5)
    if rune: u.box(rune, sh, (0.025, 0.02, 0.07 * s), (X, -0.19 * s, knee_z + 0.01), bevel=0.004, seg=1)
    u.cyl(fur, sh, 0.17 * s, 0.155 * s, 0.11, (X, 0.0, 0.19), n=10)
    u.box(boot, ft, (0.27 * s, 0.44 * s, 0.17), (X, -0.08 * s, 0.085), taper=(0.92, 0.82), bevel=0.06)
    u.box(plateD, ft, (0.24 * s, 0.17 * s, 0.12), (X, -0.25 * s, 0.075), rot=(0.25, 0, 0), bevel=0.04, seg=1)   # iron toe cap
    u.box(trim, ft, (0.245 * s, 0.03, 0.04), (X, -0.17 * s, 0.11), bevel=0.01, seg=1)
    u.box(sole, ft, (0.28 * s, 0.45 * s, 0.035), (X, -0.08 * s, 0.017), bevel=0.012, seg=1)


def belt(u, bone, z, rx, ry, leather='leatherD', buckle='gold', rune='glow', pouch='leather', trim='gold', n=16):
    """A thick belt round the waist with a big square rune buckle and pouches on the hips."""
    u.cyl(leather, bone, rx, rx, 0.11, (0, 0, z), n=n, bevel=0.01)
    u.box(buckle, bone, (0.2, 0.07, 0.17), (0, -ry - 0.02, z), bevel=0.03)
    u.box(leather, bone, (0.11, 0.04, 0.09), (0, -ry - 0.06, z), bevel=0.012, seg=1)
    if rune: u.box(rune, bone, (0.05, 0.03, 0.07), (0, -ry - 0.08, z), rot=(0, 0.785, 0), bevel=0.006, seg=1)
    for sx in (-1, 1):
        u.box(pouch, bone, (0.12, 0.1, 0.14), (rx * 0.82 * sx, -ry * 0.55, z - 0.07), rot=(0, 0, -0.5 * sx), bevel=0.03)
        u.box(trim, bone, (0.05, 0.03, 0.04), (rx * 0.86 * sx, -ry * 0.55 - 0.06, z - 0.03), rot=(0, 0, -0.5 * sx), bevel=0.008, seg=1)


def beard_braids(u, bone, top, n=2, spread=0.12, L=0.2, r=0.04, mat='hair', ring='gold', bead=None):
    """Thick braids hanging from the bottom of the beard, each bound with two metal rings and a bead tip."""
    top = V(top)
    for i in range(n):
        x = (i - (n - 1) / 2) * spread
        a = top + V((x, 0, 0)); b = a + V((x * 0.15, -0.02, -L))
        u.limb(mat, bone, a, b, r, r * 0.6, n=7)
        for k in (0.35, 0.75):
            u.cyl(ring, bone, r * 1.15, r * 1.15, 0.035, a.lerp(b, k), n=8)
        u.ball(bead or ring, bone, r * 0.85, b + V((0, 0, -0.02)), seg=7, rings=5)


def dwarf_face(u, bone, hc, r, skin='skin', brow='hair', eye='black', cheek=None):
    """The face under the helm: broad cheeks, a big bulbous nose, heavy bushy brows, deep small eyes, ears."""
    hc = V(hc)
    u.ball(skin, bone, r, hc, scale=(1.08, 1.0, 1.0), seg=12, rings=8)
    u.ball(skin, bone, r * 0.4, hc + V((0, -0.95 * r, -0.12 * r)), scale=(0.95, 0.9, 1.08), seg=8, rings=6)   # nose
    for sx in (-1, 1):
        u.ball(cheek or skin, bone, r * 0.3, hc + V((0.5 * r * sx, -0.72 * r, -0.2 * r)), seg=7, rings=5)
        u.ball(eye, bone, r * 0.12, hc + V((0.36 * r * sx, -0.86 * r, 0.14 * r)), seg=6, rings=4)
        u.box(brow, bone, (0.56 * r, 0.3 * r, 0.22 * r), hc + V((0.38 * r * sx, -0.86 * r, 0.34 * r)), rot=(0, -0.3 * sx, -0.15 * sx), bevel=0.05 * r, seg=1)
        u.ball(skin, bone, r * 0.24, hc + V((1.02 * r * sx, 0.0, 0.0)), scale=(0.5, 0.9, 1.15), seg=6, rings=4)


def great_beard(u, head_bone, beard_bone, hc, r, mat='hair', matD=None, ring='gold', braids=2, length=1.0, width=1.0, fwd=0.0,
                lean=0.42, fork=True):
    """A huge dwarf beard: a full jaw mass and moustache wings on the head, then a thick shield-shaped wedge on the
    beard bone that leans out over the barrel chest and falls to the belly, a layered front lock, strands, and braids
    with metal rings at the tip. hc, r: head centre and radius; fwd pushes it out over the chest."""
    hc = V(hc); matD = matD or mat; L = length * r; W = width * r
    u.ball(mat, head_bone, r * 0.95, hc + V((0, -0.42 * r, -0.5 * r)), scale=(1.12, 0.75, 0.78), seg=10, rings=6)   # jaw mass
    for sx in (-1, 1):
        u.limb(mat, head_bone, hc + V((0.06 * r * sx, -0.98 * r, -0.38 * r)), hc + V((0.75 * r * sx, -0.88 * r, -0.6 * r)), 0.22 * r, 0.1 * r, n=6)
        u.ball(mat, head_bone, 0.12 * r, hc + V((0.78 * r * sx, -0.86 * r, -0.64 * r)), seg=6, rings=4)
    top = hc + V((0, -0.62 * r - fwd, -0.42 * r))
    out = [(-1.0, 0.1), (1.0, 0.1), (1.18, -0.45), (0.95, -1.2), (0.55, -1.75), (0.0, -2.05), (-0.55, -1.75), (-0.95, -1.2), (-1.18, -0.45)]
    u.poly(mat, beard_bone, [(x * W, 0, z * L) for x, z in out], loc=top, rot=(-lean, 0, 0), solid=0.55 * r, bevel=0.14 * r, smooth=True)
    lock = [(-0.62, 0.0), (0.62, 0.0), (0.7, -0.6), (0.4, -1.3), (0.0, -1.62), (-0.4, -1.3), (-0.7, -0.6)]
    import math as _m
    off = V((0, -0.3 * r * _m.cos(lean), -0.3 * r * _m.sin(lean)))
    u.poly(matD, beard_bone, [(x * W, 0, z * L) for x, z in lock], loc=top + off + V((0, 0, -0.25 * r)), rot=(-lean, 0, 0), solid=0.3 * r, bevel=0.1 * r, smooth=True)
    # strands down the front of the lock
    d = V((0, -_m.sin(lean), -_m.cos(lean)))
    for i in range(3):
        x = (i - 1) * 0.42 * W
        a = top + off * 1.75 + V((x, 0, -0.35 * r)); b_ = a + d * (1.25 - 0.25 * abs(i - 1)) * L
        u.limb(mat, beard_bone, a, b_, 0.13 * r, 0.06 * r, n=5)
    tip = top + d * 2.0 * L + off * 0.5
    if braids:
        beard_braids(u, beard_bone, tip + V((0, 0, 0.18 * r)), n=braids, spread=0.7 * W, L=0.95 * r, r=0.2 * r, mat=mat, ring=ring)


def helm(u, bone, hc, r, metal='steel', metalD='steelD', trim='gold', rune='glow', horns='horn', crest=None, wings=None,
         nasal=True, cheek=True, studs=7, horn_scale=1.0):
    """A heavy dwarf helm: a riveted dome with a ridge, a thick rim band, a nasal and cheek guards, a glowing brow rune,
    and great horns (or a crest, or iron wings)."""
    hc = V(hc)
    u.lathe(metal, bone, [(0.0, 1.0 * r), (0.5 * r, 0.92 * r), (0.9 * r, 0.62 * r), (1.12 * r, 0.22 * r), (1.16 * r, 0.0)], hc + V((0, 0.03 * r, 0.1 * r)), n=12)
    u.cyl(metalD, bone, 1.2 * r, 1.2 * r, 0.26 * r, hc + V((0, 0.03 * r, 0.14 * r)), n=12)
    u.cyl(trim, bone, 1.23 * r, 1.23 * r, 0.07 * r, hc + V((0, 0.03 * r, 0.24 * r)), n=12)
    u.box(metalD, bone, (0.14 * r, 2.1 * r, 0.16 * r), hc + V((0, 0.05 * r, 0.95 * r)), rot=(0, 0, 0), bevel=0.05 * r, seg=1)  # ridge
    for i in range(studs):
        a = math.pi * (0.12 + 0.76 * i / max(1, studs - 1))
        u.ball(trim, bone, 0.07 * r, hc + V((1.23 * r * math.cos(a + math.pi), 0.03 * r - 1.23 * r * math.sin(a), 0.14 * r)), seg=5, rings=3)
    if nasal:
        u.box(metalD, bone, (0.24 * r, 0.14 * r, 0.7 * r), hc + V((0, -1.12 * r, -0.02 * r)), taper=(0.55, 1.0), bevel=0.04 * r, seg=1)
    if cheek:
        for sx in (-1, 1):
            u.box(metalD, bone, (0.2 * r, 0.5 * r, 0.62 * r), hc + V((1.02 * r * sx, -0.5 * r, -0.12 * r)), rot=(0.15, 0, 0.35 * sx), taper=(1.0, 0.7), bevel=0.05 * r, seg=1)
    if rune:
        u.box(rune, bone, (0.3 * r, 0.1 * r, 0.24 * r), hc + V((0, -1.18 * r, 0.24 * r)), rot=(0, 0.785, 0), bevel=0.02 * r, seg=1)
    if horns:
        hs = horn_scale
        for sx in (-1, 1):
            u.cyl(trim, bone, 0.3 * r, 0.3 * r, 0.16 * r, hc + V((1.12 * r * sx, 0.0, 0.42 * r)), rot=(0, math.pi / 2, 0), n=10)
            horn(u, horns, bone, hc + V((1.18 * r * sx, 0.0, 0.42 * r)), (0.95 * r * sx * hs, -0.15 * r * hs, 0.3 * r * hs),
                 (0.2 * r * sx * hs, -0.35 * r * hs, 1.0 * r * hs), 0.28 * r, n=6, k=4)
    if crest:
        flat(u, crest, bone, hc + V((0, 0.85 * r, 1.0 * r)), (0, -1, 0.3), (0, 0, 1),
             [(0, 0), (0.25 * r, 0.55 * r), (1.1 * r, 0.8 * r), (1.7 * r, 0.4 * r), (1.7 * r, 0.0)], thick=0.05, bevel=0.01)
    if wings:
        for sx in (-1, 1):
            for k in range(3):
                flat(u, wings, bone, hc + V((1.1 * r * sx, 0.1 * r, 0.5 * r)), (sx * 0.7, 0.5, 0.6 - 0.35 * k), (0, -1, 0.2),
                     [(0, 0), (0.6 * r, 0.22 * r), (1.3 * r, 0.12 * r), (1.5 * r, 0.0), (0.4 * r, -0.12 * r)], thick=0.03)


# ---------- motion ----------
def stomp(t, amp=0.46, roll=0.15, knee=1.1, lean=0.08):
    """The dwarf walk at phase t (one stride per 2 pi): short heavy steps, the body rolling side to side over each
    planted foot, a jolt as each foot lands, the shoulders counter-turning the hips. Returns (pose, land)."""
    s, c = math.sin(t), math.cos(t)
    legR, legL = -amp * s, amp * s
    kneeR = max(0, knee * math.sin(t + 1.4)) + 0.12; kneeL = max(0, knee * math.sin(t + 1.4 + math.pi)) + 0.12
    land = max(0, -math.cos(2 * t)) ** 4
    P = {
        'hips': {'l': (0.03 * s, 0, -0.055 * abs(c) + 0.02 - 0.018 * land), 'r': (lean, 0.06 * s, roll * s)},
        'spine': R(0.04, -0.12 * c, -0.12 * s), 'chest': R(0.03 * abs(c) + 0.04 * land, 0.05 * c, -0.07 * s),
        'head': R(-0.08 + 0.06 * land, 0.07 * c, 0.1 * s),
        'thigh_R': R(legR, 0.05, -roll * s * 0.6), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
        'thigh_L': R(legL, -0.05, -roll * s * 0.6), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
    }
    return P, land


def pads(P, k=0.5):
    """Pauldron bones (pad_R, pad_L, children of the chest) follow the upper arms part of the way, so the big shoulder
    guards ride up with a raised arm without flying off the shoulder."""
    P = merge(P)
    for sd in ('_R', '_L'):
        a = P.get('arm' + sd, {}).get('r', (0, 0, 0))
        P['pad' + sd] = dict(P.get('pad' + sd, {}), r=(a[0] * k, a[1] * k * 0.8, a[2] * k))
    return P


def lighten(u):
    """Boxes default to one bevel segment (explicit seg= still wins): the bake paints the rounding, and the triangles
    go where the silhouette needs them."""
    _box = u.box
    def box(*a, seg=1, **k):
        if k.get('bevel', 0.03) <= 0.008: k['bevel'] = 0.0
        return _box(*a, seg=seg, **k)
    u.box = box
