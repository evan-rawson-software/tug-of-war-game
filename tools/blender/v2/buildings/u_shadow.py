# Wraithspire (Undead, Shadow, Gold 3x3 spawner of the Wraith; built at 2x2, the game scales it 1.5x): the landmark of
# the Undead. A crooked, twisting spire of grave stone, leaning as it climbs, gripped at its foot by four giant curling
# ribs, slit windows of ghost light, shadow crescents jutting like horns, a great crescent crowning it with a dark
# soul orb, and three hooded wraiths circling it trailing tattered team cloth (the unit it makes).
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, bone_, ragged, lathe_s, gravestone, chain, wraith, rz, at

ID = 'u_shadow'
W, D = 1.72, 1.72
NT, TH, Z0 = 8, 0.2, 0.24
def tier(i):  # centre x, y, size, yaw of spire tier i (it leans and twists as it climbs)
    return 0.004 * i * i, 0.0025 * i * i, 0.5 - i * 0.04, i * 0.24
TOPX, TOPY, _, TOPYAW = tier(NT)
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'orbit': ('body', (0.06, 0.04, 1.0)), 'ring': ('body', (0.06, 0.04, 1.32)),
         'orb': ('body', (TOPX, TOPY, Z0 + NT * TH + 0.3)), 'flag': ('body', (0.0, -0.36, 0.98))}


def crescent(size, opening_up=True, n=7):
    """Outline (x, z) of a crescent moon, horns up."""
    d, r = 0.45, 0.85
    x0 = (1 - r * r + d * d) / (2 * d); y0 = math.sqrt(1 - x0 * x0)
    t0 = math.atan2(y0, x0); p0 = math.atan2(y0, x0 - d)
    pts = [(math.cos(t0 + (2 * math.pi - 2 * t0) * k / (2 * n)), math.sin(t0 + (2 * math.pi - 2 * t0) * k / (2 * n))) for k in range(2 * n + 1)]
    pts += [(d + r * math.cos(2 * math.pi - p0 - (2 * math.pi - 2 * p0) * k / (2 * n)), r * math.sin(2 * math.pi - p0 - (2 * math.pi - 2 * p0) * k / (2 * n))) for k in range(1, 2 * n)]
    if opening_up: pts = [(-z, x) for x, z in pts]
    return [(x * size, z * size) for x, z in pts]


def build(u):
    economise(u)
    # stepped octagonal crypt platform, flats to the front
    lathe_s(u, 'stoneD', 'body', [(0.78, 0), (0.78, 0.1), (0.0, 0.1)], (0, 0, 0), n=8, smooth=False)
    lathe_s(u, 'stone', 'body', [(0.63, 0.1), (0.63, 0.24), (0.0, 0.24)], (0, 0, 0), n=8, smooth=False)
    for k in range(8):                                                                               # lit grave slits round the step
        a = (k + 0.5) * math.pi / 4
        if k in (5, 6): continue
        u.box('glow', 'body', (0.08, 0.02, 0.04), (0.6 * math.cos(a), 0.6 * math.sin(a), 0.17), rot=(0, 0, a + math.pi / 2))
    # the twisting, leaning spire
    for i in range(NT):
        cx, cy, s, yaw = tier(i)
        z = Z0 + i * TH
        u.box('stone' if i % 2 else 'stoneD', 'body', (s, s, TH + 0.01), (cx, cy, z + TH / 2), rot=(0, 0, yaw), taper=(0.9, 0.9), bevel=0.02)
        if i % 2 == 0: u.box('stoneD', 'body', (s + 0.07, s + 0.07, 0.045), (cx, cy, z + 0.02), rot=(0, 0, yaw), bevel=0.015)
        if i in (1, 3, 5):
            for k in range(4):
                o = rz((0, -s * 0.47, 0), yaw + k * math.pi / 2)
                u.box('glow', 'body', (0.035, 0.03, 0.1), (cx + o[0], cy + o[1], z + TH / 2), rot=(0, 0, yaw + k * math.pi / 2))
        if i in (2, 5):                                                                               # shadow crescents jutting like horns
            for sx in (-1, 1):
                o = rz((sx * (s / 2 + 0.07), 0, 0), yaw)
                u.plate('iron', 'body', crescent(0.12 if i == 2 else 0.1), (cx + o[0], cy + o[1], z + TH * 0.7), rot=(0, sx * 0.35, yaw), thick=0.04)
    # the crown: a great crescent with a dark soul orb in its cup
    tz = Z0 + NT * TH
    u.box('stoneD', 'body', (0.26, 0.26, 0.08), (TOPX, TOPY, tz + 0.02), rot=(0, 0, TOPYAW), taper=(0.6, 0.6), bevel=0.015)
    u.plate('iron', 'body', crescent(0.26), (TOPX, TOPY, tz + 0.3), rot=(0, 0, 0.15), thick=0.06)
    u.plate('glow', 'body', crescent(0.2), (TOPX + 0.01, TOPY - 0.035, tz + 0.29), rot=(0, 0, 0.15), thick=0.015)
    for sx in (-1, 1): u.spike('iron', 'body', (TOPX + sx * 0.06, TOPY, tz + 0.04), (TOPX + sx * 0.1, TOPY, tz + 0.18), 0.04, n=5)
    u.ball('dark', 'orb', 0.085, (TOPX, TOPY, tz + 0.3), seg=12, rings=8)
    u.ball('glow', 'orb', 0.04, (TOPX + 0.01, TOPY - 0.06, tz + 0.3), seg=8, rings=6)
    # four giant ribs gripping the spire's foot, claw tips
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c, R_ = 0.17, 0.46
        u.torus('bone', 'body', R_, 0.045, (c * math.cos(a), c * math.sin(a), 0.2), rot=(math.pi / 2, 0, a), arc=0.25, seg=44, rseg=6)
        tip = (c * math.cos(a), c * math.sin(a), 0.2 + R_)
        u.spike('bone', 'body', tip, (0.06 * math.cos(a), 0.06 * math.sin(a), 0.2 + R_ - 0.1), 0.045, n=6)
        b = ((c + R_) * math.cos(a), (c + R_) * math.sin(a), 0.2)
        u.ball('boneD', 'body', 0.07, b, scale=(1, 1, 0.7), seg=8, rings=6)
    # the gate at the front: a pointed crypt door with a skull keystone
    gy = -0.5
    u.box('stoneD', 'body', (0.38, 0.22, 0.5), (0, gy, 0.35), bevel=0.025)
    u.box('roof', 'body', (0.44, 0.28, 0.16), (0, gy, 0.67), taper=(0.08, 1.0), bevel=0.015)
    arch = [(-0.09, 0), (0.09, 0), (0.09, 0.2), (0.06, 0.27), (0.0, 0.32), (-0.06, 0.27), (-0.09, 0.2)]
    u.plate('stone', 'body', [(x * 1.45, z * 1.2) for x, z in arch], (0, gy - 0.11, 0.1), thick=0.03)
    u.plate('dark', 'body', arch, (0, gy - 0.125, 0.1), thick=0.02)
    for sx in (-1, 1): u.ball('glow', 'body', 0.014, (sx * 0.025, gy - 0.14, 0.27), seg=6, rings=4)
    skull(u, 'body', (0, gy - 0.14, 0.52), s=1.1)
    for sx in (-1, 1):
        u.box('stone', 'body', (0.09, 0.09, 0.62), (sx * 0.22, gy - 0.02, 0.31), taper=(0.7, 0.7), bevel=0.02)
        u.spike('iron', 'body', (sx * 0.22, gy - 0.02, 0.62), (sx * 0.24, gy - 0.04, 0.78), 0.035, n=5)
    u.box('stoneD', 'body', (0.34, 0.12, 0.05), (0, gy - 0.16, 0.025), bevel=0.012)
    # team banners hung from a rod on the spire's face
    u.limb('iron', 'body', (0.0, -0.1, 0.98), (0.0, -0.36, 0.98), 0.018, n=6)
    u.limb('iron', 'flag', (-0.2, -0.36, 0.98), (0.2, -0.36, 0.98), 0.016, n=6)
    for sx in (-1, 1):
        ragged(u, 'team', 'flag', (sx * 0.11, -0.365, 0.975), 0.15, 0.48, n=3, seed=5 + sx, thick=0.02)
        u.ball('bone', 'flag', 0.025, (sx * 0.2, -0.36, 0.98), seg=6, rings=4)
    ragged(u, 'grave', 'flag', (0, -0.37, 0.975), 0.38, 0.18, n=5, seed=3, thick=0.014)
    # a spinning iron ring of rune lights
    u.torus('iron', 'ring', 0.4, 0.022, (0.06, 0.04, 1.32), seg=28, rseg=5)
    for k in range(6):
        a = k * math.pi / 3
        u.box('glow', 'ring', (0.05, 0.035, 0.035), (0.06 + 0.4 * math.cos(a), 0.04 + 0.4 * math.sin(a), 1.32), rot=(0, 0, a))
    # three wraiths circling the spire
    for k, z in enumerate((0.92, 1.18, 1.46)):
        th = k * 2 * math.pi / 3 + 0.5
        loc = (0.06 + 0.6 * math.cos(th), 0.04 + 0.6 * math.sin(th), z)
        wraith(u, 'orbit', loc, s=1.35, yaw=th + math.pi, lean=0.45, seed=k + 1)
    # grave clutter: headstones and skulls on the platform
    for k, (a, yw) in enumerate(((0.3, 0.2), (2.5, -0.3), (1.6, 0.1))):
        p = (0.7 * math.cos(a), 0.7 * math.sin(a), 0.1)
        gravestone(u, 'body', p, w=0.11, h=0.18, yaw=a - math.pi / 2, tilt=(-0.18, 0.1 * (k - 1)), cross=(k == 1))
    skull(u, 'body', (0.45, -0.58, 0.14), s=0.9, yaw=-0.4)
    skull(u, 'body', (-0.42, 0.42, 0.28), s=0.8, yaw=2.4, lo=True)


def act_idle(u):
    u.key(0, {'orbit': R(0, 0, 0), 'ring': R(0, 0, 0), 'orb': Lo(0, 0, 0), 'flag': R(0, 0, 0)})
    u.key(12, {'orbit': R(0, 0, math.pi / 6), 'ring': R(0, 0, -math.pi / 12), 'orb': Lo(0, 0, 0.04), 'flag': R(0, 0.03, 0.06)})
    u.key(24, {'orbit': R(0, 0, math.pi / 3), 'ring': R(0, 0, -math.pi / 6), 'orb': Lo(0, 0, 0.0), 'flag': R(0, 0, 0)})
    u.key(36, {'orbit': R(0, 0, math.pi / 2), 'ring': R(0, 0, -math.pi / 4), 'orb': Lo(0, 0, -0.03), 'flag': R(0, -0.03, -0.05)})
    u.key(48, {'orbit': R(0, 0, 2 * math.pi / 3), 'ring': R(0, 0, -math.pi / 3), 'orb': Lo(0, 0, 0), 'flag': R(0, 0, 0)})
    u.linear_at(0, 12, 24, 36)


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
