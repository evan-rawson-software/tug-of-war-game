# Heartwood Grove (Elves, Earth, aura: regeneration; 2x1). One ancient twisting tree on great arching roots, its broad
# layered canopy of green and elven teal spread wide over the plinth. In a hollow of the trunk glows the heartwood
# itself under a silver crescent; at its foot a healing spring glows in a ring of moonstones. Silver seed-lanterns
# hang from the boughs, team banners from the lower limbs, vines climb the trunk; moss-capped standing stones with
# glowing crescents stand at the left and a slender leaf-roofed lantern shrine at the right.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc
from be_parts import PAINT, strip, crescent, leaf_dome, finial, vine, leaf_cluster, banner, lancet_plate

ID = 'e_earth'
W, D = 1.72, 0.82
TX, TY = 0.04, 0.1          # trunk foot
TOP = (0.06, 0.1, 0.66)     # where the boughs part
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'crown': ('body', TOP),
         'banL': ('crown', (-0.36, -0.05, 0.8)), 'banR': ('crown', (0.36, -0.05, 0.8))}


def build(u):
    rnd = random.Random(7)
    # mossy ground with a few flagstones
    u.ball('moss', 'body', 1.0, (0, 0.02, -0.02), scale=(0.84, 0.4, 0.045), seg=16, rings=6)
    for (x, y, a) in ((-0.3, -0.3, 0.3), (-0.15, -0.33, -0.2), (0.33, -0.3, 0.5)):
        u.box('stone', 'body', (0.11, 0.08, 0.025), (x, y, 0.012), rot=(0, 0, a), bevel=0.01)
    # great arching roots, flattened toward Y so they stay on the plinth
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.35 + rnd.uniform(-0.2, 0.2)
        c, s = math.cos(a), math.sin(a) * 0.6
        L = rnd.uniform(0.3, 0.42)
        p0 = (TX + c * 0.1, TY + s * 0.1, 0.24)
        p1 = (TX + c * (0.14 + L * 0.4), TY + s * (0.14 + L * 0.4), 0.14)
        p2 = (TX + c * (0.14 + L), TY + s * (0.14 + L), 0.0)
        u.limb('bark', 'body', p0, p1, 0.075, 0.05, n=7)
        u.limb('bark', 'body', p1, p2, 0.05, 0.015, n=6)
    # the twisting trunk
    pts = [(TX, TY, 0.0), (TX + 0.03, TY - 0.01, 0.18), (TX - 0.02, TY + 0.02, 0.36), (TX + 0.03, TY, 0.52), TOP]
    rad = [0.19, 0.16, 0.14, 0.13, 0.11]
    for i in range(len(pts) - 1):
        u.limb('bark', 'body', pts[i], pts[i + 1], rad[i], rad[i + 1], n=9)
        u.ball('bark', 'body', rad[i + 1], pts[i + 1], seg=9, rings=5)
    for i in range(2):   # twisting ridges of pale living wood
        a0 = i * 2.1
        sp = [(TX + math.cos(a0 + k * 0.7) * (0.17 - k * 0.012), TY + math.sin(a0 + k * 0.7) * (0.15 - k * 0.01), 0.04 + k * 0.11) for k in range(6)]
        for k in range(5):
            u.limb('wood', 'body', sp[k], sp[k + 1], 0.03, 0.026, n=5)
    # the heartwood hollow at the front: dark knot, glowing heart, silver crescent over it
    hy = TY - 0.15
    u.ball('barkD', 'body', 1.0, (TX + 0.01, hy + 0.01, 0.3), scale=(0.075, 0.03, 0.105), seg=10, rings=6)
    u.ball('glow', 'body', 1.0, (TX + 0.01, hy - 0.012, 0.3), scale=(0.045, 0.025, 0.065), seg=8, rings=5)
    crescent(u, 'silver', 'body', 0.075, (TX + 0.01, hy - 0.03, 0.39), open_ang=-math.pi / 2, thick=0.02, n=12)
    for (dx, dz) in ((-0.07, 0.15), (0.08, 0.46), (-0.05, 0.5)):    # glowing rune marks on the bark
        strip(u, 'glow', 'body', [(0, 0), (0.015, 0.03), (0.0, 0.06), (0.018, 0.09)], 0.016, (TX + dx, TY - 0.13 - abs(dx) * 0.2, dz), thick=0.012)
    vine(u, 'body', [(TX - 0.16, TY - 0.06, 0.02), (TX - 0.15, TY - 0.08, 0.15), (TX - 0.12, TY - 0.12, 0.28), (TX - 0.1, TY - 0.11, 0.42), (TX - 0.06, TY - 0.11, 0.56)], seed=2)
    vine(u, 'body', [(TX + 0.17, TY + 0.02, 0.02), (TX + 0.15, TY - 0.06, 0.2), (TX + 0.13, TY - 0.08, 0.38), (TX + 0.11, TY - 0.04, 0.55)], seed=5)
    # boughs and the broad layered canopy
    canopy = [(-0.02, 0.12, 1.2, 0.3, ('leaf', 'roof')), (-0.4, 0.06, 1.02, 0.26, ('leafL', 'leaf')), (0.4, 0.1, 1.05, 0.27, ('roof', 'leafL')),
              (-0.57, 0.1, 0.86, 0.17, ('leaf', 'roofD')), (0.57, 0.05, 0.88, 0.17, ('leafL', 'roof')), (-0.17, -0.1, 1.04, 0.22, ('leafL', 'leaf')),
              (0.2, 0.24, 1.14, 0.22, ('roofD', 'leaf')), (0.18, -0.06, 0.98, 0.19, ('leaf', 'leafL'))]
    for i, (x, y, z, s, m) in enumerate(canopy):
        mid = (TOP[0] + (x - TOP[0]) * 0.5, TOP[1] + (y - TOP[1]) * 0.5, TOP[2] + (z - TOP[2]) * 0.3 + 0.04)
        r0 = 0.07 if s > 0.2 else 0.05
        u.limb('bark', 'crown', TOP, mid, r0, r0 * 0.7, n=7)
        u.limb('bark', 'crown', mid, (x, y, z - s * 0.4), r0 * 0.7, r0 * 0.35, n=6)
        u.ball('bark', 'crown', r0 * 0.7, mid, seg=6, rings=4)
        leaf_cluster(u, 'crown', (x, y, z), s, mats=m, seed=10 + i, n=3, seg=8)
    # silver seed-lanterns hanging from the boughs
    for (x, y, z) in ((-0.5, -0.06, 0.8), (0.5, -0.04, 0.8), (-0.12, -0.2, 0.9), (0.26, -0.16, 0.86)):
        u.limb('leaf', 'crown', (x, y, z + 0.12), (x, y, z + 0.03), 0.011, n=5)
        u.cyl('silver', 'crown', 0.012, 0.035, 0.03, (x, y, z + 0.02), n=8)
        u.ball('glow', 'crown', 1.0, (x, y, z - 0.03), scale=(0.035, 0.035, 0.05), seg=8, rings=5)
        u.spike('silver', 'crown', (x, y, z - 0.07), (x, y, z - 0.11), 0.012, 5)
    # team banners hanging from the lower limbs
    for sx, b in ((-1, 'banL'), (1, 'banR')):
        x = sx * 0.36 + 0.03
        u.limb('bark', 'crown', (x - 0.1, -0.03, 0.83), (x + 0.1, -0.06, 0.81), 0.02, n=6)
        banner(u, b, (x, -0.06, 0.8), 0.14, 0.3)
    # the healing spring at the foot: glowing water in a ring of moonstones
    sx0, sy0 = TX - 0.02, -0.25
    u.ball('glow', 'body', 1.0, (sx0, sy0, 0.02), scale=(0.17, 0.09, 0.02), seg=14, rings=4)
    for i in range(8):
        a = 2 * math.pi * i / 8
        u.ball('moon', 'body', 1.0, (sx0 + math.cos(a) * 0.19, sy0 + math.sin(a) * 0.1, 0.025), scale=(0.045, 0.036, 0.03), rot=(0, 0, a), seg=6, rings=4)
    for (x, a) in ((sx0 - 0.08, 0.4), (sx0 + 0.09, -0.6)):
        u.feather('leafL', 'body', 0.07, 0.04, (x, sy0, 0.03), (math.cos(a), math.sin(a), 0.05), up=(0, 0, 1))
    # moss-capped standing stones with glowing crescents, left
    for (x, y, h, r, a) in ((-0.64, 0.1, 0.42, 0.075, 0.1), (-0.42, 0.27, 0.3, 0.06, -0.3), (-0.8, -0.06, 0.22, 0.05, 0.4)):
        u.box('stone', 'body', (r * 1.6, r * 1.2, h), (x, y, h / 2), rot=(0.04, -0.05, a), taper=(0.7, 0.75), bevel=0.02)
        u.ball('moss', 'body', 1.0, (x, y, h - 0.005), scale=(r * 0.85, r * 0.75, 0.035), seg=8, rings=4)
        crescent(u, 'glow', 'body', r * 0.45, (x - math.sin(a) * 0.0, y - r * 0.62, h * 0.55), rot=(0, 0, a), open_ang=math.pi / 2, thick=0.012, n=10)
    # slender leaf-roofed lantern shrine, right
    lx, ly = 0.62, -0.13
    u.cyl('stoneD', 'body', 0.09, 0.08, 0.05, (lx, ly, 0.025), n=10)
    for i in range(3):
        a = 2 * math.pi * i / 3 + math.pi / 2
        u.limb('silver', 'body', (lx + math.cos(a) * 0.06, ly + math.sin(a) * 0.06, 0.05), (lx + math.cos(a) * 0.055, ly + math.sin(a) * 0.055, 0.46), 0.014, n=6)
    u.ball('glow', 'body', 1.0, (lx, ly, 0.36), scale=(0.045, 0.045, 0.06), seg=8, rings=5)
    leaf_dome(u, 'roof', 'body', 0.1, 0.2, (lx, ly, 0.46), n=10, tipmat='leafL', tips=5, tiplen=0.07)
    finial(u, 'body', (lx, ly, 0.64), h=0.1, R=0.04)
    u.ball('moss', 'body', 1.0, (0.8, 0.2, 0.03), scale=(0.06, 0.05, 0.05), seg=7, rings=4)
    u.ball('stoneD', 'body', 1.0, (0.45, 0.3, 0.03), scale=(0.06, 0.05, 0.045), seg=7, rings=4)


def act_idle(u):
    for f, c, b in ((0, 0.0, 0.0), (12, 0.012, 0.1), (24, 0.0, 0.0), (36, -0.012, -0.1), (48, 0.0, 0.0)):
        u.key(f, {'crown': R(0, c, 0), 'banL': R(b, 0, 0), 'banR': R(-b, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, dict(PAINT))
    build(u)
    u.finish([('idle', act_idle, True)])
