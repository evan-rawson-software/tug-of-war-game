# Shared parts for the six Warband Elves buildings (living wood, moon-silver, leaf roofs, crescents, vines).
import math, random
from mathutils import Vector

PAINT = {
    'wood': ('#b99a68', 'wood'), 'woodL': ('#d8c08c', 'wood'), 'bark': ('#6e4c34', 'wood'), 'barkD': ('#4a3324', 'wood'),
    'silver': ('#c3cbd9', 'metal'), 'silverD': ('#7d8699', 'metal'), 'gold': ('#d9bd6a', 'gold'),
    'roof': ('#2e6e66', 'feather'), 'roofD': ('#22504c', 'feather'), 'violet': ('#4c3878', 'feather'), 'violetD': ('#33255a', 'fabric'),
    'leaf': ('#4d8a3e', 'feather'), 'leafL': ('#78ad4a', 'feather'), 'moss': ('#5d8a3a', 'fur'),
    'stone': ('#cfc6b0', 'stone'), 'stoneD': ('#8f8878', 'stone'), 'moon': ('#e4e6ee', 'stone'),
    'dark': ('#241c2c', 'fabric'), 'leather': ('#6a4630', 'leather'), 'straw': ('#d2b464', 'fabric'),
    'feath': ('#eef2f8', 'feather'), 'feathB': ('#9bb6d6', 'feather'), 'ice': ('#cfeaff', 'metal'),
    'team': ('#e9e5df', 'cloth'), 'teamD': ('#c9c3bb', 'cloth'), 'glow': ('#ffe6a8', 'glow'), 'glowW': ('#f4f6ff', 'glow'),
}


def strip(u, mat, bone, pts, widths, loc=(0, 0, 0), rot=(0, 0, 0), thick=0.03, bevel=0.0):
    """A ribbon along a centreline of (x, z) points in the XZ plane (facing -Y), then turned by rot."""
    n = len(pts)
    if not isinstance(widths, (list, tuple)): widths = [widths] * n
    verts, faces = [], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, tz) or 1
        nx, nz = -tz / L, tx / L; w = max(widths[i], 0.014) / 2
        verts += [(x + nx * w, 0, z + nz * w), (x - nx * w, 0, z - nz * w)]
    for i in range(n - 1): faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return u.poly(mat, bone, verts, faces, loc=loc, rot=rot, solid=thick, bevel=bevel)


def arc_pts(R, a0, a1, n=14, cx=0.0, cz=0.0):
    return [(cx + R * math.cos(a0 + (a1 - a0) * i / (n - 1)), cz + R * math.sin(a0 + (a1 - a0) * i / (n - 1))) for i in range(n)]


def crescent(u, mat, bone, R, loc, rot=(0, 0, 0), width=0.32, thick=0.04, span=0.78, n=16, open_ang=0.0):
    """A crescent moon: an arc of radius R, thick in the middle and pointed at both tips, opening toward open_ang."""
    half = math.pi * span
    a0, a1 = open_ang + math.pi - half, open_ang + math.pi + half
    pts = arc_pts(R, a0, a1, n)
    ws = [R * width * max(0.0, math.sin(math.pi * i / (n - 1))) ** 0.8 for i in range(n)]
    return strip(u, mat, bone, pts, ws, loc, rot, thick, 0.0)


def lancet_pts(span, rise, leg=0.0, n=6):
    """A pointed (elven) arch from its left foot over the apex to its right foot, feet at z = -leg, springing at z = 0."""
    left = [(span / 2 - span * math.cos(math.radians(60) * i / (n - 1)), rise / 0.866 * span * math.sin(math.radians(60) * i / (n - 1)) / span) for i in range(n)]
    left = [(x, z) for x, z in left]
    pts = ([(-span / 2, -leg)] if leg else []) + left + [(-x, z) for x, z in reversed(left[:-1])] + ([(span / 2, -leg)] if leg else [])
    return pts


def lancet_plate(u, mat, bone, span, rise, leg, loc, rot=(0, 0, 0), thick=0.03, n=6):
    """A filled pointed-arch shape (door, window) standing in the XZ plane, its feet at loc z."""
    pts = lancet_pts(span, rise, 0, n)
    outline = [(-span / 2, 0)] + pts[1:-1] + [(span / 2, 0)]
    outline = [(-span / 2, -leg)] + [(x, z) for x, z in pts] + [(span / 2, -leg)]
    return u.plate(mat, bone, [(x, z + leg) for x, z in outline], loc, rot, thick=thick, bevel=0.0)


def lancet_frame(u, mat, bone, span, rise, leg, loc, rot=(0, 0, 0), width=0.04, thick=0.04):
    pts = [(x, z + leg) for x, z in lancet_pts(span, rise, leg, 7)]
    return strip(u, mat, bone, pts, width, loc, rot, thick, 0.0)


def leaf_dome(u, mat, bone, r, h, loc, n=12, tipmat=None, tips=0, tiplen=None, eave=1.16, rot=(0, 0, 0), bulge=0.0):
    """An elven leaf roof: an ogee dome that sweeps up to a point, its eave flared out and upturned,
    with optional leaf-blade tips round the eave pointing out and down."""
    b = bulge
    prof = [(r * 0.8, 0.0), (r * eave, 0.035), (r * (1.02 + 0.04 * b), 0.1 * h + 0.03), (r * (0.82 + 0.16 * b), 0.3 * h), (r * (0.52 + 0.24 * b), 0.55 * h),
            (r * (0.24 + 0.18 * b), 0.8 * h), (r * (0.06 + 0.04 * b), 0.95 * h), (0.012, h)]
    o = u.lathe(mat, bone, prof, loc, rot, n=n)
    if tips:
        tl = tiplen or r * 0.55
        for i in range(tips):
            a = 2 * math.pi * (i + 0.5) / tips
            root = Vector(loc) + Vector((math.cos(a) * r * 0.98, math.sin(a) * r * 0.98, 0.06))
            d = Vector((math.cos(a), math.sin(a), -0.35))
            u.feather(tipmat or mat, bone, tl, tl * 0.42, tuple(root), tuple(d), up=(0, 0, 1))
    return o


def finial(u, bone, loc, h=0.22, moon=True, mat='silver', gmat='glow', R=0.07):
    """A silver spike with a crescent moon (or a glow bead) on it."""
    x, y, z = loc
    u.cyl(mat, bone, 0.022, 0.012, h, (x, y, z + h / 2), n=8)
    u.ball(mat, bone, 0.03, (x, y, z + 0.02), seg=8, rings=6)
    if moon: crescent(u, gmat, bone, R, (x, y, z + h + R * 0.6), rot=(0, 0, 0), open_ang=math.pi / 2, thick=0.025, n=12)
    else: u.ball(gmat, bone, 0.035, (x, y, z + h + 0.02), seg=8, rings=6)


def hall_roof(u, mat, bone, width, length, z0, rise, sweep, yc=0.0, xc=0.0, st=10, over=0.07, thick=0.035, curl=0.04):
    """A long leaf roof along Y: a pointed-arch section whose ridge and eaves sweep up at both ends, like a leaf or boat."""
    sec = [(-width / 2 - over, curl)] + [(x, z) for x, z in lancet_pts(width, rise, 0, 5)] + [(width / 2 + over, curl)]
    sec = sec[:1] + sec[1:-1] + sec[-1:]
    m = len(sec); verts, faces = [], []
    for j in range(st):
        s = j / (st - 1); y = yc - length / 2 + s * length
        lift = sweep * (2 * s - 1) ** 4
        for x, z in sec:
            k = z / rise if rise else 0
            verts.append((xc + x, y, z0 + z + lift * (0.35 + 0.65 * max(0, min(1, k)))))
    for j in range(st - 1):
        for i in range(m - 1):
            a = j * m + i; faces.append((a, a + 1, a + m + 1, a + m))
    return u.poly(mat, bone, verts, faces, solid=thick, bevel=0.0)


def vine(u, bone, pts, r=0.014, leafmat='leaf', mat='leaf', every=2, leaf=0.07, seed=1):
    """A vine through 3D points with small leaves along it."""
    rnd = random.Random(seed)
    for i in range(len(pts) - 1):
        u.limb(mat, bone, pts[i], pts[i + 1], r, r * 0.9, n=5)
        if i % every == 0:
            p = Vector(pts[i]); d = Vector(pts[i + 1]) - p
            side = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 0.6)))
            u.feather(leafmat, bone, leaf, leaf * 0.5, tuple(p + d * 0.5), tuple((side + d.normalized() * 0.3).normalized()), up=(0, 0, 1))


def roots(u, bone, base, r, count, length, mat='bark', seed=3, lift=0.0, ang0=0.0):
    """Gnarled roots spreading from a trunk base out over the ground."""
    rnd = random.Random(seed)
    bx, by, bz = base
    for i in range(count):
        a = ang0 + 2 * math.pi * i / count + rnd.uniform(-0.25, 0.25)
        L = length * rnd.uniform(0.75, 1.15)
        p0 = (bx + math.cos(a) * r * 0.6, by + math.sin(a) * r * 0.6, bz + 0.18 + lift)
        p1 = (bx + math.cos(a) * (r + L * 0.45), by + math.sin(a) * (r + L * 0.45), bz + 0.05)
        p2 = (bx + math.cos(a) * (r + L), by + math.sin(a) * (r + L), bz + 0.0)
        u.limb(mat, bone, p0, p1, r * 0.42, r * 0.26, n=7)
        u.limb(mat, bone, p1, p2, r * 0.26, r * 0.07, n=6)


def leaf_cluster(u, bone, c, s, mats=('leaf', 'leafL'), seed=5, n=3, seg=10):
    rnd = random.Random(seed)
    for i in range(n):
        off = Vector((rnd.uniform(-1, 1) * s * 0.6, rnd.uniform(-1, 1) * s * 0.5, rnd.uniform(-0.2, 0.3) * s))
        u.ball(mats[i % len(mats)], bone, s * rnd.uniform(0.6, 0.85), tuple(Vector(c) + off), scale=(1.15, 1.05, 0.72), seg=seg, rings=7)


def flame(u, bone, loc, h=0.3, r=0.09, mat='glow', inner='glowW'):
    """A painted flame: a twisted teardrop with a pale core and licks of flame round it."""
    x, y, z = loc
    u.lathe(mat, bone, [(0, 0), (r * 0.8, h * 0.08), (r, h * 0.25), (r * 0.75, h * 0.5), (r * 0.35, h * 0.78), (0, h)], (x, y, z), n=10)
    u.lathe(inner, bone, [(0, 0), (r * 0.5, h * 0.1), (r * 0.55, h * 0.3), (r * 0.25, h * 0.6), (0, h * 0.75)], (x, y - r * 0.35, z), n=8)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.4
        u.spike(mat, bone, (x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, z + h * 0.2),
                (x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05, z + h * 0.72), r * 0.35, n=5)


def banner(u, bone, top, w, h, mat='team', trim='gold', pole=True, tails=True):
    """A hanging banner in the XZ plane, its top bar centred at `top`, with a swallow-tail hem and a crescent on it."""
    x, y, z = top
    out = [(-w / 2, 0), (w / 2, 0), (w / 2, -h)] + ([(w * 0.12, -h * 0.82), (0, -h * 0.98), (-w * 0.12, -h * 0.82)] if tails else []) + [(-w / 2, -h)]
    if tails: out = [(-w / 2, 0), (w / 2, 0), (w / 2, -h), (0, -h * 0.8), (-w / 2, -h)]
    u.plate(mat, bone, out, (x, y, z), thick=0.022)
    if pole: u.limb(trim, bone, (x - w / 2 - 0.03, y, z + 0.005), (x + w / 2 + 0.03, y, z + 0.005), 0.012, n=6)
    crescent(u, trim, bone, w * 0.22, (x, y - 0.014, z - h * 0.38), open_ang=math.pi / 2, thick=0.012, n=10)
