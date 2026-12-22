# Nightblade Den (Elves, Shadow, spawns Nightblades), on the corner #./##: a crescent moon. One long burrow of dark living wood
# bends round the corner under a violet leaf roof, broad in the middle and drawn out to a point at both horns, a silver blade
# edge along its inner curve. Out of the back horn grows a hollow bole under a hood that leans forward like an assassin's cowl,
# two glowing eyes in the dark slot, a shadow moon riding over it. Twin curved blades crossed over the pointed door, a team
# cloak drawn aside in it, a stump full of thrown daggers, glowing toadstools in the hollow.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo
from shape import Shape
from be_parts import PAINT as BASE, strip, crescent, lancet_plate, lancet_frame, leaf_dome, vine
from run_parts import mark, xf, pane, fix, blades
from curl_parts import Line, ease, curl_wall, curl_roof, curl_rail

ID = 'e_shadow'
T = Shape(ID)
PAINT = dict(BASE); PAINT.update({'violetM': ('#5e4796', 'feather'), 'violetL': ('#7d66b8', 'feather')})
LINE = Line([(-0.6, 0.88), (-0.55, 0.42), (-0.52, 0.0), (-0.34, -0.36), (0.0, -0.52), (0.42, -0.55), (0.88, -0.6)])   # back horn, corner, right horn
HWP = [(0, 0.03), (0.22, 0.2), (0.5, 0.31), (0.78, 0.2), (1, 0.03)]
ZE = [(0, 0.3), (0.5, 0.4), (1, 0.3)]
RS = [(0, 0.1), (0.25, 0.24), (0.5, 0.4), (0.75, 0.26), (1, 0.1)]
CX, CY = -0.53, 0.32        # the hooded bole
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'moon': ('body', (CX, CY - 0.08, 1.45)), 'ban': ('body', (CX, CY - 0.26, 0.86)), 'swords': ('body', (0, -0.85, 0.4)), 'face': ('body', (CX, CY - 0.28, 1.08))}   # face, swords, moon: lod.py keeps them


def blade(u, bone, base, ang, L=0.46, flip=1):
    """A long curved elven blade in the XZ plane: grip at base, turned by ang (about Y), edge curving to flip side."""
    n = 6
    pts = [(flip * 0.05 * math.sin(math.pi * 0.9 * i / (n - 1)) ** 1.2, 0.09 + L * i / (n - 1)) for i in range(n)]
    ws = [0.055 - 0.045 * (i / (n - 1)) ** 1.5 for i in range(n)]
    x, y, z = base
    strip(u, 'silver', bone, pts, ws, (x, y, z), rot=(0, ang, 0), thick=0.026)
    strip(u, 'glowW', bone, [(p[0] - flip * 0.02, p[1]) for p in pts[2:]], 0.012, (x, y - 0.012, z), rot=(0, ang, 0), thick=0.01)
    ca, sa = math.cos(ang), math.sin(ang)
    def at(dx, dz): return (x + dx * ca + dz * sa, y, z - dx * sa + dz * ca)
    u.box('gold', bone, (0.13, 0.04, 0.03), at(0, 0.08), rot=(0, ang, 0), bevel=0)
    for sx in (-1, 1): u.spike('gold', bone, at(sx * 0.06, 0.08), at(sx * 0.09, 0.12), 0.016, n=4)
    u.limb('leather', bone, at(0, 0.07), at(0, -0.04), 0.017, n=5)
    u.ball('violet', bone, 0.022, at(0, -0.05), seg=5, rings=4)


def build(u):
    T.floor(u, 'stoneD')
    # --- the crescent: moss and stone at its foot, dark living wood, the leaf roof drawn out to both horns ---
    curl_wall(u, 'moss', 'body', LINE, HWP, 0.0, 0.055, extra=0.06, n=12)
    curl_wall(u, 'stoneD', 'body', LINE, HWP, 0.0, 0.12, extra=0.025, n=12)
    curl_wall(u, 'bark', 'body', LINE, HWP, 0.1, [(s, z + 0.05) for s, z in ZE], n=14)
    for k in range(9):
        s = 0.12 + 0.76 * k / 8
        for sd in (-1, 1):
            w = ease(HWP, s); a, b = LINE.side(s, sd * (w + 0.03), 0.0), LINE.side(s, sd * (w + 0.045), ease(ZE, s) + 0.05)
            u.limb('barkD', 'body', a, b, 0.036, 0.024, n=5)
    kw = dict(over=0.06, tips=('violetM', 'violet', 'violetD'), eave=('violetL', 'violetM'), tiplen=0.17, qs=(0.16, 0.45, 0.76), tipw=0.15)
    curl_roof(u, ('violet', 'violetM'), 'body', LINE, HWP, ZE, RS, n=7, s0=0.5, s1=0.0, **kw)
    curl_roof(u, ('violet', 'violetM'), 'body', LINE, HWP, ZE, RS, n=7, s0=0.5, s1=1.0, **kw)
    # the silver edge of the moon along the ridge, its horns running out to blade points that lift
    top = [(0, 0.5), (0.1, 0.5), (0.25, 0.64), (0.5, 0.885), (0.75, 0.66), (0.9, 0.51), (1, 0.5)]
    curl_rail(u, 'silver', 'body', LINE, top, [(0, 0.022), (0.5, 0.05), (1, 0.022)], n=18, sides=5)
    for s, d in ((0.0, -1), (1.0, 1)):
        p, t, _ = LINE.at(s); a = LINE.side(s, 0, 0.5)
        u.spike('silver', 'body', a, (p.x + t.x * d * 0.05, p.y + t.y * d * 0.05, 0.72), 0.035, n=5)
    # --- windows: narrow glowing slits, inside and out ---
    for s, sd in ((0.3, 1), (0.42, 1), (0.58, 1), (0.7, 1), (0.3, -1), (0.42, -1), (0.84, -1), (0.54, -1)):
        x, y, _ = LINE.side(s, sd * (ease(HWP, s) + 0.012)); f = LINE.facing(s, sd)
        pane(u, 'body', x, y, 0.24, w=0.075, h=0.18, facing=f, sill=None)
    # --- the door, a pointed porch on the front; the team cloak drawn aside in it, twin blades crossed over it ---
    ds = 0.69; f = 0.12; x, y, _ = LINE.side(ds, -(ease(HWP, ds) + 0.05)); m = mark(u)
    lancet_plate(u, 'barkD', 'body', 0.38, 0.2, 0.32, (0, 0.05, 0.0), thick=0.2)
    fix(u.poly('violetD', 'body', [(sx * 0.25, yy, 0.3) for yy in (-0.1, 0.24) for sx in (-1, 1)] + [(0, yy - (0.05 if yy < 0 else 0), 0.62) for yy in (-0.1, 0.24)],
               [[0, 4, 5, 2], [1, 4, 5, 3]], solid=0.04))
    lancet_plate(u, 'dark', 'body', 0.2, 0.11, 0.24, (0, -0.05, 0.03), thick=0.03)
    lancet_frame(u, 'silver', 'body', 0.24, 0.13, 0.24, (0, -0.07, 0.03), width=0.04, thick=0.04)
    for sx in (-1, 1):
        u.plate('team', 'body', [(0, 0), (sx * 0.1, 0), (sx * 0.105, -0.14), (sx * 0.07, -0.29), (sx * 0.035, -0.31), (sx * 0.025, -0.14)], (-sx * 0.105, -0.085, 0.35), thick=0.022, bevel=0)
    xf(u, m, f, (x, y, 0))
    c, sn = math.cos(f), math.sin(f)
    for sx in (-1, 1): blade(u, 'swords', (x + sx * 0.2 * c, y - (0.13 if sx < 0 else 0.155), 0.47), -sx * 0.75, L=0.42, flip=sx)
    # --- the hooded bole at the back horn ---
    bx, by = CX, CY
    u.lathe('bark', 'body', [(0.3, 0.0), (0.27, 0.08), (0.22, 0.3), (0.205, 0.62), (0.21, 0.82), (0.24, 0.95)], (bx, by, 0.02), n=12)
    for a in (-2.4, -0.7, 0.9, 2.4):
        u.limb('barkD', 'body', (bx + 0.25 * math.cos(a), by + 0.25 * math.sin(a), 0.08), (bx + 0.215 * math.cos(a + 0.35), by + 0.215 * math.sin(a + 0.35), 0.94), 0.04, 0.026, n=5)
    fix(u.torus('silver', 'body', 0.225, 0.028, (bx, by, 0.95), seg=16, rseg=4))
    leaf_dome(u, 'violet', 'body', 0.3, 0.46, (bx, by - 0.02, 0.93), n=14, rot=(0.3, 0, 0), bulge=1.0)
    for ring, (rr, z, ln, col, cnt) in enumerate(((0.31, 0.96, 0.17, 'violetM', 11), (0.23, 1.14, 0.24, 'violetL', 9))):
        row = []
        for k in range(cnt):
            a = 2 * math.pi * (k + 0.5 * ring) / cnt; ca, sa = math.cos(a), math.sin(a); tl = 0.3 * sa * rr
            if ring and sa < -0.6: continue            # the cowl's face stays open
            row.append(((bx + ca * rr * 0.95, by - 0.02 + sa * rr * 0.95 - (0.06 if ring else 0), z + tl + 0.03), (ca, sa, -0.55 if ring else -0.25), (ca * 0.5, sa * 0.5, 1), ln, 0.13))
        blades(u, col, 'body', row)
    # the cowl's face: a dark hollow in the front of the hood, two glowing eyes in it, the team scarf below
    m = mark(u)
    lancet_plate(u, 'violetD', 'face', 0.4, 0.3, 0.02, (0, 0.03, -0.14), thick=0.09)
    lancet_plate(u, 'dark', 'face', 0.3, 0.22, 0.02, (0, -0.02, -0.12), thick=0.04)
    for sx in (-1, 1):
        u.poly('glow', 'face', [(sx * 0.02, 0, -0.03), (sx * 0.1, 0, 0.0), (sx * 0.115, 0, 0.045), (sx * 0.035, 0, 0.012)], loc=(0, -0.05, -0.06), solid=0.02)
    xf(u, m, 0, (bx, by - 0.285, 1.08), tilt=(-0.55, 0))
    # his cloak: a team scarf round the neck whose long tail lies down the burrow's ridge
    fix(u.torus('team', 'body', 0.25, 0.05, (bx, by, 0.89), seg=14, rseg=5))
    vs, st = [], 6
    for k in range(st):
        s = 0.27 + 0.2 * k / (st - 1); w = 0.17 - 0.015 * k; z = ease(top, s) + 0.085 + 0.1 * (1 - k / (st - 1)) ** 3
        vs += [LINE.side(s + (0.035 if k == st - 1 else 0) * abs(d) / w, d, z - 0.75 * abs(d)) for d in (-w, 0, w)]
    fix(u.poly('team', 'ban', vs, [(3 * k + i, 3 * k + i + 1, 3 * k + i + 4, 3 * k + i + 3) for k in range(st - 1) for i in (0, 1)], solid=0.03))
    # the moon's sign on the broad of the roof
    m = mark(u); x, y, _ = LINE.side(0.55, -0.23)
    crescent(u, 'silver', 'face', 0.135, (0, 0, 0), open_ang=0.5, width=0.5, thick=0.05, n=10)
    crescent(u, 'glow', 'face', 0.12, (0.004, -0.015, 0), open_ang=0.5, width=0.3, thick=0.05, n=10)
    xf(u, m, LINE.facing(0.55, -1), (x, y, 0.685), tilt=(-0.8, 0))
    # the shadow moon over the hood's tip
    u.limb('silver', 'body', (bx, by - 0.15, 1.32), (bx, by - 0.08, 1.46), 0.018, n=5)
    crescent(u, 'glow', 'moon', 0.15, (bx, by - 0.08, 1.58), open_ang=math.pi * 0.35, width=0.4, thick=0.04, n=12)
    crescent(u, 'silverD', 'moon', 0.175, (bx, by - 0.055, 1.58), open_ang=math.pi * 0.35, width=0.4, thick=0.03, n=12)
    # --- the dagger stump at the front right ---
    sx_, sy_ = 0.66, -0.83
    u.cyl('bark', 'body', 0.07, 0.078, 0.2, (sx_, sy_ + 0.02, 0.1), n=8)
    u.cyl('woodL', 'body', 0.062, 0.062, 0.012, (sx_, sy_ + 0.02, 0.205), n=8)
    for dx, dy, lean in ((-0.02, 0.0, -0.25), (0.03, 0.03, 0.3)):
        a = (sx_ + dx, sy_ + 0.02 + dy, 0.2); b = (a[0] + lean * 0.12, a[1] - 0.02, 0.3); c_ = (a[0] + lean * 0.2, a[1] - 0.03, 0.37)
        u.limb('silver', 'body', a, b, 0.016, 0.024, n=4); u.limb('leather', 'body', b, c_, 0.018, n=5)
        u.box('gold', 'body', (0.08, 0.025, 0.022), b, bevel=0)
    # --- toadstools glowing in the moon's hollow and round its foot ---
    for (x, y, s) in ((-0.17, 0.2, 1.3), (-0.13, 0.05, 0.9), (0.1, -0.15, 1.2), (0.27, -0.13, 0.8), (-0.14, 0.72, 1.0), (0.84, -0.27, 1.0), (-0.87, -0.12, 0.9), (0.3, -0.86, 0.9), (0.86, -0.82, 0.8)):
        u.limb('woodL', 'body', (x, y, 0.02), (x, y, 0.03 + 0.07 * s), 0.02 * s, n=5)
        u.lathe('glow', 'body', [(0.0, 0.0), (0.05 * s, 0.0), (0.042 * s, 0.026 * s), (0.0, 0.045 * s)], (x, y, 0.03 + 0.065 * s), n=7)
    vine(u, 'body', [(-0.86, -0.1, 0.05), (-0.84, -0.04, 0.2), (-0.86, 0.06, 0.32), (-0.85, 0.14, 0.44)], r=0.018, leaf=0.1, every=1, seed=6)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'ban': R(0.02 * a, 0.02 * a, 0), 'moon': Lo(0, 0, 0.012 * (1 - abs(a)) - 0.006)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=3.1)
