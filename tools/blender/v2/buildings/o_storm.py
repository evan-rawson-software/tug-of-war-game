# Wyvern Roost (Orcs, Storm, spawner of Wyvern Riders; 2x1). A tall crag of stacked rock cut with storm runes, a
# great stick nest on top where a wyvern crouches with its wings half spread, an iron lightning rod with a crackling
# bolt beside it, a perch beam with a hanging skull, a hide rider's tent, a rack of barbed harpoons and a war banner.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
import bo_parts as bp

ID = 'o_storm'
W, D = 1.72, 0.82
CX, CY = 0.45, 0.02
N = Vector((CX, CY, 0.86))       # the nest's floor
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (0.02, 0.24, 1.1)),
         'whead': ('body', tuple(N + Vector((0, -0.12, 0.3)))),
         'wing_R': ('body', tuple(N + Vector((-0.08, 0.0, 0.22)))), 'wing_L': ('body', tuple(N + Vector((0.08, 0.0, 0.22))))}

def wyvern(u):
    P = lambda x, y, z: tuple(N + Vector((x, y, z)))
    u.ball('wyv', 'body', 1.0, P(0, 0.03, 0.17), scale=(0.12, 0.17, 0.11), rot=(-0.3, 0, 0), seg=12, rings=8)
    u.ball('wyvB', 'body', 1.0, P(0, -0.04, 0.13), scale=(0.08, 0.1, 0.07), seg=8, rings=6)
    for i in range(4):   # spines down the back
        u.spike('bone', 'body', P(0, 0.0 + i * 0.06, 0.27 - i * 0.03), P(0, 0.05 + i * 0.06, 0.34 - i * 0.03), 0.02, 4)
    bp.sweep(u, 'wyv', 'body', [P(0, -0.08, 0.2), P(0, -0.14, 0.28), P(0, -0.15, 0.36)], [0.065, 0.05, 0.045], n=8)
    H = 'whead'
    u.ball('wyv', H, 1.0, P(0, -0.18, 0.4), scale=(0.055, 0.075, 0.05), seg=10, rings=6)
    u.limb('wyv', H, P(0, -0.22, 0.41), P(0, -0.33, 0.39), 0.04, 0.022, n=7)
    u.limb('wyvB', H, P(0, -0.21, 0.37), P(0, -0.31, 0.35), 0.028, 0.014, n=6)      # jaw, open
    for sx in (-1, 1):
        u.spike('bone', H, P(sx * 0.03, -0.15, 0.43), P(sx * 0.07, -0.03, 0.5), 0.018, 5)
        u.ball('glow', H, 0.012, P(sx * 0.035, -0.22, 0.425), seg=5, rings=3)
        u.spike('bone', H, P(sx * 0.012, -0.31, 0.375), P(sx * 0.012, -0.31, 0.35), 0.008, 4)
    # wings half spread, team membranes on bone fingers
    for sx, bn in ((-1, 'wing_R'), (1, 'wing_L')):
        S = Vector(P(sx * 0.08, 0.0, 0.22)); El = Vector(P(sx * 0.22, 0.06, 0.46)); T = Vector(P(sx * 0.36, 0.12, 0.36))
        F1 = Vector(P(sx * 0.32, 0.16, 0.16)); F2 = Vector(P(sx * 0.2, 0.16, 0.08))
        u.limb('wyv', bn, tuple(S), tuple(El), 0.03, 0.025, n=6)
        u.limb('wyv', bn, tuple(El), tuple(T), 0.022, 0.012, n=5)
        u.spike('bone', bn, tuple(El), tuple(El + Vector((sx * 0.02, -0.02, 0.07))), 0.02, 4)
        for F in (F1, F2):
            u.limb('wyvD', bn, tuple(El), tuple(F), 0.012, 0.008, n=4)
        u.poly('team', bn, [tuple(S), tuple(El), tuple(T), tuple(F1), tuple(F2), tuple(S + Vector((0, 0.1, -0.08)))], solid=0.018)
    # tail down the back of the crag
    bp.sweep(u, 'wyv', 'body', [P(0, 0.17, 0.12), P(0.02, 0.3, 0.04), P(0.06, 0.38, -0.12), P(0.08, 0.36, -0.3), P(0.06, 0.32, -0.38)], [0.05, 0.04, 0.03, 0.02, 0.0], n=6)
    u.spike('bone', 'body', P(0.08, 0.36, -0.3), P(0.13, 0.4, -0.33), 0.02, 4)
    # legs gripping the rim
    for sx in (-1, 1):
        u.limb('wyv', 'body', P(sx * 0.08, -0.02, 0.12), P(sx * 0.12, -0.12, 0.06), 0.035, 0.022, n=6)
        for k in (-1, 0, 1):
            u.spike('bone', 'body', P(sx * 0.12, -0.12, 0.06), P(sx * 0.12 + k * 0.025, -0.17, 0.04), 0.01, 4)

def build(u):
    u.ball('dirt', 'body', 1.0, (0.05, 0.05, -0.03), scale=(0.82, 0.38, 0.06), seg=16, rings=6)
    # the crag: three stacked, leaning tiers of rock with storm runes, boulders at the foot
    tiers = [(0.36, 0.3, 0.36, 0.0, 0.0), (0.29, 0.23, 0.3, 0.02, 0.36), (0.23, 0.2, 0.22, -0.01, 0.66)]
    for i, (rb, rt, h, dx, z) in enumerate(tiers):
        u.cyl('rock' if i % 2 == 0 else 'rockD', 'body', rb, rt, h, (CX + dx, CY + (0.01 if i == 1 else 0), z + h / 2), rot=(0.03 * (i - 1), -0.04 * i, i * 0.7), n=7, bevel=0.03)
    for (x, y, s, sd) in ((0.12, -0.12, 0.11, 1), (0.7, -0.2, 0.1, 2), (0.78, 0.15, 0.09, 3), (0.22, 0.25, 0.1, 4)):
        bp.rock(u, (x, y, 0.04), s, seed=sd)
    for (z, a) in ((0.18, 0.0), (0.5, -0.02)):   # zigzag storm runes cut into the front
        pts = [(-0.05, 0.05), (0.01, 0.02), (-0.02, -0.02), (0.05, -0.06)]
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            u.limb('glow', 'body', (CX + ax + a, CY - (0.29 if z < 0.3 else 0.215), z + az), (CX + bx + a, CY - (0.29 if z < 0.3 else 0.215), z + bz), 0.013, n=4)
    # the stick nest
    u.lathe('wood', 'body', [(0.12, 0.0), (0.24, 0.04), (0.28, 0.12), (0.24, 0.14), (0.14, 0.08), (0.0, 0.08)], tuple(N + Vector((0, 0, -0.02))), n=12)
    for i in range(14):
        a = i * 2 * math.pi / 14
        p = N + Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 0.09))
        d = Vector((-math.sin(a), math.cos(a), 0.15 * ((i % 3) - 1)))
        u.limb('bark', 'body', tuple(p - d * 0.13), tuple(p + d * 0.13), 0.012, n=4)
    for k, (dx, dy) in enumerate(((0.12, 0.08), (0.17, 0.0))):
        u.ball('egg', 'body', 1.0, tuple(N + Vector((dx, dy, 0.1))), scale=(0.045, 0.045, 0.06), seg=8, rings=6)
    wyvern(u)
    # lightning rod with a crackling bolt
    rb, rt = Vector((CX + 0.27, CY - 0.06, 0.55)), Vector((CX + 0.31, CY - 0.06, 1.42))
    u.limb('ironD', 'body', tuple(rb), tuple(rt), 0.022, 0.016, n=6)
    for k in (-1, 1):
        u.spike('iron', 'body', tuple(rt - Vector((0, 0, 0.06))), tuple(rt + Vector((k * 0.07, 0, 0.05))), 0.014, 4)
    u.spike('iron', 'body', tuple(rt), tuple(rt + Vector((0, 0, 0.12))), 0.016, 4)
    for z in (0.75, 1.05):
        u.torus('rope', 'body', 0.03, 0.012, (CX + 0.27 + (z - 0.55) * 0.046, CY - 0.06, z), seg=8, rseg=4)
    bolt = [(0.0, 1.4), (0.07, 1.3), (0.01, 1.2), (0.09, 1.08), (0.03, 0.98)]
    for (ax, az), (bx, bz) in zip(bolt, bolt[1:]):
        u.limb('glow', 'body', (CX + 0.31 + ax, CY - 0.1, az), (CX + 0.31 + bx, CY - 0.1, bz), 0.016, n=4)
    # perch beam with a hanging wyvern skull
    u.limb('woodD', 'body', (CX - 0.12, CY - 0.05, 0.74), (CX - 0.5, CY - 0.12, 0.9), 0.03, n=6)
    u.limb('rope', 'body', (CX - 0.45, CY - 0.11, 0.88), (CX - 0.45, CY - 0.11, 0.7), 0.008, n=4)
    bp.skull(u, (CX - 0.45, CY - 0.12, 0.64), 1.0, (0, -1, 0))
    # the riders' tent, back left
    tx, ty = -0.42, 0.14
    u.cyl('hide', 'body', 0.26, 0.03, 0.56, (tx, ty, 0.28), n=9)
    u.cyl('team', 'body', 0.205, 0.15, 0.12, (tx, ty, 0.17), n=9)
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.4
        u.limb('bone', 'body', (tx + math.cos(a) * 0.25, ty + math.sin(a) * 0.25, 0.0), (tx - math.cos(a) * 0.06, ty - math.sin(a) * 0.06, 0.72), 0.014, n=4)
    u.plate('black', 'body', [(-0.07, 0), (0.07, 0), (0.0, 0.22)], (tx + 0.05, ty - 0.235, 0.0), rot=(0, 0, -0.25), thick=0.02)
    # harpoon rack, front middle
    hx, hy = -0.12, -0.24
    for dx in (-0.16, 0.16):
        u.limb('woodD', 'body', (hx + dx, hy, 0.0), (hx + dx, hy, 0.3), 0.018, n=5)
    u.limb('wood', 'body', (hx - 0.2, hy, 0.27), (hx + 0.2, hy, 0.27), 0.016, n=5)
    for i, dx in enumerate((-0.11, -0.04, 0.04, 0.11)):
        b = Vector((hx + dx, hy + 0.08, 0.0)); t = Vector((hx + dx * 1.3, hy - 0.04, 0.62 + 0.03 * (i % 2)))
        u.limb('wood', 'body', tuple(b), tuple(t), 0.011, n=4)
        u.spike('steel', 'body', tuple(t - (t - b).normalized() * 0.01), tuple(t + (t - b).normalized() * 0.1), 0.022, 4)
        u.spike('steel', 'body', tuple(t - (t - b).normalized() * 0.02), tuple(t - (t - b).normalized() * 0.07 + Vector((0.03, 0, 0))), 0.01, 3)
    u.torus('rope', 'body', 0.06, 0.018, (hx + 0.05, hy - 0.06, 0.02), seg=10, rseg=4)
    # war banner between tent and crag
    bp.banner(u, (0.02, 0.24, 0.0), 1.12, 0.26, 0.4)

def act_idle(u):
    for f, a, w, h in ((0, 0.0, 0.0, 0.0), (12, 0.06, 0.2, 0.06), (24, 0.12, 0.05, -0.04), (36, 0.06, 0.22, 0.0), (48, 0.0, 0.0, 0.0)):
        u.key(f, {'flag': R(0, 0, a), 'wing_R': R(0, w, 0), 'wing_L': R(0, -w, 0), 'whead': R(h, 0, h * 2)})

if __name__ == '__main__':
    p = dict(bp.PAINT); p.update({'wyv': ('#4f6e2e', 'skin'), 'wyvD': ('#3a5222', 'skin'), 'wyvB': ('#b8a268', 'bone'), 'egg': ('#c9c6a8', 'bone')})
    u = Unit(ID, BONES, p)
    build(u)
    u.finish([('idle', act_idle, True)])
