# Sunfire Circle (Elves, Fire, spawns Flame Adepts), on the S shape .##/##.: a curl of flame. At its tail, front left, the adepts'
# circle: a moonstone dais ringed by crescent staves with small flames, a golden fire bowl, and a giant Flame Adept's staff
# whose silver crescent holds a great flame. From it the cloister curls away like a tongue of fire, low and narrow at first,
# broader and higher as it bends to the back and round, its wine and ember leaf roof laid in licks of flame with a crest of
# them on the ridge, to the round sanctum at its tip under a flame-shaped dome, a golden sun over the door.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from shape import Shape
from be_parts import PAINT as BASE, strip, crescent, lancet_plate, lancet_frame, leaf_dome, vine, banner
from run_parts import mark, xf, pane, fix, blades
from curl_parts import Line, ease, curl_wall, curl_roof, curl_rail

ID = 'e_fire'
T = Shape(ID)
PAINT = dict(BASE); PAINT.update({'wine': ('#8a2c44', 'skin'), 'wineD': ('#5a1c34', 'skin'), 'ember': ('#c4502c', 'skin'), 'amber': ('#dd8a34', 'skin'), 'red': ('#a83a34', 'skin'), 'gold2': ('#edb652', 'skin')})      # skin paint: feather would cool these with a blue sheen
CX, CY = -1.0, -0.47        # the dais
PX, PY = 1.0, 0.48          # the sanctum
LINE = Line([(-0.66, -0.55), (-0.3, -0.56), (0.0, -0.4), (0.0, 0.0), (0.04, 0.36), (0.36, 0.5), (0.85, 0.49)])
HWP = [(0, 0.13), (0.3, 0.25), (0.6, 0.29), (1, 0.27)]
ZE = [(0, 0.3), (0.5, 0.4), (1, 0.5)]
RS = [(0, 0.17), (0.4, 0.32), (0.7, 0.38), (1, 0.38)]
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flame': ('body', (CX, CY - 0.01, 1.12)), 'fire': ('body', (CX, CY, 0.2)), 'rib': ('body', (CX, CY - 0.02, 0.95)),
         'tipf': ('body', (PX, PY, 1.35)), 'staves': ('body', (CX, CY, 0.4)), 'banL': ('body', (PX - 0.27, PY - 0.38, 0.66)), 'banR': ('body', (PX + 0.27, PY - 0.38, 0.66))}


def sun(u, bone, loc, r=0.07, rays=10):
    x, y, z = loc
    u.cyl('gold', bone, r, r, 0.03, loc, rot=(math.pi / 2, 0, 0), n=14)
    u.cyl('glow', bone, r * 0.6, r * 0.6, 0.034, (x, y - 0.003, z), rot=(math.pi / 2, 0, 0), n=12)
    for i in range(rays):
        a = 2 * math.pi * i / rays
        L = r * (0.75 if i % 2 else 1.05)
        u.plate('gold', bone, [(-0.018, 0), (0.018, 0), (0, L)], (x + math.cos(a) * r * 0.9, y, z + math.sin(a) * r * 0.9), rot=(0, -a + math.pi / 2, 0), thick=0.018, bevel=0)


def bigflame(u, bone, loc, h, r):
    """A flame of few triangles, so the light copy can keep it whole."""
    x, y, z = loc
    u.lathe('glow', bone, [(0, 0), (r * 0.85, h * 0.08), (r, h * 0.27), (r * 0.62, h * 0.55), (0, h)], loc, n=7)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.4
        u.spike('glow', bone, (x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, z + h * 0.18), (x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15, z + h * 0.72), r * 0.4, n=4)


LICK = [(-0.09, 0), (0.07, 0), (0.12, 0.06), (0.1, 0.13), (0.17, 0.24), (0.04, 0.17), (-0.05, 0.1)]     # a lick of flame, leaning to +X


def build(u):
    T.floor(u, 'stoneD')
    # ---- the adepts' circle ----
    u.cyl('stoneD', 'body', 0.4, 0.41, 0.07, (CX, CY, 0.05), n=18)
    u.cyl('stone', 'body', 0.35, 0.37, 0.06, (CX, CY, 0.11), n=18)
    fix(u.torus('gold', 'body', 0.35, 0.016, (CX, CY, 0.14), seg=20, rseg=4))
    for i in range(6):                       # glowing crescent runes set into the dais
        a = 2 * math.pi * (i + 0.5) / 6
        crescent(u, 'glow', 'body', 0.05, (CX + math.cos(a) * 0.26, CY + math.sin(a) * 0.26, 0.145), rot=(-math.pi / 2, 0, -a), open_ang=0, thick=0.012, n=7)
    for adeg in (35, 90, 145, 205, 335):     # crescent staves round the ring, each with a little flame
        a = math.radians(adeg); ca, sa = math.cos(a), math.sin(a)
        p0 = (CX + ca * 0.33, CY + sa * 0.33, 0.1); p1 = (CX + ca * 0.35, CY + sa * 0.35, 0.4); p2 = (CX + ca * 0.3, CY + sa * 0.3, 0.66)
        u.limb('wood', 'staves', p0, p1, 0.04, 0.034, n=5); u.limb('wood', 'staves', p1, p2, 0.034, 0.028, n=5)
        u.cyl('gold', 'staves', 0.046, 0.046, 0.035, p1, n=5)
        crescent(u, 'silver', 'staves', 0.08, (p2[0], p2[1], p2[2] + 0.055), open_ang=math.pi / 2, thick=0.03, n=6)
        u.lathe('glow', 'staves', [(0, 0), (0.045, 0.03), (0.035, 0.09), (0, 0.18)], (p2[0], p2[1] - 0.005, p2[2] + 0.02), n=5)
    u.lathe('gold', 'body', [(0.06, 0.0), (0.09, 0.03), (0.075, 0.06), (0.13, 0.09), (0.19, 0.15), (0.205, 0.19), (0.18, 0.2), (0.0, 0.17)], (CX, CY, 0.13), n=14)
    bigflame(u, 'fire', (CX + 0.09, CY - 0.05, 0.3), 0.24, 0.07)
    bigflame(u, 'fire', (CX - 0.09, CY - 0.03, 0.3), 0.2, 0.06)
    # the giant Flame Adept's staff
    u.limb('woodL', 'body', (CX, CY, 0.2), (CX, CY, 1.04), 0.038, 0.032, n=7)
    for z in (0.62, 0.86): u.cyl('gold', 'body', 0.046, 0.046, 0.035, (CX, CY, z), n=7)
    u.lathe('gold', 'body', [(0.0, 0.0), (0.055, 0.02), (0.06, 0.06), (0.03, 0.1), (0.0, 0.11)], (CX, CY, 1.0), n=8)
    crescent(u, 'silver', 'staves', 0.2, (CX, CY, 1.24), open_ang=math.pi / 2, width=0.34, thick=0.055, n=11)
    bigflame(u, 'flame', (CX, CY - 0.005, 1.1), 0.42, 0.12)
    for sx, L in ((-1, 0.3), (1, 0.24)):     # team ribbons tied under its head
        strip(u, 'team', 'rib', [(0, 0), (sx * 0.05, -0.08), (sx * 0.04, -0.16), (sx * 0.09, -L)], [0.08, 0.08, 0.075, 0.05], (CX + sx * 0.04, CY - 0.045, 0.98), thick=0.02)
    # ---- the cloister, a curl of flame ----
    curl_wall(u, 'stoneD', 'body', LINE, HWP, 0.0, 0.12, extra=0.035, n=14)
    curl_wall(u, 'woodL', 'body', LINE, HWP, 0.1, [(s, z + 0.05) for s, z in ZE], n=16)
    for k in range(9):
        s = 0.02 + 0.9 * k / 8; w = ease(HWP, s)
        for sd in (-1, 1): u.limb('bark', 'body', LINE.side(s, sd * (w + 0.03), 0.0), LINE.side(s, sd * (w + 0.05), ease(ZE, s) + 0.05), 0.034, 0.024, n=5)
        if k < 8:
            s += 0.45 / 8; w = ease(HWP, s)
            for sd in (-1, 1):
                x, y, _ = LINE.side(s, sd * (w + 0.012))
                if k > 0: h = 0.12 + 0.3 * ease(ZE, s); pane(u, 'body', x, y, 0.16 + h / 2, w=0.1, h=h, facing=LINE.facing(s, sd), sill=None)
    curl_roof(u, ('wineD', 'wine', 'wine', 'red', 'red', 'ember', 'ember', 'amber'), 'body', LINE, HWP, ZE, RS, n=8, s0=1.0, s1=0.0, over=0.06,
              tips=('wine', 'red', 'red', 'ember', 'ember', 'amber', 'amber', 'gold2'), eave=('ember', 'ember', 'ember', 'amber', 'amber', 'amber', 'gold2', 'gold2'), tiplen=0.2, qs=(0.22, 0.64), tipw=0.19)
    top = [(s, ease(ZE, s) + ease(RS, s) + 0.045) for s in (0, 0.2, 0.4, 0.6, 0.8, 1)]
    curl_rail(u, 'gold', 'body', LINE, top, [(0, 0.018), (1, 0.034)], n=14, sides=5)
    for k in range(6):                       # licks of flame along the ridge, growing toward the sanctum
        s = 0.12 + 0.13 * k; p, t, _ = LINE.at(s)
        u.plate(('amber', 'ember')[k % 2], 'body', [(x * (0.8 + 0.12 * k), z * (0.8 + 0.12 * k)) for x, z in LICK], (p.x, p.y, ease(top, s)), rot=(0, 0, math.atan2(t.y, t.x) + math.pi), thick=0.04, bevel=0)
    # its mouth on the circle: a glowing arch
    x, y, _ = LINE.side(0.0, 0)
    lancet_plate(u, 'woodL', 'body', 0.3, 0.17, 0.28, (x - 0.005, y, 0.05), rot=(0, 0, -math.pi / 2), thick=0.04)
    lancet_plate(u, 'glow', 'body', 0.15, 0.09, 0.16, (x - 0.03, y, 0.08), rot=(0, 0, -math.pi / 2), thick=0.03)
    # ---- the sanctum ----
    u.cyl('stoneD', 'body', 0.4, 0.4, 0.1, (PX, PY, 0.05), n=16)
    u.lathe('woodL', 'body', [(0.345, 0.0), (0.325, 0.05), (0.315, 0.46), (0.35, 0.52)], (PX, PY, 0.09), n=16)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        u.limb('bark', 'body', (PX + math.cos(a) * 0.35, PY + math.sin(a) * 0.35, 0.06), (PX + math.cos(a) * 0.345, PY + math.sin(a) * 0.345, 0.62), 0.036, 0.028, n=5)
    for adeg in (0, 45, 90, 135, 225, 315):
        a = math.radians(adeg)
        pane(u, 'body', PX + math.cos(a) * 0.33, PY + math.sin(a) * 0.33, 0.36, w=0.12, h=0.28, facing=a + math.pi / 2, sill=None)
    lancet_plate(u, 'dark', 'body', 0.2, 0.11, 0.25, (PX, PY - 0.335, 0.08), thick=0.04)
    lancet_frame(u, 'gold', 'body', 0.24, 0.13, 0.25, (PX, PY - 0.355, 0.08), width=0.04, thick=0.04)
    u.box('stone', 'body', (0.28, 0.07, 0.06), (PX, PY - 0.385, 0.05), bevel=0)
    leaf_dome(u, 'wine', 'body', 0.36, 0.68, (PX, PY, 0.58), n=16, bulge=0.9)
    for ring, (z, rr, ln, col, cnt, dz) in enumerate(((0.62, 0.35, 0.22, 'amber', 13, -0.35), (0.8, 0.31, 0.27, 'ember', 11, -0.75), (0.98, 0.23, 0.26, 'red', 9, -1.1))):
        blades(u, col, 'body', [((PX + math.cos(a) * rr, PY + math.sin(a) * rr, z + 0.03), (math.cos(a + 0.45), math.sin(a + 0.45), dz), (math.cos(a), math.sin(a), 0.8), ln, 0.15)
                                for a in (2 * math.pi * (k + 0.5 * ring) / cnt for k in range(cnt)) if ring or abs(math.sin(a) + 1) > 0.05])
    sun(u, 'body', (PX, PY - 0.47, 0.64), r=0.09, rays=8)
    u.cyl('gold', 'body', 0.05, 0.03, 0.12, (PX, PY, 1.25), n=8)
    u.lathe('gold', 'body', [(0.03, 0.0), (0.09, 0.05), (0.08, 0.06), (0.0, 0.05)], (PX, PY, 1.28), n=9)
    bigflame(u, 'tipf', (PX, PY, 1.31), 0.34, 0.085)
    for sx, b in ((-1, 'banL'), (1, 'banR')): banner(u, b, (PX + sx * 0.27, PY - 0.335, 0.56), 0.16, 0.34)
    # leaves and a vine on the cloister's front bend
    vine(u, 'body', [LINE.side(0.36, -0.31, 0.05), LINE.side(0.38, -0.3, 0.18), LINE.side(0.35, -0.31, 0.3), LINE.side(0.38, -0.32, 0.42)], r=0.018, leaf=0.1, every=1, seed=4)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'flame': Sc(1 + 0.05 * a, 1 + 0.05 * a, 1 - 0.07 * a), 'fire': Sc(1 - 0.04 * a, 1 - 0.04 * a, 1 + 0.08 * a), 'tipf': Sc(1 - 0.05 * a, 1 - 0.05 * a, 1 + 0.07 * a),
                  'rib': R(0.08 * a, 0, 0.06 * a), 'banL': R(0.1 * a, 0, 0.05 * a), 'banR': R(-0.08 * a, 0, -0.06 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.3)
