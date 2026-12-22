# Ember Range (Humans, Fire, spawns the Ember Archer), on the L shape #./#./#./##: a long shooting lane. Two stone walls with
# slate copings and torches run down three tiles to a great painted target, burning and full of fire arrows, against the round
# archers' tower; a smaller target stands half way. Across the front the archers' lodge: an open shooting shed on posts under a
# slate roof that runs into a half-timbered house, a giant longbow with a flaming arrow on its gable. The brazier where the
# arrows are lit, a barrel of them, longbows on a rack.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from shape import Shape
from bh_parts import HUMAN_PAINT, gable, tower, banner, door, window, timber_face, pennant
from run_parts import wall, roof, rail, gable_end, mark, xf, pane

ID = 'h_fire'
T = Shape(ID)
PAINT = dict(HUMAN_PAINT); PAINT.update({'slateM': ('#2c477c', 'stone'), 'hot': ('#e8842c', 'glow')})
LX = -0.5                    # the lane's middle
TY = 1.5                     # the tower
SY, SH = -1.34, 0.27         # the shed's ridge line and half depth
HX = 0.47                    # the lodge house
BR = (-0.06, -1.76)          # the brazier
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (LX, TY, 1.7)), 'ban': ('body', (LX, 1.1, 1.0)), 'ban2': ('body', (LX, SY - SH - 0.08, 0.5)),
         'fire': ('body', (BR[0], BR[1], 0.4)), 'fire2': ('body', (LX, 0.96, 0.95)), 'bow': ('body', (HX, -1.8, 1.0))}


def flame(u, bone, x, y, z, s=1.0):
    u.ball('glow', bone, 0.06 * s, (x, y, z + 0.03 * s), scale=(1, 1, 1.1), seg=8, rings=6)
    for i, (dx, dy, hh) in enumerate(((0, 0, 0.24), (0.05, 0.02, 0.15), (-0.05, 0.01, 0.17), (0.01, -0.05, 0.14), (-0.02, 0.05, 0.13))):
        u.spike('glow', bone, (x + dx * s, y + dy * s, z), (x + dx * s * 1.5, y + dy * s * 1.5, z + hh * s), 0.045 * s, n=5)


def arrow(u, bone, tip, d, L=0.3, lit=False):
    """An arrow stuck point-first at `tip`, its shaft running back along unit vector d (toward the shooter)."""
    tail = tuple(t + v * L for t, v in zip(tip, d))
    u.limb('wood', bone, tip, tail, 0.013, n=4)
    for k in (-1, 1):
        u.plate('red', bone, [(0, 0), (0.05, 0.0), (0.06, 0.03)], tail, rot=(0, 0, math.atan2(d[1], d[0]) + (0 if k > 0 else math.pi)), thick=0.018, bevel=0)
    if lit: u.ball('glow', bone, 0.022, tip, seg=6, rings=4)


def target(u, x, y, r, tilt=0.25, burning=False):
    # an easel of three legs, the straw butt facing -Y, painted rings
    cz = 0.2 + r
    for sx in (-1, 1): u.limb('woodD', 'body', (x + sx * r * 0.6, y - 0.04, 0.02), (x + sx * r * 0.25, y + 0.03, cz + r * 0.6), 0.016, n=5)
    u.limb('woodD', 'body', (x, y + 0.22, 0.02), (x, y + 0.04, cz + r * 0.4), 0.016, n=5)
    rot = (math.pi / 2 - tilt, 0, 0)
    u.cyl('hay', 'body', r, r, 0.09, (x, y, cz), rot=rot, n=14)
    off = lambda k: (x, y - (0.047 + 0.004 * k) * math.cos(tilt), cz + (0.047 + 0.004 * k) * math.sin(tilt))
    u.cyl('cream', 'body', r * 0.78, r * 0.78, 0.006, off(0), rot=rot, n=14)
    u.cyl('red', 'body', r * 0.56, r * 0.56, 0.006, off(1), rot=rot, n=14)
    u.cyl('cream', 'body', r * 0.36, r * 0.36, 0.006, off(2), rot=rot, n=12)
    u.cyl('gold', 'body', r * 0.16, r * 0.16, 0.008, off(3), rot=rot, n=10)
    u.torus('woodD', 'body', r, 0.016, (x, y, cz), rot=rot, seg=14, rseg=3)
    d = (0.0, -math.cos(tilt) * 0.97, math.sin(tilt) * 0.97 + 0.15)
    for (ax, az) in ((0.05, 0.04), (-0.07, -0.02), (0.02, -0.09), (-0.03, 0.08)):
        arrow(u, 'body', (x + ax * r / 0.2, y - 0.05, cz + az * r / 0.2), d, 0.26, lit=burning)
    return cz


def torch(u, x, y, z):
    u.cyl('iron', 'body', 0.02, 0.045, 0.1, (x, y, z + 0.05), n=6)
    u.ball('hot', 'body', 0.045, (x, y, z + 0.12), seg=6, rings=4)
    u.spike('glow', 'body', (x, y, z + 0.1), (x + 0.01, y, z + 0.27), 0.04, n=5)


def longbow(u, bone, x, y, z, h, r=0.02, string=True):
    """An upright longbow in the XZ plane, belly to +X."""
    pts = [(x + 0.3 * h * (1 - (2 * k / 6 - 1) ** 2), y, z + h * k / 6) for k in range(7)]
    for a, b in zip(pts, pts[1:]): u.limb('wood', bone, a, b, r, n=5)
    if string: u.limb('cream', bone, pts[0], pts[-1], r * 0.4, n=3)


def build(u):
    T.floor(u, 'earth')
    # --- the lane: walls with slate copings down both sides, worn sand between, distance lines ---
    u.box('hay', 'body', (0.36, 1.9, 0.02), (LX, 0.0, 0.035), bevel=0)
    for y in (-0.55, 0.0): u.box('cream', 'body', (0.4, 0.05, 0.02), (LX, y, 0.04), bevel=0)
    for sx in (-1, 1):
        x = LX + sx * 0.31; p = [(x, SY + 0.2), (x, TY - 0.1)]
        wall(u, 'stone', 'body', p, 0.06, 0.0, 0.3, batter=0.015)
        roof(u, 'body', p, 0.06, 0.29, 0.09, over=0.035, t=0.035, courses=1, tile=0.3, mats=('slate', 'slateM'), ends=0)
        rail(u, 'gold', 'body', p, 0.42, r=0.018, n=4)
        for y in (-0.62, 0.0, 0.62):
            u.box('stoneB', 'body', (0.17, 0.17, 0.43), (x, y, 0.215), bevel=0)
            u.box('stoneD', 'body', (0.2, 0.2, 0.05), (x, y, 0.445), bevel=0, seg=1)
            torch(u, x, y, 0.46)
    # --- the archers' tower closes the lane ---
    top = tower(u, 'body', LX, TY, 0.0, 0.31, 1.05, roof_h=0.46, crenel=False, windows=(0.55, -0.55, 1.6, -1.6, math.pi), finial=False)
    u.cyl('stoneB', 'body', 0.3, 0.37, 0.1, (LX, TY, 1.01), n=12)
    pennant(u, 'flag', LX, TY, top - 0.04, top + 0.24, length=0.32)
    banner(u, 'ban', LX, TY - 0.36, 1.08, 0.2, 0.3)
    # --- the great target against an earth butt, a smaller one half way ---
    u.lathe('earth', 'body', [(0.27, 0.0), (0.24, 0.2), (0.17, 0.36), (0.0, 0.45)], (LX, 1.14, 0.0), n=10)
    cz = target(u, LX, 0.98, 0.27, tilt=0.4, burning=True)
    flame(u, 'fire2', LX - 0.02, 1.0, cz + 0.2, 0.95)
    target(u, LX + 0.05, 0.14, 0.17, tilt=0.4, burning=True)
    # --- the shooting shed: a slate roof on posts that runs into the lodge house ---
    zw = 0.5
    p = [(-0.82, SY), (HX, SY)]
    roof(u, 'body', p, SH, zw, 0.26, over=0.08, courses=2, tile=0.32, mats=('slate', 'slateM'), ends=0.07)
    rail(u, 'gold', 'body', [(-0.9, SY), (HX, SY)], zw + 0.31, r=0.026, n=6)
    gable_end(u, 'plaster', 'body', -0.83, SY, zw, SH, 0.26, facing=-math.pi / 2)
    for x in (-0.82, -0.5, -0.16):
        for sy in (-1, 1):
            u.box('woodD', 'body', (0.055, 0.055, zw), (x, SY + sy * (SH - 0.02), zw / 2), bevel=0)
            u.limb('woodD', 'body', (x, SY + sy * (SH - 0.02), 0.34), (x + (0.12 if x < -0.3 else -0.12), SY + sy * (SH - 0.02), zw - 0.01), 0.017, n=4)
    for sy in (-1, 1): u.box('woodD', 'body', (0.92, 0.055, 0.055), (-0.42, SY + sy * (SH - 0.02), zw), bevel=0)
    u.box('stoneD', 'body', (0.76, 0.5, 0.07), (-0.44, SY, 0.035), bevel=0.012, seg=1)
    for k in range(2): longbow(u, 'body', -0.72 + k * 0.22, SY - 0.14, 0.08, 0.36, 0.017)     # bows on their rack in the shed
    u.box('woodD', 'body', (0.62, 0.04, 0.04), (-0.46, SY - 0.1, 0.25), bevel=0)
    n = 7                                                                  # a striped team awning along the shed's front
    for k in range(n):
        cl, wd = 'team' if k % 2 == 0 else 'cream', 0.98 / n
        cx = -0.88 + (k + 0.5) * wd
        u.box(cl, 'ban2', (wd + 0.002, 0.2, 0.026), (cx, SY - SH - 0.1, zw - 0.03), rot=(0.5, 0, 0), bevel=0)
        u.plate(cl, 'ban2', [(-wd / 2, 0), (wd / 2, 0), (0, -0.08)], (cx, SY - SH - 0.185, zw - 0.07), thick=0.022, bevel=0)
    # --- the lodge house, its gable to the front ---
    y0, y1 = -1.76, -1.12; hy = (y0 + y1) / 2; w = 0.64
    u.box('stoneD', 'body', (w + 0.08, y1 - y0 + 0.08, 0.14), (HX, hy, 0.07), bevel=0.02, seg=1)
    u.box('stone', 'body', (w, y1 - y0, 0.22), (HX, hy, 0.2), bevel=0.012, seg=1)
    u.box('plaster', 'body', (w, y1 - y0, 0.34), (HX, hy, 0.44), bevel=0, seg=1)
    m = mark(u); timber_face(u, 'body', -w / 2 + 0.02, w / 2 - 0.02, 0, 0.3, 0.62, posts=2, brace=True); xf(u, m, 0, (HX, y0, 0))
    m = mark(u); timber_face(u, 'body', -0.3, 0.3, 0, 0.3, 0.62, posts=3); xf(u, m, math.pi / 2, (HX + w / 2, hy, 0))
    m = mark(u); timber_face(u, 'body', -w / 2 + 0.02, w / 2 - 0.02, 0, 0.3, 0.62, posts=3); xf(u, m, math.pi, (HX, y1, 0))
    gable(u, 'body', HX, hy, 0.62, w, y1 - y0, 0.42, axis='Y', over=0.06)
    door(u, 'body', HX, y0 - 0.005, 0.03, 0.2, 0.36)
    for sx in (-1, 1): window(u, 'body', HX + sx * 0.21, y0 - 0.01, 0.42, w=0.09, h=0.13, frame='woodD')
    pane(u, 'body', HX + w / 2 + 0.01, hy + 0.13, 0.42, w=0.1, h=0.14, facing=math.pi / 2, sill='woodD')
    for sx in (-1, 1): pane(u, 'body', HX + sx * 0.14, y1 + 0.01, 0.42, w=0.1, h=0.14, facing=math.pi, sill='woodD')
    u.box('stoneB', 'body', (0.13, 0.13, 0.5), (HX + 0.18, y1 - 0.16, 0.95), bevel=0.012, seg=1)
    u.box('stoneD', 'body', (0.17, 0.17, 0.05), (HX + 0.18, y1 - 0.16, 1.2), bevel=0, seg=1)
    u.box('hot', 'body', (0.09, 0.09, 0.02), (HX + 0.18, y1 - 0.16, 1.23), bevel=0)
    # the giant longbow on the gable, a flaming arrow nocked and aimed up
    by = y0 - 0.12; bz = 0.78
    pts = [(0.36 * t, 0.25 * (1 - t * t)) for t in (k / 4 - 1 for k in range(9))]
    for a, b in zip(pts, pts[1:]): u.limb('wood', 'bow', (HX + a[0], by, bz + a[1]), (HX + b[0], by, bz + b[1]), 0.034 if abs(a[0] + b[0]) < 0.5 else 0.026, n=6)
    for sx in (-1, 1):
        u.ball('gold', 'bow', 0.038, (HX + sx * 0.36, by, bz), seg=6, rings=4)
        u.limb('cream', 'bow', (HX + sx * 0.36, by, bz), (HX, by, bz - 0.08), 0.011, n=4)
    u.cyl('red', 'bow', 0.045, 0.045, 0.1, (HX, by, bz + 0.25), rot=(0, math.pi / 2, 0), n=6)
    u.limb('wood', 'bow', (HX, by - 0.02, bz - 0.1), (HX, by - 0.02, bz + 0.44), 0.018, n=5)
    for sx in (-1, 1): u.plate('red', 'bow', [(0, 0), (sx * 0.07, -0.04), (sx * 0.07, 0.07), (0, 0.11)], (HX, by - 0.02, bz - 0.1), thick=0.018, bevel=0)
    flame(u, 'bow', HX, by - 0.02, bz + 0.42, 0.95)
    # --- the great brazier at the shooting line, a barrel of lit arrows, straw ---
    bx, by = BR
    u.cyl('stoneD', 'body', 0.13, 0.11, 0.07, (bx, by, 0.035), n=8)
    u.cyl('stone', 'body', 0.07, 0.085, 0.25, (bx, by, 0.19), n=8)
    u.lathe('iron', 'body', [(0.05, 0.0), (0.11, 0.03), (0.15, 0.1), (0.13, 0.11), (0.0, 0.1)], (bx, by, 0.3), n=10)
    u.cyl('gold', 'body', 0.158, 0.158, 0.025, (bx, by, 0.4), n=10)
    flame(u, 'fire', bx, by, 0.4, 1.35)
    qx, qy = -0.36, -1.8
    u.cyl('wood', 'body', 0.075, 0.085, 0.2, (qx, qy, 0.1), n=8)
    for z in (0.05, 0.16): u.cyl('iron', 'body', 0.088, 0.088, 0.022, (qx, qy, z), n=8)
    for k in range(5):
        a = k * 1.25; t = (qx + math.cos(a) * 0.09, qy + math.sin(a) * 0.07, 0.42)
        u.limb('wood', 'body', (qx + math.cos(a) * 0.03, qy + math.sin(a) * 0.03, 0.18), t, 0.011, n=4)
        u.ball('hot', 'body', 0.03, t, seg=5, rings=4)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        s = 1 + 0.08 * a
        u.key(f, {'flag': R(0, 0, 0.18 * a), 'ban': R(0.06 * a, 0, 0), 'ban2': R(-0.05 * a, 0, 0),
                  'fire': {'s': (1 - 0.04 * a, 1 - 0.04 * a, s), 'r': (0, 0, 0.1 * a)},
                  'fire2': {'s': (1, 1, 1 - 0.08 * a)}})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=5.4)
