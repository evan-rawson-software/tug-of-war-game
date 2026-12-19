# Pikeyard (Humans, Earth, spawns the Pikeman): a half-timbered barracks with a round watchtower, and in its yard
# a great rack of crossed pikes, an armour stand with the Pikeman's kettle helm and tabard, and a mossy rune stone.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from bh_parts import HUMAN_PAINT, gable, tower, banner, door, window, timber_face, pennant

ID = 'h_earth'
W, D = 0.82, 1.72
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (-0.27, 0.15, 1.0)), 'ban_L': ('body', (0.24, 0.06, 0.5)), 'ban_R': ('body', (-0.11, 0.06, 0.5)),
         'gate': ('body', (0.2, -0.84, 0.42))}


def build(u):
    # packed-earth yard
    u.box('earth', 'body', (0.78, 1.66, 0.03), (0, 0, 0.015), bevel=0.012, seg=1)
    # --- barracks at the back: stone footing, whitewashed half-timber walls, slate gable roof ---
    bx0, bx1, by0, by1 = -0.35, 0.35, 0.1, 0.64
    cy = (by0 + by1) / 2
    u.box('stoneD', 'body', (0.74, 0.58, 0.12), (0, cy, 0.09), bevel=0.02, seg=1)
    u.box('plaster', 'body', (0.7, 0.54, 0.34), (0, cy, 0.32), bevel=0.015, seg=1)
    timber_face(u, 'body', bx0 + 0.02, bx1 - 0.02, by0, 0.15, 0.49, posts=4)
    for sx in (-1, 1):
        u.box('woodD', 'body', (0.04, 0.04, 0.36), (sx * 0.35, by0, 0.32), bevel=0.008, seg=1)
    gable(u, 'body', 0, cy, 0.49, 0.7, 0.54, 0.3, axis='X', over=0.04)
    door(u, 'body', 0.06, by0, 0.12, 0.13, 0.25)
    window(u, 'body', 0.24, by0 - 0.01, 0.33, shutters='slateD')
    # chimney with a warm glow
    u.box('stoneB', 'body', (0.11, 0.11, 0.34), (0.22, cy + 0.12, 0.78), bevel=0.012, seg=1)
    u.box('stoneD', 'body', (0.14, 0.14, 0.04), (0.22, cy + 0.12, 0.96), bevel=0.01, seg=1)
    u.box('glow', 'body', (0.07, 0.07, 0.02), (0.22, cy + 0.12, 0.985), bevel=0)
    # banners hanging under the eave, either side of the door
    banner(u, 'ban_L', 0.24, by0 - 0.04, 0.5, 0.12, 0.2, tail='point')
    banner(u, 'ban_R', -0.11, by0 - 0.04, 0.5, 0.12, 0.2, tail='point')
    # --- round watchtower at the barracks' front-left corner ---
    top = tower(u, 'body', -0.27, 0.15, 0.0, 0.12, 0.74, roof_h=0.0, crenel=True, windows=(0.0, -0.9))
    pennant(u, 'flag', -0.27, 0.15, top, 1.12, length=0.26)
    # --- low stone yard walls with a gatepost at the front right ---
    u.box('stoneB', 'body', (0.08, 0.86, 0.16), (0.34, -0.37, 0.09), bevel=0.02, seg=1)
    u.box('stoneD', 'body', (0.1, 0.88, 0.03), (0.34, -0.37, 0.18), bevel=0.01, seg=1)
    u.box('stoneB', 'body', (0.08, 0.5, 0.16), (-0.34, -0.15, 0.09), bevel=0.02, seg=1)
    u.box('stoneD', 'body', (0.1, 0.52, 0.03), (-0.34, -0.15, 0.18), bevel=0.01, seg=1)
    u.box('stone', 'body', (0.13, 0.13, 0.44), (0.3, -0.76, 0.22), bevel=0.02, seg=1)
    u.box('stoneD', 'body', (0.16, 0.16, 0.05), (0.3, -0.76, 0.465), bevel=0.012, seg=1)
    u.ball('gold', 'body', 0.04, (0.3, -0.76, 0.52), seg=8, rings=6)
    u.limb('woodD', 'body', (0.3, -0.83, 0.42), (0.12, -0.83, 0.42), 0.012, n=4)
    banner(u, 'gate', 0.2, -0.84, 0.42, 0.11, 0.24, tail='swallow')
    # --- the great pike rack: two trestles and a crossbar, pikes leaning out toward the yard in a fan ---
    ry = -0.18
    for sx in (-1, 1):
        for sy in (-1, 1):
            u.limb('wood', 'body', (sx * 0.26, ry + sy * 0.1, 0.02), (sx * 0.26, ry, 0.42), 0.018, n=5)
    u.limb('wood', 'body', (-0.3, ry, 0.4), (0.3, ry, 0.4), 0.022, n=6)
    u.limb('woodD', 'body', (-0.26, ry, 0.18), (0.26, ry, 0.18), 0.016, n=5)
    for i in range(7):
        x = -0.21 + i * 0.07
        lean = (i - 3) * 0.05
        base = (x - lean * 0.3, ry + 0.09, 0.03)
        tip = (x + lean * 1.6, ry - 0.22, 1.34 - abs(i - 3) * 0.035)
        u.limb('woodD', 'body', base, tip, 0.015, n=5)
        d = [t - b for t, b in zip(tip, base)]; L = math.sqrt(sum(v * v for v in d)); d = [v / L for v in d]
        hb = tuple(t - v * 0.02 for t, v in zip(tip, d))
        u.spike('steel', 'body', hb, tuple(t + v * 0.13 for t, v in zip(tip, d)), 0.03, n=4)
        u.limb('gold', 'body', tuple(t - v * 0.05 for t, v in zip(tip, d)), hb, 0.02, n=6)
        if i % 3 == 0:  # small team streamers tied under the heads
            u.plate('team', 'body', [(0, 0), (0.07, -0.02), (0, -0.05)], tuple(t - v * 0.1 for t, v in zip(tip, d)), thick=0.016)
    # --- armour stand: the Pikeman's kettle helm, brigandine tabard and a round shield ---
    ax, ay = -0.2, -0.42
    u.limb('woodD', 'body', (ax, ay, 0.02), (ax, ay, 0.5), 0.016, n=5)
    u.limb('woodD', 'body', (ax - 0.11, ay, 0.4), (ax + 0.11, ay, 0.4), 0.014, n=5)
    u.box('steel', 'body', (0.2, 0.1, 0.12), (ax, ay, 0.36), taper=(0.8, 0.8), bevel=0.02, seg=1)
    u.plate('team', 'body', [(-0.07, 0), (0.07, 0), (0.06, -0.2), (0, -0.24), (-0.06, -0.2)], (ax, ay - 0.06, 0.38), thick=0.02)
    u.plate('gold', 'body', [(-0.025, 0), (0.025, 0), (0, -0.05)], (ax, ay - 0.072, 0.34), thick=0.012)
    u.lathe('steel', 'body', [(0.0, 0.07), (0.05, 0.065), (0.07, 0.04), (0.075, 0.015), (0.12, 0.0), (0.12, -0.012), (0.0, -0.012)], (ax, ay, 0.5), n=12)
    u.cyl('iron', 'body', 0.085, 0.085, 0.022, (ax + 0.07, ay + 0.05, 0.12), rot=(math.pi / 2 - 0.3, 0, 0.6), n=12)
    u.ball('gold', 'body', 0.02, (ax + 0.06, ay + 0.04, 0.12), seg=6, rings=4)
    # --- Earth: a mossy rune stone with a glowing rune, and boulders along the right wall ---
    sx, sy = 0.15, -0.6
    u.box('stoneB', 'body', (0.13, 0.09, 0.4), (sx, sy, 0.2), rot=(0, 0.08, 0.15), taper=(0.7, 0.75), bevel=0.025, seg=1)
    u.plate('glow', 'body', [(-0.012, 0.0), (0.012, 0.0), (0.012, 0.14), (0.04, 0.17), (0.03, 0.19), (0.0, 0.16), (-0.03, 0.19), (-0.04, 0.17), (-0.012, 0.14)], (sx - 0.002, sy - 0.047, 0.1), rot=(0, 0.08, 0.15), thick=0.012)
    u.ball('moss', 'body', 0.05, (sx + 0.03, sy, 0.38), scale=(1.4, 1.2, 0.5), seg=8, rings=5)
    u.ball('moss', 'body', 0.06, (sx - 0.02, sy + 0.02, 0.03), scale=(1.8, 1.4, 0.5), seg=8, rings=5)
    for (bx, by, br) in ((0.24, -0.45, 0.07), (0.25, -0.32, 0.05), (-0.27, 0.0, 0.06)):
        u.ball('stoneB', 'body', br, (bx, by, br * 0.6), scale=(1.2, 1.0, 0.85), seg=7, rings=5)
        u.ball('moss', 'body', br * 0.75, (bx, by, br * 1.05), scale=(1.3, 1.1, 0.45), seg=7, rings=4)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 0.1), (24, 0.0), (36, -0.08), (48, 0.0)):
        u.key(f, {'flag': R(0, 0, a * 2), 'ban_L': R(a * 0.6, 0, 0), 'ban_R': R(-a * 0.5, 0, 0), 'gate': R(a * 0.7, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, HUMAN_PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
