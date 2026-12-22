# The build area's border, Green Terrace: a dry-stone wall of rounded field stones with turf spilling over it, a rune
# stone standing at each corner, flowering bushes along the back, stepping stones out to the lane, a gardener's things.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from base_parts import *

ID = 'base_terrace'
T = Plain(9, 9)


def bush(u, x, y, z, s, seed, flowers=0):
    r = random.Random(seed)
    for k in range(4):
        a = k * 1.7 + r.random(); d = 0 if k == 0 else s * 0.55
        crag(u, 'leaf' if k % 2 else 'leafL', (x + math.cos(a) * d, y + math.sin(a) * d * 0.7, z + s * (0.62 if k == 0 else 0.42)), (s * 0.62, s * 0.56, s * 0.52), seed + k, 15, 'body', r.random(), 0)
    for k in range(flowers):
        a = r.uniform(0, 6.3); u.ball(r.choice(('flower', 'flowerP')), 'body', 0.035, (x + math.cos(a) * s * 0.7, y - abs(math.sin(a)) * s * 0.55, z + s * r.uniform(0.5, 1.05)), seg=6, rings=4)


def build(u):
    r = random.Random(21)
    for nm, at, rot in sides():
        back = nm == 'back'
        for k in range(8):   # packed earth inside, so no light shows between the stones
            c = -3.22 + k * 0.92
            if in_gate(nm, c, 0.05): continue
            u.box('earthD', 'body', (0.96, 0.28, TOP - 0.02 + (0.16 if back else 0)), at(c, IN + 0.2, TOP / 2 - 0.01 + (0.08 if back else 0)), rot=(0, 0, rot), bevel=0, seg=1)
        for row in range(3 if back else 2):
            t = -3.7 + row * 0.13
            while t < 3.7:
                L = r.uniform(0.24, 0.46); c = t + L / 2; t += L * 0.97
                if in_gate(nm, c, 0.1): continue
                z = 0.10 + row * 0.185
                crag(u, r.choice(('rock', 'rockL', 'stone', 'stoneL')), at(c, OUT - 0.17 - row * 0.035, z), (L * 0.56, 0.21, 0.12), r.random() * 99, 13, 'body', rot + r.uniform(-0.08, 0.08), 0)
        # turf over the top and spilling down
        t = -3.6
        while t < 3.6:
            L = r.uniform(0.35, 0.8); c = t + L / 2; t += L * 0.8
            if in_gate(nm, c, 0.2) or r.random() < 0.22: continue
            z = TOP + (0.20 if back else 0.025)
            crag(u, r.choice(('moss', 'moss', 'leafL')), at(c, OUT - 0.22 + r.uniform(-0.03, 0.05), z), (L * 0.6, 0.17, 0.05), r.random() * 99, 13, 'body', rot, 0)
            if r.random() < 0.55: p = at(c + r.uniform(-0.1, 0.1), OUT - 0.16, z + 0.02); tuft(u, p[0], p[1], p[2], 0.75 if nm == 'front' else 1.0, r.random())
    for sx in (-1, 1):       # rune stones at the corners
        for sy in (-1, 1):
            x, y = sx * 3.80, sy * 3.80; h = 0.52 if sy < 0 else 0.86
            crag(u, 'rockD', (x, y, h * 0.62), (0.25, 0.20, h * 0.72), 300 + sx * 3 + sy, 15, 'body', sx * 0.2, 0.03, 0.1)
            for q in range(3): crag(u, r.choice(('rock', 'rockL')), (x + r.uniform(-0.28, 0.28), y - 0.22 + r.uniform(-0.05, 0.05), 0.09), (0.14, 0.11, 0.10), 310 + q + sx, 11, 'body', 0, 0)
            yy = y - 0.215
            z0 = h * 0.72
            for a, b in (((0, -0.15), (0, 0.15)), ((0, 0.02), (-0.08, 0.13)), ((0, 0.02), (0.08, 0.13))):
                u.limb('glow', 'body', (x + a[0], yy, z0 + a[1]), (x + b[0], yy, z0 + b[1]), 0.02, n=5)
            crag(u, 'moss', (x + 0.02, y + 0.02, h * 1.3), (0.20, 0.17, 0.06), 330 + sx + sy, 12, 'body', 0, 0)
            if sy > 0 and sx > 0: pennant(u, x - 0.32, y + 0.05, 0.3, 1.35, 1.1, flip=-1)
    for i, x in enumerate((-2.9, -1.7, -0.4, 0.9, 2.2)): bush(u, x, 3.86, 0.40, 0.30 + 0.05 * (i % 3), 400 + i * 5, 7)
    bush(u, -3.95, 1.9, 0.0, 0.36, 450, 6); bush(u, 4.02, 2.4, 0.0, 0.34, 455, 6); bush(u, 4.05, -2.6, 0.0, 0.30, 460, 5)
    for s in (-1, 1):        # the way out: two low posts of stacked stone, stepping stones down
        for k in range(3): crag(u, r.choice(('rockL', 'stoneL', 'rock')), (3.76, s * 1.12, 0.10 + k * 0.19), (0.24 - k * 0.03, 0.22 - k * 0.03, 0.12), 500 + k + s, 13, 'body', k, 0)
    u.box('earthD', 'body', (0.4, 1.9, TOP - 0.04), (3.70, 0, TOP / 2 - 0.02), bevel=0.03, seg=1)
    for x, y, w, z in ((3.70, 0.45, 0.42, TOP - 0.05), (3.72, -0.42, 0.44, TOP - 0.05), (4.05, 0.05, 0.40, 0.14), (4.12, 0.72, 0.28, 0.08), (4.10, -0.68, 0.30, 0.08), (4.42, 0.25, 0.30, 0.03)):
        crag(u, r.choice(('stoneL', 'stone')), (x, y, z), (w * 0.52, w * 0.56, 0.06), w * 31 + y, 14, 'body', 0, 0)
    foot(u, 91, grass=60, stones=14)
    # back left: a barrow of turf, a spade, a young tree in a ring of stones
    crate(u, -4.7, 2.95, 0, 0.34, 0.2); barrel(u, -5.15, 2.9)
    u.limb('bark', 'body', (-5.6, 1.75, 0), (-5.56, 1.78, 0.75), 0.06, 0.04, 7)
    for k, (dx, dy, z, s) in enumerate(((0, 0, 1.0, 0.36), (-0.22, 0.05, 0.86, 0.26), (0.22, -0.05, 0.88, 0.27), (0.03, 0.02, 1.26, 0.24))): crag(u, 'leafL' if k in (0, 3) else 'leaf', (-5.56 + dx, 1.78 + dy, z), (s, s * 0.9, s * 0.8), 600 + k, 16, 'body', k, 0)
    for k in range(7): a = k / 7 * 6.283; crag(u, r.choice(('rock', 'rockL')), (-5.6 + math.cos(a) * 0.34, 1.75 + math.sin(a) * 0.34, 0.05), (0.13, 0.10, 0.08), 620 + k, 10, 'body', a, 0)
    u.limb('woodL', 'body', (-4.60, 1.35, 0.0), (-4.42, 1.45, 0.62), 0.02, n=6); u.box('steel', 'body', (0.13, 0.025, 0.18), (-4.61, 1.345, 0.08), rot=(0, 0.25, 0.4), bevel=0.01, seg=1)


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT, tex=2048); build(u)
    u.finish([('idle', lambda u: u.keys([(0, {}), (48, {})]), True)])
