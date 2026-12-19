# Shared parts for the Warband Dwarves buildings (worker bd): rune-cut stone set into rock, bronze and brass fittings,
# heavy slate roofs, chimneys, glowing rune channels, team banners. Original designs.
import math, random, bmesh

PAINT = {
    'stone': ('#9a8b76', 'stone'), 'stoneL': ('#b5a68c', 'stone'), 'stoneD': ('#655a4c', 'stone'),
    'rock': ('#77705f', 'stone'), 'rockD': ('#544e45', 'stone'), 'moss': ('#5f6e3a', 'stone'),
    'roof': ('#4a5566', 'stone'), 'roofD': ('#353d4b', 'stone'),
    'bronze': ('#b0703a', 'gold'), 'brass': ('#d0a14a', 'gold'), 'copper': ('#b8683a', 'gold'),
    'iron': ('#4e5260', 'metal'), 'steel': ('#8e96a3', 'metal'), 'gunmetal': ('#3c4049', 'metal'),
    'wood': ('#6e4a30', 'wood'), 'woodD': ('#47301f', 'wood'), 'leather': ('#6e4a32', 'leather'),
    'team': ('#e9e5df', 'cloth'), 'glow': ('#ffe6a8', 'glow'), 'ember': ('#ffd27a', 'glow'),
    'dark': ('#231d1a', 'fabric'), 'snow': ('#e8eef4', 'stone'), 'ice': ('#bfe0f0', 'stone'),
    'bone': ('#d8ceb2', 'bone'),
}

def _fix(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return o

def prism_x(u, mat, bone, prof, xa, xb, bevel=0.0):
    """Extrude a (y, z) outline along X from xa to xb: gabled roofs, ridges, wedges."""
    n = len(prof)
    vs = [(xa, y, z) for y, z in prof] + [(xb, y, z) for y, z in prof]
    fs = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return _fix(u.poly(mat, bone, vs, fs, bevel=bevel))

def prism_y(u, mat, bone, prof, ya, yb, bevel=0.0):
    """Extrude an (x, z) outline along Y from ya to yb: arches, gable ends, door frames."""
    n = len(prof)
    vs = [(x, ya, z) for x, z in prof] + [(x, yb, z) for x, z in prof]
    fs = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return _fix(u.poly(mat, bone, vs, fs, bevel=bevel))

def gable(u, mat, bone, cx, cy, w, d, z0, h, t=0.05, ridge='bronze'):
    """A heavy gabled slate roof, ridge along X, slopes front and back, thick eaves."""
    prism_x(u, mat, bone, [(cy - d / 2, z0), (cy, z0 + h), (cy + d / 2, z0), (cy + d / 2, z0 + t), (cy, z0 + h + t), (cy - d / 2, z0 + t)],
            cx - w / 2, cx + w / 2, bevel=0.012)
    # slate courses: stepped strips on both slopes
    for side in (-1, 1):
        for k in range(1, 3):
            f = k / 3.0
            yy = cy + side * d / 2 * (1 - f); zz = z0 + t + h * f
            u.box(mat, bone, (w + 0.02, 0.05, 0.025), (cx, yy, zz + 0.005), rot=(side * -math.atan2(h, d / 2), 0, 0), bevel=0.006, seg=1)
    if ridge:
        u.box(ridge, bone, (w + 0.04, 0.06, 0.05), (cx, cy, z0 + h + t + 0.005), bevel=0.012, seg=1)

def rock(u, loc, size, mat='rock', seed=None, rot=None):
    """A faceted boulder."""
    rr = random.Random(seed)
    sx, sy, sz = size
    r = rot or (rr.uniform(-0.4, 0.4), rr.uniform(-0.4, 0.4), rr.uniform(0, 6.28))
    return u.ball(mat, 'body', 0.5, loc, scale=(sx, sy, sz), rot=r, seg=7, rings=5, smooth=False)

def rivets(u, a, b, n, r=0.018, mat='brass', bone='body'):
    for i in range(n):
        t = (i + 0.5) / n
        p = tuple(a[j] + (b[j] - a[j]) * t for j in range(3))
        u.ball(mat, bone, r, p, seg=6, rings=4)

def rune_strip(u, x0, x1, z, y, h=0.05, n=5, mat='glow', bone='body', gap=0.35):
    """A row of glowing rune marks cut into a wall facing -Y at depth y."""
    step = (x1 - x0) / n
    for i in range(n):
        x = x0 + step * (i + 0.5)
        k = i % 3
        if k == 0:
            u.box(mat, bone, (0.022, 0.02, h), (x, y, z), bevel=0, seg=1)
            u.box(mat, bone, (step * 0.4, 0.02, 0.02), (x, y, z + h * 0.25), rot=(0, 0.6, 0), bevel=0, seg=1)
        elif k == 1:
            u.box(mat, bone, (0.022, 0.02, h), (x - step * 0.12, y, z), bevel=0, seg=1)
            u.box(mat, bone, (0.022, 0.02, h), (x + step * 0.12, y, z), bevel=0, seg=1)
            u.box(mat, bone, (step * 0.3, 0.02, 0.02), (x, y, z), bevel=0, seg=1)
        else:
            u.box(mat, bone, (0.022, 0.02, h * 1.1), (x, y, z), rot=(0, 0.45, 0), bevel=0, seg=1)
            u.box(mat, bone, (0.022, 0.02, h * 1.1), (x, y, z), rot=(0, -0.45, 0), bevel=0, seg=1)

def banner(u, bone, x, y, z, w=0.2, h=0.36, rod='bronze', emblem=None):
    """A team banner hanging from a bronze rod, facing -Y, top edge at z; swallowtail hem."""
    u.limb(rod, 'body', (x - w / 2 - 0.035, y - 0.005, z + 0.015), (x + w / 2 + 0.035, y - 0.005, z + 0.015), 0.014, n=6)
    for sx in (-1, 1): u.ball(rod, 'body', 0.022, (x + sx * (w / 2 + 0.04), y - 0.005, z + 0.015), seg=6, rings=4)
    u.plate('team', bone, [(-w / 2, 0), (w / 2, 0), (w / 2, -h), (0, -h * 0.8), (-w / 2, -h)], (x, y - 0.02, z), thick=0.025)
    if emblem:  # a bronze anvil-and-hammer badge (original)
        ez = z - h * 0.42
        u.box(emblem, bone, (w * 0.5, 0.02, 0.035), (x, y - 0.04, ez), bevel=0.006, seg=1)
        u.box(emblem, bone, (w * 0.22, 0.02, 0.05), (x, y - 0.04, ez - 0.04), bevel=0.006, seg=1)
        u.box(emblem, bone, (w * 0.6, 0.02, 0.03), (x, y - 0.04, ez - 0.075), bevel=0.006, seg=1)

def brazier(u, x, y, z, r=0.07, bone='body', flame_bone=None):
    u.lathe('bronze', 'body', [(r * 0.45, 0), (r * 0.5, 0.02), (r * 0.35, 0.05), (r, r * 0.9), (r * 1.08, r * 1.05), (r * 0.9, r * 1.08)], (x, y, z), n=8)
    fb = flame_bone or bone
    u.cyl('ember', fb, r * 0.85, 0.0, r * 1.5, (x, y, z + r * 1.6), n=6)
    u.cyl('glow', fb, r * 0.5, 0.0, r * 1.2, (x + r * 0.25, y - r * 0.1, z + r * 1.75), n=5)

def arch_door(u, x, y, w, h, z0=0.0, frame='stoneL', leaf='woodD', bone='body', depth=0.08, keystone='bronze'):
    """A massive round-topped door facing -Y at depth y: stone frame, timber leaf, bronze straps."""
    seg = 8
    def outline(ww, hh):
        pts = [(x - ww / 2, z0)]
        for i in range(seg + 1):
            a = math.pi - math.pi * i / seg
            pts.append((x + ww / 2 * math.cos(a), z0 + hh - ww / 2 + ww / 2 * math.sin(a)))
        pts.append((x + ww / 2, z0))
        return pts
    # frame: a thick arch ring as a prism of the outer outline (the leaf is set in front of it)
    prism_y(u, frame, bone, outline(w + 0.12, h + 0.07), y - depth / 2, y + depth / 2, bevel=0.01)
    prism_y(u, leaf, bone, outline(w, h), y - depth / 2 - 0.02, y - depth / 2 + 0.01)
    for zz in (0.25, 0.6):
        u.box('iron', bone, (w * 0.95, 0.025, 0.035), (x, y - depth / 2 - 0.03, z0 + h * zz), bevel=0.006, seg=1)
    u.box(keystone, bone, (0.07, 0.05, 0.09), (x, y - depth / 2 - 0.01, z0 + h + 0.03), taper=(1.35, 1), bevel=0.01, seg=1)
    u.ball('brass', bone, 0.022, (x + w * 0.28, y - depth / 2 - 0.04, z0 + h * 0.42), seg=6, rings=4)

def chimney(u, x, y, z0, h, r=0.09, bone='body', smoke_glow=True, square=True):
    if square:
        u.box('stoneD', bone, (r * 2, r * 2, h), (x, y, z0 + h / 2), taper=(0.85, 0.85), bevel=0.015, seg=1)
        u.box('bronze', bone, (r * 2.0, r * 2.0, 0.04), (x, y, z0 + h * 0.55), bevel=0.008, seg=1)
        u.box('stone', bone, (r * 2.2, r * 2.2, 0.06), (x, y, z0 + h + 0.02), bevel=0.012, seg=1)
    else:
        u.cyl('stoneD', bone, r * 1.1, r * 0.9, h, (x, y, z0 + h / 2), n=8)
        u.cyl('bronze', bone, r * 1.18, r * 1.18, 0.05, (x, y, z0 + h + 0.02), n=8)
    if smoke_glow:
        u.cyl('ember', bone, r * 0.7, r * 0.7, 0.02, (x, y, z0 + h + 0.05), n=8)

def beard_face(u, x, y, z, s=1.0, mat='stoneL', bone='body', eyes='glow'):
    """A carved dwarf guardian face (helm, brow, nose, braided beard) facing -Y, centred at (x, y, z)."""
    u.box(mat, bone, (0.26 * s, 0.08 * s, 0.12 * s), (x, y, z + 0.08 * s), taper=(0.8, 1), bevel=0.02, seg=1)   # helm
    u.box('bronze', bone, (0.28 * s, 0.09 * s, 0.03 * s), (x, y - 0.005, z + 0.02 * s), bevel=0.008, seg=1)       # helm band
    for sx in (-1, 1):
        u.spike('bronze', bone, (x + sx * 0.12 * s, y, z + 0.1 * s), (x + sx * 0.24 * s, y - 0.02 * s, z + 0.24 * s), 0.035 * s)
        u.box(eyes, bone, (0.05 * s, 0.02, 0.022 * s), (x + sx * 0.055 * s, y - 0.045 * s, z - 0.02 * s), bevel=0, seg=1)
    u.box(mat, bone, (0.22 * s, 0.07 * s, 0.035 * s), (x, y - 0.01 * s, z + 0.005 * s), bevel=0.01, seg=1)        # brow
    u.box(mat, bone, (0.05 * s, 0.07 * s, 0.08 * s), (x, y - 0.03 * s, z - 0.05 * s), taper=(1.4, 1.2), bevel=0.01, seg=1)  # nose
    beard = [(-0.13, 0), (0.13, 0), (0.1, -0.12), (0.05, -0.22), (0, -0.27), (-0.05, -0.22), (-0.1, -0.12)]
    u.plate(mat, bone, [(px * s, pz * s) for px, pz in beard], (x, y - 0.01 * s, z - 0.07 * s), thick=0.07 * s, bevel=0.012)
    for bx in (-0.06, 0.06):
        u.ball('bronze', bone, 0.022 * s, (x + bx * s, y - 0.05 * s, z - 0.22 * s), seg=6, rings=4)

def flag_idle(u, bones, amp=0.12, frames=48):
    """A gentle 2 s sway for banner bones."""
    for f in (0, 12, 24, 36, 48):
        ph = f / frames * 2 * math.pi
        P = {}
        for i, b in enumerate(bones):
            P[b] = {'r': (amp * 0.5 * math.sin(ph + i), 0, amp * math.sin(ph + i * 1.3))}
        u.key(f, P)
