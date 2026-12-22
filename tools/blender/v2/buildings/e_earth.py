# Heartwood Grove (Elves, Earth, aura: regeneration), on the cross .#./###/.#.: one ancient tree whose roots spread down four
# arms. The trunk stands in the middle, twisted, with the heartwood glowing in a hollow under a silver crescent; great arching
# roots stride out along every arm and four boughs reach over them, so the canopy is a cross too. Each arm is a glade of its
# own: a healing spring in a ring of moonstones at the front, standing stones with glowing crescents at the left, a
# leaf-roofed lantern shrine at the right, and a young tree at the back. Seed lanterns, team banners, moss and vines.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from be_parts import PAINT, strip, crescent, leaf_dome, finial, vine, banner, lancet_frame
from run_parts import fix, blades

ID = 'e_earth'
T = Shape(ID)
PAINT = dict(PAINT)
PAINT.update({'grass': ('#4f7434', 'fur'), 'soil': ('#5f4a34', 'leather')})
TOP = (0.0, 0.03, 0.78)      # where the boughs part
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'crown': ('body', TOP),
         'banL': ('crown', (-0.55, -0.29, 0.89)), 'banR': ('crown', (0.55, -0.29, 0.89)), 'posts': ('body', (1.0, 0, 0.1))}   # posts: lod.py keeps these thin parts whole
ARMS = {'F': (0, -1), 'R': (1, 0), 'B': (0, 1), 'L': (-1, 0)}


def curve(u, mat, bone, pts, rads, n=7, knots=True):
    for i in range(len(pts) - 1):
        u.limb(mat, bone, pts[i], pts[i + 1], rads[i], rads[i + 1], n=n)
        if knots and 0 < i < (9 if n > 6 else 2): u.ball(mat, bone, rads[i] * 1.0, pts[i], seg=n, rings=4 if n > 8 else 3)


def root(u, a, side, reach, h=0.42, r=0.1):
    """A great root arching out of the trunk along the arm at angle a, set `side` metres off its middle line."""
    c, s = math.cos(a), math.sin(a)
    P = lambda d, o, z: (c * d - s * o, s * d + c * o, z)
    curve(u, 'bark', 'body', [P(0.12, side * 0.4, h + 0.1), P(0.4, side * 0.8, h), P(0.72, side, h * 0.62), P(reach - 0.12, side * 1.02, 0.16), P(reach, side * 0.92, 0.0)],
          [r * 1.25, r, r * 0.86, r * 0.66, r * 0.3], n=6)


def tuft(u, bone, c, rx, ry, rz, mats, seed):
    """A mass of leaves: a flattened ball shingled with three rings of pointed leaves, darkest at the rim, lightest on top."""
    rnd = random.Random(seed); x, y, z = c
    u.ball(mats[0], bone, 1.0, (x, y, z), scale=(rx, ry, rz), rot=(0, 0, seed), seg=10, rings=6)
    for mat, th, n, L in ((mats[0], 74, 11, 0.21), (mats[1], 44, 8, 0.23), (mats[2], 15, 5, 0.21)):
        th = math.radians(th); items = []
        for i in range(n):
            a = 2 * math.pi * (i + rnd.uniform(-0.15, 0.15)) / n + th * 3; ca, sa = math.cos(a), math.sin(a); st, ct = math.sin(th), math.cos(th)
            p = (x + rx * st * ca, y + ry * st * sa, z + rz * ct + 0.012)
            nrm = (st * ca / rx, st * sa / ry, ct / rz); d = (rx * ct * ca + 0.15 * ca, ry * ct * sa + 0.15 * sa, -rz * st)
            items.append((p, d, nrm, L * rnd.uniform(0.9, 1.15), 0.2 if th > 0.4 else 0.17))
        blades(u, mat, bone, items, back=False)


def build(u):
    T.floor(u, 'soil')
    # grass mounded over every arm, rising to the trunk
    u.ball('grass', 'body', 1.0, (0, 0, 0.0), scale=(0.62, 0.62, 0.17), seg=12, rings=4)
    for k, (dx, dy) in ARMS.items():
        u.ball('grass', 'body', 1.0, (dx * 0.92, dy * 0.92, 0.01), scale=(0.47 if dx else 0.385, 0.47 if dy else 0.385, 0.095), seg=12, rings=4)
    # --- the roots, two to an arm (they cradle the glades) ---
    for k, side, reach in (('F', 0.3, 1.18), ('F', -0.3, 0.98), ('L', 0.31, 0.86), ('L', -0.31, 1.1), ('R', 0.31, 1.1), ('R', -0.31, 0.92), ('B', 0.31, 1.2), ('B', -0.31, 1.2)):
        root(u, math.atan2(ARMS[k][1], ARMS[k][0]), side, reach, h=0.4 if k != 'F' else 0.34, r=0.095)
    # --- the twisting trunk ---
    pts = [(0, 0, 0.05), (0.04, 0, 0.26), (-0.03, 0.03, 0.46), (0.03, 0.02, 0.64), TOP]
    rad = [0.3, 0.24, 0.21, 0.19, 0.17]
    curve(u, 'bark', 'body', pts, rad, n=10)
    for i in range(1):       # a ridge of pale living wood winding up it
        a0 = i * 2.6 + 0.4
        sp = [(math.cos(a0 + k * 0.6) * (0.27 - k * 0.02), math.sin(a0 + k * 0.6) * (0.27 - k * 0.02), 0.1 + k * 0.13) for k in range(6)]
        curve(u, 'wood', 'body', sp, [0.045, 0.042, 0.038, 0.034, 0.03, 0.026], n=5, knots=False)
    # the heartwood in its hollow, under a silver arch and crescent
    hy = -0.225
    u.ball('barkD', 'body', 1.0, (0.02, hy + 0.01, 0.4), scale=(0.12, 0.06, 0.17), seg=10, rings=6)
    u.ball('glow', 'body', 1.0, (0.02, hy - 0.035, 0.4), scale=(0.075, 0.04, 0.115), seg=9, rings=6)
    lancet_frame(u, 'silver', 'body', 0.26, 0.13, 0.13, (0.02, hy - 0.03, 0.27), width=0.035, thick=0.05)
    crescent(u, 'silver', 'body', 0.085, (0.02, hy - 0.04, 0.7), open_ang=math.pi / 2, thick=0.04, n=10)
    # --- the boughs and the canopy: a lobe over each side arm and the back one, the crown over the middle; the front arm stays open to the sky ---
    for (dx, dy), reach, z in (((-1, 0.12), 0.86, 1.0), ((1, 0.12), 0.86, 1.02), ((0.05, 1), 0.88, 1.12)):
        curve(u, 'bark', 'crown', [TOP, (dx * reach * 0.45, 0.02 + dy * reach * 0.45, 0.93), (dx * reach, 0.02 + dy * reach, z)], [0.11, 0.08, 0.045], n=7)
    g, l, t = 'leaf', 'leafL', 'roof'
    for c, r, m, sd in (((-0.95, 0.15, 1.07), (0.45, 0.41, 0.18), (t, t, g), 1), ((0.95, 0.15, 1.09), (0.45, 0.41, 0.18), (t, t, g), 2),
                           ((0.0, 0.94, 1.2), (0.45, 0.46, 0.19), (g, g, l), 3), 
                           ((-0.36, 0.08, 1.2), (0.33, 0.4, 0.18), (t, g, g), 5), ((0.36, 0.06, 1.22), (0.33, 0.4, 0.18), (t, g, g), 6),
                           ((0.0, 0.32, 1.38), (0.4, 0.36, 0.2), (t, g, g), 7), ((0.02, -0.14, 1.36), (0.4, 0.34, 0.2), (g, l, l), 8)):
        tuft(u, 'crown', c, *r, m, sd)
    # seed lanterns hanging from the boughs
    for (x, y, z) in ((-1.2, -0.12, 0.88), (1.27, -0.08, 0.9), (0.28, -0.4, 1.12)):
        u.limb('leaf', 'crown', (x, y, z + 0.14), (x, y, z + 0.03), 0.014, n=4)
        u.cyl('silver', 'crown', 0.018, 0.05, 0.04, (x, y, z + 0.02), n=7)
        u.ball('glow', 'crown', 1.0, (x, y, z - 0.045), scale=(0.052, 0.052, 0.07), seg=7, rings=4)
    # team banners hanging from the side boughs, clear of the stones and the shrine
    for sx, b in ((-1, 'banL'), (1, 'banR')):
        u.limb('bark', 'crown', (sx * 0.42, -0.0, 0.95), (sx * 0.56, -0.27, 0.9), 0.03, n=5)
        banner(u, b, (sx * 0.55, -0.29, 0.89), 0.24, 0.42)
    # --- front: the healing spring in its ring of moonstones ---
    sy = -1.0
    u.cyl('stoneD', 'body', 0.27, 0.25, 0.1, (0, sy, 0.07), n=14)
    u.cyl('glow', 'body', 0.215, 0.215, 0.02, (0, sy, 0.125), n=14)
    fix(u.torus('glowW', 'body', 0.12, 0.012, (0, sy, 0.137), seg=12, rseg=3))
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.2; big = 1.35 if i in (2, 5) else 1.0
        u.ball('moon', 'posts', 1.0, (math.cos(a) * 0.255, sy + math.sin(a) * 0.255, 0.12), scale=(0.082, 0.062, 0.07 * big), rot=(0, 0, a + math.pi / 2), seg=6, rings=4)
    for (x, y, a) in ((-0.1, sy - 0.06, 0.4), (0.1, sy + 0.08, 2.4)): u.cyl('leafL', 'body', 0.05, 0.05, 0.016, (x, y, 0.142), rot=(0, 0, a), n=8)
    # water spilling from the heartwood down to the spring
    strip(u, 'glow', 'body', [(0, 0.0), (0.03, 0.2), (-0.03, 0.42), (0.0, 0.6)], [0.07, 0.09, 0.08, 0.1], (0, -0.84, 0.13), rot=(-math.pi / 2 + 0.06, 0, 0), thick=0.03)
    for i, (x, y) in enumerate(((0.34, -1.3), (-0.05, -1.35), (0.16, -1.34))): u.box('stone', 'body', (0.14, 0.09, 0.05), (x, y, 0.045), rot=(0, 0, i * 0.7), bevel=0)
    # --- left: the standing stones round a moss ring ---
    for (x, y, h, r, a) in ((-1.28, 0.06, 0.6, 0.11, 0.35), (-1.0, 0.16, 0.5, 0.095, -0.1), (-1.31, -0.24, 0.36, 0.08, 0.6), (-0.88, -0.2, 0.24, 0.075, -0.3)):
        u.box('stone', 'posts', (r * 1.7, r * 1.15, h), (x, y, h / 2 + 0.02), rot=(0.04, -0.05, a), taper=(0.68, 0.75), bevel=0.02, seg=1)
        u.ball('moss', 'body', 1.0, (x, y, h + 0.01), scale=(r * 0.85, r * 0.75, 0.045), seg=7, rings=4)
        crescent(u, 'glow', 'posts', r * 0.55, (x + math.sin(a) * r * 0.6, y - math.cos(a) * r * 0.62, h * 0.62), rot=(0, 0, a), open_ang=math.pi / 2, thick=0.022, n=8)
    u.cyl('stone', 'body', 0.12, 0.1, 0.05, (-1.09, -0.12, 0.1), n=9)
    u.ball('glow', 'body', 0.055, (-1.09, -0.12, 0.17), seg=8, rings=5)
    # --- right: the lantern shrine under its leaf roof ---
    lx, ly = 1.09, -0.12
    u.cyl('stoneD', 'body', 0.25, 0.23, 0.1, (lx, ly, 0.08), n=10)
    u.cyl('stone', 'body', 0.2, 0.19, 0.05, (lx, ly, 0.15), n=10)
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.pi / 2
        u.limb('woodL', 'posts', (lx + math.cos(a) * 0.17, ly + math.sin(a) * 0.17, 0.15), (lx + math.cos(a) * 0.15, ly + math.sin(a) * 0.15, 0.58), 0.026, 0.02, n=6)
    u.lathe('silver', 'body', [(0.07, 0.17), (0.03, 0.22), (0.03, 0.27), (0.08, 0.31), (0.0, 0.31)], (lx, ly, 0), n=8)
    u.ball('glow', 'posts', 1.0, (lx, ly, 0.4), scale=(0.075, 0.075, 0.1), seg=9, rings=6)
    leaf_dome(u, 'roof', 'body', 0.23, 0.3, (lx, ly, 0.56), n=10, tipmat='leafL', tips=5, tiplen=0.12)
    # --- back: a young tree in a ring of flowers ---
    curve(u, 'bark', 'body', [(0.0, 1.08, 0.05), (0.03, 1.07, 0.4), (-0.02, 1.04, 0.72), (0.0, 1.0, 1.1)], [0.1, 0.07, 0.06, 0.05], n=7)
    for i in range(7):
        a = 2 * math.pi * i / 7
        u.ball('glowW' if i % 2 else 'leafL', 'body', 0.045 if i % 2 else 0.075, (math.cos(a) * 0.22, 1.08 + math.sin(a) * 0.22, 0.13), seg=5, rings=3)
    # vines on the trunk, bushes and flowers in the crooks
    vine(u, 'body', [(0.2 * math.cos(-2.2 + t * 0.75), 0.2 * math.sin(-2.2 + t * 0.75), 0.3 + t * 0.12) for t in range(4)], r=0.02, seed=2, leaf=0.12)
    for (x, y, s) in ((0.39, -0.36, 0.09), (-0.38, -0.38, 0.09), (1.3, 0.3, 0.08)):
        u.ball('moss', 'body', s, (x, y, 0.09), scale=(0.9, 0.9, 0.8), seg=7, rings=4)
        u.ball('glowW', 'body', 0.028, (x - 0.03, y - s * 0.7, 0.13), seg=5, rings=3)


def act_idle(u):
    for f, c, b in ((0, 0.0, 0.0), (12, 0.012, 0.1), (24, 0.0, 0.0), (36, -0.012, -0.1), (48, 0.0, 0.0)):
        u.key(f, {'crown': R(0, c, 0), 'banL': R(b, 0, 0), 'banR': R(-b, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.2)
