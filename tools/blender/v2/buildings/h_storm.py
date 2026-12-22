# Thunderhoof Stables (Humans, Storm, spawns the Thunder Rider), on the horseshoe #.#/###: one long timber stable bent into a
# horseshoe round a yard that opens to the back, its slate roof running round the bend under a steel ridge studded with
# nails like a shoe. A hayloft gable with the storm-bolt horseshoe over the big doors, a barded warhorse looking out of the
# stall on each side under a team awning, a lightning rod with a copper coil on each heel, lances, a trough and hay.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from bh_parts import HUMAN_PAINT, gable, door, window, banner
from run_parts import wall, roof, rail, gable_end, prism, off, mark, xf

ID = 'h_storm'
T = Shape(ID)
PAINT = dict(HUMAN_PAINT)
PAINT.update({'horse': ('#6a4630', 'leather'), 'horse2': ('#8d8378', 'leather'), 'mane': ('#2a1d16', 'fur'), 'water': ('#3c6f9a', 'metal'),
              'purple': ('#6b4a9a', 'fabric'), 'copper': ('#b86a3a', 'gold'), 'slateM': ('#2c477c', 'stone')})
# the line the ridge follows: heel, bend, front, bend, heel
Y0, HW, ZW, RISE = -0.44, 0.27, 0.42, 0.34
PATH = [(-0.98, 0.84), (-0.98, -0.12), (-0.68, Y0), (0.68, Y0), (0.98, -0.12), (0.98, 0.84)]
FY = Y0 - HW                 # the front wall's face
HX = 0.57                    # the two horses' stalls
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'head': ('body', (HX, FY + 0.05, 0.4)), 'head2': ('body', (-HX, FY + 0.05, 0.4)),
         'pen1': ('body', (1.06, -0.76, 1.02)), 'pen2': ('body', (1.3, -0.56, 0.94)), 'rods': ('body', (0, 0.6, 0.8))}   # rods, pen: lod.py keeps these thin parts whole

BOLT = [(0.0, 0.0), (0.04, 0.0), (0.012, 0.055), (0.045, 0.055), (-0.025, 0.15), (-0.002, 0.08), (-0.035, 0.08)]


def bolt(u, bone, loc, s=1.0, rot=(0, 0, 0), thick=0.014):
    u.plate('glow', bone, [((x - 0.005) * s, z * s) for x, z in BOLT], loc, rot=rot, thick=thick, bevel=0)


def warhorse(u, b, hx, y0, coat, side):
    """A barded warhorse looking out of its stall: steel chamfron with a spike, red bridle, purple plume."""
    u.limb(coat, b, (hx, y0 + 0.08, 0.27), (hx, y0 - 0.08, 0.42), 0.085, 0.066, n=8)
    hb, ht = (hx, y0 - 0.08, 0.45), (hx + side * 0.03, y0 - 0.2, 0.31)
    u.limb(coat, b, hb, ht, 0.064, 0.046, n=8)
    u.ball(coat, b, 0.067, hb, scale=(0.9, 1.0, 0.95), seg=8, rings=6)
    u.ball('mane', b, 0.05, ht, scale=(0.95, 1.05, 0.9), seg=8, rings=5)
    th = math.atan2(hb[2] - ht[2], hb[1] - ht[1])
    mid = ((hb[0] + ht[0]) / 2, (hb[1] + ht[1]) / 2 - 0.045, (hb[2] + ht[2]) / 2 + 0.035)
    u.box('steel', b, (0.05, 0.15, 0.03), mid, rot=(th, 0, 0), bevel=0.008, seg=1)
    u.box('gold', b, (0.1, 0.024, 0.032), (mid[0], mid[1] + 0.045, mid[2] + 0.05), rot=(th, 0, 0), bevel=0, seg=1)
    u.spike('steel', b, (hx, y0 - 0.12, 0.47), (hx, y0 - 0.2, 0.55), 0.02, n=5)
    for sx in (-1, 1):
        u.spike(coat, b, (hx + sx * 0.034, y0 - 0.06, 0.49), (hx + sx * 0.055, y0 - 0.05, 0.58), 0.022, n=4)
        u.limb('red', b, (ht[0] + sx * 0.045, ht[1] + 0.01, ht[2] + 0.02), (hx + sx * 0.062, y0 - 0.02, 0.4), 0.01, n=4)
    u.plate('purple', b, [(-0.03, 0), (0.03, 0), (0.0, 0.15)], (hx, y0 - 0.05, 0.5), rot=(0.4, 0, 0), thick=0.022, bevel=0)
    for k in range(3):
        u.plate('mane', b, [(0, 0), (0.06, 0.0), (0.015, 0.08)], (hx, y0 + 0.02 - k * 0.04, 0.4 + k * 0.03), rot=(0, 0, math.pi / 2), thick=0.026, bevel=0)


def stall(u, x, y, sx, horse=None, bone=None, facing=0.0, w=0.32, sigil=True):
    """A stall front on a wall face: posts, a half door with a cross brace, the dark opening or a closed upper leaf."""
    bv = 0.01 if horse else 0
    m = mark(u)
    for e in (-1, 1): u.box('woodD', 'body', (0.045, 0.05, 0.36 if not horse else 0.6), (e * (w / 2 + 0.01), -0.02, 0.2 if not horse else 0.32), bevel=bv, seg=1)
    u.box('wood', 'body', (w, 0.03, 0.2), (0, -0.02, 0.15), bevel=bv, seg=1)
    u.limb('woodD', 'body', (-w / 2 + 0.02, -0.04, 0.07), (w / 2 - 0.02, -0.04, 0.23), 0.014, n=4)
    u.box('steel', 'body', (w, 0.02, 0.022), (0, -0.038, 0.235), bevel=0, seg=1)
    if not horse:
        u.box('woodD', 'body', (w, 0.03, 0.14), (0, -0.015, 0.32), bevel=0)
        if sigil: bolt(u, 'body', (0, -0.035, 0.265), 0.75)
    xf(u, m, facing, (x, y, 0))
    if horse:
        m = mark(u); warhorse(u, bone, x, y, horse, sx); xf(u, m, 0, (0, 0.05, 0.12), (x, y + 0.05, 0.3), 1.15)


def rod(u, x, y, z, top):
    """A lightning rod: iron mast, copper coil, forks, a glowing orb and bolt."""
    u.cyl('iron', 'rods', 0.05, 0.03, 0.06, (x, y, z), n=8)
    u.limb('iron', 'rods', (x, y, z), (x, y, top), 0.016, n=6)
    prof = [(0.02, 0.0)] + [q for k in range(3) for q in ((0.062, 0.03 + k * 0.075), (0.028, 0.065 + k * 0.075))]
    u.lathe('copper', 'rods', prof, (x, y, z + 0.03), n=9)
    u.ball('glow', 'rods', 0.05, (x, y, top + 0.02), seg=8, rings=6)
    for a in (0.3, 0.3 + math.pi * 2 / 3, 0.3 + math.pi * 4 / 3):
        u.spike('iron', 'rods', (x, y, top - 0.12), (x + math.cos(a) * 0.1, y + math.sin(a) * 0.1, top - 0.02), 0.014, n=4)
    bolt(u, 'rods', (x + 0.02, y - 0.03, top - 0.2), 1.0)


def build(u):
    T.floor(u, 'earth')
    # --- the horseshoe: a stone footing, plank walls, and the slate roof running round it ---
    wall(u, 'stoneD', 'body', PATH, HW + 0.02, 0.0, 0.11, batter=0.015)
    wall(u, 'wood', 'body', PATH, HW, 0.1, ZW)
    for d in (-1, 1): rail(u, 'woodD', 'body', off(PATH, d * (HW + 0.005)), ZW - 0.02, r=0.026, n=4)
    for d in (-1, 1):
        for (x, y) in off(PATH, d * HW): u.box('woodD', 'body', (0.055, 0.055, ZW - 0.06), (x, y, ZW / 2 - 0.03), bevel=0, seg=1)
    roof(u, 'body', PATH, HW, ZW, RISE, over=0.09, courses=3, tile=0.34, mats=('slate', 'slateM'))
    # a steel ridge with square nails: the shoe itself, seen from above
    zr = ZW + RISE + 0.055
    wall(u, 'steel', 'body', [(PATH[0][0], 0.9)] + PATH[1:-1] + [(PATH[-1][0], 0.9)], 0.05, zr - 0.05, zr, bevel=0.012)
    for (x, y) in [(s * 0.98, yy) for s in (-1, 1) for yy in (0.66, 0.38, 0.1)] + [(s * 0.83, -0.28) for s in (-1, 1)] + [(s * 0.5, Y0) for s in (-1, 1)]:
        u.box('gold', 'body', (0.04, 0.04, 0.03), (x, y, zr + 0.008), rot=(0, 0, math.pi / 4), bevel=0, seg=1)
    # --- the hayloft gable over the big doors ---
    gw, gy0 = 0.52, FY - 0.07
    u.box('stoneD', 'body', (gw + 0.06, 0.2, 0.12), (0, gy0 + 0.1, 0.06), bevel=0.02, seg=1)
    u.box('wood', 'body', (gw, 0.3, 0.6), (0, gy0 + 0.15, 0.3), bevel=0.012, seg=1)
    u.box('plaster', 'body', (gw - 0.02, 0.29, 0.2), (0, gy0 + 0.145, 0.65), bevel=0, seg=1)
    for sx in (-1, 1): u.box('woodD', 'body', (0.055, 0.06, 0.72), (sx * gw / 2, gy0, 0.36), bevel=0.008, seg=1)
    u.box('woodD', 'body', (gw + 0.06, 0.05, 0.05), (0, gy0 - 0.01, 0.55), bevel=0.008, seg=1)
    gable(u, 'body', 0, Y0 - 0.1, 0.74, gw, 2 * (Y0 - 0.1 - gy0), 0.36, axis='Y', over=0.06, end='plaster')
    for sx in (-1, 1):       # double cart doors with iron straps
        u.box('woodD', 'body', (0.17, 0.03, 0.4), (sx * 0.09, gy0 - 0.01, 0.23), bevel=0.01, seg=1)
        for z in (0.12, 0.34): u.box('iron', 'body', (0.16, 0.015, 0.026), (sx * 0.09, gy0 - 0.028, z), bevel=0, seg=1)
        u.limb('wood', 'body', (sx * 0.02, gy0 - 0.03, 0.06), (sx * 0.16, gy0 - 0.03, 0.4), 0.014, n=4)
    # the storm-bolt horseshoe
    m = mark(u)
    arc = [(0.115 * math.cos(math.radians(a)), 0.13 * math.sin(math.radians(a))) for a in range(-60, 241, 25)]
    wall(u, 'steel', 'body', arc, 0.026, 0.0, 0.035)
    for k in (1, 3, 5, 7, 9, 11): u.box('iron', 'body', (0.02, 0.02, 0.02), (*arc[k], 0.035), bevel=0)
    xf(u, m, 0, (0, gy0 - 0.03, 0.69), tilt=(math.pi / 2, 0))
    bolt(u, 'body', (0.0, gy0 - 0.045, 0.6), 1.2, thick=0.024)
    # loft door, hoist and hay above
    u.box('woodD', 'body', (0.13, 0.03, 0.12), (0, gy0 - 0.005, 0.91), bevel=0.008, seg=1)
    u.box('hay', 'body', (0.12, 0.08, 0.05), (0, gy0 - 0.03, 0.87), bevel=0.018, seg=1)
    u.box('woodD', 'body', (0.045, 0.24, 0.045), (0, gy0 - 0.04, 1.01), bevel=0.008, seg=1)
    # --- the front stalls with their horses, team awnings over them ---
    by = FY - 0.06
    for sx in (-1, 1):       # each horse has its own bay, tall enough to look out under the eaves
        u.box('stoneD', 'body', (0.46, 0.2, 0.1), (sx * HX, by + 0.09, 0.05), bevel=0.015, seg=1)
        u.box('mane', 'body', (0.36, 0.3, 0.36), (sx * HX, by + 0.165, 0.48), bevel=0)
        for e in (-1, 1): u.box('wood', 'body', (0.055, 0.34, 0.62), (sx * HX + e * 0.2, by + 0.15, 0.35), bevel=0.008, seg=1)
        u.box('woodD', 'body', (0.46, 0.05, 0.05), (sx * HX, by - 0.005, 0.66), bevel=0.008, seg=1)
    stall(u, HX, by, -1, 'horse', 'head')
    stall(u, -HX, by, 1, 'horse2', 'head2')
    for sx in (-1, 1):
        n = 5; w = 0.52; x0 = sx * HX - w / 2
        for k in range(n):
            cl, cx = 'team' if k % 2 == 0 else 'cream', x0 + (k + 0.5) * w / n
            u.box(cl, 'body', (w / n + 0.002, 0.42, 0.03), (cx, by + 0.12, 0.76), rot=(0.3, 0, 0), bevel=0)
            u.plate(cl, 'body', [(-w / n / 2, 0), (w / n / 2, 0), (0, -0.075)], (cx, by - 0.075, 0.71), thick=0.024, bevel=0)
    # --- the bends: closed doors, a lantern ---
    for sx in (-1, 1):
        a, b = off(PATH, -(HW))[1 if sx < 0 else 4], off(PATH, -(HW))[2 if sx < 0 else 3]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        window(u, 'body', mx, my, 0.24, w=0.11, h=0.15, facing=math.atan2(b[1] - a[1], b[0] - a[0]), frame='woodD')
    # --- the wings: stall doors outside and round the yard ---
    for sx in (-1, 1):
        for y in (0.56, 0.14): stall(u, sx * (0.98 + HW), y, sx, facing=sx * math.pi / 2, w=0.28)
        for y in (0.6, 0.2): stall(u, sx * (0.98 - HW), y, sx, facing=-sx * math.pi / 2, w=0.26, sigil=False)
        gable_end(u, 'plaster', 'body', sx * 0.98, 0.83, ZW, HW, RISE, facing=math.pi)
        for z, w in ((ZW, 2 * HW + 0.04), (ZW + 0.15, 0.32)): u.box('woodD', 'body', (w, 0.04, 0.04), (sx * 0.98, 0.86, z), bevel=0.006, seg=1)
        door(u, 'body', sx * 0.98, 0.85, 0.02, 0.22, 0.34, facing=math.pi, frame='woodD')
        rod(u, sx * 0.98, 0.6, zr, 1.36)
    u.box('stoneD', 'body', (0.5, 0.05, 0.1), (0, -0.13, 0.05), bevel=0.01, seg=1)
    # --- the front yard: trough, hay, lances, saddles ---
    u.box('wood', 'body', (0.3, 0.12, 0.1), (0.72, -0.84, 0.07), bevel=0.012, seg=1)
    u.box('water', 'body', (0.26, 0.085, 0.02), (0.72, -0.84, 0.116), bevel=0)
    for sx in (-1, 1): u.box('iron', 'body', (0.024, 0.13, 0.11), (0.72 + sx * 0.1, -0.84, 0.07), bevel=0, seg=1)
    u.box('hay', 'body', (0.17, 0.12, 0.11), (-0.34, -0.85, 0.08), rot=(0, 0, 0.15), bevel=0.022, seg=1)
    u.box('hay', 'body', (0.17, 0.12, 0.11), (-0.66, -0.83, 0.08), rot=(0, 0, -0.1), bevel=0.022, seg=1)
    u.box('hay', 'body', (0.16, 0.11, 0.1), (-0.9, -0.8, 0.08), rot=(0, 0, 0.08), bevel=0.022, seg=1)
    for x, z in ((-0.36, 0.08), (-0.66, 0.08), (-0.9, 0.08)): u.box('rope', 'body', (0.02, 0.126, 0.116), (x, -0.835, z), rot=(0, 0, 0.1), bevel=0)
    for (x, y, h, bn) in ((1.06, -0.76, 1.02, 'pen1'), (1.3, -0.56, 0.94, 'pen2')):
        u.limb('wood', bn, (x + 0.02, y - 0.03, 0.0), (x, y, h), 0.02, n=5)
        u.cyl('steel', bn, 0.036, 0.016, 0.09, (x + 0.015, y - 0.02, 0.32), n=6)
        u.spike('steel', bn, (x, y, h), (x, y, h + 0.14), 0.028, n=4)
        u.plate('team', bn, [(0, 0), (0.0, -0.17), (0.3, -0.06)], (x, y, h - 0.02), rot=(0, 0, 2.6), thick=0.02)
    u.limb('woodD', 'body', (1.03, -0.78, 0.4), (1.37, -0.5, 0.4), 0.02, n=5)
    for (x, y) in ((1.03, -0.78), (1.37, -0.5)): u.limb('woodD', 'body', (x, y, 0), (x, y, 0.44), 0.024, n=5)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'head': R(0.05 * (1 if f == 24 else 0) - 0.04 * a, 0, 0.06 * a), 'head2': R(0.05 * a, 0, -0.08 * a),
                  'pen1': R(0, 0, 0.15 * a), 'pen2': R(0, 0, -0.12 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=3.9)
