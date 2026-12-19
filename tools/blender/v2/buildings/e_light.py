# Moonwell (Elves, Light aura, Gold 3x3, built at 2x2): a round moonstone well on a stepped platform, its pool
# glowing with light round a silver lotus pedestal that holds a shining orb. Four slender living-wood pillars with leaf
# caps and crescent finials, joined by pointed elven arches, send curved branches up to a silver crown; above it a
# great crescent moon floats and bobs. Team banners hang on the front pillars; vines, moonflowers and leaf bushes.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from be_parts import PAINT, strip, crescent, lancet_pts, leaf_dome, finial, vine, roots, leaf_cluster, banner
from bd_parts import _fix

ID = 'e_light'
W, D = 1.72, 1.72
PR = 0.62                                   # pillar ring radius
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'banL': ('body', (-0.44, -0.5, 0.9)), 'banR': ('body', (0.44, -0.5, 0.9)),
         'moon': ('body', (0, 0, 1.72)), 'orb': ('body', (0, 0, 0.66))}


def ring(u, mat, bone, Rr, r, loc, rot=(0, 0, 0), seg=24, rseg=6, arc=1.0):
    return _fix(u.torus(mat, bone, Rr, r, loc, rot=rot, seg=seg, rseg=rseg, arc=arc))


def build(u):
    # stepped moonstone platform with a gold inlay and front steps
    u.cyl('stoneD', 'body', 0.74, 0.72, 0.07, (0, 0, 0.035), n=24)
    u.cyl('stone', 'body', 0.69, 0.67, 0.05, (0, 0, 0.095), n=24)
    ring(u, 'gold', 'body', 0.68, 0.016, (0, 0, 0.12), seg=24, rseg=3)
    for i, (w, y, z) in enumerate(((0.46, -0.77, 0.025), (0.38, -0.71, 0.07))):
        u.box('stone' if i else 'stoneD', 'body', (w, 0.12, 0.05), (0, y, z), bevel=0.012, seg=1)
    # the well: carved moonstone basin, gold rim, crescents round its face
    u.lathe('moon', 'body', [(0.48, 0.1), (0.6, 0.1), (0.63, 0.19), (0.6, 0.25), (0.51, 0.25), (0.48, 0.16)], (0, 0, 0), n=24)
    ring(u, 'gold', 'body', 0.555, 0.02, (0, 0, 0.255), seg=24, rseg=4)
    for k in range(4):
        a = -math.pi / 2 + k * math.pi / 2
        crescent(u, 'glow', 'body', 0.05, (math.cos(a) * 0.625, math.sin(a) * 0.625, 0.175), rot=(0, 0, a + math.pi / 2),
                 open_ang=math.pi / 2, thick=0.016, width=0.34, n=10)
    # the glowing pool, ripples of light
    u.cyl('ice', 'body', 0.5, 0.5, 0.02, (0, 0, 0.2), n=28)
    u.cyl('glow', 'body', 0.36, 0.36, 0.02, (0, 0, 0.205), n=24)
    for rr in (0.42,):
        ring(u, 'glowW', 'body', rr, 0.014, (0, 0, 0.214), seg=20, rseg=3)
    # silver lotus pedestal holding the orb
    u.lathe('moon', 'body', [(0.11, 0.2), (0.08, 0.26), (0.045, 0.34), (0.04, 0.48), (0.07, 0.52), (0.0, 0.53)], (0, 0, 0), n=10)
    ring(u, 'silver', 'body', 0.05, 0.012, (0, 0, 0.42), seg=10, rseg=4)
    for i in range(6):
        a = i * math.pi / 3
        u.feather('silver' if i % 2 else 'leafL', 'body', 0.16, 0.07, (math.cos(a) * 0.04, math.sin(a) * 0.04, 0.52),
                  (math.cos(a), math.sin(a), 0.9), up=(0, 0, 1))
    u.ball('glowW', 'orb', 0.075, (0, 0, 0.64), seg=12, rings=8)
    ring(u, 'gold', 'orb', 0.1, 0.01, (0, 0, 0.64), rot=(1.2, 0, 0.4), seg=18, rseg=4)
    for i in range(3):   # light spilling from the lotus into the pool
        a = i * 2 * math.pi / 3 + 0.5
        pts = [(0.05, 0.52), (0.13, 0.5), (0.19, 0.42), (0.22, 0.3), (0.23, 0.21)]
        strip(u, 'glow', 'body', pts, [0.05, 0.045, 0.04, 0.035, 0.03], (0, 0, 0), rot=(0, 0, a), thick=0.015)
    # four living-wood pillars with leaf caps and crescent finials
    pil = []
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        x, y = math.cos(a) * PR, math.sin(a) * PR
        pil.append((x, y))
        u.cyl('stoneD', 'body', 0.085, 0.075, 0.08, (x, y, 0.16), n=8)
        u.limb('woodL', 'body', (x, y, 0.15), (x * 0.98, y * 0.98, 1.02), 0.052, 0.04, n=8)
        for z in (0.32, 0.86):
            u.cyl('silver', 'body', 0.06, 0.06, 0.035, (x, y, z), n=8)
        u.ball('gold', 'body', 0.045, (x * 0.98, y * 0.98, 1.0), scale=(1, 1, 0.6), seg=8, rings=5)
        leaf_dome(u, 'roof', 'body', 0.1, 0.22, (x * 0.98, y * 0.98, 1.02), n=8, tipmat='leaf', tips=3)
        finial(u, 'body', (x * 0.98, y * 0.98, 1.22), h=0.14, R=0.06)
        vine(u, 'body', [(x + 0.05 * math.cos(t * 2.2), y + 0.05 * math.sin(t * 2.2), 0.18 + t * 0.17) for t in range(5)], seed=i + 1, leaf=0.07)
        roots(u, 'body', (x, y, 0.12), 0.06, 2, 0.1, seed=10 + i, ang0=a)
    # pointed elven arches joining the pillars
    for i, (lx, ly, rz) in enumerate(((0, -PR * 0.707, 0), (PR * 0.707, 0, math.pi / 2), (0, PR * 0.707, math.pi), (-PR * 0.707, 0, -math.pi / 2))):
        pts = lancet_pts(PR * 1.414, 0.3, 0, 7)
        strip(u, 'woodL', 'body', pts, 0.055, (lx, ly, 0.9), rot=(0, 0, rz), thick=0.045)
        strip(u, 'gold', 'body', pts[2:-2], 0.02, (lx, ly, 0.9), rot=(0, 0, rz), thick=0.055)
        crescent(u, 'silver', 'body', 0.06, (lx, ly, 1.23), rot=(0, 0, rz), open_ang=math.pi / 2, thick=0.05, n=10)
    # curved branches rising from the pillars to a silver crown
    for (x, y) in pil:
        pts = []
        for k in range(6):
            t = k / 5
            s = 0.95 * (1 - t) + 0.12 * t
            pts.append((x * s, y * s, 1.02 + 0.42 * math.sin(t * math.pi / 2)))
        for k in range(5):
            u.limb('bark', 'body', pts[k], pts[k + 1], 0.034 - k * 0.004, 0.03 - k * 0.004, n=6)
        u.feather('leaf', 'body', 0.13, 0.055, pts[1], (x * 0.3, y * 0.3, -0.6), up=(0, 0, 1))
        u.feather('leafL', 'body', 0.11, 0.05, pts[3], (-y * 0.4, x * 0.4, -0.3), up=(0, 0, 1))
    ring(u, 'silver', 'body', 0.1, 0.025, (0, 0, 1.45), seg=16, rseg=5)
    u.cyl('gold', 'body', 0.07, 0.1, 0.06, (0, 0, 1.47), n=12)
    for i in range(6):
        a = i * math.pi / 3
        u.spike('silver', 'body', (math.cos(a) * 0.08, math.sin(a) * 0.08, 1.49), (math.cos(a) * 0.12, math.sin(a) * 0.12, 1.58), 0.02, n=5)
    u.spike('glow', 'body', (0, 0, 1.42), (0, 0, 1.2), 0.035, n=6)            # a drop of light hanging under the crown
    # the floating crescent moon
    crescent(u, 'silver', 'moon', 0.24, (0, 0.03, 1.74), rot=(0, 0, 0), open_ang=math.pi / 2 + 0.6, thick=0.05, width=0.4, n=14)
    crescent(u, 'glow', 'moon', 0.215, (0, -0.005, 1.745), rot=(0, 0, 0), open_ang=math.pi / 2 + 0.6, thick=0.03, width=0.3, n=14)
    u.ball('glowW', 'moon', 0.045, (0.1, -0.01, 1.83), seg=10, rings=6)
    # team banners on the front pillars
    banner(u, 'banL', (pil[2][0] + 0.0, pil[2][1] - 0.07, 0.9), 0.16, 0.42)
    banner(u, 'banR', (pil[3][0] + 0.0, pil[3][1] - 0.07, 0.9), 0.16, 0.42)
    # leaf bushes and moonflowers round the platform (front-left corner and back corners left clear)
    for (x, y, s, sd) in ((0.72, -0.05, 0.13, 1), (-0.72, 0.1, 0.12, 2), (0.3, 0.7, 0.12, 3), (0.6, -0.5, 0.09, 5)):
        leaf_cluster(u, 'body', (x, y, 0.1), s, seed=sd, seg=6, n=2)
        for k in range(2):
            fx, fy = x + (k - 0.5) * s * 0.9, y - s * 0.5
            u.ball('glowW', 'body', 0.03, (fx, fy, 0.16 + s * 0.4), seg=6, rings=4)


def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        ph = f / 48 * 2 * math.pi
        u.key(f, {'moon': {'l': (0, 0, 0.045 * math.sin(ph)), 'r': (0, 0.06 * math.sin(ph), 0.12 * math.sin(ph + 1))},
                  'orb': {'l': (0, 0, 0.02 * math.sin(ph + 1.5)), 's': (1 + 0.06 * math.sin(ph * 2),) * 3},
                  'banL': R(0.07 * math.sin(ph), 0, 0.06 * math.sin(ph)),
                  'banR': R(-0.06 * math.sin(ph + 1), 0, -0.07 * math.sin(ph + 1))})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
