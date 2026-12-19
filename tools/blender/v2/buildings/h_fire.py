# Ember Range (Humans, Fire, spawns the Ember Archer): an archery range. An open shooting shed with longbows and
# quivers on its back wall, a round archer's tower with lit arrow slits, two painted straw targets (one burning,
# full of fire arrows) and, by the shooting line, the great brazier where the archers light their arrows.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from bh_parts import HUMAN_PAINT, gable, tower, banner, door, window, timber_face, pennant

ID = 'h_fire'
W, D = 0.82, 1.72
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (0.24, 0.52, 1.2)), 'ban': ('body', (-0.08, 0.18, 0.5)),
         'fire': ('body', (0.22, -0.66, 0.45)), 'fire2': ('body', (-0.14, -0.06, 0.5)), 'ban2': ('body', (0.24, 0.34, 0.78))}


def flame(u, bone, x, y, z, s=1.0):
    u.ball('glow', bone, 0.06 * s, (x, y, z + 0.03 * s), scale=(1, 1, 1.1), seg=8, rings=6)
    for i, (dx, dy, hh) in enumerate(((0, 0, 0.24), (0.05, 0.02, 0.15), (-0.05, 0.01, 0.17), (0.01, -0.05, 0.14), (-0.02, 0.05, 0.13))):
        u.spike('glow', bone, (x + dx * s, y + dy * s, z), (x + dx * s * 1.5, y + dy * s * 1.5, z + hh * s), 0.045 * s, n=5)


def arrow(u, bone, tip, d, L=0.3, lit=False):
    """An arrow stuck point-first at `tip`, its shaft running back along unit vector d (toward the shooter)."""
    tail = tuple(t + v * L for t, v in zip(tip, d))
    u.limb('wood', bone, tip, tail, 0.01, n=4)
    for k in (-1, 1):
        u.plate('red', bone, [(0, 0), (0.05, 0.0), (0.06, 0.03)], tail, rot=(0, 0, math.atan2(d[1], d[0]) + (0 if k > 0 else math.pi)), thick=0.014)
    if lit: u.ball('glow', bone, 0.022, tip, seg=6, rings=4)


def target(u, x, y, r, tilt=0.25, burning=False):
    # an easel of three legs, the straw butt facing -Y, painted rings
    cz = 0.2 + r
    for sx in (-1, 1): u.limb('woodD', 'body', (x + sx * r * 0.6, y - 0.04, 0.02), (x + sx * r * 0.25, y + 0.03, cz + r * 0.6), 0.016, n=5)
    u.limb('woodD', 'body', (x, y + 0.22, 0.02), (x, y + 0.04, cz + r * 0.4), 0.016, n=5)
    rot = (math.pi / 2 - tilt, 0, 0)
    u.cyl('hay', 'body', r, r, 0.09, (x, y, cz), rot=rot, n=16)
    off = lambda k: (x, y - (0.047 + 0.004 * k) * math.cos(tilt), cz + (0.047 + 0.004 * k) * math.sin(tilt))
    u.cyl('cream', 'body', r * 0.78, r * 0.78, 0.006, off(0), rot=rot, n=16)
    u.cyl('red', 'body', r * 0.56, r * 0.56, 0.006, off(1), rot=rot, n=14)
    u.cyl('cream', 'body', r * 0.36, r * 0.36, 0.006, off(2), rot=rot, n=12)
    u.cyl('gold', 'body', r * 0.16, r * 0.16, 0.008, off(3), rot=rot, n=10)
    u.torus('woodD', 'body', r, 0.016, (x, y, cz), rot=rot, seg=16, rseg=4)
    d = (0.0, -math.cos(tilt) * 0.97, math.sin(tilt) * 0.97 + 0.15)
    for (ax, az) in ((0.05, 0.04), (-0.07, -0.02), (0.02, -0.09), (-0.03, 0.08)):
        arrow(u, 'body', (x + ax * r / 0.2, y - 0.05, cz + az * r / 0.2), d, 0.26, lit=burning)
    return cz


def build(u):
    u.box('earth', 'body', (0.78, 1.66, 0.03), (0, 0, 0.015), bevel=0.012, seg=1)
    # --- the shooting shed at the back: stone back wall, half-timber sides, open front on posts, slate roof ---
    sy0, sy1 = 0.2, 0.7
    cy = (sy0 + sy1) / 2
    cx, hw = -0.13, 0.22
    u.box('stoneD', 'body', (0.48, 0.08, 0.1), (cx, sy1 - 0.04, 0.05), bevel=0.015, seg=1)
    u.box('plaster', 'body', (0.44, 0.07, 0.42), (cx, sy1 - 0.04, 0.27), bevel=0.012, seg=1)
    for sx in (-1, 1):
        u.box('plaster', 'body', (0.06, 0.46, 0.22), (cx + sx * (hw - 0.02), cy, 0.13), bevel=0.012, seg=1)
        u.box('woodD', 'body', (0.07, 0.48, 0.035), (cx + sx * (hw - 0.02), cy, 0.25), bevel=0.006, seg=1)
        u.box('woodD', 'body', (0.05, 0.05, 0.48), (cx + sx * (hw - 0.02), sy0, 0.24), bevel=0.008, seg=1)
    u.box('woodD', 'body', (0.46, 0.05, 0.05), (cx, sy0, 0.47), bevel=0.008, seg=1)
    for sx in (-1, 1): u.limb('woodD', 'body', (cx + sx * 0.18, sy0, 0.34), (cx + sx * 0.08, sy0, 0.46), 0.014, n=4)
    gable(u, 'body', cx, cy, 0.49, 0.44, 0.5, 0.3, axis='X', over=0.05)
    # longbows and quivers hanging on the back wall
    for i, bx in enumerate((-0.3, -0.18)):
        u.torus('wood', 'body', 0.15, 0.013, (bx, sy1 - 0.09, 0.3), rot=(math.pi / 2, 0, 0), arc=0.42, seg=12, rseg=4)
        u.limb('cream', 'body', (bx + 0.15 * math.cos(0), sy1 - 0.09, 0.3), (bx + 0.15 * math.cos(0.42 * 2 * math.pi), sy1 - 0.09, 0.3 + 0.15 * math.sin(0.42 * 2 * math.pi)), 0.006, n=3)
    for qx in (-0.02, 0.04):
        u.cyl('leather', 'body', 0.035, 0.03, 0.2, (qx, sy1 - 0.11, 0.22), rot=(0.15, 0, 0), n=8)
        for k in range(3):
            u.plate('red', 'body', [(0, 0), (0.02, 0.06), (-0.02, 0.06)], (qx - 0.015 + k * 0.015, sy1 - 0.12, 0.33), thick=0.014)
    # long team banner across the shed front
    banner(u, 'ban', -0.13, sy0 - 0.03, 0.46, 0.18, 0.24, tail='swallow')
    # --- round archer's tower at the back right, lit slits, conical slate roof, pennant ---
    top = tower(u, 'body', 0.24, 0.5, 0.0, 0.14, 0.9, roof_h=0.32, crenel=True, windows=(0.0, 0.8, -0.8), finial=False)
    pennant(u, 'flag', 0.24, 0.5, top - 0.02, 1.42, length=0.28)
    door(u, 'body', 0.24, 0.362, 0.0, 0.1, 0.2)
    banner(u, 'ban2', 0.24, 0.345, 0.78, 0.14, 0.22, tail='point')
    # --- two targets, the left one burning ---
    target(u, 0.16, -0.18, 0.2, burning=True)
    cz = target(u, -0.14, -0.02, 0.17, burning=True)
    flame(u, 'fire2', -0.14, -0.06, cz + 0.12, 0.5)
    # --- shooting line: a timber kerb with stakes ---
    u.box('woodD', 'body', (0.66, 0.05, 0.04), (0.03, -0.5, 0.05), bevel=0.01, seg=1)
    for k in range(4): u.box('wood', 'body', (0.04, 0.04, 0.1), (-0.27 + k * 0.2, -0.5, 0.06), bevel=0.008, seg=1)
    # --- the great brazier on a stone pillar at the front right ---
    bx, by = 0.22, -0.66
    u.cyl('stoneD', 'body', 0.11, 0.09, 0.06, (bx, by, 0.03), n=10)
    u.cyl('stone', 'body', 0.06, 0.07, 0.3, (bx, by, 0.21), n=8)
    u.lathe('iron', 'body', [(0.04, 0.0), (0.09, 0.03), (0.13, 0.09), (0.12, 0.1), (0.0, 0.1)], (bx, by, 0.36), n=12)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        u.spike('iron', 'body', (bx + math.cos(a) * 0.11, by + math.sin(a) * 0.11, 0.44), (bx + math.cos(a) * 0.16, by + math.sin(a) * 0.16, 0.52), 0.018, n=4)
    u.torus('gold', 'body', 0.125, 0.014, (bx, by, 0.455), seg=14, rseg=4)
    flame(u, 'fire', bx, by, 0.45, 1.25)
    # a barrel of fire arrows beside it, tips glowing
    qx, qy = 0.06, -0.72
    u.cyl('wood', 'body', 0.065, 0.075, 0.18, (qx, qy, 0.09), n=10)
    for z in (0.04, 0.14): u.cyl('iron', 'body', 0.078, 0.078, 0.02, (qx, qy, z), n=10)
    for k in range(5):
        a = k * 1.25
        b = (qx + math.cos(a) * 0.03, qy + math.sin(a) * 0.03, 0.15)
        t = (qx + math.cos(a) * 0.08, qy + math.sin(a) * 0.08, 0.44)
        u.limb('wood', 'body', b, t, 0.01, n=4)
        u.ball('glow', 'body', 0.024, t, seg=6, rings=4)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        s = 1 + 0.08 * a
        u.key(f, {'flag': R(0, 0, 0.18 * a), 'ban': R(0.06 * a, 0, 0), 'ban2': R(-0.05 * a, 0, 0),
                  'fire': {'s': (1 - 0.04 * a, 1 - 0.04 * a, s), 'r': (0, 0, 0.1 * a)},
                  'fire2': {'s': (1, 1, 1 - 0.08 * a)}})


if __name__ == '__main__':
    u = Unit(ID, BONES, HUMAN_PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
