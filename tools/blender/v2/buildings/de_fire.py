# Brimstone Altar (Demons, Fire, aura: the blood pact, more damage for less health), on its shape ('.#.', '###'): a red-rock
# altar with a basin of molten brimstone and a column of fire stands high on the back tile; its gold-edged obsidian step
# runs out over the three front tiles, lava pouring down the middle stair into a pact circle. On the two arms of the step
# great bone horns curl up and in toward the fire, sacrificial chains hanging from their tips, with fire bowls and skulls
# at their feet: from the front the whole altar is a horned head with a burning crown.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn_tip, tusk, crack, flame, brazier
from run_parts import prism
from shape import Shape, rings_out
from mathutils import Vector, Matrix

ID = 'de_fire'
T = Shape(ID)
PAINT = dict(DEMON_PAINT)
AX, AY = T.at(1, 0)[0], T.at(1, 0)[1] - 0.02   # the altar
FY = T.at(1, 1)[1]                              # the middle line of the front tiles
S1, S2 = 0.2, 0.34                              # the tops of the two steps
AT = 0.86                                       # the top of the altar block
HN = lambda sx: ((sx * 1.12, FY + 0.12, 0.5), (sx * 0.55, 0.1, 1.0), (0, sx, 0), 1.35, -2.15)
TIPS = {sx: horn_tip(*HN(sx)[:4], curl=HN(sx)[4], n=9) for sx in (-1, 1)}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'fire': ('body', (AX, AY, AT + 0.1)), 'fire_R': ('body', (-0.62, FY - 0.24, 0.55)), 'fire_L': ('body', (0.62, FY - 0.24, 0.55)),
         'chain_R': ('body', TIPS[-1]), 'chain_L': ('body', TIPS[1]), 'cloth': ('body', (AX, AY - 0.34, AT - 0.04))}


def tee(i, cut=0.0):
    """The outline of the whole shape, i inside its edges, its outer corners cut off."""
    x0, x1, y0, y1, ym, xs = -1.5 + i, 1.5 - i, -1.0 + i, 1.0 - i, 0.0 - i, 0.5 - i
    c = cut
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, ym - c), (x1 - c, ym), (xs, ym), (xs, y1 - c), (xs - c, y1), (-xs + c, y1), (-xs, y1 - c), (-xs, ym), (x0 + c, ym), (x0, ym - c), (x0, y0 + c)]


def bend(sx):
    """The joints of the horn on that side, foot first."""
    p, d, ax, ln, cu = HN(sx); p, d = Vector(p), Vector(d).normalized(); out = [tuple(p)]
    for i in range(9):
        p = p + d * ln / 9; out.append(tuple(p)); d = (Matrix.Rotation(cu / 9, 3, Vector(ax)) @ d).normalized()
    return out


def build(u):
    rings_out(u)
    # ---- the step: two gold-edged tiers that follow the shape ----
    prism(u, 'rockD', 'body', tee(0.09, 0.1), 0.0, S1 - 0.03)
    prism(u, 'gold', 'body', tee(0.085, 0.1), S1 - 0.05, S1 - 0.015)
    prism(u, 'obsD', 'body', tee(0.095, 0.1), S1 - 0.03, S1)
    prism(u, 'rock', 'body', tee(0.2, 0.08), S1 - 0.02, S2 - 0.03)
    prism(u, 'gold', 'body', tee(0.193, 0.08), S2 - 0.045, S2 - 0.015)
    prism(u, 'obs', 'body', tee(0.205, 0.08), S2 - 0.03, S2)
    # ---- the middle stair from the pact circle up to the altar ----
    for k, (y1, h) in enumerate(((-0.34, 0.46), (-0.18, 0.58), (-0.02, 0.7))):   # a team-cloth runner over the treads
        u.box('rock' if k % 2 else 'rockD', 'body', (0.62 - k * 0.04, 0.3 - y1, h - S2 + 0.06), (AX, (y1 + 0.3) / 2, (h + S2 - 0.06) / 2), bevel=0.0)
        u.box('obs', 'body', (0.66 - k * 0.04, 0.3 - y1 + 0.03, 0.035), (AX, (y1 + 0.3) / 2 - 0.01, h), bevel=0.0)
        u.box('team', 'body', (0.44, 0.18, 0.025), (AX, y1 + 0.075, h + 0.012), bevel=0.0)
        u.box('team', 'body', (0.44, 0.025, 0.12), (AX, y1 - 0.018, h - 0.04), bevel=0.0)
        u.box('glow', 'body', (0.14, 0.05, 0.14 if k else 0.15), (AX, y1 - 0.02, h - 0.045), bevel=0.0)          # lava over the risers
        u.box('glow', 'body', (0.14, 0.17, 0.02), (AX, y1 + 0.07, h + 0.03), bevel=0.0)
    # ---- the pact circle in the front tile, lava running into it ----
    py = FY - 0.1
    u.cyl('gold', 'body', 0.29, 0.29, 0.03, (AX, py, S2 + 0.005), n=16, smooth=False)
    u.cyl('obsD', 'body', 0.26, 0.26, 0.03, (AX, py, S2 + 0.012), n=16, smooth=False)
    u.torus('glow', 'body', 0.215, 0.022, (AX, py, S2 + 0.028), seg=16, rseg=4)
    prism(u, 'glow', 'body', [(AX + x, py + y) for x, y in ((0, 0.2), (0.06, 0.08), (0.095, -0.02), (0.07, -0.1), (0, -0.135), (-0.07, -0.1), (-0.095, -0.02), (-0.06, 0.08))], S2 + 0.02, S2 + 0.04)   # a drop of blood
    prism(u, 'obsD', 'body', [(AX + x, py + y) for x, y in ((0, 0.05), (0.04, -0.03), (0, -0.09), (-0.04, -0.03))], S2 + 0.03, S2 + 0.05)
    # ---- the altar ----
    u.box('rockD', 'body', (0.74, 0.66, 0.2), (AX, AY, S2 + 0.08), taper=(0.92, 0.92), bevel=0.02, seg=1)
    u.box('rock', 'body', (0.58, 0.52, AT - 0.5), (AX, AY, 0.48 + (AT - 0.5) / 2), taper=(1.14, 1.14), bevel=0.02, seg=1)
    u.box('gold', 'body', (0.72, 0.65, 0.06), (AX, AY, AT - 0.01), bevel=0.012, seg=1)
    u.lathe('obsD', 'body', [(0.25, 0), (0.33, 0.05), (0.35, 0.14), (0.31, 0.15), (0.25, 0.09)], (AX, AY, AT), n=12, smooth=False)
    u.cyl('glow', 'body', 0.27, 0.27, 0.03, (AX, AY, AT + 0.1), n=12)
    for k in range(10):
        a = (k + 0.5) / 10 * 2 * math.pi
        b = (AX + math.cos(a) * 0.335, AY + math.sin(a) * 0.335, AT + 0.13)
        u.spike('horn', 'body', b, (AX + math.cos(a) * 0.44, AY + math.sin(a) * 0.44, AT + 0.3), 0.045, 5)
    for sx in (-1, 1):
        for sy in (-1, 1):                                   # clawed corner posts
            x, y = AX + sx * 0.32, AY + sy * 0.28
            u.box('obs', 'body', (0.12, 0.12, 0.52), (x, y, S2 + 0.24), taper=(0.75, 0.75), rot=(0, sx * 0.06, 0), bevel=0.0)
            u.ball('gold', 'body', 0.055, (x + sx * 0.02, y, S2 + 0.53), seg=6, rings=4)
        for dy, ln in ((-0.12, 0.3), (0.1, 0.2)):            # lava down the sides and the back
            u.box('glow', 'body', (0.04, 0.07, ln), (AX + sx * 0.355, AY + dy, AT - ln / 2 + 0.03), bevel=0.0)
        u.box('glow', 'body', (0.07, 0.04, 0.3 + 0.08 * sx), (AX + sx * 0.12, AY + 0.32, AT - 0.13), bevel=0.0)
        u.box('glow', 'body', (0.06, 0.04, 0.16), (AX + sx * 0.27, AY - 0.325, AT - 0.05), bevel=0.0)
    # the column of fire
    for dx, dy, s in ((0, 0, 3.2), (-0.13, 0.05, 2.0), (0.14, -0.02, 2.2), (0.0, 0.14, 1.9)): flame(u, 'fire', (AX + dx, AY + dy, AT + 0.09), s)
    u.lathe('glow', 'fire', [(0.0, 0), (0.12, 0.08), (0.135, 0.26), (0.08, 0.5), (0.0, 0.78)], (AX, AY, AT + 0.1), n=8)
    # ---- the team altar cloth with the pact sigil ----
    u.plate('team', 'cloth', [(-0.2, 0), (0.2, 0), (0.2, -0.3), (0.11, -0.23), (0.0, -0.33), (-0.11, -0.23), (-0.2, -0.3)], (AX, AY - 0.345, AT - 0.01), rot=(-0.05, 0, 0), thick=0.03)
    u.torus('gold', 'cloth', 0.075, 0.016, (AX, AY - 0.365, AT - 0.13), rot=(math.pi / 2, 0, 0), seg=12, rseg=4)
    u.plate('glow', 'cloth', [(-0.045, 0.02), (0, 0.06), (0.045, 0.02), (0, -0.07)], (AX, AY - 0.367, AT - 0.13), thick=0.02, bevel=0.0)
    # ---- the arms: a horned pylon on each, a great horn curling in over the step ----
    for sx, cb, fb in ((-1, 'chain_R', 'fire_R'), (1, 'chain_L', 'fire_L')):
        x = sx * 1.1; y = FY + 0.12
        u.cyl('rockD', 'body', 0.33, 0.27, 0.16, (x, y, S2 + 0.07), n=8, smooth=False)
        u.cyl('obs', 'body', 0.25, 0.2, 0.18, (x + sx * 0.01, y, S2 + 0.2), n=8, smooth=False)
        u.cyl('gold', 'body', 0.215, 0.225, 0.06, (x + sx * 0.02, y, S2 + 0.29), n=8, smooth=False, rot=(0, sx * 0.25, 0))
        hb, hd, ax, ln, cu = HN(sx)
        tusk(u, 'bone', 'body', hb, hd, ax, ln * 1.03, 0.185, curl=cu, n=13, sides=8, ridge=0.1)
        tip = TIPS[sx]
        for i in (2, 3):                                      # iron bands round its foot
            p, q = bend(sx)[i], bend(sx)[i + 1]
            u.limb('iron', 'body', p, tuple(p[k] + (q[k] - p[k]) * 0.35 for k in range(3)), 0.2 * (1 - i / 9) + 0.045, n=8)
        for i in (4, 5):                                      # and a thorn or two down its back
            p = bend(sx)[i]
            u.spike('horn', 'body', (p[0] + sx * 0.05, p[1], p[2] + 0.04), (p[0] + sx * 0.17, p[1], p[2] + 0.2), 0.045, 5)
        # the chain from its tip, a hook on the end
        z = tip[2] + 0.02
        for k in range(4):
            u.torus('iron', cb, 0.042, 0.016, (tip[0], tip[1], z - 0.04), rot=(math.pi / 2, 0, (k % 2) * math.pi / 2), seg=6, rseg=4)
            z -= 0.066
        u.torus('iron', cb, 0.065, 0.02, (tip[0], tip[1], z - 0.05), rot=(math.pi / 2, 0, 0), arc=0.65, seg=10, rseg=4)
        # a fire bowl at the inside corner and skulls heaped against the pylon
        bx, by = sx * 0.62, FY - 0.24
        u.cyl('rockD', 'body', 0.1, 0.07, 0.14, (bx, by, S2 + 0.06), n=6, smooth=False)
        u.lathe('iron', 'body', [(0.05, 0), (0.12, 0.04), (0.15, 0.11), (0.12, 0.115)], (bx, by, S2 + 0.11), n=8)
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            u.spike('iron', 'body', (bx + math.cos(a) * 0.13, by + math.sin(a) * 0.13, S2 + 0.2), (bx + math.cos(a) * 0.19, by + math.sin(a) * 0.19, S2 + 0.32), 0.028, 4)
        u.cyl('glow', 'body', 0.115, 0.115, 0.02, (bx, by, S2 + 0.215), n=8)
        flame(u, fb, (bx, by, S2 + 0.2), 1.3)
        for k, (dx, dy, dz) in enumerate(((0.05, -0.32, 0.05), (0.18, -0.29, 0.05), (0.11, -0.31, 0.13))):
            p = (sx * (1.0 + dx), FY + dy + 0.02, S2 + dz)
            u.ball('bone', 'body', 0.065, p, scale=(1, 1.05, 0.92), seg=8, rings=5)
            u.box('bone', 'body', (0.07, 0.05, 0.04), (p[0], p[1] - 0.035, p[2] - 0.045), bevel=0.0)
            for e in (-1, 1): u.box('obsD', 'body', (0.026, 0.02, 0.028), (p[0] + e * 0.025, p[1] - 0.06, p[2]), bevel=0.0)
        # molten cracks in the front and side faces of the step
        crack(u, 'body', [(sx * 0.42, -0.915, 0.04), (sx * 0.56, -0.915, 0.12), (sx * 0.7, -0.915, 0.06), (sx * 0.86, -0.915, 0.13)], w=0.03)
        crack(u, 'body', [(sx * 1.415, -0.75, 0.04), (sx * 1.415, -0.58, 0.12), (sx * 1.415, -0.42, 0.05), (sx * 1.415, -0.28, 0.12)], w=0.03)
        crack(u, 'body', [(sx * 0.415, 0.2, 0.05), (sx * 0.415, 0.42, 0.13), (sx * 0.415, 0.6, 0.05), (sx * 0.415, 0.75, 0.12)], w=0.03)
        # thorns along the outer edge of the step
        u.spike('horn', 'body', (sx * 1.3, -0.78, S1), (sx * 1.38, -0.84, S1 + 0.24), 0.045, 5)
        u.spike('horn', 'body', (sx * 0.36, 0.86, S1), (sx * 0.42, 0.92, S1 + 0.34), 0.05, 5)
    # the sacrificial dagger driven into the pact circle's edge
    dx, dy = AX + 0.3, py - 0.12
    u.limb('iron', 'body', (dx, dy, S2), (dx + 0.05, dy, S2 + 0.22), 0.02, 0.045, n=4)
    u.box('gold', 'body', (0.17, 0.05, 0.04), (dx + 0.052, dy, S2 + 0.23), rot=(0, 0.2, 0), bevel=0.0)
    u.limb('leather', 'body', (dx + 0.055, dy, S2 + 0.24), (dx + 0.085, dy, S2 + 0.37), 0.024, n=5)
    u.ball('glow', 'body', 0.034, (dx + 0.09, dy, S2 + 0.39), seg=6, rings=4)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.3), (36, 0.9), (48, 0.0)):
        u.key(f, {'fire': Sc(1 + 0.06 * a, 1 + 0.06 * a, 1 + 0.16 * a), 'fire_R': Sc(1.1 - 0.1 * a, 1.1 - 0.1 * a, 1.2 - 0.2 * a), 'fire_L': Sc(1, 1, 1 + 0.2 * a),
                  'chain_R': R(0.08 * a, 0.05 * a, 0), 'chain_L': R(-0.06 * a, -0.05 * a, 0), 'cloth': R(0.04 * a, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)], ortho=4.4)
