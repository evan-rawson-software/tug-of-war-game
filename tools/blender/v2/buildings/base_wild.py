# What stands on the build area's tiles that aren't open yet, three kinds for each border, each on its own bone and all at
# the origin (godot/battle_ui/base_ground.gd picks one bone a tile): c0-c2 for Mason's Court, y0-y2 for Palisade Yard,
# t0-t2 for Green Terrace. `next`: the pegs and rope round a tile that opens next round. 1 m = 1 tile, z 0 on the ground.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from base_parts import *

ID = 'base_wild'
T = Plain(16, 1.5)
KINDS = ['c0', 'c1', 'c2', 'y0', 'y1', 'y2', 't0', 't1', 't2', 'next']
BONES = {'root': (None, (0, 0, 0)), **{k: ('root', (0, 0, 0)) for k in KINDS}}
STEP = 1.6              # how far apart they stand for the bake, so they don't shade each other; brought home before the export


def rocks(u, b, seed, spec, mats=('rock', 'rockL', 'rockD')):
    r = random.Random(seed)
    for i, (x, y, s, h) in enumerate(spec): crag(u, mats[i % len(mats)], (x, y, h * 0.55), (s * r.uniform(1.0, 1.25), s, h), seed + i, 14, b, r.uniform(0, 3), 0.015)


def tufts(u, b, seed, n, k=1.1):
    r = random.Random(seed)
    for i in range(n): tuft(u, r.uniform(-0.38, 0.38), r.uniform(-0.38, 0.38), 0, k * r.uniform(0.8, 1.2), seed + i, b)


def build(u):
    # Mason's Court: fallen masonry
    u.cyl('stoneL', 'c0', 0.19, 0.19, 0.42, (0.02, 0.05, 0.17), rot=(math.pi / 2, 0, 0.7), n=12, bevel=0.02, smooth=False); u.cyl('stone', 'c0', 0.22, 0.24, 0.12, (-0.24, -0.22, 0.07), rot=(0.25, 0.1, 0), n=12, bevel=0.02, smooth=False)
    rocks(u, 'c0', 11, ((0.28, -0.24, 0.10, 0.09), (-0.30, 0.22, 0.12, 0.12), (0.30, 0.28, 0.08, 0.08))); tufts(u, 'c0', 12, 4)
    for x, y, z, a, t in ((-0.12, 0.10, 0.08, 0.3, 0.12), (0.16, 0.02, 0.17, -0.5, -0.30), (0.08, -0.26, 0.07, 1.1, 0.1)): u.box('stone' if x > 0.1 else 'stoneD', 'c1', (0.40, 0.28, 0.16), (x, y, z), rot=(t, t * 0.6, a), bevel=0.025, seg=1)
    rocks(u, 'c1', 21, ((-0.32, -0.20, 0.11, 0.10), (0.34, 0.28, 0.09, 0.10))); tufts(u, 'c1', 22, 4)
    rocks(u, 'c2', 31, ((0.0, 0.08, 0.24, 0.24), (0.26, -0.18, 0.14, 0.13), (-0.26, -0.16, 0.12, 0.10), (-0.24, 0.28, 0.09, 0.08))); tufts(u, 'c2', 32, 6, 1.25)
    # Palisade Yard: what has to be cleared
    u.lathe('bark', 'y0', [(0.27, 0), (0.20, 0.07), (0.175, 0.16), (0.18, 0.24), (0.0, 0.24)], (0, 0.02, 0), n=10); u.cyl('woodL', 'y0', 0.165, 0.165, 0.015, (0, 0.02, 0.245), n=10); u.torus('wood', 'y0', 0.09, 0.008, (0, 0.02, 0.254), seg=10, rseg=4)
    for a in (0.4, 1.7, 3.0, 4.3, 5.4): u.limb('bark', 'y0', (math.cos(a) * 0.14, 0.02 + math.sin(a) * 0.14, 0.08), (math.cos(a) * 0.38, 0.02 + math.sin(a) * 0.36, 0.0), 0.065, 0.02, 6)
    tufts(u, 'y0', 42, 5)
    for i, (x, y, s) in enumerate(((0.0, 0.08, 0.24), (0.22, -0.06, 0.18), (-0.22, -0.04, 0.19), (0.04, -0.2, 0.15))): crag(u, 'leaf' if i % 2 else 'leafL', (x, y, s * 0.75), (s, s * 0.95, s * 0.85), 50 + i, 16, 'y1', i, 0)
    for i, (x, y, z) in enumerate(((0.05, -0.05, 0.36), (0.26, -0.18, 0.22), (-0.24, -0.18, 0.24), (-0.08, 0.16, 0.38))): u.ball('flowerP' if i % 2 else 'flower', 'y1', 0.032, (x, y, z), seg=6, rings=4)
    tufts(u, 'y1', 52, 4)
    rocks(u, 'y2', 61, ((-0.05, 0.05, 0.21, 0.19), (0.24, -0.14, 0.12, 0.11))); crag(u, 'moss', (-0.05, 0.06, 0.27), (0.17, 0.15, 0.05), 65, 12, 'y2', 0, 0); tufts(u, 'y2', 62, 8, 1.35)
    # Green Terrace: boulders, a fallen log, brambles
    rocks(u, 't0', 71, ((0.02, 0.10, 0.26, 0.26), (0.27, -0.16, 0.15, 0.14), (-0.24, -0.18, 0.15, 0.13), (-0.02, -0.30, 0.08, 0.07), (0.32, 0.26, 0.09, 0.08)))
    u.limb('bark', 't1', (-0.38, 0.12, 0.11), (0.36, -0.10, 0.12), 0.125, 0.10, 9); u.cyl('woodL', 't1', 0.095, 0.095, 0.015, (0.365, -0.102, 0.12), rot=(0, math.pi / 2, -0.29), n=9); u.cyl('woodL', 't1', 0.115, 0.115, 0.015, (-0.385, 0.122, 0.11), rot=(0, math.pi / 2, -0.29), n=9)
    u.limb('bark', 't1', (0.05, 0.0, 0.18), (0.16, 0.12, 0.36), 0.045, 0.02, 6); crag(u, 'moss', (-0.12, 0.05, 0.215), (0.16, 0.08, 0.03), 80, 11, 't1', -0.3, 0)
    rocks(u, 't1', 82, ((0.15, 0.30, 0.10, 0.09), (-0.2, -0.26, 0.11, 0.10))); tufts(u, 't1', 83, 3)
    r = random.Random(9)
    for i in range(7):
        a = i * 0.9; b = (math.cos(a) * 0.08, math.sin(a) * 0.08, 0.0); m = (math.cos(a) * 0.24, math.sin(a) * 0.24, 0.24 + 0.05 * (i % 3)); e = (math.cos(a + 0.4) * 0.38, math.sin(a + 0.4) * 0.38, 0.04)
        u.limb('woodD', 't2', b, m, 0.028, 0.022, 5); u.limb('woodD', 't2', m, e, 0.022, 0.008, 5)
        for q in (0.3, 0.7): p = tuple(m[j] + (e[j] - m[j]) * q for j in range(3)); crag(u, 'leaf', p, (0.055, 0.045, 0.03), i * 3 + q, 9, 't2', a, 0)
    rocks(u, 't2', 91, ((0.25, 0.27, 0.12, 0.11), (-0.28, -0.24, 0.10, 0.09)))
    # the tile that opens next: four pegs, a cord round them
    P = [(-0.42, -0.42), (0.42, -0.42), (0.42, 0.42), (-0.42, 0.42)]
    for i, (x, y) in enumerate(P):
        u.limb('woodL', 'next', (x, y, 0), (x, y, 0.21), 0.026, 0.024, 6); u.ball('gold', 'next', 0.036, (x, y, 0.225), seg=7, rings=5)
        q = P[(i + 1) % 4]; m = ((x + q[0]) / 2, (y + q[1]) / 2, 0.13)
        u.limb('rope', 'next', (x, y, 0.165), m, 0.013, n=4); u.limb('rope', 'next', m, (q[0], q[1], 0.165), 0.013, n=4)
    for o in u.parts:
        for v in o.data.vertices: v.co.x += (KINDS.index(o.vertex_groups[0].name) - 4.5) * STEP


class Wild(Unit):
    def _bake(self, o):
        img = super()._bake(o)
        ix = {g.index: KINDS.index(g.name) for g in o.vertex_groups if g.name in KINDS}
        for v in o.data.vertices: v.co.x -= (ix[v.groups[0].group] - 4.5) * STEP
        return img


if __name__ == '__main__':
    u = Wild(ID, BONES, PAINT); build(u)
    u.finish([('idle', lambda u: u.keys([(0, {}), (48, {})]), True)])
