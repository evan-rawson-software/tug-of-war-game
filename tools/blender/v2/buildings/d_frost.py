# Frostbreaker Hall (Dwarves, Frost spawner, 2x1): a rune-cut hall dug into a frosted rock outcrop, snow on its slate
# roofs and icicles on the eaves, a gabled porch over a massive arched door, and the Frostbreaker's giant rune
# warhammer planted head-up in an ice block at the front-right, rimed with ice spikes.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from bd_parts import PAINT, prism_x, prism_y, gable, rock, rivets, rune_strip, banner, arch_door, chimney

ID = 'd_frost'
W, D = 1.72, 0.82
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag_R': ('body', (-0.2, -0.24, 0.54)), 'flag_L': ('body', (0.55, -0.24, 0.54))}

def icicles(u, x0, x1, y, z, n, seed=1, ln=0.11):
    import random
    rr = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + rr.uniform(-0.02, 0.02)
        l = ln * rr.uniform(0.6, 1.3)
        u.spike('ice', 'body', (x, y, z + 0.01), (x, y, z - l), 0.022, n=5)

def build(u):
    cx = 0.17
    # footing and walls
    u.box('stoneD', 'body', (1.14, 0.66, 0.08), (cx, 0.03, 0.04), bevel=0.02)
    u.box('stone', 'body', (1.08, 0.6, 0.14), (cx, 0.05, 0.15), taper=(0.95, 0.94), bevel=0.02)
    u.box('stone', 'body', (1.0, 0.54, 0.36), (cx, 0.05, 0.4), bevel=0.025)
    u.box('bronze', 'body', (1.03, 0.57, 0.04), (cx, 0.05, 0.47), bevel=0.008, seg=1)
    for x in (-0.31, 0.65):   # corner buttresses
        u.box('stoneL', 'body', (0.12, 0.6, 0.5), (x, 0.05, 0.31), taper=(0.75, 0.9), bevel=0.02)
    rune_strip(u, -0.25, -0.05, 0.15, -0.255, n=3)
    rune_strip(u, 0.42, 0.6, 0.15, -0.255, n=3)
    # main roof, snow cap along the ridge, icicles on the front eave
    gable(u, 'roof', 'body', cx, 0.05, 1.16, 0.74, 0.56, 0.3, t=0.06)
    prism_x(u, 'snow', 'body', [(0.05 - 0.16, 0.787), (0.05, 0.92), (0.05 + 0.16, 0.787), (0.05 + 0.16, 0.825), (0.05, 0.96), (0.05 - 0.16, 0.825)],
            cx - 0.6, cx + 0.6, bevel=0.012)
    icicles(u, cx - 0.55, cx - 0.3, -0.31, 0.57, 3, seed=2)
    icicles(u, cx + 0.3, cx + 0.55, -0.31, 0.57, 3, seed=3)
    chimney(u, 0.5, 0.2, 0.7, 0.36, r=0.075)
    # gabled porch over the door
    for sx in (-1, 1):
        x = cx + sx * 0.2
        u.box('stoneL', 'body', (0.1, 0.1, 0.42), (x, -0.33, 0.29), taper=(0.85, 0.85), bevel=0.015)
        u.box('stone', 'body', (0.14, 0.14, 0.06), (x, -0.33, 0.11), bevel=0.015, seg=1)
        u.box('bronze', 'body', (0.13, 0.13, 0.04), (x, -0.33, 0.5), bevel=0.008, seg=1)
    prism_y(u, 'roof', 'body', [(cx - 0.28, 0.52), (cx, 0.74), (cx + 0.28, 0.52), (cx + 0.28, 0.57), (cx, 0.8), (cx - 0.28, 0.57)], -0.4, -0.1, bevel=0.01)
    prism_y(u, 'snow', 'body', [(cx - 0.17, 0.7), (cx, 0.8), (cx + 0.17, 0.7), (cx + 0.17, 0.73), (cx, 0.835), (cx - 0.17, 0.73)], -0.39, -0.1, bevel=0.008)
    prism_y(u, 'stoneL', 'body', [(cx - 0.24, 0.52), (cx + 0.24, 0.52), (cx, 0.7)], -0.36, -0.33)       # gable front
    u.box('glow', 'body', (0.06, 0.02, 0.06), (cx, -0.37, 0.59), rot=(0, 0.785, 0), bevel=0, seg=1)  # frost rune diamond
    u.box('bronze', 'body', (0.5, 0.06, 0.05), (cx, -0.33, 0.53), bevel=0.01, seg=1)
    icicles(u, cx - 0.24, cx + 0.24, -0.4, 0.53, 4, seed=4, ln=0.08)
    arch_door(u, cx, -0.235, 0.26, 0.36, z0=0.08)
    # team banners either side of the porch
    banner(u, 'flag_R', -0.15, -0.23, 0.44, w=0.17, h=0.26, emblem='brass')
    banner(u, 'flag_L', 0.5, -0.23, 0.44, w=0.17, h=0.26, emblem='brass')
    # the frosted rock outcrop the hall is dug into (back-left; front-left corner stays clear)
    rock(u, (-0.52, 0.14, 0.24), (0.5, 0.48, 0.56), seed=1)
    rock(u, (-0.66, 0.06, 0.12), (0.34, 0.28, 0.26), mat='rockD', seed=2)
    rock(u, (-0.42, 0.2, 0.5), (0.42, 0.34, 0.8), seed=5, rot=(0.15, -0.25, 0.6))
    u.ball('snow', 'body', 0.5, (-0.44, 0.2, 0.86), scale=(0.24, 0.2, 0.1), seg=8, rings=5)
    u.spike('glow', 'body', (-0.5, 0.12, 0.7), (-0.62, 0.06, 1.0), 0.05, n=5)
    rock(u, (-0.38, 0.26, 0.4), (0.36, 0.3, 0.5), seed=3)
    rock(u, (-0.72, 0.2, 0.16), (0.24, 0.26, 0.3), mat='rockD', seed=4)
    for (x, y, z, s) in ((-0.52, 0.12, 0.5, 0.3), (-0.38, 0.26, 0.64, 0.22), (-0.66, 0.02, 0.24, 0.18)):
        u.ball('snow', 'body', 0.5, (x, y, z), scale=(s, s * 0.9, s * 0.3), seg=8, rings=5)
    # glowing ice crystals jutting from the rock
    for (bx, by, bz, tx, ty, tz, r, m) in ((-0.55, 0.02, 0.32, -0.62, -0.08, 0.62, 0.05, 'glow'), (-0.5, 0.04, 0.3, -0.44, -0.04, 0.55, 0.035, 'ice'),
                                            (-0.6, 0.06, 0.3, -0.72, 0.0, 0.48, 0.035, 'ice'), (-0.36, 0.2, 0.55, -0.32, 0.12, 0.8, 0.04, 'glow'),
                                            (-0.42, 0.22, 0.55, -0.48, 0.2, 0.74, 0.03, 'ice')):
        u.spike(m, 'body', (bx, by, bz), (tx, ty, tz), r, n=5)
    # the Frostbreaker's giant rune hammer, planted in an ice block at the front-right
    hx, hy = 0.6, -0.27
    u.box('ice', 'body', (0.22, 0.2, 0.14), (hx, hy, 0.07), taper=(0.7, 0.7), bevel=0.02)
    u.limb('woodD', 'body', (hx, hy, 0.08), (hx, hy, 1.12), 0.035, n=8)
    for z in (0.28, 0.62, 0.95):
        u.cyl('bronze', 'body', 0.048, 0.048, 0.04, (hx, hy, z), n=8)
    u.cyl('leather', 'body', 0.042, 0.042, 0.18, (hx, hy, 0.4), n=8)
    u.box('gunmetal', 'body', (0.42, 0.2, 0.2), (hx - 0.03, hy, 1.2), bevel=0.03)
    for sx in (-1, 1):
        u.box('steel', 'body', (0.07, 0.24, 0.24), (hx - 0.03 + sx * 0.22, hy, 1.2), bevel=0.02, seg=1)
    u.box('bronze', 'body', (0.12, 0.215, 0.215), (hx - 0.03, hy, 1.2), bevel=0.01, seg=1)
    u.box('glow', 'body', (0.035, 0.02, 0.12), (hx - 0.03, hy - 0.11, 1.2), bevel=0, seg=1)
    u.box('glow', 'body', (0.1, 0.02, 0.03), (hx - 0.03, hy - 0.11, 1.2), bevel=0, seg=1)
    rivets(u, (hx - 0.2, hy - 0.1, 1.27), (hx + 0.14, hy - 0.1, 1.27), 4, r=0.014)
    for (dx, l) in ((-0.18, 0.12), (-0.08, 0.09), (0.05, 0.13), (0.14, 0.08)):
        u.spike('ice', 'body', (hx - 0.03 + dx, hy, 1.29), (hx - 0.03 + dx * 1.1, hy, 1.29 + l), 0.03, n=5)

def act_idle(u):
    for f, a in ((0, 0.0), (12, 0.1), (24, 0.0), (36, -0.1), (48, 0.0)):
        u.key(f, {'flag_R': R(a * 0.6, 0, a), 'flag_L': R(-a * 0.6, 0, -a * 0.8)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
