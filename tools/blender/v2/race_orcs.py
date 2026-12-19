# Warband orc parts and animation helpers, shared by the orc units (grunt, ironhide, headhunter, flung_goblin, and the
# beasts and siege engines that may import it). Everything adds parts to a kit.Unit; paints are passed by name and must
# be in the unit's PAINT (start from PAL: PAINT = dict(PAL, **extra)).
#
# Orc language (ART.md): dark olive skin, crude dark iron with big rivets and spikes, bone and tooth trophies, red-brown
# war paint stripes, fur trims, wrapped leather, massive hunched shoulders, jutting jaws and tusks, a heavy swagger.
#
# Stable API (other builders import these; keep the signatures):
#   PAL                                  the orc palette
#   rivet, skull, tusk_necklace, band, wraps, jagged, drape, spiked_pauldron, bracer, fist, orc_head_v2, boot
#   apply_pose, grip_at, reach, leg_ik, legs, secondary, hang, lerp_pose
import math, random
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
from kit import R, Lo, Sc, merge

V = Vector

PAL = {
    'skin':     ('#5f7a3a', 'skin'),
    'skinD':    ('#3f5226', 'skin'),
    'paint':    ('#8c3020', 'fabric'),     # red-brown war paint
    'iron':     ('#50545c', 'metal'),      # crude dark iron
    'ironD':    ('#34363d', 'metal'),
    'edge':     ('#aab2bb', 'metal'),      # honed edges, spike tips
    'brass':    ('#a2732c', 'gold'),       # big crude rivets, rings
    'bone':     ('#d4c6a2', 'bone'),
    'boneD':    ('#a8977a', 'bone'),
    'tusk':     ('#ebdfc0', 'bone'),
    'leather':  ('#6a4329', 'leather'),
    'leatherD': ('#432819', 'leather'),
    'fur':      ('#6e5a44', 'fur'),
    'furD':     ('#463a2d', 'fur'),
    'hair':     ('#2a2320', 'fur'),
    'rope':     ('#a88a5a', 'fabric'),
    'wood':     ('#5e3f28', 'wood'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'black':    ('#1b181d', 'fabric'),
    'glow':     ('#ffe6a8', 'glow'),
}


# ---------------------------------------------------------------- parts
def rivet(u, bone, loc, r=0.028, mat='brass'):
    """A big crude domed rivet."""
    return u.ball(mat, bone, r, loc, seg=5, rings=3)


def band(u, mat, bone, a, b, r, h=0.04, n=10):
    """A ring band (wrap, bracelet, war paint stripe) around the line a->b at a, radius r."""
    a, b = V(a), V(b); d = (b - a).normalized()
    return u.limb(mat, bone, a - d * h / 2, a + d * h / 2, r, r, n=n)


def wraps(u, mat, bone, a, b, r, k=3, h=0.035, n=10, tilt=0.18):
    """k leather wrap bands along a->b, each a little tilted, like strips wound round a limb."""
    a, b = V(a), V(b); d = (b - a)
    side = d.orthogonal().normalized()
    for i in range(k):
        p = a + d * ((i + 0.5) / k)
        q = p + d.normalized() * h + side * (tilt * h * (1 if i % 2 else -1))
        u.limb(mat, bone, p, q, r, r, n=n)


def skull(u, bone, c, r, mat='bone', ink='black', facing=V((0, -1, 0)), jaw=True):
    """A skull trophy facing `facing`: a cranium, cheeks, dark sockets and nose hole, a toothy jaw."""
    c = V(c); F = V(facing).normalized(); Up = V((0, 0, 1)); S = F.cross(Up).normalized(); Up = S.cross(F)
    rot = Matrix((S, -F, Up)).transposed().to_euler()
    u.ball(mat, bone, r, c, scale=(0.92, 0.98, 0.95), seg=7, rings=5)
    u.box(mat, bone, (r * 1.15, r * 0.9, r * 0.6), c + F * r * 0.35 - Up * r * 0.62, rot=tuple(rot), bevel=r * 0.22, seg=1)
    for sx in (-1, 1):
        u.box(ink, bone, (r * 0.4, r * 0.3, r * 0.4), c + F * r * 0.82 + S * r * 0.36 * sx - Up * r * 0.08, rot=tuple(rot), bevel=0.0, seg=1)
    u.box(ink, bone, (r * 0.2, r * 0.3, r * 0.22), c + F * r * 0.88 - Up * r * 0.45, rot=tuple(rot), bevel=0.0, seg=1)
    if jaw:
        u.box(ink, bone, (r * 0.8, r * 0.25, r * 0.07), c + F * r * 0.78 - Up * r * 0.78, rot=tuple(rot), bevel=0.0, seg=1)


def tusk_necklace(u, bone, c, rx, ry, n=7, mat='tusk', cord='rope', size=1.0, tilt=0.55):
    """A cord of big teeth round the neck: a ring (radii rx, ry) at c, tilted forward, teeth hanging from the front."""
    c = V(c)
    # a polyline ring (elliptical) of cord
    pts = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        p = V((math.sin(a) * rx, -math.cos(a) * ry, 0))
        p = Matrix.Rotation(tilt, 3, 'X') @ p
        pts.append(c + p)
    for i in range(10): u.limb(cord, bone, pts[i], pts[(i + 1) % 10], 0.014, n=4)
    for i in range(n):
        a = (i - (n - 1) / 2) * 0.34
        p = Matrix.Rotation(tilt, 3, 'X') @ V((math.sin(a) * rx, -math.cos(a) * ry, 0)) + c
        ln = (0.085 - 0.012 * abs(i - (n - 1) / 2)) * size
        u.spike(mat, bone, p + V((0, 0.0, 0.01)), p + V((0, -0.02 * size, -ln)), 0.022 * size, n=5)


def jagged(w, L, teeth=3, depth=0.22, seed=3):
    """A ragged cloth outline in (x, z): top edge at z=0 from -w/2 to w/2, hanging down to -L in torn points."""
    rnd = random.Random(seed)
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    k = teeth * 2
    for i in range(k + 1):
        x = w / 2 - w * i / k
        deep = (i % 2 == 0)
        z = -L * (1.0 if deep else (1 - depth)) * (0.92 + 0.08 * rnd.random())
        pts.append((x * (1.0 + 0.04 * (1 if deep else 0)), z))
    return pts


def drape(u, mat, bone, top, w, L, rot=(0, 0, 0), thick=0.03, teeth=3, depth=0.22, seed=3, bevel=0.006, flare=1.15):
    """A hanging team cloth: top-centre at `top`, width w, length L, facing -Y (turned by rot), widening a little."""
    out = [(x * (1 + (flare - 1) * (-z / L)), z) for x, z in jagged(w, L, teeth, depth, seed)]
    return u.plate(mat, bone, out, top, rot=rot, thick=thick, bevel=bevel)


def spiked_pauldron(u, bone, sh, sx, s=1.0, plates=3, spikes=((0.0, 0.0, 0.42), (0.18, -0.16, 0.3), (0.18, 0.16, 0.3)),
                    mat='iron', matD='ironD', trim='brass', edge='edge', top=None, rivets=6, tilt=0.0):
    """A huge layered orc pauldron on shoulder joint `sh`, side sx (+1 left, -1 right): a domed cap (paint `top`, e.g.
    team), two or three overlapping lames stepping down the arm, a brass trim band, big rivets and spikes
    (dx outward, dy forward/back, length)."""
    sh = V(sh); top = top or mat
    cap = sh + V((0.05 * sx * s, 0, 0.06 * s))
    u.ball(top, bone, 0.3 * s, cap, scale=(1.12, 1.05, 0.72), rot=(0, 0.18 * sx + tilt * sx, 0), seg=12, rings=7)
    u.torus(trim, bone, 0.3 * s, 0.03 * s, cap + V((0.02 * sx * s, 0, -0.03 * s)), rot=(0, 0.3 * sx, 0), seg=14, rseg=4)
    for i in range(plates - 1):
        k = i + 1   # lames shed down and out over the upper arm, each a little smaller and steeper
        c = sh + V(((0.08 + 0.05 * k) * sx * s, 0, (-0.07 - 0.11 * k) * s))
        u.ball(matD if k % 2 else mat, bone, (0.28 - 0.03 * k) * s, c, scale=(1.0, 1.02, 0.36), rot=(0, (0.5 + 0.2 * k) * sx, 0), seg=12, rings=5)
    # a ridge over the crown
    u.box(matD, bone, (0.08 * s, 0.56 * s, 0.07 * s), cap + V((0.02 * sx * s, 0, 0.2 * s)), rot=(0, 0.28 * sx, 0), bevel=0.02 * s, seg=1)
    for k in range(rivets):
        a = math.pi * (0.15 + 0.7 * k / max(1, rivets - 1))
        p = cap + V((0.02 * sx * s, 0, -0.02 * s)) + Matrix.Rotation(0.35 * sx, 3, 'Y') @ V((math.cos(a) * 0.0, -math.cos(a) * 0.31 * s, 0)) \
            + V((math.sin(a) * 0.3 * s * sx * 0.95, 0, -0.03 * s))
        rivet(u, bone, p, 0.03 * s)
    for dx, dy, ln in spikes:
        b = cap + V(((0.04 + dx) * sx * s, dy * s, 0.17 * s - abs(dx) * 0.25 * s))
        tipd = V((dx * 0.9 * sx + 0.12 * sx, dy * 0.7, 1.0)).normalized()
        u.spike(edge, bone, b, b + tipd * ln * s, 0.075 * s, n=6)
        u.cyl(matD, bone, 0.085 * s, 0.085 * s, 0.05 * s, b, rot=tuple(V((0, 0, 1)).rotation_difference(tipd).to_euler()), n=6)


def bracer(u, bone, a, b, r, mat='iron', matD='ironD', edge='edge', spikes=2, side=1, trim='brass'):
    """A crude iron bracer on the forearm from a toward b, banded, with spikes on the outside."""
    a, b = V(a), V(b); d = b - a
    u.limb(mat, bone, a + d * 0.3, a + d * 0.85, r * 1.12, r * 1.04, n=10)
    u.limb(matD, bone, a + d * 0.26, a + d * 0.34, r * 1.18, r * 1.18, n=10)
    u.limb(matD, bone, a + d * 0.8, a + d * 0.9, r * 1.12, r * 1.12, n=10)
    out = V((side, 0, 0))
    for k in range(spikes):
        p = a + d * (0.45 + 0.25 * k) + out * r * 1.05
        u.spike(edge, bone, p, p + (out * 0.9 + V((0, 0.35, 0.15))).normalized() * r * 1.4, r * 0.38, n=5)
    if trim:
        p = a + d * 0.6 - V((0, 1, 0)) * r * 1.1
        rivet(u, bone, p, r * 0.22, trim)


def fist(u, bone, w, s=1.0, sx=1, mat='skin', matD='skinD', down=V((0, 0, -1)), fwd=V((0, -1, 0))):
    """A big balled fist at wrist w: a chunky palm, a row of knuckles, a thumb across."""
    w = V(w); D = V(down).normalized(); F = V(fwd).normalized(); S = D.cross(F)
    c = w + D * 0.085 * s + F * 0.015 * s
    u.ball(mat, bone, 0.11 * s, c, scale=(0.95, 1.0, 1.08), seg=9, rings=6)
    for i in range(4):
        k = c + F * 0.075 * s + D * 0.035 * s + S * (i - 1.5) * 0.045 * s
        u.ball(matD, bone, 0.033 * s, k, seg=5, rings=3)
    u.limb(mat, bone, c + S * -0.075 * sx * s + F * 0.02 * s - D * 0.02 * s, c + S * -0.05 * sx * s + F * 0.09 * s + D * 0.02 * s, 0.035 * s, 0.03 * s, n=6)


def boot(u, sh_bone, ft_bone, ank, x, s=1.0, mat='leatherD', toe='ironD', fur='fur', wrap='leather', claws='tusk'):
    """A big orc foot: a wrapped boot with a fur cuff, an iron toe cap and toe claws. ank is the ankle joint."""
    ank = V(ank)
    u.box(mat, ft_bone, (0.3 * s, 0.48 * s, 0.2 * s), V((x, ank.y - 0.09 * s, 0.1 * s)), taper=(0.92, 0.82), bevel=0.07 * s, seg=1)
    u.box(toe, ft_bone, (0.27 * s, 0.14 * s, 0.13 * s), V((x, ank.y - 0.28 * s, 0.075 * s)), rot=(0.25, 0, 0), taper=(0.9, 0.8), bevel=0.04 * s, seg=1)
    u.box('leatherD' if 'leatherD' in u.PAINT else mat, ft_bone, (0.31 * s, 0.5 * s, 0.035 * s), V((x, ank.y - 0.09 * s, 0.018)), bevel=0.0, seg=1)
    for dx in (-0.08, 0.0, 0.08):
        b = V((x + dx * s, ank.y - 0.34 * s, 0.06 * s))
        u.spike(claws, ft_bone, b, b + V((dx * 0.2 * s, -0.09 * s, -0.035 * s)), 0.03 * s, n=5)
    for k in range(2):
        u.limb(wrap, ft_bone, V((x - 0.15 * s, ank.y - 0.05 * s - 0.1 * k * s, 0.14 * s)), V((x + 0.15 * s, ank.y - 0.09 * s - 0.1 * k * s, 0.16 * s)), 0.022 * s, n=5)
    u.cyl(fur, sh_bone, 0.17 * s, 0.185 * s, 0.13 * s, V((x, ank.y + 0.0, ank.z + 0.12 * s)), n=10)
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        p = V((x + 0.16 * s * math.cos(a), ank.y + 0.16 * s * math.sin(a), ank.z + 0.1 * s))
        u.spike(fur, sh_bone, p, p + V((0.06 * s * math.cos(a), 0.06 * s * math.sin(a), -0.08 * s)), 0.045 * s, n=4)


def orc_head_v2(u, bone, hc, r, jaw=None, skin='skin', skinD='skinD', tusk='tusk', eye='glow', ink='black',
                hair='hair', ring='brass', paint='paint', style='crest', hair_bone=None, scars=True, brow=1.0, tusk_len=1.0):
    """A Warband orc head facing -Y: a big underslung jaw (on bone `jaw` if given, so it can open) with huge upturned
    tusks, a heavy overhanging brow, deep-set glowing eyes, a flat broad nose, swept torn ears with brass rings,
    red-brown war paint, and hair: style 'crest' (a tall swept mohawk crest), 'topknot' (a shaved head with a
    topknot tail on hair_bone), 'both' or None."""
    hc = V(hc); jb = jaw or bone
    W = lambda x, y, z: hc + V((x, y, z)) * r
    # cranium, cheeks, a thick neck root
    u.ball(skin, bone, r, W(0, 0.08, 0.18), scale=(1.0, 1.02, 0.92), seg=12, rings=8)
    u.box(skin, bone, (1.62 * r, 1.0 * r, 0.62 * r), W(0, -0.35, -0.12), taper=(1.0, 0.92), bevel=0.26 * r, seg=2)  # cheekbones
    # the brow: a thick overhanging shelf, scowling down in the middle
    for sx in (-1, 1):
        u.box(skinD, bone, (0.85 * r * brow, 0.42 * r, 0.3 * r), W(0.36 * sx, -0.8, 0.32), rot=(0.35, -0.3 * sx, 0.12 * sx), bevel=0.12 * r, seg=1)
    u.ball(skinD, bone, 0.3 * r, W(0, -0.9, 0.2), scale=(1.1, 0.8, 0.8), seg=6, rings=4)
    # nose: flat and broad with flared nostrils
    u.ball(skin, bone, 0.27 * r, W(0, -1.02, -0.05), scale=(1.3, 0.85, 0.85), seg=8, rings=5)
    for sx in (-1, 1): u.ball(ink, bone, 0.07 * r, W(0.12 * sx, -1.12, -0.13), seg=4, rings=3)
    # eyes: dark sockets under the brow with glowing pupils
    for sx in (-1, 1):
        u.ball(ink, bone, 0.17 * r, W(0.34 * sx, -0.86, 0.1), scale=(1.25, 0.6, 0.8), seg=6, rings=4)
        u.ball(eye, bone, 0.1 * r, W(0.34 * sx, -0.94, 0.1), scale=(1.3, 0.7, 0.8), seg=5, rings=3)
    # the jaw: a heavy underslung slab, lower teeth, the huge tusks rising past the cheeks
    u.box(skin, jb, (1.5 * r, 1.05 * r, 0.62 * r), W(0, -0.5, -0.62), taper=(1.12, 1.05), bevel=0.24 * r, seg=2)
    u.box(skinD, jb, (1.1 * r, 0.5 * r, 0.32 * r), W(0, -0.72, -0.92), taper=(1.1, 1.0), bevel=0.14 * r, seg=1)  # chin
    u.box(ink, jb, (1.05 * r, 0.12 * r, 0.12 * r), W(0, -1.0, -0.36), bevel=0.04 * r, seg=1)                       # the mouth line
    for k in range(4):
        x = (k - 1.5) * 0.17
        u.spike(tusk, jb, W(x, -1.0, -0.42), W(x * 1.05, -1.02, -0.26), 0.05 * r, n=3)
    for sx in (-1, 1):
        b = W(0.44 * sx, -0.95, -0.5)
        t = W(0.62 * sx, -1.15, 0.12 + 0.25 * (tusk_len - 1))
        u.spike(tusk, jb, b, b.lerp(t, 1.0) + (t - b) * (tusk_len - 1) * 0.3, 0.17 * r, n=7)
        u.ball(tusk, jb, 0.15 * r, b, seg=6, rings=4)
    # the upper lip over the tusks
    u.box(skin, bone, (1.2 * r, 0.5 * r, 0.24 * r), W(0, -0.82, -0.27), taper=(1.0, 0.9), bevel=0.1 * r, seg=1)
    # ears: long, swept back, torn notch, brass rings
    for sx in (-1, 1):
        root = W(0.9 * sx, 0.05, 0.12)
        d = V((0.85 * sx, 0.5, 0.22)).normalized()
        out = [(0, -0.28 * r), (0.15 * r, 0.32 * r), (0.6 * r, 0.24 * r), (0.95 * r, 0.12 * r), (1.25 * r, 0.04 * r),
               (0.8 * r, -0.05 * r), (0.62 * r, -0.17 * r), (0.5 * r, -0.07 * r), (0.25 * r, -0.26 * r)]
        X = d; Y = V((0, 0, 1)); Y = (Y - X * X.dot(Y)).normalized()
        pts = [tuple(root + X * a + Y * b) for a, b in out]
        u.poly(skin, bone, pts, [list(range(len(pts)))], solid=0.035 * r / 0.18, bevel=0.0, smooth=True)
        u.limb(skin, bone, root - d * 0.05 * r, root + d * 0.55 * r, 0.2 * r, 0.08 * r, n=6)
        if ring:
            p = root + d * 0.5 * r - Y * 0.12 * r
            u.torus(ring, bone, 0.13 * r, 0.035 * r, p, rot=tuple(V((0, 0, 1)).rotation_difference(d).to_euler()), seg=8, rseg=3)
    # war paint: three red-brown stripes down over the eyes and across the jaw
    if paint:
        for sx in (-1, 1):
            u.box(paint, bone, (0.09 * r, 0.06 * r, 0.62 * r), W(0.42 * sx, -0.88, -0.05), rot=(0.3, 0.12 * sx, 0.1 * sx), bevel=0.02 * r, seg=1)
        u.box(paint, jb, (0.9 * r, 0.06 * r, 0.09 * r), W(0, -1.07, -0.62), bevel=0.02 * r, seg=1)
    if scars:
        u.box(skinD, bone, (0.06 * r, 0.05 * r, 0.42 * r), W(-0.55, -0.68, 0.02), rot=(0.2, 0.4, 0.5), bevel=0.015 * r, seg=1)
    # hair
    if style in ('crest', 'both'):
        for i in range(7):
            p = W(0, -0.55 + i * 0.3, 0.98 - 0.07 * abs(i - 2.5))
            ln = (0.62 - 0.05 * abs(i - 2)) * r
            u.spike(hair, bone, p + V((0, 0, -0.18 * r)), p + V((0, (0.3 + 0.09 * i) * r, ln)), 0.24 * r, n=5)
    if style in ('topknot', 'both'):
        k = W(0, 0.45, 0.95)
        u.ball(hair, bone, 0.26 * r, k, seg=8, rings=5)
        u.cyl(ring, bone, 0.2 * r, 0.2 * r, 0.22 * r, k + V((0, 0.1 * r, 0.12 * r)), rot=(-0.6, 0, 0), n=8)
        hb = hair_bone or bone
        from races import curve, bez
        curve(u, hair, hb, bez(k + V((0, 0.12 * r, 0.2 * r)), k + V((0, 1.1 * r, 0.3 * r)), k + V((0, 1.0 * r, -1.6 * r)), 4), 0.2 * r, 0.06 * r, n=6)
        u.cyl(ring, hb, 0.16 * r, 0.16 * r, 0.14 * r, k + V((0, 0.95 * r, -0.4 * r)), n=8)


# ---------------------------------------------------------------- posing
def apply_pose(u, P):
    """Set a pose on the rig (no keys; aims ignored), for measuring."""
    for pb in u.ao.pose.bones:
        d = P.get(pb.name, {})
        pb.rotation_euler = d.get('r', (0, 0, 0)); pb.location = d.get('l', (0, 0, 0)); pb.scale = d.get('s', (1, 1, 1))
    bpy.context.view_layer.update()


def grip_at(u, hand, grip):
    return u.ao.pose.bones[hand].matrix @ V(grip)


def reach(u, P, sd, target, grip, fore_max=0.0, wz=0.02, wy=0.01):
    """Turn arm + forearm on side sd ('_R'/'_L') so the hand's grip point lands on target (unit frame); a numeric
    solve over arm (x, y, z) and the forearm's bend. Returns the new pose."""
    arm, fore = u.ao.pose.bones['arm' + sd], u.ao.pose.bones['fore' + sd]
    P = merge(P)
    x = list(P.get('arm' + sd, {}).get('r', (0, 0, 0))) + [P.get('fore' + sd, {}).get('r', (0, 0, 0))[0]]
    apply_pose(u, P)
    hand = 'hand' + sd

    def err(v):
        arm.rotation_euler = v[0:3]; fore.rotation_euler = (min(fore_max, v[3]), 0, 0)
        bpy.context.view_layer.update()
        e = (grip_at(u, hand, grip) - V(target)).length
        return e + wz * abs(v[2]) + wy * abs(v[1])
    best = err(x); step = 0.4
    while step > 0.004:
        moved = False
        for i in range(4):
            for dv in (step, -step):
                y = list(x); y[i] += dv
                e = err(y)
                if e < best: best, x, moved = e, y, True
        if not moved: step *= 0.5
    P['arm' + sd] = dict(P.get('arm' + sd, {}), r=tuple(x[0:3]))
    P['fore' + sd] = dict(P.get('fore' + sd, {}), r=(min(fore_max, x[3]), 0, 0))
    return P


def leg_ik(u, sd, hip_off, foot, pitch=0.0, hx=0.0):
    """Two-bone IK in the side plane: hip_off (dy, dz) is how far the hips moved; foot (y, z) where the ankle goes.
    hx: sideways hip shift (the thigh leans to keep the foot put)."""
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
    """Both legs by IK. hip (dy, dz): the hips' offset; fr, fl: (dy, dz, pitch) of each ankle from its rest place.
    Note the hips' own rotation is not compensated: keep the hips' rx small when using this."""
    out = {}
    for sd, f in (('_R', fr), ('_L', fl)):
        C = u.H['foot' + sd]
        out.update(leg_ik(u, sd, hip, (C.y + f[0], C.z + f[1]), f[2], hx))
    return out


def walk_foot(ph, S, duty=0.6, lift=0.16, roll=0.3):
    """A planted-then-swung foot path for an in-place walk: (dy, dz, pitch) at phase ph (0..1). The planted foot slides
    back from -S to +S (the unit moves forward), then lifts and swings forward."""
    ph %= 1.0
    if ph < duty:
        s = ph / duty
        y, z, p = -S + 2 * S * s, 0.0, (0.0 if s < 0.8 else roll * (s - 0.8) / 0.2)
    else:
        s = (ph - duty) / (1 - duty)
        e = s * s * (3 - 2 * s)
        y, z, p = S - 2 * S * e, lift * math.sin(math.pi * s) + 0.03 * (1 - s), roll * (1 - s) ** 2 - 0.3 * math.sin(math.pi * s) * s
    return (y, z + 0.3 * math.sin(max(0.0, p)) * 0.4, p)


def secondary(u, n, chain, loop=False, cycles=3):
    """Follow-through for cloth, hair, tails and chains: after an action's body keys are in, simulate each bone in
    `chain` as a damped spring that trails its parent, and key its rotation on every frame. The keyed rotation of the
    bone (from the body keys) is kept as the rest it springs toward, so a flap can still be posed.
    chain: [dict(bone=, dir=(x, y, z) its rest hang direction, L= length, k= stiffness 0..1, damp= 0..1,
    grav= 0..1 pull toward straight down, floor= min z)], parents before children.
    loop: the action loops; the spring runs `cycles` times round and the last one is keyed (seamless)."""
    ao = u.ao; pbs = ao.pose.bones; scn = u.scn
    names = [c['bone'] for c in chain]
    keyed = {nm: [] for nm in names}
    for f in range(n + 1):
        scn.frame_set(f)
        for nm in names: keyed[nm].append(pbs[nm].rotation_euler.copy())
    state, last = {}, {}
    out = {nm: [None] * (n + 1) for nm in names}
    seq = []
    if loop:
        for c in range(cycles - 1): seq += [(f, False) for f in range(n)]
        seq += [(f, True) for f in range(n + 1)]
    else:
        seq = [(f, True) for f in range(n + 1)]
    for f, final in seq:
        scn.frame_set(f)
        for c in chain:
            nm = c['bone']; pb = pbs[nm]; par = pb.parent
            bpy.context.view_layer.update()
            Mp = par.matrix
            head = Mp @ (u.H[nm] - u.H[par.name])
            Rp = Mp.to_3x3().normalized()
            D = V(c['dir']).normalized(); L = c.get('L', 0.4)
            g = c.get('grav', 0.4); k = c.get('k', 0.3); damp = c.get('damp', 0.3)
            rigid = Rp @ keyed[nm][f].to_matrix() @ D
            want = (rigid * (1 - g) + V((0, 0, -1)) * g)
            want = want.normalized() if want.length > 1e-6 else rigid
            tgt = head + want * L
            st = state.get(nm)
            if st is None: st = [tgt.copy(), V((0, 0, 0)), head.copy()]
            p, v, h0 = st
            p = p + (head - h0) * c.get('carry', 0.6)    # part of the parent's travel carries straight over
            v = v * (1 - damp) + (tgt - p) * k
            p = p + v
            d = p - head
            if d.length < 1e-6: d = want
            p = head + d.normalized() * L
            fl = c.get('floor', 0.03)
            if p.z < fl: p.z = fl
            state[nm] = [p, v, head.copy()]
            dl = Rp.inverted() @ (p - head).normalized()
            q = D.rotation_difference(dl)
            e = q.to_euler('XYZ', last.get(nm)) if nm in last else q.to_euler('XYZ')
            last[nm] = e
            pb.rotation_euler = e
            if final: out[nm][f] = e.copy()
    for nm in names:
        pb = pbs[nm]
        if loop: out[nm][n] = out[nm][0]
        for f in range(n + 1):
            pb.rotation_euler = out[nm][f]
            pb.keyframe_insert('rotation_euler', frame=f)


def hang(bone, dirv, L, k=0.3, damp=0.3, grav=0.4, carry=0.6, floor=0.03):
    """A chain entry for secondary()."""
    return dict(bone=bone, dir=dirv, L=L, k=k, damp=damp, grav=grav, carry=carry, floor=floor)


def lerp_pose(a, b, t):
    """Blend two poses (rotations and locations; scales and aims taken from the nearer one)."""
    out = {}
    for k in set(a) | set(b):
        if k == 'aims':
            A, B = a.get('aims', {}), b.get('aims', {})
            out['aims'] = {kk: tuple(x + (y - x) * t for x, y in zip(A.get(kk, B.get(kk)), B.get(kk, A.get(kk)))) for kk in set(A) | set(B)}
            continue
        da, db = a.get(k, {}), b.get(k, {})
        o = {}
        for kk in ('r', 'l'):
            x, y = da.get(kk, (0, 0, 0)), db.get(kk, (0, 0, 0))
            o[kk] = tuple(p + (q - p) * t for p, q in zip(x, y))
        s = (da if t < 0.5 else db).get('s')
        if s: o['s'] = s
        out[k] = o
    return out


# ---------------------------------------------------------------- siege crew
def orc_crew(u, p, base, s=1.0, pauldron='team'):
    """A Warband orc crewman on the bones from races.crew_bones(p, 'orc', base) (yaw 0): olive skin and war paint, a
    tusked crested head, a spiked iron pauldron on the left (crown painted `pauldron`), a fur ruff on the right, a bare
    barrel chest with a fang necklace and a strap, a team loincloth front and back, bracers, big fists, clawed boots.
    Paints from PAL must be in the unit's PAINT. s scales the bulk (not the bones)."""
    from races import crew_bones
    J = lambda nm: V(crew_bones(p, 'orc', (0, 0, 0))[p + nm][1]) + V(base)
    hips, chest, head = J('hips'), J('chest'), J('head')
    for sd, sx in (('_R', -1), ('_L', 1)):
        th, sh, ft = J('thigh' + sd), J('shin' + sd), J('ft' + sd)
        u.limb('leather', p + 'thigh' + sd, th + V((0, 0, 0.04)), sh, 0.14 * s, 0.11 * s, n=8)
        band(u, 'paint', p + 'thigh' + sd, th.lerp(sh, 0.6), sh, 0.12 * s, h=0.03, n=8)
        u.ball('iron', p + 'shin' + sd, 0.09 * s, sh + V((0, -0.06, 0.0)), scale=(1.1, 0.7, 1.0), seg=7, rings=5)
        u.limb('skin', p + 'shin' + sd, sh, ft + V((0, 0, 0.06)), 0.1 * s, 0.09 * s, n=8)
        wraps(u, 'leatherD', p + 'shin' + sd, sh + V((0, 0, -0.08)), ft + V((0, 0, 0.14)), 0.1 * s, k=2, h=0.035, n=8)
        boot(u, p + 'shin' + sd, p + 'ft' + sd, ft, ft.x, s=0.78 * s, mat='leatherD', toe='ironD', fur='fur', wrap='leather', claws='tusk')
    u.box('leather', p + 'hips', (0.52 * s, 0.38 * s, 0.22), hips, bevel=0.06, seg=1)
    u.box('leatherD', p + 'hips', (0.58 * s, 0.42 * s, 0.08), hips + V((0, 0, 0.09)), bevel=0.02, seg=1)
    skull(u, p + 'hips', hips + V((0, -0.22 * s, 0.09)), 0.055)
    drape(u, 'team', p + 'hips', hips + V((0, -0.2 * s, 0.04)), 0.34 * s, 0.4, rot=(0.08, 0, 0), thick=0.022, teeth=2, depth=0.2, seed=2)
    drape(u, 'teamD', p + 'hips', hips + V((0, 0.2 * s, 0.04)), 0.36 * s, 0.42, rot=(-0.08, 0, math.pi), thick=0.022, teeth=2, depth=0.2, seed=6)
    u.ball('skin', p + 'chest', 0.19 * s, chest + V((0, -0.06, -0.12)), scale=(1.25, 0.95, 0.9), seg=9, rings=6)     # belly
    u.box('skin', p + 'chest', (0.7 * s, 0.46 * s, 0.42), chest + V((0, 0, 0.1)), taper=(1.2, 1.05), bevel=0.14, seg=1)
    u.ball('skin', p + 'chest', 0.22 * s, chest + V((0, 0.12, 0.24)), scale=(1.4, 0.85, 0.7), seg=9, rings=6)        # back hump
    for sx in (-1, 1):
        u.ball('skin', p + 'chest', 0.13 * s, chest + V((0.13 * sx * s, -0.19 * s, 0.14)), scale=(1.15, 0.6, 0.85), seg=8, rings=5)
    for k in range(3):
        u.box('paint', p + 'chest', (0.03, 0.04, 0.2), chest + V((0.08 + 0.06 * k, -0.25 * s, 0.12)), rot=(0.2, 0.45, 0), bevel=0.0, seg=1)
    u.box('leatherD', p + 'chest', (0.08, 0.5 * s, 0.66), chest + V((0.0, 0, 0.08)), rot=(0, 0.6, 0), bevel=0.02, seg=1)
    tusk_necklace(u, p + 'chest', chest + V((0, -0.06, 0.3)), 0.2 * s, 0.16 * s, n=5, size=0.8, tilt=0.5)
    u.limb('skin', p + 'head', chest + V((0, -0.04, 0.24)), head + V((0, -0.02, 0.06)), 0.12 * s, n=8)
    orc_head_v2(u, p + 'head', head + V((0, -0.06, 0.13)), 0.18 * s, style='crest', tusk_len=1.1)
    for sd, sx in (('_R', -1), ('_L', 1)):
        a, f, h = J('arm' + sd), J('fore' + sd), J('hand' + sd)
        u.ball('skin', p + 'arm' + sd, 0.15 * s, a + V((0.02 * sx, 0, -0.02)), seg=9, rings=6)
        u.limb('skin', p + 'arm' + sd, a, f, 0.125 * s, 0.105 * s, n=8)
        band(u, 'paint', p + 'arm' + sd, a.lerp(f, 0.6), f, 0.12 * s, h=0.03, n=8)
        u.limb('skin', p + 'fore' + sd, f, h + V((0, 0, 0.03)), 0.11 * s, 0.09 * s, n=8)
        bracer(u, p + 'fore' + sd, f, h, 0.09 * s, spikes=1, side=sx)
        fist(u, p + 'hand' + sd, h, s=0.95 * s, sx=sx)
    spiked_pauldron(u, p + 'arm_L', J('arm_L'), 1, s=0.7 * s, plates=2, top=pauldron,
                    spikes=((0.0, 0.0, 0.42), (0.2, 0.15, 0.3)), rivets=4)
    u.ball('fur', p + 'arm_R', 0.17 * s, J('arm_R') + V((-0.02, 0, 0.05)), scale=(1.2, 1.15, 0.6), seg=8, rings=5)
