# Shared Demons parts for the Warband buildings (bx): obsidian, red rock, horns, spikes, braziers, molten cracks.
import math, random
from mathutils import Vector, Matrix

DEMON_PAINT = {
    'obs': ('#2b2229', 'stone'), 'obsD': ('#1b151b', 'stone'), 'rock': ('#7c3026', 'stone'), 'rockD': ('#4e1f1c', 'stone'),
    'horn': ('#3b2a2a', 'bone'), 'bone': ('#d6c7a4', 'bone'), 'gold': ('#b88a34', 'gold'), 'iron': ('#3d3a44', 'metal'),
    'team': ('#e9e5df', 'cloth'), 'teamD': ('#c9c3bb', 'cloth'), 'glow': ('#ffe6a8', 'glow'), 'leather': ('#4a2b25', 'leather'),
    'skin': ('#8e2a2c', 'skin'), 'feather': ('#26222c', 'fabric'),
}

def horn(u, mat, bone, base, d0, axis, length, r, curl=1.6, n=6, sides=7):
    """A curling horn: starts at base heading d0, turns `curl` radians about `axis` over its length."""
    p = Vector(base); d = Vector(d0).normalized(); ax = Vector(axis).normalized()
    step = length / n
    for i in range(n):
        rot = Matrix.Rotation(curl / n, 3, ax)
        q = p + d * step
        ra = r * (1 - i / n); rb = r * (1 - (i + 1) / n)
        if i == n - 1:
            tip = q + d * step * 0.4
            u.spike(mat, bone, p, tip, ra, sides)
        else:
            u.limb(mat, bone, p, q, ra, max(rb, 0.006), sides)
            u.ball(mat, bone, max(rb, 0.006) * 1.02, q, seg=sides, rings=4)
        p = q; d = (rot @ d).normalized()
    return tuple(tip)

def rock(u, mat, bone, r, loc, scale=(1, 1, 1), seed=0):
    """A faceted lump of rock."""
    random.seed(seed)
    o = u.ball(mat, bone, r, loc, scale=scale, rot=(random.random(), random.random(), random.random()), seg=7, rings=5, smooth=False)
    for v in o.data.vertices:
        v.co = Vector(loc) + (v.co - Vector(loc)) * (0.82 + random.random() * 0.3)
    return o

def crack(u, bone, pts, w=0.022, depth=0.02, mat='glow'):
    """A molten crack: thin glowing strips along a polyline (points sit on the surface)."""
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); d = b - a
        u.limb(mat, bone, a, b, w * 0.5, w * 0.5, 4, smooth=False)

def spikes_row(u, mat, bone, x0, x1, y, z, n, h=0.09, r=0.025, lean=(0, 0, 1)):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        t = Vector((x, y, z)) + Vector(lean).normalized() * h * (0.8 + 0.4 * ((i * 37) % 5) / 4)
        u.spike(mat, bone, (x, y, z), tuple(t), r, 5)

def flame(u, bone, loc, s=1.0, mat='glow'):
    """A tongue of flame: a pointed lathe with a curl, plus two licks."""
    x, y, z = loc
    u.lathe(mat, bone, [(0.0, 0), (0.05 * s, 0.03 * s), (0.055 * s, 0.07 * s), (0.035 * s, 0.13 * s), (0.0, 0.22 * s)], (x, y, z), n=7)
    for sx in (-1, 1):
        u.spike(mat, bone, (x + sx * 0.03 * s, y, z + 0.04 * s), (x + sx * 0.06 * s, y - 0.01 * s, z + 0.15 * s), 0.022 * s, 5)

def brazier(u, bone, fire_bone, loc, s=1.0, bowl='iron', leg='obs'):
    """A spiked iron fire bowl on a short pedestal."""
    x, y, z = loc
    u.lathe(leg, bone, [(0.07 * s, 0), (0.06 * s, 0.03 * s), (0.035 * s, 0.05 * s), (0.03 * s, 0.16 * s), (0.05 * s, 0.19 * s)], (x, y, z), n=6)
    u.lathe(bowl, bone, [(0.03 * s, 0), (0.08 * s, 0.03 * s), (0.11 * s, 0.08 * s), (0.1 * s, 0.085 * s), (0.07 * s, 0.05 * s)], (x, y, z + 0.18 * s), n=8)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        b = Vector((x + math.cos(a) * 0.1 * s, y + math.sin(a) * 0.1 * s, z + 0.25 * s))
        u.spike(bowl, bone, b, b + Vector((math.cos(a) * 0.04 * s, math.sin(a) * 0.04 * s, 0.07 * s)), 0.018 * s, 4)
    u.cyl('glow', bone, 0.085 * s, 0.085 * s, 0.02, (x, y, z + 0.255 * s), n=8)
    flame(u, fire_bone, (x, y, z + 0.25 * s), 0.9 * s)

def horn_tip(base, d0, axis, length, curl=1.6, n=6):
    """Where horn() with the same arguments ends (for placing bones before the parts exist)."""
    p = Vector(base); d = Vector(d0).normalized(); ax = Vector(axis).normalized(); step = length / n
    for i in range(n):
        q = p + d * step
        if i == n - 1: return tuple(q + d * step * 0.4)
        p = q; d = (Matrix.Rotation(curl / n, 3, ax) @ d).normalized()

def tusk(u, mat, bone, base, d0, axis, length, r, curl=1.6, n=8, sides=7, ridge=0.0):
    """horn() as one closed tube, a third of the triangles, so light copies keep it. ridge: how deep its growth rings are (0.08 is plenty)."""
    p = Vector(base); d = Vector(d0).normalized(); ax = Vector(axis).normalized(); step = length / n; vs = []
    for i in range(n):
        s = ax.cross(d).normalized(); t = d.cross(s); rr = r * (1 - i / n) ** 0.85 * (1 + ridge * (1 if i % 2 else -1))
        vs += [tuple(p + s * rr * math.cos(2 * math.pi * k / sides) + t * rr * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        p = p + d * step; d = (Matrix.Rotation(curl / n, 3, ax) @ d).normalized()
    vs.append(tuple(p)); m = sides
    fs = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(n - 1) for k in range(m)]
    fs += [[(n - 1) * m + k, (n - 1) * m + (k + 1) % m, n * m] for k in range(m)] + [list(range(m))[::-1]]
    from run_parts import fix
    return fix(u.poly(mat, bone, vs, fs, smooth=True))
