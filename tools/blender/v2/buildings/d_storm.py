# Lightning Rod (Dwarves, Storm aura, 1x1): a rune-cut octagonal stone plinth with bronze bands and a geared crank,
# four bronze-capped buttresses bracing an iron mast with stays, copper coils up the mast and a copper storm ball
# crowned with brass prongs and an iron spike, lightning crackling off it. Two short copper-ball arc posts at the back
# throw a chain of lightning between them and the mast (the aura makes attacks arc to an extra enemy). Glass storm
# jars in brass cages at the front right, a team pennant on a crossarm.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape, rings_out
from bd_parts import PAINT, rivets, rune_strip
from be_parts import strip

ID = 'd_storm'
T = Shape(ID)
CX, CY = 0.04, 0.05
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (CX - 0.04, CY - 0.05, 0.98)), 'spark': ('body', (CX, CY, 1.45)), 'arc': ('body', (CX, CY + 0.12, 0.84))}


def bolt(u, bone, a, b, w=0.032, kinks=4, amp=0.05, seed=1):
    """A zigzag lightning bolt from 3D point a to b (drawn in the vertical plane through them)."""
    import random
    rr = random.Random(seed)
    ax, ay, az = a; bx, by, bz = b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
    pts = [(0, 0)]
    for i in range(1, kinks + 1):
        t = i / (kinks + 1)
        pts.append((L * t + rr.uniform(-amp, amp) * 0.5, (bz - az) * t + (amp if i % 2 else -amp)))
    pts.append((L, bz - az))
    strip(u, 'glow', bone, pts, w, (ax, ay, az), rot=(0, 0, ang), thick=0.02)


def build(u):
    rings_out(u)
    # octagonal stepped plinth of rune-cut stone
    u.cyl('stoneD', 'body', 0.36, 0.34, 0.08, (CX, CY, 0.04), n=8, rot=(0, 0, math.pi / 8))
    u.cyl('stone', 'body', 0.3, 0.27, 0.24, (CX, CY, 0.2), n=8, rot=(0, 0, math.pi / 8))
    u.cyl('bronze', 'body', 0.305, 0.305, 0.035, (CX, CY, 0.13), n=8, rot=(0, 0, math.pi / 8))
    u.cyl('stoneL', 'body', 0.29, 0.25, 0.06, (CX, CY, 0.35), n=8, rot=(0, 0, math.pi / 8))
    u.cyl('roofD', 'body', 0.18, 0.13, 0.08, (CX, CY, 0.42), n=8, rot=(0, 0, math.pi / 8))
    # a bronze dynamo drum round the mast foot, rune slots glowing
    u.cyl('bronze', 'body', 0.17, 0.15, 0.16, (CX, CY, 0.48), n=10)
    u.cyl('gunmetal', 'body', 0.18, 0.18, 0.03, (CX, CY, 0.41), n=10)
    u.cyl('roof', 'body', 0.16, 0.07, 0.08, (CX, CY, 0.6), n=10)
    for i in range(5):
        a = -math.pi / 2 + (i - 2) * 0.55
        u.box('glow', 'body', (0.035, 0.03, 0.09), (CX + math.cos(a) * 0.158, CY + math.sin(a) * 0.158, 0.48), rot=(0, 0, a + math.pi / 2), bevel=0, seg=1)
    # rune channels on the front faces
    rune_strip(u, CX - 0.1, CX + 0.1, 0.24, CY - 0.27, n=3, h=0.06)
    for a in (-0.78, 0.78):
        x, y = CX + math.sin(a) * 0.265, CY - math.cos(a) * 0.265
        u.box('glow', 'body', (0.022, 0.02, 0.07), (x, y, 0.24), rot=(0, 0, a), bevel=0, seg=1)
        u.box('glow', 'body', (0.06, 0.02, 0.02), (x, y, 0.26), rot=(0, 0.6, a), bevel=0, seg=1)
    # four buttresses on the diagonals, bronze caps, iron stays up to the mast
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        bx, by = CX + math.cos(a) * 0.27, CY + math.sin(a) * 0.27
        u.box('stoneL', 'body', (0.1, 0.12, 0.42), (bx, by, 0.21), rot=(0, 0, a), taper=(0.6, 0.7), bevel=0.015)
        u.box('bronze', 'body', (0.08, 0.09, 0.05), (bx, by, 0.43), rot=(0, 0, a), bevel=0.01, seg=1)
        u.ball('brass', 'body', 0.025, (bx, by, 0.47), seg=6, rings=4)
        u.limb('iron', 'body', (bx, by, 0.47), (CX + math.cos(a) * 0.04, CY + math.sin(a) * 0.04, 1.0), 0.012, n=5)
    # the mast, bronze collars, copper coils
    u.limb('gunmetal', 'body', (CX, CY, 0.4), (CX, CY, 1.42), 0.045, 0.028, n=8)
    for z, r in ((0.48, 0.06), (1.0, 0.045)):
        u.cyl('bronze', 'body', r, r, 0.05, (CX, CY, z), n=8)
    for i, z in enumerate((0.62, 0.76, 0.9, 1.12, 1.26)):
        u.torus('brass', 'body', 0.11 - i * 0.012, 0.024, (CX, CY, z), rot=(0.12 * (-1) ** i, 0, 0), seg=14, rseg=5)
    # the storm ball: copper sphere, brass prongs, iron spike
    u.ball('copper', 'body', 0.08, (CX, CY, 1.46), seg=12, rings=8)
    u.torus('brass', 'body', 0.075, 0.016, (CX, CY, 1.45), seg=14, rseg=4)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        u.spike('brass', 'body', (CX + math.cos(a) * 0.06, CY + math.sin(a) * 0.06, 1.47),
                (CX + math.cos(a) * 0.1, CY + math.sin(a) * 0.1, 1.6), 0.018, n=5)
    u.spike('steel', 'body', (CX, CY, 1.52), (CX, CY, 1.72), 0.022, n=6)
    u.ball('glow', 'spark', 0.035, (CX, CY - 0.06, 1.49), seg=8, rings=5)
    # lightning crackling off the ball and down the coils
    bolt(u, 'spark', (CX + 0.05, CY - 0.03, 1.5), (CX + 0.27, CY - 0.06, 1.28), seed=2)
    bolt(u, 'spark', (CX - 0.05, CY - 0.03, 1.52), (CX - 0.25, CY - 0.02, 1.38), seed=3, kinks=3)
    bolt(u, 'spark', (CX + 0.03, CY + 0.05, 1.5), (CX + 0.12, CY + 0.25, 1.22), seed=5, kinks=3)
    # two arc posts at the back, a chain of lightning jumping post to mast to post
    for sx in (-1, 1):
        px, py = CX + sx * 0.27, CY + 0.2
        u.cyl('stoneD', 'body', 0.06, 0.05, 0.08, (px, py, 0.48), n=8)
        u.limb('gunmetal', 'body', (px, py, 0.5), (px, py, 0.8), 0.02, n=6)
        for z in (0.6, 0.7):
            u.torus('copper', 'body', 0.035, 0.012, (px, py, z), seg=10, rseg=4)
        u.ball('copper', 'body', 0.045, (px, py, 0.84), seg=10, rings=6)
        bolt(u, 'arc', (px - sx * 0.04, py, 0.85), (CX + sx * 0.08, CY + 0.02, 0.82), seed=7 + sx, kinks=3, amp=0.04)
    # crossarm with a team pennant
    u.limb('bronze', 'body', (CX - 0.26, CY - 0.05, 0.98), (CX + 0.04, CY - 0.05, 0.98), 0.016, n=6)
    u.ball('brass', 'body', 0.022, (CX - 0.26, CY - 0.05, 0.98), seg=6, rings=4)
    u.plate('team', 'flag', [(0, 0), (0.2, 0), (0.2, -0.26), (0.1, -0.2), (0.0, -0.3)], (CX - 0.25, CY - 0.06, 0.975), thick=0.022)
    u.box('brass', 'flag', (0.07, 0.02, 0.07), (CX - 0.15, CY - 0.08, 0.86), rot=(0, 0.785, 0), bevel=0.005, seg=1)
    # geared crank on the front face of the plinth
    gx, gy, gz = CX + 0.12, CY - 0.3, 0.2
    u.cyl('bronze', 'body', 0.075, 0.075, 0.035, (gx, gy, gz), rot=(math.pi / 2, 0, 0), n=12)
    for i in range(8):
        a = i * math.pi / 4
        u.box('bronze', 'body', (0.03, 0.035, 0.03), (gx + math.cos(a) * 0.085, gy, gz + math.sin(a) * 0.085), rot=(0, -a, 0), bevel=0.004, seg=1)
    u.cyl('gunmetal', 'body', 0.025, 0.025, 0.05, (gx, gy - 0.02, gz), rot=(math.pi / 2, 0, 0), n=8)
    u.limb('iron', 'body', (gx, gy - 0.045, gz), (gx + 0.07, gy - 0.045, gz - 0.06), 0.012, n=5)
    u.limb('woodD', 'body', (gx + 0.07, gy - 0.05, gz - 0.06), (gx + 0.07, gy - 0.11, gz - 0.06), 0.016, n=6)
    # storm jars in brass cages at the front right
    for (jx, jy, h) in ((0.3, -0.24, 0.2), (0.34, -0.08, 0.16)):
        u.cyl('brass', 'body', 0.065, 0.065, 0.03, (jx, jy, 0.095), n=8)
        u.cyl('glow', 'body', 0.05, 0.05, h, (jx, jy, 0.11 + h / 2), n=10)
        u.cyl('brass', 'body', 0.06, 0.04, 0.04, (jx, jy, 0.12 + h), n=8)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            u.limb('brass', 'body', (jx + math.cos(a) * 0.055, jy + math.sin(a) * 0.055, 0.1), (jx + math.cos(a) * 0.055, jy + math.sin(a) * 0.055, 0.12 + h), 0.008, n=4)
        u.limb('copper', 'body', (jx, jy, 0.14 + h), (CX + 0.2, CY - 0.1, 0.36), 0.01, n=4)
    rivets(u, (CX - 0.2, CY - 0.27, 0.13), (CX + 0.2, CY - 0.27, 0.13), 5, r=0.014)


def act_idle(u):
    for f in (0, 6, 12, 18, 24, 30, 36, 42, 48):
        ph = f / 48 * 2 * math.pi
        flick = 1.0 if f % 12 == 0 else 0.82
        u.key(f, {'flag': R(0.06 * math.sin(ph), 0, 0.12 * math.sin(ph)),
                  'spark': {'r': (0, 0, 0.15 * math.sin(ph * 3)), 's': (flick, flick, flick)},
                  'arc': {'s': (1.0, 1.0, 1.9 - flick)}})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
