# Shared parts for the Warband Orc buildings (o_earth, o_frost, o_fire, o_storm, o_shadow, o_light).
# Orc architecture: spiked timber palisades, hide roofs on bone frames, tusks and skulls, crude iron plates, war banners.
import math, random
from mathutils import Vector, Matrix

PAINT = {
    'dirt': ('#6b4f34', 'stone'), 'dirtD': ('#4f3a27', 'stone'),
    'rock': ('#7d776d', 'stone'), 'rockD': ('#5e5a53', 'stone'), 'moss': ('#5f7a3a', 'fur'),
    'wood': ('#6f4a2c', 'wood'), 'woodD': ('#4a3020', 'wood'), 'bark': ('#5a3e28', 'wood'),
    'hide': ('#a57c52', 'leather'), 'hideD': ('#7c5a3a', 'leather'), 'fur': ('#7a6a58', 'fur'),
    'iron': ('#4a4c55', 'metal'), 'ironD': ('#33343b', 'metal'), 'rust': ('#7a4a2e', 'metal'),
    'bone': ('#d8ceb2', 'bone'), 'rope': ('#b89a62', 'fabric'), 'paint': ('#8a2a1c', 'fabric'),
    'team': ('#e9e5df', 'cloth'), 'teamD': ('#c9c3bb', 'cloth'),
    'glow': ('#ffe6a8', 'glow'), 'black': ('#1e1a1c', 'fabric'), 'steel': ('#8a919c', 'metal'),
    'orc': ('#5f7a3a', 'skin'), 'snow': ('#e6eef2', 'bone'), 'ice': ('#bcd6e6', 'stone'),
}


def sweep(u, mat, bone, pts, radii, n=6, cap=True, smooth=True):
    """A tube through pts with a radius per point (0 at the end makes a point): tusks, horns, ribs, curved poles."""
    P = [Vector(p) for p in pts]
    verts, faces, rings = [], [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        x = t.cross(a).normalized(); y = t.cross(x).normalized()
        r = radii[i]
        if r <= 1e-4:
            verts.append(tuple(p)); rings.append([len(verts) - 1]); continue
        ring = []
        for j in range(n):
            ang = 2 * math.pi * j / n
            verts.append(tuple(p + (x * math.cos(ang) + y * math.sin(ang)) * r)); ring.append(len(verts) - 1)
        rings.append(ring)
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        if len(B) == 1:
            for j in range(n): faces.append((A[j], A[(j + 1) % n], B[0]))
        elif len(A) == 1:
            for j in range(n): faces.append((A[0], B[(j + 1) % n], B[j]))
        else:
            for j in range(n): faces.append((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
    if cap and len(rings[0]) > 1: faces.append(tuple(reversed(rings[0])))
    if cap and len(rings[-1]) > 1: faces.append(tuple(rings[-1]))
    return u.poly(mat, bone, verts, faces, smooth=smooth)


def arc_pts(a, b, bulge, k=6):
    """Points from a to b bowed by the vector bulge at the middle."""
    a, b, bu = Vector(a), Vector(b), Vector(bulge)
    return [tuple(a.lerp(b, i / k) + bu * math.sin(math.pi * i / k)) for i in range(k + 1)]


def tusk(u, base, tip, bend, r, mat='bone', bone='body', n=6):
    """A curved tusk from base to tip, bowed by bend."""
    pts = arc_pts(base, tip, bend, 5)
    radii = [r * (1 - i / 5) ** 0.8 for i in range(6)]
    return sweep(u, mat, bone, pts, radii, n)


def stake(u, x, y, h, r=0.035, lean=(0, 0), mat='bark', bone='body', z=0.0, n=6):
    """A sharpened log: a cylinder with a point, leaning by (lx, ly) at the top."""
    b = Vector((x, y, z)); t = Vector((x + lean[0], y + lean[1], z + h))
    m = b.lerp(t, 0.8)
    return sweep(u, mat, bone, [b, m, t], [r, r * 0.95, 0], n)


def palisade(u, p0, p1, count, h, r=0.034, jit=0.03, lean=(0, 0), seed=1, mat='bark', z=0.0):
    rnd = random.Random(seed)
    for i in range(count):
        f = i / max(1, count - 1)
        x = p0[0] + (p1[0] - p0[0]) * f; y = p0[1] + (p1[1] - p0[1]) * f
        hh = h * (1 + (rnd.random() - 0.5) * 0.25)
        stake(u, x, y, hh, r * (1 + (rnd.random() - 0.5) * 0.2),
              (lean[0] + (rnd.random() - 0.5) * jit, lean[1] + (rnd.random() - 0.5) * jit), mat, z=z)


def rock(u, loc, s, seed=0, mat='rock', bone='body', squash=0.7):
    rnd = random.Random(seed)
    sc = (s * (0.8 + rnd.random() * 0.4), s * (0.8 + rnd.random() * 0.4), s * squash * (0.8 + rnd.random() * 0.4))
    o = u.ball(mat, bone, 1.0, loc, scale=sc, rot=(rnd.random(), rnd.random(), rnd.random() * 3), seg=9, rings=6, smooth=True)
    return o


def skull(u, loc, s=1.0, face=(0, -1, 0), tusks=True, bone='body', mat='bone', eyes='black'):
    """A big beast skull with tusks, facing `face` (horizontal)."""
    f = Vector(face).normalized(); side = Vector((-f.y, f.x, 0))
    L = Vector(loc)
    yaw = math.atan2(f.x, -f.y)
    u.ball(mat, bone, 0.07 * s, tuple(L), scale=(1.0, 1.05, 0.9), rot=(0, 0, yaw), seg=10, rings=7)
    u.box(mat, bone, (0.08 * s, 0.07 * s, 0.05 * s), tuple(L + f * 0.06 * s + Vector((0, 0, -0.035 * s))), rot=(0, 0, yaw), bevel=0.01 * s)
    for sd in (-1, 1):
        u.ball(eyes, bone, 0.018 * s, tuple(L + f * 0.055 * s + side * sd * 0.028 * s + Vector((0, 0, 0.008 * s))), seg=6, rings=4)
        if tusks:
            b = L + f * 0.08 * s + side * sd * 0.035 * s + Vector((0, 0, -0.05 * s))
            tusk(u, tuple(b), tuple(b + f * 0.04 * s + side * sd * 0.02 * s + Vector((0, 0, 0.09 * s))), tuple(f * 0.03 * s), 0.014 * s, mat, bone, 5)


def hide_vault(u, cx, y0, y1, r, zc, ribs=4, sag=0.03, flare=1.12, mat='hide', bone='body', n=10):
    """A long hide roof (half barrel along Y) sagging between bone ribs; returns rib y positions."""
    k = 4 * (ribs - 1)
    verts, faces = [], []
    for i in range(k + 1):
        y = y0 + (y1 - y0) * i / k
        ph = (i % 4) / 4.0
        rr = r - sag * math.sin(math.pi * ph)
        for j in range(n + 1):
            a = math.pi * j / n
            ex = flare if j in (0, n) else 1.0
            verts.append((cx + math.cos(a) * rr * ex, y, zc + math.sin(a) * rr))
    for i in range(k):
        for j in range(n):
            a = i * (n + 1) + j; b = a + n + 1
            faces.append((a, a + 1, b + 1, b))
    u.poly(mat, bone, verts, faces, solid=0.025, smooth=True)
    return [y0 + (y1 - y0) * q / (ribs - 1) for q in range(ribs)]


def rib(u, cx, y, r, zc, rr=0.024, mat='bone', bone='body', n=9, horn=0.07):
    """A bone arch over a vault, its ends jutting up as horns past the eaves."""
    pts = [(cx + math.cos(math.pi * j / n) * r, y, zc + math.sin(math.pi * j / n) * r) for j in range(n + 1)]
    sweep(u, mat, bone, pts, [rr] * (n + 1), 6)
    for sx in (-1, 1):
        b = (cx + sx * r, y, zc)
        tusk(u, b, (cx + sx * (r + horn * 0.6), y, zc - horn * 0.2), (0, 0, 0.0), rr * 1.1, mat, bone, 5)


def banner(u, pole_base, h, w, ch, bone_pole='body', bone_cloth='flag', cross=True, mat='team', skulltop=True, face=-1):
    """A war banner: a pole, a cross-bar, a tall team cloth with a ragged hem, a skull on top. face=-1 faces -Y."""
    x, y, z = pole_base
    u.limb('woodD', bone_pole, (x, y, z), (x, y, z + h), 0.026, 0.022, n=6)
    top = z + h - 0.08
    u.limb('woodD', bone_pole, (x - w * 0.6, y, top), (x + w * 0.6, y, top), 0.018, n=5)
    for sx in (-1, 1):
        u.spike('bone', bone_pole, (x + sx * w * 0.58, y, top), (x + sx * (w * 0.6 + 0.07), y, top + 0.04), 0.016, 5)
    hem = [(-w / 2, -ch), (-w / 4, -ch + 0.08), (0, -ch - 0.02), (w / 4, -ch + 0.07), (w / 2, -ch + 0.01)]
    outline = [(-w / 2, 0), (w / 2, 0)] + list(reversed(hem))
    u.plate(mat, bone_cloth, outline, (x, y + face * 0.03, top - 0.02), thick=0.022)
    # painted war mark on the cloth: three claw stripes
    for i in (-1, 0, 1):
        u.plate('paint', bone_cloth, [(-0.012, 0), (0.012, 0), (0.006, -ch * 0.45), (-0.006, -ch * 0.45)],
                (x + i * w * 0.2, y + face * 0.045, top - 0.08 - abs(i) * 0.03), thick=0.008, bevel=0.0)
    if skulltop:
        skull(u, (x, y, z + h + 0.04), 0.7, (0, face, 0), bone=bone_pole)


def flame(u, loc, s=1.0, bone='fire', seed=0):
    """A painted fire: a few glow cones."""
    rnd = random.Random(seed)
    x, y, z = loc
    u.cyl('glow', bone, 0.06 * s, 0.0, 0.2 * s, (x, y, z + 0.1 * s), n=6)
    for i in range(3):
        a = i * 2.1 + rnd.random()
        u.cyl('glow', bone, 0.035 * s, 0.0, 0.14 * s, (x + math.cos(a) * 0.04 * s, y + math.sin(a) * 0.04 * s, z + 0.07 * s),
              rot=(math.sin(a) * 0.3, -math.cos(a) * 0.3, 0), n=5)


def brazier(u, loc, s=1.0, bone='body', fire_bone='fire', seed=0):
    x, y, z = loc
    for i in range(3):
        a = i * 2 * math.pi / 3
        u.limb('ironD', bone, (x + math.cos(a) * 0.09 * s, y + math.sin(a) * 0.09 * s, z), (x + math.cos(a) * 0.05 * s, y + math.sin(a) * 0.05 * s, z + 0.2 * s), 0.014 * s, n=5)
    u.lathe('iron', bone, [(0.03 * s, 0), (0.1 * s, 0.04 * s), (0.11 * s, 0.08 * s), (0.09 * s, 0.08 * s), (0.02 * s, 0.02 * s)], (x, y, z + 0.17 * s), n=10)
    flame(u, (x, y, z + 0.22 * s), s, fire_bone, seed)


def spiked_plate(u, center, size, face=(0, -1, 0), spikes=3, bone='body', mat='iron'):
    """A crude riveted iron plate with spikes, set flat against a wall that faces `face`."""
    f = Vector(face).normalized(); yaw = math.atan2(f.x, -f.y)
    C = Vector(center)
    u.box(mat, bone, (size[0], 0.025, size[1]), tuple(C), rot=(0, 0, yaw), bevel=0.008, seg=1)
    side = Vector((math.cos(yaw), math.sin(yaw), 0))
    for i in range(spikes):
        o = (i - (spikes - 1) / 2) * size[0] / max(1, spikes) * 0.9
        b = C + side * o + f * 0.01
        u.spike('ironD', bone, tuple(b), tuple(b + f * 0.08), 0.02, 5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            u.ball('ironD', bone, 0.011, tuple(C + side * sx * size[0] * 0.42 + Vector((0, 0, sz * size[1] * 0.38)) + f * 0.014), seg=5, rings=3)


def cleaver(u, base, h, bone='body', tilt=0.0, face=-1):
    """A grunt's huge cleaver-axe standing on its haft (blade up)."""
    x, y, z = base
    u.limb('woodD', bone, (x, y, z), (x + tilt, y, z + h), 0.018, n=6)
    tx = x + tilt
    u.plate('ironD', bone, [(0, 0.02), (0.06, 0.0), (0.15, -0.05), (0.19, 0.08), (0.15, 0.22), (0.06, 0.18), (0, 0.16)], (tx, y, z + h - 0.24), thick=0.022)
    u.plate('steel', bone, [(0.15, -0.05), (0.19, 0.08), (0.15, 0.22), (0.17, 0.22), (0.215, 0.08), (0.17, -0.06)], (tx, y, z + h - 0.24), thick=0.026)
    u.spike('ironD', bone, (tx, y, z + h - 0.06), (tx - 0.06, y, z + h + 0.02), 0.02, 5)
    u.limb('rope', bone, (x + tilt * 0.4, y, z + h * 0.4), (x + tilt * 0.55, y, z + h * 0.55), 0.024, n=6)


def icicles(u, p0, p1, count, length, seed=3, bone='body', z=None):
    rnd = random.Random(seed)
    for i in range(count):
        f = (i + 0.5) / count
        x = p0[0] + (p1[0] - p0[0]) * f; y = p0[1] + (p1[1] - p0[1]) * f; zz = p0[2] + (p1[2] - p0[2]) * f
        L = length * (0.5 + rnd.random() * 0.7)
        u.cyl('ice', bone, 0.018, 0.0, L, (x, y, zz - L / 2), rot=(math.pi, 0, 0), n=5, smooth=False)


# ---- leaner versions (a third of the triangles), so the light copies of the bigger buildings stay clean
def skull_lite(u, x, y, z, s=1.0, bone='body', eyes='glow', yaw=0.0):
    """A long-snouted beast skull with two teeth, looking along -Y turned by yaw. Same size as skull() at the same s."""
    from run_parts import mark, xf
    m = mark(u)
    u.ball('bone', bone, 1.0, (0, 0, 0), scale=(0.075, 0.075, 0.066), seg=8, rings=5)
    u.box('bone', bone, (0.085, 0.13, 0.06), (0, -0.07, -0.03), rot=(math.pi / 2 - 0.25, 0, 0), taper=(0.62, 0.7), bevel=0, seg=1)
    for sx in (-1, 1):
        u.cyl(eyes, bone, 0.025, 0.012, 0.03, (sx * 0.031, -0.074, 0.012), rot=(math.pi / 2, 0, 0), n=6)
        u.spike('bone', bone, (sx * 0.025, -0.085, -0.075), (sx * 0.055, -0.13, -0.03), 0.015, 4)
    xf(u, m, turn=yaw, loc=(x, y, z), scale=s)


def banner_lite(u, pole_base, h, w, ch, bone_cloth='flag', r=0.048, bone='pole'):
    """banner() with one stout pole on its own bone (list it in lod.py's KEEP), so the light copy keeps it."""
    x, y, z = pole_base; top = z + h - 0.08
    u.limb('woodD', bone, (x, y, z), (x, y, z + h), r, r * 0.8, n=6)
    u.limb('woodD', bone, (x - w * 0.62, y - 0.02, top), (x + w * 0.62, y - 0.02, top), 0.026, n=5)
    for sx in (-1, 1): u.spike('bone', bone, (x + sx * w * 0.58, y - 0.02, top), (x + sx * (w * 0.6 + 0.09), y - 0.02, top + 0.05), 0.026, 4)
    u.poly('team', bone_cloth, [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, -ch), (w / 4, 0, -ch + 0.07), (0, 0, -ch - 0.03), (-w / 4, 0, -ch + 0.08), (-w / 2, 0, -ch)], loc=(x, y - r - 0.02, top - 0.015), solid=0.022)
    for i in (-1, 0, 1): u.box('paint', bone_cloth, (0.026, 0.012, ch * 0.46), (x + i * w * 0.21, y - r - 0.036, top - 0.08 - abs(i) * 0.03 - ch * 0.23), bevel=0, seg=1)
    skull_lite(u, x, y - 0.01, z + h + 0.03, 0.85, bone, eyes='black')
