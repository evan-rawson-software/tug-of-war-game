# Wraithspire (Undead, Shadow, Gold spawner of the Wraith), on its shape ('##..', '.##.', '..##'): the landmark of the
# Undead. One crooked spire of grave stone that climbs in steps: a crypt gate at the front right, then tower after
# tower, each taller and twisted a little further, up to the great leaning spire at the back left, crowned by an iron
# crescent that cups a dark soul orb. A stair runs over the walls between the towers, giant ribs claw up round the
# soul wells, ghost light burns in the slits, and three hooded wraiths (the unit it makes) drift down the steps.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, bone_, ragged, lathe_s, gravestone, chain, wraith, rz, at
from shape import Shape, rings_out

ID = 'u_shadow'
T = Shape(ID)
PATH = ((0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2))      # from the great spire down to the gate
TIERS = (10, 5, 4, 3, 2, 2)                                    # twisted tiers on each tile
TH, Z0 = 0.21, 0.3
P = [T.at(*t) for t in PATH]


def tier(k, i):
    """centre x, y, size and yaw of tier i of the tower on step k: they lean and twist as they climb"""
    x, y = P[k]
    lean = 0.0032 if k == 0 else 0.004
    s = (0.74 - 0.044 * i) if k == 0 else 0.68 - 0.05 * i
    return x + lean * i * i, y - lean * 0.4 * i * i, s, 0.1 + 0.13 * i * (1 if k % 2 == 0 else -1)


def top(k): return Z0 + TIERS[k] * TH


TOPX, TOPY, _, TOPYAW = tier(0, TIERS[0])
TZ = top(0)
W1, W2, W3 = (P[0][0] + 0.44, P[0][1] - 0.3, 1.8), (P[2][0] + 0.02, P[2][1] - 0.02, top(2) + 0.38), (P[4][0] + 0.02, P[4][1] - 0.02, top(4) + 0.38)
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'w1': ('body', W1), 'w2': ('body', W2), 'w3': ('body', W3), 'ring': ('body', (P[0][0] + 0.08, P[0][1] - 0.03, 1.5)),
         'orb': ('body', (TOPX, TOPY, TZ + 0.36)), 'flag': ('body', (P[0][0], P[0][1] - 0.42, 1.3)), 'flag2': ('body', (P[2][0], P[2][1] - 0.42, 0.98))}


def crescent(size, n=7):
    """Outline (x, z) of a crescent moon, horns up."""
    d, r = 0.45, 0.85
    x0 = (1 - r * r + d * d) / (2 * d); y0 = math.sqrt(1 - x0 * x0)
    t0 = math.atan2(y0, x0); p0 = math.atan2(y0, x0 - d)
    pts = [(math.cos(t0 + (2 * math.pi - 2 * t0) * k / (2 * n)), math.sin(t0 + (2 * math.pi - 2 * t0) * k / (2 * n))) for k in range(2 * n + 1)]
    pts += [(d + r * math.cos(2 * math.pi - p0 - (2 * math.pi - 2 * p0) * k / (2 * n)), r * math.sin(2 * math.pi - p0 - (2 * math.pi - 2 * p0) * k / (2 * n))) for k in range(1, 2 * n)]
    return [(-z * size, x * size) for x, z in pts]


def rib(u, x, y, a, r, c, z, w):
    """A giant rib standing at distance c + r from (x, y) toward angle a, curling up and in."""
    u.torus('bone', 'body', r, w, (x + c * math.cos(a), y + c * math.sin(a), z), rot=(math.pi / 2, 0, a), arc=0.25, seg=28, rseg=5)
    t = (x + c * math.cos(a), y + c * math.sin(a), z + r)
    u.spike('bone', 'body', t, (t[0] - 0.12 * math.cos(a), t[1] - 0.12 * math.sin(a), t[2] - 0.07), w, n=5)
    u.ball('boneD', 'body', w * 1.55, (x + (c + r) * math.cos(a) * 0.985, y + (c + r) * math.sin(a) * 0.985, z), scale=(1, 1, 0.8), seg=6, rings=4)


def build(u):
    rings_out(u)
    economise(u)
    F, B, L, R_ = -math.pi / 2, math.pi / 2, math.pi, 0.0
    # a grave-stone foot over every tile, running on from tile to tile
    for c, r in PATH:
        x0, x1, y0, y1 = T.rect(c, r)
        u.box('stoneD', 'body', (x1 - x0, y1 - y0, 0.12), ((x0 + x1) / 2, (y0 + y1) / 2, 0.06), bevel=0.0)
        x, y = T.at(c, r)
        u.box('stone', 'body', (0.75, 0.75, 0.2), (x, y, 0.2), taper=(0.95, 0.95), bevel=0.025, seg=1)
    # the towers: twisted tiers, a ledge on every other one, slits of ghost light
    for k, n in enumerate(TIERS):
        if k == 5: continue
        for i in range(n):
            cx, cy, s, yaw = tier(k, i)
            z = Z0 + i * TH
            u.box('stone' if (i + k) % 2 else 'stoneL', 'body', (s, s, TH + 0.01), (cx, cy, z + TH / 2), rot=(0, 0, yaw), taper=(0.92, 0.92), bevel=0.02, seg=1)
            if i % 2 == 0: u.box('stoneD', 'body', (s + 0.07, s + 0.07, 0.05), (cx, cy, z + 0.02), rot=(0, 0, yaw), bevel=0.015, seg=1)
            if i % 2 == 1:
                for q in range(4):
                    o = rz((0, -s * 0.475, 0), yaw + q * math.pi / 2)
                    u.box('glow', 'body', (0.05, 0.03, 0.12), (cx + o[0], cy + o[1], z + TH / 2), rot=(0, 0, yaw + q * math.pi / 2))
        if k in (1, 2, 3, 4):                                   # each step's top: a corbelled deck with iron thorns
            cx, cy, s, yaw = tier(k, n)
            z = top(k)
            u.box('stoneD', 'body', (s + 0.2, s + 0.2, 0.08), (cx, cy, z + 0.03), rot=(0, 0, yaw), taper=(1.1, 1.1), bevel=0.02, seg=1)
            if k in (2, 4):                                      # ribs clawing up from its corners and curling in
                for q in range(4):
                    a = yaw + math.pi / 4 + q * math.pi / 2
                    rib(u, cx, cy, a, r=0.3, c=(s + 0.2) * 0.7 - 0.31, z=z + 0.06, w=0.04)
            for q in range(4 if k in (1, 3) else 0):
                o = rz(((s + 0.18) / 2, (s + 0.18) / 2, 0), yaw + q * math.pi / 2)
                u.spike('iron', 'body', (cx + o[0], cy + o[1], z + 0.05), (cx + o[0] * 1.18, cy + o[1] * 1.18, z + 0.3), 0.05, n=4)
            if k in (2, 4):                                      # a well of souls the wraiths rise from
                u.cyl('dark', 'body', s * 0.42, s * 0.42, 0.02, (cx, cy, z + 0.075), n=10)
                u.torus('glow', 'body', s * 0.36, 0.024, (cx, cy, z + 0.085), seg=10, rseg=3)
            else:                                                # a crooked witch's-hat roof
                h = 0.62 if k == 1 else 0.4
                u.cyl('roof', 'body', (s + 0.1) * 0.66, 0.09, h * 0.62, (cx, cy, z + 0.07 + h * 0.31), rot=(0, 0, yaw + math.pi / 4), n=4, smooth=False)
                u.cyl('roof', 'body', 0.11, 0.0, h * 0.62, (cx + 0.045, cy, z + 0.07 + h * 0.86), rot=(0, 0.25, yaw), n=4, smooth=False)
    # the walls between the steps carry a stair from each tower down to the next
    for k in range(5):
        (xa, ya), (xb, yb) = P[k], P[k + 1]
        dx, dy = xb - xa, yb - ya
        hb, ha = top(k + 1) if k < 4 else 0.78, top(k)
        for j, (t, h) in enumerate(((0.36, hb + 0.05), (0.5, hb - 0.12), (0.64, hb - 0.28))):
            sz = (0.17, 0.4, h - 0.1) if dx else (0.4, 0.17, h - 0.1)
            u.box('stoneD' if j % 2 else 'stone', 'body', sz, (xa + dx * t, ya + dy * t, 0.1 + (h - 0.1) / 2), bevel=0.0 if j == 1 else 0.015, seg=1)
    # shadow crescents jutting from the great spire like horns
    for i, sz in ((5, 0.15), (8, 0.12)):
        cx, cy, s, yaw = tier(0, i)
        for sx in (-1, 1):
            o = rz((sx * (s / 2 + 0.05), 0, 0), yaw)
            u.plate('iron', 'body', crescent(sz, 5), (cx + o[0], cy + o[1], Z0 + i * TH + 0.12), rot=(0, sx * 0.4, yaw), thick=0.05, bevel=0.0)
    # the crown: a great crescent with a dark soul orb in its cup
    u.box('stoneD', 'body', (0.42, 0.42, 0.09), (TOPX, TOPY, TZ + 0.02), rot=(0, 0, TOPYAW), taper=(0.7, 0.7), bevel=0.02, seg=1)
    u.plate('iron', 'body', crescent(0.36), (TOPX, TOPY, TZ + 0.38), rot=(0, 0, 0.12), thick=0.09)
    u.plate('glow', 'body', crescent(0.28), (TOPX + 0.008, TOPY - 0.05, TZ + 0.37), rot=(0, 0, 0.12), thick=0.02, bevel=0.0)
    u.ball('dark', 'orb', 0.115, (TOPX, TOPY, TZ + 0.4), seg=12, rings=8)
    u.ball('glow', 'orb', 0.055, (TOPX + 0.01, TOPY - 0.085, TZ + 0.4), seg=8, rings=5)
    # the crypt gate at the low end: gabled porch, dark pointed door with watching eyes, a skull keystone
    gx, gy = P[5]
    u.box('stone', 'body', (0.62, 0.62, 0.5), (gx, gy, 0.5), bevel=0.025, seg=1)
    th = math.atan2(0.36, 0.36)
    for sx in (-1, 1):
        u.box('roof', 'body', (0.56, 0.76, 0.06), (gx + sx * 0.18, gy, 0.9), rot=(0, sx * th, 0), bevel=0.012, seg=1)
    u.plate('stoneL', 'body', [(-0.32, 0), (0.32, 0), (0, 0.34)], (gx, gy - 0.29, 0.72), thick=0.07)
    u.plate('stoneL', 'body', [(-0.32, 0), (0.32, 0), (0, 0.34)], (gx, gy + 0.29, 0.72), thick=0.07)
    u.box('stoneD', 'body', (0.07, 0.8, 0.07), (gx, gy, 1.09), bevel=0.01)
    u.spike('iron', 'body', (gx, gy - 0.36, 1.08), (gx, gy - 0.42, 1.34), 0.05, n=5)
    arch = [(-0.13, 0), (0.13, 0), (0.13, 0.3), (0.085, 0.4), (0.0, 0.48), (-0.085, 0.4), (-0.13, 0.3)]
    u.plate('stoneD', 'body', [(x * 1.45, z * 1.16) for x, z in arch], (gx, gy - 0.325, 0.12), thick=0.05)
    u.plate('dark', 'body', arch, (gx, gy - 0.35, 0.12), thick=0.02)
    for sx in (-1, 1): u.ball('glow', 'body', 0.022, (gx + sx * 0.042, gy - 0.365, 0.4), seg=6, rings=4)
    skull(u, 'body', (gx, gy - 0.36, 0.79), s=1.7)
    u.box('stoneD', 'body', (0.4, 0.12, 0.09), (gx, gy - 0.36, 0.05), bevel=0.012)
    for sx in (-1, 1):
        u.box('stone', 'body', (0.12, 0.12, 0.6), (gx + sx * 0.3, gy - 0.3, 0.32), taper=(0.75, 0.75), bevel=0.02, seg=1)
        u.spike('iron', 'body', (gx + sx * 0.3, gy - 0.3, 0.62), (gx + sx * 0.33, gy - 0.32, 0.84), 0.05, n=5)
    # team banners down the fronts of the great spire and the middle step, on iron rods
    for b, k, z, w, h in (('flag', 0, 1.3, 0.44, 0.86), ("flag2", 2, 0.98, 0.42, 0.62)):
        x, y = P[k][0], P[k][1] - 0.475
        u.limb('iron', 'body', (x, y + 0.2, z), (x, y, z), 0.022, n=6)
        u.limb('iron', b, (x - w / 2 - 0.05, y, z), (x + w / 2 + 0.05, y, z), 0.022, n=6)
        ragged(u, 'team', b, (x, y - 0.01, z - 0.01), w, h, n=5, seed=5 + k, thick=0.024)
        ragged(u, 'grave', b, (x, y - 0.028, z), w * 1.06, h * 0.24, n=5, seed=3 + k, thick=0.016)
        u.plate('glow', b, crescent(0.085, 4), (x, y - 0.03, z - h * 0.42), thick=0.014, bevel=0.0)
        for sx in (-1, 1): u.ball('bone', b, 0.036, (x + sx * (w / 2 + 0.05), y, z), seg=5, rings=3)
    # a spinning iron ring of rune lights round the great spire
    rx, ry = P[0][0] + 0.08, P[0][1] - 0.03
    u.torus('iron', 'ring', 0.44, 0.026, (rx, ry, 1.5), seg=24, rseg=4)
    for k in range(6):
        a = k * math.pi / 3
        u.box('glow', 'ring', (0.06, 0.05, 0.05), (rx + 0.44 * math.cos(a), ry + 0.44 * math.sin(a), 1.5), rot=(0, 0, a))
    # three wraiths drifting down the steps
    for b, loc, yaw, s in (('w1', W1, 0.35, 1.5), ('w2', W2, 0.1, 1.5), ('w3', W3, 0.25, 1.35)):
        wraith(u, b, loc, s=s, yaw=yaw, lean=0.4, seed=int(b[1]))
    # grave clutter on the ledges
    gravestone(u, 'body', (P[4][0] + 0.16, P[4][1] - 0.34, 0.1), w=0.14, h=0.24, yaw=0.1, tilt=(-0.12, 0.1), mat='stoneL')
    skull(u, 'body', (P[0][0] - 0.3, P[0][1] - 0.35, 0.17), s=1.1, yaw=-0.3, lo=True)
    skull(u, 'body', (P[2][0] - 0.3, P[2][1] - 0.35, 0.17), s=1.1, yaw=0.3, lo=True)


def act_idle(u):
    for f, a, b in ((0, 0.0, 0.0), (12, 1.0, 0.5), (24, 0.0, 1.0), (36, -1.0, 0.5), (48, 0.0, 0.0)):
        u.key(f, {'w1': {**Lo(0.03 * a, 0, 0.07 * b), **R(0, 0.08 * a, 0.15 * a)}, 'w2': {**Lo(-0.03 * a, 0, 0.08 * (1 - b)), **R(0, -0.07 * a, -0.18 * a)},
                  'w3': {**Lo(0.02 * a, 0, 0.06 * b), **R(0, 0.06 * a, 0.2 * a)}, 'ring': R(0, 0, -math.pi / 3 * f / 48),
                  'orb': Lo(0, 0, 0.04 * b), 'flag': R(0.03 * b, 0.02 * a, 0.05 * a), 'flag2': R(0.03 * (1 - b), -0.02 * a, 0.05 * a)})
    u.linear_at(0, 12, 24, 36)


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
